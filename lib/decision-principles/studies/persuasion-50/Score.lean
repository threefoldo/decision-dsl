import DecisionPrinciples.V1
open Lean DecisionDSL.Reconstruction DecisionDSL.Reconstruction.Explanation

structure Trial where
  observed : String
  kept : List String
  deriving FromJson

def scoreTrial (r : Trial) : String :=
  match assess ["G","K"] r.observed r.kept with
  | .singlesOut => "single"
  | .leavesOpen => "open"
  | .conflicts => "contrary"
  | _ => "invalid"

def main : IO Unit := do
  let input ← IO.getStdin
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    match (Json.parse line).bind (fun j => (fromJson? j).map scoreTrial) with
    | .error err => throw (IO.userError err)
    | .ok fit => IO.println (toJson fit).compress
