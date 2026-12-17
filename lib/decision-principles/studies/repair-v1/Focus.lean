import DecisionPrinciples.V1

open Lean DecisionDSL
namespace Focus
abbrev Votes := List (String × String)

inductive Question where
  | amount | help | method | minimum | outside | recurring | task | target | impact
  deriving FromJson, DecidableEq
inductive Reply where
  | range | website | deferred | deduction | oneOff | sponsorship | example | suggestion
  deriving FromJson, DecidableEq
structure Inquiry where
  question : Question
  information : Reply
  deriving FromJson
structure Offer where
  gives : List (Option Bool)
  inquiry : Option Inquiry
  portion : Bool
  observations : List String
  facts : List Abduction.Fact
  deriving FromJson
structure Input where
  keys : List String
  offer : Option Offer
  «scoped» : Votes
  specific : Votes
  binding : Votes
  «attribute» : Votes
  reception : Votes
  original : Votes
  previous : Votes
  current : Votes
  broad : Votes
  deriving FromJson

def first : List Votes → Votes
  | [] => []
  | [] :: rest => first rest
  | x :: _ => x

def criterion (keys : List String) (o : Offer) (condition : Bool) (name : String) (yes : Bool) : Votes :=
  if !condition then [] else
    let vs := keys.zip o.gives
    let test := fun key => ((vs.lookup key).join).map (· == yes)
    match chooseByRequirement keys test with
    | some k => [(name,k)]
    | none => []

theorem gated (keys : List String) (o : Offer) (name : String) (yes : Bool) :
    criterion keys o false name yes = [] := by simp [criterion]

structure Evidence where
  unresolved : Votes := []
  external : Votes := []
  changing : Votes := []
  flexible : Votes := []
  feasible : Votes := []
  price : Votes := []
  execution : Votes := []
  clarified : Votes := []
  restraint : Votes := []
  deriving ToJson, Inhabited

/-- A price range does not answer a question about impact.
    Nor does it imply there is room in an individual's budget. -/
def pending (q : Inquiry) : Bool :=
  q.question == .impact && q.information != .example

#guard pending ⟨.impact,.range⟩
#guard !pending ⟨.amount,.range⟩
#guard !pending ⟨.impact,.example⟩

def review (keys : List String) (o : Offer) : Evidence :=
  let has := o.observations.contains
  let known := o.facts.contains
  let issue := fun t => o.inquiry.any (fun i => i.question == t)
  let payment := issue .task || issue .method || issue .amount
  let clarified := o.inquiry.any (fun i => i.information == .deduction || i.information == .range)
  let pressure := has "limitedBudget" || known .scarcity
  let favorable := has "approval" || has "activeAim" || has "impactAssessment" || has "helpValue" ||
    has "sameCausePast" || has "methodQuestion" || known .need
  let amount := pressure && favorable && o.portion
  let test := criterion keys o
  { unresolved := test (o.inquiry.any pending) "impactUnanswered" false
    external := test (issue .outside) "separateChannel" false
    changing := test (has "otherService" && has "helpValue") "serviceInstead" false
    flexible := test amount "flexibleGift" true
    feasible := test (amount && known .room) "affordableGift" true
    price := test (issue .minimum || issue .amount || has "payConcern") "checkPrice" false
    execution := test (payment && clarified) "taskMethod" true
    clarified := test (has "researchPlan" && payment && clarified) "methodBeforeStudy" true
    restraint := test (has "sectorConcern" && !has "impactAssessment") "sectorCaution" false }

def scrutinize (o : Offer) (r : String × String) : Bool :=
  let has := o.observations.contains
  if r.1 == "peerExample" || r.1 == "advice" then
    o.facts.contains .room || has "activeAim" || has "sameCausePast"
  else if r.1 == "specificDoubt" then !has "payConcern" || has "checkPending"
  else if r.1 == "research" || r.1 == "reliability" then
    !has "methodQuestion" || has "checkCondition" || o.facts.contains .distrust
  else true

