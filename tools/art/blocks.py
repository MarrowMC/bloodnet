"""The look of every bloodnet block: a dark machine around something red and alive. The flat parts
that sit on cables are in parts.py.

The first rule is purpose: the shape says the job. Someone who has never read the manual should
be able to name what a block is for from across a room.
    Controller       keeps the network alive: dark steel with fine circuits that follow the
                     machine its blocks form together, in slowly changing colours
    Drive            holds storage cells: a server rack, ten bays behind an open front, and a wall
                     of them is one rack
    IO Port          empties and fills cells: two magazines of them in the same rack, with arrows
                     from the one on the left to the one on the right
    Cell Workbench   opens a cell up: an operating table with the cell on it, under a lamp
    Crafting CPU     thinks: one machine however many blocks it is made of, in one steel frame, with
                     light that runs in the seams from block to block, banks of memory that fill up
                     with the size, chips, and a screen with the job on it
    Pattern Provider hands out work: the Interface's cube with a mint hatch on every side, open where
                     it sends to and shut where it does not
    Interface        where other machines meet the network: a full cube with the same blue pad of
                     nested squares on every side, the one thing here that is as cool as the Controller
    Assembler        crafts: a dark room in the same cube with a window on every side, where the mod shows
                     what is being made, and a line of light round the windows while it is
    Fabrication line makes chips: up to sixteen machines that are one long showcase, with a table and a line of
                     light through all of them. A mint lamp and a rack of masks is the Lithography Machine, a
                     green bath the Etcher, a copper bell the Deposition Chamber. Every closed side has a
                     port in its middle, as wide as a cable and a Provider's opening
    Mask Writer      draws the masks for them: a sheet of glass on a slope, and a bridge with a pen over it
    These four are modelled in Blockbench: the sources are in tools/art/blockbench
    Network Bridge   joins two networks: two links of a chain, one red, one pale
    Cables           more seams and more girth for more traffic; a smart one has a dark window
                     along each side, where the mod draws a lit line for every channel
    Energy Cell      a battery: a can with a pole on top and a stack of lit bars in its window
    Dense Cell       eight of those batteries in a rack, as it is made from eight
    Creative Cell    never runs down: a plain purple cube marked with the endless loop
    Creative Source  makes any power: a plain purple cube marked with a bolt
    Energy Acceptor  takes outside power on any side: a wall socket on each of its six
    Generator        burns fuel: a brick firebox with grates, a fire and a chimney
    Passive Gen.     a trickle for the network: a pacemaker, with one pulse on its screen and two leads
    Access Point     talks through the air: a mast on a wall plate, inside the waves it sends
    Spatial Pylon    marks out a piece of the world: a length of lattice mast with a lit thread
    Spatial IO Port  a stand for a specimen jar: a seat and four claws under an open lid

The design language, which every block is held to:

Metal is dark and machined. A surface is tone 2, a frame, flange or clamp is tone 3, and an
    edge catches the light in tone 4, half a pixel wide. Bores and gaps are INK.
Red is blood, never paint. It shows only where the network flows or lives: the seam of a
    cable, the bore of a socket, a living part, a screen or gauge, an item on its way. No red
    stripes or trim, and none at all on a Casing, which is not part of the network. All of it beats
    together, once every 24 ticks.
Energy is blood heated to a warm white. It is seen only where power is held or arrives: the bars
    of a cell, the contacts of a socket, a trace, the heart of a flame. It does not beat, it holds
    steady with a slow ripple, so stored power and stored items never look alike: an energy cell
    is a pale stack in a dark can, a storage cell a cartridge with a coloured light. A power block
    still has its red foot and stud, because it is still part of the network. Insulators are the
    same pale tone, unlit.
Purple means creative only. A block that survival cannot make is a plain purple cube with a mark on
    its sides, see `creative`: no model, no lights, no foot. Nothing else is purple, apart from
    cables and parts someone dyed.
Lines are thin. Structure is one pixel, a foot is two, a seam is a half or a whole pixel.
A machine stands on one foot: a flat 14 by 14 plinth, two high, with a lit seam round it that
    says it is alive. Above that it is a jar or an open frame, whichever shows its work best. The
    Drive has no foot and fills its whole block, so that a wall of them is one rack. So does the
    Interface, which is the same on every side and has no top or bottom, and with it the Pattern
    Provider and the Assembler, which stand together in walls and cubes, and the blocks of a crafting
    CPU and of a fabrication line, which have a steel frame with a red thread in it round all of them. The Energy
    Acceptor is a fitting rather than a machine: it sits between the network and something outside
    it, looks the same from all six sides, and has no foot.
Everything connects one way: a stud, a red bore in an ink ring, at the middle of a side. A
    cable ends in one, and every lid and foot has one. There is exactly one way for a cable to
    meet a machine: the machine grows a hookup, a flange with a stud, on the wall it is met at,
    and shows nothing there otherwise. Something solid waits at mid height, four pixels in,
    for the hookup's neck to hold on to.

Each function builds a model out of boxes in the 0..16 space of a block. Parts that turn with
a block (a cable arm, a hookup) are built facing north and rotated by the blockstate.
"""
from . import controller
from . import crafting as C
from . import drives
from . import machines
from . import paint as P
from . import providers
from .model import Model

