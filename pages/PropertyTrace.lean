import DecisionPrinciples.V1.Properties

/- Batch transport for the public property evaluator. The Python front end
   invokes CaseTrace on the supplied factors and passes only its Lean
   projections to this driver. Public programs never contain projections. -/
open Lean DecisionDSL DecisionDSL.Properties DecisionDSL.Reconstruction

namespace PropertyTrace
structure View where
  name : String
  goals : List (String × List String)
  motives : List (String × List String)
  stated : List Explanation.End
  deriving FromJson

structure Library where
  views : List View
  situation : Option Abduction.Situation
  plans : List Standards.Plan
  evidence : Standards.Evidence
  deriving FromJson

structure Request where
  situation : Situation
  settings : Settings
  library : Option Library
  claims : List Priority.Claim
  deriving FromJson

/-- Every seed is computed from an earlier library call. No policy can
    inspect an option name to decide whether to include a reason. -/
def seeds (keys : Names) (input : Library) : Except String (Derived × Json) := do
  unless input.plans.map (·.key) == keys && input.situation.all (fun a =>
      a.menu.map (·.key) == keys) do throw "library menu mismatch"
  let mut sources := #[]
  for v in input.views do
    let rows := v.goals ++ v.motives
    unless rows.all (fun r => !r.2.isEmpty && r.2.eraseDups == r.2 && r.2.all keys.contains) do
      throw "invalid projection"
    let rs := Priority.collect rows []
    let stated := v.stated.map (fun x => (toJson x).getStr?.toOption.getD "")
    sources := sources.push (v.name,rs)
    sources := sources.push (v.name ++ ".stated",rs.filter (fun r => stated.contains r.name))
  let facts := (input.situation.map (·.facts)).getD []
  let tests := Standards.tests input.plans (Standards.supplement facts input.evidence)
  let chains := (input.situation.map Abduction.generate).getD []
  let paths := chains.map fun c => ("path." ++ c.principle, Abduction.directions [c])
  let groups := sources.toList ++ [("standards",Priority.collect [] tests),
                                   ("chains",Priority.collect paths [])]
  let log := Json.mkObj [("standards",toJson tests), ("chains",toJson chains), ("groups",toJson groups)]
  return (⟨groups,[]⟩,log)

private def exactFields (j : Json) (names : Names) : Except String Unit := do
  let o ← j.getObj?
  unless names.length == o.size && names.all o.contains do throw s!"expected exactly {names}"

private def checkRows (j : Json) (field : String) (names : Names) : Except String Unit := do
  for row in (← (← j.getObjVal? field).getArr?) do exactFields row names

def evaluate (model : Model) (j : Json) (short : Bool) : Except String Json := do
  exactFields j ["situation","settings","library","claims"]
  let raw ← j.getObjVal? "situation"
  exactFields raw ["evidence","options"]
  checkRows raw "options" ["key","flags","measures"]
  checkRows raw "evidence" ["fact","phase"]
  checkRows j "claims" ["first","second","kind"]
  let lib ← j.getObjVal? "library"
  if lib != .null then
    exactFields lib ["situation","views","plans","evidence"]
    checkRows lib "plans" ["key","participates"]
    checkRows lib "views" ["name","goals","motives","stated"]
    exactFields (← lib.getObjVal? "evidence") ["signals","preferredShare","reportedShare"]
    let story ← lib.getObjVal? "situation"
    if story != .null then
      exactFields story ["facts","menu"]
      checkRows story "menu" ["key","routes"]
  exactFields (← j.getObjVal? "settings") ["switches","limits"]
  let q : Request ← fromJson? j
  let keys := q.situation.options.map (·.key)
  let (d,extra) ← match q.library with
    | some lib => seeds keys lib
    | none => pure (default, Json.null)
  let t ← Properties.run model q.settings q.situation {d with claims := q.claims}
  if short then
    return toJson (t.outputs.map fun s => (s.name,s.result))
  return Json.mkObj [("facts", toJson t.facts), ("eligibility",toJson t.eligibility),
    ("tests",toJson (t.comparisons.filter (!·.active.isEmpty))), ("library",extra),
    ("steps",toJson t.stages),("outputs",toJson model.outputs)]

structure Forecast where
  kept : Names
  state : String
  deriving FromJson

structure Compare where
  keys : Names
  retained : List Forecast
  observed : String
  deriving FromJson

def score (j : Json) : Except String Json := do
  exactFields j ["keys","retained","observed"]
  checkRows j "retained" ["state","kept"]
  let q : Compare ← fromJson? j
  unless q.keys.length ≥ 2 && unique q.keys && q.keys.contains q.observed && !q.retained.isEmpty do
    throw "invalid observation"
  let grades ← q.retained.mapM fun prediction => do
    let kept := prediction.kept
    if prediction.state == "unavailable" && kept.isEmpty then return "unavailable"
    unless !kept.isEmpty && unique kept && q.keys.filter kept.contains == kept do throw "invalid survivors"
    if prediction.state == "incomplete" then return "incomplete"
    unless (if kept.length == 1 then ["required","single"] else ["conflict","tie","noReason"]).contains
        prediction.state do
      throw "invalid forecast state"
    match assess q.keys q.observed kept with
    | .singlesOut => pure "single"
    | .conflicts => pure "contrary"
    | .leavesOpen => pure "open"
    | .narrows => pure "narrow"
    | .invalidMenu => throw "invalid menu"
  return toJson grades

end PropertyTrace

def main (args : List String) : IO Unit := do
  let input ← IO.getStdin
  let judge ← match args with
    | ["--forward"] | ["--short"] => do
      let raw ← input.getLine
      let model ← IO.ofExcept ((Json.parse raw).bind (fromJson? (α := Model)))
      pure (fun j => PropertyTrace.evaluate model j (args == ["--short"]))
    | ["--score"] => pure PropertyTrace.score
    | _ => throw (IO.userError "use --forward, --short or --score")
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    let result ← IO.ofExcept ((Json.parse line).bind judge)
    IO.println result.compress
