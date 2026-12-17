import DecisionPrinciples.V1

open Lean DecisionDSL.Sufficiency DecisionDSL.Reconstruction
open DecisionDSL.Reconstruction.Explanation DecisionDSL.Reconstruction.Motives

inductive DeliveryEvidence where
  | unspecified | question | doubt | failure | confidence
  deriving FromJson, ToJson, DecidableEq

def delivery (e : DeliveryEvidence) (requireEvidence : Bool) : Option Bool :=
  match e with
  | .failure => some false
  | .confidence => some true
  | .doubt => none
  | _ => if requireEvidence then none else some true

structure Request where
  source : String
  cues : List Cue
  stated : List End
  signal : Option Signal
  spare : Option Bool
  plans : List (Plan String)
  evidence : DeliveryEvidence
  deriving FromJson

def evaluate (r : Request) : Json :=
  let goals := r.stated ++ r.cues.flatMap suggests
  let budget := (r.signal.toList.flatMap suggestsMotive).contains .financialResilience
  let floor := r.spare.map fun ok => if ok then 1 else 2
  let t : Test := ⟨2, floor, delivery r.evidence false, goals.contains .care, budget⟩
  let strict := {t with effective := delivery r.evidence true}
  Json.mkObj [
    ("source",toJson r.source), ("assumptions",toJson t),
    ("refined",toJson (survivors r.plans t)),
    ("strict",toJson (survivors r.plans strict)),
    ("equal",toJson (survivors (r.plans.map fun p => {p with offers := true}) t))]

#guard delivery .question false == some true
#guard delivery .question true == none
#guard delivery .doubt false == none
#guard delivery .confidence true == some true
#guard delivery .failure false == some false

def main : IO Unit := do
  let input ← IO.getStdin
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    match (Json.parse line).bind (fun j => (fromJson? j).map evaluate) with
    | .error err => throw (IO.userError err)
    | .ok j => IO.println j.compress
