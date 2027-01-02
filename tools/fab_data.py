"""The recipes of chip making: what the machines and materials are crafted from, and the files that say what a
fabrication line and a Mask Writer make. gen_assets.py writes them; its own tables have everything else."""

NS = "bloodnet"


def mc(name):
    return "minecraft:" + name


def bn(name):
    return NS + ":" + name


# Any mod's silicon will do, and bloodnet's own is good for other mods' recipes. `c` is the namespace of the item
# tags that mods share.
SILICON = "#c:silicon"
F, I, N = bn("filament"), mc("iron_ingot"), mc("iron_nugget")
# As SHAPED and SHAPELESS in gen_assets.py: name, count, pattern, key.
# A line has to stand before the first circuit is made, so nothing here needs one.
SHAPED = [
    ("silicon_boule", 1, ["SSS", "S S", "SSS"], {"S": SILICON}),
    ("chip_carrier", 4, ["NFN", "BBB"], {"N": N, "F": F, "B": mc("brick")}),
    ("blank_mask", 1, ["NGN", "GGG", "NGN"], {"N": N, "G": mc("glass")}),
    # Light through a lens, a bath, a furnace for metal, and a table to draw on.
    ("lithography_machine", 1, ["IGI", "FLF", "III"], {"I": I, "G": mc("glass"), "F": F, "L": mc("redstone_lamp")}),
    ("etcher", 1, ["GGG", "FCF", "III"], {"G": mc("glass_pane"), "F": F, "C": mc("cauldron"), "I": I}),
    ("deposition_chamber", 1, ["CGC", "FBF", "III"],
     {"C": mc("copper_ingot"), "G": mc("glass_pane"), "F": F, "B": mc("blast_furnace"), "I": I}),
    ("mask_writer", 1, ["IGI", "FTF", "III"], {"I": I, "G": mc("glass_pane"), "F": F, "T": mc("cartography_table")}),
]
# The masks: what they are called, the item they lay into the wafer, and the circuits the Mask Writer uses up for
# one. So a player makes a stock of what they have before they get to what is next. The Logic Circuit was the Processor
# once and still has its name in saved worlds.
MASKS = [
    ("logic", mc("redstone"), {}),
    ("memory", mc("quartz"), {"lattice": 8}),
    ("power", mc("coal"), {"lattice": 8}),
    ("routing", mc("iron_ingot"), {"circuit_memory": 8, "circuit_power": 8}),
    ("interface", mc("glowstone_dust"), {"circuit_memory": 8, "circuit_power": 8}),
    ("sensor", mc("amethyst_shard"), {"circuit_interface": 8, "circuit_routing": 8}),
    ("radio", mc("ender_pearl"), {"circuit_power": 8, "circuit_sensor": 8}),
]
# Optics are written at the Mask Writer too: a crafting grid cannot take 16 of one thing.
OPTICS = [("projection", mc("gold_block"), {"lattice": 16, "circuit_sensor": 16})]
# The circuits: what they are called, their item, the wafer, the plainest optics that will do, and the masks of their
# layers, the lowest first.
CIRCUITS = [
    ("logic", "lattice", "silicon_wafer", "contact", ["logic"]),
    ("memory", "circuit_memory", "silicon_wafer", "contact", ["memory"]),
    ("routing", "circuit_routing", "silicon_wafer", "contact", ["routing"]),
    ("interface", "circuit_interface", "silicon_wafer", "contact", ["interface"]),
    ("power", "circuit_power", "silicon_wafer", "contact", ["power"]),
    ("sensor", "circuit_sensor", "silicon_wafer", "contact", ["sensor"]),
    ("radio", "circuit_radio", "quartz_wafer", "projection", ["radio", "power"]),
    ("dense_memory", "circuit_dense_memory", "silicon_wafer", "projection", ["memory", "routing"]),
    ("processor", "circuit_processor", "silicon_wafer", "projection", ["logic", "memory"]),
]
METAL = {"contact": mc("copper_ingot"), "projection": mc("gold_ingot")}
DIES = 2
# The bucket stays with whoever crafts it, a Pattern in an Assembler included. A water bottle would not do: it is a
# potion, and those are items with data, which Patterns cannot ask for.
SHAPELESS = [
    ("etchant", 8, [mc("water_bucket"), mc("gunpowder"), mc("redstone")]),
] + [(circuit, 1, [bn("die_" + name), bn("chip_carrier")]) for name, circuit, *_ in CIRCUITS]

