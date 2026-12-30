"""The items of chip making and their icons.

They are one family. A design is the same picture in the same colour on its mask, on its die and on its finished circuit,
and on the wafers in a fabrication line, see `SIGNS` and `ACCENTS` in wafers.py. What they are shows in their outline: a
mask is a wide plate of dark glass in a frame of bright steel, with a grip on either side, a die a small bare chip, and a
circuit that die in a dark package with gold pins. What needs Projection optics has two layers, each in the colour of its
design, a frame of gold instead of steel, and more pins, closer together. Everything is even from left to right and from top to bottom, so nothing
sits off the middle.
"""
import math

from . import paint as P
from . import wafers as W

CONTACT = (("logic", "Logic"), ("memory", "Memory"), ("routing", "Routing"), ("interface", "Interface"), ("power", "Power"), ("sensor", "Sensor"))
# Dark glass from its upper left to its lower right, and a streak on it.
GLASS, STREAK = ((44, 58, 80), (18, 25, 38)), (74, 94, 124)
# The frame of a mask, its bright outer edge and the slope inside it, and its grips.
FRAME, SLOPE, GRIP = ((214, 223, 238), (112, 121, 143)), ((142, 152, 176), (66, 74, 94)), ((150, 160, 184), (70, 78, 98))
# Dies of two layers: the design of the first (a) and of the second (b), and where one sees them.
FINE = {
    "radio": ("radio", "power", ["a......a", "aa....aa", ".aa..aa.", "..aaaa..", "...aa...", ".b.aa.b.", ".b.aa.b.", "..aaaa.."]),
    "dense_memory": ("memory", "routing", ["aa.bb.aa", "aa.bb.aa", "...bb...", "bbbbbbbb", "bbbbbbbb", "...bb...", "aa.bb.aa", "aa.bb.aa"]),
    "processor": ("logic", "memory", ["b.a..a.b", "b.a..a.b", "aaaaaaaa", "..abba..", "..abba..", "aaaaaaaa", "b.a..a.b", "b.a..a.b"]),
}
PROJECTION = (("radio", "Radio Die", "Radio Circuit"), ("dense_memory", "Dense Memory Die", "Dense Memory"), ("processor", "Advanced Processor Die", "Advanced Processor"))
RIM = (240, 196, 104), (176, 126, 52), (104, 72, 28)
GOLD = P.mix(P.VOLT[2], (232, 186, 96), 0.7), (150, 112, 52)
# Raw silicon is darker and bluer than what is polished.
STONE = [(38, 42, 56), (62, 69, 90), (92, 101, 128), (130, 141, 172), (184, 196, 222)]
METAL = [(74, 82, 104), (112, 122, 148), (150, 162, 188), (214, 222, 238)]
ACID = [(42, 71, 20), (74, 127, 34), (118, 189, 58), (164, 232, 92), (220, 255, 166)]


def _icon(colour):
    """A picture from the colour of every pixel, or `None` where there is nothing."""
    return lambda: [[P.rgba(c) if (c := colour(x, y)) else None for x in range(16)] for y in range(16)]


def _sign(design, x, y, ground, fine=False, top=1.12, foot=0.86):
    """The pixel of a design, that fades a little towards its foot, or `ground` where it has none."""
    if design and 4 <= x < 12 and 4 <= y < 12:
        gain = top + (foot - top) * (y - 4) / 7
        if fine:
            first, second, rows = FINE[design]
            c = rows[y - 4][x - 4]
            return ground if c == "." else W.accent(first if c == "a" else second, gain)
        if W.SIGNS[design][y - 4][x - 4] == "#":
            return W.accent(design, gain)
    return ground


def mask(design=None):
    def colour(x, y):
        a, b, t = min(x, 15 - x), min(y, 15 - y), (x + y) / 30
        if a == 0:
            return P.mix(*GRIP, t) if b >= 5 else None
        edge = min(a, b) - 1
        if edge < 0 or a == b == 1:
            return None
        if edge < 2:
            return P.mix(*(SLOPE if edge else FRAME), t)
        streak = not design and x + y in (14, 15, 16)
        return _sign(design, x, y, STREAK if streak else P.mix(*GLASS, t))
    return _icon(colour)


def die(design, fine=False):
    def colour(x, y):
        edge = min(x - 3, y - 3, 12 - x, 12 - y)
        if edge < 0:
            return None
        if edge == 0:
            if fine:
                return RIM[1] if 12 in (x, y) else RIM[0]
            return METAL[0] if 12 in (x, y) else METAL[1]
        return _sign(design, x, y, (24, 28, 40), fine)
    return _icon(colour)


def circuit(design=None, fine=False):
    """Without a design it is a Chip Carrier: the package with nothing in it but the contacts."""
    def colour(x, y):
        a, b = min(x, 15 - x), min(y, 15 - y)
        if a < 2 or b < 2:
            # Pins two pixels long, four on every side.
            return GOLD[0 if x < 2 or y < 2 else 1] if max(a, b) in ((3, 5, 7) if fine else (3, 6)) and min(a, b) < 2 else None
        edge = min(a, b) - 2
        if edge == 0:
            light, dark = RIM[:2] if fine else (P.K[4], P.K[2])
            return light if x == 2 or y == 2 else dark
        if edge == 1:
            return P.K[2] if design else P.K[1]
        if design:
            return _sign(design, x, y, P.INK, fine)
        # The well: shadow under its upper edge, and a contact in every corner.
        return GOLD[1] if a in (5,) and b in (5,) else P.INK if edge == 2 and (x == 4 or y == 4) else P.K[0]
    return _icon(colour)


