"""Read the two pairs of slips and the two runs back from the printed paper."""

from argparse import ArgumentParser
from pathlib import Path
from subprocess import check_output
import sys
from xml.etree import ElementTree

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from experiments import seating


def check_slips(page, expected):
    # Locate each answer via the heading above it. A flattened line of text
    # would let a missing answer silently shift to its neighbour.
    words = [
        (float(w.get("xMin")), float(w.get("yMax")), w.text) for w in page.findall(".//{*}word")
    ]
    header = min(y for x, y, t in words if t == "Other")
    row = min(y for x, y, t in words if t == "accept" and y > header)
    columns = sorted((x, t) for x, y, t in words if abs(y - header) < 2 and t in seating.SEATS)
    assert "".join(t for x, t in columns) == "ABCABC"
    answers = sorted((x, t) for x, y, t in words if abs(y - row) < 2 and t in ("A", "B", "C", "AB"))
    cells = [""] * 6
    for x, t in answers:
        j = min(range(6), key=lambda i: abs(x - columns[i][0]))
        assert abs(x - columns[j][0]) < 14
        cells[j] += t
    assert tuple(cells) == expected[0] + expected[1], cells


def check(path):
    raw = check_output(["pdftotext", "-layout", str(path), "-"], text=True)
    sheets = [
        [" ".join(line.split()) for line in part.splitlines() if line.strip()]
        for part in raw.split("\f")
        if part.strip()
    ]
    titles = [
        line[2:]
        for line in (HERE / "when-again.md").read_text().splitlines()
        if line.startswith("# ")
    ]
    assert len(sheets) == len(titles) == 9
    for i, (lines, title) in enumerate(zip(sheets, titles), 1):
        assert lines[0] == title and lines[-1] == str(i)
    xml = check_output(["pdftotext", "-bbox", str(path), "-"])
    pages = ElementTree.fromstring(xml).findall(".//{*}page")
    check_slips(pages[0], (seating.FIRST, seating.FIRST))
    check_slips(pages[4], seating.FIDGET)
    assert " ".join(seating.PLACES) in sheets[0]
    circuit = list(seating.replay(seating.Table.open(), 6))
    assert " ".join(t.seats for t in circuit[::2]) in sheets[2]
    last = seating.Table.open("CB", (seating.AMENDED, seating.FIRST))
    steps = list(seating.replay(last, 6))
    assert " ".join(t.seats for t in steps[::2]) in sheets[6]
    assert "5 4 3 2 1 0" in sheets[6]
    turns = [t.sender for t in steps[1::2]]
    assert " ".join("I take" if i else "I hear" for i in turns) in sheets[6]
    assert " ".join("arm" if i else "ring" for i in turns) in sheets[6]
    assert "Dido has two doors" in sheets[7]
    assert "B or C" in " ".join(sheets[8])
    assert "Try saving it for last." in sheets[8]
    fonts = check_output(["pdffonts", str(path)], text=True).splitlines()[2:]
    assert fonts and all(line.split()[-5] == "yes" for line in fonts)
    print("Nine sheets, embedded fonts, both pairs of slips, circuit and final card checked.")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path, nargs="?", default=HERE / "when-again.pdf")
    check(parser.parse_args().path)
