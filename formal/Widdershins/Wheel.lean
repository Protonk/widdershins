import Mathlib.Data.Rat.Floor
import Mathlib.Tactic.Linarith

namespace Widdershins.Wheel

def Phase (s : ℚ) : Prop := 0 ≤ s ∧ s < 1

inductive State where
  | idle (j : ℕ) (s : ℚ)
  | moving (j : ℕ) (s c : ℚ)
  | tickDue (j : ℕ) (c : ℚ)
  | ticked (j : ℕ) (c : ℚ)
  | ackDue (j : ℕ) (s : ℚ)
  deriving DecidableEq, Repr

inductive Event where
  | tick | complete
  deriving DecidableEq, Repr

def gate (s : ℚ) : ℚ := if s < 1/2 then 1/2 else 1

/-- The driver's primitive acts on a single accepted instruction. Only deliveries emit. -/
inductive Step : State → Option Event → State → Prop where
  | exhaust {j s c} (h : s+c < gate s) :
      Step (.moving j s c) none (.ackDue j (s+c))
  | reverse {j s c} (outward : s < 1/2) (hit : 1/2 ≤ s+c) :
      Step (.moving j s c) none (.moving j (1/2) (s+c-1/2))
  | issue {j s c} (inward : 1/2 ≤ s) (hit : 1 ≤ s+c) :
      Step (.moving j s c) none (.tickDue (j+1) (s+c-1))
  | deliverTick {j c} : Step (.tickDue j c) (some .tick) (.ticked j c)
  | resume {j c} : Step (.ticked j c) none (.moving j 0 c)
  | deliverAck {j s} : Step (.ackDue j s) (some .complete) (.idle j s)

inductive Runs : State → List Event → State → Prop where
  | stop (a) : Runs a [] a
  | cons {a b f e es} (act : Step a e b) (tail : Runs b es f) :
      Runs a (e.toList ++ es) f

inductive Stage where
  | idle | moving | tickDue | ticked | ackDue
  deriving DecidableEq

/-- Wire fields are values. The original instruction label is inert during its execution. -/
structure Packet where
  stage : Stage
  cycles : ℕ
  position : ℚ
  inward : Bool
  pending : ℚ
  instruction : Option ℚ

def pack (order : Option ℚ) (state : State) : Packet :=
  let raw (mode : Stage) (j : ℕ) (s c : ℚ) : Packet :=
    ⟨mode, j, if s < 1/2 then s else 1-s, decide (1/2 ≤ s), c, order⟩
  match state with
  | .idle j s => raw .idle j s 0
  | .moving j s c => raw .moving j s c
  | .tickDue j c => raw .tickDue j 0 c
  | .ticked j c => raw .ticked j 0 c
  | .ackDue j s => raw .ackDue j s 0

def unpack (p : Packet) : Option ℚ × State :=
  let s := if p.inward then 1-p.position else p.position
  (p.instruction, match p.stage with
    | .idle => .idle p.cycles s
    | .moving => .moving p.cycles s p.pending
    | .tickDue => .tickDue p.cycles p.pending
    | .ticked => .ticked p.cycles p.pending
    | .ackDue => .ackDue p.cycles s)

theorem unpack_pack (order : Option ℚ) (st : State) : unpack (pack order st) = (order, st) := by
  cases st <;> simp [pack, unpack] <;> split_ifs <;> first | rfl | linarith

/-- Same suffixes, including their final private states, for every cut and public word. -/
theorem handoff (order : Option ℚ) (st fin : State) (events : List Event) :
    Runs (unpack (pack order st)).2 events fin ↔ Runs st events fin := by rw [unpack_pack]

end Widdershins.Wheel