M1, M2, M3, M4, M5 = (P.metal(tone) for tone in range(1, 6))
# Every animated model runs through its frames in the same 24 ticks, or two or three times that,
# so the whole network beats as one.
FRAMES, TICKS = 8, 3


def _model(name, frames=FRAMES, ticks=TICKS):
    return Model(name, frames=frames, frametime=ticks, ppu=2)


# ---------------------------------------------------------------- cables
# A cable is one line of constant thickness: every part of it shares the same cross-section, so
# a run has no lump where one block ends and the next begins. The pieces meet end to end:
# the middle (a joint, or a straight piece) fills the core cube and an arm fills the rest.
# name -> half the thickness of the cable
CABLES = {"capillary": 2, "vein": 2.5, "artery": 3.5, "nerve": 3, "spine": 4}
SLEEVE = {"vein": P.sleeve, "artery": P.conduit, "nerve": P.track, "spine": P.dense_track}


def _length(m, name, z0, z1, ends="ns"):
    """A length of cable along z, left open at the `ends` where it carries on."""
    half = CABLES[name]
    lo, hi = 8 - half, 8 + half
    if name == "capillary":
        m.box((lo, lo, z0), (hi, hi, z1), {"north": P.bead(), "south": P.bead(), "*": P.tube()}, skip=ends)
    else:
        m.box((lo, lo, z0), (hi, hi, z1), SLEEVE[name]("z"), skip=ends)


def _thread(m, z0, z1):
    """The lit thread inside the Glass Cable. The game draws see-through sides in order of how
    far their middles are, so the thread is cut to the same lengths as the glass round it;
    otherwise a stretch of it goes missing behind glass that was drawn first."""
    m.box((7.5, 7.5, z0), (8.5, 8.5, z1), P.pulse(), skip="ns", shade=False)


def cable_core(name):
    """The joint, for bends, tees, crossings and loose ends."""
    m = _model(name)
    lo, hi = 8 - CABLES[name], 8 + CABLES[name]
    if name == "capillary":
        m.box((lo, lo, lo), (hi, hi, hi), P.bead())
        m.box((7.25, 7.25, 7.25), (8.75, 8.75, 8.75), P.pulse(), shade=False)
    else:
        m.box((lo, lo, lo), (hi, hi, hi), SLEEVE[name](None))
    return m


def cable_run(name):
    """The middle of a straight run, which carries the pattern of the arms straight through."""
    m = _model(name + "_run")
    _length(m, name, 8 - CABLES[name], 8 + CABLES[name])
    if name == "capillary":
        _thread(m, 6, 10)
    return m


