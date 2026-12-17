import DecisionPrinciples.V1
open Lean DecisionDSL DecisionDSL.Priority

structure Problem where
  plans : List Standards.Plan
  evidence : Standards.Evidence
  goals : List (String × List String)
  stated : List String
  claims : List Claim
  deriving FromJson

structure Trial where
  problem : Problem
  observed : String
  deriving FromJson

def trace (p : Problem) : Json × Result :=
  let menu := p.plans.map (·.key)
  let tests := Standards.tests p.plans p.evidence
  let rs := collect p.goals tests
  let edges := ((p.claims.filter (admissible rs)).map (fun c => (c.first,c.second))).eraseDups
  let run := resolve menu rs
  let result := run edges
  let stress := statedOverRoutine rs p.stated tests
  let extras := menu.map fun k => (k,witnesses menu rs edges k)
  let minus := edges.map fun e => (e,run (edges.erase e))
  (Json.mkObj [("reasons",toJson rs), ("edges",toJson edges), ("unranked",toJson (run [])),
    ("source",toJson result), ("remove",toJson minus), ("reverse",toJson (run (edges.map Prod.swap))),
    ("extra",toJson extras), ("hypothesis",toJson stress), ("statedFirst",toJson (run stress)),
    ("routineFirst",toJson (run (stress.map Prod.swap)))], result)

def evaluate (t : Trial) : Json :=
  let (f,r) := trace t.problem
  let grade := if r.kept.isEmpty then "invalid" else
    match Reconstruction.assess (t.problem.plans.map (·.key)) t.observed r.kept with
    | .singlesOut => "match"
    | .conflicts => "rival"
    | .leavesOpen => "open"
    | _ => "invalid"
  Json.mkObj [("forward",f), ("grade",toJson grade)]

def main : IO Unit := do
  let input ← IO.getStdin
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    match (Json.parse line).bind (fun j => (fromJson? j).map evaluate) with
    | .error err => throw (IO.userError err)
    | .ok value => IO.println value.compress
