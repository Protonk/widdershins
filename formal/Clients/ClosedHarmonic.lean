import Widdershins.ClosedGrid

namespace Widdershins.Clients
open Wheel Continuation

example : mesh 3 = 12 := by decide +kernel
example : predictClose 1 [homeWord 1 true] = homeWord 0 true := by decide +kernel
example : ¬ Identifies (fun q => (heard enriched q.val (closedSchedule 8)).flatten) third := by
  rw [closed_identification third (by decide)]
  intro h
  obtain ⟨n,hp,_,eq⟩ := mem_cuts.mp h
  exact third_never_home n hp ((home_iff_cut third.property n).mpr eq.symm)

#print axioms two_uses
#print axioms full_close
#print axioms parsed_cut
#print axioms parsed_prediction
#print axioms shortened_wires
#print axioms shortened_restores
#print axioms triangle_collision
#print axioms closed_identification
#print axioms third_closed_interval
#print axioms third_closed_rival
#print axioms mesh_representatives
#print axioms closed_grid_counts

end Widdershins.Clients
