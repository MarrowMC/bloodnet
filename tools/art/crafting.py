"""The look of autocrafting: the Pattern Provider and the blocks of a crafting CPU.

The blocks of a CPU are one machine. A strong steel frame with a red thread in it, like the one in our cables,
runs once round the whole box, and inside it the skin goes on from block to block: dark plates with light in
the seams between them. Every seam crosses the edge of a block at the same places and in the same pale colour,
and takes on the colour of its block further in, so any two blocks fit and no colour ever changes at an edge.
What a block does lies in its middle:

    Crafting Unit       plain plates. Some of them are one piece with a plate of the next block, in one of
                        six ways that the game picks by the place, so that a wall of them has no pattern
    Crafting Storage    a bank of five bars, one lit for each size from 1k to 256k, in colours that go from mint
                        to violet blue, as on the Controller
    Co-Processing Unit  a chip whose pins end in the seams round it, in a pale rose
    Crafting Monitor    a screen. What is on it is drawn by the mod (monitor_draw.blood)

A block that is not part of a finished CPU has all twelve edges of the frame, and its lights are out. They are
out as well while the CPU has no energy: a dark one is all steel, with a trace of colour left in the lights.

A face is put together from two models that are built facing north: the panel of the block, and the frame on
those of its edges where the CPU ends. All of it is real: seams, windows and chips have their depth.
"""
import math

from . import controller as CT
from . import paint as P
from .model import Model

M2 = P.metal(2)

# ---------------------------------------------------------------- crafting CPUs
# Depths in pixels: the frame stands out furthest, then the plates, and light lies at the bottom of the seams.
RAISED, PLATE, SEAM = 0.25, 0.75, 1.75
# How far a light on a plate stands out of it.
PROUD = 0.1
# Width of the frame, and where the seams run: just inside of it.
RIM = 2
NEAR, FAR = (RIM, RIM + 1), (15 - RIM, 16 - RIM)
STEEL = [(118, 126, 146), (84, 90, 107), (66, 71, 86), (30, 32, 40)]
SKIN, EDGE, SHADE, PIT = (41, 44, 54), (74, 80, 97), (50, 54, 66), (20, 21, 28)
# The thread in the frame, lit and dark.
THREAD = {True: (186, 36, 50), False: (62, 28, 34)}
# Lights by hue in degrees, brightness and strength, see `controller.colour`. COMMON is what all seams have at
# the edge of a block.
COMMON = (236, 0.64, 0.05)
LIGHTS = {"unit": (238, 0.53, 0.035), "helper": (356, 0.71, 0.115), "monitor": (236, 0.60, 0.05), "off": (238, 0.34, 0.02),
          0: (172, 0.80, 0.125), 1: (199, 0.78, 0.125), 2: (226, 0.76, 0.125), 3: (253, 0.74, 0.13), 4: (280, 0.72, 0.14)}
# Pictures and game ticks for each, while the lights are on. The game blends each into the next.
FRAMES = {True: (16, 6), False: (1, 1)}
OUT, RIGHT, LEFT, BELOW, ABOVE = (0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)
# The four seams round the middle of a block, and those a Crafting Unit has: two, in one of six ways.
ALL = "ltrb"
WAYS = "tb", "lr", "lt", "br", "tr", "bl"


def _rgb(c):
    return P.rgba(tuple(int(min(255, max(0, x)) + 0.5) for x in c))


def light(kind, on, u, v, phase, gain=0.0):
    """The light at a place of a face: that of the block in its middle, the common one at its edge. A soft
    wave of brightness runs across the whole machine."""
    t = min(1.0, max(0.0, (8 - max(abs(u - 8), abs(v - 8))) / 4))
    c = P.mix(_rgb(CT.colour(*COMMON)), _rgb(CT.colour(*LIGHTS[kind])), t * t * (3 - 2 * t))[:3]
    if not on:
        grey = sum(c) / 3
        return _rgb([(grey * 0.7 + x * 0.3) * 0.33 for x in c])
    return _rgb([x * (1 + gain + 0.07 * math.cos(math.tau * (phase - (u + v) / 16))) for x in c])


