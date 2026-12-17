import DecisionPrinciples.Abduction

namespace DecisionDSL.Standards
open Reconstruction Abduction

/-- One comparison concerns a particular proposal. Roles describe the options
independently of what was chosen. Unknown roles keep the comparison open. -/
structure Plan where
  key : String
  participates : Option Bool
  deriving Lean.FromJson

inductive Signal where
  | priorAct | routine | conditionalPractice | spareRequired | otherAct | enough
  | peerAsked | peerActs | peerDeclines | adviceAsked | advice | adviceAgainst
  | sharedBurden | sharingQuery | othersParticipate | othersDecline
  | lowCost | affordable | valuedBenefit | ineffective
  | checkRequired | unverified | verified | favorableReport | deliveryStandard
  deriving Lean.FromJson, Lean.ToJson, DecidableEq, Repr

structure Evidence where
  signals : List Signal
  reportedShare : Option Nat
  preferredShare : Option Nat
  deriving Lean.FromJson

inductive Status where
  | conditional | incomplete | sensitivity
  deriving Lean.ToJson, DecidableEq, Repr

structure Test where
  rule : String
  basis : List Signal
  aim : String
  implication : String
  assumptions : List String
  status : Status
  kept : List String
  deriving Lean.ToJson

/-- A binary recommendation still has to distinguish the actual options.
A shared feature, missing role or absent winner leaves the menu intact. -/
def comparePlans (plans : List Plan) (target : Option Bool) : List String :=
  let keys := plans.map (·.key)
  if keys.eraseDups.length != keys.length then [] else
  let selection := chooseByRequirement keys fun k =>
    (plans.find? (·.key == k)).bind fun p => do
      return (← p.participates) == (← target)
  match selection with
  | some k => [k]
  | none => keys

/-- Translate the limited overlap with the earlier dictionary in Lean.
A question, expressed doubt or a bare commitment cannot satisfy a standard. -/
def supplement (prior : List Fact) (e : Evidence) : Evidence :=
  let extra := prior.filterMap fun
    | .need | .helpAim => some Signal.valuedBenefit
    | .room => some .affordable
    | .failure => some .ineffective
    | .smallCost => some .lowCost
    | .verifyFirst => some .checkRequired
    | .confidence => some .favorableReport
    | _ => none
  {e with signals := (e.signals ++ extra).eraseDups}

/-- Participation and nonparticipation are symmetric. Neither silence
nor two conflicting examples can supply a unique direction. -/
def indicated (positive negative : Bool) : Option Bool :=
  if positive == negative then none else some positive

def tests (plans : List Plan) (e : Evidence) : List Test := Id.run do
  let has := fun s => e.signals.contains s
  let build := fun (stress : Bool) (rule : String) (signals : List Signal) (aim step : String)
      (gaps : List String) (target : Option Bool) =>
    let status := if stress then Status.sensitivity else if target.isSome then .conditional else .incomplete
    Test.mk rule (signals.filter has) aim step gaps status (comparePlans plans target)
  let make := build false
  let mut rows := []
  let past := [Signal.priorAct,.routine,.conditionalPractice,.enough,.otherAct]
  if has .enough && (has .otherAct || has .priorAct) then
    rows := rows ++ [make "priorCommitment" past "Respect an existing limit"
      "The prior effort already meets the stated obligation." ["This limit covers the current request."] (some false)]
  if has .routine then
    rows := rows ++ [make "priorCommitment" past "Keep a regular practice"
      "Participation continues the stated practice." ["This occasion qualifies."] (some true)]
  if has .spareRequired then
    rows := rows ++ [make "priorCommitment" [.spareRequired,.affordable] "Preserve necessary resources"
      "Having spare resources only permits action. It does not require it."
      ["A reason to act once the condition holds is still missing."] none]
  if has .conditionalPractice then
    rows := rows ++ [make "priorCommitment" (past ++ [.affordable]) "Keep a conditional practice"
      "The practice applies when there are spare resources."
      ["The reported practice still applies in this setting."] (if has .affordable then some true else none)]
  if has .priorAct && !has .routine && !has .enough && !has .conditionalPractice then
    rows := rows ++ [make "priorCommitment" past "Maintain consistency"
      "Repeating continues a prior action." ["The person wants continuity."] (some true),
      make "priorCommitment" past "Limit repeated obligations"
      "Stopping avoids a second outlay." ["The earlier action was enough for this period."] (some false)]
  for (name,asked,positive,negative,step) in [
      ("advice",Signal.adviceAsked,Signal.advice,Signal.adviceAgainst,
        "Follow the recommendation about whether to take part."),
      ("peerExample",.peerAsked,.peerActs,.peerDeclines,
        "Follow the peer’s example on whether to take part.")] do
    if has asked || has positive || has negative then
      let target := if has asked then indicated (has positive) (has negative) else none
      rows := rows ++ [make name [asked,positive,negative] "Use another person as a guide" step
        ["The actor sought this guidance and received it before deciding.",
         "The actor treats it as a guide to participation, beyond choosing an amount."] target]
  if has .sharedBurden || has .sharingQuery then
    let share := if has .sharedBurden then indicated (has .othersParticipate) (has .othersDecline) else none
    rows := rows ++ [make "fairness" [.sharedBurden,.sharingQuery,.othersParticipate,.othersDecline]
      "Share the burden equally" "Match the participation of others facing the same obligation."
      ["The actor favors equal participation.", "Comparable peers have a known participation status."] share]
    if has .sharedBurden && !has .othersParticipate && !has .othersDecline then
      for yes in [true,false] do
        rows := rows ++ [build true "fairness" [.sharedBurden] "Share the burden equally"
          (if yes then "Suppose comparable peers participate." else "Suppose comparable peers decline.")
          ["The person wants to match those peers."] (some yes)]
  if has .lowCost || has .affordable then
    rows := rows ++ [make "perceivedCost" [.lowCost,.affordable,.valuedBenefit,.ineffective] "Pursue a valued benefit at tolerable cost"
      "A tolerable cost can clear a barrier to a valued benefit."
      ["The cost is tolerable for the relevant option.", "This option uniquely delivers a benefit worth that cost."]
      (if has .valuedBenefit && !has .ineffective then some true else none)]
  if has .checkRequired || has .unverified || has .verified || has .favorableReport || has .deliveryStandard then
    let veto := has .checkRequired && has .unverified && !has .verified
    rows := rows ++ [make "trustRequirement" [.checkRequired,.unverified,.verified,.favorableReport,.deliveryStandard]
      "Avoid acting before verification" "An unmet prerequisite can rule out acting now. Passing it only permits action."
      ["The check is mandatory and remains unmet.", "Deferral preserves the opportunity to check."]
      (if veto then some false else none)]
  if let some bound := e.preferredShare then
    let met := e.reportedShare.map (fun n => decide (n > bound))
    rows := rows ++ [build true "trustThreshold" [] "Test a stricter standard"
      s!"Would the reported share exceed {bound}% if the preference were binding?"
      ["Program spending measures the desired direct benefit.", "The stated preference is mandatory."]
      (if met == some false then some false else none)]
  return rows

def directions (rows : List Test) : List String :=
  ((rows.filter fun t => t.status == .conditional && t.kept.length == 1).flatMap (·.kept)).eraseDups

def score (keys possible : List String) (observed : String) : String :=
  if possible.isEmpty then "noAnchor" else
    match assess keys observed possible with
    | .singlesOut => "alignedOnly"
    | .conflicts => "rivalOnly"
    | .invalidMenu => "invalid"
    | _ => "bothSides"

end DecisionDSL.Standards
