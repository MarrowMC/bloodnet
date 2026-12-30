"""What the mod draws in the machines of a line and on a Mask Writer while the game runs: wafers, masks, light,
liquid and the tools that move. Where all of it is at which time is in mods/bloodnet/wafer_draw.blood.

What moves is either a bone of a machine, see bbmodel.py, or one of four plain shapes with a piece of the sheet of
pictures on it, stretched, turned and coloured. Most pictures are white or grey, so that one of them does for every
colour. `file` writes shapes and pictures for the mod, and `blood` the numbers it needs: where each picture is, the
colours of the designs, and the measures of the machines. The bones and how they move are written by `rigs`.
"""
import math
import struct

from . import bbmodel
from . import controller as CT
from . import crafting as C
from . import machines as M
from . import paint as P
from . import preview
from .model import rotate

# ---------------------------------------------------------------- designs
# The sign of every kind of circuit: the same on its mask, its die, its finished circuit and on the wafers.
SIGNS = {
    "logic": ["..#..#..", "..#..#..", "########", "..####..", "..####..", "########", "..#..#..", "..#..#.."],
    "memory": ["##.##.##", "##.##.##", "........", "##.##.##", "##.##.##", "........", "##.##.##", "##.##.##"],
    "routing": ["##....##", "###..###", ".######.", "..####..", "..####..", ".######.", "###..###", "##....##"],
    "interface": ["########", "#......#", "#.####.#", "#.#..#.#", "#.#..#.#", "#.####.#", "#......#", "########"],
    "power": ["....###.", "...###..", "..###...", ".######.", ".######.", "...###..", "..###...", ".###...."],
    "sensor": ["...##...", ".######.", "##....##", "#..##..#", "#..##..#", "##....##", ".######.", "...##..."],
    "radio": ["#......#", "##....##", ".##..##.", "..####..", "...##...", "...##...", "...##...", "..####.."],
    # For designs that other mods and data packs add.
    "other": ["########", "########", "##....##", "##....##", "##....##", "##....##", "########", "########"],
}
# Their colours, all about as bright: hue, brightness and strength, see `controller.colour`.
ACCENTS = {"logic": (14, 0.72, 0.125), "memory": (168, 0.80, 0.105), "routing": (238, 0.86, 0.03), "interface": (245, 0.73, 0.125),
           "power": (84, 0.84, 0.125), "sensor": (305, 0.73, 0.125), "radio": (50, 0.77, 0.135),
           "other": (60, 0.80, 0.03)}


def accent(design, gain=1.0):
    return P.lit(C._rgb(CT.colour(*ACCENTS[design])), gain)


# ---------------------------------------------------------------- pictures
# Radius of a wafer in pixels of a block, and how many pixels its picture is wide.
RADIUS, SIDE = M.WAFER, 43
# The dies on it stand in a square of four by four without its corners: where the first begins, how far it is from one
# to the next, and how wide one is, in pixels of the picture.
FIRST, PITCH, DIE = 4, 9, 8
# The light of every machine, and polished steel.
GLOW = {"litho": (98, 227, 189), "etcher": (164, 232, 92), "chamber": (255, 176, 102), "writer": (131, 210, 236)}
STEEL = (200, 208, 226), (150, 160, 182), (112, 120, 142)
# The most layers a wafer shows apart from each other.
ARCS = 8
# From dark to bright: silicon, quartz, and gold that optics are cut from.
SILICON = (74, 82, 104), (112, 122, 148), (150, 162, 188), (214, 222, 238)
QUARTZ = (126, 116, 128), (168, 160, 172), (208, 202, 212), (246, 242, 248)
GOLD = (138, 100, 36), (187, 140, 56), (224, 184, 92), (246, 220, 152)


def _picture(w, h, colour):
    """`colour(x, y)` for the middle of every pixel: grey as one number, or three, or four with how solid it is."""
    img = P.Img(w, h)
    for y in range(h):
        for x in range(w):
            c = colour(x + 0.5, y + 0.5)
            if c is not None:
                c = (c,) * 3 if isinstance(c, (int, float)) else tuple(c)
                img.px[y][x] = tuple(int(min(255, max(0, v)) + 0.5) for v in (c if len(c) == 4 else c + (255,)))
    return img


