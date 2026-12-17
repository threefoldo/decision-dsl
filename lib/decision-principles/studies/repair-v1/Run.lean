import DecisionPrinciples.V1

/- Experimental combinations of frozen rules. No case key, dataset, source
   text or observed choice is present in a forward request. -/
open Lean DecisionDSL DecisionDSL.Reconstruction DecisionDSL.Reconstruction.Explanation

namespace Repair
abbrev Reasons := List Priority.Reason

inductive Observation where
  | approval | methodQuestion | impactAssessment | sameCausePast | otherGiving
  | repeatedGiving | otherService | otherFocus | limitedBudget | researchPlan
  | specificConcern | sectorConcern | helpValue | infrequent | checkCondition
  | payConcern | context | information | boundary | cashAlternative | activeAim
  | serviceQuestion | checkPending
  deriving FromJson, ToJson, DecidableEq

inductive Appeal where
  | peerHistory | peerPlan | noReplyToCheck
  deriving FromJson, ToJson, DecidableEq

inductive Feature where
  | present | absent | unknown | possible | expected
  deriving FromJson, ToJson, DecidableEq, Repr

inductive Basis where
  | none | goal | harm | need | request | fear | routine | prior | dislike | required
  | regret | taste | avoid | policy | advice | change | dispute | atGoal | atFear | atAvoid
  deriving FromJson, ToJson, DecidableEq, Repr

structure Supplement where
  situation : Option Abduction.Situation
  plans : List Standards.Plan
  evidence : Standards.Evidence
  recipient : List Observation
  fundraiser : List Appeal
  basis : Basis
  features : List Feature
  claims : List Priority.Claim
  deriving FromJson

-- Each reading is a projection of an answer-free CaseTrace run.
structure Reading where
  goals : List (String × List String)
  motives : List (String × List String)
  deriving FromJson

structure Plan where
  key : String
  routes : Option (List Route)
  deriving FromJson

structure Request where
  original : Reading
  evidence : Reading
  routes : Reading
  revised : Reading
  plans : List Plan
  stated : List End
  supplement : Supplement
  deriving FromJson

def Feature.value : Feature → Option Bool
  | .present | .expected => some true
  | .absent => some false
  | .unknown | .possible => none

/-- All the positive and negative tests compare the same feature in each plan. -/
def distinguish (keys : List String) (values : List (Option Bool)) (desired : Bool) : List String :=
  if keys.length != 2 || values.length != 2 || !values.all Option.isSome then []
  else
    let passing := (keys.zip values).filterMap fun (k,v) =>
      if v == some desired then some k else none
    if passing.length == 1 then passing else []

theorem missingFirst (keys : List String) (v : Option Bool) (d : Bool) :
    distinguish keys [none, v] d = [] := by simp [distinguish]

theorem missingSecond (keys : List String) (v : Option Bool) (d : Bool) :
    distinguish keys [v, none] d = [] := by simp [distinguish]

/-- Disclosure, advice, circumstances and preferences have different uses. -/
inductive Layer where
  | condition | personal | circumstance | practice | invitation | reversal
  deriving DecidableEq, ToJson, Repr

def Basis.reading : Basis → Option (Layer × Bool)
  | .required => some (.condition, true)
  | .avoid => some (.condition, false)
  | .goal | .regret => some (.personal, true)
  | .fear | .dislike => some (.personal, false)
  | .taste | .need => some (.circumstance, true)
  | .harm | .dispute => some (.circumstance, false)
  | .routine | .prior => some (.practice, true)
  | .policy | .request | .advice => some (.invitation, true)
  | .change => some (.reversal, false)
  | .none | .atGoal | .atFear | .atAvoid => Option.none

theorem disclosureExcluded :
    Basis.atFear.reading = none ∧ Basis.atGoal.reading = none ∧
      Basis.atAvoid.reading = none := by decide

structure Path where
  rule : String
  layer : Layer
  desired : Bool
  difference : List String
  deriving ToJson

def featurePaths (s : Supplement) : List Path :=
  match s.basis.reading with
  | none => []
  | some (layer,desired) =>
    let apply := fun l d => Path.mk ("feature." ++ (toJson s.basis).getStr?.toOption.getD "") l d
      (distinguish (s.plans.map (·.key)) (s.features.map Feature.value) d)
    [apply layer desired] ++ (if layer == .practice then [apply .reversal (!desired)] else [])

