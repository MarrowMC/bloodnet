"""The Controller: a block of dark steel with fine circuits on it, and colour that flows through them.

The circuits follow the machine that the blocks form together. Every block has a core in a ring. A thick
trunk joins the cores of blocks that touch, a thick line runs once round the outline of the whole machine,
and thin traces fill the space between. So a side that touches another Controller has no frame and all lines
run through it, and at a free side they turn along the frame: nothing ends at an edge.

Each face is put together from four quarters, and a quarter only needs to know whether the block goes on
beyond its two outer edges. Every line meets an edge at the same place whatever lies beyond the corner, so
any two quarters fit.

Lines are flat and solid with sharp edges. While the network runs, the colour is one smooth field that lies
over all of them, never a colour for each line, so it only ever changes gradually; a soft light sweeps
across the whole machine. Red is not one of the colours: red that swells and fades is a fault. Without power
the lines are plain steel.

The steel lies a quarter of a pixel deep; the frame and the lines stand on it. In a few small places it is
open, and one looks down into the machine: the core stands at the bottom of a shaft inside its ring, and every
trunk crosses a slot with another line far below it. These are real holes, not drawn ones, so what lies in them
moves against the surface as one walks past. From straight ahead nothing in them breaks the circuits.
"""
import math

from . import paint as P
from .model import Model

# The sides of a face as one looks at it, in the order of the bits of a set of joined sides.
EDGES = "lrtb"
JOINED = tuple("".join(e for k, e in enumerate(EDGES) if n >> k & 1) for n in range(16))
RUN, OFF, FAULT = "run", "off", "fault"
FACES = ("north", "south", "west", "east", "up", "down")
DEEP = 0.25
# The floor of the openings, and the top of the core that stands in the middle one.
FLOOR, STAND = 4.25, 2.25
# Number of pictures and game ticks for each. The game blends each picture into the next.
FRAMES = {RUN: (32, 6), OFF: (1, 1), FAULT: (12, 2)}
# How many times the light sweeps across a block while the colour goes round once.
WAVES = 4
# The colours swing between mint and violet blue: the middle of that stretch of the colour wheel and how far
# to each side it goes, in degrees. Warm colours are left out: they come close to the red of a fault.
HUES = 224, 52
# How many degrees the colour in the middle of a block is away from the one at its edge, for each of the
# pictures the game chooses from by the place of the block.
AHEAD = 20, -20
STEEL = ((104, 112, 132), (66, 71, 86))
GROUND = (18, 19, 25)

# The upper left quarter of a face, in half pixels from the outer corner (0, 0) to the middle (15, 15); the
# other three are its mirror images. Each line is given by its corners.
#   thick lines: the outline at 4 and 5, the trunk at 15 (two wide with its image)
#   thin lines:  a trace at 8 that steps aside, the ring at 12 and the pair beside the trunk
# What crosses an edge must be the same in all quarters that can meet there, and every line starts and ends
# at another one.
RING = ((12, 15), (12, 12), (15, 12)),
# Both edges free: everything turns the corner.
CORNER = ((((4, 15), (4, 4), (15, 4)), ((5, 15), (5, 5), (15, 5)), ((15, 9), (15, 11)), ((9, 15), (11, 15))),
          RING + (((8, 15), (8, 8), (15, 8)), ((8, 13), (10, 13), (10, 10), (13, 10), (13, 8)), ((6, 11), (7, 11)), ((11, 6), (11, 7))))
# The block goes on above: everything runs up.
SIDE = ((((4, 15), (4, 0)), ((5, 15), (5, 0)), ((15, 11), (15, 0)), ((9, 15), (11, 15))),
        RING + (((8, 15), (8, 8), (10, 8), (10, 3), (8, 3), (8, 0)), ((12, 12), (12, 0)), ((12, 10), (10, 10), (10, 13), (12, 13)), ((6, 11), (7, 11))))
# It goes on above and to the left: the lines turn round the inner corner.
INNER = ((((4, 0), (4, 4), (0, 4)), ((5, 0), (5, 5), (0, 5)), ((15, 11), (15, 0)), ((11, 15), (0, 15))),
         RING + (((8, 0), (8, 8), (0, 8)), ((12, 12), (12, 0)), ((12, 12), (0, 12)), ((12, 3), (10, 3), (10, 10), (3, 10), (3, 12))))


def _line(*corners):
    out = [corners[0]]
    for (x, y), (to_x, to_y) in zip(corners, corners[1:]):
        while (x, y) != (to_x, to_y):
            x, y = x + (to_x > x) - (to_x < x), y + (to_y > y) - (to_y < y)
            out.append((x, y))
    return out


