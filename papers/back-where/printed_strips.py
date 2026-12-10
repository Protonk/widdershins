"""Recover the strip coordinates and visible ink from the supplied PDF with Poppler."""

from collections import Counter
from math import cos, isclose, pi, sin
import re
import subprocess
from xml.etree import ElementTree as ET

from experiments.dial_pauses import FOUR, SEAM, SIX, TICK, delivered_positions


GREEN, RUST, WHITE = (33, 100, 87), (171, 70, 39), (255, 255, 255)
NUMBER = r"[-+]?(?:\d*\.)?\d+(?:[eE][-+]?\d+)?"


def rgb(value):
    if not value.startswith("rgb("):
        return None
    factor = 2.55 if "%" in value else 1
    return tuple(round(float(n) * factor) for n in re.findall(NUMBER, value))


def round_marks(svg):
    for path in svg.findall(".//{*}path"):
        attrs = dict(path.attrib)
        # Cairo versions serialize paint as either presentation attributes or CSS.
        for pair in attrs.get("style", "").split(";"):
            if ":" in pair:
                key, value = pair.split(":", 1)
                attrs[key.strip()] = value.strip()
        fill, stroke = (rgb(attrs.get(k, "").strip()) for k in ("fill", "stroke"))
        d = attrs["d"]
        if (fill, stroke) not in ((GREEN, WHITE), (WHITE, RUST), (WHITE, GREEN)) or d.count("C") != 4:
            continue
        a, b, c, e, tx, ty = map(float, re.findall(NUMBER, attrs.get("transform", "1 0 0 1 0 0")))
        coords = list(map(float, re.findall(NUMBER, d)))
        pts = [(a * x + c * y + tx, b * x + e * y + ty) for x, y in zip(coords[::2], coords[1::2])]
        xs, ys = zip(*pts)
        width, height = max(xs) - min(xs), max(ys) - min(ys)
        assert abs(width - height) < 0.03
        yield fill, stroke, (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, width / 2


def check_strip_page(pdf, page_number, prefixes):
    def render(program, *opts):
        n = str(page_number)
        command = [program, "-f", n, "-l", n, *opts, str(pdf)]
        if program != "pdftoppm":
            command.append("-")
        return subprocess.check_output(command)

    vector = list(round_marks(ET.fromstring(render("pdftocairo", "-svg"))))
    words = []
    for w in ET.fromstring(render("pdftotext", "-bbox")).findall(".//{*}word"):
        x = (float(w.get("xMin")) + float(w.get("xMax"))) / 2
        y = (float(w.get("yMin")) + float(w.get("yMax"))) / 2
        words.append((w.text, x, y))
    # Each strip starts its horizontal axis with a printed 0, 6, 10, 12.
    axes = []
    for label, left, baseline in words:
        if label != "0":
            continue
        row = sorted((x, t) for t, x, y in words if x >= left and abs(y - baseline) < 0.2)
        if [t for x, t in row[:4]] == ["0", "6", "10", "12"]:
            step = (row[3][0] - left) / 12
            assert all(abs(x - left - int(t) * step) < 0.15 for x, t in row[:4])
            axes.append((left, step, baseline))
    axes.sort()
    assert len(axes) == len(prefixes)

    magic, dimensions, depth, image = render("pdftoppm", "-singlefile", "-r", "144").split(b"\n", 3)
    width, height = map(int, dimensions.split())
    assert magic == b"P6" and depth == b"255" and len(image) == width * height * 3
    marks = delivered_positions()
    all_dots = [(x, y, r) for fill, stroke, x, y, r in vector if (fill, stroke) == (GREEN, WHITE)]
    rings = [(x, y) for fill, stroke, x, y, r in vector if (fill, stroke) == (WHITE, RUST)]
    assert len(all_dots) == sum(len(marks[k]) for k in prefixes)
    for prefix, (left, step, baseline) in zip(prefixes, axes):
        axis_rows = {
            int(t): y
            for t, x, y in words
            if t.isdecimal()
            and 1 <= int(t) <= 11
            and left - 14 < x < left - 3
            and baseline - 150 < y < baseline
        }
        assert len(axis_rows) == 11
        pitch = (axis_rows[1] - axis_rows[11]) / 10
        (y1,) = [
            y for x, y in rings if abs(x - left - step) < 0.1 and abs(y - axis_rows[1]) < pitch / 3
        ]
        assert all(abs(y - (y1 - (h - 1) * pitch)) < pitch / 4 for h, y in axis_rows.items())

        def locate(points):
            found = []
            for x, y in points:
                if left - 0.15 <= x <= left + 12 * step + 0.15:
                    p, h = (x - left) / step, 1 + (y1 - y) / pitch
                    assert abs(p - round(p)) < 0.025 and abs(h - round(h)) < 0.025
                    found.append((round(p), round(h)))
            return Counter(found)

        expected = Counter((m.spent, m.row) for m in marks[prefix])
        assert locate([(x, y) for x, y, r in all_dots]) == expected, (
            "printed survivor dots differ from deliveries"
        )
        homes = [(0, 12)] + [(h, h) for h in range(1, 13)]
        if prefix == SEAM:
            homes += [(0, 0), (12, 0)]
            left_copies = [(x, y) for f, s, x, y, r in vector if (f, s) == (WHITE, GREEN)]
            assert locate(left_copies) == Counter((0, h) for p, h in expected)
            # The fold sits alongside this calibrated flat strip in the same drawing.
            scale = step / 16.5
            dx, dy = left - 40 * scale, y1 - (22 + 11 * 11.5) * scale
            folded = [(x, y) for x, y in rings if x > left + 12 * step + 0.15]
            assert len(folded) == 12

            def project(p, h):
                theta, phi = 2 * pi * p / 12, 2 * pi * (h - 4) / 12
                radius = 79 + 27 * cos(phi)
                return (
                    dx + scale * (394 + radius * cos(theta)),
                    dy + scale * (92 - radius * sin(theta) * sin(0.63) - 27 * sin(phi) * cos(0.63)),
                )

            for h in range(1, 13):
                x, y = project(h, h)
                assert sum(abs(px - x) < 0.15 and abs(py - y) < 0.15 for px, py in folded) == 1
            for _, h in expected:
                x, y = project(3, h)
                assert any(t == str(h) and abs(wx - x) < 0.3 and abs(wy - y) < 2 for t, wx, wy in words)
        assert locate(rings) == Counter(homes)
        for p, h in expected:
            x, y = left + p * step, y1 - (h - 1) * pitch
            offset = 3 * (int(2 * y) * width + int(2 * x))
            assert tuple(image[offset : offset + 3]) == GREEN, (
                "survivor dot is covered in the rendered PDF"
            )
    assert all(isclose(r, all_dots[0][2], abs_tol=0.02) for x, y, r in all_dots)


def check_printed_strips(pdf):
    check_strip_page(pdf, 7, (SIX, TICK, FOUR))
    check_strip_page(pdf, 8, (SEAM,))
