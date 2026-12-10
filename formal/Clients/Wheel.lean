import Widdershins.Completion

namespace Widdershins.Clients
open Wheel

example : Runs (.tickDue 2 (1/12)) [.tick] (.ticked 2 (1/12)) :=
  .cons .deliverTick (.stop _)

example : unpack (pack (some (1/4)) (.ticked 2 (1/12))) =
    (some (1/4), .ticked 2 (1/12)) := unpack_pack _ _

example : Runs (.moving 7 (1/4) (7/4)) [.tick, .tick, .complete] (.idle 9 0) := by
  have h := (completion 7 (s := 1/4) (u := 7/4) (by norm_num [Phase]) (by norm_num)).2
  norm_num [word, returns, remainder, List.replicate_succ] at h
  exact h

#print axioms conservation
#print axioms completion
#print axioms completed_request
#print axioms handoff_completion
#print axioms unpack_pack
#print axioms handoff

end Widdershins.Clients
