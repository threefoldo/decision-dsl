import DecisionPrinciples.Motives

namespace DecisionDSL.Abduction
open Reconstruction Reconstruction.Explanation Reconstruction.Motives

/-- Observations, never a choice label. A question need not imply doubt. -/
inductive Fact where
  | need | helpAim | effective | pooling | duty | allocationQuery | impactQuery
  | distrust | verifyFirst | confidence | failure | lowImpact | otherUse
  | scarcity | earningsGoal | room | jointApproval | otherResponsibility
  | smallCost | effortCost | feelUseful | procedureConcern
  deriving DecidableEq, Repr, Lean.FromJson, Lean.ToJson

structure Alternative where
  key : String
  routes : List Route
  deriving Lean.FromJson

structure Situation where
  menu : List Alternative
  facts : List Fact
  deriving Lean.FromJson

structure Candidate where
  principle : String
  path : Path
  anchors : List Fact
  gaps : List String
  blockers : List Fact := []
  deriving Lean.ToJson

/-- A route is a hypothesis about what the action affords. These rules add
conditions for a route to matter. An absent premise incurs one unit of cost.
The shared premise that this consideration takes priority is always implicit. -/
def hypotheses (facts : List Fact) : List Candidate :=
  let has := fun f => facts.contains f
  let found := fun (fs : List Fact) => fs.filter has
  let missing := fun (ok : Bool) (s : String) => if ok then [] else [s]
  let impact := has .pooling || has .effective
  let base : List Candidate := [
    ⟨"help", ⟨.assistance, .care, .helpOthers⟩, found [.need,.helpAim,.pooling,.effective],
      missing (has .helpAim) "The person wants to help someone in need." ++
      missing impact "The contribution can make a difference." ++
      missing (has .effective || has .confidence) "They expect the help to reach its destination.",
      found [.failure]⟩,
    ⟨"protectReserve", ⟨.reserve, .security, .financialResilience⟩, found [.scarcity,.earningsGoal],
      missing (has .scarcity || has .earningsGoal) "The person needs to preserve resources." ++
      ["Even the smallest expenditure would breach the desired reserve."], found [.room]⟩]
  let extra : List Candidate := [
    ⟨"opportunityCost", ⟨.preserveOption,.autonomy,.gainIndependence⟩, found [.otherUse],
      ["The uses compete for the same resources.", "Keeping control makes the other use possible."], []⟩,
    ⟨"verification", ⟨.screenClaims,.reliability,.applyStandards⟩, found [.verifyFirst],
      missing (has .verifyFirst) "Verification is required before acting." ++
      ["The standard remains unmet.", "Waiting allows a check before any later commitment."], []⟩,
    ⟨"avoidUncertainty", ⟨.lowerExposure,.security,.avoidHarm⟩, found [.distrust],
      missing (has .distrust) "The person doubts the claim." ++ ["Material uncertainty remains.", "The person prefers avoiding this exposure."], []⟩,
    ⟨"limitedEffect", ⟨.wait,.economy,.financialResilience⟩, found [.lowImpact,.failure],
      missing (has .lowImpact || has .failure) "The person expects little impact." ++ ["The expected benefit is too small to justify spending now."], []⟩,
    ⟨"honorDuty", ⟨.participate,.duty,.honorCommitment⟩, found [.duty],
      ["Participation here fulfills the obligation."], []⟩,
    ⟨"sharedAuthority", ⟨.meetStandard,.duty,.applyStandards⟩, found [.jointApproval],
      ["Acting now would bypass required consent."], []⟩]
  base ++ extra.filter fun c => !c.anchors.isEmpty ||
    (has .allocationQuery && (c.path.route == .screenClaims || c.path.route == .lowerExposure)) ||
    (has .impactQuery && c.path.route == .wait)

structure Chain extends Candidate where
  kept : List String
  deriving Lean.ToJson

def Chain.cost (c : Chain) : Nat × Nat := (if c.anchors.isEmpty then 1 else 0, c.gaps.length)

/-- Only paths admitted by the means–end library may compete. A shared
path keeps all matching alternatives. An unavailable path explains nothing. -/
def generate (s : Situation) : List Chain :=
  let options : List (OptionModel String) := s.menu.map fun a => ⟨a.key, some a.routes, true⟩
  let cs := (hypotheses s.facts).filterMap fun c =>
    let servesPath := fun p => (paths p).contains c.path
    if !options.any servesPath then none else
    let kept := if !c.blockers.isEmpty then [] else
      possibleWinners options [fun p => some (servesPath p)]
    some ({toCandidate := c, kept} : Chain)
  cs.mergeSort fun a b => a.cost.1 < b.cost.1 || (a.cost.1 == b.cost.1 && a.cost.2 ≤ b.cost.2)

def directions (cs : List Chain) : List String :=
  (cs.filter fun c => !c.anchors.isEmpty && c.kept.length == 1).flatMap (·.kept) |>.eraseDups

/-- Only the audit sees the recorded action. No tie-breaking by the answer. -/
def audit (keys : List String) (cs : List Chain) (observed : String) : String :=
  let ds := directions cs
  if ds.isEmpty then "noAnchor"
  else match assess keys observed ds with
    | .singlesOut => "alignedOnly"
    | .conflicts => "rivalOnly"
    | .invalidMenu => "invalid"
    | _ => "bothSides"

end DecisionDSL.Abduction
