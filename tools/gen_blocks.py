"""Writes mods/bloodnet/blocks_gen.blood: what spatial storage has to know about the game's blocks.

    python -I tools/gen_blocks.py <blocks.json> <client jar>

blocks.json is the block report of Minecraft's own data generator (`--reports`). From the report
come the block ids in the order the game numbers their states; from the jar one average colour per
block, for the small model of a stored piece. No picture is copied.
"""
import io
import json
import os
import sys
import zipfile
import zlib
import struct

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mods", "bloodnet")

# Blocks that are never moved: the ones a player cannot take, the ones that run commands, and the
# ones that mean something to the game at the place they are in. This is the game's own tag
# `wither_immune`, the Nether portal, and the spawners, which Marrow copies only for operators.
REFUSED = {"bedrock", "barrier", "jigsaw", "structure_block", "command_block", "chain_command_block",
           "repeating_command_block", "end_portal", "end_portal_frame", "end_gateway", "nether_portal",
           "moving_piston", "light", "reinforced_deepslate", "test_block", "test_instance_block",
           "spawner", "trial_spawner"}
LIQUIDS = {"water", "lava", "bubble_column"}
# How the small model draws a block whose shape is not in its model file, by the end of its id:
# s small, h half, t thin. Everything else without a shape is a whole block.
SHAPELESS = {"sign": "t", "banner": "t", "bed": "h", "head": "s", "skull": "s", "conduit": "s", "bell": "s",
             "decorated_pot": "s", "golem_statue": "s", "fire": "s"}
TINTS = {"grass_block": (0x79, 0xC0, 0x5A), "short_grass": (0x79, 0xC0, 0x5A), "fern": (0x79, 0xC0, 0x5A),
         "tall_grass": (0x79, 0xC0, 0x5A), "large_fern": (0x79, 0xC0, 0x5A), "vine": (0x59, 0xAE, 0x30),
         "sugar_cane": (0x79, 0xC0, 0x5A), "lily_pad": (0x20, 0x80, 0x30), "oak_leaves": (0x59, 0xAE, 0x30),
         "jungle_leaves": (0x59, 0xAE, 0x30), "acacia_leaves": (0x59, 0xAE, 0x30), "dark_oak_leaves": (0x59, 0xAE, 0x30),
         "mangrove_leaves": (0x59, 0xAE, 0x30), "birch_leaves": (0x80, 0xA7, 0x55), "spruce_leaves": (0x61, 0x99, 0x61),
         "water": (0x3F, 0x76, 0xE4), "bubble_column": (0x3F, 0x76, 0xE4), "redstone_wire": (0xD0, 0x10, 0x10),
         "melon_stem": (0x60, 0xA0, 0x30), "pumpkin_stem": (0x60, 0xA0, 0x30)}
FIXED = {"water": 0x3458C8, "bubble_column": 0x3458C8, "lava": 0xD4601A, "chest": 0x8A6426, "trapped_chest": 0x8A6426,
         "ender_chest": 0x1E2B2E, "conduit": 0xA08C70, "decorated_pot": 0x8E4B38, "bell": 0xD9B23F, "fire": 0xE08A28,
         "soul_fire": 0x4FC4D0, "shulker_box": 0x8E628F, "light": 0xFFF5C0, "structure_void": 0x2A3A5A}
DYES = {"white": 0xE4E9EA, "orange": 0xF07613, "magenta": 0xBD44B3, "light_blue": 0x3AAFD9, "yellow": 0xF8C627,
        "lime": 0x70B919, "pink": 0xED8DAC, "gray": 0x3E4447, "light_gray": 0x8E8E86, "cyan": 0x158991,
        "purple": 0x792AAC, "blue": 0x35399D, "brown": 0x724728, "green": 0x546D1B, "red": 0xA12722, "black": 0x141519}
DIRS = {"down": 0, "up": 1, "north": 2, "south": 3, "west": 4, "east": 5}


