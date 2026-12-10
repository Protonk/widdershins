import Widdershins.CreditSession

namespace Widdershins.Clients
open Wheel Continuation

example : paired (1/12) = (0,0) := by decide +kernel
example : Requests 0 (1/4) [1/2,1/3] [(word 0,3/4),(word 1,1/12)] 1 (1/12) := mixed_high

#print axioms Requests.unique
#print axioms mixed_low
#print axioms mixed_high
#print axioms no_paired_decoder

end Widdershins.Clients
