"""Read the printed tables back from the PDF and compare them with independent wheel runs."""

import argparse
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from experiments.request_wheel import Executor, HomeCompletion, home_request


def printed_rows(page, heading, n):
    lines = [" ".join(line.split()) for line in page.splitlines()]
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


def verify(path):
    pages = subprocess.check_output(["pdftotext", "-layout", str(path), "-"], text=True).split("\f")
    if len(pages) != 9 or pages[-1].strip():
        raise ValueError("expected eight printed pages")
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
            assert f"ALICE'S REVEAL {marks}" in " ".join(pages[6].split())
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
    assert printed_rows(pages[6], "First lap Possible starting marks Second lap", 6) == branches
    assert printed_rows(pages[7], "First / second " + " ".join(labels), 6) == [
        " ".join([r] + [decoded.get((r, t), "·") for t in labels]) for r in labels
    ]
    print(
        "Eight printed pages checked, including both wheel balances, twelve trace rows, "
        "six departures and all 36 decoder cells."
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", nargs="?", type=Path, default=HERE / "back-where.pdf")
    verify(parser.parse_args().pdf)
