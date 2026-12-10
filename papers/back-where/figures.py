"""Editable SVG masters. Regenerate or verify the printed marks against exact wheel traces."""

from argparse import ArgumentParser
from fractions import Fraction as Q
from math import cos, hypot, pi, sin
from pathlib import Path
import sys
from xml.etree import ElementTree as ET

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from experiments.closed_diagrams import AT_EIGHT, AT_TWO, FIRST, closing, decoder_rows
from experiments.reciprocal_returns import excursion, listen
from experiments.request_wheel import Executor, HomeCompletion, Stage, home_request, request

INK, GREEN, RUST = "#192f2b", "#216457", "#ab4627"
PALE, PEACH, LIGHT, GRAY = "#e4efea", "#f7e6d8", "#adbfba", "#4b605a"
WHITE = "#ffffff"


def num(v):
    return f"{v:.3f}".rstrip("0").rstrip(".") if isinstance(v, float) else str(v)


class Figure:
    def __init__(self, title, height):
        self.root = ET.Element(
            "svg",
            xmlns="http://www.w3.org/2000/svg",
            width="516",
            height=str(height),
            viewBox=f"0 0 516 {height}",
            role="img",
        )
        ET.SubElement(self.root, "title").text = title

    def add(self, tag, **attrs):
        return ET.SubElement(self.root, tag, {k.replace("_", "-"): num(v) for k, v in attrs.items()})

    def rect(self, x, y, w, h, fill=PALE):
        self.add("rect", x=x, y=y, width=w, height=h, fill=fill)

    def line(self, p, q, color=GREEN, width=1.4):
        self.add("line", x1=p[0], y1=p[1], x2=q[0], y2=q[1], stroke=color, stroke_width=width)

    def dot(self, p, r=3, fill=GREEN, stroke="none", stroke_width=1.6, **labels):
        self.add(
            "ellipse", cx=p[0], cy=p[1], rx=r, ry=r, fill=fill, stroke=stroke,
            stroke_width=stroke_width, **labels,
        )

    def poly(self, points, fill, stroke="none", width=1):
        self.add(
            "polygon",
            points=" ".join(f"{num(x)},{num(y)}" for x, y in points),
            fill=fill,
            stroke=stroke,
            stroke_width=width,
        )

    def path(self, path, color=GREEN, width=2):
        self.add("path", d=path, fill="none", stroke=color, stroke_width=width)

    def text(self, x, y, msg, size=11, color=INK, align="middle", bold=False):
        t = self.add(
            "text",
            x=x,
            y=y,
            font_family="'Latin Modern Sans', sans-serif",
            font_size=size,
            fill=color,
            text_anchor=align,
            font_weight="bold" if bold else "normal",
        )
        t.text = str(msg)
        return t

    def arrow(self, p, q, color=GREEN, width=1.8, head=6):
        self.line(p, q, color, width)
        dx, dy = q[0] - p[0], q[1] - p[1]
        n = hypot(dx, dy)
        dx, dy = dx / n, dy / n
        base = (q[0] - head * dx, q[1] - head * dy)
        self.poly(
            [
                q,
                (base[0] - 0.46 * head * dy, base[1] + 0.46 * head * dx),
                (base[0] + 0.46 * head * dy, base[1] - 0.46 * head * dx),
            ],
            color,
        )

    def bytes(self):
        # Python 3.9+ keeps the assets readable in a vector editor or text editor.
        ET.indent(self.root)
        return ET.tostring(self.root, encoding="utf-8", xml_declaration=True) + b"\n"


def interp(p, q, a):
    return tuple(x + a * (y - x) for x, y in zip(p, q))


def rim_arrow(f, p, q, color=GREEN, width=2, head=6):
    f.line(p, q, color, width)
    f.arrow(interp(p, q, 0.55), interp(p, q, 0.64), color, width, head)


def rim_point(x, y, r, phase):
    a = 2 * pi * phase
    return x + r * sin(a), y - r * cos(a)


