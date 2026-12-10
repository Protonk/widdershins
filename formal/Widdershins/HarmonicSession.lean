import Widdershins.CreditSession
import Mathlib.NumberTheory.Harmonic.Defs

namespace Widdershins.Continuation
open Wheel

def schedule : ℕ → List ℚ
  | 0 => []
  | n+1 => schedule n ++ [(↑(n+1) : ℚ)⁻¹]

def total (s : ℚ) (n : ℕ) : ℕ := ⌊s + harmonic n⌋₊
def current (s : ℚ) (n : ℕ) : ℚ := s + harmonic n - total s n
def increment (s : ℚ) (n : ℕ) := total s (n+1) - total s n

theorem harmonic_nonneg (n : ℕ) : 0 ≤ harmonic n := by
  induction n with
  | zero => simp
  | succ n ih => rw [harmonic_succ]; positivity

theorem initial_count (hs : Phase s) : total s 0 = 0 := by
  simpa [total] using (Nat.floor_eq_zero.mpr (by simpa using hs.2) : ⌊s⌋₊ = 0)

theorem current_valid (hs : Phase s) (n : ℕ) : Phase (current s n) := by
  have h := add_nonneg hs.1 (harmonic_nonneg n)
  exact ⟨sub_nonneg.mpr (Nat.floor_le h), sub_lt_iff_lt_add'.2 (by
    simpa [total,add_comm] using Nat.lt_floor_add_one (s + harmonic n))⟩

theorem next_movement (hs : Phase s) (n : ℕ) :
    let u := (↑(n+1) : ℚ)⁻¹
    returns (current s n) u + total s n = total s (n+1) ∧
      remainder (current s n) u = current s (n+1) := by
  dsimp only
  have hu : 0 ≤ (↑(n+1) : ℚ)⁻¹ := by positivity
  have ht := (completion 0 (current_valid hs n) hu).1
  have sum : current s n + (↑(n+1) : ℚ)⁻¹ + total s n = s + harmonic (n+1) := by
    rw [harmonic_succ,current]; ring
  have eq : total s (n+1) = returns (current s n) (↑(n+1) : ℚ)⁻¹ + total s n := by
    apply (Nat.floor_eq_iff (add_nonneg hs.1 (harmonic_nonneg _))).2
    unfold Phase remainder at ht
    simp only [Nat.cast_add,Nat.cast_one] at *
    constructor <;> linarith [ht.1,ht.2]
  refine ⟨eq.symm, ?_⟩
  change current s n + _ - _ = s + harmonic (n+1) - total s (n+1)
  rw [eq]
  simp only [Nat.cast_add, Nat.cast_one] at sum ⊢
  linarith

def audit (s : ℚ) : ℕ → List Arrival
  | 0 => []
  | n+1 => audit s n ++ [(word (increment s n), current s (n+1))]

theorem harmonic_run (j : ℕ) (hs : Phase s) (n : ℕ) :
    Requests j s (schedule n) (audit s n) (j + total s n) (current s n) := by
  induction n with
  | zero => simpa [schedule,audit,current,initial_count hs] using (Requests.nil (j := j) (s := s))
  | succ n ih =>
    have leg := single (j+total s n) (current_valid hs n) (u := (↑(n+1) : ℚ)⁻¹) (by positivity)
    obtain ⟨count,phase⟩ := next_movement hs n
    have diff : increment s n = returns (current s n) (↑(n+1) : ℚ)⁻¹ := by unfold increment; omega
    have sum : j + total s n + returns (current s n) (↑(n+1) : ℚ)⁻¹ = j + total s (n+1) := by omega
    simpa only [schedule,audit,arrival,diff,phase,sum] using ih.thenRun leg

theorem actual_audit (hs : Phase s) (run : Requests j s (schedule n) a k t) :
    a = audit s n ∧ k = j+total s n ∧ t = current s n :=
  run.unique hs (harmonic_run j hs n)

def record (s : ℚ) (N : ℕ) := (audit s N).map ordinary

theorem record_succ (s : ℚ) (n : ℕ) :
    record s (n+1) = record s n ++ [word (increment s n)] := by simp [record,audit,ordinary]

theorem through_succ {P : ℕ → Prop} :
    (∀ n, 0 < n → n ≤ N+1 → P n) ↔ (∀ n, 0 < n → n ≤ N → P n) ∧ P (N+1) := by
  constructor
  · intro h; exact ⟨fun n hp hn => h n hp (by omega),h _ (by omega) le_rfl⟩
  · rintro ⟨h,last⟩ n hp hn
    rcases Nat.eq_or_lt_of_le hn with rfl|lt
    · exact last
    · exact h n hp (by omega)

theorem record_iff_counts (hs : Phase s) (ht : Phase t) (N : ℕ) :
    record s N = record t N ↔ ∀ n, 0 < n → n ≤ N → total s n = total t n := by
  induction N with
  | zero => exact ⟨fun _ n hp hn => by omega, fun _ => rfl⟩
  | succ n ih =>
    rw [record_succ,record_succ,List.append_singleton_inj,through_succ,ih]
    have base (old : ∀ i, 0 < i → i ≤ n → total s i = total t i) : total s n = total t n := by
      cases n with
      | zero => rw [initial_count hs,initial_count ht]
      | succ k => exact old _ (by omega) le_rfl
    have a := (next_movement hs n).1
    have b := (next_movement ht n).1
    constructor
    · rintro ⟨old,h⟩
      have eq := word_injective h
      unfold increment at eq
      exact ⟨old,by have := base old; omega⟩
    · rintro ⟨old,h⟩
      exact ⟨old,by rw [increment,increment,h,base old]⟩

end Widdershins.Continuation
