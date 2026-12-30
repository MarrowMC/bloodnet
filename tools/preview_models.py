"""Draws every bloodnet block model into one picture, without starting the game.

    python tools/preview_models.py                 all blocks -> build/art/blocks.png
    python tools/preview_models.py heart cortex    just those, larger (add --back for the far side)
    python tools/preview_models.py --scenes        assembled networks -> build/art/scenes.png
    python tools/preview_models.py --scenes run    just that scene -> build/art/scene.png
    python tools/preview_models.py --icons         inventory icons at size -> build/art/icons.png
    python tools/preview_models.py --check         finds sides that would flicker in the game
"""
import functools
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from art import blocks, controller, crafting, paint, parts, preview  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


# Assembled networks: cell -> block name, or (cable name, {face: part name}) for a cable with
# parts, with no name for a Hub. Each scene also has the direction it is looked at from.
def _runs():
    cells = {}
    for row, name in enumerate(("capillary", "vein", "artery")):
        cells.update({(x, 0, row * 2): name for x in range(4)})
    return cells


def _shapes(name):
    """A bend, a tee, a crossing and a riser in one kind of cable."""
    return {c: name for c in ((0, 0, 0), (1, 0, 0), (2, 0, 0), (3, 0, 0), (1, 0, 1), (3, 0, 1), (3, 0, -1),
                              (4, 0, 0), (4, 1, 0), (0, 0, 1))}


def _ports(names):
    cells = {}
    for i, name in enumerate(names):
        cells[(i * 2, 0, 0)] = name
        cells[(i * 2, 0, 1)] = ("capillary", "vein", "artery")[i % 3]
    return cells


def _bank(names):
    """A row of blocks, each with a cable in front, and a cable joining them all."""
    cells = {(i * 2, 0, 0): name for i, name in enumerate(names)}
    cells.update({(i * 2, 0, 1): "vein" for i in range(len(names))})
    cells.update({(x, 0, 2): "vein" for x in range(len(names) * 2 - 1)})
    return cells


def _hollow(name, side):
    """The edges of a cube of blocks, the largest thing a Controller of that size can be."""
    ends = (0, side - 1)
    return {(x, y, z): name for x in range(side) for y in range(side) for z in range(side)
            if (x in ends) + (y in ends) + (z in ends) >= 2}


def _cpu(rows, deep):
    """A crafting CPU with these blocks in front, by their first letters, and a mix of them behind."""
    names = {"u": "cortex", "c": "co_processor", "m": "crafting_monitor", **{n: "craft_storage_" + size for n, size in zip("12345", ("1k", "4k", "16k", "64k", "256k"))}}
    mix = "u4c1u5m3"
    return {(x, len(rows) - 1 - y, -z): names[letter if z == 0 else mix[(x * 3 + y + z * 2) % 8]]
            for y, row in enumerate(rows) for x, letter in enumerate(row) for z in range(deep)}


def _fab(letters):
    """Machines of a fabrication line side by side, by their first letters, and what stands beside it."""
    names = {"l": "lithography_machine", "e": "etcher", "d": "deposition_chamber", "m": "mask_writer"}
    return {(len(letters) - 1 - x, 0, 0): names[letter] for x, letter in enumerate(letters) if letter != " "}


