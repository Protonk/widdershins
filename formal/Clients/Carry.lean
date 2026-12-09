import Widdershins.Landfall

namespace Widdershins.Clients

open Carry

/-- Integer-power enclosures establish the two actual counts without a logarithm table. -/
theorem counts_at_deadlines : count 5 = 2 ∧ count 17 = 9 := by
  have hm : (3 / 2 : ℝ) ∈ Set.Ico 1 2 := by constructor <;> norm_num
  constructor
  · exact_mod_cast Landfall.CarryClock.turns_eq hm (n := 5) (c := 2) (by norm_num) (by norm_num)
  · exact_mod_cast Landfall.CarryClock.turns_eq hm (n := 17) (c := 9) (by norm_num) (by norm_num)

theorem residuals :
    5 * (3 / 5 : ℝ) - count 5 = 1 ∧ 17 * (3 / 5 : ℝ) - count 17 = 6 / 5 := by
  rw [counts_at_deadlines.1, counts_at_deadlines.2]
  norm_num

#check candidate_tests
#check strict_separator
#check first_closed_failure
#print axioms counts_at_deadlines

end Widdershins.Clients
