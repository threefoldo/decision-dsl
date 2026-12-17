import DecisionPrinciples.V1
open Lean DecisionDSL DecisionDSL.Standards

structure Problem where
  plans : List Plan
  evidence : Evidence
  deriving FromJson

structure Trial where
  problem : Problem
  observed : String
  deriving FromJson

/-- Expose the two possible priority orders if distinct reasons compete.
Only conditional, individually distinguishing paths can supply a priority. -/
def trace (p : Problem) : Json :=
  let rows := tests p.plans p.evidence
  let ids := p.plans.map (·.key)
  let decisive := rows.filter fun t => t.status == .conditional && t.kept.length == 1
  let order := fun (rs : List Test) =>
    prioritizeAspects ids (rs.map fun t => fun k => t.kept.contains k)
  let without := p.evidence.signals.map fun signal =>
    let rest := {p.evidence with signals := p.evidence.signals.erase signal}
    (signal, directions (tests p.plans rest))
  Json.mkObj [("tests", toJson rows), ("directions", toJson (directions rows)),
              ("without", toJson without), ("first", toJson (order decisive)),
              ("reverse", toJson (order decisive.reverse))]

def evaluate (r : Trial) : Json :=
  let p := r.problem
  let ids := p.plans.map (·.key)
  let grades := score ids (directions (tests p.plans p.evidence)) r.observed
  Json.mkObj [("forward", trace p), ("grade", toJson grades)]

def main : IO Unit := do
  let input ← IO.getStdin
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    match (Json.parse line).bind (fun j => (fromJson? j).map evaluate) with
    | .error err => throw (IO.userError err)
    | .ok value => IO.println value.compress
