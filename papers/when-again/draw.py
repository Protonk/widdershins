"""Editable vector plates for When, Again?  Run with --write to update them."""

from argparse import ArgumentParser
from itertools import permutations
from math import cos, hypot, pi, sin
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "back-where"))
from figures import Figure, INK, GREEN, GRAY, LIGHT, PALE, PEACH, RUST, WHITE, interp

CHAIRS = "ABC"
CYCLE = "AB CB CA BA BC AC".split()


def seats():
    f = Figure("Alice first, Dido second", 115)
    for i, pair in enumerate(permutations(CHAIRS, 2)):
        x = 43 + 86 * i
        f.rect(x - 40, 0, 80, 110, PALE)
        f.text(x, 17, "".join(pair), 13, GREEN, bold=True)
        for a, (dx, y) in zip(CHAIRS, [(0, 39), (21, 78), (-21, 78)]):
            px = x + dx
            f.dot((px, y), 11, WHITE, LIGHT, 1)
            if a == pair[0]:
                f.dot((px, y), 9, GREEN)
            if a == pair[1]:
                f.rect(px - 8, y - 8, 16, 16, RUST)
            f.text(px, y + 4, a, 11.5, WHITE if a in pair else GRAY, bold=True)
        f.line((x - 18, 100), (x + 18, 100), GRAY, 0.65)
    return f


def slips(changed=False):
    title = (
        "A blank and a choice of two" if changed else "Each guest answers the same three questions"
    )
    f = Figure(title, 103)
    for x, title, color, fill in [(0, "Alice", GREEN, PALE), (263, "Dido", RUST, PEACH)]:
        f.rect(x, 0, 253, 99, fill)
        f.text(x + 14, 21, title, 14, color, "start", True)
        f.line((x + 14, 30), (x + 240, 30), color, 0.75)
        answers = "BCA"
        if changed:
            answers = ("B", "", "A") if x == 0 else ("B", "C", "A B")
        for y, msg, word in [(53, "Other guest at", "ABC"), (81, "I accept", answers)]:
            f.text(x + 14, y, msg, 12, INK, "start")
            for j, letter in enumerate(word):
                if letter:
                    f.text(x + 131 + j * 47, y, letter, 14, color, bold=True)
    return f


def visitor():
    return slips(changed=True)


def circuit():
    f = Figure("One approved end of every edge", 236)
    points = [(41, 118), (166, 33), (350, 33), (475, 118), (350, 203), (166, 203)]
    for i, (a, b) in enumerate(zip(points, points[1:] + points[:1])):
        who = "Alice" if i % 2 == 0 else "Dido"
        col = GREEN if i % 2 == 0 else RUST
        cut = 29 / hypot(a[0] - b[0], a[1] - b[1])
        f.arrow(interp(a, b, cut), interp(a, b, 1 - cut), col, 1.9, 8)
        x, y = interp(a, b, 0.5)
        f.text(
            x + [-18, 0, 18, 18, 0, -18][i],
            y + [-10, -10, -10, 18, 18, 18][i],
            who,
            12,
            col,
            bold=True,
        )
    for (x, y), s in zip(points, CYCLE):
        f.dot((x, y), 22, PALE, GREEN, 1)
        f.text(x, y + 5, s, 15, INK, bold=True)
    f.text(258, 112, "The arrow names the guest", 13, GRAY)
    f.text(258, 130, "who gets her way.", 13, GRAY)
    return f


def roads():
    f = Figure("Three swings between two straight roads", 150)
    pts = [(65 + 57 * i, 106 if i % 2 == 0 else 42) for i in range(8)]
    for i, who, col in [(0, "Alice", GREEN), (1, "Dido", RUST)]:
        x, y = pts[i]
        f.text(4, y + 4, who, 13, col, "start", True)
        for j in range(i, 6, 2):
            f.arrow((pts[j][0] + 14, y), (pts[j + 2][0] - 15, y), col, 1.4, 7)
    for i in range(7):
        a, b = pts[i : i + 2]
        if i % 2:
            a, b = b, a
        f.arrow(interp(a, b, 0.19), interp(a, b, 0.81), INK, 1.6, 7)
        x, y = interp(a, b, 0.5)
        f.rect(x - 12, y - 8, 24, 16, WHITE)
        f.text(x, y + 4, CYCLE[i % 6], 11.8, INK, bold=True)
    for i, (x, y) in enumerate(pts):
        if i % 2:
            f.rect(x - 11, y - 11, 22, 22, RUST)
        else:
            f.dot((x, y), 11, GREEN)
        f.text(x, y + 4, CHAIRS[i % 3], 13, WHITE, bold=True)
    f.text(293, 15, "B to A to C to B", 11.5, RUST)
    f.text(236, 141, "A to C to B to A", 11.5, GREEN)
    return f


