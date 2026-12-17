"""When, Again? Two private slips, one outstanding report at a time.

Letter pairs always list Alice first. The simulator can see both slips.
A guest sees the opening, her own slip and her own sent and received letters.
"""

from dataclasses import dataclass
from fractions import Fraction
from itertools import permutations, product
from typing import Optional

SEATS = "ABC"
PLACES = tuple(map("".join, permutations(SEATS, 2)))
SLIPS = tuple(product(*(SEATS.replace(other, "") for other in SEATS)))
FIRST = ("B", "C", "A")
AMENDED = ("B", "AC", "A")
FIDGET = (("B", "", "A"), ("B", "C", "AB"))


def content(slip, own, other):
    return own in slip[SEATS.index(other)]


def approvals(slips, pair):
    return tuple(content(slips[i], pair[i], pair[1 - i]) for i in (0, 1))


def covers(slips):
    return all(any(approvals(slips, p)) for p in PLACES)


def legal_pairs():
    return [s for s in product(SLIPS, repeat=2) if covers(s)]


@dataclass(frozen=True)
class Guest:
    slip: tuple
    own: str
    other: str
    armed: bool = False
    rings: int = 0
    letters: str = ""

    def objection(self):
        # The bell and the delivery queue have no say in this decision.
        return not content(self.slip, self.own, self.other)

    def vacant(self):
        (empty,) = set(SEATS) - {self.own, self.other}
        return empty

    def knock(self):
        """A delivered knock supplies no seat label."""
        return self.hear(self.vacant())

    def move(self):
        if not self.objection():
            raise ValueError("no permission to move")
        empty = self.vacant()
        return Guest(self.slip, empty, self.other, True, self.rings, self.letters + empty)

    def hear(self, place):
        if place in (self.own, self.other):
            raise ValueError("expected a new place")
        return Guest(
            self.slip, self.own, place, False, self.rings + int(self.armed), self.letters + place
        )


@dataclass(frozen=True)
class Table:
    guests: tuple
    sender: Optional[int] = None

    @classmethod
    def open(cls, pair="AB", slips=(FIRST, FIRST)):
        if pair not in PLACES:
            raise ValueError("give the guests different seats")
        return cls(tuple(Guest(slips[i], pair[i], pair[1 - i]) for i in (0, 1)))

    @property
    def seats(self):
        return "".join(g.own for g in self.guests)

    @property
    def bells(self):
        return tuple(g.rings for g in self.guests)

    def movers(self):
        return tuple(i for i, g in enumerate(self.guests) if g.objection())

    def send(self):
        (i,) = self.movers()
        # This replay stores at most one letter in flight. For the original
        # and amended slips the guests' own tests already preclude a second.
        if self.sender is not None:
            raise ValueError("a second report would require a queue")
        guests = list(self.guests)
        guests[i] = guests[i].move()
        return Table(tuple(guests), i)

    def deliver(self):
        if self.sender is None:
            raise ValueError("no report in flight")
        guests = list(self.guests)
        i = 1 - self.sender
        guests[i] = guests[i].hear(guests[self.sender].own)
        return Table(tuple(guests))


def replay(table, changes):
    """One delivery between moves. On the blank slip this is a chosen schedule."""
    yield table
    for _ in range(changes):
        if not table.movers():
            break
        table = table.send()
        yield table
        table = table.deliver()
        yield table


def lap(denominator):
    """Maximal strokes with closed arcs of 1/(2k) turns, initially touching.

    The lifts never differ by more than the arc width. A stationary tip and
    linear interpolation of the other keep the whole stroke inside this band.
    """
    if not isinstance(denominator, int) or denominator < 4 or denominator % 2:
        raise ValueError("use even denominators of at least four")
    width = Fraction(1, denominator)
    hands = [-width, Fraction(0)]
    for table in replay(Table.open(), denominator):
        if table.sender is not None:
            i = table.sender
            hands[i] = hands[1 - i] + width
        yield table, tuple(hands)


if __name__ == "__main__":
    print("Pairs keeping the promise:", legal_pairs())
    for slip in [FIRST, AMENDED]:
        print("Alice accepts", slip, "opposite A, B, C respectively")
        for t in replay(Table.open("CB", (slip, FIRST)), 6):
            stage = "delivered" if t.sender is None else "in flight"
            print(t.seats, stage, t.bells, "Dido writes", t.guests[1].letters)
    print("Blank and double entry, with prompt deliveries")
    for t in replay(Table.open("AB", FIDGET), 4):
        if t.sender is None:
            print(t.seats, t.bells)
    for n in (8, 12, 80):
        (sent, _), (heard, _) = list(lap(n))[-2:]
        print("arc 1/%d" % n, heard.seats, "at last stroke", sent.bells, "on delivery", heard.bells)
