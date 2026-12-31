"""Writes bloodnet's models, textures, block states, names, drops and recipes.

Run from the repository root:  python tools/gen_assets.py
Everything under mods/bloodnet/assets and mods/bloodnet/data comes from this file, so change
it here and run it again rather than editing the output.
"""
import json
import os
import struct
import sys
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from art import blocks as art  # noqa: E402
from art import chips  # noqa: E402
from art import controller  # noqa: E402
from art import crafting  # noqa: E402
from art import drives  # noqa: E402
from art import dyes  # noqa: E402
from art import facades  # noqa: E402
from art import items as storage  # noqa: E402
from art import glyphs  # noqa: E402
from art import parts, patterns  # noqa: E402
from art import preview  # noqa: E402
from art import providers  # noqa: E402
from art import tunnels  # noqa: E402
from art import wafers  # noqa: E402
from art.model import share, split  # noqa: E402
import fab_data  # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mods", "bloodnet")
NS = "bloodnet"

# ---------------------------------------------------------------- xxh64 (ids are xxh64 of "ns:path")
P1, P2, P3, P4, P5 = (11400714785074694791, 14029467366897019727, 1609587929392839161,
                      9650029242287828579, 2870177450012600261)
M = (1 << 64) - 1


def _rotl(x, r):
    return ((x << r) | (x >> (64 - r))) & M


def _round(acc, inp):
    return (_rotl((acc + inp * P2) & M, 31) * P1) & M


def xxh64(data, seed=0):
    n, i = len(data), 0
    if n >= 32:
        v = [(seed + P1 + P2) & M, (seed + P2) & M, seed, (seed - P1) & M]
        while i + 32 <= n:
            for k in range(4):
                v[k] = _round(v[k], struct.unpack_from("<Q", data, i)[0])
                i += 8
        h = (_rotl(v[0], 1) + _rotl(v[1], 7) + _rotl(v[2], 12) + _rotl(v[3], 18)) & M
        for k in range(4):
            h = ((h ^ _round(0, v[k])) * P1 + P4) & M
    else:
        h = (seed + P5) & M
    h = (h + n) & M
    while i + 8 <= n:
        h = (_rotl(h ^ _round(0, struct.unpack_from("<Q", data, i)[0]), 27) * P1 + P4) & M
        i += 8
    if i + 4 <= n:
        h = (_rotl(h ^ (struct.unpack_from("<I", data, i)[0] * P1) & M, 23) * P2 + P3) & M
        i += 4
    while i < n:
        h = (_rotl(h ^ (data[i] * P5) & M, 11) * P1) & M
        i += 1
    h ^= h >> 33
    h = (h * P2) & M
    h ^= h >> 29
    h = (h * P3) & M
    h ^= h >> 32
    return h


# ---------------------------------------------------------------- pixels
def drawn(rows):
    """A 16 by 16 picture from text: i ink, 1 to 5 metal from dark to bright, a to e red."""
    keys = dict(zip("i12345abcde", [art.P.INK] + art.P.K[1:] + art.P.RED[:5]))
    return [[keys.get(ch) for ch in row.ljust(16)] for row in rows]


def tex_filament():
    """Fiber: a loose coil of the Glass Cable's thread, clipped at both ends."""
    return drawn([
        "",
        "           44   ",
        "          4335  ",
        "         c4333  ",
        "     ccccdc43   ",
        "   ccdddddcc    ",
        "  cddbbbbcddc   ",
        "  cdb    bcdc   ",
        "  cdc     bdc   ",
        "  bcdcc  bcdc   ",
        "   bcddcccdcb   ",
        "    4bccdcbb    ",
        "   4335bbb      ",
        "   3334         ",
        "    33          ",
        ""])


def tex_stethoscope():
    """Network Tool: a hand probe with a small screen, ending in a plug."""
    return drawn([
        "            55  ",
        "           5cc4 ",
        "          54cc3 ",
        "         44433  ",
        "        4333    ",
        "     445332     ",
        "    4iiii32     ",
        "   4iidiii3     ",
        "  4iidcdii31    ",
        "  4idiiicd31    ",
        "  43iiiii31     ",
        "   43iii31      ",
        "   344331       ",
        "  34c211        ",
        "  2331          ",
        "   22           "])


def tex_wireless_booster():
    """Wireless Booster: a stub of mast with a lit bead, sending waves out both ways."""
    return drawn([
        "",
        "   b        b   ",
        "  c   bccb   c  ",
        " c   c    c   c ",
        " c  c  cc  c  c ",
        " c  c cddc c  c ",
        " c  c cddc c  c ",
        "  c  c cc c  c  ",
        "   b  4334  b   ",
        "       32       ",
        "      4332      ",
        "       32       ",
        "      4332      ",
        "     443322     ",
        "    44333222    ",
        "    22222211    "])


def tex_wireless_terminal():
    """Wireless Terminal: the Terminal's list on a slab for one hand, with a stub of mast."""
    return drawn([
        "           cd   ",
        "           cc   ",
        "           33   ",
        "   4444444443   ",
        "   4333333332   ",
        "   43iiiiii32   ",
        "   43icci5i32   ",
        "   43iiiiii32   ",
        "   43i5icci32   ",
        "   43iiiiii32   ",
        "   43iddi5i32   ",
        "   43iiiiii32   ",
        "   4333333332   ",
        "   43c353c332   ",
        "   4322222222   ",
        "    22222222    "])


def tex_wireless_crafting_terminal():
    """Wireless Crafting Terminal: the same slab and mast, with a recipe in a crafting grid."""
    return drawn([
        "            cd  ",
        "            cc  ",
        "            33  ",
        "  444444444443  ",
        "  4iiiiiiiiii2  ",
        "  4iddiddiddi2  ",
        "  4iddiddiddi2  ",
        "  4iiiiiiiiii2  ",
        "  4i22iddi22i2  ",
        "  4i22iddi22i2  ",
        "  4iiiiiiiiii2  ",
        "  4i22iddi22i2  ",
        "  4i22iddi22i2  ",
        "  4iiiiiiiiii2  ",
        "  433333333332  ",
        "   2222222222   "])


