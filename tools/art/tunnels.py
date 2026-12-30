"""The P2P Tunnel: one model for each thing a tunnel can carry, and the four link lamps on
its back."""
import math

from . import paint as P
from .blocks import FRAMES, M3, TICKS
from .model import Model

# What a tunnel carries: the colour of its light, and the sign in the middle of its mouth.
MODES = {
    "": (P.RED[3], ["..XXXX..", ".X....X.", "X..XX..X", "X.X..X.X", "X.X..X.X", "X..XX..X", ".X....X.", "..XXXX.."]),
    "_items": ((222, 140, 62), ["XXXXXXXX", "X......X", "XXXXXXXX", "X..XX..X", "X..XX..X", "X......X", "X......X", "XXXXXXXX"]),
    "_fluids": ((74, 146, 232), ["...X....", "...XX...", "..XXX...", "..XXXX..", ".XXXXXX.", ".X.XXXX.", ".XX.XXX.", "..XXXX.."]),
    "_energy": ((255, 222, 92), ["....XX..", "...XX...", "..XX....", ".XXXXXX.", "....XX..", "...XX...", "..XX....", ".XX....."]),
}


def _mouth(light, sign):
    """The front: rings of light that run into a dark mouth, with the sign on top."""
    deck = P.plate(2, 1)

    def p(f):
        deck(f)
        half = f.w / 2
        for i, j in f.each():
            x, y = i + 0.5 - half, j + 0.5 - half
            far = max(abs(x), abs(y), (abs(x) + abs(y)) * 0.74)
            if far > 9.2:
                continue
            if far > 8.2:
                f.put(i, j, P.K[4])
                continue
            wave = 0.5 + 0.5 * math.sin((far / 3.0 + f.phase) * 6.2832)
            f.put(i, j, P.mix(P.INK, light, 0.12 + 0.38 * wave * (far / 8.2)))
        at = (f.w - 8) // 2
        for j, row in enumerate(sign):
            for i, c in enumerate(row):
                if c == "X":
                    f.put(at + i, at + j, P.mix(light, (255, 255, 255), 0.25 + 0.25 * f.beat))
    return p


def _back(light):
    """The back, which shows around the cable: a lit seam, and sockets for the link lamps."""
    deck = P.plate(2, 5)

    def p(f):
        deck(f)
        for i, j in f.each():
            d = min(i, j, f.w - 1 - i, f.h - 1 - j)
            u, v = min(i, f.w - 1 - i), min(j, f.h - 1 - j)
            if d == 5:
                f.put(i, j, P.mix(P.INK, light, 0.7 + 0.3 * f.beat))
            if 1 <= u <= 4 and 1 <= v <= 4:
                f.put(i, j, P.INK)
    return p


def _rim(light):
    """The edge of the plate, with a thread of light along it."""
    def p(f):
        for i, j in f.each():
            across = j if f.h < f.w else i
            f.put(i, j, (P.K[4], P.mix(P.INK, light, 0.8), P.K[2], P.K[1])[min(across, 3)])
    return p


def tunnel(suffix):
    light, sign = MODES[suffix]
    m = Model("tunnel" + suffix, frames=FRAMES, frametime=TICKS, ppu=2)
    m.box((2, 2, 0), (14, 14, 2), {"north": _mouth(light, sign), "south": _back(light), "*": _rim(light)})
    return m


def lamps():
    """One small white plate in each corner of the back. The mod gives them the link's colours."""
    for n, (x, y) in enumerate(((2.75, 11.75), (11.75, 11.75), (2.75, 2.75), (11.75, 2.75))):
        m = Model(f"tunnel_lamp_{n}", ppu=2)
        m.box((x, y, 1.9), (x + 1.5, y + 1.5, 2.1), P.flat((255, 255, 255)))
        yield m


# path, name, model: the part as an item, which carries channels until it is changed.
PARTS = [("tunnel", "P2P Tunnel", lambda: tunnel(""))]


def meshes():
    """What the mod draws besides the part itself."""
    for suffix in MODES:
        if suffix:
            yield tunnel(suffix)
    yield from lamps()
