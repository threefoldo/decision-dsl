import DecisionPrinciples.V1

open DecisionDSL.Reconstruction DecisionDSL.Reconstruction.Explanation
open DecisionDSL.Reconstruction.Motives

namespace HappyDB29865
-- A bad workday and more bad news preceded the decision to get a treat.
-- The extra option of resting at home is a proposed comparison.
private def situation : Evidence := ⟨"29865","intended a personal treat",[],[.reward]⟩
private def badDay : Clue := ⟨"29865","bad day and further bad news",.additional,.strain⟩
private def inside : OptionModel String := ⟨"inside",some [.indulge,.sensory],true⟩
private def window : OptionModel String := ⟨"window",some [.indulge,.sensory],true⟩
private def home : OptionModel String := ⟨"rest",some [.rest],true⟩
private def menu := [inside,window,home]
-- A person can assess the selection visually inside. Window access is an
-- analyst assumption. Its absence is not inferred from the choice.
private def inspect : Pressure String :=
  ⟨"inspect before ordering",fun a => some (a == "inside")⟩

#guard (Motives.reconstruct menu situation badDay inspect "inside").map (·.fit) == [.leavesOpen]
#guard support situation badDay ⟨.indulge,.reward,.regulateMood⟩ == .additionalClue
#guard throughEnds menu situation .regulateMood inspect ==
  [(.reward,⟨["inside","window"],["inside"],["inside"]⟩)]
#guard (comparePriorities menu .regulateMood ⟨"window access unknown",fun a =>
    if a == "window" then none else inspect.satisfies a⟩ (some .reward)).motiveFirst ==
    ["inside","window"]
#guard (comparePriorities menu .regulateMood ⟨"either counter permits inspection",fun a =>
    some (a != "rest")⟩ (some .reward)).motiveFirst == ["inside","window"]

-- Preserve a social opportunity at both counters. Seeing the selection may
-- create anticipation, a possible benefit beyond checking quality.
open DecisionDSL.MoodRepair
#guard distinctivePathways [.browsing,.conversation] [.conversation] (· == .anticipation) ==
  [(.browsing,.anticipation)]
#guard distinctivePathways [.browsing,.conversation] [.conversation] (· == .socialConnection) == []
-- A coworker's offer was a separate interaction after ordering. It could
-- affect the experience without explaining the earlier decision.
private def later : Clue := ⟨"29865","coworker offered to pay",.later,.relationship⟩
#guard (Motives.reconstruct menu situation later inspect "inside").isEmpty
end HappyDB29865

namespace HappyDB78836
private def visit : OptionModel String := ⟨"drive",some [.contact,.participate],true⟩
private def skipVisit : OptionModel String := ⟨"stay",some [.avoidEffort],true⟩
private def call : OptionModel String := ⟨"video",some [.contact,.participate],true⟩
private def shortTrip : Pressure String := ⟨"avoid long travel",fun a => some (a != "drive")⟩

-- Two priority orders predict different actions in the pair.
#guard comparePriorities [visit,skipVisit] .sustainBond shortTrip ==
  ⟨["drive"],["drive"],["stay"]⟩
-- If video counts equally as contact and is feasible, both orders pick it.
#guard comparePriorities [visit,skipVisit,call] .sustainBond shortTrip ==
  ⟨["drive","video"],["video"],["video"]⟩
-- If video is unavailable the two priority orders disagree again.
#guard comparePriorities [visit,skipVisit,{call with feasible := false}] .sustainBond shortTrip ==
  ⟨["drive"],["drive"],["stay"]⟩
end HappyDB78836

namespace HappyDB71635
-- Access to a performance does not establish personal interaction. Test a
-- proposed missing premise using the existing general contact rule.
private def showUp : OptionModel String := ⟨"venue",some [.timedAccess,.sensory],true⟩
private def listen : OptionModel String := ⟨"recording",some [.sensory],true⟩
private def stream : OptionModel String := ⟨"stream",some [.timedAccess],true⟩
private def travel : Pressure String := ⟨"avoid travel",fun a => some (a != "venue")⟩

#guard !(paths showUp).any (·.motive == .sustainBond)
-- Suppose a conversation with the performer was anticipated only at the venue.
private def greet := {showUp with routes := some [.timedAccess,.sensory,.contact]}
#guard comparePriorities [greet,listen,stream] .sustainBond travel ==
  ⟨["venue"],["venue"],["recording","stream"]⟩
-- A remote conversation offering the same contact changes the result again.
private def chat := {stream with routes := some [.timedAccess,.contact]}
#guard comparePriorities [greet,listen,chat] .sustainBond travel ==
  ⟨["venue","stream"],["stream"],["stream"]⟩
end HappyDB71635
