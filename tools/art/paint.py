"""Pixels: an RGBA image, the bloodnet palette, surface painters, and a PNG writer.

A painter is a function that takes a `Face` (one side of a box in a model) and colours its
pixels. Painters know where each pixel sits inside the block, so a liquid level or a glow can
line up across the sides of a box.
"""
import math
import struct
import zlib

from .dyes import PLAIN, Dyed, blend, glass, lights, skins, under

# Graphite casing from near-black to a bright edge, arterial red from clotted to white-hot,
# and a dusty rose for tissue. Everything in the mod is drawn from these.
INK = (7, 8, 11)
K = [(15, 16, 21), (27, 29, 36), (39, 42, 51), (56, 60, 72), (84, 90, 106), (130, 138, 156)]
RED = lights([(52, 6, 14), (112, 12, 26), (178, 24, 42), (232, 44, 62), (255, 104, 112), (255, 204, 204)])
ROSE = [(86, 40, 50), (134, 70, 82), (178, 106, 116), (214, 152, 158)]
# Energy: blood heated past red to a warm white, from a spent ember to full light.
VOLT = [(56, 48, 46), (134, 118, 110), (218, 200, 184), (255, 242, 226)]
# Creative only: a dark gap, the face, its edge, and the mark on it.
PURPLE = [(48, 18, 84), (104, 48, 172), (150, 82, 224), (242, 222, 255)]
CLEAR = (0, 0, 0, 0)
# What cables are painted in, apart from the red: their skin, and the edge, the pane and the joint
# of a glass tube. Like the red, these change with the cable's dye.
SKIN = skins(K)
TUBE, PANE, JOINT = glass((196, 206, 222, 110), 170, 0.6), glass((160, 174, 192, 14), 72, 0.7), glass((160, 174, 192, 24), 72, 0.7)


def rgba(c, a=None):
    if len(c) == 4 and a is None:
        return c
    return (c[0], c[1], c[2], 255 if a is None else a)


_MIXED = {}


def mix(a, b, t):
    a, b = rgba(a), rgba(b)
    if not isinstance(a, Dyed) and not isinstance(b, Dyed):
        return blend(a, b, t)
    key = (getattr(a, "every", a), getattr(b, "every", b), t)
    if key not in _MIXED:
        _MIXED[key] = Dyed([blend(under(a, dye), under(b, dye), t) for dye in range(PLAIN + 1)])
    return _MIXED[key]


def lit(c, f):
    c = rgba(c)
    return (min(255, int(c[0] * f)), min(255, int(c[1] * f)), min(255, int(c[2] * f)), c[3])


def noise(x, y, seed=0):
    """A repeatable pseudo-random value in 0..1 for a pixel."""
    n = (int(x) * 374761393 + int(y) * 668265263 + seed * 362437) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0


