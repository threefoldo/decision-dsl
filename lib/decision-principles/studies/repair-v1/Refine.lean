import DecisionPrinciples.V1

/- Second pass. Observations concern decision time. All policy selection
   happens within Lean and before any comparison with the record. -/
open Lean DecisionDSL
namespace Refine

inductive Event where
  | absent | loss | met | friction | priorLimit | risk | requestLoad | strained
  | imbalance | request | breach | repeat | relaxed | careRequest | commitment
  | exposure | expense | access
  deriving FromJson, ToJson, DecidableEq

structure Revision where
  event : Event
  values : List (Option Bool)
  deriving FromJson

structure Rating where
  stars : List Nat
  merit : Bool
  defect : Bool
  reputation : Bool
  deriving FromJson

structure Invitation where
  gives : List (Option Bool)
  partialOffer : Bool
  own : List String
  earlier : List Abduction.Fact
  norms : List Standards.Signal
  deriving FromJson

abbrev Votes := List (String × String)
structure Proposal where
  keys : List String
  original : Votes
  context : Votes
  habit : Votes
  situated : Votes
  revision : Revision
  rating : Option Rating
  invitation : Option Invitation
  deriving FromJson

def Event.purpose : Event → Option Bool
  | .absent | .met => none
  | .loss | .request | .breach | .repeat | .careRequest | .commitment | .access => some true
  | .friction | .priorLimit | .risk | .requestLoad | .strained | .imbalance
  | .relaxed | .exposure | .expense => some false

/-- A known feature in just one plan cannot settle a comparison unless
    the competing plan is also specified. -/
def criterion (keys : List String) (label : String) (values : List (Option Bool))
    (target : Option Bool) : Votes :=
  let pairs := keys.zip values
  let test := fun k => do
    let value ← (pairs.lookup k).join
    return value == (← target)
  match chooseByRequirement keys test with
  | none => []
  | some k => [(label,k)]

theorem unknownTarget (a b : String) (v : List (Option Bool)) (s : String) :
    criterion [a,b] s v none = [] := by
  have step : ∀ p : Option Bool, (do
      let value ← p
      return value == (← (none : Option Bool))) = none := by
    intro p
    cases p <;> rfl
  simp only [criterion, chooseByRequirement, step]
  cases ([a,b].eraseDups.filter fun _ => (none : Option Bool) != some false) with
  | nil => rfl
  | cons x xs => cases xs <;> rfl

def current (p : Proposal) : Votes :=
  criterion p.keys "event" p.revision.values p.revision.event.purpose

def challenge (p : Proposal) : Votes :=
  criterion p.keys "oppositeEvent" p.revision.values (p.revision.event.purpose.map (!·))

/-- An interior comparison is unaffected by an endpoint check. -/
def ratingPass (merit defect : Bool) (v : Nat) : Bool :=
  !(merit && v == 1) && !(defect && v == 5)

theorem interior (m d : Bool) (n : Nat) (lo : 1 < n) (hi : n < 5) :
    ratingPass m d n = true := by
  have a : n ≠ 1 := by omega
  have b : n ≠ 5 := by omega
  simp [ratingPass, a, b]

def ratings (p : Proposal) : Votes :=
  match p.rating with
  | none => []
  | some r =>
    criterion p.keys "endpoints" (r.stars.map fun v => some (ratingPass r.merit r.defect v)) (some true)

def reputation (p : Proposal) : Votes :=
  match p.rating with
  | some r => if r.reputation then
      criterion p.keys "reputation" (r.stars.map fun v => some (v == r.stars.max?.getD 0)) (some true)
    else []
  | none => []

structure Checks where
  due : Votes := []
  investigate : Votes := []
  continuity : Votes := []
  satisfied : Votes := []
  appeal : Votes := []
  doubt : Votes := []
  opportunity : Votes := []
  close : Votes := []
  deriving ToJson, Inhabited

def review (keys : List String) (x : Invitation) : Checks :=
  let has := x.own.contains
  let fact := x.earlier.contains
  let signal := x.norms.contains
  let tryIf := fun (yes : Bool) label takingPart =>
    if yes then criterion keys label x.gives (some takingPart) else []
  let history := has "otherGiving" || has "sameCausePast" || has "repeatedGiving" || signal .priorAct
  let positive := has "helpValue" || has "impactAssessment" || has "activeAim"
  let checking := has "checkCondition" || fact .verifyFirst || signal .checkRequired
  let research := checking || has "researchPlan"
  let warning := has "specificConcern" || has "sectorConcern" || has "payConcern"
  let interest := has "methodQuestion" || has "activeAim" || positive && has "approval"
  { due := tryIf (checking && !signal .verified) "priorCheck" false
    investigate := tryIf (research && !signal .verified) "researchPlan" false
    continuity := tryIf history "givingHistory" true
    satisfied := tryIf history "pastSuffices" false
    appeal := tryIf (interest || positive) "engagement" true
    doubt := tryIf warning "caution" false
    opportunity := tryIf (x.partialOffer && (interest || fact .need && has "impactAssessment"))
      "partialOpportunity" true
    close := tryIf (has "otherFocus" || has "cashAlternative" || signal .spareRequired)
      "otherPriority" false }

