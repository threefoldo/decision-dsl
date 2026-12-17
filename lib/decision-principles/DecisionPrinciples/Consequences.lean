import DecisionPrinciples.Effectiveness

namespace DecisionDSL.Consequences
open Effectiveness Reconstruction.Explanation

/-- Outcomes along a proposed route. None of these imply that the actor wants it. -/
inductive Stage where
  | resourceAvailable | productiveUse | prepared | performance | futureOpportunity
  | taskCompleted | timeAvailable | timeUsed | recovered | participated
  | contact | reciprocalExchange | supportiveBond
  | compliance | exposureEnds | riskReduced
  deriving Lean.FromJson, Lean.ToJson, DecidableEq, Repr

inductive Condition where
  | resourceUsedWell | practiceSuffices | preparationTransfers | resultOpensDoors
  | remainingRequirementsMet | timePutToUse | activityRestores | attendanceFeasible
  | responseReceived | exchangeBuildsSupport | complianceLasts | exposureMatters
  deriving Lean.ToJson, DecidableEq, Repr

structure Step where
  before : Stage
  requires : Condition
  after : Stage
  deriving Lean.ToJson, DecidableEq, Repr

/-- A candidate mechanism for each later stage. Each arrow has a separate
premise. Other mechanisms are considered separately at the endpoint. -/
def predecessor : Stage → Option (Stage × Condition)
  | .productiveUse => some (.resourceAvailable,.resourceUsedWell)
  | .prepared => some (.productiveUse,.practiceSuffices)
  | .performance => some (.prepared,.preparationTransfers)
  | .futureOpportunity => some (.performance,.resultOpensDoors)
  | .taskCompleted => some (.productiveUse,.remainingRequirementsMet)
  | .timeUsed => some (.timeAvailable,.timePutToUse)
  | .recovered => some (.timeUsed,.activityRestores)
  | .participated => some (.timeUsed,.attendanceFeasible)
  | .reciprocalExchange => some (.contact,.responseReceived)
  | .supportiveBond => some (.reciprocalExchange,.exchangeBuildsSupport)
  | .exposureEnds => some (.compliance,.complianceLasts)
  | .riskReduced => some (.exposureEnds,.exposureMatters)
  | _ => none

/-- Search backward, returning the steps in forward order. Unconnected endpoints
and paths exceeding the limit cannot be treated as successful explanations. -/
def derive (start target : Stage) : Nat → Option (List Step)
  | 0 => if start == target then some [] else none
  | n+1 => do
    if start == target then return []
    let (prev,gate) ← predecessor target
    let path ← derive start prev n
    return path ++ [⟨prev,gate,target⟩]

structure Test where
  goal : End
  start : Stage
  target : Stage
  deriving Lean.FromJson, Lean.ToJson

/-- A missing fact about an immediate effect, a shared link, or a separate
way for one of the actions to achieve the same later end. -/
inductive Premise where
  | initial (link : Link)
  | bridge (condition : Condition)
  | otherMeans (key : String)
  deriving Lean.ToJson, DecidableEq, Repr

abbrev Assignment := List (Premise × Bool)

def unknowns (xs : List Reading) (path : List Step) (menu : List String) : List Premise :=
  let missing := xs.filterMap fun (l,b) => if (fixed true b).isNone then some (Premise.initial l) else none
  missing ++ (path.map fun s => Premise.bridge s.requires).eraseDups ++ menu.map Premise.otherMeans

def assignments : List Premise → List Assignment
  | [] => [[]]
  | x::xs =>
    let rest := assignments xs
    rest.map ((x,true) :: ·) ++ rest.map ((x,false) :: ·)

def follows (start : Bool) (path : List Step) (a : Assignment) : Bool :=
  start && path.all fun s => a.contains (.bridge s.requires,true)

def reaches (key : String) (start : Bool) (path : List Step) (a : Assignment) : Bool :=
  follows start path a || a.contains (.otherMeans key,true)

theorem alternativeSuffices (key : String) (start : Bool) (path : List Step) (a : Assignment)
    (h : a.contains (.otherMeans key,true) = true) : reaches key start path a = true := by
  unfold reaches
  rw [h, Bool.or_true]

theorem noUnsupportedPath (steps : List Step) (a : Assignment) :
    follows false steps a = false := by simp [follows]