class Side:
    """One face of a block while it is built. Everything on it is given as one looks at it: from the left and
    from the top, and how deep it lies."""

    def __init__(self, m, face):
        self.m, self.face = m, face

    def put(self, rect, top, low, paint, sides=(OUT,), glow=False):
        """A block that stands in the face, with `paint(u, v, depth, phase)` on the given sides. Only what glows
        changes with the time."""
        def p(f):
            phase = f.phase if glow else 0.0
            for i, j in f.each():
                at = f.at(i, j)
                f.put(i, j, _rgb(paint(*CT.flat(self.face, at), CT.depth(self.face, at), phase)[:3]))
        CT._block(self.m, self.face, *rect, top, low, p, sides, shade=not glow, glow=glow)


def frame(side, joined, on):
    """The frame on the edges of a face where the CPU ends."""
    tones = STEEL[0], STEEL[1], THREAD[on], STEEL[3]

    def front(u, v, d, phase):
        far = [r for e, r in zip("lrtb", (u, 16 - u, v, 16 - v)) if e not in joined]
        return tones[int(min(far) * 2)]

    def wall(u, v, d, phase):
        return P.mix(STEEL[3], P.INK, min(1.0, d / SEAM))
    left, right = (0 if e in joined else RIM for e in "lr")
    for e, rect, way in (("l", (0, 0, RIM, 16), RIGHT), ("r", (16 - RIM, 0, 16, 16), LEFT),
                         ("t", (left, 0, 16 - right, RIM), BELOW), ("b", (left, 16 - RIM, 16 - right, 16), ABOVE)):
        if e not in joined:
            side.put(rect, 0, SEAM, front)
            side.put(rect, 0, SEAM, wall, (way,))


def plate(side, rect, kind, on, top=PLATE, low=SEAM, skin=SKIN):
    """A dark plate with a machined edge, whose sides catch the light from below. At the edge of the block it has
    neither, as it goes on in the next one."""
    u0, v0, u1, v1 = rect

    def front(u, v, d, phase):
        upper = min(u - u0 if u0 > 0 else 9, v - v0 if v0 > 0 else 9)
        lower = min(u1 - u if u1 < 16 else 9, v1 - v if v1 < 16 else 9)
        return EDGE if upper < 0.5 else SHADE if lower < 0.5 else P.lit(skin, 1.08 - 0.01 * v)

    def wall(u, v, d, phase):
        return P.mix(PIT, light(kind, on, u, v, phase), 0.5 * min(1.0, (d - top) / (low - top)) if on else 0.1)
    side.put(rect, top, low, front)
    walls = [way for way, there in ((LEFT, u0 > 0), (RIGHT, u1 < 16), (ABOVE, v0 > 0), (BELOW, v1 < 16)) if there]
    side.put(rect, top, low, wall, walls, glow=on)


def lamp(side, rect, kind, on, top, low=None, sides=(OUT,), gain=0.0):
    side.put(rect, top, low or top + 1, lambda u, v, d, phase: light(kind, on, u, v, phase, gain), sides, glow=on)


def seams(side, kind, on, has=ALL):
    """The seams, the plates between them, and in the middle one plate that covers every inner seam not in `has`."""
    lamp(side, (0, 0, 16, 16), kind, on, SEAM)
    strips = (0, NEAR[0]), (NEAR[1], FAR[0]), (FAR[1], 16)
    for v0, v1 in strips:
        for u0, u1 in strips:
            if (u0, v0) != (NEAR[1], NEAR[1]):
                plate(side, (u0, v0, u1, v1), kind, on)
    return tuple(inner if e in has else outer for e, inner, outer in zip(ALL, (NEAR[1],) * 2 + (FAR[0],) * 2, (NEAR[0],) * 2 + (FAR[1],) * 2))


def unit(side, on, way=None):
    plate(side, seams(side, "unit", on, ALL if way is None else WAYS[way]), "unit", on)