def tex_spatial_cell_2():
    """Spatial Cell 2: a specimen bottle with one small thing in it."""
    return drawn([
        "",
        "",
        "",
        "      4433      ",
        "      3322      ",
        "     443332     ",
        "    5iiiiii4    ",
        "    5iiiiii3    ",
        "    45iiiii3    ",
        "    4iiccii3    ",
        "    4iidcii3    ",
        "    4iiccii3    ",
        "    43222213    ",
        "    43211113    ",
        "     333332     ",
        ""])


def tex_spatial_cell_16():
    """Spatial Cell 16: a wider jar with a house and a tree on a slab of ground."""
    return drawn([
        "",
        "    44443333    ",
        "    33332222    ",
        "   4444433332   ",
        "  5iiiiiiiiii3  ",
        "  5iiiiiiiiii3  ",
        "  45iiiiiccii3  ",
        "  4iiiiicccci3  ",
        "  4iiciiccbci3  ",
        "  4icccii4bii3  ",
        "  4i5d5ii4iii3  ",
        "  4i5i5ii4iii3  ",
        "  433333333323  ",
        "  422222222213  ",
        "   3332222222   ",
        ""])


def tex_spatial_cell_128():
    """Spatial Cell 128: a bell jar over a whole skyline."""
    return drawn([
        "      4433      ",
        "    55444433    ",
        "  55iiiiiiii33  ",
        " 5iiiiiiiiiiii3 ",
        " 5iiiiiiciiiii3 ",
        " 45iiiii5iiiii3 ",
        " 4iiiiii5iiiii3 ",
        " 4iiccic5ciiii3 ",
        " 4icccc5d5iici3 ",
        " 4iiccb5555ccc3 ",
        " 4ii4ii5d5dbci3 ",
        " 4ii4ii55554ii3 ",
        " 43333333333323 ",
        " 42222222222213 ",
        "4433333333333322",
        "3322222222222211"])


def png(img):
    raw = b""
    for row in img:
        raw += b"\x00" + b"".join(bytes((0, 0, 0, 0)) if c is None else bytes((c[0], c[1], c[2], 255)) for c in row)

    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 16, 16, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


# ---------------------------------------------------------------- content tables
# path, display name, texture
ITEMS = [
    ("filament", "Fiber", tex_filament),
    ("lattice", "Logic Circuit", chips.LOGIC),
    ("stethoscope", "Network Tool", tex_stethoscope),
    ("wireless_booster", "Wireless Booster", tex_wireless_booster),
    ("wireless_terminal", "Wireless Terminal", tex_wireless_terminal),
    ("wireless_crafting_terminal", "Wireless Crafting Terminal", tex_wireless_crafting_terminal),
    ("spatial_cell_2", "Spatial Cell 2", tex_spatial_cell_2),
    ("spatial_cell_16", "Spatial Cell 16", tex_spatial_cell_16),
    ("spatial_cell_128", "Spatial Cell 128", tex_spatial_cell_128),
    ("memory_card", "Memory Card", storage.memory_card),
] + storage.ITEMS + patterns.ITEMS + chips.ITEMS
# Those that chips.py has no icon for yet look like the plain one of their kind.
ITEMS += [(path, name, {"mask": chips.mask(), "die": chips.die(None), "circuit": chips.circuit(), "quartz": chips.wafer()}.get(
    path.split("_")[0], chips.boule())) for path, name in fab_data.PROJECTION if path not in {p for p, _, _ in ITEMS}]
# The sides a linked block can grow a part towards, in the order of the block state's
# properties, with the turn that points a north-facing part that way.
SIDES = [("down", "d", {"x": 90}), ("east", "e", {"y": 90}), ("north", "n", {}),
         ("south", "s", {"y": 180}), ("up", "u", {"x": 270}), ("west", "w", {"y": 270})]
# Registry paths of the blocks that stand in for a cable and for a Hub with parts, without their number.
STAND_INS = ("ganglion", "septum")
LAYER = {art.SOLID: 0, art.CUTOUT: 1, art.GLASS: 2}
STATE = {art.PLAIN: 0, art.FACING: 1, art.LINKS: 2, art.TURNED: 3, art.CORE: 4, art.AIMED: 5, art.CPU: 6, art.LINE: 7}


def mc(name):
    return "minecraft:" + name


def any_of(cable):
    """A cable of this kind in any colour, or none."""
    return f"#{NS}:{cable}"


def bn(name):
    return NS + ":" + name


F, I = bn("filament"), mc("iron_ingot")
# The circuits, by what a block or card does with them: work things out, store, move, talk to other blocks and to
# players, handle energy, and measure. Those of Projection are for what is further down in the game: wireless,
# everything from 16k on, and doing more at once. The Spatial IO Port and the Network Bridge have Logic only because
# they wait for the circuits of still finer optics.
LOGIC, MEMORY, ROUTING, INTERFACE, POWER, SENSOR, RADIO, DENSE_MEMORY, PROCESSOR = [
    bn(circuit) for _, circuit, *_ in fab_data.CIRCUITS]
# A storage component takes three of the size below it.
COMPONENTS = [("1k", ["QQQ", "RLR", "III"], {"Q": mc("quartz"), "R": mc("redstone"), "L": MEMORY, "I": I})] + [
    (size, ["DLD", "CCC", "IGI"],
     {"D": mc(dust), "L": MEMORY if size == "4k" else DENSE_MEMORY, "C": bn(f"cell_component_{below}"), "I": I,
      "G": mc(middle)})
    for size, below, dust, middle in (("4k", "1k", "redstone", "glass"), ("16k", "4k", "glowstone_dust", "glass"),
                                      ("64k", "16k", "glowstone_dust", "diamond"),
                                      ("256k", "64k", "amethyst_shard", "diamond"))]
