"""The storage machines: the Drive, a rack of storage cells; the IO Port, two magazines of cells in
the same rack; and the Cell Workbench, where a cell lies opened on an operating table. Also the
pieces the mod draws into the first two while the game runs.

A Drive fills its whole block, unlike every other machine, so that a wall of them has no gaps.
Its rails run from edge to edge and the pitch of its shelves carries on from one block to the
next, so Drives side by side and on top of each other read as one rack. The cells, their
lights and the lit line above them are not in the block model: they change with what is in the
Drive, so the mod draws them itself (drive_draw.blood), from the picture made here.
"""
import struct

from . import paint as P
from .model import Model

FRAMES, TICKS = 8, 3
SIZES = 5
# The front of one cell, in pixels.
CELL_W, CELL_H = 13, 5
# One frame of the picture, with room to spare for the halo of a light.
FRAME_W, FRAME_H = 16, 8


def shell():
    """The skin of the rack: ribbed walls with a connector in the middle, and plain ends."""
    def p(f):
        u, v = P.AX[f.name]
        wall = f.name not in ("up", "down")
        for i, j in f.each():
            pos = dict(zip("xyz", f.at(i, j)))
            a, b = pos[u], pos[v]
            d = max(abs(a - 8), abs(b - 8)) * 2
            c = P.lit(P.K[2], 0.95 + 0.1 * P.noise(int(a * 2) // 2, int(b * 2) // 2, 7))
            row = int(b * 2) % 4
            if d < 1:
                c = P.lamp(f)
            elif d < 3:
                c = P.INK
            elif d < 4:
                c = P.K[4]
            elif min(a, 16 - a) < 0.5 or (not wall and min(b, 16 - b) < 0.5):
                c = P.K[3]
            elif wall and min(a, 16 - a) > 2.5 and d > 6 and row in (1, 2):
                c = P.K[0] if row == 2 else P.K[3]
            f.put(i, j, c)
    return p


def back():
    """The far wall of the bays: dark, with the contacts a cell plugs into."""
    def p(f):
        for i, j in f.each():
            x, y, _ = f.at(i, j)
            pin = int(((x - 1) % 7.5) * 2) - 4
            up = (y - 0.5) % 3
            c = P.lit(P.INK, 1.0 + 0.6 * P.noise(i, j, 3))
            if y < 15 and 0 <= pin < 5 and pin % 2 == 0 and 0.5 < up < 1.5:
                c = P.K[3]
            f.put(i, j, c)
    return p


def rail():
    """An upright of the rack, with a hole at every shelf. The dark line is where the lit one goes."""
    def p(f):
        for i, j in f.each():
            x, y, _ = f.at(i, j)
            c = P.K[3]
            if f.name == "north":
                c = P.K[4] if 0.5 < x < 15.5 else P.K[3]
                if 15.25 < y < 15.75 or (not 0.5 < x < 15.5 and int(y * 2) % 6 == 3):
                    c = P.INK
            f.put(i, j, c)
    return p


def header():
    def p(f):
        for i, j in f.each():
            _, y, _ = f.at(i, j)
            f.put(i, j, P.INK if f.name == "north" and y < 15.5 else P.K[3])
    return p


def drive():
    m = Model("drive", frames=FRAMES, frametime=TICKS, ppu=2)
    m.box((0, 0, 3), (16, 16, 16), {"north": back(), "*": shell(), "side": shell()})
    for x in (0, 15):
        m.box((x, 0, 0), (x + 1, 16, 3), rail(), skip="s")
    m.box((1, 15, 0), (15, 16, 3), header(), skip="swe")
    m.box((7.5, 0, 0.5), (8.5, 15, 3), {"north": P.metal(3), "*": P.metal(1)}, skip="sud")
    for k in range(5):
        for x in (1, 8.5):
            m.box((x, k * 3, 0.5), (x + 6.5, k * 3 + 0.5, 3), {"north": P.flat(P.K[1]), "*": P.metal(1)}, skip="swe")
    return m


def flow():
    """The far wall of the IO Port's magazines: arrows from the left one to the right one."""
    def p(f):
        for i, j in f.each():
            x, y, _ = f.at(i, j)
            c = P.lit(P.INK, 1.0 + 0.6 * P.noise(i, j, 3))
            # Seen from the front, east is on the left, so the arrows run towards low x.
            along = int(((15.0 - x) % 7.5) * 2) + abs(int((y % 5) * 2) - 5)
            if y < 15 and abs(y % 5 - 2.75) < 2.3 and along in (8, 9):
                c = P.mix(P.RED[0], P.RED[2], f.beat)
            f.put(i, j, c)
    return p


def io_port():
    m = Model("io_port", frames=FRAMES, frametime=TICKS, ppu=2)
    m.box((0, 0, 3), (16, 16, 16), {"north": flow(), "*": shell(), "side": shell()})
    for x in (0, 15):
        m.box((x, 0, 0), (x + 1, 16, 3), rail(), skip="s")
    m.box((1, 15, 0), (15, 16, 3), header(), skip="swe")
    m.box((7.5, 0, 0), (8.5, 15, 3), {"north": P.metal(3), "*": P.metal(1)}, skip="sud")
    for x in (1, 8.5):
        # The floor, far enough back to be inside the lowest cell and not in front of it.
        m.box((x, 0, 1), (x + 6.5, 0.5, 3), {"north": P.flat(P.K[1]), "*": P.metal(1)}, skip="swe")
    return m


# ---------------------------------------------------------------- the operating table
TILES = ((0, 0, 7, 9, P.RED[2]), (7, 0, 6, 5, P.ROSE[1]), (7, 5, 3, 4, P.RED[1]), (10, 5, 3, 4, P.ROSE[2]),
         (0, 9, 5, 4, P.ROSE[0]), (5, 9, 4, 4, P.RED[3]), (9, 9, 4, 4, P.K[0]))


def open_cell():
    """An opened cell from above: everything in it laid out, the most room to what there is most of."""
    def p(f):
        for i, j in f.each():
            f.put(i, j, P.K[4])
        for x, y, w, h, c in TILES:
            for j in range(h - 1):
                for i in range(w - 1):
                    f.put(x + 1 + i, y + 1 + j, P.lit(c, 1.0 + 0.35 * f.beat) if c != P.K[0] else c)
    return p


def pad():
    """The table top: a dark mat in a bright frame."""
    def p(f):
        for i, j in f.each():
            d = min(i, j, f.w - 1 - i, f.h - 1 - j)
            c = P.K[4] if d == 0 else P.K[3] if d == 1 else P.lit(P.K[1], 0.95 + 0.1 * P.noise(i, j, 5))
            f.put(i, j, P.INK if d == 2 else c)
    return p


def shine():
    """The underside of the lamp."""
    def p(f):
        for i, j in f.each():
            d = min(i, j, f.w - 1 - i, f.h - 1 - j)
            f.put(i, j, P.K[4] if d == 0 else P.VOLT[3] if d > 1 else P.VOLT[2])
    return p


def workbench(patient=False):
    """The table. In the world the mod lays the cell on it, when there is one; the model for the
    hand has one on it."""
    m = Model("cell_workbench", frames=FRAMES, frametime=TICKS, ppu=2)
    m1, m2, m3, m4, m5 = (P.metal(t) for t in range(1, 6))
    m.box((2, 0, 2), (14, 1.5, 14), {"side": m2, "up": P.plate(2), "down": m1})
    m.box((5.5, 1.5, 5.5), (10.5, 6, 10.5), {"side": P.slots()}, skip="ud")
    m.box((4, 6, 4), (12, 7, 12), m3)
    m.box((0.5, 7, 1.5), (15.5, 9, 14.5), {"up": pad(), "*": m3})
    if patient:
        # The patient, with its shell folded open to both sides.
        m.box((4.5, 9, 4), (11.5, 9.75, 11), {"up": open_cell(), "*": m4}, skip="d")
        for x in (3, 11.5):
            m.box((x, 9, 4.5), (x + 1.5, 9.25, 10.5), m3, skip="d")
    # Instruments, laid out in a row.
    for k, (z, n) in enumerate(((4, 3), (5, 4), (6, 2.5), (7, 3.5))):
        m.box((13.5, 9, z), (13.5 + 0.5, 9.25, z + 0.5), P.flat(P.RED[2] if k == 1 else P.K[3]), skip="d")
        m.box((14, 9, z), (14 + n * 0.3, 9.25, z + 0.5), P.flat(P.K[5]), skip="d")
    # The lamp, on an arm from the back of the table.
    m.box((7.5, 9, 13), (8.5, 15, 14), m3, skip="d")
    m.box((7.5, 15, 9), (8.5, 16, 14), m3)
    m.box((5, 14, 7), (11, 15, 12), {"down": shine(), "*": m3})
    return m


ITEMS = ["bidic", "bidic"]
FLUID = ["iidii", "ddddd"]


def cell_front(tier, fluid):
    """The face of a cell in its bay: a window on what it is for, one mark for every step in
    size under it, and the dark seat of its light."""
    keys = {"i": P.INK, "b": P.ROSE[2], "c": P.K[5], "d": P.RED[3]}
    rows = FLUID if fluid else ITEMS
    img = P.Img(FRAME_W, FRAME_H)
    img.fill(0, 0, CELL_W, CELL_H, P.K[4])
    img.fill(0, 0, CELL_W, 1, P.K[5])
    img.fill(0, 4, CELL_W, 1, P.K[2])
    img.fill(CELL_W - 1, 1, 1, 3, P.K[3])
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            img.put(2 + i, 1 + j, keys[ch])
    for i in range(SIZES):
        img.put(2 + i, 3, P.ROSE[2] if i <= tier else P.K[2])
    img.fill(9, 1, 2, 2, P.INK)
    return img


def halo():
    """The glow round a light: white, thinning out from the middle."""
    img = P.Img(FRAME_W, FRAME_H, (255, 255, 255, 0))
    for j in range(8):
        for i in range(8):
            d = max(0.0, 1.0 - ((i - 3.5) ** 2 + (j - 3.5) ** 2) ** 0.5 / 4.2)
            img.put(i, j, (255, 255, 255, int(110 * d * d)))
    return img


def patient():
    """The opened cell as the mod lays it on the Workbench, two frames high."""
    img = P.Img(FRAME_W, FRAME_H * 2)
    img.fill(0, 0, 14, 14, P.K[4])
    for x, y, w, h, c in TILES:
        img.fill(x + 1, y + 1, w - 1, h - 1, P.lit(c, 1.15) if c != P.K[0] else c)
    return img


def picture():
    """Everything the mod draws with: ten cell fronts, a white frame for the lights, the glow
    round them, and an opened cell in the room of two."""
    frames = [cell_front(t, fluid) for fluid in (False, True) for t in range(SIZES)]
    frames += [P.Img(FRAME_W, FRAME_H, (255, 255, 255)), halo()]
    out = P.Img(FRAME_W, FRAME_H * (len(frames) + 2))
    for n, img in enumerate(frames + [patient()]):
        out.paste(img, 0, n * FRAME_H)
    return out


def picture_file():
    """The picture as the mod reads it: "BNPX", width, height, then four bytes a pixel."""
    img = picture()
    return b"BNPX" + struct.pack("<II", img.w, img.h) + img.bytes()


# ---------------------------------------------------------------- only for looking at it
def _front(tier, fluid):
    img = cell_front(tier, fluid)

    def p(f):
        for i, j in f.each():
            f.put(i, j, img.get(i, j) if f.name == "north" else P.K[3])
    return p


def bay(slot):
    """The corner of bay `slot`, counted from the top left as one looks at the front."""
    return (8.5 if slot % 2 == 0 else 1.0), 12.5 - 3 * (slot // 2)


def filled_port(cells, power=True):
    """The whole IO Port with `cells`: six going in on the left, six come out on the right."""
    m = io_port()
    for slot, c in enumerate(cells):
        if c is None:
            continue
        x, y = (8.5 if slot < 6 else 1.0), 12.5 - 2.5 * (slot % 6)
        tier, fluid, colour = c
        m.box((x, y, 0.75), (x + 6.5, y + 2.5, 3), _front(tier, fluid), skip="s")
        m.box((x + 1, y + 1, 0.5), (x + 2, y + 2, 0.75), P.flat(colour if power else (30, 32, 38)), skip="s", shade=False)
    if power:
        m.box((0, 15.25, -0.05), (16, 15.75, 0), P.flat(P.mix(P.RED[2], P.RED[3], 0.5)), only="n", shade=False)
    return m


def filled(cells, power=True):
    """The whole Drive as it looks with `cells`, a list of (size, is fluid, colour) or None."""
    m = drive()
    for slot, c in enumerate(cells):
        if c is None:
            continue
        x, y = bay(slot)
        tier, fluid, colour = c
        m.box((x, y, 0.75), (x + 6.5, y + 2.5, 3), _front(tier, fluid), skip="s")
        m.box((x + 1, y + 1, 0.5), (x + 2, y + 2, 0.75), P.flat(colour if power else (30, 32, 38)), skip="s", shade=False)
    if power:
        m.box((0, 15.25, -0.05), (16, 15.75, 0), P.flat(P.mix(P.RED[2], P.RED[3], 0.5)), only="n", shade=False)
    return m
