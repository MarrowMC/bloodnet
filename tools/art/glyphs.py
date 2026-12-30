"""The analyser's signs: one thin-line picture per kind of block, and one per button.

They are drawn in white on nothing, so the screen can give them any colour. Every sign is a few
strokes in a space of 24 by 24, y pointing down, and is drawn anew for each size, with straight
strokes moved onto whole pixels, so that it stays sharp at every interface scale.
"""
import math

from .paint import Img

COLUMNS = 8
# Pixels across one sign: 8, 12 and 16 interface pixels at interface scales 2, 3 and 4.
SIZES = (16, 24, 32, 36, 48, 64)
STROKE = 1.7


class Pen:
    """Collects how much ink each pixel of one sign gets."""

    def __init__(self, size):
        self.size, self.k = size, size / 24.0
        self.w = max(1, int(round(STROKE * self.k)))
        self.ink = [[0.0] * size for _ in range(size)]

    def snap(self, v):
        """The middle of a stroke, moved so that both its edges fall between pixels."""
        p = v * self.k
        return math.floor(p) + 0.5 if self.w % 2 else float(round(p))

    def cover(self, x0, y0, x1, y1, dist, erase=False):
        """Adds ink wherever `dist`, the distance to the edge in pixels, is below zero."""
        for j in range(max(0, int(y0) - 1), min(self.size, int(y1) + 2)):
            row = self.ink[j]
            for i in range(max(0, int(x0) - 1), min(self.size, int(x1) + 2)):
                a = min(1.0, max(0.0, 0.5 - dist(i + 0.5, j + 0.5)))
                if a > 0.0:
                    row[i] = min(row[i], 1.0 - a) if erase else max(row[i], a)

    def line(self, *pts, erase=False, wide=1.0):
        """A stroke through the points, two numbers each."""
        half = self.w * wide / 2.0
        p = [(pts[i], pts[i + 1]) for i in range(0, len(pts), 2)]
        for (ax, ay), (bx, by) in zip(p, p[1:]):
            x0, y0, x1, y1 = ax * self.k, ay * self.k, bx * self.k, by * self.k
            if ax == bx:
                x0 = x1 = self.snap(ax)
            if ay == by:
                y0 = y1 = self.snap(ay)
            if (ax == bx or ay == by) and wide == 1.0:
                xa, xb, ya, yb = min(x0, x1) - half, max(x0, x1) + half, min(y0, y1) - half, max(y0, y1) + half
                if ax != bx:
                    xa, xb = self.snap(min(ax, bx)) - half, self.snap(max(ax, bx)) + half
                if ay != by:
                    ya, yb = self.snap(min(ay, by)) - half, self.snap(max(ay, by)) + half
                self.cover(xa, ya, xb, yb, _box(xa, ya, xb, yb), erase)
                continue
            dx, dy = x1 - x0, y1 - y0
            n = dx * dx + dy * dy or 1.0

            def dist(x, y, x0=x0, y0=y0, dx=dx, dy=dy, n=n):
                t = min(1.0, max(0.0, ((x - x0) * dx + (y - y0) * dy) / n))
                return math.hypot(x - x0 - t * dx, y - y0 - t * dy) - half

            self.cover(min(x0, x1) - half, min(y0, y1) - half, max(x0, x1) + half, max(y0, y1) + half, dist, erase)

    def box(self, x0, y0, x1, y1, erase=False):
        """The outline of a rectangle."""
        self.line(x0, y0, x1, y0, erase=erase)
        self.line(x0, y1, x1, y1, erase=erase)
        self.line(x0, y0, x0, y1, erase=erase)
        self.line(x1, y0, x1, y1, erase=erase)

    def slab(self, x0, y0, x1, y1, erase=False):
        """A filled rectangle on whole pixels."""
        a, b, c, d = (float(round(v * self.k)) for v in (x0, y0, x1, y1))
        c, d = max(c, a + 1), max(d, b + 1)
        self.cover(a, b, c, d, _box(a, b, c, d), erase)

    def disc(self, x, y, r, erase=False):
        x, y, r = x * self.k, y * self.k, max(r * self.k, 0.9)
        self.cover(x - r, y - r, x + r, y + r, lambda i, j: math.hypot(i - x, j - y) - r, erase)

    def ring(self, x, y, r):
        x, y, r, half = x * self.k, y * self.k, r * self.k, self.w / 2.0
        self.cover(x - r - half, y - r - half, x + r + half, y + r + half,
                   lambda i, j: abs(math.hypot(i - x, j - y) - r) - half)

    def arc(self, x, y, r, a0, a1, steps=14):
        """Part of a circle, in degrees, clockwise from the right."""
        pts = []
        for s in range(steps + 1):
            a = math.radians(a0 + (a1 - a0) * s / steps)
            pts += [x + r * math.cos(a), y + r * math.sin(a) + 1e-6 * s]
        self.line(*pts)

    def fill(self, *pts, erase=False):
        """A filled polygon."""
        p = [(pts[i] * self.k, pts[i + 1] * self.k) for i in range(0, len(pts), 2)]
        edges = list(zip(p, p[1:] + p[:1]))

        def dist(x, y):
            inside, best = False, 1e9
            for (ax, ay), (bx, by) in edges:
                dx, dy = bx - ax, by - ay
                t = min(1.0, max(0.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy or 1.0)))
                best = min(best, math.hypot(x - ax - t * dx, y - ay - t * dy))
                if (ay > y) != (by > y) and x < (bx - ax) * (y - ay) / (by - ay) + ax:
                    inside = not inside
            return -best if inside else best

        xs, ys = [q[0] for q in p], [q[1] for q in p]
        self.cover(min(xs), min(ys), max(xs), max(ys), dist, erase)