def join():
    f = Figure("Two translations on the station plan", 173)

    def at(i, j):
        return (45 + 53 * i, 148 - 31 * j)

    corners = [at(*p) for p in [(2, 0), (5, 1), (5, 3), (2, 2)]]
    f.poly(corners, PALE)
    for i in range(9):
        for j in range(i % 2, 5, 2):
            for di, dj in [(1, 1), (1, -1), (2, 0)]:
                if i + di <= 8 and 0 <= j + dj <= 4:
                    f.line(at(i, j), at(i + di, j + dj), LIGHT, 0.91)
    for i, col in enumerate([RUST, GREEN, RUST, GREEN]):
        a, b = corners[i], corners[(i + 1) % 4]
        if i > 1:
            a, b = b, a
        f.line(a, b, col, 2.1)
        f.arrow(interp(a, b, 0.38), interp(a, b, 0.59), col, 2.1, 8)
    for dest in [(0, 2), (3, 3), (3, 1)]:
        p, q = at(2, 2), at(*dest)
        f.arrow(p, interp(p, q, 1 - 12 / hypot(p[0] - q[0], p[1] - q[1])), INK, 1.75, 7)
    for i in range(9):
        for j in range(i % 2, 5, 2):
            x, y = at(i, j)
            f.dot((x, y), 9, INK if (x, y) in corners else WHITE)
            f.text(x, y + 4, CHAIRS[i % 3], 11.5, WHITE if (x, y) in corners else INK, bold=True)
    return f


def receipt():
    f = Figure("An armed bell waits for its owner's reply", 195)
    for y, who, col in [(48, "Alice", GREEN), (147, "Dido", RUST)]:
        f.text(0, y + 4, who, 13, col, "start", True)
        f.arrow((50, y), (511, y), LIGHT, 1.35)
    for x, y, t, col in [
        (101, 48, "takes C", GREEN),
        (244, 147, "takes A", RUST),
        (387, 48, "takes B", GREEN),
    ]:
        f.dot((x, y), 4, col)
        f.text(x, y - 18 if y == 48 else y + 23, t, 12, col, bold=True)
        f.text(x, y - 32 if y == 48 else y + 37, "arms", 11, col)
    for i, x in enumerate((101, 244, 387)):
        y, yy = (48, 147) if i != 1 else (147, 48)
        col = GREEN if i != 1 else RUST
        f.arrow((x + 4, y), (x + 95, yy), col, 1.55, 7)
        f.rect(x + 32, 84, 37, 24, PALE if i != 1 else PEACH)
        f.text(x + 50, 101, "CAB"[i], 14, col, bold=True)
    for x, y, col in [(339, 48, GREEN), (482, 147, RUST)]:
        f.dot((x, y), 6, WHITE, col, 1.8)
        f.text(x, y - 17 if y == 48 else y + 23, "tick", 12, col, bold=True)
    f.text(196, 170, "hears C", 11, GRAY)
    return f