def appeals (s : Supplement) : List Path := Id.run do
  let some story := s.situation | return []
  let has := fun c => s.recipient.contains c
  let prior := fun f => story.facts.contains f
  let signal := fun c => s.evidence.signals.contains c
  let test := fun name layer yes =>
    Path.mk name layer yes (distinguish (s.plans.map (·.key)) (s.plans.map (·.participates)) yes)
  let mut rs := []
  -- A question by itself never constitutes a binding condition.
  if (has .checkCondition || signal .checkRequired) &&
      (has .checkPending || signal .unverified || s.fundraiser.contains .noReplyToCheck) &&
      !signal .verified then
    rs := rs ++ [test "pendingCheck" .condition false]
  if has .activeAim then rs := rs ++ [test "helpAim" .personal true]
  if has .cashAlternative then rs := rs ++ [test "noncashPractice" .personal false]
  if has .researchPlan || prior .verifyFirst then rs := rs ++ [test "research" .circumstance false]
  if has .specificConcern then rs := rs ++ [test "specificDoubt" .circumstance false]
  if has .limitedBudget && !prior .room then rs := rs ++ [test "reserve" .circumstance false]
  if has .impactAssessment && (has .approval || prior .need) then
    rs := rs ++ [test "valuedImpact" .circumstance true]
  if has .helpValue && (has .approval || prior .need) then
    rs := rs ++ [test "valuedHelp" .circumstance true]
  if has .repeatedGiving then
    rs := rs ++ [test "repeatGiving" .practice true, test "breakPractice" .reversal false]
  if has .infrequent then
    rs := rs ++ [test "infrequentGiving" .practice false, test "breakInfrequency" .reversal true]
  if has .approval then rs := rs ++ [test "praise" .invitation true]
  if has .methodQuestion then rs := rs ++ [test "askHow" .invitation true]
  if has .otherFocus then rs := rs ++ [test "differentFocus" .invitation false]
  if has .payConcern then rs := rs ++ [test "payConcern" .invitation false]
  return rs

def fromPaths (paths : List Path) (layer : Layer) : Reasons :=
  (paths.filterMap fun p =>
    if p.layer != layer then none else
      match p.difference with
      | [key] => some (Priority.Reason.mk p.rule key)
      | _ => none).eraseDups

def choices (r : Reading) : Reasons :=
  Priority.collect (r.goals ++ r.motives) []

def chainReasons (chains : List Abduction.Chain) : Reasons :=
  Priority.collect (chains.map fun c => ("path." ++ c.principle, Abduction.directions [c])) []

def edges (s : Supplement) (rs : Reasons) : List Priority.Edge :=
  ((s.claims.filter (Priority.admissible rs)).map fun c => (c.first,c.second)).eraseDups

/-- Stop at the first supported tier even if it is internally conflicted. -/
def first : List Reasons → Reasons
  | [] => []
  | [] :: rest => first rest
  | rs :: _ => rs

theorem preserveConflict (r : Priority.Reason) (rs : Reasons) (tail : List Reasons) :
    first ((r :: rs) :: tail) = (r :: rs) := rfl

structure Trial where
  name : String
  reasons : Reasons
  order : List Priority.Edge
  result : Priority.Result
  deriving ToJson

def applyRule (keys : List String) (name : String) (rs : Reasons) (order : List Priority.Edge := []) : Trial :=
  let distinct := rs.eraseDups
  ⟨name, distinct, order, Priority.resolve keys distinct order⟩