def _box(x0, y0, x1, y1):
    cx, cy, hx, hy = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
    return lambda x, y: max(abs(x - cx) - hx, abs(y - cy) - hy)


def bolt(p, x, y, s, erase=False):
    """The energy sign, `s` units tall, centred on x, y."""
    q = [(0.10, -0.5), (-0.30, 0.10), (-0.04, 0.10), (-0.12, 0.5), (0.30, -0.12), (0.03, -0.12)]
    p.fill(*[v for a, b in q for v in (x + a * s, y + b * s)], erase=erase)


def controller(p):
    p.box(3, 3, 21, 21)
    p.slab(8, 8, 16, 16)
    for a, b in ((12, 0), (12, 24), (0, 12), (24, 12)):
        p.line(a, b, a + (12 - a) * 0.22, b + (12 - b) * 0.22)


def drive(p):
    p.box(3, 2, 21, 22)
    for y in (7, 12, 17):
        p.line(7, y, 13, y)
        p.disc(17, y, 1.3)


def io_port(p):
    p.box(8, 5, 16, 19)
    p.line(1, 12, 5, 12)
    p.line(3, 9.5, 5.5, 12, 3, 14.5)
    p.line(18, 12, 23, 12)
    p.line(20.5, 9.5, 23, 12, 20.5, 14.5)


def workbench(p):
    p.line(2, 13, 22, 13)
    p.line(5, 13, 5, 22)
    p.line(19, 13, 19, 22)
    p.box(8, 3, 16, 10)


def crafting_storage(p):
    p.box(4, 4, 20, 20)
    for y in (8.5, 12, 15.5):
        p.line(8, y, 16, y)


def co_processor(p):
    p.box(3, 3, 14, 14)
    p.box(10, 10, 21, 21, erase=True)
    p.box(10, 10, 21, 21)


def readout(p):
    p.box(3, 4, 21, 20)
    p.line(7, 12, 10, 15.5, 17, 8.5)


def provider(p):
    p.box(3, 3, 15, 21)
    p.line(6.5, 8, 11.5, 8)
    p.line(6.5, 12, 11.5, 12)
    p.line(15, 12, 22, 12)
    p.line(19, 8.5, 22.5, 12, 19, 15.5)


def pattern_terminal(p):
    p.box(2, 3, 22, 17)
    p.line(8, 21, 16, 21)
    p.line(8, 13, 16, 7)
    p.line(7, 13.5, 10, 13.5)


def pattern_index(p):
    p.box(2, 3, 22, 17)
    p.line(8, 21, 16, 21)
    for y in (8, 12):
        p.line(6.5, y, 7.5, y)
        p.line(11, y, 17.5, y)


def crafting_terminal(p):
    p.box(2, 3, 22, 17)
    p.line(8, 21, 16, 21)
    p.line(12, 6, 12, 14)
    p.line(8, 10, 16, 10)


