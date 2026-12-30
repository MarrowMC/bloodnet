"""A small software renderer, so a model can be looked at without starting the game.

It draws a `Model` the way the game's inventory does (from above, at an angle, no perspective),
with the game's flat shading per side and with see-through pixels blended in depth order.
"""
import math

from .model import rotate
from .paint import Img, rgba

# Corner order for each side as (u, v) runs (0,0) (1,0) (1,1) (0,1); matches how the game
# lays a texture on that side. Each entry picks from (frm, to) per axis.
CORNERS = {
    "north": lambda f, t, u, v: (t[0] + (f[0] - t[0]) * u, t[1] + (f[1] - t[1]) * v, f[2]),
    "south": lambda f, t, u, v: (f[0] + (t[0] - f[0]) * u, t[1] + (f[1] - t[1]) * v, t[2]),
    "west": lambda f, t, u, v: (f[0], t[1] + (f[1] - t[1]) * v, f[2] + (t[2] - f[2]) * u),
    "east": lambda f, t, u, v: (t[0], t[1] + (f[1] - t[1]) * v, t[2] + (f[2] - t[2]) * u),
    "up": lambda f, t, u, v: (f[0] + (t[0] - f[0]) * u, t[1], f[2] + (t[2] - f[2]) * v),
    "down": lambda f, t, u, v: (f[0] + (t[0] - f[0]) * u, f[1], t[2] + (f[2] - t[2]) * v),
}
NORMALS = {"north": (0, 0, -1), "south": (0, 0, 1), "west": (-1, 0, 0), "east": (1, 0, 0),
           "up": (0, 1, 0), "down": (0, -1, 0)}


# The (x, y) turn that takes the north side of a model to each side.
TURNS = {"north": (0, 0), "east": (0, 90), "south": (0, 180), "west": (0, 270), "down": (90, 0), "up": (270, 0)}


