import Widdershins.Dial
import Widdershins.Closure

namespace Widdershins.Counting
open Wheel Continuation Dial

abbrev Words := List (List HomeEvent)

/-- A nonzero local table entry carries one complete delivered word. -/
def entry (a k b : ℕ) : Option (List HomeEvent) :=
  if b=(a+k)%12 then some (homeWord ((a+k)/12) (decide (b=0))) else none

def joinedRows : List Words := (List.range 12).flatMap fun a =>
  (List.range 12).flatMap fun b => (List.range 12).filterMap fun c => do
    let ab ← entry a 6 b
    let bc ← entry b 4 c
    let ca ← entry c 2 a
    return [ab,bc,ca]

def interiorRows : List Words := (List.range 12).map fun h =>
  let a := (12-h)%12
  let b := (18-h)%12
  let c := (22-h)%12
  [homeWord ((a+6)/12) (decide (b=0)),homeWord ((b+4)/12) (decide (c=0)),
   homeWord ((c+2)/12) (decide (a=0))]

def wheelRows : List Words := (List.finRange 12).map fun a => heard enriched (phase a) [1/2,1/3,1/6]

def polynomialRows : List Words :=
  List.replicate 5 (expand (0,false)) ++ [expand (0,true)] ++
  List.replicate 3 (expand (1,false)) ++ [expand (1,true),expand (2,false),expand (2,true)]

theorem three_evaluations :
    joinedRows.Perm polynomialRows ∧ interiorRows.Perm polynomialRows ∧ wheelRows.Perm polynomialRows := by
  decide +kernel

/-- Equality of the tables on *every* ordered record, including impossible records. -/
theorem coefficients (r : Words) :
    joinedRows.count r = polynomialRows.count r ∧
    interiorRows.count r = polynomialRows.count r ∧ wheelRows.count r = polynomialRows.count r :=
  ⟨three_evaluations.1.count_eq _,three_evaluations.2.1.count_eq _,three_evaluations.2.2.count_eq _⟩

end Widdershins.Counting