def excursions():
    f = Figure("Two private excursions deliver the same return tick", 189)
    f.rect(0, 0, 320, 189)
    f.rect(328, 0, 188, 189, PEACH)
    f.text(14, 21, "WALKER'S REVEAL", 10, GREEN, "start", True)
    f.text(342, 21, "LISTENER'S RECORD", 10, RUST, "start", True)
    for h, y in [(1, 64), (2, 137)]:
        history, _ = excursion(h)
        turn = int(history[0][0].position)
        assert listen(history) == (("tick",),)
        x, far = 38, 38 + 110 * turn
        f.line((x, y), (258, y), LIGHT)
        for i in range(3):
            pt = x + 110 * i, y
            f.dot(pt, 3, GRAY if i <= turn else LIGHT)
            f.text(pt[0], y + 31, i, 11, GRAY)
        f.path(f"M {x} {y - 3} Q {(x + far) / 2} {y - 35} {far} {y - 3}", GREEN)
        f.path(f"M {far} {y + 3} Q {(x + far) / 2} {y + 36} {x} {y + 3}", RUST)
        f.arrow(((x + far) / 2 - 6, y - 19), ((x + far) / 2 + 3, y - 19), GREEN, 1.5, 6)
        f.arrow(((x + far) / 2 + 6, y + 19), ((x + far) / 2 - 3, y + 19), RUST, 1.5, 6)
        f.line((343, y), (362, y), LIGHT)
    f.line((362, 64), (362, 137), GRAY)
    f.arrow((362, 100), (389, 100), RUST)
    f.text(422, 106, "tick", 21, RUST, bold=True)
    return f


def latch():
    f = Figure("The visit latch travels with the walker", 86)
    f.text(0, 16, "ROUTE", 10, GREEN, "start", True)
    for h, y in [(1, 42), (2, 72)]:
        history, _ = excursion(h)
        value = int(history[0][0].visited_two)
        f.text(0, y, f"Route via {h}", 12, INK, "start")
        for x, v in [(112, 0), (242, value), (374, int(listen(history, "flag")[0][1]))]:
            f.rect(x - 11, y - 14, 22, 19, PEACH if v else PALE)
            f.text(x, y, v, 12, RUST if v else GREEN, bold=True)
        f.arrow((129, y - 5), (218, y - 5), GRAY, 1, 5)
        f.arrow((260, y - 5), (350, y - 5), GRAY, 1, 5)
        f.text(397, y, "tick + latch", 11, GRAY, "start")
    for x, label in [(112, "at home"), (242, "at the turn"), (374, "back home")]:
        f.text(x, 16, label, 10, GRAY)
    return f


def wheel():
    f = Figure("The fourth harmonic request, seen in the executor", 201)
    machine = Executor()
    for u in [1, Q(1, 2), Q(1, 3)]:
        list(request(machine, u))
    machine.accept(Q(1, 4))
    start = machine.inspect()
    while machine.inspect().stage != Stage.TICK_DUE:
        machine.step()
    assert machine.step() == "tick"
    at_tick = machine.inspect()
    while machine.inspect().stage != Stage.IDLE:
        machine.step()
    for x, title, st in zip(
        [84, 258, 432],
        ["Credit accepted", "Tick delivered", "Acknowledged"],
        [start, at_tick, machine.inspect()],
    ):
        f.rect(x - 82, 0, 164, 201, PEACH if title == "Tick delivered" else PALE)
        f.text(x, 22, title, 13, INK, bold=True)
        cy, r = 88, 35
        f.dot((x, cy), r, WHITE, GREEN)
        for i in range(12):
            f.line(rim_point(x, cy, r - 4, i / 12), rim_point(x, cy, r, i / 12), GRAY, 0.8)
        f.text(x, cy - r - 6, "0", 10, GRAY)
        f.text(x, cy + r + 16, "1/2", 10, GRAY)
        f.arrow((x, cy), rim_point(x, cy, r - 5, float(st.phase)), RUST, 2.2, 6)
        f.dot((x, cy), 2.8, RUST)
        f.text(x, 164, f"phase  {st.phase}", 13, INK)
        f.text(x, 185, f"credit owed  {st.pending}", 12, RUST, bold=True)
    return f


