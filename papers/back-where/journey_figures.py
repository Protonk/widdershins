"""The finger exercise and the same twelve journeys before and after joining the edges."""

from math import cos, pi, sin

from figures import Figure, GRAY, GREEN, INK, LIGHT, RUST, WHITE, circle_point, interp, num
from experiments.dial_pauses import FOUR, SEAM, SIX, TICK, delivered_positions


def finger_marks():
    f = Figure("A dial without a hand and a triangular rim marked in twelfths", 120)
    x, y, rad = 120, 51, 32
    f.dot((x, y), rad, WHITE, LIGHT)
    for k in range(12):
        f.dot(circle_point(x, y, rad, k / 12), 2.4, RUST if k == 0 else GREEN)
        tx, ty = circle_point(x, y, rad + 13, k / 12)
        f.text(tx, ty + 3.5, k, 10, INK, bold=k == 0)
    A, B, C = (385, 17), (464, 77), (307, 77)
    for start, end, credit in ((A, B, 6), (B, C, 4), (C, A, 2)):
        f.line(start, end, GREEN, 1.2)
        for i in range(1, credit):
            f.dot(interp(start, end, i / credit), 2.5, WHITE, GREEN)
        f.arrow(interp(start, end, 0.10), interp(start, end, 0.15), GREEN, 1.3, 4.5)
        f.dot(start, 4, GREEN)
    f.text(A[0], 10, "0 / 12", 11, INK, bold=True)
    f.text(B[0], 96, "6", 11, INK, bold=True)
    f.text(C[0], 96, "10", 11, INK, bold=True)
    center = (385, 57)
    f.arrow(center, interp(center, A, 0.91), GRAY, 0.95, 5)
    f.dot(center, 2.3, GRAY)
    f.text(center[0] + 6, center[1] + 2, "h", 10.5, GRAY, "start")
    f.text(x, 116, "Dial hand", 11, INK)
    f.text(center[0], 116, "Credit spent on the rim", 11, INK)
    return f


def flat(f, left, top, step, pitch, marks, prefix):
    """Place each mark by its two measured coordinates, with a rightward rim and upward h."""

    def point(p, h):
        return left + step * p, top + pitch * (12 - h)

    active = {m.row for m in marks}
    for h in range(1, 13):
        f.line(
            point(0, h),
            point(12, h),
            GREEN if prefix == "seam" and h in active else LIGHT,
            1.4 if prefix == "seam" and h in active else 0.6,
        )
        color = INK if h in active else GRAY
        label = f.text(
            left - 6, point(0, h)[1] + 2.9, "12 ≡ 0" if h == 12 else h, 8.7, color, "end", h in active
        )
        label.set("data-h-axis", prefix)
        if prefix != "seam" and h not in active:
            tx, ty = point(0, h)
            f.line((tx - (32 if h == 12 else 16), ty), (tx - 4, ty), GRAY, 0.85)
    bottom = 0 if prefix == "seam" else 1
    if bottom == 0:
        f.line(point(0, 0), point(12, 0), LIGHT, 0.7)
        f.text(left - 6, point(0, 0)[1] + 2.9, "0", 8.7, GRAY, "end")
    for p in (0, 6, 10, 12):
        f.line(point(p, bottom), point(p, 12), GRAY if p in (0, 12) else LIGHT, 0.85)
        x, y = point(p, bottom)
        f.text(x, y + 14, p, 9, INK).set("data-p-axis", prefix)
    f.line(point(bottom, bottom), point(12, 12), RUST, 1)
    if bottom == 0:
        for p in (0, 12):
            f.dot(point(p, 0), 1.8, WHITE, RUST)
    # The left seam also has a home point on row 12, at departure.
    for p, h in [(0, 12)] + [(h, h) for h in range(1, 13)]:
        x, y = point(p, h)
        f.add(
            "circle",
            cx=x,
            cy=y,
            r=1.8,
            fill=WHITE,
            stroke=RUST,
            stroke_width=0.85,
            data_home=h,
            data_p=p,
            data_panel=prefix,
        )
    for m in marks:
        x, y = point(int(m.spent), m.row)
        f.add(
            "circle",
            cx=x,
            cy=y,
            r=3,
            fill=GREEN,
            stroke=WHITE,
            stroke_width=0.7,
            data_panel=prefix,
            data_h=m.row,
            data_p=int(m.spent),
            data_a=int(m.dial),
        )
        if prefix == "seam":
            f.dot(point(0, m.row), 2.6, WHITE, GREEN)
    return point