# name, count, pattern, key
SHAPED = [
    ("cover", 8, ["III", "IFI", "III"], {"I": I, "F": F}),
    ("heart", 1, ["ILI", "LDL", "ILI"], {"I": I, "L": LOGIC, "D": mc("diamond")}),
    ("capillary", 8, ["FFF", "GGG", "FFF"], {"F": F, "G": mc("glass")}),
    ("vein", 4, ["FIF", "FIF", "FIF"], {"F": F, "I": I}),
    ("artery", 2, ["VGV", "VGV", "VGV"], {"V": any_of("vein"), "G": mc("gold_ingot")}),
    ("drive", 1, ["IFI", "LCL", "IFI"], {"I": I, "F": F, "L": MEMORY, "C": mc("chest")}),
    ("cell_workbench", 1, ["IGI", "FLF", "ICI"], {"I": I, "G": mc("glowstone_dust"), "F": F, "L": MEMORY, "C": mc("chest")}),
    ("io_port", 1, ["IHI", "DLD", "IFI"], {"H": mc("hopper"), "D": bn("drive"), "L": MEMORY, "I": I, "F": F}),
    ("console", 1, ["FGF", "FLF", "III"], {"F": F, "G": mc("glass_pane"), "L": INTERFACE, "I": I}),
    ("intake", 1, ["IHI", "FLF", "IFI"], {"I": I, "H": mc("hopper"), "F": F, "L": ROUTING}),
    ("outlet", 1, ["IFI", "FLF", "IDI"], {"I": I, "D": mc("dropper"), "F": F, "L": ROUTING}),
    ("storage_bus", 1, ["IPI", "FLF", "ICI"], {"I": I, "P": mc("sticky_piston"), "F": F, "L": ROUTING, "C": mc("chest")}),
    ("cortex", 1, ["III", "LLL", "FFF"], {"I": I, "L": LOGIC, "F": F}),
    ("craft_storage_1k", 1, ["RQR", "QUQ", "RQR"], {"R": mc("redstone"), "Q": mc("quartz"), "U": bn("cortex")}),
    ("craft_storage_4k", 1, ["RLR", "SGS", "RSR"], {"R": mc("redstone"), "L": MEMORY, "G": mc("glass"), "S": bn("craft_storage_1k")}),
    ("craft_storage_16k", 1, ["RLR", "SGS", "RSR"], {"R": mc("glowstone_dust"), "L": DENSE_MEMORY, "G": mc("glass"), "S": bn("craft_storage_4k")}),
    ("craft_storage_64k", 1, ["RLR", "SGS", "RSR"], {"R": mc("glowstone_dust"), "L": DENSE_MEMORY, "G": mc("glass"), "S": bn("craft_storage_16k")}),
    ("craft_storage_256k", 1, ["RLR", "SGS", "RSR"], {"R": mc("diamond"), "L": DENSE_MEMORY, "G": mc("glass"), "S": bn("craft_storage_64k")}),
    ("co_processor", 1, ["FLF", "LUL", "FLF"], {"F": F, "L": PROCESSOR, "U": bn("cortex")}),
    ("crafting_monitor", 1, ["FGF", "GUG", "FGF"], {"F": F, "G": mc("glass_pane"), "U": bn("cortex")}),
    ("interface", 1, ["IGI", "HLD", "IGI"], {"I": I, "G": mc("glass"), "H": mc("hopper"), "L": INTERFACE, "D": mc("dropper")}),
    ("pattern_provider", 1, ["ITI", "FLF", "ITI"], {"I": I, "T": mc("crafting_table"), "F": F, "L": INTERFACE}),
    ("workcell", 1, ["ICI", "FLF", "IPI"], {"I": I, "C": mc("crafting_table"), "F": F, "L": LOGIC, "P": mc("piston")}),
    ("toggle", 1, ["ITI", "FLF"], {"I": I, "T": mc("redstone_torch"), "F": F, "L": ROUTING}),
    ("anchor", 4, ["III", " I "], {"I": mc("iron_nugget")}),
    ("shunt", 2, ["IEI", "FLF", "IEI"], {"I": I, "E": mc("ender_pearl"), "F": F, "L": LOGIC}),
    ("monitor", 1, ["FGF", "GLG", "FGF"], {"F": F, "G": mc("glass_pane"), "L": INTERFACE}),
    ("storage_monitor", 1, ["FGF", "GEG", "FLF"], {"F": F, "G": mc("glass_pane"), "E": mc("item_frame"), "L": SENSOR}),
    ("stethoscope", 1, ["F F", "F F", " I "], {"F": F, "I": I}),
    ("tunnel", 1, [" I ", "ILI", "FFF"], {"I": I, "L": PROCESSOR, "F": F}),
    ("memory_card", 1, ["GLG", "IRI"], {"L": MEMORY, "I": I, "G": mc("gold_ingot"), "R": mc("redstone")}),
    ("acceptor", 1, ["IGI", "FLF", "IGI"], {"I": I, "G": mc("gold_ingot"), "F": F, "L": POWER}),
    ("cell", 1, ["FRF", "RLR", "FRF"], {"F": F, "R": mc("redstone_block"), "L": POWER}),
    ("dense_cell", 1, ["CCC", "CLC", "CCC"], {"C": bn("cell"), "L": POWER}),
    ("core_cell", 1, ["CCC", "CNC", "CCC"], {"C": bn("dense_cell"), "N": mc("nether_star")}),
    ("burner", 1, ["III", "IUI", "FRF"], {"I": I, "U": mc("furnace"), "F": F, "R": mc("redstone_block")}),
    ("pacemaker", 1, ["FAF", "ALA", "FAF"], {"F": F, "A": mc("amethyst_shard"), "L": POWER}),
    ("wireless_booster", 2, [" E ", "FRF", " I "], {"E": mc("ender_pearl"), "F": F, "R": mc("redstone_block"), "I": I}),
    ("access_point", 1, [" B ", "FLF", "III"], {"B": bn("wireless_booster"), "F": F, "L": RADIO, "I": I}),
    ("wireless_terminal", 1, [" B ", " T ", " E "],
     {"B": bn("wireless_booster"), "T": bn("console"), "E": bn("cell")}),
    ("wireless_crafting_terminal", 1, [" B ", " T ", " E "],
     {"B": bn("wireless_booster"), "T": bn("crafting_terminal"), "E": bn("cell")}),
    ("spatial_pylon", 4, ["GFG", "FEF", "GFG"], {"G": mc("glass"), "F": F, "E": mc("ender_pearl")}),
    ("spatial_port", 1, ["IPI", "GLG", "IPI"], {"I": I, "P": bn("spatial_pylon"), "G": mc("glass"), "L": LOGIC}),
    ("spatial_cell_2", 1, ["GLG", "GEG", "III"], {"G": mc("glass"), "L": MEMORY, "E": mc("ender_pearl"), "I": I}),
    ("spatial_cell_16", 1, ["GJG", "JLJ", "GJG"], {"G": mc("glass"), "J": bn("spatial_cell_2"), "L": DENSE_MEMORY}),
    ("spatial_cell_128", 1, ["GJG", "JLJ", "GJG"], {"G": mc("glass"), "J": bn("spatial_cell_16"), "L": DENSE_MEMORY}),
    ("blank_pattern", 2, ["DQD", "GGG", "III"], {"G": mc("glass"), "D": mc("glowstone_dust"), "Q": mc("quartz"), "I": I}),
    ("cell_housing", 1, ["IGI", "F F", "III"], {"I": I, "G": mc("glass_pane"), "F": F}),
    ("view_cell", 1, ["FAF", "ALA", "FAF"], {"F": F, "A": mc("glass_pane"), "L": MEMORY}),
    ("card_inverter", 1, ["GRG", "ILI"], {"G": mc("gold_nugget"), "R": mc("redstone_torch"), "I": I, "L": LOGIC}),
    ("card_equal", 1, ["GRG", "ILI"], {"G": mc("gold_nugget"), "R": mc("comparator"), "I": I, "L": ROUTING}),
    ("card_overflow", 1, ["GRG", "ILI"], {"G": mc("gold_nugget"), "R": mc("lava_bucket"), "I": I, "L": ROUTING}),
    ("card_fuzzy", 1, ["GRG", "ILI"], {"G": mc("gold_nugget"), "R": "#minecraft:wool", "I": I, "L": LOGIC}),
    ("card_acceleration", 1, ["GRG", "ILI"], {"G": mc("gold_nugget"), "R": mc("diamond"), "I": I, "L": PROCESSOR}),
    ("card_capacity", 1, ["GRG", "ILI"], {"G": mc("gold_nugget"), "R": mc("chest"), "I": I, "L": MEMORY}),
    ("card_redstone", 1, ["GRG", "ILI"], {"G": mc("gold_nugget"), "R": mc("redstone"), "I": I, "L": SENSOR}),
    ("card_crafting", 1, ["GRG", "ILI"], {"G": mc("gold_nugget"), "R": mc("crafting_table"), "I": I, "L": LOGIC}),
    ("card_energy", 1, ["GRG", "ILI"], {"G": mc("gold_nugget"), "R": bn("cell"), "I": I, "L": POWER}),
] + [(f"cell_component_{size}", 1, pattern, key) for size, pattern, key in COMPONENTS]
SHAPELESS = [
    ("filament", 4, [I, mc("redstone"), mc("redstone")]),
    ("fiber", 2, [mc("quartz"), mc("glass"), F]),
    ("crafting_terminal", 1, [bn("console"), mc("crafting_table"), INTERFACE]),
    ("pattern_terminal", 1, [bn("crafting_terminal"), INTERFACE]),
    ("pattern_access_terminal", 1, [bn("console"), bn("pattern_provider"), PROCESSOR]),
    ("flat_pattern_provider", 1, [bn("pattern_provider")]),
    ("flat_interface", 1, [bn("interface")]),
    ("conversion_monitor", 1, [bn("storage_monitor"), bn("intake"), bn("outlet")]),
    ("toggle_inverted", 1, [bn("toggle"), mc("redstone_torch")]),
    ("level_emitter", 1, [mc("redstone_torch"), SENSOR]),
    ("energy_level_emitter", 1, [mc("redstone_torch"), mc("quartz"), SENSOR]),
    ("nerve", 1, [any_of("vein"), mc("redstone"), mc("glowstone_dust")]),
    ("spine", 1, [any_of("artery"), mc("redstone"), mc("glowstone_dust")]),
] + [(f"item_cell_{size}", 1, [bn("cell_housing"), bn(f"cell_component_{size}")]) for size in storage.SIZES] + [
    (f"fluid_cell_{size}", 1, [bn("cell_housing"), bn(f"cell_component_{size}"), mc("copper_ingot")])
    for size in storage.SIZES]
