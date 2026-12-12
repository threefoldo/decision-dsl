import DecisionPrinciples.V1

namespace CasinoDialogue3
open DecisionDSL DecisionDSL.Reconstruction

-- Turn 11 is scored from the proposer's perspective. Priorities were expressed
-- before submission; near equality is hypothesized, repayment explicitly stated.
def food := allocateByPriority 3 (some .high) (some .low)
def wood := allocateByPriority 3 (some .low) (some .high)
def water := evenDivisions 3
#guard water == [⟨1,2⟩, ⟨2,1⟩]
#guard assess water ⟨1,2⟩ water == .leavesOpen
#guard returnConcession (some .second) water == some ⟨1,2⟩
#guard assess water ⟨1,2⟩ (returnConcession (some .second) water).toList == .singlesOut
#guard (([food, returnConcession (some .second) water, wood].mapM id).map
  (List.map Division.first)) == some [3,1,0]
#guard returnConcession none water == none
#guard returnConcession (some .first) water == some ⟨2,1⟩

-- Dialogue 223: as a rival explanation of the same water split, one unit
-- meets the proposer's boiling need; model giving away the unneeded remainder.
#guard Basic.satisfice Nat.cast 1 [0,1,2,3] == some 1
-- Dialogue 251: a reserve of one unit for the lower-priority party rules out
-- giving all wood to the other party. This exposes the conflict with exclusive exchange.
#guard compatibleOptions (allocateByPriority 3 (some .low) (some .high)).toList
  [fun split => some (split.first ≥ 1)] == []
end CasinoDialogue3

open DecisionDSL DecisionDSL.Reconstruction in
-- Dialogue 4, participant 1 gives the second party extra water after the food concession.
#guard returnConcession (some .second) (evenDivisions 3) == some ⟨1,2⟩

open DecisionDSL in
-- Dialogue 6: the explicitly negotiated high/low swap, food then wood,
-- from participant 2's viewpoint; the water division doesn't follow from it.
#guard [allocateByPriority 3 (some .high) (some .low),
        allocateByPriority 3 (some .low) (some .high)] == [some ⟨3,0⟩, some ⟨0,3⟩]
