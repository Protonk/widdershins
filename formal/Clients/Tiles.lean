import Widdershins.Spokes

namespace Widdershins.Clients
open Tiles Spokes

example : Joined (7,-1,2) (5,-3,0) := joined_iff.mpr rfl
example : Glued (1,.inner) (2,.inner) := (glued_iff ..).mpr rfl
example : ¬ Glued (1,.inner) (2,.incoming) := fun h => by cases (glued_iff ..).mp h
example : (0 : ZMod 12) - 3 ≠ 0 - 4 := by decide
example : (0+6 : ZMod 12) - 3 = (0-3)+6 ∧ (0+6 : ZMod 12)-4 = (0-4)+6 :=
  shared_edge 0 6 3 4

#print axioms joined_iff
#print axioms unique_normal
#print axioms faces
#print axioms incidences
#print axioms oriented_faces
#print axioms reflection_test
#print axioms readings
#print axioms periodic_reading
#print axioms two_steps
#print axioms glued_iff
#print axioms label_classification
#print axioms legal_labels
#print axioms home_certificate
#print axioms shared_edge
#print axioms carried_spoke

end Widdershins.Clients
