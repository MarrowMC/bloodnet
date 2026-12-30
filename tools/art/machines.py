"""The three machines of a fabrication line, the Mask Writer, and what a Lithography Machine has in it with Projection optics. They are made in Blockbench, see bbmodel.py; here they
become block models, the model for the hand, and the measures that the mod needs to draw what moves in them.
"""
from . import bbmodel
from .model import Model

FILES = {"litho": "lithography_machine", "etcher": "etcher", "chamber": "deposition_chamber", "writer": "mask_writer",
         "projection": "lithography_machine_projection"}
SIDES = {"l": "left", "r": "right"}

# Measures that wafers go by, in pixels of a block that looks north: x runs to the left as one looks at it, y up, and z
# away from the front. The radius of a wafer, how high its face is on the table, and how far its middle is behind the front.
WAFER, FACE, MID = 3.0, 6.25, 4.75
# How far the fork brings a mask forward, and how low its middle is on the wafer.
MASK_OUT, LENS = 5.9, 9.75
# The bath of the Etcher: from where to where along x and z, its floor, its rim, and the top of the acid.
BATH = {"x": (2.75, 13.25), "z": (9.75, 13.25), "low": 2.0, "rim": 7.75, "top": 6.9}
# The table of the Mask Writer: its middle, how far it leans, how high a plate's face and the tip of the pen are over it,
# and half a plate.
EASEL, LEAN, NIB, SHEET = (8.0, 8.1, 7.4), 45.0, 0.6, 3.75

_FILES = {}


def file(kind):
    if kind not in _FILES:
        _FILES[kind] = bbmodel.File(FILES[kind])
    return _FILES[kind]


def body(kind, name, joined="", on=True):
    """What of a machine stands still. `joined` says on which sides another one follows: "", "l", "r" or "lr"."""
    gone = {("run_" if s not in joined else "end_") + way for s, way in SIDES.items()}
    return file(kind).model(name, lambda at: at[0] == "casing" and not gone & set(at), on)


def hand(kind):
    """The whole machine as one model, with its tools at rest."""
    m = Model(kind, 1, 2, bbmodel.PPU)
    for part in ("casing", "tool"):
        file(kind).model(kind, lambda at: at[0] == part and not {"run_left", "run_right"} & set(at), True, m)
    return m


def slot(kind):
    """The machine as it lies in a slot of the inventory, where a pixel of the block is not even one of the screen: a file
    of its own, with the same frame, but a shallow window with little in it, and lights that are wide enough to be seen."""
    return bbmodel.File(FILES[kind] + "_item").model(kind + "_slot", lambda at: at[0] == "item")


def piece(kind, name):
    """Something that the mod puts into the machine, and the place it is measured from."""
    return file(kind).model(name, lambda at: at[-1] == "piece_" + name), file(kind).pivot("piece_" + name)