# What Projection optics bring: the items and their names.
PROJECTION = [
    ("optics_projection", "Projection Optics"), ("quartz_wafer", "Quartz Wafer"), ("mask_radio", "Radio Mask"),
    ("die_radio", "Radio Die"), ("die_dense_memory", "Dense Memory Die"), ("die_processor", "Advanced Processor Die"),
    ("circuit_radio", "Radio Circuit"), ("circuit_dense_memory", "Dense Memory"), ("circuit_processor", "Advanced Processor"),
]

# What each thing is for: one line under its name in the inventory.
TIPS = {
    "silicon": "Molten quartz. Eight make a Silicon Boule.",
    "silicon_boule": "A stonecutter cuts it into four Silicon Wafers.",
    "silicon_wafer": "Goes into a Lithography Machine and comes out as dies.",
    "etchant": "Goes into a Lithography Machine, one for each layer of a wafer.",
    "chip_carrier": "Crafted with a die into a circuit.",
    "blank_mask": "Goes into a Mask Writer. Every design but the first costs circuits too.",
    "lattice": "Part of Controllers, Crafting CPUs and Assemblers.",
    "circuit_memory": "Part of Drives, and of storage cells and Crafting Storage up to 4k.",
    "circuit_routing": "Part of Import, Export, Storage and Toggle Buses.",
    "circuit_interface": "Part of Terminals, Interfaces and Pattern Providers.",
    "circuit_power": "Part of Energy Acceptors, Energy Cells and Passive Generators.",
    "circuit_sensor": "Part of Level Emitters, Storage Monitors and Redstone Cards.",
    "optics_projection": "Fitted into a Lithography Machine: circuits of two layers, and twice the dies of one.",
    "quartz_wafer": "Goes into a Lithography Machine and comes out as Radio Dies.",
    "circuit_radio": "Part of Wireless Access Points.",
    "circuit_dense_memory": "Part of storage cells, Crafting Storage and Spatial Cells from 16 on.",
    "circuit_processor": "Part of Co-Processors, P2P Tunnels and Acceleration Cards.",
}
for _path, _name in PROJECTION:
    if _path.startswith("die_"):
        _made = {"die_radio": "a Radio Circuit", "die_dense_memory": "Dense Memory", "die_processor": "an Advanced Processor"}[_path]
        TIPS[_path] = f"Crafted with a Chip Carrier into {_made}."
for _name, *_ in MASKS:
    TIPS["mask_" + _name] = "Goes into a Lithography Machine. Never used up."
for _name, *_ in CIRCUITS[:6]:
    TIPS["die_" + _name] = f"Crafted with a Chip Carrier into a{'n' if _name[0] in 'aeiou' else ''} {_name.capitalize()} Circuit."


def result(name, count=1):
    return {"id": bn(name), "count": count}


def costs(what):
    """The field of a file that says what the Mask Writer uses up, or none when that is nothing."""
    return {"costs": [{"id": bn(name), "count": count} for name, count in what.items()]} if what else {}


# Matches fab.blood: DESK_TICKS, DESK_ENERGY (BU), and per-layer FabStage ticks/energy (BU).
DESK_TICKS = 1200
DESK_ENERGY = 3000
LAYER_TICKS = 200 + 400 + 600
LAYER_ENERGY = {"contact": 2000 + 1000 + 2000, "projection": 10000 + 1000 + 2000}


