"""Icons for the storage items: cells, the parts they are made of, and the cards that go in them
and in buses.

A cell is a cartridge that slides into a Drive: a metal shell with a window, a row of five lamps
that tells its size (one lit for 1k, five for 256k) and a row of contacts. Items show as red
goods on shelves behind the window, fluid as a red level with a ripple on it. A Cell Component
is the same lamps on a bare chip, and the housing is the same shell with nothing in it.
"""
from . import paint as P

KEYS = dict(zip("i12345abcders", [P.INK] + P.K[1:] + P.RED[:5] + P.ROSE[:2]))
SIZES = ("1k", "4k", "16k", "64k", "256k")


def icon(rows):
    """A 16 by 16 picture from text."""
    rows = list(rows) + [""] * (16 - len(rows))
    return [[KEYS.get(ch) for ch in row.ljust(16)[:16]] for row in rows]


def _lamps(tier):
    """Five lamps with the first `tier` + 1 lit."""
    return "3" + "".join(("d" if k <= tier else "1") + "3" for k in range(5))


GOODS = ["iiiiiii", "iddiddi", "ibbibbi", "iiiiiii", "iddiddi", "ibbibbi", "iiiiiii"]
LIQUID = ["iiiiiii", "iiiiiii", "iddiiid", "dccdddc", "ccccccc", "bccbccb", "bbbbbbb"]
EMPTY = ["1111111", "1     1", "1     1", "1     1", "1     1", "1     1", "1111111"]
EYE = ["iiiiiii", "iissrii", "isdddsi", "sdieidr", "isdddsi", "iirsrii", "iiiiiii"]


def _shell(window, lamps):
    rows = ["", "  44444444444", "  43333333332"]
    rows += [f"  43{w}32" for w in window]
    rows += ["  43333333332", f"  4{lamps[1:-1]}2" if lamps else "  43333333332", "  42222222222", "   5 5 5 5 5", ""]
    return rows


def cell(tier, fluid):
    return lambda: icon(_shell(LIQUID if fluid else GOODS, _lamps(tier)))


def housing():
    return icon(_shell(EMPTY, None))


def view_cell():
    return icon(_shell(EYE, None))


def component(tier):
    """A chip with one lit core for every step in size."""
    cores = [(7, 7), (4, 4), (10, 10), (10, 4), (4, 10)][:tier + 1]

    def paint():
        rows = ["", "    5 5 5 5 5", "  33333333333", "  32222222223", " 5321111111235", "  32111111123",
                " 5321111111235", "  32111111123", " 5321111111235", "  32111111123", " 5321111111235",
                "  32222222223", "  33333333333", "    5 5 5 5 5", ""]
        img = icon(rows)
        for x, y in cores:
            for dy in range(2):
                for dx in range(2):
                    img[y + dy][x + dx] = P.RED[3 if dx + dy < 2 else 2]
            img[y][x] = P.RED[4]
        return img
    return paint