# How the game turns a whole model: first by `x`, then by `y`, in quarter turns.
def turned(p, turn, about=8.0):
    """Turns a point (or, with `about` 0, a direction) by a blockstate's (x, y) degrees."""
    x, y, z = p[0] - about, p[1] - about, p[2] - about
    for _ in range(turn[0] // 90 % 4):
        y, z = z, -y
    for _ in range(turn[1] // 90 % 4):
        x, z = -z, x
    return (x + about, y + about, z + about)


def rotated(p, x, y):
    """Turns a point the way the game does for a picture in a slot: about y first, then x."""
    a, b = math.radians(x), math.radians(y)
    px, py, pz = p
    px, pz = px * math.cos(b) + pz * math.sin(b), -px * math.sin(b) + pz * math.cos(b)
    return (px, py * math.cos(a) - pz * math.sin(a), py * math.sin(a) + pz * math.cos(a))


def render(model, size=200, yaw=35.0, pitch=28.0, frame=0, bg=(74, 80, 92, 255), zoom=1.0):
    """Draws `model` into a `size` x `size` image, seen from the south-east and above."""
    return render_scene([(model, (0, 0), (0, 0, 0))], size, size, yaw, pitch, frame, bg, size / 25.0 * zoom)


def render_scene(items, w, h, yaw=35.0, pitch=28.0, frame=0, bg=(74, 80, 92, 255), scale=None, centre=False):
    """Draws several models at once. Each item is (model, (x, y) turn, (x, y, z) cell). Without a
    `scale` (pixels per sixteenth of a block) the picture is fitted to the models, and with
    `centre` they are only moved to its middle."""
    ya, pa = math.radians(yaw), math.radians(pitch)
    cy_, sy_, cp, sp = math.cos(ya), math.sin(ya), math.cos(pa), math.sin(pa)

    def turn(n):
        x, y, z = n
        x, z = x * cy_ - z * sy_, x * sy_ + z * cy_
        y, z = y * cp - z * sp, y * sp + z * cp
        return (x, y, z)

    quads = []
    for model, way, cell in items:
        sheet = model.sheet(frame)
        for b in model.boxes:
            for name, face in b.faces.items():
                n = NORMALS[name]
                if b.rot:
                    o = rotate((0, 0, 0), b.rot)
                    r = rotate(n, b.rot)
                    n = (r[0] - o[0], r[1] - o[1], r[2] - o[2])
                n = turned(n, way, 0.0)
                if turn(n)[2] <= 1e-6:
                    continue
                shade = 1.0
                if b.shade:
                    shade = (0.6 * n[0] * n[0] + (1.0 if n[1] > 0 else 0.5) * n[1] * n[1] + 0.8 * n[2] * n[2])
                rect = model.uv(face)
                quad = []
                for u, v in ((0, 0), (1, 0), (1, 1), (0, 1)):
                    p = turned(rotate(CORNERS[name](b.frm, b.to, u, v), b.rot), way)
                    p = turn([p[i] - 8.0 + 16.0 * cell[i] for i in range(3)])
                    quad.append(p + (rect[0] + (rect[2] - rect[0]) * u, rect[1] + (rect[3] - rect[1]) * v))
                quads.append((quad, sheet, shade, rect))
    mid_x = mid_y = 0.0
    if scale is None or centre:
        xs = [p[0] for q in quads for p in q[0]]
        ys = [p[1] for q in quads for p in q[0]]
        mid_x, mid_y = (min(xs) + max(xs)) / 2.0, (min(ys) + max(ys)) / 2.0
        scale = scale or min((w - 16) / (max(xs) - min(xs)), (h - 16) / (max(ys) - min(ys)))
    color = [[rgba(bg)] * w for _ in range(h)]
    depth = [[-1e9] * w for _ in range(h)]
    frags = {}
    for quad, sheet, shade, rect in quads:
        q = [(w / 2.0 + (p[0] - mid_x) * scale, h / 2.0 - (p[1] - mid_y) * scale) + p[2:] for p in quad]
        for tri in ((q[0], q[1], q[2]), (q[0], q[2], q[3])):
            _triangle(tri, sheet, shade, color, depth, frags, (w, h), rect)
    for (x, y), found in frags.items():
        found.sort(key=lambda it: it[0])
        base = color[y][x]
        for z, c in found:
            if z > depth[y][x]:
                t = c[3] / 255.0
                base = (int(c[0] * t + base[0] * (1 - t)), int(c[1] * t + base[1] * (1 - t)),
                        int(c[2] * t + base[2] * (1 - t)), 255)
        color[y][x] = base
    out = Img(w, h)
    out.px = color
    return out


def _triangle(tri, sheet, shade, color, depth, frags, size, clamp):
    (ax, ay, az, au, av), (bx, by, bz, bu, bv), (cx, cy, cz, cu, cv) = tri
    area = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
    if abs(area) < 1e-9:
        return
    lo_x, hi_x = max(0, int(min(ax, bx, cx))), min(size[0] - 1, int(max(ax, bx, cx)) + 1)
    lo_y, hi_y = max(0, int(min(ay, by, cy))), min(size[1] - 1, int(max(ay, by, cy)) + 1)
    inv = 1.0 / area
    ux0, uy0, ux1, uy1 = clamp
    for y in range(lo_y, hi_y + 1):
        py = y + 0.5
        row_c, row_d = color[y], depth[y]
        for x in range(lo_x, hi_x + 1):
            px = x + 0.5
            w0 = ((bx - px) * (cy - py) - (by - py) * (cx - px)) * inv
            w1 = ((cx - px) * (ay - py) - (cy - py) * (ax - px)) * inv
            w2 = 1.0 - w0 - w1
            if w0 < -1e-6 or w1 < -1e-6 or w2 < -1e-6:
                continue
            z = az * w0 + bz * w1 + cz * w2
            tu = min(max(int(au * w0 + bu * w1 + cu * w2), int(ux0)), int(math.ceil(ux1)) - 1)
            tv = min(max(int(av * w0 + bv * w1 + cv * w2), int(uy0)), int(math.ceil(uy1)) - 1)
            c = sheet.px[tv][tu]
            if c[3] == 0:
                continue
            c = (min(255, int(c[0] * shade)), min(255, int(c[1] * shade)), min(255, int(c[2] * shade)), c[3])
            if c[3] == 255:
                if z > row_d[x]:
                    row_d[x] = z
                    row_c[x] = c
            else:
                frags.setdefault((x, y), []).append((z, c))


FONT = {
    "A": "010101111101101", "B": "110101110101110", "C": "011100100100011", "D": "110101101101110",
    "E": "111100110100111", "F": "111100110100100", "G": "011100101101011", "H": "101101111101101",
    "I": "111010010010111", "J": "001001001101010", "K": "101101110101101", "L": "100100100100111",
    "M": "101111111101101", "N": "110101101101101", "O": "010101101101010", "P": "110101110100100",
    "Q": "010101101110011", "R": "110101110101101", "S": "011100010001110", "T": "111010010010010",
    "U": "101101101101111", "V": "101101101101010", "W": "101101111111101", "X": "101101010101101",
    "Y": "101101010010010", "Z": "111001010100111", "0": "111101101101111", "1": "010110010010111",
    "2": "110001010100111", "3": "110001010001110", "4": "101101111001001", "5": "111100110001110",
    "6": "011100111101111", "7": "111001010010010", "8": "111101111101111", "9": "111101111001110",
    "-": "000000111000000", ",": "000000000010100", ".": "000000000000010", "/": "001001010100100",
}


def text(img, x, y, s, c=(236, 238, 244, 255), scale=2):
    for ch in s.upper():
        g = FONT.get(ch)
        if g:
            for k, bit in enumerate(g):
                if bit == "1":
                    img.fill(x + (k % 3) * scale, y + (k // 3) * scale, scale, scale, c)
        x += 4 * scale
    return x


def sheet_of(models, cols=4, size=200, bg=(74, 80, 92, 255)):
    """A contact sheet: every (title, model, view options) drawn in a labelled cell."""
    rows = (len(models) + cols - 1) // cols
    label = 18
    out = Img(cols * size, rows * (size + label), bg)
    for n, (title, model, view) in enumerate(models):
        cx, cy = (n % cols) * size, (n // cols) * (size + label)
        out.paste(render(model, size=size, bg=bg, **view), cx, cy)
        text(out, cx + 8, cy + size + 2, title)
    return out
