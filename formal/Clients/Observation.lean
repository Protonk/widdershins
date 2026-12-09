import Widdershins.Returns

namespace Widdershins.Clients

open Returns

example : shortRun.path.delivered = [()] ∧ longRun.path.delivered = [()] := ⟨rfl, rfl⟩

example : (flagged shortRun).2 = [false] ∧ (flagged longRun).2 = [true] := ⟨rfl, rfl⟩

example : reflectWith (some (makeMidpoint 2 9)) 2 = some 9 := (midpoint_enables 2 9).2

#print axioms factors_iff
#print axioms derived_iff
#print axioms no_visit_decoder

end Widdershins.Clients