# A card is written down as its left half, and the right half is the same in a mirror, so nothing on
# it can sit off the middle. An upgrade card is a sheet of dark glass in a thick metal frame, with
# three gold contacts let into the frame above and three below. Its sign is in the very middle.
CARD = ["", "..aaggag", ".abbbbbb"] + [".abooooo"] * 10 + [".abbbbbb", "..aaggag", ""]
CARD_SIGN = (4, 4)
# The Memory Card is a tool and not an upgrade: tall and narrow, with two silver contacts on top and
# two lamps at its foot. One sheet lies on a copy of itself.
MEMORY = ["", "....assa", "...abssb", "...abbbb"] + ["...aoooo"] * 8 + ["...abbbb", "...abllb", "....aaaa", ""]
MEMORY_SIGN = (5, 5)
COPY = ["pppp..", "p..p..", "p.rrrr", "pprrrr", "..rrrr", "..rrrr"]
# What the letters of a card stand for: a colour for its top, and one for its foot that it fades to.
INKS = {
    "a": (P.K[4], P.K[3]), "b": (P.K[3], P.K[2]),  # the edge of the frame, and the frame
    "o": (P.INK, P.mix(P.K[0], P.RED[0], 0.6)),  # glass, a little warm at the bottom
    "g": (P.mix(P.VOLT[2], P.VOLT[3], 0.3), P.VOLT[2]),  # gold
    "s": (P.mix(P.K[5], P.VOLT[3], 0.6), P.mix(P.K[5], P.VOLT[3], 0.35)),  # silver
    "l": (P.RED[3], P.RED[2]),  # a lamp
    "r": (P.mix(P.RED[3], P.RED[4], 0.55), P.mix(P.RED[3], P.RED[2], 0.75)), "h": (P.RED[4], P.RED[4]),
    "p": (P.VOLT[3], P.VOLT[2]),  # a sign: red, white-hot and pale
}
# The sign of an upgrade card, 8 by 8. Each has its middle, and its weight, in the middle.
SIGNS = {
    # Fast forward.
    "card_acceleration": ["rr..rr..", "rrr.rrr.", ".rrr.rrr", "..rr..rr", "..rr..rr", ".rrr.rrr", "rrr.rrr.", "rr..rr.."],
    # More slots: a plus between four of them.
    "card_capacity": ["rr.pp.rr", "rr.pp.rr", "...pp...", "pppppppp", "pppppppp", "...pp...", "rr.pp.rr", "rr.pp.rr"],
    # A redstone torch.
    "card_redstone": ["..rrrr..", ".rrhhrr.", ".rrhhrr.", "..rrrr..", "...pp...", "...pp...", "...pp...", "...pp..."],
    # A crafting grid, and the one thing that was missing in it.
    "card_crafting": ["pp.pp.pp", "pp.pp.pp", "........", "pp.rr.pp", "pp.rr.pp", "........", "pp.pp.pp", "pp.pp.pp"],
    # A bolt.
    "card_energy": ["....ppp.", "...ppp..", "..ppp...", ".pppppp.", ".pppppp.", "...ppp..", "..ppp...", ".ppp...."],
    # Nearly the same: two waves, one above the other.
    "card_fuzzy": [".pp.....", "ppppp..p", "p..ppppp", ".....pp.", ".pp.....", "ppppp..p", "p..ppppp", ".....pp."],
    # A disc, and its two halves are opposites.
    "card_inverter": ["..pppp..", ".ppprrp.", "pppprrrp", "pppprrrp", "pppprrrp", "pppprrrp", ".ppprrp.", "..pppp.."],
    # One line that feeds three equal shares.
    "card_equal": ["...pp...", "...pp...", "pppppppp", "........", "rr.rr.rr", "rr.rr.rr", "rr.rr.rr", "rr.rr.rr"],
    # A bin, for what does not fit.
    "card_overflow": ["..rrrr..", "rrrrrrrr", "........", ".pppppp.", ".p.pp.p.", ".p.pp.p.", ".p.pp.p.", ".pppppp."],
}


def _card(half, sign, at):
    """A card from its left half, with a sign whose first pixel is at `at`."""
    def paint():
        rows = [list(row.ljust(8, ".") + row.ljust(8, ".")[::-1]) for row in half]
        for j, row in enumerate(sign):
            for i, ch in enumerate(row):
                if ch != ".":
                    rows[at[1] + j][at[0] + i] = ch
        return [[P.mix(*INKS[ch], (y - 1) / 13) if ch != "." else None for ch in row] for y, row in enumerate(rows)]
    return paint


def card(name):
    return _card(CARD, SIGNS[name], CARD_SIGN)


memory_card = _card(MEMORY, COPY, MEMORY_SIGN)


# path, display name, painter
ITEMS = ([("cell_housing", "Cell Housing", housing)]
         + [(f"cell_component_{s}", f"{s} Cell Component", component(t)) for t, s in enumerate(SIZES)]
         + [(f"item_cell_{s}", f"{s} Item Cell", cell(t, False)) for t, s in enumerate(SIZES)]
         + [(f"fluid_cell_{s}", f"{s} Fluid Cell", cell(t, True)) for t, s in enumerate(SIZES)]
         + [("view_cell", "View Cell", view_cell),
            ("card_inverter", "Inverter Card", card("card_inverter")),
            ("card_equal", "Equal Distribution Card", card("card_equal")),
            ("card_overflow", "Overflow Destruction Card", card("card_overflow")),
            ("card_fuzzy", "Fuzzy Card", card("card_fuzzy")),
            ("card_acceleration", "Acceleration Card", card("card_acceleration")),
            ("card_capacity", "Capacity Card", card("card_capacity")),
            ("card_redstone", "Redstone Card", card("card_redstone")),
            ("card_crafting", "Crafting Card", card("card_crafting")),
            ("card_energy", "Energy Card", card("card_energy"))])
