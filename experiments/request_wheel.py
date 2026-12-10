"""A single-owner rational wheel. Only non-None deliveries enter the public record."""
import json
from dataclasses import dataclass, replace
from enum import Enum
from fractions import Fraction as Q
from typing import Optional

HALF = Q(1, 2)


class Stage(Enum):
    IDLE = "idle"
    MOVING = "moving"
    TICK_DUE = "tick due"
    TICK_DELIVERED = "tick delivered"
    COMPLETE_DUE = "completion due"


@dataclass(frozen=True)
class Snapshot:
    cycles: int
    phase: Q
    pending: Q = Q(0)
    request: Optional[Q] = None
    stage: Stage = Stage.IDLE

    @property
    def inward(self):
        return self.phase >= HALF

    @property
    def position(self):
        return 1 - self.phase if self.inward else self.phase

    @property
    def accounted(self):
        return self.cycles + self.phase + self.pending


def rational(value):
    if not isinstance(value, (int, Q)):
        raise TypeError("an integer or exact Fraction is required")
    return Q(value)


def pack_rational(value):
    # Power-of-two bases have no decimal conversion ceiling for large exact integers.
    return [hex(value.numerator), hex(value.denominator)]


def unpack_rational(parts):
    if isinstance(parts, str):
        return Q(parts)  # Decimal packets from the initial branch implementation.
    numerator, denominator = parts
    return Q(int(numerator, 16), int(denominator, 16))


class Executor:
    """Private executor and driver controls. Transfer consumes this owner's authority."""

    def __init__(self, phase=0, cycles=0):
        phase = rational(phase)
        if not 0 <= phase < 1 or not isinstance(cycles, int) or cycles < 0:
            raise ValueError("invalid initial wheel position")
        self._state = Snapshot(cycles, phase)

    def inspect(self):
        if self._state is None:
            raise RuntimeError("owner suspended by transfer")
        return self._state

    def _require(self, *stages):
        state = self.inspect()
        if state.stage not in stages:
            raise RuntimeError("act unavailable in " + state.stage.value)
        return state

    def accept(self, credit):
        state = self._require(Stage.IDLE)
        credit = rational(credit)
        if credit < 0:
            raise ValueError("negative credit")
        self._state = replace(state, request=credit, pending=credit, stage=Stage.MOVING)

    def move(self):
        state = self._require(Stage.MOVING)
        gate = Q(1) if state.inward else HALF
        end = state.phase + state.pending
        if end < gate:
            self._state = replace(state, phase=end, pending=Q(0), stage=Stage.COMPLETE_DUE)
        elif state.inward:
            self._state = replace(state, cycles=state.cycles + 1, phase=Q(0),
                                  pending=end - gate, stage=Stage.TICK_DUE)
        else:
            self._state = replace(state, phase=HALF, pending=end - gate)

    def deliver(self):
        state = self._require(Stage.TICK_DUE, Stage.COMPLETE_DUE)
        if state.stage == Stage.TICK_DUE:
            self._state = replace(state, stage=Stage.TICK_DELIVERED)
            return "tick"
        self._state = replace(state, request=None, stage=Stage.IDLE)
        return "complete"

    def resume(self):
        state = self._require(Stage.TICK_DELIVERED)
        self._state = replace(state, stage=Stage.MOVING)

    def step(self):
        """Private fair driver's next act. A silent act adds nothing to the record."""
        stage = self.inspect().stage
        if stage == Stage.MOVING:
            self.move()
        elif stage == Stage.TICK_DELIVERED:
            self.resume()
        elif stage in (Stage.TICK_DUE, Stage.COMPLETE_DUE):
            return self.deliver()
        else:
            raise RuntimeError("no active request")
        return None

    def export(self):
        """Export a trusted private packet and suspend this owner, even when idle."""
        s = self.inspect()
        instruction = None if s.request is None else pack_rational(s.request)
        packet = json.dumps([hex(s.cycles), pack_rational(s.position), s.inward,
                             pack_rational(s.pending), instruction, s.stage.value])
        self._state = None
        return packet.encode("ascii")

    @classmethod
    def restore(cls, packet):
        """The recipient consumes the packet once under the single-owner protocol."""
        cycles, position, inward, pending, request, stage = json.loads(packet)
        cycles = int(cycles, 16) if isinstance(cycles, str) else cycles
        position = unpack_rational(position)
        phase = 1 - position if inward else position
        owner = cls(phase, cycles)
        owner._state = Snapshot(cycles, phase, unpack_rational(pending),
                                None if request is None else unpack_rational(request), Stage(stage))
        return owner


def remaining_deliveries(executor):
    """Run the current owner to acknowledgement, including after authorized transfer."""
    if executor.inspect().stage == Stage.IDLE:
        return
    while True:
        event = executor.step()
        if event is not None:
            yield event
            if event == "complete":
                return


def request(executor, credit):
    """Public port. Accept now, then yield each delivery when the driver reaches it."""
    executor.accept(credit)
    return remaining_deliveries(executor)


@dataclass(frozen=True)
class HomeCompletion:
    home: bool


def remaining_home_deliveries(executor):
    """Sample exact home at acknowledgement, with no intervening scheduler act."""
    for event in remaining_deliveries(executor):
        if event == "complete":
            yield HomeCompletion(executor.inspect().phase == 0)
        else:
            yield event


def home_request(executor, credit):
    executor.accept(credit)
    return remaining_home_deliveries(executor)


if __name__ == "__main__":
    wheel = Executor()
    for n in range(1, 4):
        tuple(request(wheel, Q(1, n)))
    wheel.accept(Q(1, 4))
    while wheel.inspect().stage != Stage.TICK_DUE:
        wheel.step()
    print("private at issuance", wheel.inspect())
    wheel = Executor.restore(wheel.export())
    while wheel.inspect().stage != Stage.IDLE:
        delivery = wheel.step()
        if delivery is not None:
            print("delivered", delivery)
    print("private after acknowledgement", wheel.inspect())
