"""Block models built from boxes.

A `Model` is a list of boxes in the 0..16 space of one block. Every side of every box is drawn
by a painter (see paint.py); the sides are then packed into one square texture and the model
is written as an ordinary Minecraft block model, the same format Blockbench exports and opens.
"""
import math

from .paint import Face, Img

FACES = ("north", "south", "west", "east", "up", "down")
PAD = 1


class Box:
    def __init__(self, frm, to, faces, rot, shade, glow=False):
        self.frm, self.to, self.faces, self.rot, self.shade, self.glow = frm, to, faces, rot, shade, glow


class Model:
    def __init__(self, name, frames=1, frametime=2, ppu=1):
        self.name, self.frames, self.frametime, self.ppu = name, frames, frametime, ppu
        self.blend = False  # the game blends each picture into the next one
        self.boxes = []
        self.tiles = []      # per unique face: list of Img, one per frame
        self.lookup = {}
        self.places = None
        self.whole = None
        self.size = 0

    def box(self, frm, to, paint, only=None, skip="", rot=None, shade=True, ppu=None, glow=False):
        """Adds a box from corner `frm` to corner `to`.

        `paint` is one painter for every side, or a dict from side name to painter (with "side"
        for the four walls and "*" for the rest). `only`/`skip` pick sides by their first
        letters, e.g. skip="ud". `rot` is (axis, degrees, origin) with degrees in steps of 22.5.
        A box that `glow`s is as bright at night as by day.
        """
        faces = {}
        for name in FACES:
            if (only is not None and name[0] not in only) or name[0] in skip:
                continue
            painter = paint
            if isinstance(paint, dict):
                painter = paint.get(name)
                if painter is None and name not in ("up", "down"):
                    painter = paint.get("side")
                if painter is None:
                    painter = paint.get("*")
                if painter is None:
                    continue
            frames = []
            for n in range(self.frames):
                f = Face(name, frm, to, ppu or self.ppu, n, self.frames)
                painter(f)
                frames.append(f.img)
                if not f.moves:
                    frames *= self.frames
                    break
            key = (frames[0].w, frames[0].h, b"".join(i.bytes() for i in frames))
            if key not in self.lookup:
                self.lookup[key] = len(self.tiles)
                self.tiles.append(frames)
            faces[name] = (self.lookup[key], f.fw * f.ppu, f.fh * f.ppu)
        self.boxes.append(Box(tuple(frm), tuple(to), faces, rot, shade, glow))
        self.places = self.whole = None
        return self

    # ------------------------------------------------------------ packing
    def pack(self):
        """Lays the painted sides out on the smallest square texture that holds them."""
        if self.places is not None:
            return
        order = sorted(range(len(self.tiles)), key=lambda t: (-self.tiles[t][0].h, -self.tiles[t][0].w))
        size = 16
        while True:
            places, x, y, row = {}, 0, 0, 0
            ok = True
            for t in order:
                w, h = self.tiles[t][0].w + 2 * PAD, self.tiles[t][0].h + 2 * PAD
                if x + w > size:
                    x, y, row = 0, y + row, 0
                if w > size or y + h > size:
                    ok = False
                    break
                places[t] = (x + PAD, y + PAD)
                x, row = x + w, max(row, h)
            if ok:
                self.places, self.size = places, size
                return
            size *= 2

    def sheet(self, frame=0):
        """The packed texture for one frame. Each side is grown by a pixel of its own edge
        colour so that neighbours do not bleed into it when the game shrinks the texture."""
        self.pack()
        out = Img(self.size, self.size)
        for t, (x, y) in self.places.items():
            rows = [row[:1] * PAD + row + row[-1:] * PAD for row in self.tiles[t][frame].px]
            for j, row in enumerate(rows[:1] * PAD + rows + rows[-1:] * PAD):
                out.px[y - PAD + j][x - PAD:x - PAD + len(row)] = row
        return out

    def texture(self):
        """The texture file: all frames stacked top to bottom."""
        if self.whole is not None:
            return self.whole
        self.pack()
        out = Img(self.size, self.size * self.frames)
        out.px = [row for n in range(self.frames) for row in self.sheet(n).px]
        self.whole = out
        return out

    def mcmeta(self):
        if self.frames <= 1:
            return None
        return {"animation": {**({"interpolate": True} if self.blend else {}), "frametime": self.frametime}}

    def uv(self, face):
        """The (x0, y0, x1, y1) pixel rectangle of a side on the packed texture."""
        tile, w, h = face
        x, y = self.places[tile]
        return (x, y, x + w, y + h)

    def elements(self, skin="#skin"):
        """The boxes as a model file lists them, painted with the texture called `skin`."""
        self.pack()
        k = 16.0 / self.size
        elements = []
        for b in self.boxes:
            faces = {}
            for name, face in b.faces.items():
                x0, y0, x1, y1 = self.uv(face)
                faces[name] = {"uv": [round(x0 * k, 4), round(y0 * k, 4), round(x1 * k, 4), round(y1 * k, 4)],
                               "texture": skin}
            el = {"from": list(b.frm), "to": list(b.to), "faces": faces}
            if b.rot:
                axis, angle, origin = b.rot
                el["rotation"] = {"angle": angle, "axis": axis, "origin": list(origin)}
            if not b.shade:
                el["shade"] = False
            if b.glow:
                el["light_emission"] = 15
            elements.append(el)
        return elements

    def json(self, texture, particle, parent="minecraft:block/block", display=None):
        out = {"parent": parent, "textures": {"skin": texture, "particle": particle}, "elements": self.elements()}
        if display:
            out["display"] = display
        return out

    def bounds(self):
        lo = [min(b.frm[i] for b in self.boxes) for i in range(3)]
        hi = [max(b.to[i] for b in self.boxes) for i in range(3)]
        return lo, hi