# Written patterns turn back into blank ones.
WIPED = ["crafting_pattern", "stonecutting_pattern", "smithing_pattern", "processing_pattern"]


# Every file written in this run.
WROTE = set()


def write(rel, data):
    WROTE.add(rel)
    path = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    mode = "wb" if isinstance(data, bytes) else "w"
    with open(path, mode, **({} if isinstance(data, bytes) else {"encoding": "utf-8", "newline": "\n"})) as f:
        f.write(data if isinstance(data, (bytes, str)) else json.dumps(data, indent=2) + "\n")


def write_texture(name, model, dye=dyes.PLAIN):
    """Writes the texture sheet of a model, in one of the dyes if it has them, and returns its
    resource name."""
    write(f"assets/{NS}/textures/block/{name}.png", model.texture().png(dye))
    if model.mcmeta():
        write(f"assets/{NS}/textures/block/{name}.png.mcmeta", model.mcmeta())
    return f"{NS}:block/{name}"


def write_model(name, model):
    """Writes one box model with its texture sheet."""
    ref = write_texture(name, model)
    write(f"assets/{NS}/models/block/{name}.json", model.json(ref, ref))


def write_split(sheet, models):
    """Writes the models in `models` (by name) with two textures for all of them: `sheet` has the sides that never
    change, and `sheet`_light, many pictures long, only those that do, if there are any."""
    halves = {name: split(m) for name, m in models.items()}
    skins, moves = {}, any(moving.boxes for _, moving in halves.values())
    for n, end in enumerate(("skin", "light") if moves else ("skin",)):
        share([pair[n] for pair in halves.values()])
        skins[end] = write_texture(sheet + ("_light" if n else ""), next(iter(halves.values()))[n])
    for name, (still, moving) in halves.items():
        write(f"assets/{NS}/models/block/{name}.json", {
            "parent": "minecraft:block/block", "textures": {**skins, "particle": skins["skin"]},
            "elements": still.elements() + moving.elements("#light")})


def front_display(model):
    """Shows something flat from the front, big enough to fill an inventory slot."""
    lo, hi = model.bounds()
    k = round(min(2.0, 15.0 / max(hi[0] - lo[0], hi[1] - lo[1])), 3)
    hand = {"rotation": [0, 200, 0], "translation": [0, 3, 2], "scale": [0.5, 0.5, 0.5]}
    return {"gui": {"rotation": [0, 180, 0], "scale": [k, k, k]},
            "fixed": {"rotation": [0, 180, 0], "scale": [1, 1, 1]},
            "firstperson_righthand": hand, "firstperson_lefthand": hand}