def _step(value, n):
    """`value` in one of `n` steps, so that a soft picture does not need more colours than the sheet has."""
    return round(value * n) / n


def disc(ramp=SILICON, notch=1.8):
    """A bare wafer from above: smooth, with a sheen in two directions, a bright edge, and a notch."""
    r = SIDE / 2

    def c(x, y):
        a, b = x - r, y - r
        far = math.hypot(a, b)
        if far > r or math.hypot(a, y - SIDE) < notch:
            return None
        if far > r - 1:
            return P.mix(ramp[2], ramp[3], _step(0.5 - (a + b) / (2.8 * r), 6))[:3]
        sheen = math.cos(2 * (math.atan2(b, a) - 0.7)) ** 2 * smooth(far / r)
        return P.mix(ramp[1], ramp[2], _step(0.15 + 0.75 * sheen, 16))[:3]
    return _picture(SIDE, SIDE, c)


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def dies(design, bed=True):
    """The dies on a wafer, twelve of them: each has its sign on a darker bed. Without a design it is what one sees
    of them from far away. Without a bed one sees the layer below between the lines."""
    sign = SIGNS.get(design)

    def c(x, y):
        u, v = int(x) - FIRST, int(y) - FIRST
        if not (0 <= u < 4 * PITCH - 1 and 0 <= v < 4 * PITCH - 1) or u // PITCH in (0, 3) and v // PITCH in (0, 3):
            return None
        u, v = u % PITCH, v % PITCH
        if u >= DIE or v >= DIE:
            return None
        if sign is None:
            return 185
        return 255 if sign[v][u] == "#" else 105 if bed else None
    return _picture(SIDE, SIDE, c)


def arc(n):
    """One of `n` pieces of the ring near the edge of a wafer, the one at the top. Each stands for a layer."""
    r = SIDE / 2

    def c(x, y):
        a, b = x - r, y - r
        far, way = math.hypot(a, b), abs(math.degrees(math.atan2(a, -b)))
        return 255 if r - 1.6 <= far < r - 0.3 and way < 180 / n - (6 if n > 1 else 4) else None
    return _picture(SIDE, SIDE, c)