SCENES = {
    "line": (lambda: _fab("led m"), 205, 20),
    "line_long": (lambda: _fab("leeddd"), 205, 20),
    "line_back": (lambda: _fab("ddeel"), 25, 20),
    "line_odd": (lambda: _fab("delddeedl"), 205, 20),
    "cpu": (lambda: _cpu(("cuc", "um4", "531"), 3), 35, 25),
    "cpu_big": (lambda: _cpu(("55m55", "ccucm", "334u2"), 3), 35, 25),
    "cpu_loose": (lambda: {(0, 0, 0): "cortex", (1, 0, 0): "craft_storage_4k", (1, 1, 0): "co_processor", (3, 0, 0): "crafting_monitor"}, 35, 25),
    "controller": (lambda: _hollow("heart", 3), 35, 25),
    "beams": (lambda: {(0, 0, 0): "heart", **{(x, 0, 2): "heart" for x in range(4)}, **{(5, y, 2): "heart" for y in range(3)},
                       **{(x, y, 5): "heart" for x in range(2) for y in range(2)}, (4, 0, 2): "vein"}, 35, 25),
    "room": (lambda: {**{(x, y, 0): "drive" for x in range(3) for y in range(3)}, **{(3, y, 0): "heart" for y in range(3)},
                      (4, 0, 0): "heart"}, 205, 15),
    "runs": (_runs, 35, 28),
    "glass": (lambda: _shapes("capillary"), 35, 28),
    "covered": (lambda: _shapes("vein"), 35, 28),
    "dense": (lambda: _shapes("artery"), 35, 28),
    "frame": (lambda: {c: "spatial_pylon" for c in [(x, 0, 0) for x in range(4)] + [(0, y, 0) for y in range(1, 4)]
                       + [(0, 0, z) for z in range(1, 4)]} | {(4, 0, 0): "spatial_port"}, 35, 28),
    "parts": (lambda: {(i * 2, 0, 0): (("capillary", "vein", "nerve")[i % 3], {"north": path})
                       for i, (path, _, _) in enumerate(parts.PARTS)}, 205, 24),
    "crowd": (lambda: {(0, 0, 0): ("vein", {"north": "console", "up": "intake", "west": "outlet"}), (1, 0, 0): "vein",
                       (2, 0, 0): ("vein", {"up": "monitor", "north": "toggle", "down": "anchor"}),
                       (3, 0, 0): ("nerve", {"east": "outlet"})}, 205, 24),
    "holder": (lambda: {(0, 0, 0): (None, {"south": "console"}), (1, 0, 0): (None, {"south": "monitor", "east": "intake"})},
               205, 24),
    "ports": (lambda: _ports(("heart", "drive", "cortex", "shunt", "workcell")), 35, 24),
    "stack": (lambda: {(i * 2, y, 0): b for i, column in enumerate((
        ("capillary", "heart", "capillary"), ("vein", "cortex", "vein"), ("artery", "shunt", "artery"),
        ("vein", "drive", "artery"))) for y, b in enumerate(column)}, 35, 20),
    "under": (lambda: {(i * 2, y, 0): b for i, column in enumerate((
        ("capillary", "heart"), ("vein", "drive"), ("artery", "cell"))) for y, b in enumerate(column)}, 35, -30),
    "cells": (lambda: _bank(("heart", "cell", "dense_cell", "creative_cell", "drive")), 35, 24),
    "crafters": (lambda: {(x, y, 0): ("pattern_provider", "workcell")[(x + y) % 2] for x in range(4) for y in range(3)}, 205, 15),
    "power": (lambda: _bank(("drive", "acceptor", "burner", "pacemaker", "heart")), 35, 24),
    "outside": (lambda: {(0, 0, 0): "acceptor", (0, 0, 1): "vein", (1, 0, 1): "vein", (2, 0, 1): "vein",
                         (2, 0, 0): "dense_cell", (3, 0, 1): "heart", (2, 1, 1): "vein", (2, 2, 1): "cell",
                         (1, 1, 1): "pacemaker", (0, 1, 1): "burner"}, 205, 22),
    "base": (lambda: {(0, 0, 0): "heart", (1, 0, 0): "vein", (2, 0, 0): "vein", (3, 0, 0): "vein",
                      (4, 0, 0): "cortex", (2, 1, 0): "vein", (2, 2, 0): "capillary",
                      (1, 2, 0): ("capillary", {"south": "console", "west": "intake"}),
                      (3, 2, 0): ("capillary", {"south": "monitor", "east": "outlet"}),
                      (2, 0, 1): "capillary", (2, 0, 2): "drive"}, 30, 22),
}
SIDES = {"north": ((0, 0, -1), (0, 0)), "east": ((1, 0, 0), (0, 90)), "south": ((0, 0, 1), (0, 180)),
         "west": ((-1, 0, 0), (0, 270)), "down": ((0, -1, 0), (90, 0)), "up": ((0, 1, 0), (270, 0))}
