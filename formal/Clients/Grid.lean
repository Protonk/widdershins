import Widdershins.Grid

namespace Widdershins.Clients
open Wheel

example : CanServe ordinary 1 (2^0) := (ordinary_bits (by decide) 0).2 (by decide)
example : ¬ CanServe ordinary 5 (2^2) := fun h => (by decide : ¬ 5 ≤ 2^2)
  ((ordinary_bits (by decide) 2).1 h)

example : ∃ audit f, Session 3 7 (1/6) [1,4,0] audit f :=
  session_exists (by norm_num [Phase]) _ _

#print axioms grid_step
#print axioms grid_session
#print axioms session_exists
#print axioms integer_session
#print axioms grid_separator
#print axioms ordinary_bits
#print axioms no_finite_rational

end Widdershins.Clients
