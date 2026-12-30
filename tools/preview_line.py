"""Films of fabrication lines and Mask Writers at work, without the game.

The lines are real: a test that is written into a copy of the mod builds them, runs them tick by tick, and collects
the pieces that line_draw.blood would hand to the graphics card for every frame. So what one sees here is what the
code does, and nothing is played twice. Only the camera and the light are this file's own.

    python tools/preview_line.py            every film, into build/film/
    python tools/preview_line.py line desk  some of them
    --sheet N                               a sheet of every Nth frame instead of a film
    --yaw 30 --pitch 20 --far 4 --at 1 --size 480x300 --night
Needs numpy and Pillow, and Marrow as for the tests (scripts/env.ps1).
"""
import argparse
import math
import os
import shutil
import struct
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from art import machines as M  # noqa: E402
from art import view as V  # noqa: E402
from art import wafers  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILM = os.path.join(ROOT, "build", "film")
# Every film: the machines from left to right (L, E, D, P for a Lithography Machine with Projection optics, which makes
# Radio Dies of two layers, M for a Mask Writer, or O for one that makes optics), how many wafers, frames to a tick, and
# its scenes: what is written on them, the tick each starts at, and how many ticks it lasts. The ticks are as the mod
# says them, so that a film still shows the same when a stage takes longer.
X, E, D = ("FabStage.%s.ticks()" % s for s in ("Expose", "Etch", "Deposit"))
DESK = "DESK_TICKS"
FILMS = {
    "expose": ("LED", 1, 1, [("start", "0u64", 44), ("in the middle", f"{X} / 2u64 - 30u64", 70), ("end", f"{X} - 36u64", 44)]),
    "etch": ("LED", 1, 1, [("start", X, 44), ("in the middle", f"{X} + {E} / 2u64 - 95u64", 150), ("end", f"{X} + {E} - 34u64", 44)]),
    "deposit": ("LED", 1, 1, [("start", f"{X} + {E}", 40), ("in the middle", f"{X} + {E} + {D} / 2u64 - 50u64", 100), ("end", f"{X} + {E} + {D} - 34u64", 44)]),
    "whole": ("LED", 1, 1, [("", "0u64", 1210)]),
    "line": ("LED", 6, 1, [("", f"{X} + {E} + {D}", 160)]),
    "long": ("LEEDDD", 8, 1, [("", f"2u64 * ({X} + {E} + {D})", 160)]),
    "desk": ("M", 1, 1, [("start", "0u64", 60), ("in the middle", f"{DESK} / 2u64", 110), ("end", f"{DESK} - 40u64", 50)]),
    "mask": ("M", 1, 1, [("", "0u64", 1210)]),
    "fields": ("PED", 1, 1, [("start", "0u64", 44), ("in the middle", f"{X} / 2u64 - 45u64", 90), ("end", f"{X} - 36u64", 44)]),
    "layers": ("PED", 1, 1, [("the first layer is done", f"{X} + {E} + {D} - 25u64", 70), ("the second is exposed", f"{X} + {E} + {D} + {X} / 2u64 - 30u64", 60),
                             ("etched", f"2u64 * {X} + {E} + {D} + {E} / 2u64 - 95u64", 60), ("and gets its metal", f"2u64 * ({X} + {E}) + {D} + {D} / 2u64 - 30u64", 60), ("done", f"2u64 * ({X} + {E} + {D}) - 40u64", 45)]),
    "tier": ("PEEDDD", 8, 1, [("", f"2u64 * ({X} + {E} + {D})", 160)]),
    "optics": ("O", 1, 1, [("start", "0u64", 60), ("in the middle", f"{DESK} / 2u64", 90), ("later", f"{DESK} - 200u64", 60), ("end", f"{DESK} - 40u64", 60)]),
    "wake2": ("PED", 0, 1, [("", "0u64", 40)]),
    "cut2": ("PED", 5, 1, [("without energy from the 20th tick to the 80th", f"{X} + {E} + {D} + 85u64", 130)]),
    "wake": ("LED", 0, 1, [("", "0u64", 40)]),
    "cut": ("LED", 5, 1, [("without energy from the 20th tick to the 80th", f"{X} + {E} + {D} + 85u64", 130)]),
}
KINDS = {"L": ("Kind.Litho", "litho"), "E": ("Kind.Etcher", "etcher"), "D": ("Kind.Deposition", "chamber"), "M": ("Kind.MaskWriter", "writer"),
         "P": ("Kind.Litho", "litho"), "O": ("Kind.MaskWriter", "writer")}
