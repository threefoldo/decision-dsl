import DecisionPrinciples.V1
open Lean DecisionDSL.Reconstruction DecisionDSL.Reconstruction.Explanation
open DecisionDSL.Reconstruction.Gaps

structure Row where
  id : String
  account : String
  stated : List End
  cues : List Cue
  options : List (String × Option (List Route))
  probes : List (String × List (String × Option Bool))
  observed : String
  deriving FromJson

private def run (r : Row) : Except String Json := do
  let e : Evidence := ⟨r.id, r.account, r.cues, r.stated⟩
  let menu : List (OptionModel String) := r.options.map fun (a,rs) => ⟨a,rs,true⟩
  let probes : List (Probe String) := r.probes.map fun (k,vs) => ⟨k,vs⟩
  let searches := discover menu e probes
  let backwards := discover menu.reverse e probes
  unless menu.any (·.action == r.observed) do throw "missing action"
  let records ← searches.mapM fun s => do
    let some other := backwards.find? (·.objective == s.objective) | throw "missing objective"
    unless s.state != .invalid && other.state == s.state && other.before.reverse == s.before &&
        other.tests.length == s.tests.length do throw "order mismatch"
    let comparisons ← s.tests.mapM fun t => do
      let some rev := other.tests.find? (·.criterion == t.criterion) | throw "missing probe"
      unless rev.favor.reverse == t.favor && rev.avoid.reverse == t.avoid &&
        [t.favor,t.avoid].all (fun xs => !xs.isEmpty && xs.all s.before.contains) do
        throw "unstable or invalid comparison"
      return Json.mkObj [
        ("criterion",toJson t.criterion), ("favor",toJson t.favor), ("avoid",toJson t.avoid),
        ("challenges", toJson (challenges menu s t)),
        ("check",toJson (Gaps.check s.before t.favor r.observed)),
        ("reverseCheck",toJson (Gaps.check s.before t.avoid r.observed))]
    return Json.mkObj [("objective",toJson s.objective), ("state",toJson s.state),
      ("before",toJson s.before), ("tests",toJson comparisons)]
  return Json.mkObj [("id",toJson r.id),("searches",toJson records)]

def main : IO Unit := do
  let stdin ← IO.getStdin
  repeat
    let s ← stdin.getLine
    if s.isEmpty then break
    match (Json.parse s).bind (fun j => (fromJson? j).bind run) with
    | .error err => throw (IO.userError s!"{s} {err}")
    | .ok j => IO.println j.compress