LOOK = {look.path: look for look in blocks.LOOKS}
PART = {**{path: make for path, _, make in parts.PARTS}, **dict(parts.SWITCHED)}


@functools.lru_cache(None)
def _core(make, *args):
    return make(*args)


def _whole_cpu(cells):
    """Whether all crafting blocks among these form one solid box."""
    all_of = [cell for cell, (name, _) in cells.items() if name and LOOK[name].state == blocks.CPU]
    size = 1
    for axis in range(3):
        size *= max(c[axis] for c in all_of) - min(c[axis] for c in all_of) + 1
    return size == len(all_of)


def assemble(cells):
    """The parts the game would show for these blocks, placed and turned."""
    built, items = {}, []

    def add(key, make, turn, cell):
        if key not in built:
            built[key] = make()
        items.append((built[key], turn, cell))

    opposite = {"north": "south", "south": "north", "east": "west", "west": "east", "up": "down", "down": "up"}
    cells = {cell: block if isinstance(block, tuple) else (block, {}) for cell, block in cells.items()}
    for cell, (name, on) in cells.items():
        for side, path in on.items():
            add(path, PART[path], SIDES[side][1], cell)
        if name is None:
            continue
        look = LOOK[name]
        if look.state == blocks.CORE:
            touching = {side: cells.get(tuple(cell[i] + step[i] for i in range(3)), (None, {}))[0] == name for side, (step, _) in SIDES.items()}
            for face, turn, joined, free in controller.faces(preview.TURNS, preview.turned):
                if all(touching[side] for side in joined) and not any(touching[side] for side in free):
                    for part, sheet in (("steel", _core(controller.bodies)), ("circuit", _core(controller.circuits, controller.RUN))):
                        n = int(paint.noise(cell[0] * 7 + cell[1], cell[2], 5) * len(sheet[face]))
                        add(f"{part}{face}{n}", lambda: sheet[face][n], turn, cell)
            for edge, turn, joined in controller.closed(preview.TURNS, preview.turned):
                if all(touching[side] for side in joined):
                    add(f"stop{edge}", lambda: _core(controller.stops)[edge][0], turn, cell)
            continue
        if look.state == blocks.CPU:
            on = _whole_cpu(cells)
            touching = {side: on and LOOK.get(cells.get(tuple(cell[i] + step[i] for i in range(3)), (None, {}))[0], look).state == blocks.CPU
                        and tuple(cell[i] + step[i] for i in range(3)) in cells for side, (step, _) in SIDES.items()}
            pictures = _core(crafting.panels, name, on)
            for side, turn in preview.TURNS.items():
                if not touching[side]:
                    n = int(paint.noise(cell[0] * 7 + cell[1], cell[2], 5) * len(pictures))
                    add(f"{name}{on}{n}", lambda: pictures[n], turn, cell)
            for joined, turn, near, free in controller.faces(preview.TURNS, preview.turned):
                if joined in _core(crafting.frames, on) and all(touching[s] for s in near) and not any(touching[s] for s in free):
                    add(f"cpu_frame{on}{joined}", lambda: _core(crafting.frames, on)[joined], turn, cell)
            continue
        if look.state == blocks.LINE:
            # Seen from the front, left is in the east.
            joined = "".join(end for end, x in (("l", 1), ("r", -1)) if LOOK.get(cells.get((cell[0] + x, *cell[1:]), (None, {}))[0], look).state == blocks.LINE and (cell[0] + x, *cell[1:]) in cells)
            add(f"{name}{joined}", look.parts["_on" + ("_" + joined if joined else "")], (0, 0), cell)
            continue
        linked = []
        if look.state in (blocks.LINKS, blocks.AIMED):
            for side, (step, _) in SIDES.items():
                near, far = cells.get(tuple(cell[i] + step[i] for i in range(3)), (None, {}))
                if side[0] in look.sides and near and side not in on and opposite[side] not in far:
                    linked.append(side)
        for side, part in on.items():
            if part in parts.ON_CORE:
                continue
            add(name + "_neck", lambda: blocks.cable_neck(name), SIDES[side][1], cell)
        pair = {("north", "south"): (0, 0), ("east", "west"): (0, 90), ("down", "up"): (90, 0)}.get(tuple(sorted(linked)))
        if "_run" in look.parts and pair is not None and not on:
            add(name + "_run", look.parts["_run"], pair, cell)
        else:
            add(name, look.parts[""], (0, 0), cell)
        for side in linked:
            if look.shared:
                add(look.shared, blocks.SHARED[look.shared], SIDES[side][1], cell)
            elif look.part:
                add(name + look.part, look.parts[look.part], SIDES[side][1], cell)
    return items