def storage_monitor(p):
    p.box(2, 3, 22, 21)
    p.box(8.5, 6.5, 15.5, 12.5)
    p.line(7, 17, 17, 17)


def conversion_monitor(p):
    storage_monitor(p)
    p.line(2, 9.5, 8.5, 9.5)
    p.line(15.5, 9.5, 22, 9.5)


def tunnel(p):
    p.ring(5, 12, 3.6)
    p.ring(19, 12, 3.6)
    p.line(9.5, 12, 14.5, 12)


def access_point(p):
    p.line(7, 21, 17, 21)
    p.line(12, 21, 12, 11)
    p.line(8.5, 11.5, 7, 8, 8.5, 4.5)
    p.line(15.5, 11.5, 17, 8, 15.5, 4.5)
    p.line(4.5, 14, 2, 8, 4.5, 2)
    p.line(19.5, 14, 22, 8, 19.5, 2)


def spatial_pylon(p):
    p.line(4, 3, 4, 20, 21, 20)
    p.line(4, 20, 11, 13)
    p.line(1.5, 3, 6.5, 3)
    p.line(21, 17.5, 21, 22.5)


def spatial_port(p):
    p.line(8, 2, 16, 2)
    p.box(5, 5, 19, 22)
    p.box(9, 12, 15, 18)


def lithography(p):
    """A lamp, its light, and the wafer below it."""
    p.fill(6, 1.5, 18, 1.5, 15.5, 8, 8.5, 8)
    p.line(9, 11.5, 6, 17.5)
    p.line(15, 11.5, 18, 17.5)
    p.line(2, 21, 22, 21)


def etcher(p):
    """A wafer that hangs in a bath."""
    p.line(2, 8, 2, 21, 22, 21)
    p.line(22, 21, 22, 8)
    p.line(12, 1, 12, 6)
    p.disc(12, 11.5, 5.2)


def deposition(p):
    """A bell, and the metal that falls from its top onto the wafer."""
    p.line(4, 17, 4, 7, 8, 3, 16, 3, 20, 7)
    p.line(20, 7, 20, 17)
    for x in (9, 12, 15):
        p.line(x, 8, x, 12 if x != 12 else 14)
    p.line(2, 21, 22, 21)


def mask_writer(p):
    """The sheet, the bridge across it and the head, that has drawn half of the design."""
    p.box(4, 2, 20, 22)
    p.line(1, 12, 23, 12)
    p.slab(9.5, 9, 14.5, 15)
    p.line(8, 6, 16, 6)


def acceptor(p):
    p.line(8, 1, 8, 7)
    p.line(16, 1, 16, 7)
    p.fill(4, 7, 20, 7, 20, 11, 15.5, 16, 8.5, 16, 4, 11)
    p.line(12, 16, 12, 23)


def battery(p, bars):
    p.box(5, 4, 19, 22)
    p.slab(9, 1, 15, 4)
    for i in range(bars):
        p.slab(8, 16.5 - i * 4.5, 16, 19.5 - i * 4.5)


def creative_cell(p):
    p.box(5, 4, 19, 22)
    p.slab(9, 1, 15, 4)
    bolt(p, 12, 13, 13)


def source(p):
    p.ring(12, 12, 9.5)
    bolt(p, 12, 12, 14)


def flame(p):
    p.fill(12, 1, 15, 6, 19, 10, 20, 15, 17.5, 20, 12, 23, 6.5, 20, 4, 15, 5.5, 10, 8, 11, 9, 6)
    p.fill(12, 11, 15, 15, 14.5, 18, 12, 20, 9.5, 18, 9, 15, erase=True)


def pulse(p):
    p.line(1, 13, 6, 13, 9, 5, 14, 20, 17, 13, 23, 13)


def chip(p):
    p.box(6, 6, 18, 18)
    p.slab(10, 10, 14, 14)
    for v in (9, 15):
        p.line(v, 2, v, 6)
        p.line(v, 18, v, 22)
        p.line(2, v, 6, v)
        p.line(18, v, 22, v)


def assembler(p):
    p.box(3, 3, 21, 21)
    p.line(9, 3, 9, 21)
    p.line(15, 3, 15, 21)
    p.line(3, 9, 21, 9)
    p.line(3, 15, 21, 15)