def icon_display(look, model):
    """How a block much smaller than its space sits in an inventory slot: big enough to read.

    Something that hangs on a face is shown from the front. Anything else keeps the usual
    corner view, scaled up until its longest side fills the slot the way a whole block would.
    """
    if look.state == art.FACING:
        return front_display(model)
    lo, hi = model.bounds()
    size = [hi[i] - lo[i] for i in range(3)]
    k = round(min(2.0, 0.625 * 16.0 / max(size)), 3)
    return {"gui": {"rotation": [30, 225, 0], "scale": [k, k, k]}}


# The turn that shows a block's front on the left in a slot. The game lights that side twice as bright as the right one,
# where the usual turn has it, and brighter still with the light it uses for flat items.
SLOT_TURN = [30, 135, 0]


def write_slot(look):
    """An item that looks simpler in a slot than in the hand, on the ground and in a frame."""
    name = f"{look.path}{look.slot}"
    write(f"assets/{NS}/models/item/{name}.json", {"parent": f"{NS}:block/{name}", "gui_light": "front",
                                                   "display": {"gui": {"rotation": SLOT_TURN, "scale": [0.625, 0.625, 0.625]}}})
    slot, hand = ({"type": "minecraft:model", "model": f"{NS}:item/{model}"} for model in (name, look.path))
    write(f"assets/{NS}/items/{look.path}.json", {"model": {"type": "minecraft:select", "property": "minecraft:display_context",
                                                            "cases": [{"when": "gui", "model": slot}], "fallback": hand}})


def part_display(path, model):
    """A screen is shown from the front. A slimmer part is known by its outline, so it is turned
    half to its side and moved to the middle of the slot. A torch stands upright on its edge."""
    if path in parts.DYED:
        return front_display(model)
    turn = (115, 0, 45) if path in parts.TORCHES else (20, 235, 0)
    lo, hi = model.bounds()
    k = round(min(2 if path in parts.TORCHES else parts.ICON_SCALE, 14 / max(hi[i] - lo[i] for i in range(3))), 3)
    gui = {"rotation": [*turn], "scale": [k, k, k]}
    # Its middle is not the block's, and the game turns about the block's.
    x, y, z = preview.rotated(((lo[0] + hi[0]) / 2 - 8, (lo[1] + hi[1]) / 2 - 8, (lo[2] + hi[2]) / 2 - 8), *turn[:2])
    gui["translation"] = [round(-x * k, 3), round(-y * k, 3), 0]
    return {**front_display(model), "gui": gui}


# How a model built facing north is turned to face each way.
TURNS = {"north": {}, "east": {"y": 90}, "south": {"y": 180}, "west": {"y": 270}, "up": {"x": 270}, "down": {"x": 90}}
# The two ends of a straight run along each axis, and the turn that lays a north-south run along it.
RUNS = [(("north", "south"), {}), (("east", "west"), {"y": 90}), (("down", "up"), {"x": 90})]


def _straight(ends):
    """True for a cable linked on exactly these two opposite sides."""
    return {side: "true" if side in ends else "false" for side, _, _ in SIDES}


def _junction():
    """True for every other cable: a corner, a tee, a crossing, a dead end or one on its own.

    Either no pair of opposite sides is linked on both, or one is and so is some third side.
    """
    cases = []
    (a, _), (b, _), (c, _) = RUNS
    for i in a:
        for j in b:
            for k in c:
                cases.append({i: "false", j: "false", k: "false"})
    for ends, _ in RUNS:
        for side, _, _ in SIDES:
            if side not in ends:
                cases.append({ends[0]: "true", ends[1]: "true", side: "true"})
    return {"OR": cases}


def blockstate(look, path=None):
    """The block state file of `look`, or of the block at `path` that is the same but for its colour."""
    path = path or look.path
    base = {"model": f"{NS}:block/{path}"}
    if look.state == art.FACING:
        return {"variants": {f"facing={side}": dict(base, **turn) for side, turn in TURNS.items()}}
    if look.state == art.TURNED:
        return {"variants": {f"facing={side}": dict(base, **TURNS[side]) for side in ("north", "south", "west", "east")}}
    if look.state == art.LINKS:
        part = f"{NS}:block/{look.shared or path + look.part}"
        if "_run" in look.parts:
            # A straight run swaps the core for a piece that carries the cable straight through.
            run = {"model": f"{NS}:block/{path}_run"}
            parts = [{"when": _junction(), "apply": base}]
            parts += [{"when": _straight(ends), "apply": dict(run, **turn)} for ends, turn in RUNS]
        else:
            parts = [{"apply": base}]
        for side, letter, turn in SIDES:
            if letter in look.sides:
                parts.append({"when": {side: "true"}, "apply": dict({"model": part}, **turn)})
        return {"multipart": parts}
    if look.state == art.AIMED:
        parts = [{"apply": {"model": base["model"] + "_frame"}}]
        for side, _, turn in SIDES:
            others = "|".join(name for name, _, _ in SIDES if name != side)
            parts.append({"when": {"aim": "all|" + side}, "apply": dict({"model": base["model"] + "_open"}, **turn)})
            parts.append({"when": {"aim": others}, "apply": dict({"model": base["model"] + "_shut"}, **turn)})
            parts.append({"when": {side: "true"}, "apply": dict({"model": f"{NS}:block/{look.shared}"}, **turn)})
        return {"multipart": parts}
    if look.state == art.LINE:
        out = {}
        for on in (True, False):
            for side in ("north", "south", "west", "east"):
                for left in (True, False):
                    for right in (True, False):
                        joined = ("l" if left else "") + ("r" if right else "")
                        model = base["model"] + ("_on" if on else "_off") + ("_" + joined if joined else "")
                        key = f"active={str(on).lower()},front={side},left={str(left).lower()},right={str(right).lower()}"
                        out[key] = {"model": model, **TURNS[side]}
        return {"variants": out}
    return {"variants": {"": base}}


# What the state of a Controller says when it looks each way.
MOODS = {controller.RUN: {"active": "true", "alarm": "false"}, controller.OFF: {"active": "false", "alarm": "false"},
         controller.FAULT: {"alarm": "true"}}