def _quarter(lines):
    """{place: whether the line there is thick}"""
    thick, thin = lines
    return {**{p: False for line in thin for p in _line(*line)}, **{p: True for line in thick for p in _line(*line)}}


def _turned(quarter):
    return {(y, x): thick for (x, y), thick in quarter.items()}


# By whether the block goes on to the side of the quarter, and above or below it.
QUARTERS = {(False, False): _quarter(CORNER), (False, True): _quarter(SIDE), (True, False): _turned(_quarter(SIDE)), (True, True): _quarter(INNER)}


def _place(u, v, joined):
    """(whether the block goes on to the side, and above or below, and the half pixel in the quarter)."""
    x, y = int(u * 2), int(v * 2)
    return ("l" if x < 16 else "r") in joined, ("t" if y < 16 else "b") in joined, min(x, 31 - x), min(y, 31 - y)


def _rim(u, v, joined):
    """How many half pixels the point lies in from the frame."""
    side, above, x, y = _place(u, v, joined)
    return max(x, y) if side and above else y if side else x if above else min(x, y)


def _lines(u, v, joined):
    """None beside the lines, else whether the one here is thick."""
    side, above, x, y = _place(u, v, joined)
    return QUARTERS[side, above].get((x, y))


def openings(joined):
    """The holes in the steel, as (u0, v0, u1, v1): one inside the ring, and one under the trunk towards each
    side where the block goes on, which runs from ring to ring through both blocks."""
    yield 6.5, 6.5, 9.5, 9.5
    for edge, hole in {"l": (0, 6.5, 5.5, 9.5), "r": (10.5, 6.5, 16, 9.5), "t": (6.5, 0, 9.5, 5.5), "b": (6.5, 10.5, 9.5, 16)}.items():
        if edge in joined:
            yield hole


def spot(face, u, v, d):
    """A point of a face, `u` to the right and `v` down as one looks at it, `d` into the block."""
    return {"north": (16 - u, 16 - v, d), "south": (u, 16 - v, 16 - d), "west": (d, 16 - v, u),
            "east": (16 - d, 16 - v, 16 - u), "up": (u, 16 - d, v), "down": (u, d, 16 - v)}[face]


def flat(face, p):
    """The other way round: where the point `p` lies on the face."""
    x, y, z = p
    return {"north": (16 - x, 16 - y), "south": (x, 16 - y), "west": (z, 16 - y), "east": (16 - z, 16 - y),
            "up": (x, z), "down": (x, 16 - z)}[face]


def depth(face, p):
    x, y, z = p
    return {"north": z, "south": 16 - z, "west": x, "east": 16 - x, "up": 16 - y, "down": y}[face]


def _on(face, f):
    """The pixels of a face: (i, j, u, v)."""
    for i, j in f.each():
        yield (i, j, *flat(face, f.at(i, j)))


def steel(face, joined):
    """The ground: flat and dark, a little darker along the frame, with the openings left out."""
    holes = list(openings(joined))

    def p(f):
        for i, j, u, v in _on(face, f):
            hole = any(u0 < u < u1 and v0 < v < v1 for u0, v0, u1, v1 in holes)
            f.put(i, j, (0, 0, 0, 0) if hole else P.INK if _rim(u, v, joined) < 3 else GROUND)
    return p


def frame(face, joined):
    """Steel along the free sides, and a stud where the block goes on round a corner."""
    def p(f):
        for i, j, u, v in _on(face, f):
            deep = _rim(u, v, joined)
            f.put(i, j, P.rgba(STEEL[deep]) if deep < 2 else (0, 0, 0, 0))
    return p


def colour(hue, light=0.78, strength=0.13):
    """A colour by its place on the wheel, in degrees. All are as bright and as strong as each other (it is a
    circle in the Oklab colour space), so nothing jumps out."""
    turn = math.radians(hue)
    a, b = strength * math.cos(turn), strength * math.sin(turn)
    l, m, s = ((light + x * a + y * b) ** 3 for x, y in ((0.3963, 0.2158), (-0.1056, -0.0639), (-0.0895, -1.2915)))
    rgb = (4.0767 * l - 3.3077 * m + 0.2310 * s, -1.2684 * l + 2.6098 * m - 0.3413 * s, -0.0042 * l - 0.7034 * m + 1.7076 * s)
    return tuple(255 * (12.92 * c if c < 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055) for c in (min(1.0, max(0.0, c)) for c in rgb))


