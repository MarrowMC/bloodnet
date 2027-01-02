"""Checks the recipe files of the mod in a second or two: that a player who starts with nothing but the game's own
items can get every item, and that no two crafting recipes fit the same grid.

    python tools/check_recipes.py                  the checks
    python tools/check_recipes.py --game <jar>     also against the game's own crafting recipes
    python tools/check_recipes.py --cost a b=3     what one `a` and three `b` cost in the game's items
    python tools/check_recipes.py --steps          in which order masks and optics can be had, how many dies and
                                                   minutes the way to each takes, and what it opens
"""
import collections
import fractions
import json
import math
import os
import re
import sys
import zipfile

NS = "bloodnet"
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mods", NS)
# Not crafted: Patterns are written at a Terminal, some things are only for Creative Mode, and the rest are blocks
# that stand in for cables.
NOT_CRAFTED = re.compile(r"(crafting|stonecutting|smithing|processing)_pattern|creative_\w+|carapace|(ganglion|septum)_\d+")
# What has to stand before a recipe of ours can be made. All of it runs on the energy of a Generator.
WRITER, LINE = ["mask_writer", "burner"], ["lithography_machine", "etcher", "deposition_chamber", "burner"]
MACHINES = {"mask": WRITER, "optics": WRITER, "lithography": LINE}
# Every line has these from the start. All others are an item that has to be made.
FIRST_OPTICS = "contact"
# A line as it grows: Lithography Machines, Etchers and Deposition Chambers. Each machine after the first three costs circuits.
LINES = [(1, 1, 1), (1, 1, 2), (1, 2, 2), (1, 2, 3)]
# What the game's items are made of, for costs. How many come out, and of what.
GAME = {
    "redstone_block": (1, {"redstone": 9}), "iron_nugget": (9, {"iron_ingot": 1}), "gold_nugget": (9, {"gold_ingot": 1}),
    "glass_pane": (16, {"glass": 6}), "cauldron": (1, {"iron_ingot": 7}), "furnace": (1, {"cobblestone": 8}),
    "blast_furnace": (1, {"iron_ingot": 5, "furnace": 1, "smooth_stone": 3}), "smooth_stone": (1, {"cobblestone": 1}),
    "glowstone": (1, {"glowstone_dust": 4}), "redstone_lamp": (1, {"glowstone": 1, "redstone": 4}),
    "cartography_table": (1, {"paper": 2, "oak_planks": 4}), "paper": (3, {"sugar_cane": 3}), "brick": (1, {"clay_ball": 1}),
    "gold_block": (1, {"gold_ingot": 9}), "quartz_block": (1, {"quartz": 4}),
    "chest": (1, {"oak_planks": 8}), "crafting_table": (1, {"oak_planks": 4}), "oak_planks": (4, {"oak_log": 1}),
    # The bucket comes back.
    "water_bucket": (1, {}),
}

# `slots` are used up, `needs` only have to be there. `layers` are those of a wafer.
Recipe = collections.namedtuple("Recipe", "name kind gives count slots needs grid layers", defaults=[0])


def of_game(item):
    """True for the game's own items and tags."""
    return item.lstrip("#").startswith("minecraft:")


def files(folder):
    for at, _, names in os.walk(os.path.join(ROOT, folder)):
        for name in names:
            with open(os.path.join(at, name), encoding="utf-8") as f:
                yield os.path.relpath(os.path.join(at, name), ROOT).replace(os.sep, "/"), json.load(f)


def tags(entries):
    """{tag: the items in it}, of files as (path below the root, content)."""
    raw = {}
    for path, data in entries:
        m = re.fullmatch(r"data/(\w+)/tags/item/(.+)\.json", path)
        if m:
            raw.setdefault(f"{m[1]}:{m[2]}", []).extend(v if isinstance(v, str) else v["id"] for v in data["values"])

    def spell(tag):
        return {i for v in raw.get(tag, []) for i in (spell(v[1:]) if v[0] == "#" else [v])}
    return {tag: spell(tag) for tag in raw}


