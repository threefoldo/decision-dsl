import DecisionPrinciples.V1

/- Separate checks on the current offer from personal practices. The
   only inputs are typed observations and earlier Lean directions. -/
open Lean DecisionDSL
namespace Scope

abbrev Votes := List (String × String)

inductive Timing where
  | before | plan | after | habit | willing | standard
  deriving FromJson, DecidableEq
structure Investigation where
  scope : Timing
  outstanding : Bool
  deriving FromJson

inductive Response where
  | unknown | figure | reference | assertion | process | redirect | unavailable
  deriving FromJson, DecidableEq
inductive Reaction where
  | unknown | positive | doubt | mixed | other
  deriving FromJson, DecidableEq
inductive Topic where
  | funds | trust | effect | transfer | tax
  deriving FromJson, DecidableEq
structure Exchange where
  topic : Topic
  answer : Response
  reaction : Reaction
  deriving FromJson
structure Appeal where
  gives : List (Option Bool)
  own : List String
  facts : List Abduction.Fact
  inquiry : Option Investigation
  exchange : Option Exchange
  deriving FromJson

inductive Attribute where
  | fee | urgent | exposure | expression | manual | offer | novel | available | more | prompt
  deriving FromJson, DecidableEq, ToJson
structure Contrast where
  kind : Attribute
  features : List (Option Bool)
  deriving FromJson
structure Input where
  keys : List String
  original : Votes
  context : Votes
  situated : Votes
  revised : Votes
  event : Votes
  appeal : Option Appeal
  contrast : Option Contrast
  deriving FromJson

def criterion (keys : List String) (vs : List (Option Bool)) (name : String) (target : Bool) : Votes :=
  match vs with
  | [some a, some b] =>
    let data := keys.zip [a, b]
    let ok := fun key => (data.lookup key).map (· == target)
    match chooseByRequirement keys ok with
    | none => []
    | some k => [(name,k)]
  | _ => []

theorem noMissing (keys : List String) (v : Option Bool) (s : String) (target : Bool) :
    criterion keys [v,none] s target = [] ∧ criterion keys [none,v] s target = [] := by
  cases v <;> simp [criterion]

def specific : Timing → Bool
  | .before | .plan => true
  | _ => false

theorem timing : specific .after = false ∧ specific .habit = false ∧
    specific .willing = false ∧ specific .standard = false := by decide

def reaction : Reaction → Option Bool
  | .positive => some true
  | .doubt => some false
  | _ => none

theorem noAssent : reaction .unknown = none ∧ reaction .other = none ∧
    reaction .mixed = none := by decide

structure Signals where
  binding : Votes := []
  planned : Votes := []
  practical : Votes := []
  reception : Votes := []
  report : Votes := []
  wait : Votes := []
  details : Votes := []
  deriving ToJson, Inhabited

def signals (keys : List String) (a : Appeal) : Signals := Id.run do
  let test := criterion keys a.gives
  let mut s : Signals := {}
  let logistics := a.own.contains "methodQuestion"
  if let some i := a.inquiry then
    if i.scope == .before && i.outstanding then
      s := {s with binding := test "unmetCondition" false}
    if specific i.scope then
      s := {s with planned := test "checkThisOffer" false}
      if i.scope == .before || !logistics then
        s := {s with practical := test "currentCheck" false}
  if let some x := a.exchange then
    if let some v := reaction x.reaction then
      s := {s with reception := test "recipientReaction" v}
    if x.answer == .figure || x.answer == .reference || x.answer == .process then
      s := {s with report := test "accountGiven" true}
    if x.answer == .unavailable || x.answer == .redirect then
      s := {s with wait := test "answerOutstanding" false}
  if logistics then s := {s with details := test "arrangements" true}
  return s

def attributes (keys : List String) (c : Contrast) : Votes :=
  let tag := "attribute." ++ ((toJson c.kind).getStr?.toOption.getD "")
  criterion keys c.features tag (c.kind != .fee && c.kind != .exposure)

def first : List Votes → Votes
  | [] => []
  | [] :: tail => first tail
  | vs :: _ => vs

def unopposed (votes : Votes) : Votes :=
  if (votes.map Prod.snd).eraseDups.length == 1 then votes else []

def generalCheck (a : Appeal) : Bool :=
  (a.inquiry.any (fun c => !specific c.scope)) && !a.facts.contains .distrust &&
    !a.own.contains "specificConcern"

def locally (a : Appeal) (v : String × String) : Bool :=
  if ["research","reliability"].contains v.1 && generalCheck a then false
  else if v.1 == "priorCommitment" && !(a.own.contains "repeatedGiving") then false
  else true

