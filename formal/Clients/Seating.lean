import Widdershins.Seating

namespace Widdershins.Clients

open Seating Seating.Seat

-- The last delivery gives the same seating, with opposite continuations.
example : corrections first first false (A,B) = [(C,B)] := by decide
example : corrections first first true (A,B) = [] := by decide

#print axioms complete
#print axioms two_pairs
#print axioms every_correction
#print axioms in_flight
#print axioms concession

end Widdershins.Clients
