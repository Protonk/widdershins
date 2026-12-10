import Widdershins.Wheel

namespace Widdershins.Clients
open Wheel

example : Runs (.tickDue 2 (1/12)) [.tick] (.ticked 2 (1/12)) :=
  .cons .deliverTick (.stop _)

example : unpack (pack (some (1/4)) (.ticked 2 (1/12))) =
    (some (1/4), .ticked 2 (1/12)) := unpack_pack _ _

#print axioms unpack_pack
#print axioms handoff

end Widdershins.Clients