def sign(design):
    """The design alone, as it is on a mask."""
    return _picture(32, 32, lambda x, y: 255 if SIGNS[design][int(y) // 4][int(x) // 4] == "#" else None)


def pane():
    """The glass of a mask: clear, with a thin bright edge and two streaks of light."""
    def c(x, y):
        far = min(x, y, 32 - x, 32 - y)
        if far < 1.5:
            return (206, 222, 236, 255)
        streak = 6 < (x + y) % 32 < 10 or 12 < (x + y) % 32 < 13
        return (190, 214, 232, 110 if streak else 64)
    return _picture(32, 32, c)


def glow():
    """A soft round light."""
    return _picture(32, 32, lambda x, y: (255, 255, 255, 255 * _step(smooth(1 - math.hypot(x - 16, y - 16) / 16) ** 1.5, 60)))


def fade():
    """Light that gets weaker from the top to the bottom."""
    return _picture(4, 32, lambda x, y: (255, 255, 255, 255 * _step((1 - y / 32) ** 1.3, 60)))


def steel():
    """Machined metal: brighter above, and a thin light edge."""
    return _picture(16, 16, lambda x, y: STEEL[0 if min(x, y) < 1 else 1 if y < 9 else 2])


def puff():
    """A soft cloud."""
    return _picture(16, 16, lambda x, y: (255, 255, 255, 255 * _step(0.7 * smooth(1.05 - math.hypot(x - 8, y - 8) / 8), 60)))


def bubble():
    """A ring with a spark in it."""
    def c(x, y):
        far = math.hypot(x - 4, y - 4)
        return (255, 255, 255, 230 if 2.6 < far < 3.7 or math.hypot(x - 2.8, y - 2.8) < 0.9 else 50) if far < 3.7 else None
    return _picture(8, 8, c)


def liquid():
    """The bath from the front: clear above, and denser towards the bottom."""
    return _picture(4, 32, lambda x, y: (255, 255, 255, 255 * _step(0.16 + 0.34 * y / 32 + (0.5 if y < 1 else 0), 60)))


def surface():
    """The bath from above: a clear sheet with a brighter edge."""
    return _picture(44, 28, lambda x, y: (255, 255, 255, 255 * _step(0.20 + 0.45 * (1 - smooth(min(x, y, 44 - x, 28 - y) / 5)), 60)))


def vapour():
    """Metal that rains from the target: thin streaks. The picture goes on at the top where it ends at the bottom,
    and is there twice, so that a window of half of it can slide down it."""
    drops = [(3 + 26 * P.noise(n, 3, 11), 32 * P.noise(n, 7, 5), 5 + 7 * P.noise(n, 9, 2)) for n in range(26)]

    def c(x, y):
        a = 0.0
        for u, v, long in drops:
            behind = (v - y) % 32
            if abs(x - u) < 0.75 and behind < long:
                a = max(a, 1 - behind / long)
        return (255, 255, 255, 255 * _step(a * smooth(min(x, 32 - x) / 4), 60))
    return _picture(32, 64, c)


def lens():
    """Ground glass from above: darker towards the rim, with a thin bright edge and the light of a window on it."""
    def c(x, y):
        a, b = x - 22, y - 22
        far, way = math.hypot(a, b), math.atan2(b, a)
        if far > 22:
            return None
        if far > 20.8:
            return 225
        shine = smooth((far - 14) / 2) * smooth((18.5 - far) / 1.5) * smooth((0.75 - abs(way + 2.25)) * 4)
        return 110 + 90 * _step(smooth(1 - far / 21), 20) + 90 * _step(shine, 8)
    return _picture(44, 44, c)


def band():
    """A streak of light with soft sides, that runs over a finished mask."""
    return _picture(32, 4, lambda x, y: (255, 255, 255, 255 * _step(smooth(1 - abs(x - 16) / 16), 60)))


def tiles():
    """Every picture by its name, in the order the mod knows them by."""
    out = {"white": _picture(4, 4, lambda x, y: 255), "disc": disc(), "steel": steel(), "pane": pane(), "glow": glow(), "fade": fade(), "bubble": bubble(), "puff": puff(),
           "liquid": liquid(), "surface": surface(), "vapour": vapour(), "band": band(), "quartz": disc(QUARTZ), "gold": disc(GOLD, 0), "lens": lens(), "dies_far": dies(None)}
    out.update({"dies_" + d: dies(d) for d in SIGNS})
    out.update({"over_" + d: dies(d, False) for d in SIGNS})
    out.update({"sign_" + d: sign(d) for d in SIGNS})
    out.update({f"arc_{n}": arc(n) for n in range(1, ARCS + 1)})
    return out


_SHEET = []


def sheet():
    """All pictures on one, each with its edge once more round it, and where each is: (left, top, right, bottom)."""
    if not _SHEET:
        every, wide = tiles(), 256
        for shape in SHAPES.values():
            for _, _, picture in shape:
                if len(picture) == 2:
                    tile, model = picture
                    every.setdefault(model.tiles[tile][0].bytes() + bytes((model.tiles[tile][0].w,)), model.tiles[tile][0])
        places, x, y, row = {}, 0, 0, 0
        for name in sorted(every, key=lambda n: (-every[n].h, -every[n].w, str(n))):
            w, h = every[name].w + 2, every[name].h + 2
            if x + w > wide:
                x, y, row = 0, y + row, 0
            places[name] = (x + 1, y + 1, x + w - 1, y + h - 1)
            x, row = x + w, max(row, h)
        img = P.Img(wide, y + row)
        for name, (x0, y0, x1, y1) in places.items():
            for j in range(y0 - 1, y1 + 1):
                for i in range(x0 - 1, x1 + 1):
                    img.px[j][i] = every[name].px[min(max(j - y0, 0), y1 - y0 - 1)][min(max(i - x0, 0), x1 - x0 - 1)]
        _SHEET.append((img, {name: places[name] for name in every}))
    return _SHEET[0]


# ---------------------------------------------------------------- shapes
# A shape is a list of sides: four corners (top left, bottom left, bottom right, top right as one looks at it), the
# way it looks, and the corners of its picture, 0 to 1. All are one long, wide and high.
def square():
    """Lies flat and looks up. To someone in front of the machine its picture is the right way up."""
    return [([(0.5, 0, 0.5), (0.5, 0, -0.5), (-0.5, 0, -0.5), (-0.5, 0, 0.5)], (0, 1, 0), (0, 0, 1, 1))]


def box(ends=True):
    """A box round the middle, with or without a bottom and a top."""
    a = 0.5
    walls = [([(a, a, -a), (a, -a, -a), (-a, -a, -a), (-a, a, -a)], (0, 0, -1)), ([(-a, a, a), (-a, -a, a), (a, -a, a), (a, a, a)], (0, 0, 1)),
             ([(a, a, a), (a, -a, a), (a, -a, -a), (a, a, -a)], (1, 0, 0)), ([(-a, a, -a), (-a, -a, -a), (-a, -a, a), (-a, a, a)], (-1, 0, 0))]
    if ends:
        walls += [([(a, a, a), (a, a, -a), (-a, a, -a), (-a, a, a)], (0, 1, 0)), ([(a, -a, -a), (a, -a, a), (-a, -a, a), (-a, -a, -a)], (0, -1, 0))]
    return [(corners, way, (0, 0, 1, 1)) for corners, way in walls]


def drum(sides=24):
    """The side of a round body that stands on the ground."""
    out = []
    for k in range(sides):
        a, b, c = (2 * math.pi * (k + s) / sides for s in (0, 1, 0.5))
        (x0, z0), (x1, z1) = ((0.5 * math.cos(w), 0.5 * math.sin(w)) for w in (a, b))
        out.append(([(x0, 1, z0), (x0, 0, z0), (x1, 0, z1), (x1, 1, z1)], (math.cos(c), 0, math.sin(c)), (k / sides, 0, (k + 1) / sides, 1)))
    return out


def boxes(model, pivot, glow, over=0.0):
    """The sides of a model's boxes that shine, or those that do not, measured from `pivot`, with their pictures. They
    stand `over` pixels further out than in the model."""
    out = []
    for b in model.boxes:
        if b.glow != glow:
            continue
        for name, face in b.faces.items():
            corner = preview.CORNERS[name]
            corners = [tuple((c - p) / 16 for c, p in zip(rotate(corner(b.frm, b.to, u, v), b.rot), pivot)) for u, v in ((0, 0), (0, 1), (1, 1), (1, 0))]
            a, d = ([y - x for x, y in zip(corners[1], corners[k])] for k in (0, 2))
            n = [d[1] * a[2] - d[2] * a[1], d[2] * a[0] - d[0] * a[2], d[0] * a[1] - d[1] * a[0]]
            far = math.sqrt(sum(c * c for c in n))
            n = [c / far for c in n]
            out.append(([tuple(c + over / 16 * k for c, k in zip(p, n)) for p in corners], tuple(n), (face[0], model)))
    return out


RIGS = {kind: M.file(kind).bones() for kind in M.FILES}
PLAIN = {"square": square(), "box": box(), "drum": drum(16), "shaft": box(False)}
# What was modelled as a piece: the mask on its fork, its card in the sill, the plate on the Mask Writer, and the lenses
# in their ring.
PIECES = {"mask": "litho", "card": "litho", "plate": "writer", "optics": "projection"}


def shapes():
    """Every shape by its name: the plain ones, the pieces, the lights of a Mask Writer, and what shines and what does not of every bone."""
    out = dict(PLAIN)
    for name, kind in PIECES.items():
        out[name] = boxes(*M.piece(kind, name), False)
    out["desk"] = boxes(M.body("writer", "mask_writer"), (0, 0, 0), True, 0.03)
    for rig, bones in RIGS.items():
        for bone in bones:
            for end, glow in (("", False), ("_glow", True)):
                sides = boxes(bone.model, bone.pivot, glow) if bone.model else []
                if sides:
                    out[f"{rig}_{bone.name}{end}"] = sides
    return out


SHAPES = shapes()


# ---------------------------------------------------------------- for the mod
def _palette(pixels):
    """256 colours for all pixels, since each gets a byte: colour -> its number, and the colours. Those that are
    see-through stay as they are. The others are parted again and again where they are furthest apart (median cut)."""
    count = {}
    for p in pixels:
        count[p] = count.get(p, 0) + 1
    clear = sorted(p for p in count if p[3] < 255)
    groups = [sorted(p for p in count if p[3] == 255)]
    spread = lambda g: max((max(p[k] for p in g) - min(p[k] for p in g), k) for k in range(3))
    while len(groups) + len(clear) < 256:
        # How far apart the colours of a group are counts more than how many pixels have them.
        widest = max(groups, key=lambda g: spread(g)[0] * sum(count[p] for p in g) ** 0.2)
        far, k = spread(widest)
        if not far:
            break
        middle = (max(p[k] for p in widest) + min(p[k] for p in widest)) / 2
        groups.remove(widest)
        groups += [[p for p in widest if p[k] <= middle], [p for p in widest if p[k] > middle]]
    number, colours = {}, []
    for g in [[p] for p in clear] + groups:
        n = sum(count[p] for p in g)
        colours.append(tuple(round(sum(p[k] * count[p] for p in g) / n) for k in range(3)) + (g[0][3],))
        number.update((p, len(colours) - 1) for p in g)
    return number, colours


def file():
    """Pictures and shapes in one file: "BNFB", the size of the sheet, how many colours and shapes, how many sides
    each shape has, the colours, a byte for each pixel, and the sides in 65536ths."""
    img, places = sheet()
    number, colours = _palette(p for row in img.px for p in row)
    out = [b"BNFB", struct.pack("<4I", img.w, img.h, len(colours), len(SHAPES)), struct.pack(f"<{len(SHAPES)}I", *map(len, SHAPES.values()))]
    out += [bytes(c) for c in colours]
    out += [bytes(number[p] for p in row) for row in img.px]
    for shape in SHAPES.values():
        for corners, way, uv in shape:
            if len(uv) == 2:
                picture = uv[1].tiles[uv[0]][0]
                x0, y0, x1, y1 = places[picture.bytes() + bytes((picture.w,))]
                uv = x0 / img.w, y0 / img.h, x1 / img.w, y1 / img.h
            out.append(struct.pack("<19i", *(round(v * 65536) for v in (*[c for p in corners for c in p], *way, *uv))))
    return b"".join(out)


def _hex(c):
    """A colour as the graphics card wants it: red in the lowest byte."""
    return f"0xFF{c[2]:02X}{c[1]:02X}{c[0]:02X}u32"


def _f(v):
    return f"{v:.5f}".rstrip("0").rstrip(".") + (".0" if float(v) == int(v) else "") + "f32"


def blood():
    """wafers_gen.blood."""
    img, places = sheet()
    names = [n for n in places if isinstance(n, str)]
    lines = ["namespace bloodnet", "", "// Generated by tools/gen_assets.py from tools/art/wafers.py and machines.py. Do not edit by hand.", "",
             "/// Where each picture is on the sheet of `live/fab.pix`, in 65535ths of it: left, top, right, bottom.",
             f"pub const FAB_TILES: [[u16; 4]; {len(names)}] = ["]
    for name in names:
        x0, y0, x1, y1 = places[name]
        lines.append("    [" + ", ".join(f"{round(v * 65535 / size)}u16" for v, size in ((x0, img.w), (y0, img.h), (x1, img.w), (y1, img.h))) + f"],  // {name}")
    lines += ["]", "", "/// The pictures by their places in `FAB_TILES`. Those of designs are in the order of `FAB_DESIGNS`."]
    lines += [f"pub const TILE_{name.upper()}: u64 = {n}u64" for n, name in enumerate(names) if "_" not in name or name == "dies_far"]
    lines += [f"pub const TILE_DIES: u64 = {names.index('dies_logic')}u64",
              "/// The same without the bed of the dies, for the second layer and those after it.", f"pub const TILE_OVER: u64 = {names.index('over_logic')}u64",
              f"pub const TILE_SIGN: u64 = {names.index('sign_logic')}u64",
              f"pub const TILE_ARC: u64 = {names.index('arc_1')}u64", "/// The most layers a wafer shows apart.", f"pub const FAB_ARCS: u64 = {ARCS}u64", ""]
    known = [d for d in SIGNS if d != "other"]
    lines += ["/// The designs with a sign and a colour of their own. Every other one has those after the last of them.",
              f"pub const FAB_DESIGNS: [str; {len(known)}] = [" + ", ".join(f'"{d}"' for d in known) + "]",
              f"pub const FAB_ACCENTS: [u32; {len(SIGNS)}] = [" + ", ".join(_hex(accent(d)) for d in SIGNS) + "]",
              "/// Their signs: eight rows from the top down, whose lowest bit is the square at the left.",
              f"pub const FAB_SIGNS: [[u32; 8]; {len(SIGNS)}] = [" + ", ".join("[" + ", ".join(f"{sum(1 << i for i, c in enumerate(row) if c == '#')}u32" for row in s) + "]" for s in SIGNS.values()) + "]",
              "/// The light of the three machines and the Mask Writer.",
              *(f"pub const LIGHT_{k.upper()}: u32 = {_hex(GLOW[k])}" for k in GLOW),
              f"pub const SILICON: u32 = {_hex(SILICON[1])}", f"pub const QUARTZ: u32 = {_hex(QUARTZ[1])}", "",
              "/// The shapes in `live/fab.pix`. Those of bones are in rigs_gen.blood.", f"pub const FAB_SHAPES: u64 = {len(SHAPES)}u64"]
    lines += [f"pub const SHAPE_{n.upper()}: u64 = {list(SHAPES).index(n)}u64" for n in (*PLAIN, *PIECES, "desk")]
    lines += ["", "// Measures of the machines, in pixels, for a block that looks north: x runs to the left as one looks at it, y up,",
              "// and z away from the front."]
    (x0, x1), (z0, z1) = M.BATH["x"], M.BATH["z"]
    card = M.file("litho").pivot("piece_card")
    for text, name, v in (
            ("The radius of a wafer, how high its face is on the deck, and how far its middle is behind the front.", "WAFER_R", M.WAFER), (None, "WAFER_Y", M.FACE), (None, "WAFER_Z", M.MID),
            ("Where the first of the dies on a wafer begins, how far it is from one to the next, and how wide one is, as shares of the wafer's picture.", "DIE_FIRST", FIRST / SIDE),
            (None, "DIE_STEP", PITCH / SIDE), (None, "DIE_WIDE", DIE / SIDE),
            ("How far the fork brings a mask forward, and the bottom of the lens.", "MASK_OUT", M.MASK_OUT), (None, "LENS_Y", M.LENS),
            ("The first card of a mask in the sill, the one at the left. The others follow to the right.", "CARD_X", card[0]), (None, "CARD_Y", card[1]), (None, "CARD_Z", card[2]), (None, "CARD_STEP", 1.25),
            ("The bath: its sides, front and back, its floor, its rim and the top of the acid.", "BATH_X0", x0), (None, "BATH_X1", x1), (None, "BATH_Z0", z0), (None, "BATH_Z1", z1),
            (None, "BATH_LOW", M.BATH["low"]), (None, "BATH_RIM", M.BATH["rim"]), (None, "BATH_TOP", M.BATH["top"]),
            ("The slanted table: the middle of a plate on it, how far it leans back in degrees, half a plate, and how far the tip of the pen is over it at rest.", "EASEL_Y", M.EASEL[1]),
            (None, "EASEL_Z", M.EASEL[2]), (None, "EASEL_LEAN", M.LEAN), (None, "SHEET_HALF", M.SHEET), (None, "PEN_REST", M.NIB)):
        if text:
            lines.append("/// " + text)
        lines.append(f"pub const {name}: f32 = {_f(v)}")
    return "\n".join(lines) + "\n"


def rigs():
    """rigs_gen.blood: the bones of all machines and what moves them."""
    names = list(SHAPES)
    bones = [(rig, b) for rig, all_of in RIGS.items() for b in all_of]
    place = {(rig, b.name): n for n, (rig, b) in enumerate(bones)}
    lines = ["namespace bloodnet", "", "// Generated by tools/gen_assets.py from the machines in tools/art/blockbench. Do not edit by hand. rig.blood plays it.", "",
             "/// The first bone of every machine, and the end of the last.",
             "pub const RIG_FIRST: [u64; %d] = [%s]" % (len(RIGS) + 1, ", ".join(f"{sum(map(len, list(RIGS.values())[:n]))}u64" for n in range(len(RIGS) + 1)))]
    lines += [f"pub const RIG_{n.upper()}: u64 = {k}u64" for k, n in enumerate(RIGS)]
    lines += [f"/// Bones: the one it hangs on ({len(bones)} for none), what it looks like, and what of it shines ({len(names)} for nothing).",
              f"pub const BONES: [[u64; 3]; {len(bones)}] = ["]
    for rig, b in bones:
        up = place[rig, b.parent] if b.parent else len(bones)
        look = [names.index(n) if n in names else len(names) for n in (f"{rig}_{b.name}", f"{rig}_{b.name}_glow")]
        lines.append(f"    [{up}u64, {look[0]}u64, {look[1]}u64],  // {rig} {b.name}")
    lines += ["]", "/// What each turns round, in pixels.", f"pub const PIVOTS: [[f32; 3]; {len(bones)}] = ["]
    lines += ["    [" + ", ".join(_f(v) for v in b.pivot) + "]," for _, b in bones] + ["]"]
    lines += [f"pub const BONE_{rig.upper()}_{b.name.upper()}: u64 = {n}u64" for n, (rig, b) in enumerate(bones)]
    tracks, keys, clips, first = [], [], [], [0]
    for rig in RIGS:
        for name, moves in M.file(rig).clips().items():
            for bone, chans in moves.items():
                for channel, ks in chans.items():
                    tracks.append((place[rig, bone], bbmodel.CHANNELS[channel], len(keys), len(ks)))
                    keys += [(t, *v, *before, *after) for t, v, before, after in ks]
            clips.append(f"{rig}_{name}")
            first.append(len(tracks))
    lines += ["", "/// What a machine does is a clip, a clip has tracks, and a track has keys. These are the first tracks of the clips.",
              f"pub const CLIP_FIRST: [u64; {len(first)}] = [" + ", ".join(f"{v}u64" for v in first) + "]"]
    lines += [f"pub const CLIP_{n.upper()}: u64 = {k}u64" for k, n in enumerate(clips)]
    lines.append("/// The tick up to which the work of a machine begins, the one from which it ends, and how long both would be without what is between.")
    lines += [f"pub const LOOP_{rig.upper()}: [f32; 3] = [" + ", ".join(map(_f, at)) + "]" for rig in RIGS for at in M.file(rig).loops().values()]
    lines += ["/// A track: the bone, what changes (0 turn, 1 place, 2 size), its first key, and how many.", f"pub const TRACKS: [[u64; 4]; {len(tracks)}] = ["]
    lines += ["    [" + ", ".join(f"{v}u64" for v in t) + "]," for t in tracks] + ["]"]
    lines += ["/// A key: its tick, the three numbers, and how far from them the handles of the curve are before it and after it.", f"pub const KEYS: [[f32; 10]; {len(keys)}] = ["]
    lines += ["    [" + ", ".join(_f(v) for v in k) + "]," for k in keys] + ["]"]
    return "\n".join(lines) + "\n"