def output_of(data):
    """(item_id, count) from vanilla `result` or canonical single-entry `outputs`."""
    if "result" in data:
        return data["result"]["id"], data["result"].get("count", 1)
    out = data["outputs"][0]
    return out.get("item") or out["id"], out.get("count", 1)


def written(entries):
    """What a Mask Writer makes: the files of the masks by their designs, and of the optics by their names."""
    masks = {d["design"]: d for _, d in entries if d.get("type") == f"{NS}:mask"}
    return masks, {d["optics"]: d for _, d in entries if d.get("type") == f"{NS}:optics"}


def read(path, data, tag, masks, optics):
    """One recipe, or None for a kind that has no plain ingredients. `masks` and `optics` are as `written` has them."""
    def fits(one):
        if isinstance(one, list):
            return frozenset().union(*map(fits, one))
        # A tag nobody fills is kept by its name, so it is found below.
        return frozenset(tag.get(one[1:]) or [one]) if one[0] == "#" else frozenset([one])
    kind = data["type"].split(":")[1]
    needs, grid, layers = [f"{NS}:{m}" for m in MACHINES.get(kind, [])], None, 0
    if kind in ("crafting_shaped", "custom_crafting"):
        rows = [[fits(data["key"][c]) if c != " " else None for c in row] for row in data["pattern"]]
        slots, grid = [s for row in rows for s in row if s], rows
    elif kind == "crafting_shapeless":
        slots = [fits(i) for i in data["ingredients"]]
    elif kind in ("smelting", "blasting", "stonecutting"):
        slots = [fits(data["ingredient"])]
    elif kind in ("mask", "optics"):
        slots = [fits(data["blank"])] + [fits(c["id"]) for c in data.get("costs", []) for _ in range(c.get("count", 1))]
    elif kind == "lithography":
        slots, layers = [fits(data["wafer"])], len(data["layers"])
        # What nothing makes is needed by its name, so nobody ever has it.
        for layer in data["layers"]:
            slots += [fits(data["metal"]), fits(f"{NS}:etchant"), fits(masks[layer]["lays"] if layer in masks else f"{layer} (no mask)")]
            needs.append(output_of(masks[layer])[0] if layer in masks else f"{layer} (no mask)")
        if data["optics"] != FIRST_OPTICS:
            needs.append(output_of(optics[data["optics"]])[0] if data["optics"] in optics else f"{NS}:{data['optics']} (no optics)")
    else:
        return None
    gives, count = output_of(data)
    return Recipe(path, kind, gives, count, slots, needs, grid, layers)


def reach(recipes, without=()):
    """Everything that can be had, in the order it can be: {item: the recipe that gave it}. A recipe is only in it after
    all it takes, so nothing in it needs itself. Items in `without` are never made."""
    have, more = {}, True
    recipes = [r for r in recipes if r.gives not in without]
    while more:
        more = False
        for r in recipes:
            if r.gives not in have and all(any(i in have or of_game(i) for i in s) for s in r.slots) \
                    and all(n in have for n in r.needs):
                have[r.gives] = r
                more = True
    return have


def pairs(a, b):
    """True when every slot of `a` can be paired with one of `b` that takes the same item."""
    taken = {}

    def place(i, seen):
        for j, s in enumerate(b):
            if j not in seen and a[i] & s:
                seen.add(j)
                if j not in taken or place(taken[j], seen):
                    taken[j] = i
                    return True
        return False
    return len(a) == len(b) and all(place(i, set()) for i in range(len(a)))


def clash(a, b):
    """True when something laid on the grid would fit both recipes."""
    if not pairs(a.slots, b.slots):
        return False
    if a.grid is None or b.grid is None:
        return True
    if [len(r) for r in a.grid] != [len(r) for r in b.grid]:
        return False
    return any(all((s is None) == (t is None) and (s is None or s & t) for x, y in zip(a.grid, turned) for s, t in zip(x, y))
               for turned in (b.grid, [row[::-1] for row in b.grid]))


