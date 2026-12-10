"""A faulty wheel that posts completion after discarding outstanding credit."""
import json
from dataclasses import replace
from fractions import Fraction as Q

if __package__:
    from .request_wheel import Executor, Stage, pack_rational, request, unpack_rational
else:
    from request_wheel import Executor, Stage, pack_rational, request, unpack_rational


class DiscardingControl(Executor):
    def __init__(self, phase=0, cycles=0):
        super().__init__(phase, cycles)
        self.loss = Q(0)

    def move(self):
        super().move()
        state = self.inspect()
        if state.stage == Stage.TICK_DUE:
            self.loss += state.pending
            self._state = replace(state, pending=Q(0))

    def export(self):
        motion = super().export()
        return json.dumps([motion.decode("ascii"), pack_rational(self.loss)]).encode("ascii")

    @classmethod
    def restore(cls, packet):
        motion, loss = json.loads(packet)
        new_owner = super().restore(motion)
        new_owner.loss = unpack_rational(loss)
        return new_owner


def harmonic_audit(machine, terms):
    """Private input counter. The bare listener gets only unindexed ticks."""
    indices = []
    for n in range(1, terms + 1):
        for event in request(machine, Q(1, n)):
            if event == "tick":
                indices.append(n)
    return indices


if __name__ == "__main__":
    for kind in (Executor, DiscardingControl):
        print(kind.__name__, "first four audit indices", harmonic_audit(kind(), 34)[:4])
        machine = kind()
        harmonic_audit(machine, 4)
        print("issued request 11/12; public response", tuple(request(machine, Q(11, 12))))
