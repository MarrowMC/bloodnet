"""The Pattern Provider and the Assembler: two machines in the frame of the Interface.

A Provider has a hatch on every side: four mint plates round a small light. Where it does not send
to, the hatch is shut and its plates are steel. An Assembler is a dark room with a window on every
side; the mod shows what it makes in the middle, and lights the line round the windows while it works.

A side is drawn in its own directions: `u` and `v` run along it and `d` into the block.
"""
import math

from . import paint as P
from .model import Model

SIDES = ("north", "south", "west", "east", "up", "down")
FRAMES, TICKS = 8, 3
# The mint end of the Controller's colours; the Interface has the blue one.
MINT = [(18, 62, 56), (34, 116, 102), (76, 182, 152), (158, 236, 206)]
STEEL = [P.K[1], P.K[2], P.K[3], P.K[4]]
# The line round a window, and what is left of it while nothing is made.
LINE, LINE_OFF = (140, 232, 200), (44, 76, 72)
# Where the band round an opening ends, and how far in the walls of the Assembler's room are.
EDGE, ROOM = 3, 2


def _solid(c):
    return P.flat(P.rgba(c))


def _fade(a, b, t):
    return P.mix(a, b, max(0.0, min(1.0, t)))


def _spot(f, i, j):
    """Where pixel (i, j) lies on its side of the block."""
    x, y, z = f.at(i, j)
    return (z, y) if f.name in ("west", "east") else (x, z) if f.name in ("up", "down") else (x, y)


def _put(m, side, a, b, front=None, rim=None, back=None, **more):
    """Adds a box from `a` to `b`, each (u, v, d) as seen on `side`. `front` paints what looks out,
    `rim` the four narrow sides, or a dict of those of them that show, and `back` what looks in."""
    axis = {"north": 2, "south": 2, "west": 0, "east": 0, "up": 1, "down": 1}[side]
    deep = side in ("south", "east", "up")

    def corner(p):
        out = [p[0], p[1]] if axis != 0 else [p[1], p[0]]
        out.insert(axis, 16 - p[2] if deep else p[2])
        return out
    p, q = corner(a), corner(b)
    lo, hi = tuple(map(min, p, q)), tuple(map(max, p, q))
    names = {"u0": "west", "u1": "east", "v0": "down", "v1": "up"}
    if axis == 0:
        names = {"u0": "north", "u1": "south", "v0": "down", "v1": "up"}
    elif axis == 1:
        names = {"u0": "west", "u1": "east", "v0": "north", "v1": "south"}
    paint = {side: front, SIDES[SIDES.index(side) ^ 1]: back}
    for end, name in names.items():
        paint[name] = rim.get(end) if isinstance(rim, dict) else rim
    shown = {name: painter for name, painter in paint.items() if painter}
    m.box(lo, hi, shown, only="".join(name[0] for name in shown), **more)


def _frame(m):
    """The twelve bars of the Interface's cube."""
    for u in (0, 15):
        for v in (0, 15):
            m.box((0, u, v), (16, u + 1, v + 1), P.metal(3))
            m.box((u, 1, v), (u + 1, 15, v + 1), P.metal(3), skip="ud")
            m.box((u, v, 1), (u + 1, v + 1, 15), P.metal(3), skip="ns")
    return m


def _band(m, side, deep, inner, line=None):
    """The dark band between the frame and the opening, a little darker towards it, and the edge of
    the opening, which goes back to `deep`. `line` is a thin line two pixels in."""
    def paint(f):
        for i, j in f.each():
            u, v = _spot(f, i, j)
            d = min(u, v, 16 - u, 16 - v)
            f.put(i, j, P.rgba(line if line and 2 < d < 2.5 else _fade(P.K[2], P.K[0], (d - 1) / 2)))
    far = 16 - EDGE
    _put(m, side, (1, 1, 1), (15, EDGE, deep), paint, {"v1": inner})
    _put(m, side, (1, far, 1), (15, 15, deep), paint, {"v0": inner})
    _put(m, side, (1, EDGE, 1), (EDGE, far, deep), paint, {"u1": inner})
    _put(m, side, (far, EDGE, 1), (15, far, deep), paint, {"u0": inner})


# ---------------------------------------------------------------- the Provider
def _plate(tones):
    """A quarter of the hatch: brighter towards the light in the middle and towards the top, with a
    thin bright edge on the outside."""
    def p(f):
        for i, j in f.each():
            u, v = _spot(f, i, j)
            out = max(abs(u - 8), abs(v - 8))
            c = tones[3] if out > 4.5 else _fade(tones[2], tones[1], (out - 2) / 3)
            f.put(i, j, P.rgba(P.lit(c, 1.05 - 0.1 * (13 - v) / 10)))
    return p


def _heart(f):
    """The light in the middle of an open hatch, with a very soft pulse."""
    for i, j in f.each():
        rim = min(i, j, f.w - 1 - i, f.h - 1 - j) == 0
        c = MINT[0] if rim else P.lit(P.mix(MINT[2], MINT[3], 0.7), 1.0 + 0.07 * math.cos(math.tau * f.phase))
        f.put(i, j, P.rgba(c))


