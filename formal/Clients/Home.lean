import Widdershins.Home

namespace Widdershins.Clients
open Wheel

example : ¬ CanServe enriched 1 (2^0) := fun h => (by decide : ¬ 2*1 ≤ 2^0)
  ((enriched_bits (by decide) 0).1 h)
example : CanServe enriched 1 (2^1) := (enriched_bits (by decide) 1).2 (by decide)
example : CanServe enriched 3 (2^3) := (extra_bit (by decide) 2).2
  ((ordinary_bits (by decide) 2).2 (by decide))

example : enriched (arrival (1/3) (credit 3 2)) = homeWord 1 true := by
  rw [enriched_grid (by decide) (by norm_num [Phase])]
  norm_num [residue,aligned,slack]

#print axioms aligned_iff_integer
#print axioms grid_home
#print axioms home_session
#print axioms boundary_challenge
#print axioms enriched_bits
#print axioms extra_bit

end Widdershins.Clients