structure Trial where
  name : String
  reasons : Votes
  result : Priority.Result
  deriving ToJson

def forward (p : Input) : Except String Json := do
  unless p.keys.length == 2 && p.keys.eraseDups == p.keys do throw "invalid alternatives"
  for xs in [p.original,p.context,p.situated,p.revised,p.event] do
    unless xs.all (fun v => !v.1.isEmpty && p.keys.contains v.2) do throw "unknown key or reason"
  if let some a := p.appeal then
    unless p.contrast.isNone && a.gives.length == 2 && p.event.isEmpty do throw "incompatible scope"
    if let some ex := a.exchange then
      if ex.answer == .unknown && ex.reaction != .unknown then throw "reaction before answer"
    if let some c := a.inquiry then
      if c.outstanding && c.scope != .before then throw "undocumented prerequisite"
  if p.contrast.any (fun c => c.features.length != 2) then throw "invalid contrast"
  let s := (p.appeal.map (signals p.keys)).getD {}
  let current := (p.appeal.map (fun a => p.context.filter (locally a))).getD p.context
  let previous := unopposed p.original
  let valid := previous.filter (fun v => current.any (fun w => w.2 == v.2))
  let focal := (p.contrast.map (attributes p.keys)).getD []
  let concrete := if p.contrast.any (fun x => x.kind == .urgent || x.kind == .fee) then focal else []
  let adverse := if p.contrast.any (fun x => x.kind == .exposure) then focal else []
  let novelty := if p.contrast.any (fun x => x.kind == .novel || x.kind == .more) then focal else []
  let selected := p.event.filter (fun v => v.1 != "event.repeat")
  let update := first [concrete,selected,s.practical]
  let core := first [update,valid,current]
  let evidence := first [update,current]
  let limited := first [update,previous,current]
  let broad := first [concrete,adverse,novelty,selected,s.planned,s.reception,s.wait,
                      unopposed current,s.details,focal,current]
  let backed := current.filter (fun v =>
    v.1 != "care" || p.appeal.all (fun a => a.own.contains "activeAim" ||
      a.own.contains "helpValue" || a.own.contains "impactAssessment" ||
      a.own.contains "methodQuestion" || a.own.contains "repeatedGiving"))
  let qualifying := if p.appeal.any (fun a => a.own.contains "limitedBudget" &&
    !a.facts.contains .room) then [] else s.details
  let trial := fun name (vs : Votes) =>
    let distinct := vs.eraseDups
    Trial.mk name distinct (Priority.resolve p.keys (distinct.map fun v => ⟨v.1,v.2⟩) [])
  let attempts := [
    trial "binding" (first [s.binding,p.revised]),
    trial "plans" (first [s.planned,current]),
    trial "uptake" (first [s.binding,s.reception,current]),
    trial "report" (first [s.report,s.wait,current]),
    trial "pending" (first [s.wait,s.practical,current]),
    trial "attribute" (first [focal,p.situated]),
    trial "burden" (first [concrete,adverse,p.event,p.situated]),
    trial "variety" (first [novelty,p.event,p.situated]),
    trial "scoped" core,
    trial "preserve" limited,
    trial "replace" evidence,
    trial "grounded" (first [update,backed]),
    trial "involvement" (first [update,qualifying,backed]),
    trial "converge" (update ++ current),
    trial "combined" broad]
  return Json.mkObj [("attempts",toJson attempts),("signals",toJson s),("local",toJson current),
                     ("specific",toJson update), ("attribute",toJson focal),("backed",toJson backed)]
end Scope

private def fields (j : Json) (names : List String) : Except String Unit := do
  let obj ← j.getObj?
  unless obj.size == names.length && names.all obj.contains do throw s!"expected only {names}"

private def parse (j : Json) : Except String Json := do
  fields j ["keys","original","context","situated","revised","event","appeal","contrast"]
  let a ← j.getObjVal? "appeal"
  let c ← j.getObjVal? "contrast"
  if c != .null then fields c ["kind","features"]
  if a != .null then
    fields a ["gives","own","facts","inquiry","exchange"]
    let i ← a.getObjVal? "inquiry"
    let e ← a.getObjVal? "exchange"
    if i != .null then fields i ["scope","outstanding"]
    if e != .null then fields e ["topic","answer","reaction"]
  Scope.forward (← fromJson? j)

def main (args : List String) : IO Unit := do
  unless args == ["--forward"] do throw (IO.userError "expected --forward")
  let input ← IO.getStdin
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    match (Json.parse line).bind parse with
    | .error e => throw (IO.userError e)
    | .ok j => IO.println j.compress
