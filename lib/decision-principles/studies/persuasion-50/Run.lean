import DecisionPrinciples.V1

open Lean DecisionDSL.Sufficiency DecisionDSL.Reconstruction
open DecisionDSL.Reconstruction.Explanation DecisionDSL.Reconstruction.Motives

structure Input where
  source : String
  cues : List Cue
  stated : List End
  signal : Option Signal
  spare : Option Bool
  plans : List (Plan String)
  deriving FromJson

/-- Two units encode only the contrast between retaining the whole
resource and retaining some while using some. No amount is predicted. -/
def compareTests (r : Input) : Json :=
  let goals := r.stated ++ r.cues.flatMap suggests
  let care := goals.contains .care
  let budget := (r.signal.toList.flatMap suggestsMotive).contains .financialResilience
  let doubt := goals.contains .reliability
  let base : Test := ⟨2, some 2, some true, care, budget⟩
  let floor := r.spare.map fun ok => if ok then 1 else 2
  let delivery := if doubt then none else some true
  let revised := {base with minimum := floor, effective := delivery}
  let run := fun t => survivors r.plans t
  Json.mkObj [
    ("source",toJson r.source),("assumptions",toJson revised),
    ("original",toJson (run base)),
    ("reserveOnly",toJson (run {base with minimum := floor})),
    ("deliveryOnly",toJson (run {base with effective := delivery})),
    ("both",toJson (run revised)),
    ("canSpare",toJson (run {revised with minimum := some 1})),
    ("needAll",toJson (run {revised with minimum := some 2})),
    ("alwaysUncertain",toJson (run {revised with effective := none})),
    ("equalBenefit",toJson (survivors (r.plans.map fun p => {p with offers := true}) revised))]

def main : IO Unit := do
  let input ← IO.getStdin
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    match (Json.parse line).bind (fun j => (fromJson? j).map compareTests) with
    | .error err => throw (IO.userError err)
    | .ok j => IO.println j.compress
