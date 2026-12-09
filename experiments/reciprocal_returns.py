"""Two excursions, their private motions, and three delivery policies."""
from dataclasses import dataclass
from fractions import Fraction


@dataclass(frozen=True)
class Motion:
    position: Fraction
    phase: str
    action: str
    visited_two: bool


@dataclass
class ReturnClock:
    position: Fraction = Fraction(0)
    phase: str = "home"
    cycles: int = 0
    moves: int = 0
    visited_two: bool = False

    def move(self, target, *, reverse=False):
        target = Fraction(target)
        if self.phase in ("home", "out") and target > self.position:
            self.phase = "back" if reverse else "out"
            action = "turn" if reverse else "out"
        elif self.phase == "back" and 0 <= target < self.position and not reverse:
            action = "in"
            if target == 0:
                self.phase = "pending"
                self.cycles += 1
                action = "return"
        else:
            raise ValueError("move must follow the armed excursion")
        self.position = target
        self.moves += 1
        self.visited_two |= target == 2
        return Motion(target, self.phase, action, self.visited_two)

    def issue(self):
        if self.phase == "pending":
            self.phase = "home"
            return ("tick",)
        return None


def excursion(height, *, refined=False):
    if height not in (1, 2):
        raise ValueError("the two legal turnaround stations are 1 and 2")
    half = Fraction(height, 2)
    route = (half, height, half, 0) if refined else (height, 0)
    clock = ReturnClock()
    history = []
    for target in route:
        motion = clock.move(target, reverse=(target == height))
        history.append((motion, clock.issue()))
    return history, (clock.position, clock.cycles, clock.moves)


def listen(history, channel="return"):
    """Return only delivered events. A blank is itself an event."""
    if channel not in ("return", "flag", "legs", "blanks"):
        raise ValueError("unknown channel")
    record = []
    for motion, event in history:
        if event:
            record.append(event + (motion.visited_two,) if channel == "flag" else event)
        elif channel == "legs":
            record.append((motion.action, motion.position))
        elif channel == "blanks":
            record.append(("blank",))
    return tuple(record)


if __name__ == "__main__":
    for height in (1, 2):
        for refined in (False, True):
            history, display = excursion(height, refined=refined)
            print([str(m.position) for m, _ in history], "display", display)
            for channel in ("return", "flag", "legs"):
                print(" ", channel, listen(history, channel))
