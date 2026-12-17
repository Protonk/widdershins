"""When, Again? Sheets 8–9. Positive lengths at one common speed.
The simulation schedules events. The listener gets sets of open doors only.
"""

from itertools import product

try:
    from .seating import legal_pairs
except ImportError:  # direct invocation
    from seating import legal_pairs


def arrivals(a, b, c):
    """Straight length a, detour lengths b and c. The first return is echoed once."""
    if min(a, b, c) <= 0 or 2*max(a, b, c) >= a+b+c:
        raise ValueError("Need a nondegenerate triangle")
    at = {}
    for t, door in [(a, "A"), (3*a, "A"), (b+c, "B")]:
        at.setdefault(t, set()).add(door)
    return tuple(frozenset(at[t]) for t in sorted(at))


def bell(events):
    """Arm on the first, issue once on the second, ignore any later arrival."""
    first, second = next(events), next(events)
    if first != {"A"}:
        raise ValueError("The first arrival must be direct")
    return {frozenset("A"): "B", frozenset("B"): "C", frozenset("AB"): "="}[second]


def copy_letter(letter):
    """Dido sends one seat name. Each fills her own slip from the common promise."""
    if letter not in ("B", "C"):
        raise ValueError("A tie does not select a circuit")
    return ("B", "C", "A") if letter == "B" else ("C", "A", "B")


def check(limit=30):
    legal = legal_pairs()
    assert len(legal) == 2
    for letter in ("B", "C"):
        assert [p for p in legal if p[1][0] == letter] == [(copy_letter(letter),)*2]
    tried = 0
    for a, b, c in product(range(1, limit+1), repeat=3):
        if 2*max(a, b, c) >= a+b+c:
            continue
        first_wait, second_wait = 2*a, b+c-a
        answer = bell(iter(arrivals(a, b, c)))
        assert answer == ("B" if second_wait > first_wait else
                          "C" if second_wait < first_wait else "=")
        tried += 1
    return tried


if __name__ == "__main__":
    for a, b, c in ((3, 4, 6), (4, 3, 6), (2, 3, 3)):
        events = arrivals(a, b, c)
        print(a, b, c, ["".join(sorted(e)) for e in events], bell(iter(events)))
    print(check(), "integer triangles with sides through 30.")