def cable_arm(name):
    """One arm, from the middle to the north face. A dark cable is capped at the far end, since
    what it meets there can be narrower; glass is not, or the cap would show through."""
    m = _model(name + "_arm")
    _length(m, name, 0, 8 - CABLES[name], ends="ns" if name == "capillary" else "s")
    if name == "capillary":
        _thread(m, 0, 6)
        _thread(m, 6, 8)
    return m


def cable_neck(name):
    """The shorter arm that ends at the plate of a part."""
    m = _model(name + "_neck")
    _length(m, name, 2, 8 - CABLES[name])
    if name == "capillary":
        _thread(m, 2, 6)
        _thread(m, 6, 8)
    return m


def cable_item(name):
    """What a cable looks like in the hand: a short stub, so that its thickness shows in the slot."""
    m = _model(name + "_item")
    if name in ("nerve", "spine"):
        lo, hi = 8 - CABLES[name], 8 + CABLES[name]
        m.box((lo, lo, 3.5), (hi, hi, 12.5), SLEEVE[name]("z", True))
        return m
    _length(m, name, 3.5, 12.5, ends="")
    if name == "capillary":
        m.box((7.25, 7.25, 4), (8.75, 8.75, 12), P.pulse(), shade=False)
    return m


# ---------------------------------------------------------------- connectors
def hookup():
    """Where a cable plugs into a machine: a flange on the wall and a neck to the clamp."""
    m = Model("hookup", ppu=2)
    m.box((5, 5, 0), (11, 11, 1), {"north": P.stud(3), "*": M3})
    m.box((7, 7, 1), (9, 9, 4), {"south": M4, "*": M2}, skip="n")
    return m


# ---------------------------------------------------------------- the chassis
def _foot(m):
    """The plinth under every machine, with a socket below for a cable from underneath."""
    m.box((1, 0, 1), (15, 2, 15), {"side": P.foot(), "up": P.plate(2), "down": P.stud(2)})


def _posts(m):
    for x in (1, 14):
        for z in (1, 14):
            m.box((x, 2, z), (x + 1, 15, z + 1), M3, skip="ud")


def _open_lid(m, lo, y):
    """A one pixel frame from `lo` to its mirror image, with four spokes to a stud."""
    hi = 16 - lo
    for z in (lo, hi - 1):
        m.box((lo, y, z), (hi, y + 1, z + 1), M3)
    for x in (lo, hi - 1):
        m.box((x, y, lo + 1), (x + 1, y + 1, hi - 1), M3, skip="ns")
    for a, b in ((lo + 1, 6), (10, hi - 1)):
        m.box((7.5, y, a), (8.5, y + 1, b), M3, skip="ns")
        m.box((a, y, 7.5), (b, y + 1, 8.5), M3, skip="we")
    m.box((6, y, 6), (10, 16, 10), {"up": P.stud(3), "*": M3})


# ---------------------------------------------------------------- machines
def shunt():
    """The Network Bridge: two links of a chain, hung from the lid and held from the foot, one
    lit and one pale, for the two networks it joins."""
    m = _model("shunt")
    _foot(m)
    _posts(m)
    _open_lid(m, 1, 15)
    # A thin hoop round the middle, for the hookups to hold on to.
    for z in (4, 11):
        m.box((4, 7.5, z), (12, 8.5, z + 1), M3)
    for x in (4, 11):
        m.box((x, 7.5, 5), (x + 1, 8.5, 11), M3, skip="ns")

    def link(y0, y1, across, paint):
        def bar(a0, a1, b0, b1):
            lo, hi = (a0, b0, 7.25), (a1, b1, 8.75)
            if across == "z":
                lo, hi = (7.25, b0, a0), (8.75, b1, a1)
            m.box(lo, hi, paint)
        bar(5.5, 10.5, y0, y0 + 1.5)
        bar(5.5, 10.5, y1 - 1.5, y1)
        bar(5.5, 7, y0 + 1.5, y1 - 1.5)
        bar(9, 10.5, y0 + 1.5, y1 - 1.5)
    link(6.5, 14, "x", P.lit_metal())
    link(3, 10, "z", M5)
    m.box((7, 14, 7), (9, 15, 9), M3, skip="u")
    m.box((6, 2, 6), (10, 3, 10), M3, skip="d")
    return m