def closure():
    f = Figure("One closing credit crosses home and restores the starting phase", 140)
    f.rect(0, 0, 516, 140, PALE)
    f.text(14, 23, "A PRIVATE REVEAL", 10, GREEN, "start", True)
    x = lambda v: 34 + 392 * v
    start = Q(1, 12)
    batch = Q(1, 2) + Q(1, 3)
    close = closing(batch)
    m = Executor(start)
    assert list(request(m, batch)) == ["complete"]
    assert list(request(m, close)) == ["tick", "complete"] and m.inspect().phase == start
    y = 87
    for i in range(14):
        q = i / 12
        f.line((x(q), y - 4), (x(q), y + 5), LIGHT if i % 12 else INK)
    f.line((x(0), y), (x(13 / 12), y), GRAY, 1)
    for lo, hi, col in [
        (float(start), float(start + batch), GREEN),
        (float(start + batch), float(start + batch + close), RUST),
    ]:
        f.arrow((x(lo), y - 10), (x(hi), y - 10), col, 3, 7)
        f.dot((x(lo), y - 10), 3, col)
    f.dot((x(13 / 12), y - 10), 3, RUST)
    f.text(x(0.5), 61, f"submitted {batch}", 12, GREEN, bold=True)
    f.text(x(1), 49, f"close {close}", 12, RUST, bold=True)
    for q, str_, dy in [
        (0, "0", 18),
        (1 / 12, "1/12", 36),
        (11 / 12, "11/12", 36),
        (1, "1", 18),
        (13 / 12, "13/12", 36),
    ]:
        f.text(x(q), y + dy, str_, 11, INK)
    return f


def tiles():
    f = Figure("Square address display and the same tiles with equilateral edges", 226)
    for x, txt in [(122, "Square addresses"), (390, "Equilateral tiles")]:
        f.text(x, 18, txt, 13, INK, bold=True)
    f.line((258, 32), (258, 216), LIGHT, 1)
    for pane in [0, 1]:

        def point(i, j):
            return (
                (78 + 49 * i, 155 - 49 * j) if pane == 0 else (369 + 43 * (i - j / 2), 154 - 37.24 * j)
            )

        for i in range(-1, 2):
            for j in range(-1, 2):
                p, u, v, d = point(i, j), point(i + 1, j), point(i, j + 1), point(i + 1, j + 1)
                for vs, fill in [([p, u, d], PALE), ([p, v, d], PEACH)]:
                    f.poly(vs, fill if (i, j) == (0, 0) else WHITE, LIGHT, 0.7)
        p, u, v, d = point(0, 0), point(1, 0), point(0, 1), point(1, 1)
        for a, b, col in [(p, u, GREEN), (u, d, GREEN), (p, v, RUST), (v, d, RUST), (d, p, GRAY)]:
            rim_arrow(f, a, b, col, 1.8)
        for a in (p, u, v, d):
            f.dot(a, 2.4, INK)
        if pane == 0:
            for a, label, dx, dy in [
                (p, "x", -9, 15),
                (u, "x+u", 13, 15),
                (v, "x+v", -14, -7),
                (d, "x+u+v", 18, -7),
            ]:
                f.text(a[0] + dx, a[1] + dy, label, 10, INK, bold=True)
        else:
            f.text(p[0] + 20, p[1] + 16, "u", 12, GREEN, bold=True)
            f.text(p[0] - 25, p[1] - 12, "v", 12, RUST, bold=True)
            wx, wy = interp(d, p, 0.44)
            f.text(wx - 10, wy + 5, "w", 11, GRAY, bold=True)
    return f