PIECE = struct.Struct("<2I10f5I")

TEST = """namespace bloodnet

priv fn film_add(mut out: Vec<u8>, v: u32) {
    for i in 0u32..4u32 {
        out.push(((v >> (i * 8u32)) & 255u32).to_u8())
    }
}

priv fn film_pieces(mut out: Vec<u8>, mut queue: Vec<marrow.MeshInstance>, shape: u64, way: u32) {
    for m in queue {
        film_add(mut out, shape.to_u32())
        film_add(mut out, way | (m.meta[2].to_u32() << 8u32))
        for v in [m.rel_pos_sx[0], m.rel_pos_sx[1], m.rel_pos_sx[2], m.rel_pos_sx[3], m.scale_yz[0], m.scale_yz[1], m.quat[0], m.quat[1], m.quat[2], m.quat[3]] {
            film_add(mut out, v.to_bits())
        }
        for i in 0u64..4u64 {
            film_add(mut out, m.uv_rect[i].to_u32())
        }
        film_add(mut out, m.rgba_le)
    }
    queue.clear()
}

test "film: a line" {
    let kinds: Vec<Kind> = [$KINDS]
    let desk: bool = kinds[0] == Kind.MaskWriter
    let g: Grid = fab_row(kinds, false)
    let art: LineArt = LineArt.new()
    if $FINE {
        g.fabs.book = FabBook.sample_tiers()
    }
    if desk && $FINE {
        let .Some(m) = g.fabs.book.mask_item(optics_item(1u8)) else { return }
        assert g.desk_put(0u64, m.blank, 1u64, false) == 1u64
        g.desk_want(0u64, m.mask)
        for st in m.costs {
            assert g.desk_put(0u64, st.item, st.count, false) == st.count
        }
    } else if desk {
        assert g.desk_put(0u64, id_of("blank_mask"), 1u64, false) == 1u64
        g.desk_want(0u64, id_of("mask_routing"))
    } else {
        let names: [str; 7] = ["mask_logic", "mask_memory", "mask_routing", "mask_interface", "mask_power", "mask_sensor", "mask_radio"]
        for i in 0u64..(if $FINE { 7u64 } else { 6u64 }) {
            let _: Option<u64> = g.line_mask(0u64, i, id_of(names[i]))
        }
        if $FINE {
            assert g.line_optics(0u64, optics_item(1u8)) is .Some(_)
        }
        if $WAFERSu64 > 0u64 {
            fab_feed(mut g, if $FINE { g.fabs.book.recipes.len() - 1u64 } else { F_LOGIC }, $WAFERSu64)
        }
    }
    let scenes: Vec<(u64, u64)> = [$SCENES]
    let out: Vec<u8> = Vec.new<u8>()
    let ran: u64 = 0u64
    for scene in scenes {
        if scene.0 > ran {
            fab_ticks(mut g, scene.0 - ran)
            ran = scene.0
        }
        for frame in 0u64..scene.1 * $PARTSu64 {
            let part: f32 = (frame % $PARTSu64).to_f32() / $PARTSu64.to_f32()
            let dark: bool = $CUT && frame >= 20u64 && frame < 80u64
            if frame % $PARTSu64 == 0u64 && !dark {
                fab_ticks(mut g, 1u64)
                ran = ran + 1u64
            }
            let time: f32 = (scene.0 + frame / $PARTSu64).to_f32() + part
            let bay: Bay = Bay { mid: [0.0f32; 3], face: FACE_NORTH, light: [255u8, 255u8, 0u8, 255u8], near: true, lit: !dark, wake: $WAKE, time }
            if desk {
                art.desk(g.fabs.book, g.desk_show(0u64, part), bay)
            } else {
                let show: LineShow = g.line_show(0u64, part)
                let bays: Vec<Bay> = Vec.new<Bay>()
                for i in 0u64..show.blocks.len() {
                    bays.push(Bay { mid: [0.0f32 - i.to_f32(), 0.0f32, 0.0f32], ..bay })
                }
                art.line(g.fabs.book, show, bays)
            }
            let one: Vec<u8> = Vec.new<u8>()
            for s in 0u64..FAB_SHAPES {
                film_pieces(mut one, mut art.solid[s], s, 0u32)
                film_pieces(mut one, mut art.distant[s], s, 1u32)
            }
            for s in 0u64..FAB_SHAPES {
                film_pieces(mut one, mut art.clear[s], s, 2u32)
            }
            film_add(mut out, (one.len() / 68u64).to_u32())
            for b in one {
                out.push(b)
            }
        }
    }
    let ok: bool = try {
        provide { std.sys.Host } {
            std.sys.Fs.write("$OUT", out)?
        }
        true
    } catch {
        std.sys.IoError { .. } => false
    }
    assert ok
}
"""


