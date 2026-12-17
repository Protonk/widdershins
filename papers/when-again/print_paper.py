"""Set the Markdown manuscript in the Widdershins Letter format."""

import argparse
from pathlib import Path
import re
import sys
from xml.sax.saxutils import escape

from reportlab.graphics import renderPDF
from svglib.svglib import svg2rlg

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "back-where"))
from build import GRAY, HEIGHT, MEASURE, Paper, WIDTH

# Scale in SVG points and space below each plate.
PLATES = {
    "seats": (1.2, 9),
    "slips": (1.18, 10),
    "circuit": (1.19, 12),
    "roads": (1.18, 6),
    "join": (1.2, 6),
    "receipt": (1.23, 12),
    "visitor": (1.15, 10),
    "arcs": (1.12, 11),
    "concession": (1.22, 10),
    "record": (1.2, 12),
    "echo": (1.18, 8),
    "reply": (1.2, 12),
}


def plate(p, name):
    scale, space = PLATES[name]
    drawing = svg2rlg(str(HERE / "figures" / (name + ".svg")))
    scale = min(scale, MEASURE / drawing.width)
    w, h = drawing.width * scale, drawing.height * scale
    p.c.saveState()
    p.c.translate((WIDTH - w) / 2, HEIGHT - p.y - h)
    p.c.scale(scale, scale)
    renderPDF.draw(drawing, p.c, 0, 0)
    p.c.restoreState()
    p.y += h + space


def inline(block):
    block = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", escape(block))
    return re.sub(r"\*([^*]+)\*", r"<i>\1</i>", block)


def build(output):
    p = Paper(output)
    p.c.setTitle("When, Again?")
    p.c.setSubject("Three places, two observers and a reciprocal motion")
    pages = (HERE / "when-again.md").read_text().split("<!-- page -->")
    for index, page in enumerate(pages):
        title, *blocks = page.strip().split("\n\n")
        assert title.startswith("# ")
        p.begin(title[2:], cover=not index)
        for block in blocks:
            if block.startswith("> "):
                lines = "<br/>".join(inline(line[2:].rstrip("\\")) for line in block.splitlines())
                p.para(
                    '<para leftIndent="12"><i>' + lines + "</i></para>",
                    size=10,
                    leading=13,
                    space=13,
                    ink=GRAY,
                )
            elif block.startswith("## "):
                p.heading(block[3:])
            elif block.startswith("!["):
                name = re.fullmatch(r"!\[.+\]\(figures/([a-z]+)\.svg\)", block).group(1)
                plate(p, name)
            elif block == "---":
                p.y += 9
            elif block.startswith("*") and not block.startswith("**") and block.endswith("*"):
                p.para(inline(block), size=12, leading=15, space=10)
            else:
                p.para(inline(block))
        print(f"Sheet {index + 1} ends at {p.y:.1f} pt")
        p.end()
    p.c.save()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE / "when-again.pdf")
    build(parser.parse_args().output)
