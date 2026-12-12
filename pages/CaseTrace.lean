import DecisionPrinciples.V1

/- One data-only driver for the case reader. The display labels, question,
   historical model reviews and proposed gap criteria are absent. -/
open Lean DecisionDSL.Reconstruction DecisionDSL.Reconstruction.Explanation
open DecisionDSL.Reconstruction.Motives DecisionDSL.Reconstruction.Gaps

structure CaseOption where
  key : String
  routes : Option (List Route)
  pressure : Option Bool
  deriving FromJson

structure Factors where
  source : String
  evidenceRef : String
  cues : List Cue
  stated : List End
  signal : Option Signal
  basis : Basis
  signalRef : String
  pressureRef : String
  options : List CaseOption
  deriving FromJson

structure Request where
  factors : Factors
  observed : String
  deriving FromJson

private def fitName : Fit → String
  | .invalidMenu => "invalid"
  | .singlesOut => "single"
  | .narrows => "narrow"
  | .leavesOpen => "open"
  | .conflicts => "contrary"

private def gradePrediction (ids : List String) (observed : String) (p : List String) : Json :=
  Json.mkObj [("kept", toJson p), ("fit", toJson (fitName (assess ids observed p)))]

private def compareGoals (menu : List (OptionModel String)) (e : Evidence) (observed : String) : Json :=
  let readings := explain menu e observed
  let results := readings.map fun x => Json.mkObj [
    ("goal", toJson x.goal), ("prediction", toJson x.predicted),
    ("fit", toJson (fitName x.fit)), ("grade", toJson x.grade)]
  Json.mkObj [("readings", toJson results), ("leaders", toJson (leading readings))]

private def run (request : Request) : Except String Json := do
  let f := request.factors
  let menu : List (OptionModel String) := f.options.map fun a => ⟨a.key,a.routes,true⟩
  let ids := menu.map (·.action)
  unless ids.length >= 2 && ids.length <= 3 && ids.eraseDups == ids &&
      (ids.take 2).contains request.observed && !f.source.trimAscii.isEmpty do
    throw "expected two distinct options, an optional third test and an observed option in the pair"
  let e : Evidence := ⟨f.source,f.evidenceRef,f.cues,f.stated⟩
  let clues : List Clue := f.signal.toList.map fun signal =>
    ⟨f.source,f.signalRef,f.basis,signal⟩
  let pressure : Pressure String := ⟨f.pressureRef, fun k =>
    (f.options.find? (·.key == k)).bind (·.pressure)⟩
  -- Forward computations take no observed action.
  let motives := clues.flatMap fun clue => replay menu e clue pressure
  let searches := discover menu e []
  let rules := (menu.flatMap fun a => a.routes.getD []).eraseDups.map fun route =>
    Json.mkObj [("route", toJson route), ("ends", toJson (serves route))]
  let branches := clues.flatMap fun clue => motives.map fun (m, pred) =>
    let bridges := menu.flatMap fun a =>
      ((Motives.paths a).filter (fun (p : Motives.Path) => p.motive == m)).map fun p =>
        Json.mkObj [("option", toJson a.action), ("path", toJson p),
                    ("support", toJson (support e clue p))]
    let through := (Motives.throughEnds menu e m pressure).map fun (gp : End × Motives.Comparison String) =>
      Json.mkObj [("goal", toJson gp.1), ("predictions", toJson gp.2)]
    Json.mkObj [("motive", toJson m), ("paths", toJson bridges),
                ("predictions", toJson pred), ("through", toJson through)]
  -- Only scoring and evidence credit compare the predictions with the record.
  let observed := request.observed
  let comparisons := motives.map fun (_, p) =>
    toJson ([p.motiveOnly, p.motiveFirst, p.pressureFirst].map (gradePrediction ids observed))
  let gaps := searches.map fun s =>
    let tests := s.tests.map fun t => Json.mkObj [
      ("criterion", toJson t.criterion), ("favor", toJson t.favor), ("avoid", toJson t.avoid),
      ("check", toJson (Gaps.check s.before t.favor observed)),
      ("reverseCheck", toJson (Gaps.check s.before t.avoid observed)),
      ("challenges", toJson (challenges menu s t))]
    Json.mkObj [("objective", toJson s.objective), ("before", toJson s.before),
      ("state", toJson s.state), ("tests", toJson tests)]
  return Json.mkObj [
    ("source", toJson f.source), ("suggests", toJson (f.cues.map suggests)),
    ("serves", toJson rules), ("pair", compareGoals (menu.take 2) e observed),
    ("full", compareGoals menu e observed), ("suggestsMotive", toJson (f.signal.toList.flatMap suggestsMotive)),
    ("candidates", toJson (clues.flatMap Clue.candidates)), ("motives", toJson branches),
    ("comparisons", toJson comparisons), ("gaps", toJson gaps)]

def main : IO Unit := do
  let input ← IO.getStdin
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    match (Json.parse line).bind (fun j => (fromJson? j).bind run) with
    | .error err => throw (IO.userError err)
    | .ok j => IO.println j.compress