# ---------------------------------------------------------------- power
def _can(m, r, y0, y1, wall, notch=1):
    """An upright can round the middle of the block, `r` from there to each wall, with its four
    corners cut back so that it reads as round."""
    a, b, c, d = 8 - r, 8 + r, 8 - r + notch, 8 + r - notch
    m.box((c, y0, a), (d, y1, b), {"north": wall, "south": wall, "*": M2}, skip="ud")
    m.box((a, y0, c), (b, y1, d), {"west": wall, "east": wall, "*": M2}, skip="ud")


def _collar(m, r, y0, y1):
    """A band round a can, following its cut corners."""
    a, b = 8 - r, 8 + r
    m.box((a + 1, y0, a), (b - 1, y1, b), M3)
    for lo in (a, b - 1):
        m.box((lo, y0, a + 1), (lo + 1, y1, b - 1), M3, skip="e" if lo < 8 else "w")


def cell():
    """The Energy Cell: one big battery standing on its foot, with its charge in a window and
    a bright pole on top."""
    m = _model("cell")
    _foot(m)
    _can(m, 5, 3, 13, P.charge())
    _collar(m, 5.5, 2, 3)
    _collar(m, 5.5, 13, 14)
    m.box((6, 14, 6), (10, 16, 10), {"up": P.stud(3), "*": M5}, skip="d")
    return m


def dense_cell():
    """The Dense Energy Cell: eight small batteries in a rack, four on the foot and four on a
    shelf, all wired to the spine up the middle."""
    m = _model("dense_cell")
    _foot(m)
    m.box((7, 2, 7), (9, 15, 9), M2, skip="ud")
    m.box((2, 7.5, 2), (14, 8.5, 14), M3)
    for y, top in ((2, 6.75), (8.5, 13.75)):
        for x in (4.5, 11.5):
            for z in (4.5, 11.5):
                m.box((x - 2.25, y, z - 2.25), (x + 2.25, top, z + 2.25), {"side": P.charge(), "*": M3}, skip="d")
                m.box((x - 1, top, z - 1), (x + 1, 7.5 if y == 2 else 15, z + 1), M5, skip="ud")
    _open_lid(m, 2, 15)
    return m


def core_cell():
    """The Core Energy Cell: one battery the size of the block, banded like a pressure vessel."""
    m = _model("core_cell")
    _foot(m)
    _can(m, 6, 2, 14, P.charge(), notch=2)
    for y in (2, 5, 8, 11, 14):
        _collar(m, 6.5, y, y + 1)
    m.box((5, 15, 5), (11, 16, 11), {"up": P.stud(3), "*": M5}, skip="d")
    return m


def interface():
    """The Interface: a cube in a thin frame, with the same pad set into each side. The frame is
    as deep as the flange of a hookup, so a cable meets the block flush."""
    m = _model("interface")
    m.box((1, 1, 1), (15, 15, 15), P.pad(4))
    for u in (0, 15):
        for v in (0, 15):
            m.box((0, u, v), (16, u + 1, v + 1), M3)
            m.box((u, 1, v), (u + 1, 15, v + 1), M3, skip="ud")
            m.box((u, v, 1), (u + 1, v + 1, 15), M3, skip="ns")
    return m


def creative(name, mark):
    """A block that only creative mode has: a plain purple cube with a mark on every side."""
    return _model(name, frames=1).box((0, 0, 0), (16, 16, 16), P.creative(mark))


NAMES = {"n": "north", "s": "south", "w": "west", "e": "east", "u": "up", "d": "down"}