def bridge(p):
    p.ring(8, 12, 6.2)
    p.ring(16, 12, 6.2)


def terminal(p):
    p.box(2, 3, 22, 17)
    p.line(6, 7, 9.5, 10, 6, 13)
    p.line(12, 13, 17, 13)
    p.line(8, 21, 16, 21)


def dashboard(p):
    p.box(2, 3, 22, 21)
    for x, y in ((7, 13), (12, 8), (17, 11)):
        p.slab(x - 1.4, y, x + 1.4, 18)


def importer(p):
    p.line(2, 3, 2, 21)
    p.line(22, 12, 8, 12)
    p.line(13, 6.5, 7.5, 12, 13, 17.5)


def exporter(p):
    p.line(2, 3, 2, 21)
    p.line(7, 12, 21, 12)
    p.line(16, 6.5, 21.5, 12, 16, 17.5)


def toggle(p):
    p.box(2, 7, 22, 17)
    p.slab(13, 9.5, 19.5, 14.5)


def toggle_off(p):
    p.box(2, 7, 22, 17)
    p.slab(4.5, 9.5, 11, 14.5)


def fiber(p):
    p.line(1, 12, 6, 12)
    p.line(18, 12, 23, 12)
    bolt(p, 12, 12, 16)


def stop(p):
    p.line(1, 12, 15, 12)
    p.line(16, 5, 16, 19)


def holder(p):
    p.box(5, 5, 19, 19)
    p.disc(12, 12, 2)


def unknown(p):
    p.box(5, 5, 19, 19)


def health(p):
    p.slab(8.5, 2.5, 15.5, 21.5)
    p.slab(2.5, 8.5, 21.5, 15.5)


def cable(p):
    p.line(2, 12, 22, 12, wide=2.6)
    p.line(6, 7, 6, 17)
    p.line(18, 7, 18, 17)


def channels(p):
    p.line(2, 6, 22, 6)
    p.line(2, 12, 15, 12)
    p.line(2, 18, 22, 18)
    p.line(20, 10, 20, 14)


def traffic(p):
    p.line(2, 8, 20, 8)
    p.line(15.5, 3.5, 20.5, 8, 15.5, 12.5)
    p.line(22, 16, 4, 16)
    p.line(8.5, 11.5, 3.5, 16, 8.5, 20.5)


def storage(p):
    p.box(4, 2, 20, 22)
    p.slab(7, 11, 17, 19)


def distance(p):
    p.disc(4, 19, 2.6)
    p.ring(19, 5, 3)
    p.line(4, 14, 4, 9, 11, 9)
    p.line(11, 9, 11, 19, 19, 19, 19, 11)


def clock(p):
    p.ring(12, 12, 10)
    p.line(12, 6, 12, 12)
    p.line(12, 12, 16.5, 15)


def view_top(p):
    p.fill(12, 3, 22, 9, 12, 15, 2, 9)
    p.line(2, 14, 12, 20, 22, 14)


def view_side(p):
    p.line(2, 21, 22, 21)
    p.box(4, 9, 10, 21)
    p.box(10, 3, 18, 21)


def view_tree(p):
    p.slab(1, 9, 7, 15)
    p.line(7, 12, 12, 12)
    p.line(12, 4, 12, 20)
    for y in (4, 12, 20):
        p.line(12, y, 17, y)
        p.slab(17, y - 2.5, 23, y + 2.5)


def fit(p):
    for x, y, dx, dy in ((3, 3, 6, 6), (21, 3, -6, 6), (3, 21, 6, -6), (21, 21, -6, -6)):
        p.line(x, y, x + dx, y)
        p.line(x, y, x, y + dy)


def plus(p):
    p.line(4, 12, 20, 12)
    p.line(12, 4, 12, 20)


def minus(p):
    p.line(4, 12, 20, 12)


def warning(p):
    p.fill(12, 1.5, 23, 21.5, 1, 21.5)
    p.line(12, 8.5, 12, 14, erase=True)
    p.disc(12, 17.8, 1.2, erase=True)


def failure(p):
    p.disc(12, 12, 11)
    p.line(8, 8, 16, 16, erase=True)
    p.line(16, 8, 8, 16, erase=True)


def pin(p):
    p.ring(12, 9, 6.5)
    p.disc(12, 9, 2.4)
    p.line(7.5, 14, 12, 22, 16.5, 14)