def flow(face, joined, ahead):
    """The lines while the network runs."""
    def p(f):
        for i, j, u, v in _on(face, f):
            thick = _lines(u, v, joined)
            if thick is None:
                f.put(i, j, (0, 0, 0, 0))
                continue
            inward = (1 - ((u - 8) / 8) ** 2) * (1 - ((v - 8) / 8) ** 2)
            sweep = 0.5 + 0.5 * math.cos(math.tau * (f.phase * WAVES - (u + v) / 16))
            c = colour(HUES[0] + HUES[1] * math.cos(math.tau * f.phase) + ahead * inward, (0.74 if thick else 0.60) + 0.09 * sweep)
            f.put(i, j, P.rgba(tuple(int(x + 0.5) for x in c)))
    return p


def glow(face, joined, state):
    """The lines when it does not run: plain steel without power, red that swells and fades at a fault."""
    def p(f):
        swell = 0.5 + 0.5 * math.cos(math.tau * f.phase)
        c = P.rgba((78, 84, 100) if state == OFF else P.mix((96, 14, 24), (255, 66, 64), swell))
        for i, j, u, v in _on(face, f):
            thick = _lines(u, v, joined)
            f.put(i, j, (0, 0, 0, 0) if thick is None else c if thick else P.lit(c, 0.7))
    return p


def shine(state, f, u, v, ahead, light, late=0.0):
    """The colour of a light inside the machine: that of the lines above it, `light` strong. The sweep
    gets there `late`, in parts of its way across a block."""
    if state == RUN:
        inward = (1 - ((u - 8) / 8) ** 2) * (1 - ((v - 8) / 8) ** 2)
        sweep = 0.5 + 0.5 * math.cos(math.tau * (f.phase * WAVES - (u + v) / 16 - late))
        c = colour(HUES[0] + HUES[1] * math.cos(math.tau * f.phase) + ahead * inward, light + 0.09 * sweep, 0.13 * light / 0.74)
        return P.rgba(tuple(int(x + 0.5) for x in c))
    c = (78, 84, 100) if state == OFF else P.mix((96, 14, 24), (255, 66, 64), 0.5 + 0.5 * math.cos(math.tau * f.phase))
    return P.rgba(P.lit(c, (light / 0.74) ** 2))


def shaft(face, state, ahead, u, v):
    """The wall of an opening whose middle is at `u`, `v`: steel that sinks into the dark. Round the core it has
    two lines of light, one below the other."""
    rings = (2, 5) if u == v else ()

    def p(f):
        for i, j in f.each():
            down = depth(face, f.at(i, j)) - DEEP
            k = int(down * 2)
            f.put(i, j, shine(state, f, u, v, ahead, 0.54 if k == 2 else 0.42, down / 8) if k in rings
                  else P.rgba(P.mix(STEEL[1], P.INK, min(1.0, 0.45 + down / 5))))
    return p


def ground(face, state, ahead, along):
    """The floor of an opening: dark, and under a trunk with a line that runs `along` it."""
    def p(f):
        for i, j, u, v in _on(face, f):
            on = along and 7.5 < (v if along == "u" else u) < 8.5
            f.put(i, j, shine(state, f, u, v, ahead, 0.50, 0.5) if on else P.INK)
    return p


def beam(face, state, ahead):
    def p(f):
        for i, j in f.each():
            f.put(i, j, shine(state, f, *flat(face, f.at(i, j)), ahead, 0.64))
    return p


def dark(f):
    for i, j in f.each():
        f.put(i, j, P.INK)


def core(face, state, ahead):
    def p(f):
        for i, j in f.each():
            u, v = flat(face, f.at(i, j))
            down = depth(face, f.at(i, j)) - STAND
            f.put(i, j, shine(state, f, 8, 8, ahead, 0.74 if f.name == face else 0.58 - 0.08 * down))
    return p


def _block(m, face, u0, v0, u1, v1, top, low, paint, sides, **kw):
    """A box that stands in the face, from depth `top` to `low`. `sides` are the ways its sides look, as
    (right, down) on the face, or (0, 0) for the one that looks out of it."""
    a, b = spot(face, u0, v0, top), spot(face, u1, v1, low)
    here, only = spot(face, 0, 0, 0), ""
    for right, below in sides:
        there = spot(face, right, below, 0 if right or below else -1)
        axis = [abs(x - y) > 0.5 for x, y in zip(here, there)].index(True)
        only += ("we", "du", "ns")[axis][there[axis] > here[axis]]
    m.box(tuple(min(p) for p in zip(a, b)), tuple(max(p) for p in zip(a, b)), paint, only=only, **kw)
    return m


