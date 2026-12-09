import Std

namespace Widdershins

/-- One private snapshot. The three components may have different owners. -/
structure Frame (P K R : Type) where
  procedure : P
  clock : K
  retained : R

/-- A legal finite path, including silent transitions and both endpoint states. -/
inductive Path {S E : Type} (step : S → Option E → S → Prop) : S → S → Type where
  | start (s : S) : Path step s s
  | follow {a b c e} (past : Path step a b) (legal : step b e c) : Path step a c

def Path.delivered {S E : Type} {step : S → Option E → S → Prop} {a b : S}
    (p : Path step a b) : List E :=
  match p with
  | .start _ => []
  | .follow (e := e) past _ => past.delivered ++ e.toList

structure History {S E H : Type} (initial : H → S → Prop)
    (step : S → Option E → S → Prop) where
  holdings : H
  first : S
  last : S
  permitted : initial holdings first
  path : Path step first last

def History.record {S E H : Type} {initial : H → S → Prop} {step : S → Option E → S → Prop}
    (h : History initial step) : H × List E := (h.holdings, h.path.delivered)

/-- Local computation runs to completion on initialization and after each delivery. -/
structure Observer (H E M : Type) where
  beginWith : H → M
  receive : M → E → M
  settle : M → M

def Observer.memory {H E M : Type} (o : Observer H E M) (r : H × List E) : M :=
  r.2.foldl (fun m e => o.settle (o.receive m e)) (o.settle (o.beginWith r.1))

variable {HistoryType Record Answer Ref : Type}

def Same (view : HistoryType → Record) (h k : HistoryType) : Prop := view h = view k

def Reachable (view : HistoryType → Record) := {r : Record // ∃ h, view h = r}

def observed (view : HistoryType → Record) (h : HistoryType) : Reachable view :=
  ⟨view h, h, rfl⟩

/-- A set-theoretic decoder on records that actually occur. -/
theorem factors_iff (view : HistoryType → Record) (answer : HistoryType → Answer) :
    (∃ d : Reachable view → Answer, ∀ h, d (observed view h) = answer h) ↔
      ∀ h k, Same view h k → answer h = answer k := by
  constructor
  · rintro ⟨d, correct⟩ h k eq
    have recEq : observed view h = observed view k := Subtype.ext eq
    exact (correct h).symm.trans ((congrArg d recEq).trans (correct k))
  · intro constant
    refine ⟨fun r => answer (Classical.choose r.property), fun h => ?_⟩
    exact constant _ h (Classical.choose_spec (observed view h).property)

/-- Keeping both the old record and a deterministic construction preserves its fibers. -/
theorem derived_iff (view : HistoryType → Record) (make : Record → Ref) (h k : HistoryType) :
    Same (fun x => (view x, make (view x))) h k ↔ Same view h k :=
  ⟨congrArg Prod.fst, fun eq => congrArg (fun r => (r, make r)) eq⟩

theorem memory_agrees {H E M : Type} (o : Observer H E M) (view : HistoryType → H × List E)
    {h k : HistoryType} (eq : Same view h k) : o.memory (view h) = o.memory (view k) :=
  congrArg o.memory eq

/-- Twice the midpoint is an integer even when the midpoint falls between marks. -/
structure Midpoint (a b : Int) where
  twice : Int
  certificate : twice = a + b

def makeMidpoint (a b : Int) : Midpoint a b := ⟨a + b, rfl⟩

/-- This instruction needs a constructed handle in its reference slot. -/
def reflectWith {a b : Int} (slot : Option (Midpoint a b)) (x : Int) : Option Int :=
  slot.map (fun p => p.twice - x)

theorem midpoint_enables (a b : Int) :
    reflectWith (a := a) (b := b) none a = none ∧
    reflectWith (some (makeMidpoint a b)) a = some b := by
  constructor
  · rfl
  · simp [reflectWith, makeMidpoint]
    omega

end Widdershins
