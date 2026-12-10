"""Read the printed tables back from the PDF and compare them with independent wheel runs."""

import argparse
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
import re
import subprocess
import sys
from xml.etree import ElementTree as ET

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from printed_strips import check_printed_strips
from experiments.request_wheel import Executor, HomeCompletion, home_request


def printed_rows(page, heading, n):
    lines = [" ".join(line.split()) for line in page.splitlines() if line.strip()]
    start = lines.index(heading) + 1
    return lines[start : start + n]


def advance(wheel, card):
    positions, crossings = [], []
    for leg, k in enumerate(card, 1):
        events = tuple(home_request(wheel, Fraction(k, 12)))
        if events.count("tick"):
            assert events.count("tick") == 1 and isinstance(events[-1], HomeCompletion)
            crossings.append(f"{leg}{'H' if events[-1].home else 'A'}")
        positions.append(int(wheel.inspect().phase * 12))
    assert len(crossings) == 1
    return positions, crossings[0]


def check_pause_diagrams(sound, join):
    printed = printed_rows(sound, "Six ends away Tick Four ends away", 13)
    assert printed == ["12 ≡ 0 12 ≡ 0 12 ≡ 0"] + [f"{h} {h} {h}" for h in range(11, 0, -1)] + [
        "0 6 10 12 0 6 10 12 0 6 10 12"
    ]
    assert "Twelve going out. 0 / 12 Three coming back." in " ".join(join.split())


def check_pencil_spaces(path):
    sheet = ["-f", "10", "-l", "10"]
    bbox = subprocess.check_output(["pdftotext", *sheet, "-bbox", str(path), "-"])
    words = ET.fromstring(bbox).findall(".//{*}word")
    # The two lap labels start at the left margin. The three leg headings share
    # the last baseline above the first lap, below any mentions in the rules.
    rows = sorted(int(float(w.get("yMax"))) for w in words if w.text == "Lap" and float(w.get("xMin")) < 80)
    assert len(rows) == 2 and rows[1] - rows[0] >= 20
    leg_words = [w for w in words if w.text == "Leg" and float(w.get("yMax")) < rows[0]]
    heading = max(float(w.get("yMax")) for w in leg_words)
    columns = sorted(int(float(w.get("xMax"))) for w in leg_words if abs(float(w.get("yMax")) - heading) < 0.3)
    assert len(columns) == 3
    # At 72 dpi one pixel is one PDF point. Look for six distinct pencil lines,
    # each at least an inch wide, with blank writing room just above it.
    data = subprocess.check_output(["pdftoppm", *sheet, "-singlefile", "-gray", "-r", "72", str(path)])
    magic, dimensions, depth, pixels = data.split(b"\n", 3)
    width, height = map(int, dimensions.split())
    assert (magic, depth, len(pixels)) == (b"P5", b"255", width * height)

    def strip(x, y):
        start = y * width + x - 36
        return pixels[start : start + 72]

    for x in columns:
        for row in rows:
            lines = [y for y in range(row - 3, row + 4) if max(strip(x, y)) < 235]
            assert lines and all(min(strip(x, y)) > 247 for y in range(lines[0] - 10, lines[0] - 2)), (
                "missing ruled pencil space in the printed lap record"
            )


def check_coin_page(page):
    # Track the rim and the hand directly, from the example's rim 11, row 11.
    rim, hand = [11], [0]
    for dp, dh in ((1, 0), (0, 1), (-1, 0), (0, -1)):
        rim.append((rim[-1] + dp) % 12)
        hand.append((hand[-1] + dp - dh) % 12)
    lines = [" ".join(line.split()) for line in page.splitlines()]
    for left, right in ((3, 2), (0, 1)):
        labels = f"{rim[left]} {rim[right]} {hand[left]} {hand[right]}"
        assert any(line.endswith(labels) for line in lines)

    edges = ("bottom", "right", "top", "left")

    def crossings(readings):
        return [edge for edge, a, b in zip(edges, readings, readings[1:]) if {a, b} == {0, 11}]

    printed = " ".join(page.split())
    rim_pair, hand_pair = (" and ".join(crossings(readings)) for readings in (rim, hand))
    assert f"Rim flips along the {rim_pair} edges, Hand along the {hand_pair}." in printed
    for start in range(12):
        readings = [(start - i) % 12 for i in range(13)]
        assert (
            readings[-1] == start
            and sum({a, b} == {0, 11} for a, b in zip(readings, readings[1:])) == 1
        )
    assert (
        printed.index("find a closed walk")
        < printed.index("Heads means Rim. Tails means Hand.")
        < printed.index("Wilson loop")
    )


