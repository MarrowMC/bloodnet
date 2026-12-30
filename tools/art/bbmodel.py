"""Reads the machines of the fabrication line, which are made in Blockbench (tools/art/blockbench/*.bbmodel).

To change one, open its file in Blockbench, and run tools/gen_assets.py after saving. What the reader goes by:

  casing             always there. In it, `end_left` and `end_right` (as one looks at the front) are for a side where the
                     line ends, and `run_left` and `run_right` for one where another machine follows
  tool               the bones: each group in it is one, turns round its pivot, and hangs on the group it is in
  numbers            groups without cubes. The x of their place is a number for the mod, such as how much a bath boils.
                     `loop` is not for the mod but for `loops`: it is 1 from the tick up to which the work begins to
                     the one from which it ends. The pose is the same at both, and the mod goes on from it for as long
                     as the work takes.
  shown_by_the_mod   only for the eye, but for the groups `piece_...`, which the mod puts where they belong

  item               the whole of a file whose name ends in `_item`, which is what a slot of the inventory shows

  skin.png           what is not a light, with the shine of the lamps on it. dark.png has the same places without it, for
                     a machine that is off
  light.png          what shines
  work, wake         the clips. A second is 20 ticks. Keys can be linear, Bezier, smooth (Catmull-Rom) or steps

The textures have 32 pixels to a block.
"""
import base64
import json
import os
import struct
import zlib

from .model import Model

FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "blockbench")
PPU = 2


def png(data):
    """The rows of a PNG with eight bits for each of red, green, blue and solid, as tuples."""
    assert data[:8] == b"\x89PNG\r\n\x1a\n"
    at, packed, head = 8, b"", None
    while at < len(data):
        size, kind = struct.unpack_from(">I4s", data, at)
        body = data[at + 8:at + 8 + size]
        if kind == b"IHDR":
            head = struct.unpack(">IIBBBBB", body)
        elif kind == b"IDAT":
            packed += body
        at += size + 12
    wide, high, depth, colour, _, _, laced = head
    assert (depth, colour, laced) == (8, 6, 0), "save the texture as a plain PNG with transparency"
    raw, long, rows, last = zlib.decompress(packed), wide * 4, [], bytes(wide * 4)
    for y in range(high):
        how, line = raw[y * (long + 1)], bytearray(raw[y * (long + 1) + 1:(y + 1) * (long + 1)])
        for i in range(long):
            a, b, c = line[i - 4] if i > 3 else 0, last[i], last[i - 4] if i > 3 else 0
            if how == 1:
                line[i] = line[i] + a & 255
            elif how == 2:
                line[i] = line[i] + b & 255
            elif how == 3:
                line[i] = line[i] + (a + b >> 1) & 255
            elif how == 4:
                p, q, r = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                line[i] = line[i] + (a if p <= q and p <= r else b if q <= r else c) & 255
        rows.append([tuple(line[k:k + 4]) for k in range(0, long, 4)])
        last = bytes(line)
    return rows


class Bone:
    def __init__(self, name, parent, pivot, model):
        self.name, self.parent, self.pivot, self.model = name, parent, tuple(pivot), model


CHANNELS = {"rotation": 0, "position": 1, "scale": 2}


