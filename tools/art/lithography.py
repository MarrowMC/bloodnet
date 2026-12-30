"""Drafts for the later steps of chip making: the light of the four sets of optics, and icons for optics, purer wafers and
circuits of several layers. Nothing here is in the mod yet; what is, is in chips.py and wafers.py. The light goes from mint
to violet as its waves get shorter, the colours of the Crafting Storages from 1k to 256k, so that the same colour always
means the same step up.
"""
import math

from . import controller as CT
from . import crafting as C
from . import paint as P
from .wafers import SIGNS, SILICON

NAMES = ("Contact", "Projection", "Deep UV", "Extreme UV")
HUES = (172, 212, 246, 282)


def light(tier, bright=0.80, strength=0.125):
    return C._rgb(CT.colour(HUES[tier], bright, strength))


def _grid():
    return [[None] * 16 for _ in range(16)]


KINDS = {"silicon": SILICON, "pure": [(54, 60, 84), (86, 96, 130), (124, 138, 178), (196, 210, 244)],
         "quartz": [(150, 148, 146), (196, 194, 190), (226, 224, 220), (250, 250, 248)]}


def wafer_icon(kind="silicon", tier=None, layers=0):
    """A wafer, seen from above. With `layers` it shows the dies on it."""
    tones = KINDS[kind]

    def paint():
        img = _grid()
        for y in range(16):
            for x in range(16):
                a, b = x - 7.5, y - 7.5
                d = math.hypot(a, b)
                if d > 7.1 or (y >= 14):
                    continue
                if d > 6.2 or y == 13 and abs(a) < 4:
                    c = P.mix(tones[3], tones[2], (x + y) / 30)
                else:
                    c = P.mix(tones[1], tones[2], 0.5 + 0.5 * math.sin((a + b * 0.6) * 0.75))
                    if layers and max(abs(a), abs(b)) < 5:
                        u, v = (x - 3) % 3, (y - 3) % 3
                        c = tones[0] if u == 2 or v == 2 else P.mix(light(tier), light(tier, 0.55), 0.0 if u == v else 0.55)
                img[y][x] = P.rgba(c)
        return img
    return paint


# Designs that come later, and circuits with several layers. "o" is the darker of the two tones.
MORE = {
    "radio": ["#......#", "##.##.##", ".#.##.#.", "...##...", "...##...", "...##...", "..####..", ".######."],
    "photonic": ["...##...", "#..##..#", ".#....#.", "...##...", "...##...", ".#....#.", "#..##..#", "...##..."],
    "dense_memory": ["########", "#o#oo#o#", "########", "#o#oo#o#", "#o#oo#o#", "########", "#o#oo#o#", "########"],
    "processor": ["#.#..#.#", ".oooooo.", "#o####o#", ".o#oo#o.", ".o#oo#o.", "#o####o#", ".oooooo.", "#.#..#.#"],
    "memory_array": ["########", "oooooooo", "########", "oooooooo", "########", "oooooooo", "########", "oooooooo"],
    "parallel": ["###..###", "#o#..#o#", "########", "..#oo#..", "..#oo#..", "########", "#o#..#o#", "###..###"],
    "encryption": ["..####..", ".#oooo#.", ".#....#.", "########", "###oo###", "###oo###", "########", ".######."],
    "compute_core": ["#o#oo#o#", "o######o", "##oooo##", "o#o##o#o", "o#o##o#o", "##oooo##", "o######o", "#o#oo#o#"],
    "memory_stack": ["..####..", "########", "oo####oo", "########", "oo####oo", "########", "oo####oo", "..oooo.."],
}


def _sign(name):
    return MORE[name] if name in MORE else SIGNS[name]


def circuit_icon(design, tier):
    """A finished circuit: the die in a dark package with gold pins on all four sides."""
    gold, shade = P.mix(P.VOLT[2], (232, 186, 96), 0.7), (150, 112, 52)

    def paint():
        img = _grid()
        for k in (3, 6, 9, 12):
            for a in (0, 1):
                img[a][k], img[k][a] = P.rgba(gold), P.rgba(gold)
                img[15 - a][k], img[k][15 - a] = P.rgba(shade), P.rgba(shade)
        for y in range(2, 14):
            for x in range(2, 14):
                d = min(x - 2, y - 2, 13 - x, 13 - y)
                img[y][x] = P.rgba((P.K[5] if x == 2 or y == 2 else P.K[3]) if d == 0 else P.K[2] if d == 1 else P.INK)
        for v, row in enumerate(_sign(design)):
            for u, ch in enumerate(row):
                if ch != ".":
                    img[4 + v][4 + u] = P.rgba(light(tier, 0.84 if ch == "#" else 0.62))
        return img
    return paint


def board_icon():
    """An Integrated Board: several circuits on one dark green plate."""
    def paint():
        img = _grid()
        for y in range(1, 15):
            for x in range(1, 15):
                d = min(x - 1, y - 1, 14 - x, 14 - y)
                img[y][x] = P.rgba((52, 104, 88) if d == 0 else (22, 52, 46))
        for x in range(3, 13):
            img[7][x] = img[8][x] = P.rgba((86, 160, 134))
        for n, (x0, y0) in enumerate(((3, 3), (9, 3), (3, 9), (9, 9))):
            for y in range(4):
                for x in range(4):
                    edge = x in (0, 3) or y in (0, 3)
                    img[y0 + y][x0 + x] = P.rgba(P.K[3] if edge else light(n))
        return img
    return paint


def optic_icon(tier):
    """A set of optics, to fit into a Lithography Machine: its lens or mirror seen from the front."""
    def paint():
        img = _grid()
        for y in range(16):
            for x in range(16):
                a, b = x - 7.5, y - 7.5
                d = math.hypot(a, b)
                if d > 7.4:
                    continue
                c = P.K[5] if d > 6.6 and a + b < 0 else P.K[3] if d > 5.6 else P.INK if d > 4.8 else None
                if c is None:
                    if tier == 3:
                        c = P.mix(P.K[4], light(3), 0.75) if int(a + b + 20) % 4 < 2 else P.K[2]
                    else:
                        rings = (4.8, 3.6, 2.4)[:tier + 1]
                        c = light(tier, 0.92 - 0.09 * d, 0.05 + 0.022 * d)
                        if any(abs(d - r) < 0.45 for r in rings[1:]):
                            c = light(tier, 0.5, 0.1)
                img[y][x] = P.rgba(c)
        return img
    return paint