def inside(m, face, joined, state, ahead):
    """What one sees in the openings: their walls and floors, and the core."""
    how = {"shade": state == OFF, "glow": state != OFF}
    for u0, v0, u1, v1 in openings(joined):
        u, v = (u0 + u1) / 2, (v0 + v1) / 2
        wall = shaft(face, state, ahead, u, v)
        for a, side in (((u0 - 1, v0, u0, v1), (1, 0)), ((u1, v0, u1 + 1, v1), (-1, 0)), ((u0, v0 - 1, u1, v0), (0, 1)), ((u0, v1, u1, v1 + 1), (0, -1))):
            if min(a) >= 0 and max(a) <= 16:  # else it goes on in the next block
                _block(m, face, *a, DEEP, FLOOR, wall, [side], **how)
        _block(m, face, u0, v0, u1, v1, FLOOR, FLOOR + 1, ground(face, state, ahead, "" if u == v else "u" if v == 8 else "v"), [(0, 0)], **how)
        # The trunk is a bar where it crosses a slot. Its sides have its own colour: a dark one is so narrow
        # from afar that it would break up into dots.
        if u != v:
            across = v == 8
            _block(m, face, *((u0, 7.5, u1, 8.5) if across else (7.5, v0, 8.5, v1)), 0, 1, beam(face, state, ahead),
                   [(0, 1), (0, -1)] if across else [(1, 0), (-1, 0)], **how)
    _block(m, face, 7, 7, 9, 9, STAND, FLOOR, core(face, state, ahead), [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)], **how)


def _sheet(m, face, deep, paint, **kw):
    a, b = spot(face, 0, 0, deep), spot(face, 16, 16, deep + 1)
    m.box(tuple(min(p) for p in zip(a, b)), tuple(max(p) for p in zip(a, b)), paint, only=face[0], **kw)


def body(m, face, joined):
    _sheet(m, face, DEEP, steel(face, joined))
    _sheet(m, face, 0, frame(face, joined))
    return m


def circuit(m, face, joined, state, picture=0):
    paint = flow(face, joined, AHEAD[picture]) if state == RUN else glow(face, joined, state)
    _sheet(m, face, 0, paint, shade=state == OFF, glow=state != OFF)
    inside(m, face, joined, state, AHEAD[picture])
    return m


def _model(name, state=OFF):
    m = Model(name, frames=FRAMES[state][0], frametime=FRAMES[state][1], ppu=2)
    m.blend = state != OFF
    return m


def whole(name="heart"):
    """A block on its own with all six faces in one model, as it is shown in the hand."""
    m = _model(name, RUN)
    for face in FACES:
        circuit(body(m, face, ""), face, "", RUN)
    return m


def bodies():
    """The steel of a face, by its joined sides."""
    return {joined: [body(_model("heart_steel"), "north", joined)] for joined in JOINED}


def circuits(state):
    """The lines of a face, by its joined sides: one or more pictures, of which the game picks one by the place."""
    return {joined: [circuit(_model("heart_" + state, state), "north", joined, state, n)
                     for n in range(len(AHEAD) if state == RUN else 1)] for joined in JOINED}


def stops():
    """What closes the open edge of the next block where this one has a Controller on top of it and so shows no
    face of its own there: a dark plate inside this block, by the edge it lies at."""
    out = {}
    for edge, (rect, way) in {"l": ((0, 0, 1, 16), (-1, 0)), "r": ((15, 0, 16, 16), (1, 0)),
                              "t": ((0, 0, 16, 1), (0, -1)), "b": ((0, 15, 16, 16), (0, 1))}.items():
        out[edge] = [_block(_model("heart_stop"), "north", *rect, 0, FLOOR, dark, [way])]
    return out


def edges(turn, turned):
    """The side of the block that lies beyond each edge of the north face once that is turned by
    `turn`; `turned` is what turns a direction the way the game does."""
    names = {(0, 0, -1): "north", (0, 0, 1): "south", (-1, 0, 0): "west", (1, 0, 0): "east", (0, 1, 0): "up", (0, -1, 0): "down"}
    return {e: names[tuple(int(round(c)) for c in turned(way, turn, 0.0))]
            for e, way in {"l": (1, 0, 0), "r": (-1, 0, 0), "t": (0, 1, 0), "b": (0, -1, 0)}.items()}


def faces(turns, turned):
    """Which face goes where: (its joined sides, the turn, the sides of the block that have to be joined, and
    those that must not be). `turns` gives the (x, y) turn that takes the north face to each side."""
    for side, turn in turns.items():
        beyond = edges(turn, turned)
        for joined in JOINED:
            yield joined, turn, [beyond[e] for e in joined], [side] + [beyond[e] for e in EDGES if e not in joined]


def closed(turns, turned):
    """Where a stop goes: (its edge, the turn, the sides of the block that have to be joined)."""
    for side, turn in turns.items():
        for edge, beyond in edges(turn, turned).items():
            yield edge, turn, [side, beyond]