def write_faces(name, sheet):
    """The models of one side of a block, by what is joined to it, on one texture: {joined: [model, ...]}."""
    every = share([m for pictures in sheet.values() for m in pictures])
    skin = write_texture(name, every[0])
    out = {}
    for joined, pictures in sheet.items():
        out[joined] = []
        for n, m in enumerate(pictures):
            path = f"{name}_{joined or 'alone'}" + (f"_{n}" if n else "")
            write(f"assets/{NS}/models/block/{path}.json", {
                "parent": "minecraft:block/block", "textures": {"skin": skin, "particle": skin}, "elements": m.elements()})
            out[joined].append(f"{NS}:block/{path}")
    return out


def one_of(pictures, turn):
    """What a block state shows: one of these models, turned."""
    out = [{"model": model, **{axis: angle for axis, angle in zip("xy", turn) if angle}} for model in pictures]
    return out if len(out) > 1 else out[0]


def write_core(look):
    """The faces a Controller is put together from in the world, steel and lines, and the rule for each."""
    bodies = write_faces(look.path + "_steel", controller.bodies())
    circuits = {state: write_faces(f"{look.path}_{state}", controller.circuits(state)) for state in MOODS}
    rules = []
    for joined, turn, on, off in controller.faces(preview.TURNS, preview.turned):
        sides = {**{side: "true" for side in on}, **{side: "false" for side in off}}
        rules.append({"when": sides, "apply": one_of(bodies[joined], turn)})
        for state, when in MOODS.items():
            rules.append({"when": {**when, **sides}, "apply": one_of(circuits[state][joined], turn)})
    stops = write_faces(look.path + "_stop", controller.stops())
    for edge, turn, on in controller.closed(preview.TURNS, preview.turned):
        rules.append({"when": {side: "true" for side in on}, "apply": one_of(stops[edge], turn)})
    write(f"assets/{NS}/blockstates/{look.path}.json", {"multipart": rules})


def write_cpu(look, frames):
    """The faces a block of a crafting CPU is put together from in the world, and the rule for each: what it is,
    and the frame on the edges where its CPU ends. `frames` are the models of that, lit and dark."""
    rules = []
    for on in (True, False):
        lit = {"active": "true" if on else "false"}
        faces = write_faces(f"{look.path}_{'on' if on else 'off'}", {"face": crafting.panels(look.path, on)})["face"]
        for side, turn in preview.TURNS.items():
            rules.append({"when": {**lit, side: "false"}, "apply": one_of(faces, turn)})
        for joined, turn, near, free in controller.faces(preview.TURNS, preview.turned):
            if joined in frames[on]:
                sides = {**{side: "true" for side in near}, **{side: "false" for side in free}}
                rules.append({"when": {**lit, **sides}, "apply": one_of(frames[on][joined], turn)})
    write(f"assets/{NS}/blockstates/{look.path}.json", {"multipart": rules})


def looks_blood():
    """The table the mod reads to register each block the way its model needs."""
    lines = ["namespace bloodnet", "",
             "// Generated by tools/gen_assets.py from tools/art/blocks.py. Do not edit by hand.", "",
             "/// How one block looks to the game: its render layer, light, outline box in pixels,",
             "/// how it changes shape (0 never, 1 mounts on a face and looks away from it, 2 grows a",
             "/// part towards each linked side, 3 turns its front to the player, 4 joins its own kind and",
             "/// shows how its network does, 5 is as 2 and shows the side it works with, 6 joins the other",
             "/// blocks of its CPU and shows whether that runs, 7 is a machine of a fabrication line) and the",
             "/// sides it can link on, one bit per `Side`.",
             "pub struct BlockLook {", "    pub path: str", "    pub layer: u8", "    pub light: u8",
             "    pub x0: u8", "    pub y0: u8", "    pub z0: u8", "    pub x1: u8", "    pub y1: u8", "    pub z1: u8",
             "    pub state: u8", "    pub sides: u8", "}", "",
             "/// The name of each link property, in the order the game sorts them.",
             "pub fn link_props() -> Vec<str> {",
             "    [" + ", ".join(f'"{side}"' for side, _, _ in SIDES) + "]", "}", "",
             "/// Every block bloodnet registers.", "pub fn all_looks() -> Vec<BlockLook> {", "    ["]
    for look in art.LOOKS:
        mask = 0
        if look.state in (art.LINKS, art.CORE, art.AIMED, art.CPU):
            for i, (_, letter, _) in enumerate(SIDES):
                if letter in look.sides:
                    mask |= 1 << i
        x0, y0, z0, x1, y1, z1 = look.box
        lines.append(f'        BlockLook {{ path: "{look.path}", layer: {LAYER[look.layer]}u8, light: {look.light}u8, '
                     f'x0: {x0}u8, y0: {y0}u8, z0: {z0}u8, x1: {x1}u8, y1: {y1}u8, z1: {z1}u8, '
                     f'state: {STATE[look.state]}u8, sides: {mask}u8 }},')
    lines += ["    ]", "}", "",
              "/// One dye: its registry path, how it starts a name, and the colour of a light in",
              "/// it, as red, green, blue and full alpha.",
              "pub struct Dye {", "    pub path: str", "    pub name: str", "    pub light: u32", "}", "",
              "/// Every dye, by the number a cable's colour is saved as.", "pub fn all_dyes() -> Vec<Dye> {", "    ["]
    for path, name, _, (r, g, b) in dyes.DYES:
        lines.append(f'        Dye {{ path: "{path}", name: "{name}", light: 0x{r:02X}{g:02X}{b:02X}FFu32 }},')
    lines += ["    ]", "}", ""]
    with open(os.path.join(ROOT, "looks_gen.blood"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines))


def write_loot(path):
    """A block that drops itself."""
    write(f"data/{NS}/loot_table/blocks/{path}.json", {
        "type": "minecraft:block",
        "pools": [{"rolls": 1, "entries": [{"type": "minecraft:item", "name": f"{NS}:{path}"}],
                   "conditions": [{"condition": "minecraft:survives_explosion"}]}],
    })