def acceptor():
    """The Energy Acceptor: a power socket on every side, each on a ribbed insulator, round a
    coil that turns what comes in into the network's own."""
    m = _model("acceptor")
    m.box((4.5, 4.5, 4.5), (11.5, 11.5, 11.5), {"up": P.winding("x"), "down": P.winding("x"), "*": P.winding("y")})
    for side in "nsweud":
        axis = {"w": 0, "e": 0, "u": 1, "d": 1}.get(side, 2)
        ends = ("we", "ud", "ns")[axis]

        def box(lo, hi, a, b, paint, skip=""):
            f, t = [lo] * 3, [hi] * 3
            f[axis], t[axis] = (a, b) if side in "wdn" else (16 - b, 16 - a)
            m.box(tuple(f), tuple(t), paint, skip=skip)
        box(3.5, 12.5, 0.5, 1.5, {NAMES[side]: P.socket(), "*": M3})
        box(6.5, 9.5, 1.5, 4.5, M1, ends)
        box(5.5, 10.5, 2, 2.75, P.porcelain())
        box(5, 11, 3.25, 3.75, P.porcelain())
    return m


def burner():
    """The Generator: a brick firebox with a grate in every wall and the fire behind the bars,
    under a hood that steps in to a chimney."""
    m = _model("burner")
    _foot(m)
    m.box((3, 2, 3), (13, 6.5, 13), P.fire(), skip="ud", shade=False)
    for x in (2, 12):
        for z in (2, 12):
            m.box((x, 2, z), (x + 2, 6.5, z + 2), P.brick(), skip="ud")
    for a in (5, 7.5, 10):
        for lo in (2.25, 13):
            m.box((a, 2, lo), (a + 1, 6.5, lo + 0.75), M4, skip="ud")
            m.box((lo, 2, a), (lo + 0.75, 6.5, a + 1), M4, skip="ud")
    m.box((2, 6.5, 2), (14, 10.5, 14), {"side": P.brick(), "*": M2}, skip="u")
    m.box((1.5, 10.5, 1.5), (14.5, 11.5, 14.5), M3)
    m.box((4, 11.5, 4), (12, 13, 12), P.brick(), skip="d")
    m.box((6, 13, 6), (10, 16, 10), {"up": P.stud(3), "*": P.brick()}, skip="d")
    m.box((5.5, 14.5, 5.5), (10.5, 15.5, 10.5), M3)
    return m


def pacemaker():
    """The Passive Generator: a small sealed can with one steady pulse on its screen, and two
    leads that carry it down into the foot."""
    m = _model("pacemaker")
    m.box((3, 0, 3), (13, 2, 13), {"side": P.foot(), "up": P.plate(2), "down": P.stud(2)})
    _can(m, 4, 2, 11, P.trace())
    m.box((4.5, 11, 4.5), (11.5, 12.5, 11.5), M3)
    m.box((7, 12.5, 7), (9, 15, 9), M5, skip="ud")
    m.box((6, 15, 6), (10, 16, 10), {"up": P.stud(3), "*": M3})
    for a, b in ((3.5, 3.5), (12, 11.25)):
        m.box((a, 2, a), (a + 0.5, 11.25, a + 0.5), P.flat(P.RED[2]), skip="ud")
        m.box((b, 11.25, b), (b + 1.25, 12.25, b + 1.25), M4)
    return m


# ---------------------------------------------------------------- wireless access
def _plug(m, back, reach):
    m.box((5.5, 5.5, back), (10.5, 10.5, back + 0.75), M3, skip="n")
    m.box((6.75, 6.75, back + 0.75), (9.25, 9.25, reach), M2, skip="n")


def access_point(name="access_point", back=16, reach=22):
    """The Wireless Access Point: a mast on a wall plate, with a lit bead at its tip and three
    hoops that open towards the wall, as waves do as they travel."""
    m = _model(name)
    z = back
    m.box((4.5, 4.5, z - 1), (11.5, 11.5, z), {"north": P.plate(2, 4), "*": M3})
    m.box((6, 6, z - 2), (10, 10, z - 1), M3, skip="s")
    m.box((7.25, 7.25, z - 10), (8.75, 8.75, z - 2), M2, skip="ns")
    m.box((7, 7, z - 12), (9, 9, z - 10), P.glow(), shade=False)
    for k, r in ((8.75, 2.5), (6.25, 4), (3.75, 5.5)):
        a, b = 8 - r, 8 + r
        z0, z1 = z - k, z - k + 0.75
        for lo in (a, b - 0.75):
            m.box((a, lo, z0), (b, lo + 0.75, z1), M3)
            m.box((lo, a + 0.75, z0), (lo + 0.75, b - 0.75, z1), M3, skip="ud")
        m.box((a + 0.75, 7.75, z0 + 0.125), (7.25, 8.25, z1 - 0.125), M2, skip="we")
        m.box((8.75, 7.75, z0 + 0.125), (b - 0.75, 8.25, z1 - 0.125), M2, skip="we")
    _plug(m, back, reach)
    return m