class File:
    """One .bbmodel: its cubes, each with the names of the groups it is in, from the outside in."""

    def __init__(self, name):
        with open(os.path.join(FOLDER, name + ".bbmodel"), encoding="utf-8") as f:
            self.data = json.load(f)
        cubes = {c["uuid"]: c for c in self.data["elements"] if c.get("type", "cube") == "cube"}
        groups = {g["uuid"]: g for g in self.data.get("groups", ())}
        self.sheets = {t["name"].split(".")[0]: png(base64.b64decode(t["source"].split(",")[1])) for t in self.data["textures"]}
        self.names = [t["name"].split(".")[0] for t in self.data["textures"]]
        # Every group: its name, the one it is in, and its pivot.
        self.cubes, self.groups = [], []

        def walk(nodes, inside):
            for n in nodes:
                if isinstance(n, str):
                    if n in cubes and cubes[n].get("export", True):
                        self.cubes.append((inside, cubes[n]))
                else:
                    g = groups.get(n["uuid"], n)
                    self.groups.append((g["name"], inside, tuple(g["origin"])))
                    walk(n["children"], inside + (g["name"],))
        walk(self.data["outliner"], ())

    def model(self, name, want, lit=True, into=None):
        """A model of the cubes for which `want(groups)` is true. Without `lit` it is off."""
        m = into or Model(name, 1, 2, PPU)
        for inside, c in self.cubes:
            if not want(inside):
                continue
            turned = [(axis, angle) for axis, angle in zip("xyz", c.get("rotation", (0, 0, 0))) if angle]
            assert len(turned) < 2, f"{c['name']} is turned round more than one axis"
            rot = (*turned[0], tuple(c["origin"])) if turned else None
            for shines in (False, True):
                faces = {n: self._painter(f, shines, lit) for n, f in c["faces"].items() if f.get("texture") is not None and (self.names[f["texture"]] == "light") == shines}
                if faces:
                    m.box(tuple(c["from"]), tuple(c["to"]), faces, only="".join(n[0] for n in faces), rot=rot, shade=not (shines and lit), glow=shines and lit)
        return m

    def _painter(self, face, shines, lit):
        rows = self.sheets["light" if shines else "skin" if lit else "dark"]
        x0, y0, x1, y1 = face["uv"]

        def paint(f):
            for j in range(f.h):
                for i in range(f.w):
                    c = rows[int(y0 + (j + 0.5) * (y1 - y0) / f.h)][int(x0 + (i + 0.5) * (x1 - x0) / f.w)]
                    if shines and not lit:
                        # A lamp that is off: dark glass with a trace of its colour.
                        grey = 0.3 * c[0] + 0.5 * c[1] + 0.2 * c[2]
                        c = tuple(int(14 + 0.10 * grey + 0.06 * v) for v in c[:3]) + (c[3],)
                    f.put(i, j, c)
        return paint

    def pivot(self, name):
        return next(p for n, _, p in self.groups if n == name)

    def bones(self):
        """The bones and the numbers, every one after the bone it hangs on."""
        out = [Bone(n, inside[-1] if len(inside) > 1 else None, p, self.model(n, lambda at, own=inside + (n,): at == own)) for n, inside, p in self.groups if inside[:1] == ("tool",)]
        return out + [Bone(n, None, (0, 0, 0), None) for n, inside, _ in self.groups if inside == ("numbers",) and n != "loop"]

    def loops(self):
        """name of a clip -> (the tick up to which it begins, the one from which it ends, its length in ticks)."""
        out = {}
        for a in self.data.get("animations", ()):
            for an in a["animators"].values():
                if an["name"] == "loop" and an.get("keyframes"):
                    on = {bool(float(k["data_points"][0]["x"])): round(k["time"] * 20, 4) for k in sorted(an["keyframes"], key=lambda k: k["time"])}
                    out[a["name"]] = on[True], on[False], a["length"] * 20
        return out

    def clips(self):
        """name -> bone -> channel (see CHANNELS) -> keys: (tick, value, handle before, handle after). Between two keys
        a value follows the cubic curve through the first, its handle after, the handle before the second, and that."""
        out = {}
        for a in self.data.get("animations", ()):
            moves = out[a["name"]] = {}
            for an in a["animators"].values():
                if an["name"] == "loop":
                    continue
                channels = {}
                for k in sorted(an.get("keyframes", ()), key=lambda k: k["time"]):
                    channels.setdefault(k["channel"], []).append(k)
                for ch, keys in channels.items():
                    moves.setdefault(an["name"], {})[ch] = _curve(keys)
        return out


def _curve(keys):
    at = [round(k["time"] * 20, 4) for k in keys]
    val = [tuple(float(k["data_points"][0][c]) for c in "xyz") for k in keys]
    n, out = len(keys), []

    def slope(i, side):
        """How fast each value changes at key `i`, on the side before (-1) or after it (1)."""
        k, j = keys[i], i + side
        if not 0 <= j < n:
            return (0.0,) * 3
        way = k.get("interpolation", "linear")
        if way == "bezier":
            name = "left" if side < 0 else "right"
            return tuple(float(v) / (float(t) * 20) if t else 0.0 for t, v in zip(k[f"bezier_{name}_time"], k[f"bezier_{name}_value"]))
        if way == "catmullrom":
            a, b = max(0, i - 1), min(n - 1, i + 1)
            return tuple((q - p) / (at[b] - at[a]) for p, q in zip(val[a], val[b]))
        a, b = min(i, j), max(i, j)
        return tuple((q - p) / (at[b] - at[a]) for p, q in zip(val[a], val[b]))
    for i in range(n):
        before = tuple(-s * (at[i] - at[i - 1]) / 3 for s in slope(i, -1)) if i else (0.0,) * 3
        after = tuple(s * (at[i + 1] - at[i]) / 3 for s in slope(i, 1)) if i + 1 < n else (0.0,) * 3
        if i and keys[i - 1].get("interpolation") == "step":
            # It stays as it was, and changes at once at this key.
            out[-1] = (*out[-1][:3], (0.0,) * 3)
            out.append((at[i] - 0.001, val[i - 1], (0.0,) * 3, (0.0,) * 3))
            before = (0.0,) * 3
        out.append((at[i], val[i], before, after))
    return out