def forward (x : Request) : Except String Json := do
  let s := x.supplement
  let keys := s.plans.map (·.key)
  unless keys.length == 2 && keys.eraseDups == keys && keys.all (fun k => !k.trimAscii.isEmpty) &&
    x.plans.map (·.key) == keys && s.features.length == 2 do throw "invalid action keys"
  if let some a := s.situation then
    unless a.menu.map (·.key) == keys && s.basis == .none do throw "inconsistent menu"
  else
    unless s.recipient.isEmpty && s.fundraiser.isEmpty do throw "unscoped observations"
  for r in [x.original,x.evidence,x.routes,x.revised] do
    unless (r.goals ++ r.motives).all (fun (_,ks) => !ks.isEmpty &&
        ks.all keys.contains && ks.eraseDups == ks) do throw "invalid reading"
  let original := choices x.original
  let updated := choices x.revised
  let facts := (s.situation.map (·.facts)).getD []
  let chains := (s.situation.map Abduction.generate).getD []
  let tests := Standards.tests s.plans (Standards.supplement facts s.evidence)
  let norms := Priority.collect [] tests
  let previous := (if s.situation.isSome then chainReasons chains else original) ++ norms
  let combined := (previous ++ original).eraseDups
  let paths := featurePaths s ++ appeals s
  let atLayer := fromPaths paths
  let named := (x.stated.map (fun e => (toJson e).getStr?.toOption.getD ""))
  let condition := atLayer .condition
  let aim := atLayer .personal ++ updated.filter (fun r => named.contains r.name)
  let current := updated ++ norms ++ atLayer .circumstance
  let practice := atLayer .practice
  let invitation := atLayer .invitation
  let reverse := atLayer .reversal
  let rank := fun label rs => applyRule keys label rs (edges s rs)
  let guard := if (Priority.resolve keys original []).kept.length == 1 then original else []
  let exactRows := updated ++ condition ++ atLayer .personal
  let pooled := current ++ condition ++ atLayer .personal
  let guarded := first [condition,aim,guard,current,practice]
  let situated := first [condition,aim,current,practice]
  let attempts := [
    applyRule keys "original" original,
    applyRule keys "evidence" (choices x.evidence),
    applyRule keys "routes" (choices x.routes),
    applyRule keys "revised" updated,
    applyRule keys "existing" previous,
    applyRule keys "unranked" combined,
    rank "ordered" combined,
    applyRule keys "scope" exactRows,
    applyRule keys "context" pooled,
    applyRule keys "habit" (pooled ++ practice),
    applyRule keys "invitation" (pooled ++ practice ++ invitation),
    applyRule keys "reverse" (pooled ++ reverse),
    rank "guarded" guarded,
    rank "situated" situated,
    rank "broad" (first [condition,aim,current,practice,invitation])]
  if attempts.any (fun a => a.result.kept.isEmpty) then throw "invalid comparison"
  let menu := x.plans.map fun a => OptionModel.mk a.key a.routes true
  let branches := (Gaps.enumerate menu []).filter fun test => test.favor.length == 1
  let conflicts := (attempts.filter (fun a => a.name == "guarded" && a.result.state == "conflict")).map fun a =>
    keys.map fun k => (k, Priority.witnesses keys a.reasons a.order k)
  return Json.mkObj [("paths",toJson paths), ("tests",toJson tests), ("chains",toJson chains),
    ("attempts",toJson attempts), ("questions",toJson branches), ("witnesses",toJson conflicts.flatten)]

structure Score where
  keys : List String
  retained : List (List String)
  observed : String
  deriving FromJson

def score (s : Score) : Except String Json := do
  unless s.keys.length == 2 && s.keys.eraseDups == s.keys &&
      s.keys.contains s.observed do throw "invalid answer"
  let some alt := s.keys.find? (· != s.observed) | throw "missing alternative"
  let check := fun k result => do
    match assess s.keys k result with
    | .singlesOut => pure "single"
    | .conflicts => pure "contrary"
    | .leavesOpen => pure "open"
    | _ => throw "invalid score"
  let grades ← s.retained.mapM fun ks => do
    unless !ks.isEmpty && ks.eraseDups == ks && ks.all s.keys.contains do throw "invalid survivors"
    pure (← check s.observed ks, ← check alt ks)
  return toJson grades

end Repair

private def fields (j : Json) (expected : List String) : Except String Unit := do
  let obj ← j.getObj?
  unless obj.size == expected.length && expected.all obj.contains do
    throw s!"expected exactly {expected}"

private def each (j : Json) (name : String) (expected : List String) : Except String Unit := do
  for v in (← (← j.getObjVal? name).getArr?) do fields v expected

private def parseForward (j : Json) : Except String Json := do
  fields j ["original","evidence","routes","revised","plans","stated","supplement"]
  for name in ["original","evidence","routes","revised"] do
    fields (← j.getObjVal? name) ["goals","motives"]
  each j "plans" ["key","routes"]
  let s ← j.getObjVal? "supplement"
  fields s ["situation","plans","evidence","recipient","fundraiser","basis","features","claims"]
  fields (← s.getObjVal? "evidence") ["signals","preferredShare","reportedShare"]
  each s "plans" ["key","participates"]
  each s "claims" ["kind","first","second"]
  let prior ← s.getObjVal? "situation"
  if prior != .null then
    fields prior ["menu","facts"]
    each prior "menu" ["key","routes"]
  Repair.forward (← fromJson? j)

def main (args : List String) : IO Unit := do
  let run := fun j => do
    match args with
    | ["--forward"] => parseForward j
    | ["--score"] =>
      fields j ["keys","retained","observed"]
      Repair.score (← fromJson? j)
    | _ => throw "expected --forward or --score"
  let input ← IO.getStdin
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    match (Json.parse line).bind run with
    | .error e => throw (IO.userError e)
    | .ok j => IO.println j.compress
