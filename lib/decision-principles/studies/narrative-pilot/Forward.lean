import DecisionPrinciples.V1

/- The input type deliberately lacks an observed answer. The older transfer
   scorer recomputes every test after predictions have been frozen. -/
open Lean DecisionDSL.Standards

structure Problem where
  plans : List Plan
  evidence : Evidence
  deriving FromJson

def forward (p : Problem) : Json :=
  let rows := tests p.plans p.evidence
  Json.mkObj [("tests", toJson rows), ("directions", toJson (directions rows))]

def main : IO Unit := do
  let input ← IO.getStdin
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    match (Json.parse line).bind (fun j => (fromJson? j).map forward) with
    | .error err => throw (IO.userError err)
    | .ok value => IO.println value.compress
