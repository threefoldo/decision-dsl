import DecisionPrinciples.V1

-- Historical entry points. Canonical data-only cases: lib/decision-principles/studies/requirements/Examples.lean.
namespace Donation19183

inductive Response where
  | giveNow | leaveOpen
  deriving DecidableEq, Repr

-- Turns 12, 14 and 16: the participant wants to check how the money is used.
-- Turn 20: they still want to look further before deciding. The present timing
-- question is whether to commit now or leave the donation open.
def decideTiming (finishedOwnReview : Option Bool) : Option Response :=
  DecisionDSL.choosePreserving [.giveNow, .leaveOpen]
    (fun response => if response == .giveNow then .act () else .defer)
    (fun () => finishedOwnReview)

-- Compare with the response to the 50-cent proposal, turns 21–24.
#guard decideTiming (some false) == some .leaveOpen
-- Finishing the review removes this reason to wait. It does not compel a gift.
#guard decideTiming (some true) == none
#guard decideTiming none == none
#eval decideTiming (some false)

end Donation19183