def share(models):
    """Puts the sides of several models on one texture sheet, so that together they need one
    picture. Sides that look the same are kept once."""
    first = models[0]
    for m in models[1:]:
        assert (m.frames, m.frametime, m.ppu) == (first.frames, first.frametime, first.ppu), m.name
        moved = {}
        for key, tile in m.lookup.items():
            if key not in first.lookup:
                first.lookup[key] = len(first.tiles)
                first.tiles.append(m.tiles[tile])
            moved[tile] = first.lookup[key]
        for b in m.boxes:
            b.faces = {side: (moved[tile], w, h) for side, (tile, w, h) in b.faces.items()}
    first.places = first.whole = None
    first.pack()
    for m in models[1:]:
        m.tiles, m.lookup, m.places, m.size, m.whole = first.tiles, first.lookup, first.places, first.size, None
    return models


def split(model):
    """The same model as two: the sides that never change, with one picture, and those that do. So only the
    second one's texture has to be there once for every picture."""
    still, moving = (Model(model.name + end, frames, model.frametime, model.ppu) for end, frames in (("", 1), ("_light", model.frames)))
    moving.blend = model.blend
    for key, tile in model.lookup.items():
        pictures = model.tiles[tile]
        half = still if all(p.px == pictures[0].px for p in pictures) else moving
        half.lookup[key] = len(half.tiles)
        half.tiles.append(pictures[:half.frames])
    keys = {tile: key for key, tile in model.lookup.items()}
    for b in model.boxes:
        for half in (still, moving):
            faces = {side: (half.lookup[keys[tile]], w, h) for side, (tile, w, h) in b.faces.items() if keys[tile] in half.lookup}
            if faces:
                half.boxes.append(Box(b.frm, b.to, faces, b.rot, b.shade, b.glow))
    return still, moving


def rotate(p, rot):
    """Turns point `p` the way the game turns a rotated box."""
    if not rot:
        return p
    axis, angle, origin = rot
    a = math.radians(angle)
    c, s = math.cos(a), math.sin(a)
    x, y, z = (p[0] - origin[0], p[1] - origin[1], p[2] - origin[2])
    if axis == "x":
        y, z = y * c - z * s, y * s + z * c
    elif axis == "y":
        x, z = x * c + z * s, -x * s + z * c
    else:
        x, y = x * c - y * s, x * s + y * c
    return (x + origin[0], y + origin[1], z + origin[2])