class Img:
    def __init__(self, w, h, fill=CLEAR):
        self.w, self.h = w, h
        self.px = [[rgba(fill)] * w for _ in range(h)]

    def put(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = rgba(c)

    def get(self, x, y):
        return self.px[min(max(y, 0), self.h - 1)][min(max(x, 0), self.w - 1)]

    def over(self, x, y, c):
        """Blends `c` onto the pixel using its alpha."""
        if 0 <= x < self.w and 0 <= y < self.h:
            c = rgba(c)
            d = self.px[y][x]
            t = c[3] / 255.0
            a = min(255, int(c[3] + d[3] * (1 - t)))
            self.px[y][x] = (int(c[0] * t + d[0] * (1 - t)), int(c[1] * t + d[1] * (1 - t)),
                             int(c[2] * t + d[2] * (1 - t)), a)

    def fill(self, x, y, w, h, c):
        for j in range(y, y + h):
            for i in range(x, x + w):
                self.put(i, j, c)

    def paste(self, src, x, y):
        for j in range(src.h):
            for i in range(src.w):
                self.put(x + i, y + j, src.px[j][i])

    def bytes(self):
        return b"".join(bytes(p) for row in self.px for p in row)

    def png(self, dye=PLAIN):
        raw = b"".join(b"\x00" + b"".join(bytes(under(p, dye)) for p in row) for row in self.px)

        def chunk(tag, data):
            return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

        return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", self.w, self.h, 8, 6, 0, 0, 0))
                + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


class Face:
    """One side of a box, as a painter sees it: a small canvas plus where its pixels are."""

    def __init__(self, name, frm, to, ppu, frame, frames):
        self.name, self.frm, self.to, self.ppu = name, frm, to, ppu
        self._frame, self.frames = frame, frames
        # Whether its painter has asked for the time. One that does not paints every frame the same.
        self.moves = False
        dx, dy, dz = (to[0] - frm[0], to[1] - frm[1], to[2] - frm[2])
        self.fw, self.fh = {"north": (dx, dy), "south": (dx, dy), "west": (dz, dy), "east": (dz, dy),
                            "up": (dx, dz), "down": (dx, dz)}[name]
        self.w = max(1, int(math.ceil(self.fw * ppu - 1e-6)))
        self.h = max(1, int(math.ceil(self.fh * ppu - 1e-6)))
        self.img = Img(self.w, self.h)

    def at(self, i, j):
        """The block-space position of the centre of pixel (i, j)."""
        u, v = (i + 0.5) / self.ppu, (j + 0.5) / self.ppu
        f, t = self.frm, self.to
        if self.name == "north":
            return (t[0] - u, t[1] - v, f[2])
        if self.name == "south":
            return (f[0] + u, t[1] - v, t[2])
        if self.name == "west":
            return (f[0], t[1] - v, f[2] + u)
        if self.name == "east":
            return (t[0], t[1] - v, t[2] - u)
        if self.name == "up":
            return (f[0] + u, t[1], f[2] + v)
        return (f[0] + u, f[1], t[2] - v)

    @property
    def frame(self):
        self.moves = True
        return self._frame

    @property
    def beat(self):
        """0..1 over the animation, peaking twice like a heartbeat."""
        if self.frames <= 1:
            return 0.0
        t = self.frame / self.frames
        return max(math.exp(-((t - 0.12) ** 2) / 0.006), 0.7 * math.exp(-((t - 0.34) ** 2) / 0.008))

    @property
    def phase(self):
        return 0.0 if self.frames <= 1 else self.frame / self.frames

    def put(self, i, j, c):
        self.img.put(i, j, c)

    def over(self, i, j, c):
        self.img.over(i, j, c)

    def each(self):
        for j in range(self.h):
            for i in range(self.w):
                yield i, j


# ---------------------------------------------------------------- painters
def flat(c):
    def p(f):
        f.img.fill(0, 0, f.w, f.h, c)
    return p


def lamp(f):
    """The red of the network at this moment. Everything lit uses it, so it all beats as one."""
    return mix(RED[1], RED[3], 0.35 + 0.65 * f.beat)


def metal(tone=1):
    """A machined part: a flat dark skin with a thin edge that catches the light."""
    base, hi, lo = K[tone], K[min(tone + 1, 5)], K[max(tone - 1, 0)]

    def p(f):
        for i, j in f.each():
            c = lit(base, 0.95 + 0.1 * noise(i // 2 + f.frm[0] * 3, j // 2 + f.frm[1] * 5, tone))
            if min(f.w, f.h) >= 4:
                if j == 0 or i == 0:
                    c = rgba(hi)
                elif j == f.h - 1 or i == f.w - 1:
                    c = mix(base, lo, 0.7)
            elif (f.w <= f.h and i == 0) or (f.h < f.w and j == 0):
                c = rgba(hi)
            f.put(i, j, c)
    return p


def plate(tone=2, groove=5):
    """A deck: metal with a fine groove set in from its edge."""
    skin = metal(tone)

    def p(f):
        skin(f)
        for i, j in f.each():
            if min(i, j, f.w - 1 - i, f.h - 1 - j) == groove:
                f.put(i, j, K[tone - 1])
    return p


def _stud(f, cx, cy, big=True):
    """A connector: a red bore in an ink ring, centred on the corner between four pixels."""
    r = 4 if big else 2
    for j in range(cy - r, cy + r):
        for i in range(cx - r, cx + r):
            d = max(cx - 1 - i if i < cx else i - cx, cy - 1 - j if j < cy else j - cy)
            f.put(i, j, lamp(f) if d == 0 else (K[4] if d == 3 else INK))


def stud(tone=3):
    """A flange or cable end with a connector in the middle."""
    skin = metal(tone)

    def p(f):
        skin(f)
        _stud(f, f.w // 2, f.h // 2, min(f.w, f.h) >= 12)
    return p


def lid(lamps=1):
    """The top of a rack: a grooved deck with one connector, or one for each vial below."""
    deck = plate(2)

    def p(f):
        deck(f)
        at = {1: (14,), 2: (8, 20), 3: (5, 14, 23)}[lamps]
        for y in at:
            for x in at:
                _stud(f, x, y, lamps < 3)
    return p


def foot():
    """The side of a plinth: a lit seam in a dark groove, stopping short of the corners."""
    def p(f):
        for i, j in f.each():
            if i < 2 or i >= f.w - 2:
                c = K[4] if i == 0 else K[3]
            else:
                c = (K[4], INK, lamp(f), K[2])[min(j, 3)]
            f.put(i, j, c)
    return p


def glow():
    """The surface of something burning: hot in the middle, and hotter on the beat."""
    def p(f):
        for i, j in f.each():
            d = min(i, j, f.w - 1 - i, f.h - 1 - j)
            f.put(i, j, lit(mix(RED[3], RED[5], min(1.0, d / 4.0) * (0.35 + 0.65 * f.beat)), 0.95))
    return p


def lit_metal():
    """A solid part with the network's light in it: red, with the edges of a machined piece."""
    def p(f):
        for i, j in f.each():
            edge = min(i, j, f.w - 1 - i, f.h - 1 - j) == 0
            f.put(i, j, mix(RED[3], RED[4], 0.3 + 0.7 * f.beat) if edge else mix(RED[2], RED[3], 0.3 + 0.7 * f.beat))
    return p


def jar(size, fluid, tint=RED[2]):
    """Clear glass: thin bright edges and one soft reflection, with a faint red liquid up to the
    height `fluid` and a few small bubbles rising in it. `size` is the (x0, y0, x1, y1) of a
    whole wall, so a wall cut into panes is painted as one."""
    x0, y0, x1, y1 = size

    def p(f):
        w, h = int((x1 - x0) * f.ppu), int((y1 - y0) * f.ppu)
        bubbles = set()
        for b in range(3):
            up = (f.phase + noise(b, 9)) % 1.0 * (fluid - y0 - 1.5)
            bubbles.add((3 + int(noise(b, 3, w) * (w - 6)), int((y1 - y0 - up) * f.ppu) - 1))
        for i, j in f.each():
            x, y, z = f.at(i, j)
            a = int(((x if f.name in ("north", "south") else z) - x0) * f.ppu)
            v = int((y1 - y) * f.ppu)
            edge = a in (0, w - 1) or v in (0, h - 1)
            c = (196, 206, 222, 110) if edge else (160, 174, 192, 14)
            if y < fluid:
                c = rgba(RED[3], 120) if fluid - y < 0.5 else rgba(tint, 26 + int(3 * (fluid - y)))
                if edge:
                    c = mix(c, (214, 150, 156, 120), 0.6)
            if (a, v) in bubbles:
                c = (240, 170, 176, 130)
            elif a in (3, 5) and 3 <= v < h * (0.45 if a == 3 else 0.22):
                c = (226, 234, 246, 62)
            f.put(i, j, c)
    return p


def slots():
    """The end of a heat sink: metal cut through by narrow upright gaps."""
    skin = metal(2)

    def p(f):
        skin(f)
        for i, j in f.each():
            if i % 4 in (1, 2) and 1 <= i < f.w - 1 and j >= 1:
                f.put(i, j, INK)
    return p


# The two directions a side's pixels run in.
AX = {"north": "xy", "south": "xy", "west": "zy", "east": "zy", "up": "xz", "down": "xz"}

SHAPES = ("111111111", "010111010", "110111011", "111101111", "011110100", "010010111")
GOODS = (ROSE[2], K[5], RED[3], ROSE[3], K[4], RED[2])


def _item(f, x, y, n, seed, tone=None, size=1):
    """A small stored thing, three by three, as screens show it. `size` is how many pixels each of its squares is."""
    tone = tone or GOODS[int(noise(n, 1, seed) * len(GOODS))]
    for k, bit in enumerate(SHAPES[int(noise(n, 2, seed) * len(SHAPES))]):
        if bit == "1":
            f.img.fill(x + k % 3 * size, y + k // 3 * size, size, size, tone if k < 6 else lit(tone, 0.7))


def suction():
    """The inside of the Import Bus's dish: an arrow head from each side, pointing at the red
    mouth in the middle."""
    def p(f):
        half = f.w // 2
        for i, j in f.each():
            d = min(i, j, f.w - 1 - i, f.h - 1 - j)
            u = i - half if i >= half else half - 1 - i
            v = j - half if j >= half else half - 1 - j
            far, side = max(u, v), min(u, v)
            c = K[0]
            if far < 2:
                c = lamp(f)
            elif far == 2:
                c = INK
            elif 3 <= far <= 6 and side <= far - 3:
                c = K[5]
            f.put(i, j, K[1] if d == 0 else c)
    return p


def muzzle():
    """The end of the Export Bus's nozzle: a red bore in a heavy lip."""
    def p(f):
        for i, j in f.each():
            d = min(i, j, f.w - 1 - i, f.h - 1 - j)
            f.put(i, j, K[5] if d == 0 else (K[3] if d == 1 else (INK if d == 2 else lamp(f))))
    return p


def store():
    """The face of the Storage Bus, for a 24 by 24 plate: a chest with a red latch."""
    def p(f):
        for i, j in f.each():
            d = min(i, j, f.w - 1 - i, f.h - 1 - j)
            c = K[1] if d == 0 else K[0]
            if 4 <= i <= 19 and 5 <= j <= 18 and (min(i - 4, 19 - i, j - 5, 18 - j) < 2 or j in (10, 11)):
                c = K[5]
            if 9 <= i <= 14 and 8 <= j <= 13:
                c = lamp(f) if 10 <= i <= 13 and 9 <= j <= 12 else INK
            f.put(i, j, c)
    return p


def seam():
    """The narrow side of the Storage Bus's plate: metal with a short light in its middle."""
    skin = metal(3)

    def p(f):
        skin(f)
        long = max(f.w, f.h)
        for i, j in f.each():
            if abs((i if f.w > f.h else j) - (long - 1) / 2) < 4:
                f.put(i, j, lamp(f))
    return p


# The Interface: the same cool light as the Controller, from its darkest frame to its brightest.
BLUE = [(36, 54, 88), (58, 92, 140), (86, 132, 186), (126, 176, 222)]


def pad(edge):
    """The face of an Interface: a blue pad of square frames, one inside the other, in a dark band.
    `edge` are the half pixels round the pad. The frames are plain and sharp, the light on them fades a
    little from top to bottom, and a very soft pulse runs from the middle outwards."""
    def p(f):
        far = f.w - 1
        for i, j in f.each():
            d = min(i, j, far - i, far - j)
            k = (d - edge) // 2
            if k < 0:
                c = INK if d == edge - 1 else K[4] if d == 0 and edge < 4 else K[2] if d < edge - 2 else K[1]
            else:
                c = BLUE[(2, 3, 1, 0, 2, 2)[min(k, 5)]]
                c = lit(c, 1.06 - 0.14 * j / far + 0.04 * math.cos(math.tau * (f.phase + k / 6)))
            f.put(i, j, rgba(c))
    return p


def ember(lights, on):
    """The head of a Level Emitter in `lights`, which are dead, low and high: dead glass while it is
    off, and one steady light, highest at its tip, while it is on."""
    dead, low, high = lights

    def p(f):
        for i, j in f.each():
            f.put(i, j, mix(high, low, f.at(i, j)[2] / 2.5) if on else dead)
    return p


def link(joined):
    """The middle of a Toggle Bus: lit while it joins the cables on both sides of it, and dark
    glass with a dead thread in it while it does not."""
    def p(f):
        for i, j in f.each():
            mid = min(j if f.w > f.h else i, (f.h - 1 - j) if f.w > f.h else (f.w - 1 - i))
            on = mix(RED[3], RED[4], 0.4 + 0.6 * f.beat) if mid else RED[2]
            f.put(i, j, on if joined else (mix(INK, RED[0], 0.7) if mid else INK))
    return p


def banded():
    """The rim of an Inverted Toggle Bus: metal with a pale notch in the middle of each side."""
    skin = metal(3)

    def p(f):
        skin(f)
        f.img.fill(f.w // 2 - 2, 0, 4, f.h, VOLT[2])
    return p


def contact():
    """The end of a Quartz Fiber: a pale ring round a point of energy."""
    skin = porcelain()

    def p(f):
        skin(f)
        half = f.w // 2
        for i, j in f.each():
            d = max(i - half if i >= half else half - 1 - i, j - half if j >= half else half - 1 - j)
            if d < 3:
                f.put(i, j, _ripple(f, 1.0) if d == 0 else INK)
    return p


def spark():
    """Energy passing through the open."""
    def p(f):
        for i, j in f.each():
            f.put(i, j, _ripple(f, i / 6.0))
    return p


GLASS_DARK = (12, 6, 10)


def _display(f):
    """The unlit screen the displays below draw on: near black in a thin bezel."""
    f.img.fill(0, 0, f.w, f.h, K[3])
    f.img.fill(1, 1, f.w - 2, f.h - 2, GLASS_DARK)


def listing(seed=5):
    """The Terminal's screen, for a 20 by 20 face: a search line over rows of item slots, each
    slot holding a small shape, with a scroll bar at the side."""
    def p(f):
        _display(f)
        f.img.fill(2, 2, 15, 2, K[1])
        f.img.fill(3, 2, 5, 1, RED[4])
        if f.phase < 0.5:
            f.put(9, 2, RED[5])
        f.img.fill(18, 6, 1, 11, K[1])
        f.img.fill(18, 7, 1, 4, RED[3])
        hot = int(f.phase * 4) * 5 % 12
        for n in range(12):
            x, y = 2 + n % 4 * 4, 6 + n // 4 * 4
            _item(f, x, y, n, seed, RED[4] if n == hot else None)
    return p


def writing():
    """The Pattern Encoding Terminal's screen, for a 20 by 20 face: a pattern card that fills
    with lines, and a pen that runs along the line being written."""
    def p(f):
        _display(f)
        f.img.fill(4, 3, 12, 14, K[2])
        f.img.fill(4, 3, 12, 1, K[4])
        f.img.fill(4, 3, 1, 14, K[4])
        f.img.fill(6, 5, 3, 3, RED[2])
        f.put(7, 6, RED[5])
        f.img.fill(10, 6, 4, 1, K[4])
        done = f.phase * 24
        for row in range(3):
            y, n = 10 + row * 2, int(max(0, min(8, done - row * 8)))
            f.img.fill(6, y, 8, 1, K[1])
            f.img.fill(6, y, n, 1, RED[4])
            if 0 <= done - row * 8 < 8:
                f.put(6 + n, y, RED[5])
                f.put(7 + n, y - 1, K[5])
                f.put(8 + n, y - 2, K[4])
    return p


def card_index():
    """The Pattern Access Terminal's screen, for a 20 by 20 face: one row of pattern cards for
    each Provider, with a lamp at its head that lights in turn."""
    def p(f):
        _display(f)
        hot = int(f.phase * 4)
        for row in range(4):
            y = 2 + row * 4
            f.img.fill(2, y, 1, 3, RED[5] if row == hot else RED[1])
            for n in range(5):
                x = 4 + n * 3
                if noise(n, row, 11) < 0.72:
                    f.img.fill(x, y, 2, 3, K[4])
                    f.put(x, y + 1, RED[4] if row == hot else RED[2])
                else:
                    f.img.fill(x, y, 2, 3, K[1])
    return p


def craft_grid():
    """The Crafting Terminal's screen, for a 20 by 20 face: three by three squares, an arrow, and
    the square for what they make, which blinks when it is ready."""
    def p(f):
        _display(f)
        for n in range(9):
            x, y = 2 + n % 3 * 4, 4 + n // 3 * 4
            f.img.fill(x, y, 3, 3, K[1])
            if n in (0, 1, 2, 4, 7):
                _item(f, x, y, 3, 5)
        f.img.fill(13, 9, 3, 1, RED[4])
        f.img.fill(14, 8, 1, 3, RED[4])
        f.img.fill(17, 7, 2, 5, RED[4] if f.phase < 0.5 else RED[2])
        f.put(17, 9, RED[5])
    return p


def watching(trades, locked=False):
    """The screen of a Storage Monitor, for a 20 by 20 face: four corners round the place where
    the mod draws the item, and a line over the amount. A Conversion Monitor `trades`: it has an
    arrow in and an arrow out at the sides. A padlock stands in the corner while it is locked."""
    def p(f):
        _display(f)
        corner = RED[3] if f.phase < 0.5 else RED[2]
        for x, dx in ((4, 1), (15, -1)):
            for y, dy in ((2, 1), (12, -1)):
                if locked and (x, y) == (15, 2):
                    continue
                f.put(x, y, corner)
                f.put(x + dx, y, corner)
                f.put(x, y + dy, corner)
        f.img.fill(2, 14, 16, 1, K[1])
        if trades:
            for x in (1, 16):
                for i, y in enumerate((5, 6, 7, 8, 9)):
                    f.put(x + 2 - abs(i - 2), y, RED[5] if i == 2 else RED[4])
        if locked:
            f.img.fill(16, 1, 3, 1, RED[4])
            f.put(16, 2, RED[4])
            f.put(18, 2, RED[4])
            f.img.fill(16, 3, 3, 2, RED[5])
    return p


def gauges():
    """The Storage Monitor's screen, for a 24 by 16 face: a round dial with a needle, a line
    graph over a grid, and a fill bar along the bottom."""
    def p(f):
        _display(f)
        # The dial: a half ring, lit up to the needle.
        cx, cy = 6.5, 9.0
        fill = 0.62 + 0.05 * math.sin(f.phase * 6.2832)
        for i, j in f.each():
            dx, dy = i - cx, cy - j
            if 4.4 <= math.hypot(dx, dy) < 5.6 and dy >= 0:
                f.put(i, j, RED[3] if 1 - math.atan2(dy, dx) / math.pi <= fill else RED[1])
        ang = math.pi * (1 - fill)
        for k in range(8):
            f.put(int(cx + 0.5 + math.cos(ang) * k * 0.5), int(cy + 0.5 - math.sin(ang) * k * 0.5), RED[5])
        f.img.fill(6, 9, 2, 1, K[5])
        x0, x1, y0, y1 = 14, f.w - 3, 2, 10
        for i in range(x0, x1 + 1):
            for j in range(y0, y1 + 1):
                if (j - y0) % 4 == 0 or i == x0:
                    f.put(i, j, RED[0])
        prev = None
        for i in range(x0 + 1, x1 + 1):
            a = (i / 8.0 + f.phase) * 6.2832
            y = int(round(6 - 2.4 * math.sin(a) - 1.0 * math.sin(2 * a)))
            for yy in range(min(y, y if prev is None else prev), max(y, y if prev is None else prev) + 1):
                f.put(i, yy, RED[3])
            f.put(i, y, RED[4])
            prev = y
        for i in range(2, f.w - 2):
            full = i < 2 + (f.w - 4) * 0.68
            f.put(i, f.h - 4, RED[3] if full else K[1])
            f.put(i, f.h - 3, RED[2] if full else K[1])
    return p


# Cables. Their parts are turned to face all six ways and laid end to end, so these patterns
# are the same read from either end or either edge, and they beat in place, all together.


def _lanes(f, axis):
    """For each pixel: how deep it is from the nearer long edge of the cable, and how far it
    is from the nearer end of the block. An end face gives None for the second."""
    u, v = AX[f.name]
    for i, j in f.each():
        di, dj = min(i, f.w - 1 - i), min(j, f.h - 1 - j)
        if axis not in (u, v):
            yield i, j, min(di, dj), None
        else:
            pos = f.at(i, j)["xyz".index(axis)]
            yield i, j, (dj if axis == u else di), int(min(pos, 16 - pos))


def pulse():
    """The lit thread inside the Glass Cable."""
    def p(f):
        f.img.fill(0, 0, f.w, f.h, mix(RED[2], RED[3], f.beat))
    return p


def tube():
    """The wall of a glass tube along z: two bright edges and almost nothing between."""
    def p(f):
        for i, j, deep, _ in _lanes(f, "z"):
            f.put(i, j, TUBE if deep == 0 else PANE)
    return p


def bead():
    """The glass where tubes meet: bright only at its corners, so no ring shows at an arm."""
    def p(f):
        for i, j in f.each():
            corner = i in (0, f.w - 1) and j in (0, f.h - 1)
            f.put(i, j, TUBE if corner else JOINT)
    return p


def _skin(f, axis, red, seams, ribs):
    """The dark skin of a cable, `seams` being the depths (in pixels from the nearer edge) at
    which a red line runs along it. With no axis it is the skin of a joint: the same colours,
    unbroken, around one small stud."""
    s = SKIN
    for i, j, deep, end in _lanes(f, axis or "z"):
        if end is None or axis is None:
            deep = min(i, j, f.w - 1 - i, f.h - 1 - j)
            left = f.w // 2 - 1 - deep
            c = red if left == 0 else (INK if left == 1 else (mix(s[2], s[3], 0.4) if deep == 0 else s[2]))
        elif deep in seams:
            c = red
        elif deep + 1 in seams or deep - 1 in seams:
            c = INK
        else:
            c = mix(s[2], s[3], 0.7) if deep == 0 else s[2]
            if ribs and end % 4 in (0, 3):
                c = mix(s[3], s[4], 0.5) if deep == 0 else mix(s[2], s[3], 0.75)
        f.put(i, j, c)


def sleeve(axis):
    """The Covered Cable: a plain dark sleeve with one thin red seam along each side."""
    def p(f):
        _skin(f, axis, lamp(f), (4,), False)
    return p


def conduit(axis):
    """The Dense Cable: a ribbed hose with two thin red seams along each side."""
    def p(f):
        _skin(f, axis, lamp(f), (4,), True)
    return p


def _window(f, axis, ribs, lit_lines=False):
    """The skin of a smart cable: a dark window along each side, for the lines that show its
    channels, between two narrow edges of skin. In the world the mod draws the lines; an item
    has some painted on with `lit_lines`."""
    if axis is None:
        _skin(f, None, lamp(f), (), ribs)
        return
    for i, j, deep, end in _lanes(f, axis):
        if end is None:
            deep = min(i, j, f.w - 1 - i, f.h - 1 - j)
        c = mix(SKIN[2], SKIN[3], 0.7) if deep == 0 else (SKIN[2] if deep == 1 else (K[0] if deep == 2 else INK))
        if lit_lines and end is not None and deep in (3, 5):
            c = RED[3]
        if ribs and deep < 2 and end is not None and end % 4 in (0, 3):
            c = mix(SKIN[3], SKIN[4], 0.5)
        f.put(i, j, c)


def track(axis, lit_lines=False):
    """The Smart Cable."""
    def p(f):
        _window(f, axis, False, lit_lines)
    return p


def dense_track(axis, lit_lines=False):
    """The Dense Smart Cable, ribbed like the Dense Cable."""
    def p(f):
        _window(f, axis, True, lit_lines)
    return p


# Energy. It does not beat like the blood does: it holds steady, with a slow ripple through it.
def _ripple(f, at):
    """The light of stored energy at height `at` (0..1) of a column, a soft wave climbing it."""
    return mix(VOLT[2], VOLT[3], 0.5 + 0.5 * math.cos((at - f.phase) * 6.2832))


def charge():
    """The wall of an energy cell: a dark can with a tall window, and in it a stack of lit
    bars, as a battery shows its charge."""
    skin = metal(2)

    def p(f):
        skin(f)
        side = 2 if f.w < 12 else 3
        rows = f.h - 6
        for i, j in f.each():
            if side <= i < f.w - side and 2 <= j < f.h - 2:
                on = side < i < f.w - side - 1 and 0 <= j - 3 < rows and (rows - 1 - (j - 3)) % 3 < 2
                f.put(i, j, _ripple(f, 1 - j / f.h) if on else INK)
    return p


LOOP = (".####....####.",
        "######..######",
        "##..######..##",
        "##...####...##",
        "##...####...##",
        "##..######..##",
        "######..######",
        ".####....####.")
BOLT = (".....###",
        "....###.",
        "...###..",
        "..###...",
        ".#######",
        "#######.",
        "...###..",
        "..###...",
        ".###....",
        "###.....")


def creative(mark):
    """The side of a block that only creative mode has: plain purple with a pale mark."""
    def p(f):
        for i, j in f.each():
            deep = min(i, f.w - 1 - i, j, f.h - 1 - j)
            f.put(i, j, PURPLE[2] if deep < 2 else PURPLE[0] if deep == 2 else PURPLE[1])
        x, y = (f.w - len(mark[0])) // 2, (f.h - len(mark)) // 2
        for j, row in enumerate(mark):
            for i, bit in enumerate(row):
                if bit == "#":
                    f.put(x + i, y + j, PURPLE[3])
    return p


def socket():
    """A power socket: a well with cut corners, and two upright slots, live at the back."""
    skin = metal(3)

    def p(f):
        skin(f)
        half = f.w // 2
        for i, j in f.each():
            x, y = (i - half if i >= half else half - 1 - i), j - half
            d = min(i, j, f.w - 1 - i, f.h - 1 - j)
            corner = min(i, f.w - 1 - i) + min(j, f.h - 1 - j)
            if d >= 2 and corner >= 6:
                f.put(i, j, K[0] if d == 2 or corner == 6 else K[1])
            if 2 <= x <= 3 and -4 <= y < 4:
                f.put(i, j, _ripple(f, -y / 8.0))
    return p


def porcelain():
    """The rib of an insulator: pale and plain, darker at its lower edge."""
    def p(f):
        for i, j in f.each():
            f.put(i, j, VOLT[1] if j == f.h - 1 and f.h > 1 else mix(VOLT[1], VOLT[2], 0.6))
    return p


def brick():
    """Dark firebrick in courses, two pixels to a course."""
    def p(f):
        for i, j in f.each():
            row = j // 4
            joint = j % 4 == 3 or (i + row % 2 * 4) % 8 == 7
            tone = 0.5 * noise((i + row % 2 * 4) // 8, row, f.w)
            f.put(i, j, K[1] if joint else mix(K[2], K[3], tone))
    return p


def winding(axis):
    """A coil: fine turns of wire round `axis`, with light running between them."""
    def p(f):
        u, v = AX[f.name]
        for i, j in f.each():
            k = i if axis == u else j
            f.put(i, j, (K[4], K[2], lamp(f), K[2])[k % 4])
    return p


def fire():
    """The inside of a firebox: a bed of coals with flames standing on it."""
    def p(f):
        for i, j in f.each():
            up = f.h - 1 - j
            a = i * 0.9 + len(f.name)
            tall = f.h * (0.62 + 0.2 * math.sin(a * 1.3 + f.phase * 6.2832) + 0.16 * math.sin(a * 2.9 - f.phase * 12.5664))
            if up < 2:
                c = mix(RED[1], RED[4], noise(i, up, 5 + (f.frame // 2) % 2))
            elif up < tall * 0.45:
                c = VOLT[3]
            elif up < tall * 0.72:
                c = RED[4]
            elif up < tall:
                c = RED[3]
            else:
                c = RED[0]
            f.put(i, j, c)
    return p


def trace():
    """The wall of the Passive Generator: a small screen with one steady pulse running across
    it, over and over."""
    skin = metal(3)
    beat = (0, 0, -1, 0, 1, -5, 3, 0, 0, 0)

    def p(f):
        skin(f)
        top, base = 3, 10
        f.img.fill(1, top, f.w - 2, 11, INK)
        for i, y in enumerate(beat):
            old = (f.phase - i / 10.0) % 1.0
            c = mix(VOLT[3], VOLT[1], min(1.0, old * 1.4))
            for yy in range(min(y, 0), max(y, 0) + 1):
                if yy == y or i in (5, 6):
                    f.put(i + 1, base + yy, c)
    return p


def panel():
    """The face of a Casing: a flat plate, a fine groove and a bolt in each corner."""
    skin = plate(2, groove=7)

    def p(f):
        skin(f)
        for x in (3, f.w - 5):
            for y in (3, f.h - 5):
                f.img.fill(x, y, 2, 2, K[3])
                f.put(x, y, K[5])
    return p


def keys():
    """A deck of small keys, a few of them lit."""
    def p(f):
        f.img.fill(0, 0, f.w, f.h, K[1])
        for i, j in f.each():
            if i % 2 == 1 and j % 2 == 1 and i < f.w - 1:
                f.put(i, j, RED[3] if noise(i, j, 4) > 0.86 else K[4])
    return p