def _apart(a, b):
    """Whether two pictures of one side, of any size, never both show something at the same place."""
    n = max(a.w, b.w)
    return all(not (a.px[y * a.h // n][x * a.w // n][3] and b.px[y * b.h // n][x * b.w // n][3]) for y in range(n) for x in range(n))


def _solids(items):
    """Where the boxes of these blocks are, by block: (lowest corner, highest corner)."""
    out = {}
    for model, turn, cell in items:
        for b in model.boxes:
            if not b.rot:
                ends = [preview.turned(p, turn) for p in (b.frm, b.to)]
                out.setdefault(cell, []).append(([min(a) + 16 * c for a, c in zip(zip(*ends), cell)], [max(a) + 16 * c for a, c in zip(zip(*ends), cell)]))
    return out


def _overlaps(items):
    """Pairs of sides that lie in one plane, face the same way and overlap: the game cannot
    decide which to draw and they flicker, unless both are the same plain colour, or one is clear wherever
    the other is not, or something stands right in front of them. Boxes turned by odd angles are left out."""
    planes, found, solids = {}, [], _solids(items)

    def covered(lo, hi, n, k, cell):
        """Whether one box of the block fills the space just in front of that piece of a plane."""
        a, b = list(lo), list(hi)
        a[k], b[k] = sorted((lo[k], lo[k] + 0.02 * n[k]))
        return any(all(lo2[i] <= a[i] + 1e-3 and hi2[i] >= b[i] - 1e-3 for i in range(3)) for lo2, hi2 in solids.get(cell, ()))
    for model, turn, cell in items:
        for b in model.boxes:
            if b.rot:
                continue
            for name, face in b.faces.items():
                tile = model.tiles[face[0]][0]
                pixels = {c for row in tile.px for c in row}
                plain = pixels.pop() if len(pixels) == 1 else None
                quad = [preview.turned(preview.CORNERS[name](b.frm, b.to, u, v), turn) for u, v in ((0, 0), (1, 1))]
                n = tuple(int(round(c)) for c in preview.turned(preview.NORMALS[name], turn, 0.0))
                k = [abs(c) for c in n].index(1)
                lo = [round(min(quad[0][i], quad[1][i]) + 16 * cell[i], 3) for i in range(3)]
                hi = [round(max(quad[0][i], quad[1][i]) + 16 * cell[i], 3) for i in range(3)]
                same = planes.setdefault((n, lo[k]), [])
                for lo2, hi2, other, plain2, tile2 in same:
                    if (plain is None or plain != plain2) and all(i == k or min(hi[i], hi2[i]) - max(lo[i], lo2[i]) > 1e-3 for i in range(3)):
                        both = [max(p) for p in zip(lo, lo2)], [min(p) for p in zip(hi, hi2)]
                        if not ((lo, hi) == (lo2, hi2) and _apart(tile, tile2)) and not covered(*both, n, k, cell):
                            found.append((other, model.name, n, lo, hi))
                same.append((lo, hi, model.name, plain, tile))
    return found


def check():
    """Looks for sides that would flicker, in every model and every scene."""
    cases = [(look.path + suffix, [(make(), (0, 0), (0, 0, 0))])
             for look in blocks.LOOKS for suffix, make in look.parts.items()]
    cases += [(path, [(make(), (0, 0), (0, 0, 0))]) for path, make in PART.items()]
    cases += [(path, [(make(), (0, 0), (0, 0, 0))]) for path, _, make in parts.PARTS]
    cases += [("jar", [(parts.jar(), (0, 0), (0, 0, 0)), (LOOK["spatial_port"].parts[""](), (0, 0), (0, 0, 0))])]
    cases += [(f"{path} on {cable}", assemble({(0, 0, 0): (cable, {"north": path})}))
              for cable in ("capillary", "vein", "nerve") for path, _, _ in parts.PARTS]
    cases += [("scene " + name, assemble(cells())) for name, (cells, _, _) in SCENES.items()]
    bad = 0
    for name, items in cases:
        for a, b, n, lo, hi in _overlaps(items):
            print(f"{name}: {a} and {b} share a plane facing {n} at {lo}..{hi}")
            bad += 1
    print(f"{len(cases)} checked, {bad} overlaps")
    return bad


def scenes(want):
    names = [n for n in SCENES if not want or n in want]
    w, h = (900, 640) if want and len(names) == 1 else (560, 400)
    cols = 1 if len(names) == 1 else (2 if len(names) <= 4 else 3)
    rows = (len(names) + cols - 1) // cols
    out = preview.Img(cols * w, rows * h, (74, 80, 92, 255))
    for n, name in enumerate(names):
        cells, yaw, pitch = SCENES[name]
        x, y = n % cols * w, n // cols * h
        out.paste(preview.render_scene(assemble(cells()), w, h, yaw, pitch), x, y)
        preview.text(out, x + 8, y + 6, name)
    path = os.path.join(ROOT, "build", "art", "scene.png" if want else "scenes.png")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(out.png())
    print(f"{len(names)} scenes -> {path}")


def icons(px=48, grow=3):
    """Every block and part as an inventory icon at its real size on a slot, then enlarged."""
    cols, cell = 8, px + 8
    grey = (139, 139, 139, 255)
    # A camera that goes round a block one way shows it as the game does that turns the block the other way.
    drawn = [preview.render_scene([(look.parts[look.slot or look.item](), (0, 0), (0, 0, 0))], px, px, 225 if look.slot else 135, 30,
                                  bg=grey, scale=px / 16.0 * 0.625) for look in blocks.LOOKS]
    for path, _, make in parts.PARTS:
        view = (180, 0, None) if path in parts.DYED else (235, 20, px / 16.0 * parts.ICON_SCALE)
        drawn.append(preview.render_scene([(make(), (0, 0), (0, 0, 0))], px, px, view[0], view[1], bg=grey, scale=view[2],
                                          centre=True))
    rows = (len(drawn) + cols - 1) // cols
    small = preview.Img(cols * cell, rows * cell, grey)
    for n, icon in enumerate(drawn):
        small.paste(icon, n % cols * cell + 4, n // cols * cell + 4)
    out = preview.Img(small.w * grow, small.h * grow)
    for y in range(out.h):
        for x in range(out.w):
            out.px[y][x] = small.px[y // grow][x // grow]
    path = os.path.join(ROOT, "build", "art", "icons.png")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(out.png())
    print(f"{len(drawn)} icons -> {path}")


def main():
    if "--icons" in sys.argv:
        icons()
        return
    if "--check" in sys.argv:
        sys.exit(1 if check() else 0)
    if "--scenes" in sys.argv:
        scenes([a for a in sys.argv[1:] if not a.startswith("-")])
        return
    want = [a for a in sys.argv[1:] if not a.startswith("-")]
    back = "--back" in sys.argv
    cells = []
    for look in blocks.LOOKS:
        for suffix, make in look.parts.items():
            cells.append((look.path + suffix, make, look.state == blocks.FACING))
    for name, make in blocks.SHARED.items():
        cells.append((name, make, True))
    picked = [c for c in cells if not want or c[0] in want]
    size = 300 if want and len(picked) <= 4 else 200
    t0 = time.time()
    models = []
    for path, make, front in picked:
        m = make()
        m.pack()
        models.append((f"{path} {len(m.boxes)}B {m.size}PX", m, {"yaw": 215.0} if front != back else {}))
    sheet = preview.sheet_of(models, cols=min(len(models), 6 if not want else 4), size=size)
    out = os.path.join(ROOT, "build", "art", "blocks.png" if not want else "pick.png")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "wb") as f:
        f.write(sheet.png())
    print(f"{len(models)} models -> {out} ({sheet.w}x{sheet.h}) in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