def shoot(name, path):
    """Runs the line of a film and writes the pieces of its frames to a file."""
    kinds, count, parts, scenes = FILMS[name]
    mod = os.path.join(FILM, "mods", "bloodnet")
    shutil.rmtree(mod, ignore_errors=True)
    os.makedirs(mod)
    src = os.path.join(ROOT, "mods", "bloodnet")
    for f in os.listdir(src):
        if f.endswith(".blood"):
            shutil.copy(os.path.join(src, f), mod)
    pack = os.path.join(mod, "package.blood")
    with open(pack, encoding="utf-8") as f:
        text = f.read()
    with open(pack, "w", encoding="utf-8", newline="\n") as f:
        f.write(text.replace("    caps: []\n", "    caps: []\n    test_caps: [.Fs, .Net, .Process, .Env, .Stdio, .Tty, .Clock, .Random, .Db, .Scheduler]\n", 1))
    test = TEST
    for key, value in (("KINDS", ", ".join(KINDS[k][0] for k in kinds)), ("WAFERS", count), ("SCENES", ", ".join(f"({start}, {ticks}u64)" for _, start, ticks in scenes)), ("PARTS", parts),
                       ("WAKE", {"wake": "frame.to_f32().min(WAKE_TICKS)", "cut": "(if frame < 20u64 { WAKE_TICKS } else if frame < 80u64 { 46.0f32 - frame.to_f32() } else { frame.to_f32() - 80.0f32 }).max(0.0f32).min(WAKE_TICKS)"}.get(name.rstrip("2"), "WAKE_TICKS")),
                       ("CUT", "true" if name.startswith("cut") else "false"), ("FINE", "true" if kinds[0] in "PO" else "false"), ("OUT", path.replace("\\", "/"))):
        test = test.replace("$" + key, str(value))
    with open(os.path.join(mod, "zz_film_tests.blood"), "w", encoding="utf-8", newline="\n") as f:
        f.write(test)
    if os.path.exists(path):
        os.remove(path)
    env = os.path.join(ROOT, "scripts", "env.ps1")
    run = subprocess.run(["powershell", "-NoProfile", "-Command", f"Set-Location '{ROOT}'; . '{env}'; Set-Location '{FILM}'; marrow test mods\\bloodnet -k 'film:'"],
                         capture_output=True, text=True)
    if not os.path.exists(path):
        sys.exit(run.stdout[-3000:] + run.stderr[-1500:])


def frames_of(path):
    """The frames of a film: lists of (shape, way and flags, place, size, turn, picture, colour)."""
    with open(path, "rb") as f:
        data = f.read()
    out, at = [], 0
    while at < len(data):
        n = struct.unpack_from("<I", data, at)[0]
        out.append([PIECE.unpack_from(data, at + 4 + PIECE.size * i) for i in range(n)])
        at += 4 + PIECE.size * n
    return out


_LOOK = []


def look():
    """The shapes as the graphics card gets them, and the sheet of pictures."""
    if not _LOOK:
        img, places = wafers.sheet()
        shapes = []
        for sides in wafers.SHAPES.values():
            out = []
            for corners, way, uv in sides:
                if len(uv) == 2:
                    p = uv[1].tiles[uv[0]][0]
                    x0, y0, x1, y1 = places[p.bytes() + bytes((p.w,))]
                    uv = x0 / img.w, y0 / img.h, x1 / img.w, y1 / img.h
                c = np.array(corners, float)
                out.append((c[0], c[3] - c[0], c[1] - c[0], np.array(way, float), uv))
            shapes.append(out)
        _LOOK.append((shapes, V._pixels(img)))
    return _LOOK[0]


def quads(frame):
    shapes, tex = look()
    high, wide = tex.shape[:2]
    out = []
    for n in frame:
        way, flags, pos, scale, uv, rgba = n[1] & 255, n[1] >> 8, np.array(n[2:5]), np.array(n[5:8]), [v / 65535 for v in n[12:16]], n[16]
        m = V.turn_of(n[8:12])
        tint = np.array([(rgba >> s & 255) / 255 for s in (0, 8, 16, 24)], np.float32)
        own = bool(flags & UNSHADED)
        for o, a, b, normal, (u0, v0, u1, v1) in shapes[n[0]]:
            q = V.Quad(m @ (o * scale) + pos + 0.5, m @ (a * scale), m @ (b * scale), tex, 1.0 if own else V._entity(m @ normal), own, V.CLEAR if way == 2 else V.CUTOUT)
            q.part = tuple(k * (uv[i] + (uv[i + 2] - uv[i]) * c) for c, i, k in ((u0, 0, wide), (v0, 1, high), (u1, 0, wide), (v1, 1, high)))
            q.tint = tint
            out.append(q)
    return out


