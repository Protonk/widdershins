import Widdershins.HarmonicHome

namespace Widdershins.Clients
open Wheel Continuation

example : paired (1/12) = (0,0) := by decide +kernel
example : Requests 0 (1/4) [1/2,1/3] [(word 0,3/4),(word 1,1/12)] 1 (1/12) := mixed_high

#print axioms Requests.unique
#print axioms mixed_low
#print axioms mixed_high
#print axioms no_paired_decoder

example : total (1/3) 4 = 2 := by decide +kernel

#print axioms harmonic_run
#print axioms actual_audit
#print axioms record_iff_counts

example : [cut 1, cut 2, cut 3, cut 4] = [0, 1/2, 1/6, 11/12] := by decide +kernel

#print axioms interval_odd_multiplier_nonintegral
#print axioms reciprocal_interval_nonintegral
#print axioms cut_injective

example : Messages (fun p => record p.val 4) (2^2) := (ordinary_cost (by decide) _).mpr le_rfl
example : ¬ Messages (fun p => record p.val 3) 2 := by rw [ordinary_cost (by decide)]; decide

#print axioms interval_record
#print axioms tally_interval
#print axioms cuts_card
#print axioms ordinary_cost
#print axioms empty_cost
#print axioms ordinary_phase_bits
#print axioms next_split
#print axioms split_cell

example : Messages (fun p => homeRecord p.val 1) 2 := (home_cost (by decide) _).mpr le_rfl
example : current (1/6) 3 = 0 := by decide +kernel
example : current (1/3) 64 ≠ 0 := third_never_home _ (by decide)

#print axioms home_iff_integer
#print axioms home_iff_cut
#print axioms certificate
#print axioms home_record_data
#print axioms home_cell
#print axioms home_phase_bits
#print axioms exact_iff_cut_all
#print axioms ordinary_never_identifies
#print axioms harmonic_den_even
#print axioms third_never_home

end Widdershins.Clients
