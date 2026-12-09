"""Direct similarities in an oriented plane, using exact rational coefficients."""
from dataclasses import dataclass
from fractions import Fraction


@dataclass(frozen=True)
class Point:
    # The Cartesian coordinates are (x, v * sqrt(d)) in Plane(d).
    x: Fraction
    v: Fraction

    def __add__(self, other):
        return Point(self.x + other.x, self.v + other.v)

    def __sub__(self, other):
        return Point(self.x - other.x, self.v - other.v)


def point(x, v):
    return Point(Fraction(x), Fraction(v))


ZERO, ONE = point(0, 0), point(1, 0)


def determinant(z, w):
    # The omitted positive factor sqrt(d) preserves sign.
    return z.x * w.v - z.v * w.x


@dataclass(frozen=True)
class Plane:
    d: int = 1

    def __post_init__(self):
        if self.d <= 0:
            raise ValueError("the imaginary basis length must be positive")

    def times(self, z, w):
        return Point(z.x * w.x - self.d * z.v * w.v, z.x * w.v + z.v * w.x)

    def norm_squared(self, z):
        return z.x * z.x + self.d * z.v * z.v

    def divide(self, z, w):
        norm = self.norm_squared(w)
        if not norm:
            raise ZeroDivisionError("coincident source points")
        numerator = self.times(z, Point(w.x, -w.v))
        return point(Fraction(numerator.x, norm), Fraction(numerator.v, norm))

    def comparison(self, a, b, u, v):
        if u == v:
            raise ValueError("distinct target points required")
        q = self.divide(v - u, b - a)
        return Similarity(self, q, u - self.times(q, a))


@dataclass(frozen=True)
class Similarity:
    plane: Plane
    q: Point
    t: Point

    def __call__(self, z):
        return self.plane.times(self.q, z) + self.t

    def after(self, first):
        if self.plane != first.plane:
            raise ValueError("comparisons use different charts")
        return Similarity(self.plane, self.plane.times(self.q, first.q), self(first.t))

    def fixed(self):
        if self.q == ONE:
            raise ValueError("the map has no unique fixed point")
        return self.plane.divide(self.t, ONE - self.q)


def circuit(plane, a, b, c):
    if not determinant(b - a, c - a):
        raise ValueError("three noncollinear labelled stations required")
    return (plane.comparison(a, b, b, c), plane.comparison(b, c, c, a),
            plane.comparison(c, a, a, b))


def first_report(local_map, a, b):
    """Measure the transported directed segment in the receiver's fixed chart."""
    return local_map(b) - local_map(a)


def from_report(plane, a, b, directed_segment):
    c = b + directed_segment
    return tuple(f.fixed() for f in circuit(plane, a, b, c))


def equilateral(mirrored=False):
    # The mirror is conjugation across the x-axis, applied to each labelled point.
    side = -1 if mirrored else 1
    return ONE, point(Fraction(-1, 2), Fraction(side, 2)), point(Fraction(-1, 2), Fraction(-side, 2))


def distances_and_centre(triangle):
    a, b, c = triangle
    plane = Plane(3)
    maps = circuit(plane, a, b, c)
    centre = maps[0].fixed()
    assert all(f(centre) == centre for f in maps)
    return (tuple(plane.norm_squared(w) for w in (b - a, c - b, a - c)), centre)


def observe_side(triangle, centre):
    a, b, _ = triangle
    return determinant(a - centre, b - centre) > 0


def name_next(b_left_of_radius):
    return "B" if b_left_of_radius else "C"


if __name__ == "__main__":
    plane, a, b, c = Plane(), ZERO, ONE, point(0, 1)
    maps = circuit(plane, a, b, c)
    for label, f in zip("ABC", maps):
        print(label, "multiplier", f.q, "translation", f.t, "fixed", f.fixed())
    print("composite", maps[2].after(maps[1]).after(maps[0]))
    print("from the first report", from_report(plane, a, b, first_report(maps[0], a, b)))
    for reflected in (False, True):
        triangle = equilateral(reflected)
        record = distances_and_centre(triangle)
        bit = observe_side(triangle, record[1])
        print("record", record, "extra sighting", bit, "next", name_next(bit))
