import Widdershins.HarmonicSession
import Mathlib.Algebra.BigOperators.Ring.Nat
import Mathlib.Algebra.GCDMonoid.Finset
import Mathlib.Data.Nat.Factorization.Basic

namespace Widdershins.Continuation

private theorem block_sum (h : n ≤ m) :
    harmonic m - harmonic n = ∑ k ∈ Finset.Ioc n m, (k : ℚ)⁻¹ := by
  induction m, h using Nat.le_induction with
  | base => simp
  | succ m h ih =>
    have ins : insert (m+1) (Finset.Ioc n m) = Finset.Ioc n (m+1) := Finset.insert_Ioc_right_eq_Ioc_succ h
    rw [harmonic_succ, ← ins,
      Finset.sum_insert (by simp), ← ih]
    ring

private theorem odd_coefficient_unique {n m L : ℕ}
    (len : n+2 ≤ m) (hL : L = (Finset.Ioc n m).lcm id) :
    ∃! k, k ∈ Finset.Ioc n m ∧ Odd (L/k) := by
  let S := Finset.Ioc n m
  have nz : L ≠ 0 := hL ▸ Finset.lcm_ne_zero_iff.mpr (fun i hi => by
    have := (Finset.mem_Ioc.mp hi).1; simp only [id_eq]; omega)
  have divides (i) (hi : i ∈ S) : i ∣ L := hL ▸ Finset.dvd_lcm hi
  have existsOdd : ∃ i ∈ S, Odd (L/i) := by
    by_contra! none
    have small : L ∣ L/2 := by
      rw [hL] at ⊢
      apply Finset.lcm_dvd
      intro i hi
      obtain ⟨x,hx⟩ := Nat.not_odd_iff_even.mp (none i hi)
      have split := Nat.mul_div_cancel' (divides i hi)
      rw [hx, Nat.mul_add] at split
      refine ⟨x, ?_⟩
      change (Finset.Ioc n m).lcm id / 2 = i*x
      rw [← hL]; omega
    have two := Nat.le_of_dvd (Nat.pos_of_ne_zero nz)
      (divides (n+2) (Finset.mem_Ioc.mpr ⟨by omega,len⟩))
    have := Nat.le_of_dvd (show 0 < L/2 by omega) small
    omega
  obtain ⟨k,hk,ok⟩ := existsOdd
  obtain ⟨e,w,ow,fac⟩ := Nat.exists_eq_two_pow_mul_odd nz
  let D := 2^e
  have dpos : 0 < D := by dsimp [D]; positivity
  have noDouble : ¬ D*2 ∣ L := by
    rintro ⟨v,hv⟩
    have h : D*w = D*(2*v) := by rw [← Nat.mul_assoc, ← hv]; exact fac.symm
    have := Nat.eq_of_mul_eq_mul_left dpos h
    obtain ⟨u,hu⟩ := ow
    omega
  have ordered (a b) (ha : a ∈ S) (hb : b ∈ S) (oa : Odd (L/a)) (ob : Odd (L/b))
      (lt : a < b) : False := by
    have Ddiv (i) (hi : i ∈ S) (oi : Odd (L/i)) : D ∣ i := by
      apply (oi.coprime_two_left.pow_left e).dvd_of_dvd_mul_right
      rw [Nat.mul_div_cancel' (divides i hi)]
      exact ⟨w,fac⟩
    obtain ⟨x,hx⟩ := Ddiv a ha oa
    obtain ⟨y,hy⟩ := Ddiv b hb ob
    have xy : x < y := by rw [hx,hy] at lt; exact (Nat.mul_lt_mul_left dpos).mp lt
    have xo : Odd x := by
      apply Nat.not_even_iff_odd.mp
      rintro ⟨v,hv⟩
      exact noDouble (dvd_trans (show D*2 ∣ a from ⟨v,by rw [hx,hv]; ring⟩) (divides a ha))
    have mid : D*(x+1) ∈ S := Finset.mem_Ioc.mpr ⟨lt_of_lt_of_le
      (Finset.mem_Ioc.mp ha).1 (hx ▸ Nat.mul_le_mul_left D (by omega)),
      le_trans (Nat.mul_le_mul_left D xy) (hy ▸ (Finset.mem_Ioc.mp hb).2)⟩
    obtain ⟨v,hv⟩ := xo
    exact noDouble (dvd_trans (show D*2 ∣ D*(x+1) from ⟨v+1,by rw [hv]; ring⟩) (divides _ mid))
  refine ⟨k,⟨hk,ok⟩,?_⟩
  rintro i ⟨hi,oi⟩
  rcases lt_trichotomy i k with lt|eq|gt
  · exact (ordered i k hi hk oi ok lt).elim
  · exact eq
  · exact (ordered k i hk hi ok oi gt).elim


/-- Clearing an interval of at least two consecutive positive denominators
leaves an odd numerator over an even common denominator. -/
theorem interval_odd_multiplier_nonintegral {d : ℕ} (len : n+2 ≤ m) (hd : Odd d) (z : ℤ) :
    (d:ℚ)*(harmonic m-harmonic n) ≠ z := by
  let S := Finset.Ioc n m
  let L := S.lcm id
  have dv (k) (hk : k ∈ S) : k ∣ L := Finset.dvd_lcm hk
  have evenL : Even L := by
    have evenEntry : ∃ k ∈ S, 2 ∣ k := by
      by_cases h : 2 ∣ n+1
      · exact ⟨n+1,Finset.mem_Ioc.mpr ⟨by omega,by omega⟩,h⟩
      · exact ⟨n+2,Finset.mem_Ioc.mpr ⟨by omega,len⟩,by omega⟩
    obtain ⟨k,hk,h2⟩ := evenEntry
    exact even_iff_two_dvd.mpr (h2.trans (dv k hk))
  let A := ∑ k ∈ S, L/k
  have oddA : Odd A := by
    apply (Finset.odd_sum_iff_odd_card_odd _).2
    obtain ⟨i,hi,only⟩ := odd_coefficient_unique len (L := L) rfl
    have one : S.filter (fun k => Odd (L/k)) = {i} := by
      ext k
      simp only [Finset.mem_filter,Finset.mem_singleton]
      exact ⟨only k,fun eq => eq ▸ hi⟩
    simp [one]
  have scaled : (L:ℚ)*(harmonic m-harmonic n) = A := by
    rw [block_sum (by omega : n ≤ m),Finset.mul_sum]
    unfold A
    push_cast
    apply Finset.sum_congr rfl
    intro k hk
    have nz : (k:ℚ) ≠ 0 := by exact_mod_cast (show k ≠ 0 by have := (Finset.mem_Ioc.mp hk).1; omega)
    rw [← div_eq_mul_inv,div_eq_iff nz]
    exact_mod_cast (Nat.div_mul_cancel (dv k hk)).symm
  intro integer
  have eq : (d:ℚ)*A = L*z := by rw [← scaled,← integer]; ring
  have ieq : (d:ℤ)*A = L*z := by exact_mod_cast eq
  have od : Odd ((d:ℤ)*A) := by exact_mod_cast hd.mul oddA
  have ev : Even ((L:ℤ)*z) := (show Even (L:ℤ) by exact_mod_cast evenL).mul_right _
  rw [ieq] at od
  exact (Int.not_even_iff_odd.mpr od) ev

/-- The denominator interval is (n,m], starts at two or later, and is nonempty. -/
theorem reciprocal_interval_nonintegral (hn : 1 ≤ n) (hm : n < m) (z : ℤ) :
    harmonic m - harmonic n ≠ z := by
  by_cases len : n+2 ≤ m
  · simpa using interval_odd_multiplier_nonintegral len (show Odd (1:ℕ) from ⟨0,rfl⟩) z
  · have eq : m = n+1 := by omega
    subst m
    rw [harmonic_succ,add_sub_cancel_left]
    have big : (1:ℚ) < ↑(n+1) := by exact_mod_cast (show 1 < n+1 by omega)
    intro integer
    have pos : (0:ℚ) < z := integer ▸ inv_pos.mpr (by linarith)
    have lt : (z:ℚ) < 1 := integer ▸ inv_lt_one_of_one_lt₀ big
    have a : 0 < z := by exact_mod_cast pos
    have b : z < 1 := by exact_mod_cast lt
    omega

def cut (n : ℕ) : ℚ := ⌈harmonic n⌉ - harmonic n

theorem cut_phase (n : ℕ) : Wheel.Phase (cut n) :=
  ⟨sub_nonneg.mpr (Int.le_ceil _), sub_lt_iff_lt_add'.mpr (Int.ceil_lt_add_one _)⟩

theorem cut_injective {m n : ℕ} (hm : 0 < m) (hn : 0 < n) (eq : cut m = cut n) : m = n := by
  have diff (a b : ℕ) (h : cut a = cut b) :
      harmonic b-harmonic a = ((⌈harmonic b⌉-⌈harmonic a⌉ : ℤ) : ℚ) := by
    unfold cut at h; push_cast; linarith
  rcases lt_trichotomy m n with lt|same|gt
  · exact (reciprocal_interval_nonintegral hm lt _ (diff m n eq)).elim
  · exact same
  · exact (reciprocal_interval_nonintegral hn gt _ (diff n m eq.symm)).elim

@[simp] theorem cut_one : cut 1 = 0 := by decide +kernel

end Widdershins.Continuation
