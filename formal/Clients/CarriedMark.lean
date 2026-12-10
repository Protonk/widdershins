import Widdershins.CarriedMark

namespace Widdershins.Clients
open Planar

private noncomputable def rightTriangle : Circuit 0 1 Complex.I :=
  fromPoints zero_ne_one (fun h => by simpa using congrArg Complex.re h) Complex.I_ne_zero

example : ((halfTurn 0).after rightTriangle.fc).act
    (rightTriangle.fb.act (rightTriangle.fa.act 1)) = -1 := by
  simpa using weakened rightTriangle zero_ne_one 1

example : rightTriangle.fb.act (-1) ≠ rightTriangle.fb.act 1 := by
  simpa using next_images_differ rightTriangle zero_ne_one

#print axioms incidences
#print axioms closes
#print axioms weakened
#print axioms next_images_differ

end Widdershins.Clients
