import DecisionPrinciples.V1
open Lean DecisionDSL DecisionDSL.Effectiveness DecisionDSL.Reconstruction.Explanation

structure Input where
  problem : Problem
  routes : List (String × List Route)
  readings : Option (List Reading)
  deriving FromJson

structure Trial where
  input : Input
  observed : String
  deriving FromJson

def trace (x : Input) : Except String (Json × Option (List String)) := do
  let p := x.problem
  let menu := p.plans.map (·.key)
  let keys := x.routes.map Prod.fst
  unless keys.length == 2 && menu.all keys.contains && p.goals.length <= 3 do
    throw "Expected a route list for both plans and at most three supported goals"
  let xs := reference p x.routes
  let base := compareEffects p xs
  let changes := perturb p xs
  let mut fields := [("reference",toJson base),("changes",toJson changes)]
  let mut scored := none
  if let some inputs := x.readings then
    let report := audit p inputs true
    let actor := audit p inputs false
    if report.possible.isEmpty || actor.possible.isEmpty then throw "Invalid or inconsistent comparison"
    fields := fields ++ [("report",toJson report),("actorOnly",toJson actor)]
    scored := some report.possible
  return (Json.mkObj fields,scored)

def evaluate (t : Trial) : Except String Json := do
  let (f,scored) ← trace t.input
  let menu := t.input.problem.plans.map (·.key)
  let grade := match scored with
    | none => "unreviewed"
    | some kept => match Reconstruction.assess menu t.observed kept with
      | .singlesOut => "match"
      | .leavesOpen => "open"
      | .conflicts => "rival"
      | _ => "invalid"
  return Json.mkObj [("forward",f),("grade",toJson grade)]

def main : IO Unit := do
  let input ← IO.getStdin
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    match (Json.parse line).bind (fun j => (fromJson? j).bind evaluate) with
    | .error err => throw (IO.userError err)
    | .ok value => IO.println value.compress