/-- Each row is the first nonempty group of reasons. Never break a tie by order of keys. -/
def first : List Votes → Votes
  | [] => []
  | [] :: tail => first tail
  | votes :: _ => votes

def single (v : Votes) : Bool := (v.map Prod.snd).eraseDups.length == 1

def resolve (keys : List String) (rs : Votes) : Priority.Result :=
  Priority.resolve keys (rs.eraseDups.map fun x => ⟨x.1,x.2⟩) []

structure Trial where
  name : String
  reasons : Votes
  result : Priority.Result
  deriving ToJson

def forward (p : Proposal) : Except String Json := do
  unless p.keys.length == 2 && p.keys.eraseDups == p.keys && p.revision.values.length == 2 do
    throw "invalid alternatives"
  for vs in [p.original,p.context,p.habit,p.situated] do
    unless vs.all (fun v => p.keys.contains v.2 && !v.1.isEmpty) do throw "invalid prior direction"
  if let some r := p.rating then
    unless r.stars.length == 2 && r.stars.all (fun v => 1 ≤ v && v ≤ 5) && p.invitation.isNone do
      throw "invalid rating comparison"
  if let some a := p.invitation then
    unless a.gives.length == 2 && p.revision.event == .absent do throw "incompatible features"
  let chk := (p.invitation.map (review p.keys)).getD {}
  let focused := current p ++ ratings p
  let inspected := first [focused,chk.due,p.context]
  let exposure := first [focused,chk.investigate,p.situated]
  let core := first [focused,chk.due,p.situated]
  let unchanged := if single p.original then p.original else []
  let general := first [focused,unchanged,p.situated]
  let habits := first [chk.continuity,p.habit]
  let requests := first [chk.due,chk.doubt,chk.close,chk.opportunity,chk.appeal,chk.continuity,p.situated]
  let revised := first [focused,chk.due,chk.opportunity,p.context,chk.continuity]
  let trial := fun name vs => Trial.mk name vs (resolve p.keys vs)
  let runs := [
    trial "change" (first [focused,p.situated]),
    trial "retain" (first [unchanged,focused,p.situated]),
    trial "coexist" (focused ++ p.context),
    trial "protect" general,
    trial "routine" habits,
    trial "satisfied" (first [chk.satisfied,p.habit]),
    trial "verify" (first [chk.due,p.situated]),
    trial "delay" (first [chk.investigate,p.situated]),
    trial "partial" (first [chk.opportunity,p.situated]),
    trial "interest" (first [chk.appeal,p.situated]),
    trial "caution" (first [chk.doubt,chk.close,p.situated]),
    trial "request" requests,
    trial "current" inspected,
    trial "specific" core,
    trial "extended" exposure,
    trial "sequence" revised,
    trial "familiar" (first [reputation p,focused,p.situated])]
  -- The opposite of the added contrast is a question only. No evidence
  -- is assigned to the hypothetical preference, and it receives no score.
  return Json.mkObj [("attempts",toJson runs),("event",toJson (current p)),
    ("opposite",toJson (challenge p)), ("ratings",toJson (ratings p)),
    ("reputation",toJson (reputation p)),("checks",toJson chk)]

end Refine

private def fields (j : Json) (names : List String) : Except String Unit := do
  let obj ← j.getObj?
  unless obj.size == names.length && names.all obj.contains do throw s!"expected only {names}"

private def parse (j : Json) : Except String Json := do
  fields j ["keys","original","context","habit","situated",
    "revision","rating","invitation"]
  fields (← j.getObjVal? "revision") ["event","values"]
  let a ← j.getObjVal? "invitation"
  if a != .null then fields a ["gives","partialOffer","own","earlier","norms"]
  let r ← j.getObjVal? "rating"
  if r != .null then fields r ["stars","merit","defect","reputation"]
  Refine.forward (← fromJson? j)

def main (args : List String) : IO Unit := do
  unless args == ["--forward"] do throw (IO.userError "expected --forward")
  let input ← IO.getStdin
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    match (Json.parse line).bind parse with
    | .error e => throw (IO.userError e)
    | .ok j => IO.println j.compress
