import DecisionPrinciples.V1

/- A reader for the two reconstruction studies. Keep their individual rule
   results visible, and run the comparison with the records in a separate call. -/
open Lean DecisionDSL

structure Inputs where
  situation : Abduction.Situation
  plans : List Standards.Plan
  evidence : Standards.Evidence
  deriving FromJson

def forward (x : Inputs) : Json :=
  let chains := Abduction.generate x.situation
  let baseline := Abduction.directions chains
  let clues := Standards.supplement x.situation.facts x.evidence
  let tests := Standards.tests x.plans clues
  let additional := Standards.directions tests
  let combined := (baseline ++ additional).eraseDups
  let inherited := x.situation.facts.map fun f =>
    (f, (Standards.supplement [f] ⟨[], none, none⟩).signals)
  Json.mkObj [
    ("keys", toJson (x.plans.map (·.key))),
    ("chains", toJson chains), ("chainDirections", toJson (chains.map fun c => Abduction.directions [c])),
    ("baseline", toJson baseline), ("inherited", toJson inherited), ("signals", toJson clues.signals),
    ("tests", toJson tests), ("testDirections", toJson (tests.map fun t => Standards.directions [t])),
    ("additional", toJson additional), ("combined", toJson combined)]

-- The scorer reads just these two fields from a forward result.
structure Result where
  keys : List String
  combined : List String
  deriving FromJson

structure Comparison where
  result : Result
  position : Option String
  recorded : String
  deriving FromJson

def compareWithRecords (x : Comparison) : Json :=
  let grade := Standards.score x.result.keys x.result.combined
  Json.mkObj [("position", toJson (x.position.map grade)), ("recorded", toJson (grade x.recorded))]

-- Derived decoders tolerate extra fields. Reject them even on nested objects
-- so an answer or free-text explanation cannot travel with the factors.
private def fields (j : Json) (names : List String) : Except String Unit := do
  let obj ← j.getObj?
  unless obj.size == names.length && names.all obj.contains do
    throw s!"expected only {names}"

private def readInputs (j : Json) : Except String Inputs := do
  fields j ["situation", "plans", "evidence"]
  let s ← j.getObjVal? "situation"
  fields s ["menu", "facts"]
  fields (← j.getObjVal? "evidence") ["signals", "reportedShare", "preferredShare"]
  for a in (← (← s.getObjVal? "menu").getArr?) do fields a ["key", "routes"]
  for a in (← (← j.getObjVal? "plans").getArr?) do fields a ["key", "participates"]
  let x : Inputs ← fromJson? j
  let keys := x.situation.menu.map (·.key)
  unless keys.length == 2 && keys.eraseDups == keys && x.plans.map (·.key) == keys do
    throw "expected the same two distinct actions in both comparisons"
  return x

def main (args : List String) : IO Unit := do
  let run := fun j => do
    match args with
    | ["--forward"] => return forward (← readInputs j)
    | ["--score"] =>
      fields j ["result", "position", "recorded"]
      let x : Comparison ← fromJson? j
      let keys := x.result.keys
      unless keys.length == 2 && keys.eraseDups == keys &&
          (x.result.combined ++ x.position.toList ++ [x.recorded]).all keys.contains do
        throw "expected two actions and valid comparison keys"
      return compareWithRecords x
    | _ => throw "use --forward or --score"
  let input ← IO.getStdin
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    match (Json.parse line).bind run with
    | .error err => throw (IO.userError err)
    | .ok out => IO.println out.compress