def arcs():
    f = Figure("The two end contacts and a common arc", 210)
    for j, a in enumerate((-1, 0, 1)):
        x, y = 87 + 171 * j, 106
        f.text(x, 16, ["Alice behind", "Even", "Alice ahead"][j], 13, INK, bold=True)

        def at(k, r):
            angle = k * pi / 4
            return x + r * sin(angle), y - r * cos(angle)

        for r, col, start in [(65, GREEN, a), (50, RUST, 0)]:
            f.dot((x, y), r, "none", LIGHT, 0.9)
            for n in range(8):
                f.line(at(n, r - 3), at(n, r + 3), GRAY, 1)
            ax, ay = at(start, r)
            bx, by = at(start + 1, r)
            f.path(f"M {ax} {ay} A {r} {r} 0 0 1 {bx} {by}", col, 5)
            f.dot((ax, ay), 4.1, col)
            f.dot((bx, by), 2.6, WHITE, col, 1.3)
        for k in ([0], [0, 1], [1])[j]:
            f.line(at(k, 41), at(k, 74), INK, 1.1)
        f.text(x, 112, ["1 setting", "whole arc", "1 setting"][j], 11, GRAY)
    f.text(258, 198, "Alice outside, Dido inside.  Read clockwise from the solid dot.", 12, INK)
    return f


def concession():
    f = Figure("All corrections end at AB", 94)
    for i, t in enumerate(CYCLE[1:] + CYCLE[:1]):
        x = 38 + 88 * i
        if i < 5:
            col = RUST if i % 2 == 0 else GREEN
            f.arrow((x + 19, 44), (x + 68, 44), col, 1.7, 7)
            f.text(x + 44, 27, "Dido" if i % 2 == 0 else "Alice", 11, col, bold=True)
        f.rect(x - 18, 28, 36, 32, PALE if i < 5 else PEACH)
        f.text(x, 49, t, 14, INK, bold=True)
        f.text(x, 80, str(5 - i), 12, GRAY)
    return f


def record():
    f = Figure("Dido's record of five changes", 110)
    for i in range(5):
        x = 51 + 103 * i
        f.text(
            x,
            17,
            "I take" if i % 2 == 0 else "I hear",
            12,
            RUST if i % 2 == 0 else GREEN,
            bold=True,
        )
        f.line((x - 34, 56), (x + 34, 56), GRAY, 1)
        f.text(x, 80, "arm" if i % 2 == 0 else "ring", 11, GRAY)
    f.line((3, 101), (513, 101), LIGHT, 0.75)
    return f


def echo():
    f = Figure("Which letter reaches the second door first?", 139)
    a, b, c = (48, 89), (210, 24), (461, 89)
    f.arrow((62, 78), (194, 25), RUST, 1.9, 8)
    f.arrow((226, 24), (449, 77), RUST, 1.9, 8)
    for i, (p, q) in enumerate([(70, 440), (440, 70), (70, 440)]):
        y = 80 + 13*i
        f.arrow((p, y), (q, y), GREEN, 1.6, 8)
    for pt, lab, col in [(a, "A", GREEN), (b, "B", RUST), (c, "C", GREEN)]:
        f.dot(pt, 13, WHITE, col, 1.35)
        f.text(pt[0], pt[1]+4, lab, 13, col, bold=True)
    f.text(48, 128, "Alice", 13, GREEN, bold=True)
    f.text(461, 128, "Dido", 13, GREEN, bold=True)
    f.text(254, 128, "Out, back and out again", 12, GRAY)
    return f


def reply():
    f = Figure("A choice of two answers and five empty spaces", 106)
    for x, title, color, fill in [(0, "Alice", GREEN, PALE), (263, "Dido", RUST, PEACH)]:
        f.rect(x, 0, 253, 102, fill)
        f.text(x+14, 21, title, 14, color, "start", True)
        f.line((x+14, 30), (x+240, 30), color, 0.75)
        f.text(x+14, 53, "Other guest at", 12, INK, "start")
        f.text(x+14, 81, "I accept", 12, INK, "start")
        for i, seat in enumerate(CHAIRS):
            u = x+131+47*i
            f.text(u, 53, seat, 14, color, bold=True)
            if x and i == 0:
                f.text(u, 81, "B or C", 12, color, bold=True)
            else:
                f.line((u-13, 85), (u+13, 85), color, 0.9)
    return f


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    for plate in (seats, slips, circuit, roads, join, receipt, visitor, arcs, concession, record, echo, reply):
        path = HERE / "figures" / (plate.__name__ + ".svg")
        data = plate().bytes()
        if args.write:
            path.parent.mkdir(exist_ok=True)
            path.write_bytes(data)
        elif path.read_bytes() != data:
            raise SystemExit("out of date: " + str(path))
    print("Twelve plates agree with their sources.")
