"""Read the printed tables back from the PDF and compare them with independent wheel runs."""

import argparse
from collections import defaultdict
from fractions import Fraction
from math import isclose
from pathlib import Path
import re
import subprocess
import sys
from xml.etree import ElementTree as ET

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from experiments.dial_pauses import FOUR, SEAM, SIX, TICK, delivered_positions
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
    at = delivered_positions()
    first_returns = {
        (m.spent, m.row) for prefix, marks in at.items() if prefix[-1:] == ("tick",) for m in marks
    }
    strips = ET.parse(HERE / "figures/pause-strips.svg")
    joined = ET.parse(HERE / "figures/joined-strips.svg")
    for svg, panel, key in (
        (strips, "six", SIX),
        (strips, "tick", TICK),
        (strips, "four", FOUR),
        (joined, "seam", SEAM),
    ):
        # Read the printed axes and locate each dot from its actual vector coordinates.
        axes = svg.findall(f".//*[@data-p-axis='{panel}']")
        x = {int(n.text): float(n.get("x")) for n in axes}
        assert set(x) == {0, 6, 10, 12}
        step = (x[12] - x[0]) / 12
        assert all(isclose(x[p], x[0] + p * step) for p in x)
        labels = svg.findall(f".//*[@data-h-axis='{panel}']")
        assert [n.text for n in labels] == [str(h) for h in range(1, 12)] + ["12 ≡ 0"]
        baselines = [float(n.get("y")) for n in labels]
        pitch = baselines[0] - baselines[1]
        assert all(isclose(y, baselines[0] - i * pitch) for i, y in enumerate(baselines))
        circles = svg.findall(f".//*[@data-panel='{panel}']")
        top = next(
            float(c.get("cy")) for c in circles if c.get("data-home") == "12" and c.get("data-p") == "0"
        )
        assert 0 < baselines[-1] - top < pitch / 2

        def locate(circle):
            p = (float(circle.get("cx")) - x[0]) / step
            h = 12 - (float(circle.get("cy")) - top) / pitch
            assert isclose(p, round(p), abs_tol=0.001) and isclose(h, round(h), abs_tol=0.001)
            return round(p), round(h)

        dots = [c for c in circles if c.get("data-h")]
        assert sorted((*locate(c), int(c.get("data-a"))) for c in dots) == sorted(
            (m.spent, m.row, m.dial) for m in at[key]
        )
        assert len({(c.get("r"), c.get("fill"), c.get("stroke")) for c in dots}) == 1
        assert {locate(c) for c in circles if c.get("data-home")} == first_returns | {(0, 12)}

    assert [int(n.text) for n in joined.findall(".//*[@data-row-label='fold']")] == [
        m.row for m in at[SEAM]
    ]
    assert {int(c.get("data-home")) for c in joined.findall(".//*[@data-panel='fold']")} == {
        h for _, h in first_returns
    }
    printed = printed_rows(sound, "Six ends away Tick Four ends away", 13)
    assert printed == ["12 ≡ 0 12 ≡ 0 12 ≡ 0"] + [f"{h} {h} {h}" for h in range(11, 0, -1)] + [
        "0 6 10 12 0 6 10 12 0 6 10 12"
    ]
    assert "Twelve going out. 0 / 12 Three coming back." in " ".join(join.split())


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
    assert "10out10out" in lines
    assert q[0] + q[2] + r[0] + r[2] in lines
    assert f"6in{q[1]}4in6in{r[1]}4in" in lines
    trial = 3
    values = "".join(f"{edge}{trial + d}" for edge, d in zip(("CA", "AB", "BC"), offsets))
    assert f"q={trial}{values}r={trial + offsets[1]}{values}" in lines


def verify(path):
    pages = subprocess.check_output(["pdftotext", "-layout", str(path), "-"], text=True).split("\f")
    if len(pages) != 13 or pages[-1].strip():
        raise ValueError("expected twelve printed pages")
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
        "the delivered-prefix diagrams, six departures, all 36 decoder cells, the report branches, "
        "both momentum labellings and the coin square."
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", nargs="?", type=Path, default=HERE / "back-where.pdf")
    verify(parser.parse_args().pdf)
