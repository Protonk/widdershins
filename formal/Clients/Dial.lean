import Widdershins.Counting

namespace Widdershins.Clients
open Wheel Dial Counting

example : first.credits = [6,4,2] ∧ atTwo.credits = [2,2,8] ∧ atEight.credits = [8,2,2] := by decide
example : reports 3 = ((1,false),(1,false)) ∧ reports 4 = ((1,false),(0,true)) := by decide
example : decode (0,false) (2,false) = some 7 := by decide +kernel

#print axioms all_triples
#print axioms lap
#print axioms read_expand
#print axioms decode_correct
#print axioms actual_lap
#print axioms lap_spoke_transfer
#print axioms public_strategy
#print axioms fixed_bound
#print axioms no_fixed_decoder
#print axioms ten_attained
#print axioms ordinary_adaptive_bound
#print axioms erased_wire
#print axioms ordinary_wire_bound
#print axioms three_evaluations
#print axioms coefficients

end Widdershins.Clients