def silicon():
    """A broken piece of raw silicon: hard faces round a ridge, each with one tone."""
    rim = [(4.2, 2.6), (9.4, 1.2), (13.6, 4.8), (14.8, 10.2), (10.4, 14.0), (4.6, 13.8), (1.2, 8.6)]
    top, low, tones = (6.6, 6.2), (9.6, 9.4), (4, 3, 2, 0, 0, 1, 3)
    faces = [((rim[k], rim[(k + 1) % 7], low if k in (2, 3, 4) else top), STONE[tones[k]]) for k in range(7)]
    faces += [((rim[2], low, top), STONE[2]), ((rim[5], top, low), STONE[1])]

    def within(p, corners):
        ways = [(b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) for a, b in zip(corners, corners[1:] + corners[:1])]
        return all(w >= -0.01 for w in ways) or all(w <= 0.01 for w in ways)
    return _icon(lambda x, y: next((c for corners, c in faces if within((x + 0.5, y + 0.5), corners)), None))


def boule():
    """A grown crystal: a polished rod with a pointed top that hung on its seed."""
    half = [0, 1, 1, 2, 3, 4, 4, 4, 4, 4, 4, 4, 4, 4, 3, 0]

    def colour(x, y):
        h = half[y]
        if not 8 - h <= x < 8 + h:
            return None
        t = (x - 8 + h + 0.5) / (2 * h)
        c = METAL[3] if h > 2 and 0.2 < t < 0.33 else P.mix(METAL[2], METAL[0], t)
        return P.lit(c, 0.8) if y == 14 else P.lit(c, 1.12) if h < 4 else c
    return _icon(colour)


def wafer(ramp=METAL):
    """A polished slice of it, with a flat edge below and a sheen across."""
    def colour(x, y):
        a, b = x - 7.5, y - 8
        far = math.hypot(a, b)
        if far > 7.3 or y > 14:
            return None
        if far > 6.3 or y == 14:
            return P.mix(ramp[3], ramp[2], (x + y) / 30)
        return P.mix(ramp[1], ramp[2], round(4 * (0.5 + 0.5 * math.cos((a + b) * 0.62))) / 4)
    return _icon(colour)


def etchant():
    """A flask of acid."""
    rows = ["", "      5555", "      4333", "       54", "       53", "      5..3", "     5....3", "    5.dddd.3", "    5cccccc3", "   5cccccccc3", "   5cccccbbb3", "   5bbbbbbbb3", "   5bbbbbaaa3", "    43333332", "", ""]
    keys = {**{str(k): P.K[k] for k in range(6)}, "a": ACID[1], "b": ACID[2], "c": ACID[3], "d": ACID[4], ".": (150, 172, 178, 80)}
    return _icon(lambda x, y: keys.get(rows[y].ljust(16)[x]))


def optics():
    """Lenses in a ring of gold, one in the other, as they lie on the Mask Writer."""
    def colour(x, y):
        a, b = x - 7.5, y - 7.5
        far, t = math.hypot(a, b), (x + y) / 30
        if far > 7.4:
            return None
        if far > 6.4:
            return P.mix(RIM[0], RIM[2], t)
        if far > 5.5:
            return P.mix(RIM[2], RIM[1], t)
        if 2.8 < far < 3.9:
            return P.mix(RIM[0], RIM[1], t)
        glass = P.mix((150, 226, 250), (26, 78, 112), min(1, far / 5 if far > 3 else 0.12 + t * 0.75))
        return (244, 252, 255) if (x, y) in ((6, 6), (6, 7), (7, 6)) else glass
    return _icon(colour)


# path, display name, painter. The Logic Circuit is `lattice`, which was there before the others.
LOGIC = circuit("logic")
ITEMS = ([("silicon", "Silicon", silicon()), ("silicon_boule", "Silicon Boule", boule()), ("silicon_wafer", "Silicon Wafer", wafer()), ("etchant", "Etchant", etchant()),
          ("chip_carrier", "Chip Carrier", circuit()), ("blank_mask", "Blank Mask", mask())]
         + [("mask_" + path, name + " Mask", mask(path)) for path, name in CONTACT]
         + [("die_" + path, name + " Die", die(path)) for path, name in CONTACT]
         + [("circuit_" + path, name + " Circuit", circuit(path)) for path, name in CONTACT[1:]]
         + [("optics_projection", "Projection Optics", optics()), ("quartz_wafer", "Quartz Wafer", wafer(W.QUARTZ)), ("mask_radio", "Radio Mask", mask("radio"))]
         + [("die_" + path, name, die(path, True)) for path, name, _ in PROJECTION]
         + [("circuit_" + path, name, circuit(path, True)) for path, _, name in PROJECTION])