# ---------------------------------------------------------------- spatial storage
def _truss(m, z0, z1):
    """A length of lattice mast along z: four thin rails and the lit thread between them."""
    for x in (4.5, 10.5):
        for y in (4.5, 10.5):
            m.box((x, y, z0), (x + 1, y + 1, z1), M3, skip="ns")


def pylon():
    """The Spatial Pylon: one joint of the mast, a small cage round a lit bead."""
    m = _model("spatial_pylon")
    lo, hi = 4.5, 11.5
    for a in (lo, hi - 1):
        for b in (lo, hi - 1):
            m.box((lo, a, b), (hi, a + 1, b + 1), M3)
            m.box((a, lo + 1, b), (a + 1, hi - 1, b + 1), M3, skip="ud")
            m.box((a, b, lo + 1), (a + 1, b + 1, hi - 1), M3, skip="ns")
    m.box((6.75, 6.75, 6.75), (9.25, 9.25, 9.25), P.glow(), shade=False)
    return m


def pylon_arm():
    """The mast from the joint to the north face: rails, one rung, and the thread."""
    m = _model("spatial_pylon_arm")
    _truss(m, 0, 4.5)
    for a in (4.5, 11):
        m.box((5.5, a, 1.5), (10.5, a + 0.5, 2.5), M2, skip="we")
        m.box((a, 5.5, 1.5), (a + 0.5, 10.5, 2.5), M2, skip="ud")
    m.box((7.5, 7.5, 0), (8.5, 8.5, 6.75), P.pulse(), skip="ns", shade=False)
    return m


def port():
    """The Spatial IO Port: a stand for a specimen jar. The seat and four claws are empty until
    the mod shows a jar between them."""
    m = _model("spatial_port")
    _foot(m)
    _posts(m)
    m.box((4, 2, 4), (12, 3, 12), {"side": M3, "up": P.plate(2, 3)}, skip="d")
    for x in (3, 12):
        for z in (3, 12):
            m.box((x, 2, z), (x + 1, 4.5, z + 1), M4, skip="d")
    # The lid is a frame with a hanging clamp, open round the clamp so light falls in.
    for a in (1, 13):
        m.box((1, 15, a), (15, 16, a + 2), {"up": M3, "*": M3})
        m.box((a, 15, 3), (a + 2, 16, 13), M3, skip="ns")
    for frm, to in (((3, 15.25, 7), (6, 15.75, 9)), ((10, 15.25, 7), (13, 15.75, 9)),
                    ((7, 15.25, 3), (9, 15.75, 6)), ((7, 15.25, 10), (9, 15.75, 13))):
        m.box(frm, to, M2)
    m.box((6, 14, 6), (10, 16, 10), {"up": P.stud(3), "down": P.glow(), "*": M3})
    return m


# ---------------------------------------------------------------- walls
def cover():
    """The Casing: a plain panel in a thin frame, for closing a wall. No red: it is inert."""
    m = Model("cover", ppu=2)
    m.box((0.5, 0.5, 0.5), (15.5, 15.5, 15.5), P.panel())
    for u in (0, 15):
        for v in (0, 15):
            m.box((0, u, v), (16, u + 1, v + 1), M3)
            m.box((u, 1, v), (u + 1, 15, v + 1), M3, skip="ud")
            m.box((u, v, 1), (u + 1, v + 1, 15), M3, skip="ns")
    return m


