import DecisionPrinciples.V1
open Lean DecisionDSL DecisionDSL.Effectiveness DecisionDSL.Consequences

structure Input where
  problem : Problem
  readings : List Reading
  test : Test
  deriving FromJson

structure Trial where
  input : Input
  observed : String
  deriving FromJson

def evaluate (t : Trial) : Except String Json := do
  let x := t.input
  let f ← analyze x.problem x.readings x.test
  let menu := x.problem.plans.map (·.key)
  let grade := match Reconstruction.assess menu t.observed f.full.possible with
    | .singlesOut => "match"
    | .leavesOpen => "open"
    | .conflicts => "rival"
    | _ => "invalid"
  return Json.mkObj [("forward",toJson f),("grade",toJson grade)]

def main : IO Unit := do
  let input ← IO.getStdin
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    match (Json.parse line).bind (fun j => (fromJson? j).bind evaluate) with
    | .error err => throw (IO.userError err)
    | .ok value => IO.println value.compress