def cost(have, want, buy=()):
    """What `want` ({item: count}) takes of the game's items, what of it is only lent, such as machines and masks, and
    how often the recipe of each item is made. Whole crafts, and what is left of one is used for the next. Of what is lent, all in
    `buy` is made too, once."""
    left, sums, lent, made = collections.Counter(), collections.Counter(), [], collections.Counter()
    age = {item: i for i, item in enumerate(have)}

    def take(item, n):
        name = item.split(":")[1]
        if item.startswith("minecraft:") and name not in GAME:
            sums[name] += n
            return
        used = min(n, left[item])
        left[item] -= used
        n -= used
        if n == 0:
            return
        if item.startswith("minecraft:"):
            count, parts = GAME[name]
            crafts = math.ceil(fractions.Fraction(n, count))
            parts = {f"minecraft:{p}": c for p, c in parts.items()}
        else:
            r = have[item]
            count, crafts = r.count, math.ceil(fractions.Fraction(n, r.count))
            # Of several items that fit, the game's own or the one that can be had first.
            parts = collections.Counter(min(sorted(s), key=lambda i: age.get(i, len(age) if not of_game(i) else -1)) for s in r.slots)
            made[item] += crafts
            for x in r.needs:
                if x not in lent:
                    lent.append(x)
                    if x in buy and x not in want:
                        take(x, 1)
        left[item] += count * crafts - n
        for part, c in parts.items():
            take(part, c * crafts)
    for item, n in want.items():
        take(item, n)
    return sums, lent, made


def fab_ticks():
    """How long a wafer is in each of the three machines, and a mask in the Mask Writer, and how many Power Circuits each
    further machine of a line takes, as fab.blood has it."""
    with open(os.path.join(ROOT, "fab.blood"), encoding="utf-8") as f:
        text = f.read()
    ticks = text[text.index("fn FabStage.ticks"):]
    return [int(re.search(rf"\.{s} => (\d+)u64", ticks)[1]) for s in ("Expose", "Etch", "Deposit")], \
        int(re.search(r"DESK_TICKS: u64 = (\d+)", text)[1]), int(re.search(r"MACHINE_COST: u64 = (\d+)", text)[1])


def steps(recipes):
    """Prints in which order masks and optics can be had, and what each of them opens."""
    tools = [r.gives for r in recipes if r.kind in ("mask", "optics")]
    have = reach(recipes)
    ticks, desk, part = fab_ticks()
    short = lambda item: item.split(":")[1]  # noqa: E731

    def way(want):
        """How many dies and layers it takes to get `want` from nothing, and how many masks and optics."""
        _, _, made = cost(have, {w: 1 for w in want}, buy=tools)
        return (sum(n * have[i].count for i, n in made.items() if have[i].layers), sum(n * have[i].layers for i, n in made.items()),
                sum(made[t] for t in tools))

    def told(want):
        dies, layers, masks = way(want)
        t, line = grown(layers)
        return f"{dies} dies and {masks} written, {layers * pace(LINES[0]):.1f} min with {'-'.join(map(str, LINES[0]))}" + \
            (f", {t:.1f} min when it grows to {'-'.join(map(str, line))}" if line != LINES[0] else "")

    def pace(line):
        """Minutes for one layer. The slowest machines of a line set its pace."""
        return max(t / n for t, n in zip(ticks, line)) / 1200

    # What there is to make before the first further machine, and for each of them.
    power = way([f"{NS}:mask_power"])[1]
    _, _, made = cost(have, {f"{NS}:circuit_power": part})
    each = sum(n * have[i].layers for i, n in made.items())

    def grown(layers):
        """The least minutes for `layers` layers, and the line that is best for it: one that got its further machines, one
        after the other, as soon as there was a Power Mask."""
        best = (layers * pace(LINES[0]), LINES[0])
        spent = power * pace(LINES[0])
        for old, line in zip(LINES, LINES[1:]):
            spent += each * pace(old)
            if layers > power:
                best = min(best, (spent + (layers - power) * pace(line), line))
        return best
    print(f"Minutes are those of the line alone, with what it had at first. Writing takes {desk // 1200} min for each mask on top.")
    got, number = [], 1
    before = set(reach(recipes, tools))
    print("Without any mask:", ", ".join(m for m in dict.fromkeys(LINE + WRITER) if f"{NS}:{m}" in before))
    while True:
        now = reach(recipes, [t for t in tools if t not in got])
        # What the Mask Writer could make next: everything it takes is there.
        new = [r.gives for r in recipes if r.gives in tools and r.gives not in got
               and all(any(i in now or of_game(i) for i in s) for s in r.slots)]
        if not new:
            break
        everything = set(reach(recipes, [t for t in tools if t not in got + new])) - set(now) - set(new)
        print(f"\n{number}. {' and '.join(map(short, new))}" + (f": {told(got + new)}" if len(new) > 1 else ""))
        for t in new:
            opens = set(reach(recipes, [x for x in tools if x not in got + [t]])) - set(now) - {t}
            everything -= opens
            print(f"   {short(t)}: {told([t])}")
            print(f"      opens {', '.join(sorted(map(short, opens))) or 'nothing alone'}")
        if everything:
            print(f"   with all of them: {', '.join(sorted(map(short, everything)))}")
        got, number = got + new, number + 1
    print(f"\nEverything: {told(tools)}")


