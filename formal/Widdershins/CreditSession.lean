import Widdershins.Home

namespace Widdershins.Continuation
open Wheel

/-- Quiescent endpoints. Each list entry is earned by a complete wheel run. -/
inductive Requests : ℕ → ℚ → List ℚ → List Arrival → ℕ → ℚ → Prop where
  | nil {j s} : Requests j s [] [] j s
  | cons {j s u es k t us audit l f} (legal : 0 ≤ u)
      (first : Runs (.moving j s u) es (.idle k t)) (rest : Requests k t us audit l f) :
      Requests j s (u::us) ((es,t)::audit) l f

theorem Requests.thenRun (p : Requests j s us a k t) (q : Requests k t vs b l f) :
    Requests j s (us ++ vs) (a ++ b) l f := by
  induction p with
  | nil => exact q
  | cons legal first _ ih => exact .cons legal first (ih q)

theorem single (j : ℕ) (hs : Phase s) (hu : 0 ≤ u) :
    Requests j s [u] [arrival s u] (j+returns s u) (remainder s u) :=
  .cons hu (completion j hs hu).2 .nil

theorem Requests.unique (hs : Phase s) (p : Requests j s us a k t)
    (q : Requests j s us b l f) : a = b ∧ k = l ∧ t = f := by
  induction p generalizing b l f with
  | nil => cases q; exact ⟨rfl,rfl,rfl⟩
  | cons hu first _ ih =>
    cases q with
    | cons _ other rest =>
      obtain ⟨rfl,rfl,rfl⟩ := completed_request hs hu first
      obtain ⟨rfl,rfl,rfl⟩ := completed_request hs hu other
      obtain ⟨rfl,rfl,rfl⟩ := ih (completion 0 hs hu).1 rest
      exact ⟨rfl,rfl,rfl⟩

def paired (s : ℚ) := (residue 2 s, residue 3 s)

theorem mixed_collision : paired (1/12) = paired (1/4) ∧
    residue 3 (7/12) = 1 ∧ residue 3 (3/4) = 2 := by decide +kernel

theorem mixed_low : Requests 0 (1/12) [1/2,1/3]
    [(word 0,7/12),(word 0,11/12)] 0 (11/12) := by
  have a := single 0 (s := 1/12) (u := 1/2) (by norm_num [Phase]) (by norm_num)
  have b := single 0 (s := 7/12) (u := 1/3) (by norm_num [Phase]) (by norm_num)
  have first : returns (1/12) (1/2) = 0 := by decide +kernel
  have second : returns (7/12) (1/3) = 0 := by decide +kernel
  norm_num [arrival,remainder,first] at a
  norm_num [arrival,remainder,second] at b
  exact a.thenRun b

theorem mixed_high : Requests 0 (1/4) [1/2,1/3]
    [(word 0,3/4),(word 1,1/12)] 1 (1/12) := by
  have a := single 0 (s := 1/4) (u := 1/2) (by norm_num [Phase]) (by norm_num)
  have b := single 0 (s := 3/4) (u := 1/3) (by norm_num [Phase]) (by norm_num)
  have first : returns (1/4) (1/2) = 0 := by decide +kernel
  have second : returns (3/4) (1/3) = 1 := by decide +kernel
  norm_num [arrival,remainder,first] at a
  norm_num [arrival,remainder,second] at b
  exact a.thenRun b

theorem no_paired_decoder : ¬ ∃ read : ℕ × ℕ → List (List Event),
    ∀ s audit j t, Phase s → Requests 0 s [1/2,1/3] audit j t →
      read (paired s) = audit.map ordinary := by
  rintro ⟨read,correct⟩
  have lo := correct _ _ _ _ (by norm_num [Phase]) mixed_low
  have hi := correct _ _ _ _ (by norm_num [Phase]) mixed_high
  rw [mixed_collision.1,hi] at lo
  simp [ordinary,word] at lo

end Widdershins.Continuation