/-- Only the tested end changes. Count the terminal effect once, with no
additional votes for intermediate steps. -/
def propagate (goal : End) (xs : List Reading) (steps : List Step) (a : Assignment) : List Effect :=
  xs.map fun (l,b) =>
    let start := (fixed true b).getD (a.contains (.initial l,true))
    (l, if l.goal == goal then reaches l.key start steps a else start)

structure Scenario where
  inputs : Assignment
  world : World
  deriving Lean.ToJson

structure Summary where
  possible : List String
  exclusive : List String
  robust : List String
  canTie : Bool
  deriving Lean.ToJson, DecidableEq, Repr

/-- Distinguish possible under some priority, unique in some completion,
and unique across every completion. A cycle invalidates the comparison. -/
def summarize (menu : List String) (ws : List Scenario) : Summary :=
  let sets := ws.map (·.world.result.kept)
  if sets.isEmpty || sets.any (·.isEmpty) then ⟨[],[],[],false⟩ else
  ⟨menu.filter (fun k => sets.any (·.contains k)),
   menu.filter (fun k => sets.contains [k]),
   menu.filter (fun k => sets.all (· == [k])), sets.any (·.length > 1)⟩

/-- Branch on a premise only while both a target and a counterexample remain.
Dropping an unused premise keeps both values available. -/
def sufficientSets (wins : Scenario → Bool) (ws : List Scenario) : List Premise → List Assignment
  | [] => if !ws.isEmpty && ws.all wins then [[]] else []
  | x::xs =>
    if !ws.any wins then []
    else if ws.all wins then [[]]
    else
      let unconstrained := sufficientSets wins ws xs
      let use := [true,false].flatMap fun v =>
        let rest := ws.filter fun s => s.inputs.contains (x,v)
        (sufficientSets wins rest xs).map ((x,v) :: ·)
      let all := unconstrained ++ use
      let size := (all.map List.length).min?
      all.filter fun r => some r.length == size

def certificates (target : String) (ws : List Scenario) (vars : List Premise) : List Assignment :=
  sufficientSets (·.world.result.kept == [target]) ws vars

structure Report where
  steps : List Step
  unknown : List Premise
  direct : Summary
  broken : List (Condition × Summary)
  routeOnly : Summary
  full : Summary
  via : List (String × List Assignment)
  missing : List (String × List Assignment)
  examples : List Scenario
  deriving Lean.ToJson

def analyze (p : Problem) (xs : List Reading) (t : Test) : Except String Report := do
  let menu := p.plans.map (·.key)
  unless valid p (xs.map Prod.fst) && p.goals.contains t.goal do throw "Invalid effect grid or goal"
  let some path := derive t.start t.target 4 | throw "No route"
  if path.isEmpty then throw "Expected a later stage"
  let vars := unknowns xs path menu
  if vars.length > 10 then throw "Too many unresolved premises for exhaustive comparison"
  let worlds := (assignments vars).map fun a =>
    Scenario.mk a (compareEffects p (propagate t.goal xs path a))
  let restricted := worlds.filter fun w => menu.all fun k => w.inputs.contains (.otherMeans k,false)
  let only := fun (skip : Option Condition) => summarize menu (restricted.filter fun w =>
    path.all fun step => w.inputs.contains (.bridge step.requires, some step.requires != skip))
  let full := summarize menu worlds
  if full.possible.isEmpty then throw "Inconsistent comparison"
  let missing := menu.map fun k => (k,certificates k worlds vars)
  -- Require the tested goal itself to distinguish the sole winner. A rival
  -- selected by an unrelated reason is not evidence for this mechanism.
  let routeVars := unknowns xs path []
  let via := menu.map fun k =>
    let name := ((Lean.toJson t.goal).getStr?).toOption.getD ""
    let wins := fun (s : Scenario) =>
      s.world.result.kept == [k] && s.world.reasons.contains ⟨name,k⟩
    (k,sufficientSets wins restricted routeVars)
  let examples := (menu.map (fun k => [k]) ++ [menu]).filterMap fun kept =>
    (restricted ++ worlds).find? (·.world.result.kept == kept)
  return ⟨path,vars,only none,path.map (fun s => (s.requires,only (some s.requires))),
    summarize menu restricted,full,via,missing,examples⟩

end DecisionDSL.Consequences
