import Widdershins.Observation

namespace Widdershins.Returns

abbrev Board := Frame Nat Bool Nat  -- station, armed latch, completed cycles

def home (cycles : Nat) : Board := ⟨0, false, cycles⟩
def apex (station cycles : Nat) : Board := ⟨station, true, cycles⟩

inductive Move : Board → Option Unit → Board → Prop where
  | depart (s c : Nat) (allowed : s = 1 ∨ s = 2) : Move (home c) none (apex s c)
  | back (s c : Nat) : Move (apex s c) (some ()) (home (c + 1))
  | rest (c : Nat) : Move (home c) none (home c)

def Initial (_ : Unit) (s : Board) : Prop := s = home 0

abbrev Run := History Initial Move

def excursion (s : Nat) (allowed : s = 1 ∨ s = 2) : Run :=
  ⟨(), home 0, home 1, rfl,
    .follow (.follow (.start _) (.depart s 0 allowed)) (.back s 0)⟩

def shortRun := excursion 1 (Or.inl rfl)
def longRun := excursion 2 (Or.inr rfl)

/-- Specification accessible to the referee examining the whole private history. -/
def stations {a b : Board} (p : Path Move a b) : List Nat :=
  match p with
  | .start _ => [b.procedure]
  | .follow past _ => stations past ++ [b.procedure]

/-- Private one-bit latch, updated from just its old value and the arriving station. -/
def sawTwo {a b : Board} (p : Path Move a b) : Bool :=
  match p with
  | .start _ => decide (2 = b.procedure)
  | .follow past _ => sawTwo past || decide (2 = b.procedure)

def visited (h : Run) := (stations h.path).contains 2

theorem latch_correct {a b : Board} (p : Path Move a b) :
    sawTwo p = (stations p).contains 2 := by
  induction p with
  | start => simp [sawTwo, stations]
  | follow past legal ih => simp [sawTwo, stations, ih]

def steps {a b : Board} (p : Path Move a b) : Nat :=
  match p with
  | .start _ => 0
  | .follow past _ => steps past + 1

/-- A second receiver explicitly gets the terminal station, cycle and transition counters. -/
def display (h : Run) := (h.record, h.last.procedure, h.last.retained, steps h.path)

theorem collision : Same display shortRun longRun ∧ visited shortRun ≠ visited longRun := by
  exact ⟨rfl, by decide⟩

theorem no_visit_decoder :
    ¬ ∃ d : Reachable display → Bool, ∀ h, d (observed display h) = visited h := by
  intro decoder
  exact collision.2 ((factors_iff display visited).1 decoder shortRun longRun collision.1)

/-- Only the earned event carries the bit over the interface. -/
def flagDeliveries {a b : Board} (p : Path Move a b) : List Bool :=
  match p with
  | .start _ => []
  | .follow (e := e) past legal =>
    flagDeliveries past ++ e.toList.map (fun _ => sawTwo (.follow past legal))

def flagged (h : Run) := (h.holdings, flagDeliveries h.path)

theorem flag_repairs {a b c : Board} (p : Path Move a b) (back : Move b (some ()) c) :
    flagDeliveries (.follow p back) =
      flagDeliveries p ++ [(stations (.follow p back)).contains 2] := by
  simp [flagDeliveries, latch_correct]

end Widdershins.Returns
