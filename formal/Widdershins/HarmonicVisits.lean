import Widdershins.HarmonicCells
import Mathlib.Algebra.Order.Archimedean.Basic

namespace Widdershins.Continuation
open Wheel

theorem harmonic_monotone : Monotone harmonic := by
  apply monotone_nat_of_le_succ
  intro n; rw [harmonic_succ]; exact le_add_of_nonneg_right (by positivity)

private theorem dyadic_block (ha : 0 < a) :
    harmonic a + 1/2 ≤ harmonic (a+a) := by
  have partialBound (i : ℕ) (hi : i ≤ a) :
      harmonic a + (i:ℚ)/(2*a) ≤ harmonic (a+i) := by
    induction i with
    | zero => simp
    | succ i ih =>
      have prev := ih (by omega)
      have positive : 0 < ((a+i+1:ℕ):ℚ) := by positivity
      have denom : ((a+i+1:ℕ):ℚ) ≤ 2*a := by exact_mod_cast (show a+i+1 ≤ 2*a by omega)
      have bound := one_div_le_one_div_of_le positive denom
      simp only [Nat.cast_add,Nat.cast_one,one_div] at bound
      rw [show a+(i+1) = (a+i)+1 by omega,harmonic_succ]
      push_cast
      rw [add_div,one_div]
      linarith
  have endBound := partialBound a le_rfl
  have eq : (a:ℚ)/(2*a) = 1/2 := by field_simp [Nat.ne_of_gt ha]
  rwa [eq] at endBound

theorem dyadic_growth (k : ℕ) : 1 + (k:ℚ)/2 ≤ harmonic (2^k) := by
  induction k with
  | zero => decide +kernel
  | succ k ih =>
    have step := dyadic_block (a := 2^k) (by positivity)
    rw [pow_succ, Nat.mul_two]
    push_cast; linarith

/-- No response-dependent choice of credit enters the visit theorem. -/
theorem arbitrarily_late_visits (ha : 0 < a) (hab : a < b) (hb : b < 1) (start : ℕ) :
    ∃ n, start < n ∧ a < Int.fract (harmonic n) ∧ Int.fract (harmonic n) < b := by
  classical
  obtain ⟨B,hB⟩ := exists_nat_gt (1/(b-a))
  let J := max start B
  have width : 1/((J+1:ℕ):ℚ) < b-a := by
    have bj : (B:ℚ) < ((J+1:ℕ):ℚ) := by exact_mod_cast (Nat.lt_succ_of_le (le_max_right start B))
    have h := (div_lt_iff₀ (sub_pos.mpr hab)).mp (hB.trans bj)
    exact (div_lt_iff₀ (by positivity)).mpr (by linarith [mul_comm (b-a) ((J+1:ℕ):ℚ)])
  obtain ⟨q,hq⟩ := exists_nat_gt (harmonic J)
  have crossed : ∃ n, (q:ℚ)+a < harmonic n := by
    obtain ⟨k,hk⟩ := exists_nat_gt (2*((q:ℚ)+a))
    exact ⟨2^k,lt_of_lt_of_le (by linarith : (q:ℚ)+a < 1+(k:ℚ)/2) (dyadic_growth k)⟩
  let n := Nat.find crossed
  have hit : (q:ℚ)+a < harmonic n := Nat.find_spec crossed
  have beyond : J < n := by
    by_contra! le
    have old := harmonic_monotone le
    linarith
  have small : 1/(n:ℚ) < b-a := lt_of_le_of_lt (one_div_le_one_div_of_le
    (show (0:ℚ) < (J+1:ℕ) by positivity) (by exact_mod_cast beyond)) width
  have cap : harmonic n ≤ (q:ℚ)+a+1/n := by
    have hn : n-1 < n := by omega
    have prev : harmonic (n-1) ≤ (q:ℚ)+a := le_of_not_gt (Nat.find_min crossed hn)
    have restore : n-1+1 = n := by omega
    have step := harmonic_succ (n-1)
    rw [restore] at step
    rw [one_div,step]; linarith
  have floorEq : ⌊harmonic n⌋ = (q:ℤ) := by
    apply Int.floor_eq_iff.mpr
    push_cast
    constructor <;> linarith
  refine ⟨n,lt_of_le_of_lt (le_max_left _ _) beyond,?_⟩
  rw [Int.fract,floorEq]; push_cast; constructor <;> linarith

theorem late_separation (hs : Phase s) (ht : Phase t) (lt : s < t) (start : ℕ) :
    ∃ n, start < n ∧ total s n ≠ total t n := by
  let a := 1-t+(t-s)/3
  let b := 1-s-(t-s)/3
  obtain ⟨n,hn,lo,hi⟩ := arbitrarily_late_visits (a := a) (b := b)
    (by dsimp [a]; linarith [ht.2]) (by dsimp [a,b]; linarith) (by dsimp [b]; linarith [hs.1]) start
  refine ⟨n,hn,?_⟩
  dsimp only [Int.fract,a,b] at lo hi
  have left : ⌊s+harmonic n⌋ = ⌊harmonic n⌋ := by
    apply Int.floor_eq_iff.mpr
    constructor <;> linarith [Int.floor_le (harmonic n),hs.1]
  have right : ⌊t+harmonic n⌋ = ⌊harmonic n⌋+1 := by
    apply Int.floor_eq_iff.mpr
    push_cast; constructor <;> linarith [Int.lt_floor_add_one (harmonic n),ht.2]
  intro eq
  have cast := congrArg (fun k : ℕ => (k:ℤ)) eq
  change (⌊s+harmonic n⌋₊:ℤ) = (⌊t+harmonic n⌋₊:ℤ) at cast
  rw [Int.natCast_floor_eq_floor (add_nonneg hs.1 (harmonic_nonneg _)),
    Int.natCast_floor_eq_floor (add_nonneg ht.1 (harmonic_nonneg _)),left,right] at cast
  omega

theorem fixed_schedule_separates (p q : Point) (diff : p ≠ q) (start : ℕ) :
    ∃ n, start < n ∧ record p.val n ≠ record q.val n := by
  have distinct : p.val ≠ q.val := fun eq => diff (Subtype.ext eq)
  have tallies : ∃ n, start < n ∧ total p.val n ≠ total q.val n := by
    rcases lt_or_gt_of_ne distinct with lt|gt
    · exact late_separation p.property q.property lt start
    · obtain ⟨n,hn,sep⟩ := late_separation q.property p.property gt start
      exact ⟨n,hn,sep.symm⟩
  obtain ⟨n,hn,sep⟩ := tallies
  exact ⟨n,hn,fun h => sep (((record_iff_counts p.property q.property n).mp h) n (by omega) le_rfl)⟩

theorem no_uniform_finite_message (K : ℕ) :
    ¬ ∀ N, Messages (fun p => record p.val N) K := by
  intro all
  have bound := (ordinary_cost (Nat.succ_pos K) K).mp (all (K+1))
  omega

end Widdershins.Continuation
