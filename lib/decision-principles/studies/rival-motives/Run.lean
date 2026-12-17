import DecisionPrinciples.V1
open Lean DecisionDSL DecisionDSL.RivalMotives

structure Problem where
  plans : List Plan
  clues : List Clue
  deriving FromJson

structure Trial where
  problem : Problem
  observed : String
  deriving FromJson

def trace (p : Problem) : Except String (Analysis × Json) := do
  let r ← analyze p.plans p.clues
  let needs := r.predictions.map fun a => (a.aim,missingFeatures a)
  let same := (p.plans.map fun plan =>
    (plan.key,(r.predictions.filter (·.kept == [plan.key])).map (·.aim)))
  return (r,Json.mkObj [("analysis",toJson r),("needs",toJson needs),("sameChoice",toJson same)])

def evaluate (t : Trial) : Except String Json := do
  let (r,forward) ← trace t.problem
  let grade := fun (f : Finding) =>
    match Reconstruction.assess (t.problem.plans.map (·.key)) t.observed f.kept with
    | .singlesOut => "match"
    | .conflicts => "rival"
    | .leavesOpen => "open"
    | _ => "invalid"
  return Json.mkObj [("forward",forward),("grade",toJson (grade r.evidence)),
    ("ifAvailable",toJson (grade r.ifAvailable)),("contextOnly",toJson (grade r.contextOnly))]

def probes (ps : List Probe) : Except String Json := do
  for p in ps do
    let _ ← analyze p.plans []
    unless p.plans.all (·.available == some true) do throw "Probes require both options"
  let core := [Aim.solitude,.avoidPerson,.recovery,.obligation]
  let matrix := ps.map fun p => (p.name,rivals.map fun a => (a,(predictAim p.plans [] a).kept))
  return Json.mkObj [("matrix",toJson matrix),("core",toJson (pairs ps core)),("pairs",toJson (pairs ps rivals))]

def main (args : List String) : IO Unit := do
  let input ← IO.getStdin
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    let run := fun (j : Json) => if args == ["--probes"] then (fromJson? j).bind probes
                                else (fromJson? j).bind evaluate
    match (Json.parse line).bind run with
    | .error err => throw (IO.userError err)
    | .ok value => IO.println value.compress
