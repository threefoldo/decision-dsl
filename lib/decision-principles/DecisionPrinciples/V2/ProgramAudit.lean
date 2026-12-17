import DecisionPrinciples.V2.Program

/-! The story record returns after execution. A reason for acting, a change
    of mind and an observed outcome are three different questions. -/
namespace DecisionDSL.V2.Program
open Lean NarrativeGraph

structure Reading where
  hypotheses : List Node
  eventSteps : List Step
  coverage : CoverageReport
  /-- Event evidence alone can hold for either side of a tie. -/
  actionExplained : Bool
  allEventsExplained : Bool
  deriving ToJson

inductive OutcomeStatus where
  | expected | possible | unexpected | unmodeled
  deriving ToJson, DecidableEq, Repr

structure OutcomeCheck where
  event : Node
  effect : Option Node
  status : OutcomeStatus
  deriving ToJson

/-- Compare only a directly specified effect of the recorded option against
    the exact outcome. Clearing a prerequisite never implies the end itself. -/
def checkOutcome (s : StoryPayload) (event : Node) : OutcomeCheck :=
  let missing := OutcomeCheck.mk event none .unmodeled
  match actions s.dots, event.atom with
  | [(p,a)], ⟨"later_outcome",[q,c]⟩ =>
    if p != q then missing else
    let effect := s.inputs.find? fun n =>
      n.phase == .before && ["establishes","may_establish","leaves_unmet"].contains n.atom.pred && n.atom.args == [a,c]
    match effect with
    | none => missing
    | some e =>
      let status := match e.atom.pred with
        | "establishes" => OutcomeStatus.expected
        | "may_establish" => .possible
        | _ => .unexpected
      ⟨event,effect,status⟩
  | _, _ => missing

structure StoryAudit where
  assessment : Assessment
  withoutPolicy : Reading
  withPolicy : Reading
  shifts : List Reading
  outcomes : List OutcomeCheck
  deriving ToJson

private def readEvents (lib : Library) (s : StoryPayload) (before : Graph)
    (hs : List Node) (result : Grade) : Except String Reading := do
  unless validBridges s hs do throw "invalid retrospective assumptions"
  let later := (lib.worldKB ++ s.inputs).filter (·.phase != .before)
  let seed := {before with nodes := before.nodes ++ later ++ hs}
  let g := deriveLoop universalRules 12 seed
  unless stepAll universalRules g == g && maxDepthOf g.nodes ≤ 12 do
    throw "event trace exceeds the v2.1 audit bound"
  let coverage := auditCoverage g s.targets (some before) s.inventory
  let linked := result == .matchRecord && coverage.connected.contains "actual_action"
  return ⟨hs,g.steps.filter (!before.steps.contains ·),coverage,linked,linked && coverage.complete⟩

/-- The optional attention shift has its own evidence test. It cannot enter
    the policy. Show the same events with no order, the frozen order alone
    and each useful extra shift separately. -/
def explain (lib : Library) (w : Window) (p : Policy) : Except String StoryAudit := do
  let a ← assess lib w p
  let (v,g) ← prepareGraph lib w.earlier
  let plain ← readEvents lib w.story g [] (grade (decideWith v []) a.recorded)
  let edges := a.forecast.decision.activeOrder
  let hs := edges.map fun (x,y) => mkHyp "outweighs" [p.actor,x,y] "policy/active-order"
  let ranked ← readEvents lib w.story g hs a.grade
  let mut shifts := []
  if a.grade == .matchRecord && w.story.dots.any (·.atom.pred == "changed_mind") then
    for r in a.forecast.decision.result.first do
      let shift := mkHyp "salience_shift" [p.actor,r] "hypothesis/attention"
      let reading ← readEvents lib w.story g (hs ++ [shift]) a.grade
      if reading.coverage.events.any (fun e =>
          e.event.atom.pred == "changed_mind" && e.status.credited && e.premises.contains shift) then
        shifts := reading :: shifts
  let outcomes := (w.story.dots.filter (·.atom.pred == "later_outcome")).map (checkOutcome w.story)
  return ⟨a,plain,ranked,shifts.reverse,outcomes⟩

end DecisionDSL.V2.Program