# ---------------------------------------------------------------- the table
SOLID, CUTOUT, GLASS = "solid", "cutout", "translucent"
PLAIN, FACING, LINKS, TURNED, CORE, AIMED, CPU, LINE = "plain", "facing", "links", "turned", "core", "aimed", "cpu", "line"


class Look:
    """One block: its name, its model parts, and what the game needs to know about it.

    `parts` maps a suffix to a model builder ("" is the block's own model). `state` says how
    the block changes shape: not at all, by hanging on a face and looking away from it, by turning its front
    to the player who places it, or by growing a part towards each neighbour it is linked to. That part is the
    block's own `part` suffix or a `shared` model, and `sides` are the sides it can appear on. A `CORE` joins
    blocks of its own kind only, on all six sides, shows how its network does, and is put together from the
    pieces in controller.py. A `CPU` joins the other blocks of its crafting CPU, shows whether that runs, and is
    put together from the pieces in crafting.py. Their one model here is for the hand. An `AIMED` block grows
    parts like any other, and each of its sides is `_open` or `_shut`: all are open, or just the one it works
    with. A `LINE` turns its front to the player, joins the machines of its fabrication line on its left and right as
    seen from the front, and shows whether that runs: its parts are named `_on` or `_off`, then the sides it is
    joined on, as in `_on_lr`. `item` is the suffix of the model shown in the hand, and `slot` that of a simpler one for
    the slots of an inventory, with a sheet of its own, for blocks whose front is too fine for one; else it is the same. Blocks with the same `sheet`
    share their textures: one for what never changes and one for what moves.
    """

    def __init__(self, path, name, parts, layer=SOLID, light=0, box=(0, 0, 0, 16, 16, 16), state=PLAIN,
                 part=None, sides="nsewud", item="", shared=None, sheet=None, slot=None):
        self.path, self.name, self.parts = path, name, parts
        self.layer, self.light, self.box, self.state = layer, light, box, state
        self.part, self.sides, self.item, self.shared, self.sheet, self.slot = part, sides, item, shared, sheet, slot


def _cable(path, name, layer, light, box):
    return Look(path, name, {"": lambda: cable_core(path), "_run": lambda: cable_run(path),
                             "_arm": lambda: cable_arm(path), "_item": lambda: cable_item(path)},
                layer, light, box, LINKS, part="_arm", item="_item")


def _cpu(path, name):
    """A block of the crafting CPU. All give the same light: the game shades one that gives none in another
    way, and that would show where two of them meet."""
    return Look(path, name, {"": lambda: C.whole(path)}, SOLID, 4, state=CPU)


def _line(path, name, kind):
    """A machine of a fabrication line. All give the same light, for the same reason as those of a CPU."""
    parts = {"": lambda: machines.hand(kind), "_slot": lambda: machines.slot(kind)}
    for on in (True, False):
        for joined in ("", "l", "r", "lr"):
            parts[("_on" if on else "_off") + ("_" + joined if joined else "")] = lambda joined=joined, on=on: machines.body(kind, path, joined, on)
    return Look(path, name, parts, SOLID, 6, state=LINE, sheet="fab", slot="_slot")


