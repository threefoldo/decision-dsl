import DecisionPrinciples.RivalMotives

namespace DecisionDSL.FollowThrough

/-- One candidate's full set of possible responses to a particular menu. -/
structure Prediction where
  rule : String
  kept : List String
  deriving Lean.FromJson, Lean.ToJson, DecidableEq, Repr

structure Menu where
  keys : List String
  predictions : List Prediction
  deriving Lean.FromJson, Lean.ToJson

def valid (m : Menu) : Bool :=
  let names := m.predictions.map (·.rule)
  m.keys.length ≥ 2 && m.keys.eraseDups == m.keys && !names.isEmpty &&
    names.eraseDups == names && m.predictions.all fun r =>
      !r.kept.isEmpty && r.kept.eraseDups == r.kept && r.kept.all m.keys.contains

/-- A strict initial explanation has to pick the first action alone.
A separate sensitivity run also admits rules that merely allowed it. -/
def nominate (m : Menu) (answer : String) (strict : Bool) : List String :=
  (m.predictions.filter fun r => r.kept.contains answer &&
    (!strict || r.kept.length == 1)).map (·.rule)

/-- Only previously surviving rules can predict a later choice. -/
def forecast (active : List String) (m : Menu) : List Prediction :=
  m.predictions.filter fun r => active.contains r.rule

def retain (active : List String) (ps : List Prediction) (answer : String) : List String :=
  active.filter fun name => ps.any fun r => r.rule == name && r.kept.contains answer

theorem noReturn (active : List String) (ps : List Prediction) (answer name : String)
    (h : name ∈ retain active ps answer) : name ∈ active :=
  (List.mem_filter.mp h).1

/-- No answer to this menu could fit both members of a disjoint pair. -/
def separates (ps : List Prediction) : Bool :=
  ps.any fun x => ps.any fun y =>
    x.rule != y.rule && !x.kept.any y.kept.contains

structure Step where
  before : List String
  predictions : List Prediction
  separates : Bool
  removed : List String
  remaining : List String
  deriving Lean.ToJson, DecidableEq, Repr

def update (active : List String) (m : Menu) (answer : String) : Step :=
  let predicted := forecast active m
  let after := retain active predicted answer
  ⟨active,predicted,separates predicted,active.filter (!after.contains ·),after⟩

structure Trace where
  initial : List String
  steps : List Step
  finalRules : List String
  deriving Lean.ToJson, DecidableEq, Repr

/-- Each choice becomes available to the following step only after scoring.
Require one menu per response and an unchanged set of policies. -/
def replay (menus : List Menu) (answers : List String) (strict : Bool) : Except String Trace := do
  let m::ms := menus | throw "Missing first menu"
  let a::rest := answers | throw "Missing first response"
  let names := m.predictions.map (·.rule)
  unless ms.length == rest.length && menus.all valid &&
      menus.all (fun x => x.predictions.length == names.length && x.predictions.all (names.contains ·.rule))
      && (menus.zip answers).all (fun (x,k) => x.keys.contains k) do throw "Inconsistent series"
  let first := nominate m a strict
  let mut active := first
  let mut steps := #[]
  for (menu,answer) in ms.zip rest do
    let step := update active menu answer
    steps := steps.push step
    active := step.remaining
  return ⟨first,steps.toList,active⟩

/-- The proposed social engagement and leaving home are separate features.
Either can change without a change of companion. -/
structure SocialPlan extends RivalMotives.Plan where
  social : Option Bool
  outing : Option Bool
  deriving Lean.FromJson

def socialMenu (plans : List SocialPlan) : Except String Menu := do
  let ps := plans.map (·.toPlan)
  unless ps.all RivalMotives.consistent do throw "Inconsistent social features"
  let aims := RivalMotives.rivals.map fun aim =>
    let r := RivalMotives.predictAim ps [] aim
    Prediction.mk (((Lean.toJson aim).getStr?).toOption.getD "") r.kept
  let avoid := fun (name : String) (test : SocialPlan → Option Bool) =>
    let opts : List (Reconstruction.Explanation.OptionModel String) :=
      ps.map fun p => ⟨p.key,none,true⟩
    let kept := Reconstruction.Motives.possibleWinners opts [fun o =>
      ((plans.find? (·.key == o.action)).bind test).map (!·)]
    Prediction.mk name kept
  return ⟨ps.map (·.key),aims ++ [avoid "skipEvent" (·.social),avoid "stayIn" (·.outing)]⟩

end DecisionDSL.FollowThrough