def write_dyed(look, models, display, lang):
    """Writes the sixteen dyed blocks of a cable: its own `models` with other pictures. Returns
    their registry paths."""
    paths = []
    for number, (dye, name, _, _) in enumerate(dyes.DYES):
        path = f"{dye}_dyed_{look.path}"
        ref = write_texture(path, models[""], number)
        for suffix in models:
            write(f"assets/{NS}/models/block/{path}{suffix}.json",
                  {"parent": f"{NS}:block/{look.path}{suffix}", "textures": {"skin": ref, "particle": ref}})
        write(f"assets/{NS}/models/item/{path}.json", {"parent": f"{NS}:block/{path}{look.item}", "display": display})
        write(f"assets/{NS}/blockstates/{path}.json", blockstate(look, path))
        write_loot(path)
        lang[f"block.{NS}.{path}"] = f"{name} {look.name}"
        # Eight cables around a dye. Any colour will do, so a dyed cable can be dyed again.
        write_recipe(path, {
            "type": "minecraft:crafting_shaped", "category": "misc", "group": f"{NS}:dyed_{look.path}",
            "pattern": ["CCC", "CDC", "CCC"], "key": {"C": any_of(look.path), "D": mc(dye + "_dye")},
        }, path, 8)
        paths.append(path)
    every = [f"{NS}:{path}" for path in [look.path] + paths]
    write(f"data/{NS}/tags/item/{look.path}.json", {"replace": False, "values": every})
    # A bucket of water washes the dye out.
    write_recipe(look.path + "_washed", {
        "type": "minecraft:crafting_shaped", "category": "misc",
        "pattern": ["CCC", "CWC", "CCC"], "key": {"C": any_of(look.path), "W": mc("water_bucket")},
    }, look.path, 8)
    return paths


def write_recipe(name, recipe, result, count):
    write(f"data/{NS}/recipe/{name}.json", {**recipe, "result": {"id": f"{NS}:{result}", "count": count}})


def main():
    lang = {}
    dyed = []
    sheets = {}
    for name, make in art.SHARED.items():
        write_model(name, make())
    cpu_frames = {on: write_faces("cpu_frame_" + ("on" if on else "off"), {joined: [m] for joined, m in crafting.frames(on).items()})
                  for on in (True, False)}
    for look in art.LOOKS:
        path = look.path
        item = {"parent": f"{NS}:block/{path}{look.item}"}
        models = {suffix: make() for suffix, make in look.parts.items()}
        if look.sheet:
            for suffix, m in models.items():
                sheets.setdefault(look.sheet + ("_slot" if suffix == look.slot else ""), {})[path + suffix] = m
        else:
            share(list(models.values()))
            ref = write_texture(path, models[""])
            for suffix, model in models.items():
                write(f"assets/{NS}/models/block/{path}{suffix}.json", model.json(ref, ref))
                if suffix and suffix == look.item:
                    item["display"] = icon_display(look, model)
        write(f"assets/{NS}/models/item/{path}.json", item)
        if look.slot:
            write_slot(look)
        if look.state == art.CORE:
            write_core(look)
        elif look.state == art.CPU:
            write_cpu(look, cpu_frames)
        else:
            write(f"assets/{NS}/blockstates/{path}.json", blockstate(look))
        write_loot(path)
        lang[f"block.{NS}.{path}"] = look.name
        if path in art.CABLES:
            dyed += write_dyed(look, models, item["display"], lang)
    for sheet, models in sheets.items():
        write_split(sheet, models)
    for path, name, paint in ITEMS:
        write(f"assets/{NS}/textures/item/{path}.png", png(paint()))
        write(f"assets/{NS}/models/item/{path}.json",
              {"parent": "minecraft:item/generated", "textures": {"layer0": f"{NS}:item/{path}"}})
        lang[f"item.{NS}.{path}"] = name
    for path, name, make in parts.PARTS + tunnels.PARTS:
        model = make()
        shown = parts.TORCHES[path]() if path in parts.TORCHES else model
        write_model(path, shown)
        write(f"assets/{NS}/models/item/{path}.json", {"parent": f"{NS}:block/{path}", "display": part_display(path, shown)})
        write(f"assets/{NS}/data/parts/{path}.bin", parts.encode(model, dyed=path in parts.DYED))
        lang[f"item.{NS}.{path}"] = name
    for path, make in parts.SWITCHED:
        write(f"assets/{NS}/data/parts/{path}.bin", parts.encode(make(), dyed=path in parts.DYED))
    for path, model, glass in parts.cables():
        write(f"assets/{NS}/data/parts/{path}.bin", parts.encode(model, glass, True))
    for path, data in parts.lines():
        write(f"assets/{NS}/data/parts/{path}.bin", data)
    for model in tunnels.meshes():
        write(f"assets/{NS}/data/parts/{model.name}.bin", parts.encode(model))
    write(f"assets/{NS}/data/parts/jar.bin", parts.encode(parts.jar(), True))
    write(f"assets/{NS}/data/parts/workcell_light.bin", parts.encode(providers.assembler_light()))
    # A cable or a Hub with parts is one of these blocks, one for each set of faces that carry
    # something (see `stand_in_path` in defs.blood). The mod draws the cable and its parts, but
    # Marrow draws a mod's meshes after water and stained glass, so nothing of them shows behind
    # those, nor from far away. A plain piece that fits inside every part of its size stands there
    # then: a plate for a screen, and a bolt for anything slimmer. On a Hub there is no cable for
    # the bolt to end in, so there it is only a pad.
    skin = {side: {"uv": [2, 2, 5, 5], "texture": "#skin"} for side in TURNS}
    for name, boxes in (("screen", [((2.25, 2.25, 0.25), (13.75, 13.75, 0.75))]),
                        ("bolt", [((6.75, 6.75, 0.25), (9.25, 9.25, 0.75)), ((7.25, 7.25, 0.75), (8.75, 8.75, 5.5))]),
                        ("pad", [((6.75, 6.75, 0.25), (9.25, 9.25, 0.75))])):
        write(f"assets/{NS}/models/block/stand_in_{name}.json", {
            "parent": "minecraft:block/block",
            "textures": {"skin": f"{NS}:block/anchor", "particle": f"{NS}:block/vein"},
            "elements": [{"from": lo, "to": hi, "faces": skin} for lo, hi in boxes],
        })
    stand_ins = [f"{name}_{faces}" for name in STAND_INS for faces in range(1, 64)]
    for path in stand_ins:
        faces = int(path.rsplit("_", 1)[1])
        slim = "bolt" if path.startswith(STAND_INS[0]) else "pad"
        write(f"assets/{NS}/blockstates/{path}.json", {"multipart": [
            {"when": {side: is_screen}, "apply": {"model": f"{NS}:block/stand_in_{name}", **TURNS[side]}}
            for i, side in enumerate(parts.FACES) if faces >> i & 1
            for is_screen, name in (("true", "screen"), ("false", slim))]})
        lang[f"block.{NS}.{path}"] = "Cable Parts"
    # A cable with facades is one block: on every side nothing, a part or a facade.
    write(f"assets/{NS}/textures/block/unseen.png", png([[None] * 16] * 16))
    write(f"assets/{NS}/textures/block/facade_blank.png", png(facades.blank()))
    for side in parts.FACES:
        write(f"assets/{NS}/models/block/facade_{side}.json", facades.side_model(NS, side))
    write(f"assets/{NS}/blockstates/carapace.json", {"multipart": [
        {"when": {f"on_{side}": on}, "apply": apply} for side in parts.FACES for on, apply in (
            ("facade", {"model": f"{NS}:block/facade_{side}"}),
            ("part", {"model": f"{NS}:block/stand_in_bolt", **TURNS[side]}))]})
    write(f"assets/{NS}/models/item/facade.json", facades.item_model(NS))
    write(f"assets/{NS}/items/facade.json", facades.item(NS))
    write(f"data/{NS}/recipe/facade.json", facades.recipe(NS))
    lang[f"block.{NS}.carapace"] = "Cable Facade"
    lang[f"item.{NS}.facade"] = "Cable Facade"
    lang[f"item.{NS}.facade.of"] = "Cable Facade - %s"
    for path in {path for path, _, _ in chips.ITEMS} | {path for path, _ in fab_data.PROJECTION} | {"lattice"}:
        assert path in fab_data.TIPS, f"nothing says what {path} is for"
    for path, tip in fab_data.TIPS.items():
        lang[f"item.{NS}.{path}.tip"] = tip
    # The keys, as the game's Controls screen shows them.
    lang["key.category.bloodnet.main"] = "Bloodnet"
    lang["key.bloodnet.wireless_terminal"] = "Open Wireless Terminal"
    lang["key.bloodnet.wireless_crafting_terminal"] = "Open Wireless Crafting"
    write(f"assets/{NS}/lang/en_us.json", lang)
    blocks = [look.path for look in art.LOOKS] + dyed + stand_ins + ["carapace"]
    write("data/minecraft/tags/block/mineable/pickaxe.json",
          {"replace": False, "values": [f"{NS}:{path}" for path in blocks]})
    for name, count, pattern, key in SHAPED + fab_data.SHAPED:
        write_recipe(name, {"type": "minecraft:crafting_shaped", "category": "misc", "pattern": pattern, "key": key},
                     name, count)
    for name, count, needs in SHAPELESS + fab_data.SHAPELESS:
        write_recipe(name, {"type": "minecraft:crafting_shapeless", "category": "misc", "ingredients": needs},
                     name, count)
    for rel, data in fab_data.files().items():
        write(rel, data)
    # The flat Pattern Provider and Interface turn back into the block.
    for name in ("pattern_provider", "interface"):
        write_recipe(name + "_from_flat", {"type": "minecraft:crafting_shapeless", "category": "misc",
                                           "ingredients": [bn("flat_" + name)]}, name, 1)
    for name in WIPED:
        write_recipe("wipe_" + name, {"type": "minecraft:crafting_shapeless", "category": "misc", "ingredients": [bn(name)]},
                     "blank_pattern", 1)
    write(f"assets/{NS}/data/live/drive.bin", drives.picture_file())
    write(f"assets/{NS}/data/live/fab.bin", wafers.file())
    write("wafers_gen.blood", wafers.blood())
    write("rigs_gen.blood", wafers.rigs())
    looks_blood()
    for size in glyphs.SIZES:
        write(f"assets/{NS}/textures/gui/glyphs_{size}.png", glyphs.sheet(size).png())
    write("glyphs_gen.blood", glyphs.glyphs_blood())
    # Marrow gives the block with the lowest id hash the number 0, which it also uses for
    # "not a mod block". The plain Casing must be that one, so no working block is.
    hashes = sorted((xxh64(f"{NS}:{path}".encode()), path) for path in blocks)
    assert hashes[0][1] == "cover", f"lowest block hash is {hashes[0][1]}, not cover"
    print(f"wrote {len(art.LOOKS)} blocks, {len(dyed)} dyed cables, {len(ITEMS)} items, {len(parts.PARTS) + len(tunnels.PARTS)} parts, "
          f"{sum('recipe/' in rel for rel in WROTE)} recipes")
    # A recipe that is no longer made would stay in the game.
    folder = os.path.join(ROOT, "data")
    for at, _, names in os.walk(folder):
        for name in names:
            rel = os.path.relpath(os.path.join(at, name), ROOT).replace(os.sep, "/")
            assert rel in WROTE, f"nothing writes {rel} any more: delete it"