def spokes():
    f = Figure("Match three pairs of spokes, including both ends of the last pair", 228)
    for x, txt in [(126, "Three loose pieces"), (389, "After the last join")]:
        f.text(x, 17, txt, 13, INK, bold=True)
    for pane, cx in [(0, 126), (1, 389)]:
        cy, r = 131, 64
        outer = [rim_point(cx, cy, r, i / 3) for i in range(3)]
        for i, k in enumerate(FIRST):
            p, q = outer[i], outer[(i + 1) % 3]
            mid = interp(p, q, 0.5)
            dx, dy = ((mid[0] - cx) * 0.73, (mid[1] - cy) * 0.73) if pane == 0 else (0, 0)
            shift = lambda z: (z[0] + dx, z[1] + dy)
            a, b, inner = shift(p), shift(q), shift((cx, cy))
            f.poly([a, b, inner], [PALE, PEACH, "#edf0eb"][i], GREEN, 1.15)
            rim_arrow(f, a, b, INK, 1.8)
            mx, my = interp(a, b, 0.5)
            vx, vy = mid[0] - cx, mid[1] - cy
            n = hypot(vx, vy)
            f.text(mx + vx / n * 13, my + vy / n * 13 + 4, k, 13, RUST, bold=True)
            if pane == 0:
                f.dot(inner, 3.3, WHITE, GREEN)
                for z, letter in [(a, "ABC"[i]), (b, "ABC"[(i + 1) % 3])]:
                    f.dot(z, 2.3, GREEN)
                    f.text(
                        z[0] + (6 if z[0] > cx else -6), z[1] + (13 if z[1] > cy else -5), letter, 10
                    )
        if pane:
            rim = [0, FIRST[0], sum(FIRST[:2]) % 12]
            f.dot((cx, cy), 4.3, INK)
            for z, txt in zip(outer, [f"{label} = {reading}" for label, reading in zip("ABC", rim)]):
                f.dot(z, 3, GREEN)
                f.text(z[0], z[1] + (20 if z[1] > cy else -10), txt, 11, INK, bold=True)
    f.arrow((241, 123), (276, 123), GRAY, 1.5)
    return f


def private_trace(start, counts):
    m = Executor(Q(start, 12))
    trace = [start]
    words = []
    for k in counts:
        events = list(home_request(m, Q(k, 12)))
        assert isinstance(events[-1], HomeCompletion)
        words.append((events.count("tick"), events[-1].home))
        mark = m.inspect().phase * 12
        assert mark.denominator == 1
        trace.append(int(mark))
    assert trace[-1] == start
    return trace, words


def revealed():
    f = Figure("Private settings three and four take the same reported circuit", 155)
    for n, cx in [(3, 124), (4, 392)]:
        trace, words = private_trace(n, FIRST)
        f.rect(cx - 123, 0, 246, 155, PALE)
        f.text(cx, 20, f"ALICE'S REVEAL   /   {n} TWELFTHS", 10, GREEN, bold=True)
        pts = [(cx, 52), (cx + 54, 118), (cx - 54, 118)]
        for i, (ticks, _) in enumerate(words):
            rim_arrow(f, pts[i], pts[(i + 1) % 3], RUST if ticks else GREEN, 2)
        for i, pt in enumerate(pts):
            f.dot(pt, 3, INK)
            if i == 0:
                f.text(pt[0], pt[1] - 9, f"{trace[i]}  (start and finish)", 10, INK, bold=True)
            else:
                f.text(pt[0], pt[1] + 18, trace[i], 12, INK, bold=True)
        f.text(cx, 113, "tick", 10, RUST, bold=True)
    return f


def departure_paths():
    f = Figure("Second departure at eight on two covered settings", 143)
    for n, y in [(3, 42), (4, 109)]:
        trace, words = private_trace(n, AT_EIGHT)
        f.text(0, y + 1, "ALICE'S REVEAL", 9, GRAY, "start", True)
        for i, (x, v) in enumerate(zip([116, 235, 353, 471], trace)):
            f.dot((x, y), 14, PEACH if i and words[i - 1][0] else PALE)
            f.text(x, y + 5, v, 14, INK, bold=True)
            if i == 3:
                continue
            col = RUST if words[i][0] else GREEN
            f.arrow((x + 19, y), (x + 97, y), col, 1.5)
            f.text(x + 57, y - 8, f"+{AT_EIGHT[i]}", 10, GRAY)
            if words[i][0]:
                f.text(
                    x + 57, y + 18, "tick / " + ("home" if words[i][1] else "away"), 10, RUST, bold=True
                )
    return f


def cuts():
    f = Figure("Five joint cuts from two fixed cards", 80)
    for i in range(12):
        x = 25 + 41 * i
        y = 37
        if i < 11:
            f.line((x, y), (x + 41, y), LIGHT, 1.5)
        f.dot((x, y), 5 if i in (0, 2, 4, 6, 8) else 2.3, RUST if i in (0, 2, 4, 6, 8) else GRAY)
        f.text(x, y + 23, i, 11, INK)
    f.text(0, 12, "CUT SETTINGS FOR  6, 4, 2   AND   4, 4, 4", 10, GRAY, "start", True)
    return f