def files():
    """The other data files: {path below mods/bloodnet: content}."""
    out = {f"data/c/tags/item/{SILICON.split(':')[1]}.json": {"replace": False, "values": [bn("silicon")]}}
    # As the game's own recipes for quartz: a blast furnace halves the time by itself.
    for made in ("smelting", "blasting"):
        out[f"data/{NS}/recipe/silicon_from_{made}.json"] = {
            "type": mc(made), "category": "misc", "ingredient": mc("quartz"), "result": result("silicon"),
            "experience": 0.2, "cookingtime": 200}
    for name, whole, count in (("silicon_wafer", bn("silicon_boule"), 4), ("quartz_wafer", mc("quartz_block"), 2)):
        out[f"data/{NS}/recipe/{name}.json"] = {
            "type": mc("stonecutting"), "ingredient": whole, "result": result(name, count)}
    # In a folder of their own: the game does not know these three types, and a data pack that had one in `recipe`
    # would keep the world from loading. Canonical `inputs` / `outputs` feed MRC2 (omit `result` so RecipeCompiler
    # does not emit duplicate outputs) while keeping the domain fields read by fab_book.blood.
    lays_by_mask = {name: lays for name, lays, _ in MASKS}
    for name, lays, what in MASKS:
        inputs = [{"item": bn("blank_mask"), "count": 1}]
        inputs += [{"item": bn(k), "count": v} for k, v in what.items()]
        out[f"data/{NS}/marrow_recipe/mask_{name}.json"] = {
            "type": bn("mask"), "design": bn(name), "blank": bn("blank_mask"), "lays": lays, **costs(what),
            "duration_ticks": DESK_TICKS, "energy": DESK_ENERGY,
            "inputs": inputs, "outputs": [{"item": bn("mask_" + name), "count": 1}]}
    for name, blank, what in OPTICS:
        inputs = [{"item": blank, "count": 1}]
        inputs += [{"item": bn(k), "count": v} for k, v in what.items()]
        out[f"data/{NS}/marrow_recipe/optics_{name}.json"] = {
            "type": bn("optics"), "optics": name, "blank": blank, **costs(what),
            "duration_ticks": DESK_TICKS, "energy": DESK_ENERGY,
            "inputs": inputs, "outputs": [{"item": bn("optics_" + name), "count": 1}]}
    for name, _, wafer, optics, layers in CIRCUITS:
        inputs = [
            {"item": bn(wafer), "count": 1},
            {"item": METAL[optics], "count": len(layers)},
            {"item": bn("etchant"), "count": len(layers)},
        ]
        lay_counts = {}
        for layer in layers:
            item = lays_by_mask[layer]
            lay_counts[item] = lay_counts.get(item, 0) + 1
        inputs += [{"item": item, "count": count} for item, count in lay_counts.items()]
        seen_masks = []
        for layer in layers:
            if layer not in seen_masks:
                seen_masks.append(layer)
                inputs.append({"item": bn("mask_" + layer), "count": 1, "catalyst": True})
        if optics != "contact":
            inputs.append({"item": bn("optics_" + optics), "count": 1, "catalyst": True})
        out[f"data/{NS}/marrow_recipe/die_{name}.json"] = {
            "type": bn("lithography"), "wafer": bn(wafer), "metal": METAL[optics], "optics": optics,
            "layers": [bn(layer) for layer in layers],
            "duration_ticks": LAYER_TICKS * len(layers), "energy": LAYER_ENERGY[optics] * len(layers),
            "inputs": inputs, "outputs": [{"item": bn("die_" + name), "count": DIES}]}
    # MRCC v1 category and workstation metadata for recipe viewers.
    out[f"data/{NS}/marrow_recipe_category/lithography.json"] = {
        "id": bn("lithography"), "title_key": "category.bloodnet.lithography", "title": "Lithography",
        "icon": bn("lithography_machine"),
        "workstations": [bn("lithography_machine"), bn("etcher"), bn("deposition_chamber")],
        "layout": "processing", "energy_unit": "BU", "sort_order": 10}
    out[f"data/{NS}/marrow_recipe_category/mask.json"] = {
        "id": bn("mask"), "title_key": "category.bloodnet.mask", "title": "Mask Writing",
        "icon": bn("mask_writer"), "workstations": [bn("mask_writer")],
        "layout": "processing", "energy_unit": "BU", "sort_order": 20}
    out[f"data/{NS}/marrow_recipe_category/optics.json"] = {
        "id": bn("optics"), "title_key": "category.bloodnet.optics", "title": "Optics Writing",
        "icon": bn("optics_projection"), "workstations": [bn("mask_writer")],
        "layout": "processing", "energy_unit": "BU", "sort_order": 30}
    return out