def storage(size):
    def panel(side, on, way=None):
        u0, v0, u1, v1 = seams(side, size, on)
        # The bank stands in a window in the plate.
        for rect in ((u0, v0, u1, 4), (u0, 12, u1, v1), (u0, 4, 4, 12), (12, 4, u1, 12)):
            plate(side, rect, size, on)
        side.put((4, 4, 12, 12), SEAM - 0.25, SEAM, lambda *_: PIT)
        for k in range(5):
            v = 10.5 - 1.5 * k
            lit = k <= size
            lamp(side, (4.5, v, 11.5, v + 1), size if lit else "off", on and lit, PLATE, SEAM)
            lamp(side, (4.5, v, 11.5, v + 1), size if lit else "off", on and lit, PLATE, SEAM, (ABOVE, BELOW), gain=-0.5)
    return panel


def helper(side, on, way=None):
    plate(side, seams(side, "helper", on), "helper", on)
    for k in range(4):
        a = 5.5 + 1.5 * k
        for rect in ((a, 3, a + 0.5, 5.5), (a, 10.5, a + 0.5, 13), (3, a, 5.5, a + 0.5), (10.5, a, 13, a + 0.5)):
            lamp(side, rect, "helper", on, PLATE - PROUD)
    plate(side, (5.5, 5.5, 10.5, 10.5), "helper", on, RAISED, PLATE, SHADE)
    lamp(side, (6.5, 6.5, 9.5, 9.5), "helper", on, RAISED - PROUD, gain=0.1)


def monitor(side, on, way=None):
    seams(side, "monitor", on)
    bezel, glass = (2, 2, 14, 14), (3, 3, 13, 13)

    def rim(u, v, d, phase):
        far = min(u - 2, v - 2, 14 - u, 14 - v)
        return EDGE if far < 0.5 else STEEL[2]

    def face(u, v, d, phase):
        a, b = min(u - 3, 13 - u), min(v - 3, 13 - v)
        if 0.5 < min(a, b) < 1 and max(a, b) < 2.5:
            return THREAD[on]
        return P.lit((13, 15, 22) if on else (11, 12, 16), 1.25 - 0.05 * v)
    for rect in ((2, 2, 14, 3), (2, 13, 14, 14), (2, 3, 3, 13), (13, 3, 14, 13)):
        side.put(rect, RAISED, SEAM, rim)
    side.put(bezel, RAISED, SEAM, lambda *_: STEEL[3], (RIGHT, LEFT, ABOVE, BELOW))
    for rect, way in (((2, 3, 3, 13), RIGHT), ((13, 3, 14, 13), LEFT), ((3, 2, 13, 3), BELOW), ((3, 13, 13, 14), ABOVE)):
        side.put(rect, RAISED, PLATE, lambda *_: PIT, (way,))
    side.put(glass, PLATE, SEAM, face, glow=on)


PANELS = {"cortex": unit, "co_processor": helper, "crafting_monitor": monitor,
          **{f"craft_storage_{size}": storage(n) for n, size in enumerate(("1k", "4k", "16k", "64k", "256k"))}}


def _model(name, on):
    m = Model(name, frames=FRAMES[on][0], frametime=FRAMES[on][1], ppu=2)
    m.blend = on
    return m


def panels(path, on):
    """The panel of a block, facing north: one or more, of which the game picks one by the place."""
    out = []
    for way in range(len(WAYS)) if path == "cortex" else (None,):
        out.append(_model(path, on))
        PANELS[path](Side(out[-1], "north"), on, way)
    return out


def frames(on):
    """The frame of a face that looks north, by the edges beyond which the CPU goes on."""
    out = {}
    for joined in CT.JOINED:
        if len(joined) < 4:
            out[joined] = Model("cpu_frame", ppu=2)
            frame(Side(out[joined], "north"), joined, on)
    return out


def whole(path):
    """A block on its own with its lights on, as it is shown in the hand. There they hold still."""
    m = Model(path, ppu=2)
    for face in CT.FACES:
        PANELS[path](Side(m, face), True)
        frame(Side(m, face), "", True)
    return m


