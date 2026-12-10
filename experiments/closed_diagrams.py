"""A covered wheel, matched local tables and the two public departures."""
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations, product
from math import ceil, lcm

if __package__:
    from .predetermined_continuation import Partition
    from .request_wheel import Executor, HomeCompletion, home_request
else:
    from predetermined_continuation import Partition
    from request_wheel import Executor, HomeCompletion, home_request


FIRST = (6, 4, 2)
AT_TWO = (2, 2, 8)
AT_EIGHT = (8, 2, 2)


def closing(total):
    return ceil(total) - total


def local_entry(size, a, k, b):
    """The exponents of x and y in a nonzero V(a,k,b)."""
    ticks, end = divmod(a + k, size)
    if b == end:
        return ticks, b == 0
    return None


def join_tables(size, credits):
    """Multiply three sparse local tables, matching both ends of every spoke."""
    matrices = [
        {(a, b): word for a, b in product(range(size), repeat=2)
         if (word := local_entry(size, a, k, b)) is not None}
        for k in credits
    ]
    counts = Counter()
    first, second, third = matrices
    for (a, b), w in first.items():
        for (start, c), v in second.items():
            if start == b and (c, a) in third:
                counts[w, v, third[c, a]] += 1
    return counts


def interior_table(size, credits):
    """Rim readings come from public credits. Range over the free inner value."""
    rim = [0]
    for k in credits:
        rim.append((rim[-1] + k) % size)
    if rim[-1]:
        raise ValueError("outer readings must close")
    counts = Counter()
    for h in range(size):
        spokes = [(p - h) % size for p in rim]
        words = tuple(((a + k) // size, b == 0) for a, k, b in zip(spokes, credits, spokes[1:]))
        counts[words] += 1
    return counts


def receive(credits, submit):
    """The only argument with access to Alice is her public submission port."""
    words = []
    for k in credits:
        ticks = 0
        for event in submit(k):
            if event == "tick":
                ticks += 1
            elif isinstance(event, HomeCompletion):
                words.append((ticks, event.home))
                break
            else:
                raise ValueError("unexpected delivery")
        else:
            raise ValueError("missing acknowledgement")
    return tuple(words)


def wheel_table(size, credits):
    counts = Counter()
    for a in range(size):
        machine = Executor(Q(a, size))
        words = receive(credits, lambda k: home_request(machine, Q(k, size)))
        counts[words] += 1
    return counts


def expanded(report):
    leg, home = report
    return tuple((int(i == leg), home and i == leg) for i in range(1, 4))


def compact(words):
    reports = [(i, home) for i, (ticks, home) in enumerate(words, 1) if ticks]
    if len(reports) != 1 or expanded(reports[0]) != words:
        raise ValueError("no such complete lap")
    return reports[0]


def polynomial(counts):
    for record in counts:
        compact(record)
    terms = []
    for i in range(1, 4):
        away, home = (counts[expanded((i, bit))] for bit in (False, True))
        coefficient = "" if home == 1 else str(home)
        terms.append(f"x{i}({away}+{coefficient}y{i})")
    return " + ".join(terms)


def lap_report(a, credits):
    """Independent threshold calculation used to draw up a public lookup table."""
    first, _, last = credits
    if a >= 12 - first:
        return 1, a == 12 - first
    if a >= last:
        return 2, a == last
    return 3, a == 0


def departure(first_report):
    return AT_EIGHT if first_report[0] == 2 else AT_TWO


def decoder_rows():
    for a in range(12):
        one = lap_report(a, FIRST)
        yield one, lap_report(a, departure(one)), a


DECODER = {(one, two): a for one, two, a in decoder_rows()}


def play(submit):
    one = compact(receive(FIRST, submit))
    two = compact(receive(departure(one), submit))
    return one, two, DECODER[one, two]


def fixed_pairs():
    triples = [(a, b - a, 12 - b) for a, b in combinations(range(1, 12), 2)]
    rows = [tuple(lap_report(a, c) for a in range(12)) for c in triples]
    return Counter(len(set(zip(left, right))) for left, right in product(rows, repeat=2))


def closed_partition(n):
    """One left endpoint and one strict midpoint per cell, regardless of grid size."""
    if n < 1:
        raise ValueError("positive harmonic horizon required")
    edges = Partition(n).edges
    size = 2 * lcm(*range(1, n + 1))
    reps = tuple((left, (left + right) / 2) for left, right in zip(edges, edges[1:]))
    assert all((x * size).denominator == 1 for pair in reps for x in pair)
    return size, reps


def sign_moment(size):
    """Sum the outer products of every equally likely sign vector."""
    signs = tuple(product((-1, 1), repeat=size))
    return [[Q(sum(v[i] * v[j] for v in signs), len(signs))
             for j in range(size)] for i in range(size)]


def signed_pairing(matrices):
    """Direct finite sign expectation, for small matrices with exact entries."""
    size = len(matrices[0])
    signs = tuple(product((-1, 1), repeat=size))

    def bilinear(u, matrix, v):
        return sum(x * m * y for x, row in zip(u, matrix) for m, y in zip(row, v))

    a, b, c = matrices
    return Q(sum(bilinear(u, a, v) * bilinear(v, b, w) * bilinear(w, c, u)
                 for u, v, w in product(signs, repeat=3)), len(signs) ** 3)


if __name__ == "__main__":
    print(polynomial(join_tables(12, FIRST)))
    for one, two, a in decoder_rows():
        print(f"{one!s:12} {two!s:12} {a:2}")
    print("fixed-pair counts by number of records", sorted(fixed_pairs().items()))
    for n in (1, 3, 8, 64):
        size, reps = closed_partition(n)
        print(f"N={n} D={size} ordinary={len(reps)} enhanced={2*len(reps)}")
