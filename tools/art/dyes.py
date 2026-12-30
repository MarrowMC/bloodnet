"""The sixteen dyes, and colours that know what they turn into under each of them.

The network's red and the skin of a cable are `Dyed` colours. A painter uses them like any other
colour, and the picture it paints then holds all the dyed versions as well: ask an `Img` for its
pixels in dye number so-and-so.
"""
# path, name, the colour of the dye, and the colour of a light in that dye. The dark dyes have to
# glow brighter than they are, or their seams and lines would not show. The game counts dyes in
# this order, and so does the mod: a cable's colour is saved as a number.
DYES = [
    ("white", "White", (232, 238, 238), (236, 242, 242)),
    ("orange", "Orange", (249, 128, 29), (255, 140, 40)),
    ("magenta", "Magenta", (199, 78, 189), (232, 96, 220)),
    ("light_blue", "Light Blue", (58, 179, 218), (96, 208, 244)),
    ("yellow", "Yellow", (254, 216, 61), (255, 224, 80)),
    ("lime", "Lime", (128, 199, 31), (150, 230, 48)),
    ("pink", "Pink", (243, 139, 170), (255, 158, 188)),
    ("gray", "Gray", (84, 92, 96), (128, 138, 144)),
    ("light_gray", "Light Gray", (157, 157, 151), (186, 186, 180)),
    ("cyan", "Cyan", (22, 156, 156), (32, 200, 200)),
    ("purple", "Purple", (137, 50, 184), (180, 90, 232)),
    ("blue", "Blue", (60, 68, 170), (92, 108, 240)),
    ("brown", "Brown", (131, 84, 50), (184, 122, 76)),
    ("green", "Green", (94, 124, 22), (132, 176, 36)),
    ("red", "Red", (176, 46, 38), (255, 70, 58)),
    ("black", "Black", (29, 29, 33), (92, 92, 104)),
]
# The number of a cable that was never dyed.
PLAIN = len(DYES)
BLACK, WHITE = (0, 0, 0), (255, 255, 255)


class Dyed(tuple):
    """A colour (red, green, blue, alpha) with `every`: what it is in each dye, and undyed last."""

    def __new__(cls, every):
        self = super().__new__(cls, every[PLAIN])
        self.every = tuple(every)
        return self


def under(c, dye):
    """The colour `c` in dye number `dye`."""
    return c.every[dye] if isinstance(c, Dyed) else c


def blend(a, b, t):
    """The colour `t` of the way from `a` to `b`, both with alpha."""
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(4))


def _ramp(plain, colour, steps):
    """`plain` as dyed colours. Under a dye, tone number i is `colour` of that dye taken
    `steps[i]` of the way to black (below 0) or to white (above 0)."""
    out = []
    for tone, step in zip(plain, steps):
        every = [blend(dye[colour] + (255,), (BLACK if step < 0 else WHITE) + (255,), abs(step)) for dye in DYES]
        out.append(Dyed(every + [tone + (255,)]))
    return out


def lights(red):
    """The network's red: under a dye, a light of that colour."""
    return _ramp(red, 3, (-0.8, -0.4, -0.2, 0.12, 0.45, 0.85))


def skins(metal):
    """The dark skin of a cable: under a dye, the dye itself."""
    return _ramp(metal, 2, (-0.8, -0.6, -0.36, -0.18, 0.08, 0.3))


def glass(plain, alpha, much):
    """A see-through colour that a dye tints by `much` and makes as solid as `alpha`."""
    return Dyed([blend(plain, dye[2] + (alpha,), much) for dye in DYES] + [plain])
