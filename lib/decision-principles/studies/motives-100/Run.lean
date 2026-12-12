import DecisionPrinciples.V1

open Lean DecisionDSL.Reconstruction DecisionDSL.Reconstruction.Explanation
open DecisionDSL.Reconstruction.Motives

structure StudyOption where
  name : String
  routes : Option (List Route)
  value : Option Bool
  deriving FromJson

structure Input where
  id : String
  account : String
  stated : List End
  cues : List Cue
  clue : Clue
  pressure : String
  options : List StudyOption
  observed : String
  deriving FromJson

private def describeFit : Fit → String
  | .invalidMenu => "invalid"
  | .singlesOut => "unique"
  | .leavesOpen => "open"
  | .narrows => "partial"
  | .conflicts => "conflict"

private def run (i : Input) : Except String Json := do
  let e : Evidence := ⟨i.id,i.account,i.cues,i.stated⟩
  let menu : List (OptionModel String) := i.options.map fun o => ⟨o.name,o.routes,true⟩
  let ids := menu.map (·.action)
  let some picked := menu.find? (·.action == i.observed) | throw "missing action"
  unless ids.length ≥ 2 && ids.eraseDups == ids && i.clue.source == i.id do
    throw "invalid menu or evidence id"
  let rival : Pressure String := ⟨i.pressure, fun a =>
    (i.options.find? (·.name == a)).bind (·.value)⟩
  let audit := Motives.reconstruct menu e i.clue rival i.observed
  let proposed := suggestsMotive i.clue.signal
  let without := {i.clue with basis := Basis.assumed}
  unless (replay menu e without rival).isEmpty &&
      (paths picked).all (fun p => support e without p == .conjectured) do
    throw "unsupported clue survived"
  let direct := (explain menu e i.observed).filter (fun x => !(e.forEnd x.goal).isEmpty)
  let directResults := direct.map fun x => Json.mkObj [
    ("goal",toJson x.goal), ("prediction",toJson x.predicted), ("fit",toJson (describeFit x.fit))]
  let results ← audit.mapM fun reading => do
    let m := reading.motive
    let r := reading.predictions
    let back := comparePriorities menu.reverse m rival
    let flat := comparePriorities menu m ⟨"unknown",fun _ => none⟩
    unless r.motiveOnly.reverse == back.motiveOnly && r.motiveFirst.reverse == back.motiveFirst &&
        r.pressureFirst.reverse == back.pressureFirst && flat.motiveFirst == r.motiveOnly &&
        flat.pressureFirst == ids do throw "order or missing value control failed"
    let constrained := (throughEnds menu e m rival).map fun (g,cp) =>
      Json.mkObj [("goal",toJson g), ("predictions",toJson cp),
        ("fit",toJson (describeFit (assess ids i.observed cp.motiveOnly)))]
    let fit := reading.fit
    let actual := reading.bridges
    let otherPaths := menu.map fun o => Json.mkObj [
      ("action",toJson o.action), ("via",toJson (o.routes.map fun _ => (paths o).filter (·.motive == m)))]
    return Json.mkObj [
      ("motive", toJson m), ("fit",toJson (describeFit fit)), ("predictions",toJson r),
      ("through",toJson constrained), ("routes",toJson otherPaths), ("hasPath",toJson (!actual.isEmpty)),
      ("supported", toJson reading.supported)]
  return Json.mkObj [
    ("id",toJson i.id), ("immediate",toJson directResults), ("signalCandidates",toJson proposed),
    ("scenarios",toJson results), ("speculativeAlternatives",toJson
      (((paths picked).map (·.motive)).eraseDups.filter fun m => !i.clue.candidates.contains m))]

def main : IO Unit := do
  let stdin ← IO.getStdin
  repeat
    let line ← stdin.getLine
    if line.isEmpty then break
    let result := (Json.parse line).bind fun j => (fromJson? j).bind run
    match result with
    | .ok j => IO.println j.compress
    | .error err => throw (IO.userError s!"{line} {err}")
