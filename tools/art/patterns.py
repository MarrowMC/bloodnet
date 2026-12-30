"""Icons for patterns: a metal card with a cut corner and a dark window that says what the
pattern is for. A blank one shows an empty grid, a crafting pattern the grid with squares lit, a
stonecutting pattern a block cut in two, a smithing pattern a hammer, a processing pattern an arrow from one to another.
"""
from . import paint as P

KEYS = dict(zip("i12345abcde", [P.INK] + P.K[1:] + P.RED[:5]))

WINDOWS = {
    "blank": ["1i1i1i1", "i1i1i1i", "1i1i1i1", "i1i1i1i", "1i1i1i1", "i1i1i1i", "1i1i1i1"],
    "crafting": ["iiiiiii", "ididibi", "iiiiiii", "ibididi", "iiiiiii", "ibidibi", "iiiiiii"],
    "stonecutting": ["i44444i", "i33333i", "i22222i", "edededi", "i44444i", "i22222i", "iiiiiii"],
    "smithing": ["i4444ii", "i3333ii", "iii3iii", "iii2iii", "iiiiiii", "edddddi", "iedddii"],
    "processing": ["iiiiiii", "44iidii", "33iiidi", "33ddddd", "22iiidi", "iiiidii", "iiiiiii"],
}


def card(window):
    rows = ["", "  44444444", "  433333332", "  4322222332", "  43222222232"]
    rows += [f"  43{w}32" for w in window]
    rows += ["  43222222232", "  43333333332", "  22b2b2b2b22"]
    rows = (rows + [""] * 16)[:16]
    return [[KEYS.get(ch) for ch in row.ljust(16)[:16]] for row in rows]


def _painter(name):
    return lambda: card(WINDOWS[name])


# path, display name, painter
ITEMS = [
    ("blank_pattern", "Blank Pattern", _painter("blank")),
    ("crafting_pattern", "Crafting Pattern", _painter("crafting")),
    ("stonecutting_pattern", "Stonecutting Pattern", _painter("stonecutting")),
    ("smithing_pattern", "Smithing Pattern", _painter("smithing")),
    ("processing_pattern", "Processing Pattern", _painter("processing")),
]