def pause_strips():
    f = Figure("One strip per journey, filtered at three successive deliveries", 157)
    at = delivered_positions()
    for i, (label, name, prefix) in enumerate(
        (("Six ends away", "six", SIX), ("Tick", "tick", TICK), ("Four ends away", "four", FOUR))
    ):
        left = i * 174 + 31
        f.text(left + 59, 12, label, 12, GREEN, bold=True)
        flat(f, left, 28, 10.8, 10, at[prefix], name)
    return f


def folded(f, marks):
    """Orthographic wire drawing. Dash the portions of each curve facing away."""
    center = (394, 92)
    major, minor = 79, 27
    tilt = 0.63

    def project(p, h):
        theta, phi = 2 * pi * p / 12, 2 * pi * (h - 4) / 12
        radius = major + minor * cos(phi)
        x = center[0] + radius * cos(theta)
        y = center[1] - radius * sin(theta) * sin(tilt) - minor * sin(phi) * cos(tilt)
        facing = -cos(phi) * sin(theta) * cos(tilt) + sin(phi) * sin(tilt)
        return (x, y), facing

    def curve(at, color, width, front):
        sections = []
        points = []
        for i in range(145):
            pt, facing = project(*at(i / 12))
            if i and (facing >= 0) != previous:
                points.append(pt)
                if previous == front:
                    sections.append(points)
                points = []
            points.append(pt)
            previous = facing >= 0
        if previous == front:
            sections.append(points)
        for segment in sections:
            if len(segment) >= 2:
                path = "M " + " L ".join(f"{num(x)} {num(y)}" for x, y in segment)
                attrs = {} if front else {"stroke_dasharray": "2.1 2"}
                f.add(
                    "path",
                    d=path,
                    stroke=color,
                    fill="none",
                    stroke_width=width if front else width * 0.75,
                    **attrs,
                )

    active = {m.row for m in marks}
    for front in (False, True):
        for h in range(1, 13):
            curve(
                lambda t: (t, h), GREEN if h in active else LIGHT, 1.35 if h in active else 0.77, front
            )
        for p in (0, 6, 10):
            curve(lambda t: (p, t), INK, 1.2, front)
        curve(lambda t: (t, t), RUST, 1.7, front)
    for h in range(1, 13):
        pos, _ = project(h, h)
        f.add(
            "circle",
            cx=pos[0],
            cy=pos[1],
            r=1.9,
            fill=WHITE,
            stroke=RUST,
            stroke_width=0.9,
            data_home=h,
            data_p=h,
            data_panel="fold",
        )
    for m in marks:
        (x, y), _ = project(3, m.row)
        f.rect(x - 4.7, y - 4.7, 9.4, 9, WHITE)
        f.text(x, y + 3.1, m.row, 9, GREEN, bold=True).set("data-row-label", "fold")
    for p, label, where, align in (
        (0, "0 / 12", (511, 46), "end"),
        (6, "6", (278, 57), "end"),
        (10, "10", (472, 163), "start"),
    ):
        anchor, _ = project(p, 4 if p != 10 else 3)
        f.line(anchor, where, GRAY, 0.8)
        f.dot(anchor, 2.1, INK)
        f.text(where[0], where[1] - 3 if p != 10 else where[1] + 8, label, 10, INK, align, True)
    # Arrowheads show the two independent positive directions in both views.
    for start, finish, color in (((3.1, 12), (3.4, 12), GREEN), ((0, 6.2), (0, 6.65), INK)):
        f.arrow(project(*start)[0], project(*finish)[0], color, 1.3, 5.4)


def joined_strips():
    f = Figure("The same rows, three rim corners and home diagonal on the joined surface", 193)
    at = delivered_positions()
    point = flat(f, 40, 22, 16.5, 11.5, at[SEAM], "seam")
    f.arrow(point(1.8, 12), point(2.6, 12), GREEN, 1.2, 5)
    f.arrow(point(0, 4.4), point(0, 5.3), INK, 1.2, 5)
    f.text(40, 9, "h", 10, GRAY, bold=True)
    f.text(250, 174, "p", 10, GRAY, "start", True)
    folded(f, at[SEAM])
    f.text(139, 191, "Across the rim  ·  up through settings", 10.3, GRAY)
    f.text(394, 191, "Same three corners and twelve rows", 10.3, GRAY)
    return f