def item_ids(jar):
    """Writes the list of vanilla item and block ids the Console uses to show and search names.

    Only the ids are taken, from the keys of the English language file in the client jar.
    The names shown in game are made from the ids, so no text from the game is copied.
    """
    import zipfile
    with zipfile.ZipFile(jar) as z:
        lang = json.loads(z.read("assets/minecraft/lang/en_us.json"))
    ids = set()
    for key in lang:
        parts = key.split(".")
        if len(parts) == 3 and parts[0] in ("item", "block") and parts[1] == "minecraft":
            ids.add(parts[2])
    ids = sorted(ids)
    lines = ["namespace bloodnet", "",
             "// Generated by tools/gen_assets.py --client-jar. Do not edit by hand.",
             "// Vanilla item and block ids, space separated, used to turn an item's hash back into a name.", ""]
    chunks = [ids[i:i + 60] for i in range(0, len(ids), 60)]
    for i, chunk in enumerate(chunks):
        lines.append(f'priv const VANILLA_IDS_{i}: str = "{" ".join(chunk)}"')
    lines += ["", "/// Every vanilla id list, each a space separated run of registry paths.",
              "pub fn vanilla_id_lists() -> Vec<str> {", "    ["]
    lines += [f"        VANILLA_IDS_{i}," for i in range(len(chunks))]
    lines += ["    ]", "}", ""]
    out = os.path.join(ROOT, "item_ids_gen.blood")
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines))
    print(f"wrote {len(ids)} vanilla ids to {os.path.normpath(out)}")


if __name__ == "__main__":
    main()
    if len(sys.argv) == 3 and sys.argv[1] == "--client-jar":
        item_ids(sys.argv[2])
