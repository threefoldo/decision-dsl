import DecisionPrinciples.V1.LayeredContext

/-!
# Batch JSONL Driver for `DecisionPrinciples.V1.LayeredContext`

Strict forward/score separation:
- `--forward`: reads one header JSON line `{ "hierarchy": ..., "policies": [...] }`,
  then streams one `ObservedContext` JSON per line and outputs compact JSON traces.
  No observed answer is accepted anywhere in `--forward`.
- `--score`: reads `{ "keys": [...], "forecasts": [{"policy":..., "state":..., "kept":[...]}], "observed": "..." }`
  per line and scores each frozen forecast via `DecisionDSL.assess`.
-/
open Lean DecisionDSL DecisionDSL.Properties DecisionDSL.Reconstruction DecisionDSL.LayeredContext

namespace LayeredRun

structure Header where
  hierarchy : KnowledgeHierarchy
  policies : List Policy
  deriving FromJson

structure ForwardInput where
  context : ObservedContext
  deriving FromJson

structure ForecastSummary where
  policy : String
  mode : ResolutionMode
  state : String
  kept : Names
  leaders : Names
  observedVotes : Names
  priorVotes : Names
  actorEdges : List Priority.Edge
  policyEdges : List Priority.Edge
  deriving ToJson

def summarize (tr : DecisionTrace) : ForecastSummary :=
  let obs := (tr.taggedVotes.filter (·.tier == .observed) |>.map (·.name)).eraseDups
  let pri := (tr.taggedVotes.filter (·.tier != .observed) |>.map (·.name)).eraseDups
  { policy := tr.policy
    mode := tr.mode
    state := tr.result.state
    kept := tr.result.kept
    leaders := tr.result.first
    observedVotes := obs
    priorVotes := pri
    actorEdges := tr.actorEdges
    policyEdges := tr.policyEdges }

def runForward (hdr : Header) (short : Bool) (j : Json) : Except String Json := do
  let req : ForwardInput ← fromJson? j
  let traces ← hdr.policies.mapM fun pol => evaluate pol hdr.hierarchy req.context
  if short then
    return toJson (traces.map summarize)
  else
    return toJson traces

structure ScoreForecast where
  policy : String
  state : String
  kept : Names
  deriving FromJson

structure ScoreRequest where
  keys : Names
  forecasts : List ScoreForecast
  observed : String
  deriving FromJson

def runScore (j : Json) : Except String Json := do
  let req : ScoreRequest ← fromJson? j
  unless req.keys.length ≥ 2 && unique req.keys && req.keys.contains req.observed do
    throw "invalid score request"
  let rows ← req.forecasts.mapM fun f => do
    let grade ←
      if f.state == "unavailable" && f.kept.isEmpty then pure "unavailable"
      else if f.state == "incomplete" then pure "incomplete"
      else
        match assess req.keys req.observed f.kept with
        | .singlesOut => pure "single"
        | .conflicts => pure "contrary"
        | .leavesOpen => pure "open"
        | .narrows => pure "narrow"
        | .invalidMenu => throw "invalid menu"
    return Json.mkObj [("policy", toJson f.policy), ("grade", toJson grade)]
  return toJson rows

end LayeredRun

def main (args : List String) : IO Unit := do
  let stdin ← IO.getStdin
  match args with
  | ["--forward"] | ["--short"] =>
    let headerLine ← stdin.getLine
    let hdr ← IO.ofExcept ((Json.parse headerLine).bind (fromJson? (α := LayeredRun.Header)))
    let short := args == ["--short"]
    repeat
      let line ← stdin.getLine
      if line.isEmpty then break
      let trimmed := line.trimAscii.toString
      if trimmed.isEmpty then continue
      let out ← IO.ofExcept ((Json.parse trimmed).bind (LayeredRun.runForward hdr short))
      IO.println out.compress
  | ["--score"] =>
    repeat
      let line ← stdin.getLine
      if line.isEmpty then break
      let trimmed := line.trimAscii.toString
      if trimmed.isEmpty then continue
      let out ← IO.ofExcept ((Json.parse trimmed).bind LayeredRun.runScore)
      IO.println out.compress
  | _ => throw (IO.userError "usage: Run.lean [--forward | --short | --score]")
