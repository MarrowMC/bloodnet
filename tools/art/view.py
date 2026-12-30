"""A camera, for pictures of blocks as a player sees them: with perspective, by day or by night, and with the
meshes that the mod draws while the game runs.

preview.py draws like the inventory and needs nothing but Python. This one needs numpy and Pillow, and is fast
enough for films. Lengths are in blocks. A block at (0, 0, 0) fills the space from there to (1, 1, 1).
"""
import math

import numpy as np
from PIL import Image

from . import preview
from .model import rotate

SOLID, CUTOUT, CLEAR, ADD = "solid", "cutout", "clear", "add"


def vec(*a):
    return np.array(a, float)


class Camera:
    """Looks from `eye` at `to`. `lens` is the angle it sees from top to bottom, in degrees."""

    def __init__(self, eye, to, lens=40.0, w=960, h=540, fine=2):
        self.eye, self.w, self.h, self.fine = vec(*eye), w, h, fine
        f = vec(*to) - self.eye
        self.f = f / np.linalg.norm(f)
        r = np.cross(self.f, vec(0, 1, 0))
        self.r = r / np.linalg.norm(r)
        self.u = np.cross(self.r, self.f)
        self.k = (h * fine / 2) / math.tan(math.radians(lens) / 2)
        self.size = (w * fine, h * fine)

    def spot(self, p):
        """Where a point lies on the picture, and how far away it is."""
        d = p - self.eye
        z = d @ self.f
        return self.size[0] / 2 + d @ self.r / z * self.k, self.size[1] / 2 - d @ self.u / z * self.k, z


def around(at, far, yaw, pitch, **more):
    """A camera `far` blocks from the point `at`. With `yaw` 0 it stands in the north, in front of a block that
    looks there, with 90 in the west and at 180 behind it."""
    a, b = math.radians(yaw), math.radians(pitch)
    way = vec(-math.sin(a) * math.cos(b), math.sin(b), -math.cos(a) * math.cos(b))
    return Camera(vec(*at) + far * way, at, **more)


class Quad:
    """A flat piece with a picture on it: a corner, the two edges from it along which `u` and `v` run, the
    picture as an array of 0 to 1, how bright its side is, and how it is drawn."""

    def __init__(self, o, a, b, tex, shade=1.0, own=False, way=SOLID, both=False):
        self.o, self.a, self.b, self.tex, self.shade, self.own, self.way, self.both = o, a, b, tex, shade, own, way, both


_SHEETS = {}


def _pixels(img):
    return np.array([[tuple(p) for p in row] for row in img.px], np.float32) / 255.0


def sheet(model, frame=0):
    key = id(model), frame % model.frames
    if key not in _SHEETS:
        _SHEETS[key] = model, _pixels(model.sheet(frame % model.frames))
    return _SHEETS[key][1]


def model_quads(model, turn=(0, 0), cell=(0, 0, 0), frame=0, way=CUTOUT):
    """The sides of a block model in the world."""
    out, tex = [], sheet(model, frame)
    for b in model.boxes:
        for name, face in b.faces.items():
            corner = preview.CORNERS[name]
            p = [vec(*preview.turned(rotate(corner(b.frm, b.to, u, v), b.rot), turn)) / 16 + vec(*cell) for u, v in ((0, 0), (1, 0), (0, 1))]
            x0, y0, x1, y1 = model.uv(face)
            t = tex[int(y0):max(int(y0) + 1, math.ceil(y1 - 1e-6)), int(x0):max(int(x0) + 1, math.ceil(x1 - 1e-6))]
            n = np.cross(p[1] - p[0], p[2] - p[0])
            if np.linalg.norm(n) < 1e-12:
                continue
            n = -n / np.linalg.norm(n)
            # The game shades a turned side like the nearest straight one.
            k = int(np.argmax(np.abs(n)))
            shade = (0.6, 1.0 if n[1] > 0 else 0.5, 0.8)[k] if b.shade else 1.0
            out.append(Quad(p[0], p[1] - p[0], p[2] - p[0], t, shade, b.glow, way))
    return out


def turn_of(q):
    """The matrix of a quaternion (x, y, z, w)."""
    x, y, z, w = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def _entity(n):
    """How bright Marrow draws a shaded side that looks along `n`."""
    l0, l1 = vec(0.2, 1, -0.7) / math.sqrt(1.53), vec(-0.2, 1, 0.7) / math.sqrt(1.53)
    return min(1.0, max(n @ l0, 0) * 0.6 + max(n @ l1, 0) * 0.35 + 0.38)


def piece_quads(model, at, quat, scale=(1, 1, 1), frame=0, tint=(255, 255, 255, 255), own=False, flat=True, level=1.0, way=CUTOUT, crop=(0, 0, 1, 1)):
    """The sides of a mesh as the mod draws it: a model measured from the middle of a block, at a place in the world.
    `flat` ones are as bright on every side, `level` times their colour. `crop` is the part of the picture shown,
    which moves on every side by the same share of the whole sheet."""
    tex, m = sheet(model, frame), turn_of(quat)
    size, colour = model.size, np.array(tint, np.float32) / 255
    out = []
    for b in model.boxes:
        for name, face in b.faces.items():
            corner = preview.CORNERS[name]
            p = [m @ ((vec(*corner(b.frm, b.to, u, v)) - 8) / 16 * vec(*scale)) + vec(*at) for u, v in ((0, 0), (1, 0), (0, 1))]
            uv = [c / size for c in model.uv(face)]
            x0, x1 = (size * (crop[0] + (crop[2] - crop[0]) * c) for c in (uv[0], uv[2]))
            y0, y1 = (size * (crop[1] + (crop[3] - crop[1]) * c) for c in (uv[1], uv[3]))
            n = np.cross(p[1] - p[0], p[2] - p[0])
            if np.linalg.norm(n) < 1e-14:
                continue
            n = -n / np.linalg.norm(n)
            q = Quad(p[0], p[1] - p[0], p[2] - p[0], tex, (1.0 if flat else _entity(n)) * level, own, way)
            q.part, q.tint = (x0, y0, x1, y1), colour
            out.append(q)
    return out