# The flag of Marrow's meshes (MESH_FLAG_UNSHADED) for what has its own light.
UNSHADED = 16


def still(kinds):
    """What stands still of a line, with the first machine in the block at 0."""
    out, last = [], len(kinds) - 1
    for i, k in enumerate(kinds):
        joined, name = ("l" if i else "") + ("r" if i < last else ""), KINDS[k][1]
        out += V.model_quads(M.body(name, name, joined, k not in "MO"), (0, 0), (-i, 0, 0))
    return out


_JOB = {}


def _begin(base, frames):
    _JOB.update(base=base, frames=frames)


def _draw(n):
    return _JOB["base"].copy().draw(quads(_JOB["frames"][n])).image()


def pictures(name, frames, args, which):
    kinds = FILMS[name][0]
    w, h = (int(v) for v in args.size.split("x"))
    at = args.at if args.at is not None else (len(kinds) - 1) / 2
    cam = V.around((0.5 - at, args.height, 0.45), args.far or 1.6 + 1.05 * len(kinds), args.yaw, args.pitch, w=w, h=h, lens=args.lens, fine=2)
    base = V.Shot(cam, 0.16, ((0.05, 0.06, 0.09), (0.03, 0.03, 0.05))) if args.night else V.Shot(cam)
    base.draw(still(kinds))
    base.draw(V.ground(-len(kinds) - 3, -4, 5, 5))
    with ProcessPoolExecutor(min(8, os.cpu_count()), initializer=_begin, initargs=(base, frames)) as pool:
        return list(pool.map(_draw, which, chunksize=2))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("films", nargs="*", default=[])
    p.add_argument("--sheet", type=int, default=0)
    p.add_argument("--start", type=int, default=0)
    p.add_argument("--end", type=int, default=0)
    p.add_argument("--cols", type=int, default=5)
    p.add_argument("--yaw", type=float, default=24)
    p.add_argument("--pitch", type=float, default=22)
    p.add_argument("--far", type=float, default=0)
    p.add_argument("--at", type=float)
    p.add_argument("--height", type=float, default=0.45)
    p.add_argument("--lens", type=float, default=34)
    p.add_argument("--size", default="480x300")
    p.add_argument("--night", action="store_true")
    p.add_argument("--reuse", action="store_true", help="draw the pieces of the last run again")
    p.add_argument("--out", default="")
    args = p.parse_args()
    for name in args.films or FILMS:
        pieces = os.path.join(FILM, name + ".bin")
        if not (args.reuse and os.path.exists(pieces)):
            shoot(name, pieces)
        frames = frames_of(pieces)
        ims = pictures(name, frames, args, range(args.start, args.end or len(frames), max(1, args.sheet)))
        words = [text for text, _, ticks in FILMS[name][3] for _ in range(ticks * FILMS[name][2])]
        for im, text in zip(ims, words[args.start::max(1, args.sheet)]):
            ImageDraw.Draw(im).text((8, 6), text, fill=(225, 228, 236))
        path = os.path.join(FILM, (args.out or name) + (".png" if args.sheet else ".gif"))
        w, h = ims[0].size
        if args.sheet:
            whole = Image.new("RGB", (args.cols * w, math.ceil(len(ims) / args.cols) * h))
            for i, im in enumerate(ims):
                whole.paste(im, (i % args.cols * w, i // args.cols * h))
            whole.save(path)
        else:
            some = Image.new("RGB", (w, h * 4))
            for i in range(4):
                some.paste(ims[i * (len(ims) - 1) // 3], (0, i * h))
            some = some.quantize(160)
            ims = [im.quantize(palette=some, dither=Image.Dither.NONE) for im in ims]
            ims[0].save(path, save_all=True, append_images=ims[1:], duration=50 // FILMS[name][2], loop=0, optimize=True)
        print(f"{name}: {len(frames)} frames, {sum(map(len, frames)) // len(frames)} pieces each, {os.path.getsize(path) // 1024} KB -> {path}")


if __name__ == "__main__":
    main()
