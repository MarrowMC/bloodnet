"""The parts that sit on one face of a cable, and the form the mod reads them in.

A block model is fixed when the game starts, and one cable can carry a different part on each
of its six faces, so the mod draws parts (and the cable between them) itself. Everything here
is built the same way as the block models, facing north, and then written in two forms: an
ordinary model for the item in the hand, and a `.part` file for the mod.

A part is flat and thin, and its outline says what it does. A screen is a wide plate. The
Import Bus is a mouth, wide at the container it draws from; the Export Bus is a nozzle, narrow
at the container it fills. The Storage Bus is a flat plate, clamped against the container it
opens. What only joins or parts two cables is no wider than a cable. The end towards the cable
always shows the connector that every cable plugs into, so a part on a bare wall, which is seen
from there, still looks like one.
"""
import struct

from . import paint as P
from . import providers
from .blocks import CABLES, FRAMES, GLASS, LOOKS, M1, M2, M3, M4, TICKS, cable_arm, cable_core, cable_neck, cable_run
from .dyes import PLAIN, under
from .model import Model

MAGIC = 0x33504E42  # "BNP3"
# The order the mod counts faces in.
FACES = ("down", "up", "north", "south", "west", "east")


def _part(name, ticks=TICKS):
    return Model(name, frames=FRAMES, frametime=ticks, ppu=2)


def _step(m, half, z0, z1, sides=M3, front=None, back=None, skip=""):
    """A square slab round the middle axis, `half` to each side, from depth `z0` to `z1`."""
    m.box((8 - half, 8 - half, z0), (8 + half, 8 + half, z1),
          {"north": front or sides, "south": back or sides, "*": sides}, skip=skip)