class Shot:
    """A picture while it is drawn. Everything solid may be drawn once and kept as the start of many frames."""

    def __init__(self, cam, light=1.0, sky=((0.36, 0.39, 0.45), (0.23, 0.25, 0.30))):
        self.cam, self.light = cam, light
        w, h = cam.size
        t = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
        self.rgb = np.broadcast_to((np.array(sky[0], np.float32) * (1 - t) + np.array(sky[1], np.float32) * t), (h, w, 3)).copy()
        self.far = np.full((h, w), np.inf, np.float32)
        self.late = []

    def copy(self):
        out = Shot.__new__(Shot)
        out.cam, out.light, out.rgb, out.far, out.late = self.cam, self.light, self.rgb.copy(), self.far.copy(), list(self.late)
        return out

    def draw(self, quads):
        for q in quads:
            if q.way in (CLEAR, ADD):
                self.late.append(q)
            else:
                self._put(q)
        return self

    def _put(self, q):
        cam = self.cam
        n = np.cross(q.a, q.b)
        away = n @ (q.o - cam.eye)
        if away < 0 and not q.both or abs(away) < 1e-12:
            return
        ends = [cam.spot(p) for p in (q.o, q.o + q.a, q.o + q.b, q.o + q.a + q.b)]
        if min(e[2] for e in ends) < 0.02:
            return
        x0, x1 = max(0, int(min(e[0] for e in ends))), min(cam.size[0], int(max(e[0] for e in ends)) + 2)
        y0, y1 = max(0, int(min(e[1] for e in ends))), min(cam.size[1], int(max(e[1] for e in ends)) + 2)
        if x0 >= x1 or y0 >= y1:
            return
        xs = (np.arange(x0, x1) + 0.5 - cam.size[0] / 2) / cam.k
        ys = (cam.size[1] / 2 - np.arange(y0, y1) - 0.5) / cam.k
        # The way of the eye through a pixel is f + x r + y u; it meets the plane of the quad after `t` of it.
        nf, nr, nu = n @ cam.f, n @ cam.r, n @ cam.u
        den = nf + xs[None, :] * nr + ys[:, None] * nu
        with np.errstate(divide="ignore", invalid="ignore"):
            t = away / den
            e = cam.eye - q.o
            aa, bb = q.a @ q.a, q.b @ q.b

            def along(v, vv):
                return (e @ v + t * (cam.f @ v + xs[None, :] * (cam.r @ v) + ys[:, None] * (cam.u @ v))) / vv
            u, v = along(q.a, aa), along(q.b, bb)
            inside = (u >= 0) & (u < 1) & (v >= 0) & (v < 1) & (t > 0) & (t < self.far[y0:y1, x0:x1] - 1e-7)
        if not inside.any():
            return
        th, tw = q.tex.shape[:2]
        if hasattr(q, "part"):
            px0, py0, px1, py1 = q.part
            i = np.clip((px0 + (px1 - px0) * u[inside]).astype(int), 0, tw - 1)
            j = np.clip((py0 + (py1 - py0) * v[inside]).astype(int), 0, th - 1)
            c = q.tex[j, i] * q.tint
        else:
            c = q.tex[(v[inside] * th).astype(int), (u[inside] * tw).astype(int)]
        rgb, a = np.clip(c[:, :3] * q.shade * (1.0 if q.own else self.light), 0, 1), c[:, 3:]
        yy, xx = np.nonzero(inside)
        yy, xx = yy + y0, xx + x0
        if q.way in (CLEAR, ADD):
            old = self.rgb[yy, xx]
            self.rgb[yy, xx] = np.clip(rgb * a + old * (1 if q.way == ADD else 1 - a), 0, 1)
            return
        keep = a[:, 0] >= 0.1
        self.rgb[yy[keep], xx[keep]] = rgb[keep]
        self.far[yy[keep], xx[keep]] = t[inside][keep]

    def image(self):
        """The finished picture. What one can see through comes last, in the order it was given in."""
        for q in self.late:
            self._put(q)
        self.late = []
        img = Image.fromarray((np.clip(self.rgb, 0, 1) * 255 + 0.5).astype(np.uint8))
        return img.resize((self.cam.w, self.cam.h), Image.BOX) if self.cam.fine > 1 else img


def ground(x0, z0, x1, z1, y=0.0, tone=(0.30, 0.31, 0.33)):
    """A floor of plain blocks, so that one sees where things stand."""
    n = 16
    tex = np.ones((n, n, 4), np.float32)
    tex[..., :3] = np.array(tone, np.float32)
    tex[0, :, :3] *= 0.86
    tex[:, 0, :3] *= 0.86
    return [Quad(vec(x, y, z), vec(1, 0, 0), vec(0, 0, 1), tex) for x in range(x0, x1) for z in range(z0, z1)]
