import Widdershins.Closure

namespace Widdershins.Clients
open Wheel Continuation

example : walk (1/3) ([] ++ [closing ([] : List ℚ).sum]) = [(word 0,1/3)] := by decide +kernel
example : heard ordinary (1/4) [5/2,1/2,closing 3] = [word 2,word 1,word 0] := by decide +kernel

#print axioms Requests.balance
#print axioms Requests.close
#print axioms closing_unique
#print axioms close_account
#print axioms ordinary_close_iff
#print axioms enhanced_close_iff
#print axioms ordinary_rival
#print axioms parsed_ordinary
#print axioms parsed_enhanced
#print axioms home_hit_unique
#print axioms enhanced_rival

end Widdershins.Clients