def cards():
    f = Figure("Two clockwise instruction cards and Alice's twelve-position dial", 202)
    for x, w, caption in [
        (0, 163, "First card"),
        (169, 163, "Second card"),
        (340, 176, "Alice's dial"),
    ]:
        f.rect(x, 0, w, 202, PALE if x < 340 else PEACH)
        f.text(x + w / 2, 20, caption, 14, INK, bold=True)
    for cx, ks in [(81, FIRST), (250, AT_TWO)]:
        pts = [(cx, 55), (cx + 47, 132), (cx - 47, 132)]
        for i, k in enumerate(ks):
            a, b = pts[i], pts[(i + 1) % 3]
            rim_arrow(f, a, b, INK, 2, 9)
            m = interp(a, b, 0.47)
            f.text(m[0] + [15, 0, -14][i], m[1] + [0, 19, 0][i], k, 16, RUST, bold=True)
            f.dot(a, 3.5, GREEN)
        f.dot(pts[0], 5, GREEN)
        f.text(cx, 44, "START" if ks == FIRST else "TWO", 10, GREEN, bold=True)
        if ks != FIRST:
            p = pts[2]
            f.rect(p[0] - 4.5, p[1] - 4.5, 9, 9, RUST)
            f.text(p[0] - 4, p[1] + 23, "EIGHT", 10, RUST, bold=True)
            f.text(cx, 177, "Lap one tick on leg 2? EIGHT.", 10, INK)
            f.text(cx, 192, "On leg 1 or 3? TWO.", 10, INK)
        else:
            f.text(cx, 177, "From START, follow the arrows.", 10, INK)
            f.text(cx, 192, "6, then 4, then 2.", 11, INK, bold=True)
    cx, cy, r = 428, 102, 47
    f.dot((cx, cy), r + 2, WHITE, GREEN)
    for i in range(12):
        p = rim_point(cx, cy, r, i / 12)
        f.dot(p, 2.9, RUST if not i else GREEN)
        x, y = rim_point(cx, cy, r + 15, i / 12)
        f.text(x, y + 3.5, i, 11, INK, bold=i == 0)
    f.path(f"M {cx - 12} {cy + 5} Q {cx - 4} {cy - 14} {cx + 11} {cy - 3}", GREEN, 1.4)
    f.arrow((cx + 8, cy - 6), (cx + 13, cy - 1), GREEN, 1, 6)
    return f


def three_starts():
    f = Figure("One first-card report branches into three audible second-card reports", 116)
    first_report = (2, False)
    branches = [(two, mark) for one, two, mark in decoder_rows() if one == first_report]

    def report(pair):
        leg, home = pair
        return f"Leg {leg}, {'home' if home else 'away'}"

    for x, card in ((16, FIRST), (243, AT_EIGHT)):
        title = "First" if card == FIRST else "Second"
        f.text(x, 17, f"{title} card   /   {', '.join(map(str, card))}", 12, GREEN, "start", True)
    f.rect(423, 0, 93, 116, PEACH)
    f.text(469.5, 17, "Alice’s mark", 12, INK, bold=True)
    f.line((16, 26), (408, 26), LIGHT, 0.7)
    f.rect(16, 56, 125, 28, PALE)
    f.text(78.5, 75, report(first_report), 14, INK, bold=True)
    f.line((141, 70), (167, 70), GREEN)
    for i, (second, mark) in enumerate(branches):
        y = 70 + (i - 1) * 30
        f.path(f"M 167 70 C 196 70 194 {y} 226 {y}", GREEN, 1.4)
        f.dot((226, y), 2.7)
        f.text(243, y + 4, report(second), 13, INK, "start")
        f.line((337, y), (432, y), LIGHT, 0.8)
        f.text(469.5, y + 5, mark, 15, INK, bold=True)
    return f


