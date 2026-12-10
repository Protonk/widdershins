"""All twelve 6,4,2 journeys, sampled immediately after each public delivery."""

from dataclasses import dataclass
from fractions import Fraction as Q

if __package__:
    from .closed_diagrams import FIRST
    from .request_wheel import Executor, HomeCompletion, Stage, home_request
else:
    from closed_diagrams import FIRST
    from request_wheel import Executor, HomeCompletion, Stage, home_request


SIX = (HomeCompletion(False),)
TICK = SIX + ("tick",)
FOUR = TICK + (HomeCompletion(False),)
SEAM = FOUR + (HomeCompletion(False),)


@dataclass(frozen=True)
class Mark:
    row: int  # Display the residue zero at the first positive return, h = 12.
    spent: Q  # Unrolled rim coordinate p, in twelfths.
    dial: Q
    pending: Q
    stage: Stage


def delivered_positions():
    """Key by the entire delivered prefix. Only the trace harness can examine a Mark."""
    positions = {}
    for row in range(1, 13):
        machine = Executor(Q((-row) % 12, 12))
        prefix = ()
        admitted = 0

        def sample():
            snapshot = machine.inspect()
            pending = 12 * snapshot.pending
            mark = Mark(row, admitted - pending, 12 * snapshot.phase, pending, snapshot.stage)
            positions.setdefault(prefix, []).append(mark)

        sample()
        for k in FIRST:
            admitted += k
            for event in home_request(machine, Q(k, 12)):
                prefix += (event,)
                sample()  # Capture the tick before the generator is resumed, even when pending = 0.
    return positions


if __name__ == "__main__":
    at = delivered_positions()
    for prefix in ((), SIX, TICK, FOUR, SEAM):
        print(prefix, [(m.row, int(m.spent), int(m.dial), int(m.pending)) for m in at[prefix]])