def close(p):
    p.line(5, 5, 19, 19)
    p.line(19, 5, 5, 19)


def root(p):
    p.line(12, 1.5, 22.5, 12, 12, 22.5, 1.5, 12, 12, 1.5)
    p.disc(12, 12, 3)


def note(p):
    p.ring(12, 12, 10)
    p.line(12, 11, 12, 17)
    p.disc(12, 7.2, 1.3)


def check(p):
    p.line(3, 13, 9, 19, 21, 5)


def removed(p):
    for a, b in ((3, 9), (15, 21)):
        p.line(a, 3, b, 3)
        p.line(a, 21, b, 21)
        p.line(3, a, 3, b)
        p.line(21, a, 21, b)


# The name the code uses for each sign, in the order they lie on the sheet.
def sort_amount(p):
    p.line(3, 5, 21, 5)
    p.line(3, 12, 15, 12)
    p.line(3, 19, 9, 19)


def sort_name(p):
    p.line(1.5, 20, 6, 5, 10.5, 20)
    p.line(3, 15, 9, 15)
    p.line(14, 5, 22, 5, 14, 20, 22, 20)


def sort_mod(p):
    p.ring(12, 12, 3.6)
    p.line(15.6, 8, 15.6, 13.5)
    p.arc(18.4, 13.5, 2.8, 180, 0, 6)
    p.arc(12, 12, 9.4, -350, -45, 24)


def arrow_down(p):
    p.line(12, 3, 12, 21)
    p.line(5.5, 14.5, 12, 21, 18.5, 14.5)


def arrow_up(p):
    p.line(12, 3, 12, 21)
    p.line(5.5, 9.5, 12, 3, 18.5, 9.5)


def chest(p):
    p.box(3, 5, 21, 20)
    p.line(3, 11, 21, 11)
    p.slab(10, 9.5, 14, 14.5)


def craft_grid(p):
    p.box(3, 3, 21, 21)
    for v in (9, 15):
        p.line(v, 3, v, 21)
        p.line(3, v, 21, v)


def chest_or_grid(p):
    p.box(2, 11, 14, 22)
    p.line(2, 15, 14, 15)
    p.line(18, 2, 18, 12)
    p.line(13, 7, 23, 7)


def cube(p):
    p.line(12, 2, 21, 7, 21, 17, 12, 22, 3, 17, 3, 7, 12, 2)
    p.line(3, 7, 12, 12, 21, 7)
    p.line(12, 12, 12, 22)


def drop(p, x=12.0, y=12.0, s=1.0):
    """A drop of a fluid, with its middle at x, y."""
    low = y + 3 * s
    p.arc(x, low, 6.6 * s, -28, 208, 18)
    for side in (-1, 1):
        p.line(x + side * 5.8 * s, low - 3.1 * s, x, y - 10 * s)


def cube_or_drop(p):
    p.line(8, 2, 14.5, 5.5, 14.5, 13, 8, 16.5, 1.5, 13, 1.5, 5.5, 8, 2)
    p.line(1.5, 5.5, 8, 9, 14.5, 5.5)
    p.line(8, 9, 8, 16.5)
    p.fill(17.5, 9.5, 22.5, 17.5, 21, 21.5, 17.5, 23, 14, 21.5, 12.5, 17.5, erase=True)
    drop(p, 17.5, 16.5, 0.62)


def height(p):
    p.line(4, 2, 20, 2)
    p.line(4, 22, 20, 22)
    p.line(12, 6, 12, 18)
    p.line(8, 9.5, 12, 5.5, 16, 9.5)
    p.line(8, 14.5, 12, 18.5, 16, 14.5)


def hammer(p):
    p.line(3, 21, 13, 11, wide=1.5)
    p.fill(8, 7, 13, 2, 22, 11, 17, 16)


def eye(p):
    p.arc(12, 20, 13, -140, -40, 18)
    p.arc(12, 4, 13, 40, 140, 18)
    p.disc(12, 12, 3.4)


def gear(p):
    for n in range(8):
        a = math.radians(45 * n)
        p.line(12 + 6.5 * math.cos(a), 12 + 6.5 * math.sin(a), 12 + 10.2 * math.cos(a), 12 + 10.2 * math.sin(a) + 1e-6, wide=1.9)
    p.disc(12, 12, 7.6)
    p.disc(12, 12, 3.4, erase=True)