def check_ways_back(page, decoded):
    # The printed tree puts its single first-card node on the middle branch.
    def report(label):
        return f"Leg {label[0]}, {'home' if label[1] == 'H' else 'away'}"

    survivors = sorted((int(mark), two) for (one, two), mark in decoded.items() if one == "2A")
    assert [mark for mark, _ in survivors] == [3, 4, 5]
    branches = [f"{report(two)} {mark}" for mark, two in survivors]
    branches[1] = f"{report('2A')} {branches[1]}"
    assert printed_rows(page, "First card / 6, 4, 2 Second card / 8, 2, 2 Alice’s mark", 3) == branches

    # Read across the two panels at each height. Internal lines are ordered CA, AB, BC.
    panels = page.split("Name the momentum on CA", 1)[1]
    lines = {"".join(line.split()) for line in panels.splitlines()}
    offsets = (0, 6, 6 + 4)

    def labels(name, origin):
        return [
            name if d == origin else f"{name}{'+' if d > origin else '−'}{abs(d - origin)}"
            for d in offsets
        ]

    q = labels("q", offsets[0])
    r = labels("r", offsets[1])
    assert {"AA", "CBCB"} <= lines
    assert "6in6in" in lines
    assert q[0] + q[1] + r[0] + r[1] in lines
    assert f"10out{q[2]}4in10out{r[2]}4in" in lines
    trial = 3
    values = "".join(f"{edge}{trial + d}" for edge, d in zip(("CA", "AB", "BC"), offsets))
    assert f"q={trial}{values}r={trial + offsets[1]}{values}" in lines


def verify(path):
    pages = subprocess.check_output(["pdftotext", "-layout", str(path), "-"], text=True).split("\f")
    if len(pages) != 13 or pages[-1].strip():
        raise ValueError("expected twelve printed pages")
    check_printed_strips(path)
    fonts = subprocess.check_output(["pdffonts", str(path)], text=True).splitlines()[2:]
    assert fonts and all(re.search(r"\byes\s+yes\s+yes\s+\d+\s+\d+\s*$", row) for row in fonts)
    assert any("1/4 − 1/6 = 1/12" in " ".join(line.split()) for line in pages[1].splitlines())
    assert "This idea came to me when I was doing something else. Adam (adam@adampunk.com)" in " ".join(
        pages[10].split()
    )
    assert printed_rows(pages[9], "Leg 1 Leg 2 Leg 3", 2) == ["Lap one", "Lap two"]
    check_pencil_spaces(path)
    check_pause_diagrams(pages[6], pages[7])
    check_coin_page(pages[11])
    if not re.search(r"phase 5/6\s+phase 0\s+phase 1/12", pages[1]):
        raise ValueError("wheel phase labels differ")
    if not re.search(r"credit owed 1/4\s+credit owed 1/12\s+credit owed 0", pages[1]):
        raise ValueError("wheel balance labels differ")

    labels = [f"{i}{flag}" for i in range(1, 4) for flag in "HA"]
    starts, decoded, wheel_rows = defaultdict(list), {}, []
    for a in range(12):
        wheel = Executor(Fraction(a, 12))
        positions, first = advance(wheel, (6, 4, 2))
        assert positions[-1] == a
        starts[first].append(a)
        wheel_rows.append(
            f"{a} {positions[0]} {positions[1]} {first[0]} {'home' if first[1] == 'H' else 'away'}"
        )
        final, second = advance(wheel, (8, 2, 2) if first[0] == "2" else (2, 2, 8))
        assert final[-1] == a and (first, second) not in decoded
        decoded[first, second] = str(a)
        if a in (3, 4):
            marks = " ".join(map(str, [a, *final]))
            assert f"ALICE'S REVEAL {marks}" in " ".join(pages[8].split())
    row_header = "start +6 +4 tick leg ends"
    assert printed_rows(pages[5], row_header + " " + row_header, 6) == [
        left + " " + right for left, right in zip(wheel_rows[:6], wheel_rows[6:])
    ]
    branches = []
    for first in labels:
        word = "home" if first[1] == "H" else "away"
        marks = ", ".join(map(str, starts[first]))
        card = "8, 2, 2" if first[0] == "2" else "2, 2, 8"
        branches.append(f"Leg {first[0]}, {word} {marks} {card}")
    assert printed_rows(pages[8], "First lap Possible starting marks Second lap", 6) == branches
    assert printed_rows(pages[9], "First / second " + " ".join(labels), 6) == [
        " ".join([r] + [decoded.get((r, t), "·") for t in labels]) for r in labels
    ]
    check_ways_back(pages[10], decoded)
    print(
        "Twelve printed pages checked, including the two wheel balances, twelve trace rows, "
        "the delivered-prefix diagrams, six departures, six pencil spaces, all 36 decoder cells, the report branches, "
        "both momentum labellings and the coin square."
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", nargs="?", type=Path, default=HERE / "back-where.pdf")
    verify(parser.parse_args().pdf)