def main(args):
    entries = list(files("data"))
    tag, book = tags(entries), written(entries)
    recipes = [r for path, data in entries if "recipe/" in path for r in [read(path, data, tag, *book)] if r]
    have = reach(recipes)
    if args[:1] == ["--cost"]:
        want = {f"{NS}:{a.split('=')[0]}": int((a.split("=") + ["1"])[1]) for a in args[1:]}
        sums, lent, _ = cost(have, want)
        print(", ".join(f"{n} {name}" for name, n in sums.most_common()))
        print("and it needs, without using them up:", ", ".join(x.split(":")[1] for x in lent) or "nothing")
        return 0
    if args[:1] == ["--steps"]:
        steps(recipes)
        return 0
    with open(os.path.join(ROOT, "assets", NS, "lang", "en_us.json"), encoding="utf-8") as f:
        items = {m[1] for key in json.load(f) for m in [re.fullmatch(rf"(?:item|block)\.{NS}\.(\w+)", key)] if m}
    crafted = sorted(name for name in items if not NOT_CRAFTED.fullmatch(name))
    wrong = [f"no way to get {name}" for name in crafted if f"{NS}:{name}" not in have]
    known = {f"{NS}:{name}" for name in items}
    for r in recipes:
        for item in sorted({r.gives}.union(r.needs, *r.slots)):
            if not of_game(item) and item not in known:
                wrong.append(f"{r.name} names {item}, which is no item")
    if args[:1] == ["--game"]:
        with zipfile.ZipFile(args[1]) as jar:
            theirs = [(n, json.loads(jar.read(n))) for n in jar.namelist()
                      if re.fullmatch(r"data/minecraft/(recipe|tags/item)/.+\.json", n)]
        game_tag = tags(theirs)
        game_tag.update(tag)
        recipes = [r for path, data in entries if "recipe/" in path for r in [read(path, data, game_tag, *book)] if r]
        others = [r for path, data in theirs if data.get("type", "").startswith("minecraft:crafting_shape")
                  for r in [read(path, data, game_tag, *book)]]
        real = {i for r in others for s in r.slots for i in s}
        real |= {f"minecraft:{n[len('assets/minecraft/items/'):-5]}" for n in zipfile.ZipFile(args[1]).namelist()
                 if n.startswith("assets/minecraft/items/")}
        for r in recipes:
            wrong += [f"{r.name} names {i}, which is no item" for s in r.slots for i in s if of_game(i) and i not in real]
    else:
        others = []
    ours = [r for r in recipes if r.kind.startswith("crafting")]
    for i, a in enumerate(ours):
        wrong += [f"{a.name} and {b.name} fit the same grid" for b in ours[i + 1:] + others if clash(a, b)]
    for kind in ("smelting", "blasting", "stonecutting"):
        for a in (r for r in recipes if r.kind == kind):
            wrong += [f"{a.name} and {b.name} take the same" for b in recipes
                      if b.kind == kind and b.name < a.name and a.slots[0] & b.slots[0] and (kind != "stonecutting" or a.gives == b.gives)]
    print("\n".join(wrong) or f"{len(recipes)} recipes, and every one of {len(crafted)} items can be had from the game's own")
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