def png(data):
    """The pixels of a png as rows of RGBA, for the few kinds the game uses."""
    pos, idat, plte, trns = 8, b"", b"", b""
    while pos < len(data):
        size, kind = struct.unpack(">I4s", data[pos:pos + 8])
        body = data[pos + 8:pos + 8 + size]
        if kind == b"IHDR":
            w, h, bits, color, _, _, lace = struct.unpack(">IIBBBBB", body)
        elif kind == b"PLTE":
            plte = body
        elif kind == b"tRNS":
            trns = body
        elif kind == b"IDAT":
            idat += body
        pos += 12 + size
    if lace:
        raise ValueError("interlaced")
    chans = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[color]
    raw, stride, bpp = zlib.decompress(idat), (w * chans * bits + 7) // 8, max(1, chans * bits // 8)
    rows, prev, at = [], bytearray(stride), 0
    for _ in range(h):
        f, line = raw[at], bytearray(raw[at + 1:at + 1 + stride])
        at += 1 + stride
        for i in range(stride):
            a = line[i - bpp] if i >= bpp else 0
            b, c = prev[i], prev[i - bpp] if i >= bpp else 0
            if f == 1:
                line[i] = (line[i] + a) & 255
            elif f == 2:
                line[i] = (line[i] + b) & 255
            elif f == 3:
                line[i] = (line[i] + (a + b) // 2) & 255
            elif f == 4:
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                line[i] = (line[i] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        prev = line
        row = []
        for x in range(w):
            if bits < 8:
                v = line[x * bits // 8] >> (8 - bits - (x * bits) % 8) & ((1 << bits) - 1)
                s = [v if color == 3 else v * 255 // ((1 << bits) - 1)]
            else:
                s = list(line[x * chans * bits // 8:(x + 1) * chans * bits // 8:bits // 8])
            if color == 3:
                i = s[0]
                row.append(tuple(plte[i * 3:i * 3 + 3]) + (trns[i] if i < len(trns) else 255,))
            elif color == 0:
                clear = trns and struct.unpack(">H", trns)[0] == (v if bits < 8 else s[0])
                row.append((s[0], s[0], s[0], 0 if clear else 255))
            elif color == 4:
                row.append((s[0], s[0], s[0], s[1]))
            else:
                row.append(tuple(s[:3]) + (s[3] if color == 6 else 255,))
        rows.append(row)
    return rows


class Jar:
    def __init__(self, path):
        self.z = zipfile.ZipFile(path)
        self.names = set(self.z.namelist())

    def json(self, path):
        path = "assets/minecraft/" + path
        return json.loads(self.z.read(path)) if path in self.names else None

    def model(self, block):
        s = self.json(f"blockstates/{block}.json")
        if not s:
            return None
        found = next(iter(s["variants"].values())) if "variants" in s else s["multipart"][0]["apply"]
        found = found[0] if isinstance(found, list) else found
        return found["model"].split(":")[-1]

    def shape(self, block):
        """How the small model draws the block, from the boxes its own model is made of."""
        for end, letter in SHAPELESS.items():
            if block.endswith(end):
                return letter
        name, boxes = self.model(block), None
        while name and boxes is None:
            m = self.json(f"models/{name}.json") or {}
            boxes, name = m.get("elements"), m.get("parent", "").split(":")[-1]
        if not boxes:
            return "c"
        size = [min(16, max(max(b["from"][i], b["to"][i]) for b in boxes)) - max(0, min(min(b["from"][i], b["to"][i]) for b in boxes))
                for i in range(3)]
        if all(min(abs(b["to"][i] - b["from"][i]) for i in range(3)) < 0.1 for b in boxes) and len(boxes) > 1:
            return "s"  # leaves of a plant, crossed or side by side
        wide, high = min(size[0], size[2]), size[1]
        if wide >= 12:
            return "f" if high <= 3 else "h" if high <= 10 else "c"
        return "t" if high >= 14 else "f" if high <= 1 else "s"

    def textures(self, block):
        name, out = self.model(block), {}
        while name:
            m = self.json(f"models/{name}.json") or {}
            for k, v in m.get("textures", {}).items():
                out.setdefault(k, v["sprite"] if isinstance(v, dict) else v)
            name = m.get("parent", "").split(":")[-1]
        for _ in range(4):
            out = {k: out.get(v[1:], v) if v.startswith("#") else v for k, v in out.items()}
        return out

    def colour(self, block):
        tex = self.textures(block)
        order = ["top", "end", "all", "side", "texture", "cross", "crop", "plant", "wall", "wool", "pane", "bars",
                 "rail", "lantern", "torch", "front", "0", "particle"]
        for key in [k for k in order if k in tex] + list(tex):
            path = f"assets/minecraft/textures/{tex[key].split(':')[-1]}.png"
            if path not in self.names:
                continue
            px = [p for row in png(self.z.read(path))[:16] for p in row if p[3] > 127]
            if px:
                rgb = [sum(p[i] for p in px) // len(px) for i in range(3)]
                t = TINTS.get(block)
                return [rgb[i] * t[i] // 255 for i in range(3)] if t else rgb
        return None


def colour_of(jar, block):
    if block in FIXED:
        return FIXED[block]
    for dye, rgb in sorted(DYES.items(), key=lambda d: -len(d[0])):
        if block.startswith(dye + "_") and block[len(dye) + 1:] in ("bed", "banner", "wall_banner", "shulker_box", "stained_glass",
                                                                     "stained_glass_pane"):
            return rgb
    c = jar.colour(block)
    return (c[0] << 16 | c[1] << 8 | c[2]) if c else 0x808080


def partner(block, p):
    """The side on which this state's other half is, if it is one of two that only exist together."""
    if p.get("half") in ("lower", "upper"):
        return DIRS["up" if p["half"] == "lower" else "down"]
    if p.get("part") in ("head", "foot"):
        return DIRS[p["facing"]] ^ (p["part"] == "head")
    if p.get("extended") == "true":
        return DIRS[p["facing"]]
    if block == "piston_head":
        return DIRS[p["facing"]] ^ 1
    return None


def words(items, room=900):
    """The items as string constants of a length the compiler and a reader can take."""
    lines, cur = [], ""
    for it in items:
        if len(cur) + len(it) + 1 > room:
            lines.append(cur)
            cur = ""
        cur += (" " if cur else "") + it
    return lines + [cur]


def main(report, jar_path):
    blocks, jar = json.load(open(report, encoding="utf-8")), Jar(jar_path)
    order = sorted(blocks.items(), key=lambda b: b[1]["states"][0]["id"])
    rows, pairs, at, last = [], [], 0, None
    for name, b in order:
        block, states = name.split(":")[1], b["states"]
        assert [s["id"] for s in states] == list(range(at, at + len(states))), name
        shape = "x" if block in REFUSED else "a" if block.endswith("air") else "l" if block in LIQUIDS else jar.shape(block)
        rows.append(f"{block}:{len(states)}:{colour_of(jar, block):06x}:{shape}")
        for s in states:
            p = partner(block, s.get("properties", {}))
            key = None if p is None else "dunswe"[p]
            if key != last:
                pairs.append(f"{s['id']}{key or '-'}")
                last = key
        at += len(states)
    print(f"{len(rows)} blocks, {at} states, {len(pairs)} runs of pairs")
    out = ["namespace bloodnet", "", "// Generated by tools/gen_blocks.py. Do not edit by hand.",
           "// Every block of Minecraft 26.4.1 in the order the game numbers their states: its id, how many",
           "// states it has, an average colour, and how the small model of a stored piece draws it.", "",
           "/// Block states the game has of its own. The blocks of mods come after them.",
           f"pub const GAME_STATES: u32 = {at}u32", ""]
    for tag, items in (("BLOCK_ROWS", rows), ("PAIR_RUNS", pairs)):
        chunks = words(items)
        out += [f'priv const {tag}_{i}: str = "{c}"' for i, c in enumerate(chunks)]
        out += ["", "/// " + ("The blocks, each as `id:states:colour:shape`." if tag == "BLOCK_ROWS" else
                "Where, along the state numbers, the side of a block's other half changes."),
                f"pub fn {tag.lower()}() -> Vec<str> {{", "    ["]
        out += [f"        {tag}_{i}," for i in range(len(chunks))] + ["    ]", "}", ""]
    with open(os.path.join(ROOT, "blocks_gen.blood"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(out))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
