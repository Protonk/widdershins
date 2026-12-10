import Widdershins.Grid
import Mathlib.Data.Fintype.Prod

namespace Widdershins.Wheel

def aligned (M : ℕ) (s : ℚ) := decide (slack M s = 0)

theorem aligned_iff_integer (hs : Phase s) :
    aligned M s = true ↔ ∃ z : ℤ, (M:ℚ)*s = z := by
  simp only [aligned, decide_eq_true_eq, slack, sub_eq_zero]
  constructor
  · intro h; exact ⟨residue M s, by exact_mod_cast h⟩
  · rintro ⟨z,h⟩
    have hz : (0:ℤ) ≤ z := by exact_mod_cast h ▸ mul_nonneg (Nat.cast_nonneg M) hs.1
    lift z to ℕ using hz with n
    unfold residue
    rw [h]
    norm_cast

theorem home_iff (hm : 0 < M) : s = 0 ↔ residue M s = 0 ∧ aligned M s = true := by
  constructor
  · rintro rfl; simp [residue, aligned, slack]
  · rintro ⟨r,b⟩
    simp only [aligned, decide_eq_true_eq, slack, r, Nat.cast_zero, sub_zero] at b
    exact (mul_eq_zero.mp b).resolve_left (Nat.cast_ne_zero.mpr hm.ne')

inductive HomeEvent where
  | tick | complete (home : Bool)
  deriving DecidableEq, Repr

/-- Only the completion delivery measures final home incidence. -/
def enriched (a : Arrival) : List HomeEvent :=
  a.1.map fun e => match e with
    | .tick => .tick
    | .complete => .complete (decide (a.2 = 0))

def homeWord (q : ℕ) (home : Bool) := List.replicate q HomeEvent.tick ++ [.complete home]

theorem enriched_arrival (s u : ℚ) :
    enriched (arrival s u) = homeWord (returns s u) (decide (remainder s u = 0)) := by
  simp [enriched, arrival, word, homeWord]
  rfl

theorem home_word_eq (h : homeWord q a = homeWord p b) : q = p ∧ a = b := by
  have len := congrArg List.length h
  have eq : q = p := by simpa [homeWord] using len
  subst p
  exact ⟨rfl, by simpa [homeWord] using h⟩

theorem grid_alignment (hm : 0 < M) (hs : Phase s) (k : ℕ) :
    aligned M (remainder s (credit M k)) = aligned M s := by
  unfold aligned; rw [(grid_step hm hs k).2.2]

theorem grid_home (hm : 0 < M) (hs : Phase s) (k : ℕ) :
    let a := (residue M s + k)%M
    decide (remainder s (credit M k) = 0) = (decide (a = 0) && aligned M s) := by
  apply Bool.eq_iff_iff.mpr
  simp only [decide_eq_true_eq, Bool.and_eq_true]
  rw [home_iff hm, (grid_step hm hs k).2.1, grid_alignment hm hs k]

theorem enriched_grid (hm : 0 < M) (hs : Phase s) (k : ℕ) :
    enriched (arrival s (credit M k)) = homeWord ((residue M s+k)/M)
      (decide ((residue M s+k)%M = 0) && aligned M s) := by
  rw [enriched_arrival, grid_home hm hs, (grid_step hm hs k).1]

def simulateHome (M r : ℕ) (e : Bool) : List ℕ → List (List HomeEvent) × ℕ
  | [] => ([],r)
  | k::ks =>
    let next := (r+k)%M
    let tail := simulateHome M next e ks
    (homeWord ((r+k)/M) (decide (next = 0) && e) :: tail.1, tail.2)

theorem home_session (hm : 0 < M) (hs : Phase s) (run : Session M j s ks audit f) :
    simulateHome M (residue M s) (aligned M s) ks = (audit.map enriched, residue M f) ∧
      aligned M f = aligned M s := by
  induction run with
  | nil => exact ⟨rfl,rfl⟩
  | @cons j s k j' t es ks audit f first _ ih =>
    obtain ⟨rfl,_,rfl⟩ := completed_request hs (credit_nonneg M k) first
    have next := (grid_step hm hs k).2.1
    have flag := grid_alignment hm hs k
    obtain ⟨tail,last⟩ := ih (completion j hs (credit_nonneg M k)).1
    rw [flag,next] at tail
    refine ⟨?_,last.trans flag⟩
    simp only [simulateHome,tail,List.map_cons]
    rw [← enriched_grid hm hs k]
    rfl

theorem boundary_challenge (hm : 0 < M) (hs : Phase s) :
    enriched (arrival s (credit M (M-residue M s))) = homeWord 1 (aligned M s) := by
  rw [enriched_grid hm hs]
  have sum : residue M s + (M-residue M s) = M := by have := residue_lt hm hs; omega
  simp [sum,Nat.div_self hm]

private def within (boundary : Bool) : ℚ := if boundary then 0 else 1/2
private theorem within_phase (b : Bool) : Phase (within b) := by cases b <;> norm_num [within,Phase]

private def tagged (M r : ℕ) (boundary : Bool) := if boundary then r else r+M

private theorem tag_fields (hr : r < M) (e : Bool) :
    tagged M r e < 2*M ∧ (tagged M r e)%M = r ∧ decide (tagged M r e < M) = e := by
  cases e <;> simp [tagged, Nat.mod_eq_of_lt hr, hr] <;> omega

theorem enriched_messages (hm : 0 < M) : CanServe enriched M N ↔ 2*M ≤ N := by
  constructor
  · intro serves
    let reps (i : Fin M × Bool) := representative hm i.1 (within i.2) (within_phase i.2)
    have cell (i : Fin M × Bool) : residue M (reps i).val = i.1.val :=
      (cell_point hm i.1 (within_phase i.2)).2.1
    have flag (i : Fin M × Bool) : aligned M (reps i).val = i.2 := by
      unfold aligned
      rw [show slack M (reps i).val = within i.2 from (cell_point hm i.1 (within_phase i.2)).2.2]
      cases i.2 <;> norm_num [within]
    have earlier (i l : Fin M × Bool) (lt : i.1.val < l.1.val) : ∃ k,
        enriched (arrival (reps i).val (credit M k)) ≠ enriched (arrival (reps l).val (credit M k)) := by
      obtain ⟨lo,hi⟩ := grid_separator hm (reps i).property (reps l).property
        (by simpa [cell] using lt)
      refine ⟨M-residue M (reps l).val, fun eq => ?_⟩
      rw [enriched_arrival,enriched_arrival,lo,hi] at eq
      exact Nat.zero_ne_one (home_word_eq eq).1
    have enough := messages_needed reps (fun i l ne => by
      rcases lt_trichotomy i.1.val l.1.val with lt|eq|gt
      · exact earlier i l lt
      · have same : residue M (reps i).val = residue M (reps l).val := by simpa [cell] using eq
        refine ⟨M-residue M (reps i).val, fun h => ?_⟩
        rw [boundary_challenge hm (reps i).property,same,boundary_challenge hm (reps l).property,
          flag,flag] at h
        exact ne (Prod.ext (Fin.ext eq) (home_word_eq h).2)
      · obtain ⟨k,h⟩ := earlier l i gt; exact ⟨k,Ne.symm h⟩) serves
    simpa [Nat.mul_comm] using enough
  · intro bound
    let code (p : Point) := tagged M (residue M p.val) (aligned M p.val)
    have fields (p : Point) := tag_fields (residue_lt hm p.property) (aligned M p.val)
    refine ⟨fun p => ⟨code p, lt_of_lt_of_le (fields p).1 bound⟩,
      fun m ks => (simulateHome M (m.val%M) (decide (m.val<M)) ks).1, ?_⟩
    intro p j ks audit f run
    change (simulateHome M (code p%M) (decide (code p<M)) ks).1 = _
    rw [(fields p).2.1,(fields p).2.2]
    exact congrArg Prod.fst (home_session hm p.property run).1

theorem enriched_bits (hm : 0 < M) (b : ℕ) : CanServe enriched M (2^b) ↔ 2*M ≤ 2^b :=
  enriched_messages hm

theorem extra_bit (hm : 0 < M) (b : ℕ) :
    CanServe enriched M (2^(b+1)) ↔ CanServe ordinary M (2^b) := by
  rw [enriched_bits hm, ordinary_bits hm, pow_succ]
  omega

end Widdershins.Wheel
