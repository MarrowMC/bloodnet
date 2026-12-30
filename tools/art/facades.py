"""Facades: plates in front of a cable that look like any full block.

The game draws them as part of the carapace, the block a cable with facades is in the world. Its
model has a plate on every covered side in a texture that cannot be seen, and the mod tells the
game which block's texture to put there instead, by the plate's tint number (see `Live.clad`).
Every plate is there three times: whole, and with a hole for a wide or a slim part. Only one of
them gets a texture.
"""
from . import paint as P
from .parts import FACES

THICK = 2
# The hole in the plate, from the middle to each side; None is a whole plate. The order is that
# of the tint numbers: six of each.
HOLES = (None, 6, 5)
# How far the edges of a plate stand back, so that they never flicker against the next plate.
BACK = 0.02


def _place(face, lo, hi):
    """The box from `lo` to `hi`, given for the north face, on another face."""
    def at(p):
        x, y, d = p
        return {"north": (x, y, d), "south": (x, y, 16 - d), "west": (d, y, x), "east": (16 - d, y, x),
                "down": (x, d, y), "up": (x, 16 - d, y)}[face]
    a, b = at(lo), at(hi)
    return [min(p, q) for p, q in zip(a, b)], [max(p, q) for p, q in zip(a, b)]


def _plate(face, tint, x0, y0, x1, y1):
    """A piece of a plate. Its front lies in the block's side and goes when a block covers that."""
    skin = {"texture": "#skin", "tintindex": tint}
    lo, hi = _place(face, (x0, y0, 0), (x1, y1, THICK))
    front = {"from": lo, "to": hi, "faces": {face: {**skin, "cullface": face}}}
    # The outer edges stand back a little; those round a hole do not.
    x0, y0 = max(x0, BACK), max(y0, BACK)
    x1, y1 = min(x1, 16 - BACK), min(y1, 16 - BACK)
    lo, hi = _place(face, (x0, y0, 0), (x1, y1, THICK))
    return [front, {"from": lo, "to": hi, "faces": {side: skin for side in FACES if side != face}}]


def plates(face, tint, hole):
    """The boxes of a facade on `face`, whole or round a hole."""
    if hole is None:
        return _plate(face, tint, 0, 0, 16, 16)
    a, b = 8 - hole, 8 + hole
    return (_plate(face, tint, 0, 0, 16, a) + _plate(face, tint, 0, b, 16, 16)
            + _plate(face, tint, 0, a, a, b) + _plate(face, tint, b, a, 16, b))


def side_model(ns, face):
    """The model of the plates on one side of the carapace."""
    return {"parent": "minecraft:block/block",
            "textures": {"skin": f"{ns}:block/unseen", "particle": f"{ns}:block/vein"},
            "elements": [e for i, hole in enumerate(HOLES)
                         for e in plates(face, i * len(FACES) + FACES.index(face), hole)]}


def blank():
    """The picture of a facade without a block to look like: a plain plate in a thin frame."""
    img = [[P.K[1] if 0 < x < 15 and 0 < y < 15 else P.K[3] for x in range(16)] for y in range(16)]
    for i in range(4, 12):
        for x, y in ((i, 4), (i, 11), (4, i), (11, i)):
            img[y][x] = P.K[0]
    return img


def item_model(ns):
    """The facade in the hand: one plate. It is a blank one without a block to look like, or when
    the mod that has the block is not there."""
    lo, hi = [0, 0, 7], [16, 16, 7 + THICK]
    hand = {"rotation": [0, 200, 0], "translation": [0, 3, 2], "scale": [0.45, 0.45, 0.45]}
    return {"parent": "minecraft:block/block",
            "textures": {"skin": f"{ns}:block/facade_blank", "particle": f"{ns}:block/facade_blank"},
            "elements": [{"from": lo, "to": hi, "faces": {side: {"texture": "#skin", "tintindex": 0} for side in FACES}}],
            "display": {"gui": {"rotation": [15, 215, 0], "scale": [0.75, 0.75, 0.75]},
                        "fixed": {"rotation": [0, 180, 0], "scale": [1, 1, 1]},
                        "firstperson_righthand": hand, "firstperson_lefthand": hand}}


def item(ns):
    """The game's description of the item: which plate takes the look of the block in its data."""
    return {"model": {"type": "marrow:retextured", "model": f"{ns}:item/facade", "tint_slots": {"side": 0}}}


def recipe(ns):
    """Any full block between four Cable Anchors. The mod works the result out; the recipe book
    shows it for one block."""
    data = {"minecraft:custom_data": {"marrow:materials": {"side": "minecraft:stone"}},
            "minecraft:item_name": {"translate": f"item.{ns}.facade.of", "with": [{"translate": "block.minecraft.stone"}]}}
    return {"type": "marrow:custom_crafting", "id": f"{ns}:facade", "category": "misc",
            "pattern": [" A ", "ABA", " A "], "key": {"A": f"{ns}:anchor", "B": "minecraft:stone"},
            "result": {"id": f"{ns}:facade", "count": 4, "components": data}}
