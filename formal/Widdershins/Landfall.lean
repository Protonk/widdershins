import Arithmetic.CarryCells

/-! The only upstream import in the public interface. The receiver counts
multiplications from the root and consumes one bit on every arrival. -/
namespace Widdershins.Carry

open Landfall Landfall.CarryCells Landfall.SternBrocot

noncomputable abbrev rate := Real.logb 2 (3 / 2 : ℝ)
noncomputable abbrev count (n : ℕ) : ℤ := CarryClock.turns (3 / 2) n

private theorem multiplier : (3 / 2 : ℝ) ∈ Set.Ico 1 2 := by constructor <;> norm_num

theorem count_floor (n : ℕ) : ⌊(n : ℝ) * rate⌋ = count n :=
  CarryClock.turns_floor multiplier n

theorem rate_irrational : Irrational rate := by
  simpa using CarryClock.rational_factor (q := (3 / 2 : ℚ)) (by norm_num) (by norm_num)

theorem candidate_tests {N : ℕ} (pos : 0 < N) (ρ : ℝ) :
    let I := cell (read (arrival (3 / 2)) N)
    (Fits count N ρ ↔ ρ ∈ Set.Icc I.left I.right) ∧
    (Reproduces count N ρ ↔ ρ ∈ Set.Ico I.left I.right) := by
  simpa only [count_floor] using
    candidates (CarryClock.log_mem multiplier) (arrival_produces multiplier) pos ρ

theorem strict_separator (ρ : ℝ) {n : ℕ} (pos : 0 < n) :
    (n * ρ - count n ∉ Set.Icc (0 : ℝ) 1) ↔ ∃ p : ℤ, Between rate (p / (n : ℝ)) ρ := by
  simpa only [count_floor] using exposure_iff rate_irrational ρ pos

theorem first_closed_failure {ρ : ℝ} (wrong : ρ ≠ rate) :
    ∃ k, IsLeast {n : ℕ | 0 < n ∧ n * ρ - count n ∉ Set.Icc (0 : ℝ) 1} k ∧
      IsLeast {n : ℕ | 0 < n ∧ ∃ p : ℤ, Between rate (p / (n : ℝ)) ρ} k := by
  simpa only [count_floor] using first_exposure rate_irrational wrong

end Widdershins.Carry