def loop_momentum():
    f = Figure("The scalar triangle with its free momentum named on CA and then on AB", 200)
    for cx, free_edge, labels, trial in (
        (127, "CA", ("q", "q + 6", "q + 10"), "q = 3"),
        (389, "AB", ("r − 6", "r", "r + 4"), "r = 9"),
    ):
        f.rect(cx - 127, 0, 254, 200, PALE)
        f.text(cx, 19, f"Name the momentum on {free_edge}", 12, GREEN, bold=True)
        a, b, c = (cx, 65), (cx + 62, 128), (cx - 62, 128)
        # All arrows orient momentum. At each vertex inflow equals outflow.
        for start, end in ((c, a), (a, b), (b, c)):
            rim_arrow(f, start, end, GREEN, width=1.8, head=7)
        for start, end in (((cx, 30), a), ((cx + 100, 158), b), (c, (cx - 100, 158))):
            rim_arrow(f, start, end, RUST, width=1.4, head=6)
        for (x, y), letter, dx in ((a, "A", -12), (b, "B", 12), (c, "C", -13)):
            f.dot((x, y), 3.5, INK)
            f.text(x + dx, y - 2, letter, 11, INK, bold=True)
        f.text(cx - 121, 149, "10 out", 11, RUST, "start")
        f.text(cx + 102, 151, "4 in", 11, RUST, "start")
        f.text(cx + 9, 38, "6 in", 11, RUST, "start")
        f.text(cx - 41, 96, labels[0], 13, INK, "end")
        f.text(cx, 149, labels[2], 13, INK)
        f.text(cx + 41, 96, labels[1], 13, INK, "start")
        f.line((cx - 113, 166), (cx + 113, 166), LIGHT, 0.7)
        f.text(cx - 109, 187, trial, 12, GREEN, "start", True)
        for x, edge, value in zip((cx - 33, cx + 31, cx + 93), ("CA", "AB", "BC"), (3, 9, 13)):
            f.text(x, 187, f"{edge}  {value}", 11.5, INK)
    return f


def coin_square():
    f = Figure("One square from rim 11, row 11, with the rim and hand readings at its corners", 93)
    f.text(0, 23, "One practice square", 12, GREEN, "start", True)
    f.text(0, 42, "Begin at rim 11 on row 11.", 11, INK, "start")
    f.text(0, 58, "Trace from each solid dot.", 11, INK, "start")
    f.text(0, 80, "Cover the answer while you try.", 10.5, GRAY, "start")
    # Lower left, lower right, upper right, upper left on the same lifted unit square.
    vertices = [(p % 12, h % 12) for p, h in ((11, 11), (12, 11), (12, 12), (11, 12))]
    for left, title, labels, fill in (
        (182, "Rim reading", [p for p, h in vertices], PALE),
        (353, "Hand reading", [(p - h) % 12 for p, h in vertices], PEACH),
    ):
        f.rect(left, 0, 163, 93, fill)
        f.text(left + 81.5, 18, title, 12, INK, bold=True)
        points = [(left + 58, 76), (left + 103, 76), (left + 103, 31), (left + 58, 31)]
        for a, b in zip(points, points[1:] + points[:1]):
            rim_arrow(f, a, b, GREEN, width=1.3, head=5.5)
        for i, ((x, y), label) in enumerate(zip(points, labels)):
            f.dot((x, y), 3.2, GREEN if i == 0 else WHITE, GREEN)
            f.text(x - 12 if i in (0, 3) else x + 12, y + 4, label, 12, INK)
    return f


MASTERS = {
    "excursions": excursions,
    "latch": latch,
    "wheel": wheel,
    "closure": closure,
    "tiles": tiles,
    "spokes": spokes,
    "reveal": revealed,
    "departures": departure_paths,
    "cuts": cuts,
    "cards": cards,
    "three-starts": three_starts,
    "loop-momentum": loop_momentum,
    "coin-square": coin_square,
}


def main():
    from journey_figures import finger_marks, joined_strips, pause_strips

    p = ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true", help="write figure masters from the traces")
    args = p.parse_args()
    masters = {
        **MASTERS,
        "finger-marks": finger_marks,
        "pause-strips": pause_strips,
        "joined-strips": joined_strips,
    }
    for name, make in masters.items():
        path = HERE / "figures" / (name + ".svg")
        data = make().bytes()
        if args.write:
            path.write_bytes(data)
        elif path.read_bytes() != data:
            raise SystemExit(f"{path.name} differs from its generated traces")
    print(f"{len(masters)} vector figures verified")


if __name__ == "__main__":
    main()
