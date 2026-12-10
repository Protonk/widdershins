import Widdershins.Dial
import Widdershins.Observation

namespace Widdershins.Clients.DialPauses
open Wheel Continuation Dial

def six : List HomeEvent := [.complete false]
def atTick := six ++ [.tick]
def four := atTick ++ [.complete false]
def seam := four ++ [.complete false]

def wire (a : Setting) := (expand (report first a)).flatten
def row (a : Setting) := 12 - a.val
def possible (w : List HomeEvent) :=
  (List.finRange 12).reverse.filter (fun a => w.isPrefixOf (wire a))

theorem actual_prefix (a : Setting) (run : Requests j (phase a) first.orders log k f) (w : List HomeEvent) :
    w.isPrefixOf (log.map enriched).flatten = w.isPrefixOf (wire a) := by
  rw [(request_lap a first run).1]; rfl

theorem heard_rows :
    (possible []).length = 12 ∧ (possible six).map row = [7,8,9,10,11,12] ∧
    (possible atTick).map row = [7,8,9,10] ∧ (possible four).map row = [7,8,9] ∧
    (possible (atTick ++ [.complete true])).map row = [10] ∧
    (possible seam).map row = [7,8,9] := by decide +kernel

/-- The instant *of delivery* is the ticked state. In particular a zero balance
still awaits both the resume and completion stages. Coordinates here are in twelfths. -/
theorem tick_positions (a : Setting) (j : ℕ) (heard : atTick.isPrefixOf (wire a) = true) :
    let t := remainder (phase a) (1/2)
    let d := t+1/3-1
    Requests j (phase a) [1/2] [(word 0,t)] j t ∧
      Runs (.moving j t (1/3)) [.tick] (.ticked (j+1) d) ∧
      10 - 12*d = row a := by
  have all : ∀ x : Setting, atTick.isPrefixOf (wire x) = true →
      Phase (phase x) ∧ returns (phase x) (1/2) = 0 ∧
      let t := remainder (phase x) (1/2)
      1/2 ≤ t ∧ 1 ≤ t+1/3 ∧ 10-12*(t+1/3-1) = (row x : ℚ) := by
    unfold Phase
    decide +kernel
  obtain ⟨valid,count,inward,hit,coord⟩ := all a heard
  have leg := single j valid (u := 1/2) (by norm_num)
  simp only [arrival,count,Nat.add_zero] at leg
  exact ⟨leg,.cons (.issue inward hit) (.cons .deliverTick (.stop _)),coord⟩

theorem resume_exact (j : ℕ) : Runs (.ticked j 0) [.complete] (.idle j 0) := by
  simpa using (Runs.cons (.resume (j := j) (c := 0))
    (.cons (.exhaust (by norm_num [gate])) (.cons .deliverAck (.stop _))))

theorem readings_at_corners :
    (possible four).map (fun a =>
      (row a, 12 * remainder (remainder (phase a) (1/2)) (1/3))) = [(7,3),(8,2),(9,1)] ∧
    (possible seam).map (fun a => (row a,a.val)) = [(7,5),(8,4),(9,3)] := by decide +kernel

/-- Two entire journeys on different rows give equal memories for any such listener. -/
theorem two_journeys (o : Observer Unit HomeEvent M) :
    row 3 = 9 ∧ row 5 = 7 ∧ o.memory ((),wire 3) = o.memory ((),wire 5) := by
  refine ⟨rfl,rfl,?_⟩
  exact memory_agrees o (fun a : Setting => ((),wire a)) (by decide +kernel : ((),wire 3) = ((),wire 5))

#print axioms actual_prefix
#print axioms heard_rows
#print axioms tick_positions
#print axioms resume_exact
#print axioms readings_at_corners
#print axioms two_journeys

end Widdershins.Clients.DialPauses