def _hatch(m, side, is_open, near, far, light):
    """Four plates that stand `near` pixels in, over a floor at `far`, and the light `light` pixels in.
    The floor has some depth, since the game draws no box of a part without any."""
    tones, gap, hole = (MINT, 0.5, 2) if is_open else (STEEL, 0.25, 0)
    _put(m, side, (EDGE, EDGE, far), (16 - EDGE, 16 - EDGE, far + 0.25), _solid(P.INK))
    for left in (True, False):
        for low in (True, False):
            for u0, v0, u1, v1 in ((hole, gap, 5, hole), (gap, hole, 5, 5)) if hole else ((gap, gap, 5, 5),):
                u = (8 - u1, 8 - u0) if left else (8 + u0, 8 + u1)
                v = (8 - v1, 8 - v0) if low else (8 + v0, 8 + v1)
                _put(m, side, (u[0], v[0], near), (u[1], v[1], far), _plate(tones), _solid(tones[0]))
    if is_open:
        _put(m, side, (6.5, 6.5, light), (9.5, 9.5, far), _heart, _solid(MINT[0]), shade=False)


def _side(m, side, is_open):
    _band(m, side, 2.5, _solid(P.K[0]))
    _hatch(m, side, is_open, 0.5, 2.5, 1.5)
    return m


def provider():
    """The Pattern Provider with every side open, as it is shown in the hand."""
    m = _frame(Model("pattern_provider", FRAMES, TICKS, 2))
    for side in SIDES:
        _side(m, side, True)
    return m


def provider_frame():
    return _frame(Model("pattern_provider_frame", FRAMES, TICKS, 2))


def provider_side(is_open):
    """One side of the Provider, facing north, which it sends to or not."""
    return _side(Model("pattern_provider_" + ("open" if is_open else "shut"), FRAMES, TICKS, 2), "north", is_open)


def flat_provider(m):
    """The flat Provider: the open hatch in a thin frame, and a step behind it whose mint edge shows
    from all round when the hatch itself is against a machine. The light covers a small box that every
    cable with parts has in this place."""
    for a, b in (((2, 2), (14, 3)), ((2, 13), (14, 14)), ((2, 3), (3, 13)), ((13, 3), (14, 13))):
        m.box((*a, 0), (*b, 1), P.metal(3))
    _hatch(m, "north", True, 0.25, 0.75, 0.125)
    m.box((3, 3, 1), (13, 13, 2), {"south": P.metal(2), "*": _solid(MINT[2])}, skip="n")
    m.box((4.5, 4.5, 2), (11.5, 11.5, 3), {"south": P.stud(3), "*": P.metal(3)}, skip="n")
    return m


# ---------------------------------------------------------------- the Assembler
def _wall(grid):
    """A wall of the room, dark and darker to its middle. The floor has the nine squares of a
    crafting `grid`."""
    def p(f):
        far = f.w - 1
        for i, j in f.each():
            d = min(i, j, far - i, far - j)
            c = P.K[2] if d == 1 else _fade(P.K[1], P.INK, d / 8)
            if grid and d >= 5:
                c = P.K[1] if (i - 5) % 5 == 4 or (j - 5) % 5 == 4 else P.K[2]
            f.put(i, j, P.rgba(c))
    return p


def assembler():
    """The Assembler, empty. Each wall of its room shows on the inside only, so that one looks past
    the near ones through the windows."""
    m = _frame(Model("workcell", 1, 1, 2))
    lo, hi = ROOM, 16 - ROOM
    for side in SIDES:
        _band(m, side, ROOM, _solid(P.K[2]), LINE_OFF)
        _put(m, side, (lo, lo, lo), (hi, hi, lo), back=_wall(side == "down"), shade=False)
    return m


def assembler_port():
    """What closes a window where something is plugged in: a plate, with a socket on the outside."""
    m = Model("workcell_port", 1, 1, 2)
    deep = ROOM + 0.25  # just in front of the wall of the room
    m.box((EDGE, EDGE, 1), (16 - EDGE, 16 - EDGE, deep), P.plate(1), only="ns")
    m.box((5, 5, 0), (11, 11, 1), {"north": P.stud(3), "*": P.metal(3)}, skip="s")
    return m


def assembler_light():
    """The line round every window, as the mod draws it while the Assembler works. It lies just over
    the painted one and has some depth, since the game draws no box without any."""
    m = Model("workcell_light", 1, 1, 2)
    a, b, d = 2, 2.5, 0.85
    for side in SIDES:
        for lo, hi in (((a, a), (16 - a, b)), ((a, 16 - b), (16 - a, 16 - a)), ((a, b), (b, 16 - b)), ((16 - b, b), (16 - a, 16 - b))):
            _put(m, side, (*lo, d), (*hi, 1), _solid(LINE))
    return m