GLYPHS = [
    ("HEART", controller), ("DRIVE", drive), ("ACCEPTOR", acceptor), ("CELL1", lambda p: battery(p, 1)),
    ("CELL2", lambda p: battery(p, 2)), ("CELL3", lambda p: battery(p, 3)), ("CREATIVE_CELL", creative_cell), ("SOURCE", source),
    ("BURNER", flame), ("PACEMAKER", pulse), ("CORTEX", chip), ("WORKCELL", assembler),
    ("SHUNT", bridge), ("CONSOLE", terminal), ("MONITOR", dashboard), ("INTAKE", importer),
    ("OUTLET", exporter), ("TOGGLE", toggle), ("TOGGLE_OFF", toggle_off), ("FIBER", fiber),
    ("ANCHOR", stop), ("HUB", holder), ("UNKNOWN", unknown), ("CABLE", cable), ("HEALTH", health),
    ("CHANNELS", channels),
    ("ENERGY", lambda p: bolt(p, 12, 12, 23)), ("TRAFFIC", traffic), ("STORAGE", storage), ("DISTANCE", distance),
    ("CLOCK", clock), ("TOP", view_top), ("SIDE", view_side), ("TREE", view_tree),
    ("FIT", fit), ("PLUS", plus), ("MINUS", minus), ("WARNING", warning),
    ("FAILURE", failure), ("PIN", pin), ("CLOSE", close), ("ROOT", root),
    ("NOTE", note), ("CHECK", check), ("REMOVED", removed),
    ("IO_PORT", io_port), ("WORKBENCH", workbench), ("CRAFT_STORAGE", crafting_storage),
    ("CO_PROCESSOR", co_processor), ("READOUT", readout), ("PROVIDER", provider),
    ("PATTERN_DESK", pattern_terminal), ("PATTERN_INDEX", pattern_index), ("CRAFT_DESK", crafting_terminal),
    ("TUNNEL", tunnel),
    ("SORT_AMOUNT", sort_amount), ("SORT_NAME", sort_name), ("SORT_MOD", sort_mod),
    ("ARROW_DOWN", arrow_down), ("ARROW_UP", arrow_up), ("CHEST", chest), ("CRAFT_GRID", craft_grid),
    ("CHEST_OR_GRID", chest_or_grid), ("CUBE", cube), ("DROP", drop), ("CUBE_OR_DROP", cube_or_drop),
    ("HEIGHT", height), ("HAMMER", hammer), ("EYE", eye),
    ("DIAL", storage_monitor), ("TILL", conversion_monitor),
    ("ACCESS_POINT", access_point), ("SPATIAL_PYLON", spatial_pylon), ("SPATIAL_PORT", spatial_port),
    ("GEAR", gear), ("LITHO", lithography), ("ETCHER", etcher), ("DEPOSITION", deposition),
    ("MASK_WRITER", mask_writer),
]


def sheet(size):
    """All signs at one size, `COLUMNS` to a row."""
    rows = (len(GLYPHS) + COLUMNS - 1) // COLUMNS
    img = Img(size * COLUMNS, size * rows)
    for n, (_, draw) in enumerate(GLYPHS):
        p = Pen(size)
        draw(p)
        for j in range(size):
            for i in range(size):
                a = p.ink[j][i]
                if a > 0.0:
                    img.put(n % COLUMNS * size + i, n // COLUMNS * size + j, (255, 255, 255, int(round(a * 255))))
    return img


def glyphs_blood():
    """The number of each sign, for the code that draws them."""
    lines = ["namespace bloodnet", "",
             "// Generated by tools/gen_assets.py from tools/art/glyphs.py. Do not edit by hand.", "",
             "/// Signs in one row of a sheet.", f"pub const GLYPH_COLUMNS: u64 = {COLUMNS}u64",
             "/// Pixels across one sign, one sheet for each.",
             "pub fn glyph_sizes() -> Vec<u64> {",
             "    [" + ", ".join(f"{s}u64" for s in SIZES) + "]", "}", ""]
    lines += [f"pub const GLYPH_{name}: u64 = {n}u64" for n, (name, _) in enumerate(GLYPHS)]
    return "\n".join(lines) + "\n"