def _inset(skin, inner, w, h=None):
    """A plate with a smaller fitting painted in its middle, `w` by `h` pixels of the block."""
    h = h or w

    def p(f):
        skin(f)
        g = P.Face(f.name, (8 - w / 2, 8 - h / 2, 0), (8 + w / 2, 8 + h / 2, 1), f.ppu, f.frame, f.frames)
        inner(g)
        f.img.paste(g.img, (f.w - g.w) // 2, (f.h - g.h) // 2)
    return p


def _screen(name, picture, w, h):
    """A screen: a wide plate with a bevelled back. It lights up in the colour of its cable."""
    m = _part(name, 2 * TICKS)
    _step(m, 6, 0, 1, front=_inset(P.plate(2, 1), picture, w, h), back=M2)
    _step(m, 5, 1, 2, M2, back=P.stud(2), skip="n")
    return m


def intake():
    """The Import Bus: a mouth that opens towards the container and narrows to the cable."""
    m = _part("intake")
    _step(m, 5, 0, 1, front=P.suction(), back=M2)
    _step(m, 4, 1, 2, M2, back=M1, skip="n")
    _step(m, 3.5, 2, 3, M3, back=P.stud(3), skip="n")
    return m


def outlet():
    """The Export Bus: a heavy collar on the cable that narrows to a nozzle at the container."""
    m = _part("outlet")
    _step(m, 2, 0, 1, M4, front=P.muzzle(), skip="s")
    _step(m, 3, 1, 2, M2, skip="s")
    _step(m, 4.5, 2, 3, M3, front=M2, back=P.stud(3))
    return m


def storage_bus():
    """The Storage Bus: one wide, flat plate against the container with a clamp at each corner, on a
    slim neck."""
    m = _part("storage_bus")
    _step(m, 6, 0, 1, P.seam(), front=P.store(), back=M2)
    for x in (2, 12):
        for y in (2, 12):
            m.box((x, y, 1), (x + 2, y + 2, 2), M4, skip="n")
    _step(m, 3.5, 1, 3, M3, back=P.stud(3), skip="n")
    return m


def flat_interface():
    """The flat Interface: a plate with the pad of the block, and a step behind it whose blue edge
    shows from all round when the pad itself is against a machine."""
    m = _part("flat_interface")
    _step(m, 6, 0, 1, front=P.pad(2), back=M2)
    _step(m, 5, 1, 2, lambda f: f.img.fill(0, 0, f.w, f.h, P.BLUE[2]), back=M2, skip="n")
    _step(m, 3.5, 2, 3, M3, back=P.stud(3), skip="n")
    return m


def toggle(name, core, rim):
    """A Toggle Bus: two flanges held apart, and between them the piece that makes or breaks the
    connection. `rim` tells the two kinds apart, `core` whether it is connected."""
    m = _part(name)
    _step(m, 4, 0, 1, rim, front=P.stud(3), back=M2)
    _step(m, 3.5, 1, 3, core, skip="ns")
    _step(m, 4, 3, 4, rim, front=M2, back=P.stud(3))
    return m


def emitter(name, on, energy=False):
    """A Level Emitter: a slim torch that stands in the core of the cable, deep enough to touch the
    thread in a glass one. The one for energy has the pale light of energy, and the ribs of an
    insulator round its stem."""
    m = Model(name, ppu=2)
    red = (P.mix(P.INK, P.RED[0], 0.8), P.RED[3], P.mix(P.RED[3], P.RED[4], 0.7))
    pale = (P.mix(P.INK, P.VOLT[0], 0.7), P.VOLT[2], P.VOLT[3])
    _step(m, 1.5, 0, 2.5, P.ember(pale if energy else red, on))
    _step(m, 1, 2.5, 7.5, M4, skip="n")
    if energy:
        _step(m, 2, 3, 3.5, P.porcelain())
        _step(m, 2, 4, 4.5, P.porcelain())
    else:
        _step(m, 2, 2.5, 3, M3)
    return m


def fiber():
    """The Quartz Fiber: two pale insulators with energy between them."""
    m = _part("fiber")
    _step(m, 3.5, 0, 1, P.porcelain(), front=P.contact())
    _step(m, 2.5, 1, 2, P.spark(), skip="ns")
    _step(m, 3.5, 2, 3, P.porcelain(), back=P.contact())
    return m


def anchor():
    """The Cable Anchor: a bolt from the face to the cable's core, on a small foot."""
    m = _part("anchor")
    _step(m, 2.5, 0, 1, M3)
    _step(m, 1, 1, 6, M4, skip="n")
    return m


# path, name, model
PARTS = [
    ("console", "Terminal", lambda: _screen("console", P.listing(), 10, 10)),
    ("monitor", "Dashboard", lambda: _screen("monitor", P.gauges(), 12, 8)),
    ("intake", "Import Bus", intake),
    ("outlet", "Export Bus", outlet),
    ("toggle", "Toggle Bus", lambda: toggle("toggle", P.link(False), M3)),
    ("toggle_inverted", "Inverted Toggle Bus", lambda: toggle("toggle_inverted", P.link(True), P.banded())),
    ("fiber", "Quartz Fiber", fiber),
    ("anchor", "Cable Anchor", anchor),
    ("pattern_terminal", "Pattern Encoding Terminal", lambda: _screen("pattern_terminal", P.writing(), 10, 10)),
    ("pattern_access_terminal", "Pattern Access Terminal", lambda: _screen("pattern_access_terminal", P.card_index(), 10, 10)),
    ("crafting_terminal", "Crafting Terminal", lambda: _screen("crafting_terminal", P.craft_grid(), 10, 10)),
    ("flat_pattern_provider", "Flat Pattern Provider", lambda: providers.flat_provider(_part("flat_pattern_provider"))),
    ("level_emitter", "Level Emitter", lambda: emitter("level_emitter", False)),
    ("energy_level_emitter", "Energy Level Emitter", lambda: emitter("energy_level_emitter", False, True)),
    ("storage_bus", "Storage Bus", storage_bus),
    ("flat_interface", "Flat Interface", flat_interface),
    ("storage_monitor", "Storage Monitor", lambda: _screen("storage_monitor", P.watching(False), 10, 10)),
    ("conversion_monitor", "Conversion Monitor", lambda: _screen("conversion_monitor", P.watching(True), 10, 10)),
]
# How a part looks while it is switched the other way than when it was placed, or locked.
SWITCHED = [
    ("toggle_on", lambda: toggle("toggle_on", P.link(True), M3)),
    ("toggle_inverted_off", lambda: toggle("toggle_inverted_off", P.link(False), P.banded())),
    ("level_emitter_on", lambda: emitter("level_emitter_on", True)),
    ("energy_level_emitter_on", lambda: emitter("energy_level_emitter_on", True, True)),
    ("storage_monitor_locked", lambda: _screen("storage_monitor_locked", P.watching(False, True), 10, 10)),
    ("conversion_monitor_locked", lambda: _screen("conversion_monitor_locked", P.watching(True, True), 10, 10)),
]
# The parts that stand on the core of their cable, which has no neck towards them.
ON_CORE = ("anchor", "level_emitter", "energy_level_emitter")
# The parts that are shown lit and upright in a slot, as a torch is.
TORCHES = {"level_emitter": lambda: emitter("level_emitter", True),
           "energy_level_emitter": lambda: emitter("energy_level_emitter", True, True)}
# How large the slimmer parts are drawn in a slot.
ICON_SCALE = 1.35
# The parts whose picture takes on the colour of their cable.
DYED = ("console", "monitor", "pattern_terminal", "pattern_access_terminal", "crafting_terminal", "storage_monitor",
        "storage_monitor_locked", "conversion_monitor", "conversion_monitor_locked")


def cables():
    """The pieces of each cable, as (file name, model, see-through)."""
    glass = {look.path: look.layer == GLASS for look in LOOKS}
    for name in CABLES:
        yield name, cable_core(name), glass[name]
        yield name + "_run", cable_run(name), glass[name]
        yield name + "_arm", cable_arm(name), glass[name]
        # A dense cable takes Cable Anchors only, and those reach the core themselves.
        if name not in ("artery", "spine"):
            yield name + "_neck", cable_neck(name), glass[name]


def jar():
    """The specimen jar in a Spatial IO Port. It stands between the claws of the stand and hangs
    in its clamp. The mod shows a small model of the piece of the world inside the glass."""
    m = Model("jar", ppu=2)
    lo, hi = 4.25, 11.75
    m.box((4.5, 3, 4.5), (11.5, 3.5, 11.5), M2, skip="d")
    m.box((lo, 3.5, lo), (hi, 12.5, hi), P.jar((lo, 3.5, hi, 12.5), 3.5), skip="ud")
    m.box((4.5, 12.5, 4.5), (11.5, 13, 11.5), {"side": M4, "up": P.plate(3, 3), "down": M2})
    m.box((6, 13, 6), (10, 14, 10), M3, skip="ud")
    return m


# The lit lines of the smart cables, one for each channel (of a Dense Smart Cable, for each four):
# how wide a line and the gap after it are, in eighths of a pixel of the block.
LINES = {"nerve": (2, 2), "spine": (4, 2)}
PIECES = {"nerve": ("run", "arm", "neck"), "spine": ("run", "arm")}


def _line_places(count, line, gap, width):
    """Where `count` lines start when they sit in the middle of a stripe, and whether each is one
    of the first four. Those stand outside and the others between them, so that a cable looks
    the same from both of its ends."""
    left = (width - count * (line + gap) + gap) // 2
    return [(left + i * (line + gap), count <= 4 or i < 2 or i >= count - 2) for i in range(count)]


def lines():
    """The lit lines of each smart cable, as (file name, part file). The picture has twelve
    frames: the first four lines while one to eight are lit, then the other lines while five to
    eight are. They are white; the mod gives the first four the colour of the cable."""
    for name, (line, gap) in LINES.items():
        half = CABLES[name]
        width = int(half * 16)
        pixels = []
        for count, first in [(n, True) for n in range(1, 9)] + [(n, False) for n in range(5, 9)]:
            places = [x for x, early in _line_places(count, line, gap, width) if early == first]
            lit = [any(x <= i < x + line for x in places) for i in range(width)]
            # Across the picture for the top and the bottom of the cable, and down it for its sides.
            pixels += [int(on) for _ in range(4) for on in lit]
            pixels += [int(on and i < 4) for on in lit for i in range(width)]
        for piece in PIECES[name]:
            z0, z1 = {"run": (8 - half, 8 + half), "arm": (0, 8 - half), "neck": (2, 8 - half)}[piece]
            lo, hi = 8 - half - 0.05, 8 + half + 0.05
            across, down = (0, 1, width, 3), (1, 4, 3, 4 + width)
            box = ((lo, lo, z0), (hi, hi, z1), {"down": across, "up": across, "west": down, "east": down})
            yield f"{name}_lines_{piece}", _file(width, 4 + width, 12, 1, False, [box], [(0, 0, 0, 0), (255,) * 4], 1, pixels)


# Added to the number of a pixel's colour when the pixel is a light.
GLOWS = 0x8000
# Longest side of a picture that Marrow takes.
LARGEST = 2048


def _glows(colour, screen):
    """Whether an undyed colour is a light, which stays bright in the dark: a near-white, or a red
    no darker than `lamp` gets between two beats. On a screen the shapes in it are lights too."""
    red, green, _, alpha = colour
    return alpha == 255 and (red >= 200 or red >= 150 and red - green >= 90 or screen and red >= 110)


def _file(wide, high, frames, ticks, glass, boxes, colours, dyes, pixels):
    """A part file (see `PartFile.decode` in part_file.blood): a header, the boxes with the
    picture rectangle of each side, the colours, then for every pixel of every frame the number
    of its colour, plus `GLOWS` for a light. Lengths are whole 256ths of a pixel."""
    lights = any(p & GLOWS for p in pixels)
    # The mod lays the dyes side by side and the frames below each other, with the lights again below.
    assert max(wide * dyes, high * frames * (1 + lights)) <= LARGEST, "Marrow takes no picture this large"
    out = [struct.pack("<9I", MAGIC, wide, high, frames, ticks, int(glass) + 2 * lights, len(boxes), dyes, len(colours) // dyes)]
    for frm, to, sides in boxes:
        uvs = [v for side in FACES for v in sides.get(side, (0, 0, 0, 0))]
        mask = sum(1 << i for i, side in enumerate(FACES) if side in sides)
        out.append(struct.pack("<30iI", *(round(v * 256) for v in (*frm, *to, *uvs)), mask))
    out += [bytes(c) for c in colours]
    return b"".join(out) + struct.pack(f"<{len(pixels)}H", *pixels)


def encode(model, glass=False, dyed=False):
    """A model as a part file. A `dyed` one has each colour once for every dye, undyed last. The
    cables have no lights of their own, like their block models."""
    model.pack()
    boxes = []
    for box in model.boxes:
        assert not box.rot, f"{model.name}: a part cannot hold a turned box"
        boxes.append((box.frm, box.to, {side: model.uv(face) for side, face in box.faces.items()}))
    dyes = range(PLAIN + 1) if dyed else (PLAIN,)
    screen, cable = model.name in DYED, model.name.split("_")[0] in CABLES
    numbers, pixels = {}, []
    for row in model.texture().px:
        for p in row:
            number = numbers.setdefault(tuple(under(p, dye) for dye in dyes), len(numbers))
            pixels.append(number + GLOWS * (not cable and _glows(under(p, PLAIN), screen)))
    colours = [c[k] for k in range(len(dyes)) for c in numbers]
    return _file(model.size, model.size, model.frames, model.frametime, glass, boxes, colours, len(dyes), pixels)
