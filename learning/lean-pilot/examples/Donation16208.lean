import DecisionPrinciples.V1

-- Historical entry points. Canonical data-only cases: lib/decision-principles/studies/requirements/Examples.lean.
namespace Donation16208

inductive Venue where
  | taskPayment | charityWebsite
  deriving DecidableEq

structure GiftSetting where
  venue : Venue
  reviewedTogetherWithDaughter : Option Bool

-- Case 16208, turn 14: reserve this gift for the website after a joint review.
def matchesStatedPlan (setting : GiftSetting) : Option Bool :=
  if setting.venue == .charityWebsite then setting.reviewedTogetherWithDaughter
  else some false

-- The task offers 0..200 cents. Zero leaves this particular gift for later.
-- Every positive amount gives part of it now through the task.
def chooseAmount (giftNowMeetsPlan : Option Bool) : Option Nat :=
  DecisionDSL.choosePreserving (List.range 201)
    (fun cents => if cents == 0 then .defer else .act ())
    (fun () => giftNowMeetsPlan)

def decision : Option Nat :=
  chooseAmount (matchesStatedPlan ⟨.taskPayment, none⟩)

-- Preserve the original example's two-input entry point.
def chooseTaskGift (wantsToGiveOnWebsiteWithDaughter : Bool)
    (taskGiftWouldCarryOutThatPlan : Bool) : Option Nat :=
  chooseAmount (if wantsToGiveOnWebsiteWithDaughter then some taskGiftWouldCarryOutThatPlan else none)

#guard decision == some 0
#guard chooseTaskGift true false == decision
#guard chooseTaskGift true true == none
#guard chooseTaskGift false false == none
#guard chooseAmount (matchesStatedPlan ⟨.charityWebsite, none⟩) == none
#eval decision

end Donation16208