LOOKS = [
    Look("cover", "Casing", {"": cover}),
    Look("heart", "Controller", {"": controller.whole}, CUTOUT, 7, state=CORE),
    _cable("capillary", "Glass Cable", GLASS, 3, (5, 5, 5, 11, 11, 11)),
    _cable("vein", "Covered Cable", SOLID, 3, (5, 5, 5, 11, 11, 11)),
    _cable("artery", "Dense Cable", SOLID, 4, (4, 4, 4, 12, 12, 12)),
    _cable("nerve", "Smart Cable", SOLID, 3, (5, 5, 5, 11, 11, 11)),
    _cable("spine", "Dense Smart Cable", SOLID, 4, (4, 4, 4, 12, 12, 12)),
    Look("drive", "Drive", {"": drives.drive}, SOLID, 2, state=TURNED),
    Look("cell_workbench", "Cell Workbench", {"": drives.workbench, "_set": lambda: drives.workbench(True)}, SOLID, 6,
         state=TURNED, item="_set"),
    Look("io_port", "IO Port", {"": drives.io_port}, SOLID, 2, state=TURNED),
    _cpu("cortex", "Crafting Unit"),
    _cpu("craft_storage_1k", "1k Crafting Storage"),
    _cpu("craft_storage_4k", "4k Crafting Storage"),
    _cpu("craft_storage_16k", "16k Crafting Storage"),
    _cpu("craft_storage_64k", "64k Crafting Storage"),
    _cpu("craft_storage_256k", "256k Crafting Storage"),
    _cpu("co_processor", "Co-Processing Unit"),
    _cpu("crafting_monitor", "Crafting Monitor"),
    Look("pattern_provider", "Pattern Provider",
         {"": providers.provider, "_frame": providers.provider_frame, "_open": lambda: providers.provider_side(True),
          "_shut": lambda: providers.provider_side(False)}, SOLID, 3, state=AIMED, shared="hookup"),
    Look("interface", "Interface", {"": interface}, SOLID, 3, state=LINKS, shared="hookup"),
    Look("workcell", "Assembler", {"": providers.assembler, "_port": providers.assembler_port}, SOLID, 4, state=LINKS,
         part="_port"),
    Look("shunt", "Network Bridge", {"": shunt}, SOLID, 7, (1, 0, 1, 15, 16, 15), LINKS,
         sides="nsew", shared="hookup"),
    Look("acceptor", "Energy Acceptor", {"": acceptor}, SOLID, 3, (1, 0, 1, 15, 16, 15), LINKS, sides="nsew",
         shared="hookup"),
    Look("cell", "Energy Cell", {"": cell}, SOLID, 4, (1, 0, 1, 15, 16, 15), LINKS, sides="nsew",
         shared="hookup"),
    Look("dense_cell", "Dense Energy Cell", {"": dense_cell}, SOLID, 5, (1, 0, 1, 15, 16, 15), LINKS, sides="nsew",
         shared="hookup"),
    Look("core_cell", "Core Energy Cell", {"": core_cell}, SOLID, 6, (1, 0, 1, 15, 16, 15), LINKS, sides="nsew",
         shared="hookup"),
    Look("creative_cell", "Creative Energy Cell", {"": lambda: creative("creative_cell", P.LOOP)}),
    Look("creative_source", "Creative Energy Source", {"": lambda: creative("creative_source", P.BOLT)}),
    Look("burner", "Generator", {"": burner}, SOLID, 8, (1, 0, 1, 15, 16, 15), LINKS, sides="nsew",
         shared="hookup"),
    Look("pacemaker", "Passive Generator", {"": pacemaker}, SOLID, 3, (3, 0, 3, 13, 16, 13), LINKS, sides="nsew",
         shared="hookup"),
    Look("access_point", "Wireless Access Point",
         {"": access_point, "_item": lambda: access_point("access_point_item", 14, 15)}, SOLID, 5,
         (2, 2, 4, 14, 14, 16), FACING, item="_item"),
    _line("lithography_machine", "Lithography Machine", "litho"),
    _line("etcher", "Etcher", "etcher"),
    _line("deposition_chamber", "Deposition Chamber", "chamber"),
    Look("mask_writer", "Mask Writer", {"": lambda: machines.body("writer", "mask_writer", "", False), "_item": lambda: machines.hand("writer"),
                                        "_slot": lambda: machines.slot("writer")}, SOLID, 5, state=TURNED, item="_item", sheet="fab", slot="_slot"),
    Look("spatial_pylon", "Spatial Pylon", {"": pylon, "_arm": pylon_arm}, SOLID, 6, (4, 4, 4, 12, 12, 12), LINKS,
         part="_arm"),
    Look("spatial_port", "Spatial IO Port", {"": port}, SOLID, 6, (1, 0, 1, 15, 16, 15), LINKS, sides="nsew",
         shared="hookup"),
]
# Models that more than one block uses.
SHARED = {"hookup": hookup}