def onAccounts (xs : Votes) : Votes :=
  xs.filter fun r => ["attribute.exposure","attribute.expression","attribute.novel","attribute.manual",
    "attribute.prompt","attribute.available"].contains r.1

def agreement (xs ys : Votes) : Votes :=
  let v := (xs ++ ys).eraseDups
  if !xs.isEmpty && !ys.isEmpty && (v.map Prod.snd).eraseDups.length == 1 then v else []

theorem noAgreement (votes : Votes) : agreement [] votes = [] ∧ agreement votes [] = [] := by
  simp [agreement]

structure Trial where
  name : String
  reasons : Votes
  result : Priority.Result
  deriving ToJson

def forward (p : Input) : Except String Json := do
  unless p.keys.length == 2 && p.keys.eraseDups == p.keys do throw "invalid menu"
  for xs in [p.scoped,p.specific,p.binding,p.attribute,p.reception,p.original,
      p.previous,p.current,p.broad] do
    unless xs.all (fun v => p.keys.contains v.2 && !v.1.isEmpty) do throw "invalid input direction"
  if let some o := p.offer then
    unless o.gives.length == 2 && p.attribute.isEmpty do throw "inconsistent offer"
  let x := (p.offer.map (review p.keys)).getD {}
  let weak := (p.offer.map (fun o => p.scoped.filter (scrutinize o))).getD p.scoped
  let direct := first [p.binding,p.specific,x.unresolved]
  let focused := first [direct,x.feasible,x.clarified,weak]
  let exploratory := first [direct,x.flexible,x.clarified,weak,p.reception]
  let opportunity := first [direct,onAccounts p.attribute,x.feasible,x.clarified,weak]
  let cautious := first [direct,x.restraint,x.external,x.changing,x.price,weak]
  let wider := first [direct,x.external,x.flexible,p.attribute,x.execution,weak,p.reception]
  let fallback := first [focused,p.reception,x.execution,p.attribute]
  let trial := fun name (vs : Votes) =>
    let distinct := vs.eraseDups
    Trial.mk name distinct (Priority.resolve p.keys (distinct.map fun v => ⟨v.1,v.2⟩) [])
  let tries := [
    trial "focused" focused,
    trial "opportunity" opportunity,
    trial "method" (first [p.binding,x.execution,p.scoped]),
    trial "channel" (first [p.binding,x.external,p.scoped]),
    trial "amount" (first [p.binding,x.price,p.scoped]),
    trial "service" (first [p.binding,x.changing,p.scoped]),
    trial "flexible" exploratory,
    trial "affordable" (first [p.binding,x.feasible,p.scoped]),
    trial "cautious" cautious,
    trial "wider" wider,
    trial "fallback" fallback,
    trial "stable" (agreement focused p.previous),
    trial "agree" (agreement focused p.broad),
    trial "corroborate" (agreement focused p.current),
    trial "consensus" (agreement (agreement focused p.previous) p.original)]
  return Json.mkObj [("attempts",toJson tries),("evidence",toJson x),("screened",toJson weak)]
end Focus

private def fields (j : Json) (names : List String) : Except String Unit := do
  let obj ← j.getObj?
  unless obj.size == names.length && names.all obj.contains do throw s!"expected only {names}"

private def parse (j : Json) : Except String Json := do
  fields j ["keys","offer","scoped","specific","binding","attribute","reception","original",
    "previous","current","broad"]
  let a ← j.getObjVal? "offer"
  if a != .null then
    fields a ["gives","inquiry","portion","observations","facts"]
    let q ← a.getObjVal? "inquiry"
    if q != .null then fields q ["question","information"]
  Focus.forward (← fromJson? j)

def main (args : List String) : IO Unit := do
  unless args == ["--forward"] do throw (IO.userError "expected --forward")
  let input ← IO.getStdin
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    match (Json.parse line).bind parse with
    | .error e => throw (IO.userError e)
    | .ok j => IO.println j.compress
