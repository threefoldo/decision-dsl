import DecisionPrinciples.Interaction

namespace DecisionDSL.RivalMotives
open Reconstruction Reconstruction.Explanation

inductive Aim where
  | solitude | avoidPerson | recovery | obligation | contact | company | discreetExchange | honesty
  deriving DecidableEq, Lean.ToJson, Repr

def rivals : List Aim :=
  [.solitude,.avoidPerson,.recovery,.obligation,.contact,.company,.discreetExchange,.honesty]

inductive Fact where
  | privateSpace | conflict | unwantedEncounter | fatigue | needBreak | arrangement
  | conversation | companyWanted | socialOccasion | speechConcern | directQuestion | candor
  deriving Lean.FromJson, Lean.ToJson, DecidableEq

inductive Basis where
  | reported | context | other | later
  deriving Lean.FromJson, Lean.ToJson, DecidableEq

structure Clue where
  fact : Fact
  basis : Basis
  deriving Lean.FromJson, Lean.ToJson

/-- A situation suggests candidates independently of how each plan performs. -/
def suggestsAim : Fact → Aim
  | .privateSpace => .solitude
  | .conflict | .unwantedEncounter => .avoidPerson
  | .fatigue | .needBreak => .recovery
  | .arrangement => .obligation
  | .conversation => .contact
  | .companyWanted | .socialOccasion => .company
  | .speechConcern => .discreetExchange
  | .directQuestion | .candor => .honesty

def relevant (c : Clue) (a : Aim) : Bool :=
  (c.basis == .context || c.basis == .reported) && suggestsAim c.fact == a

theorem laterExcluded (f : Fact) (a : Aim) : relevant ⟨f,.later⟩ a = false := by
  simp [relevant]

structure Plan where
  key : String
  available : Option Bool
  alone : Option Bool
  focal : Option Bool
  pause : Option Bool
  promise : Option Bool
  channel : Option Interaction.Channel
  across : Option Bool
  candid : Option Bool
  deriving Lean.FromJson, Lean.ToJson

/-- A channel describes communication, not the full set of people present.
The focal person or group is fixed across the comparison. -/
def consistent (p : Plan) : Bool :=
  !(p.alone == some true && (p.focal == some true || p.channel == some .inPerson)) &&
  !(p.across == some true && p.channel != some .inPerson)

def feature (a : Aim) (p : Plan) : Option Bool :=
  match a with
  | .solitude => if p.focal == some true || p.channel == some .inPerson then some false else p.alone
  | .avoidPerson => if p.alone == some true then some true else p.focal.map (!·)
  | .recovery => p.pause
  | .obligation => p.promise
  | .company => if p.alone == some true then some false else p.focal
  | .contact => p.channel.map (· != .apart)
  | .discreetExchange =>
    match p.channel with
    | some .apart => some false
    | some _ => p.across.map (!·)
    | none => none
  | .honesty => p.candid

structure Prediction where
  aim : Aim
  features : List (String × Option Bool)
  kept : List String
  clues : List Clue
  deriving Lean.ToJson

/-- Compare under access to both options. Unknown attributes admit either
value. Missing evidence cannot turn a hypothetical contrast into a finding. -/
def predictAim (plans : List Plan) (cs : List Clue) (a : Aim) : Prediction :=
  let menu : List (OptionModel String) := plans.map fun p => ⟨p.key,none,true⟩
  let lookup := fun (o : OptionModel String) =>
    (plans.find? (·.key == o.action)).bind (feature a)
  ⟨a,plans.map (fun p => (p.key,feature a p)),Motives.possibleWinners menu [lookup],
   cs.filter (relevant · a)⟩

structure Finding where
  state : String
  kept : List String
  contributing : List Aim
  deriving Lean.ToJson, DecidableEq, Repr

/-- Pool only individually distinguishing, independently supported directions.
An unavailable or unconfirmed rival prevents credit for a preference. -/
def combine (plans : List Plan) (ps : List Prediction) (assumeAccess : Bool) : Finding :=
  let keys := plans.map (·.key)
  if plans.any (·.available == some false) then ⟨"blocked",keys,[]⟩
  else if !assumeAccess && plans.any (·.available.isNone) then ⟨"accessUnknown",keys,[]⟩
  else
    let supported := ps.filter fun r => !r.clues.isEmpty && r.kept.length == 1
    let kept := keys.filter fun k => supported.isEmpty || supported.any (·.kept.contains k)
    let state := if supported.isEmpty then "noContrast" else if kept.length == 1 then "single" else "conflict"
    ⟨state,kept,supported.map (·.aim)⟩

structure Analysis where
  predictions : List Prediction
  evidence : Finding
  ifAvailable : Finding
  contextOnly : Finding
  without : List (Clue × Finding)
  deriving Lean.ToJson

def analyze (plans : List Plan) (cs : List Clue) : Except String Analysis := do
  unless plans.length == 2 && (plans.map (·.key)).eraseDups.length == 2 &&
      plans.all consistent do throw "Expected two distinct, consistent plans"
  let rows := fun clues => rivals.map (predictAim plans clues)
  let ps := rows cs
  let run := fun clues => combine plans (rows clues) false
  let minus := cs.zipIdx.map fun (c,i) => (c,run (cs.eraseIdx i))
  return ⟨ps,combine plans ps false,combine plans ps true,
    run (cs.filter (·.basis == .context)),minus⟩

structure Probe where
  name : String
  plans : List Plan
  deriving Lean.FromJson

structure Contrast where
  probe : String
  left : List String
  right : List String
  onlyLeft : List String
  onlyRight : List String
  deriving Lean.ToJson

/-- Disjoint predictions separate both hypotheses. A tie versus a single
choice can rule out only the latter, and only for one observed response. -/
def contrast (p : Probe) (a b : Aim) : Contrast :=
  let x := (predictAim p.plans [] a).kept
  let y := (predictAim p.plans [] b).kept
  ⟨p.name,x,y,x.filter (!y.contains ·),y.filter (!x.contains ·)⟩

structure PairTest where
  left : Aim
  right : Aim
  opposite : List Contrast
  oneSided : List Contrast
  deriving Lean.ToJson

def distinguish (choices : List Probe) (a b : Aim) : PairTest :=
  let diffs := choices.map fun p => contrast p a b
  ⟨a,b,diffs.filter (fun d => !d.onlyLeft.isEmpty && !d.onlyRight.isEmpty),
   diffs.filter (fun d => d.onlyLeft.isEmpty != d.onlyRight.isEmpty)⟩

def pairs (choices : List Probe) : List Aim → List PairTest
  | [] => []
  | a::rest => rest.map (distinguish choices a) ++ pairs choices rest

end DecisionDSL.RivalMotives

namespace DecisionDSL.RivalMotives

/-- No solitary option can lose on physical separation from one person.
A welcome visitor can break the converse implication. -/
theorem solitudeImpliesSeparation (p : Plan) (h : feature .solitude p = some true) :
    feature .avoidPerson p = some true := by
  simp only [feature] at h
  split at h
  · contradiction
  · simp [feature,h]

/-- Missing values that would yield a strict distinction, under both
options being available. Already settled or impossible directions are omitted. -/
def missingFeatures (p : Prediction) : List (String × List (String × Bool)) :=
  p.features.filterMap fun (key,_) =>
    if p.features.any (fun (k,value) => value == some (k != key)) then none
    else
      let needed := p.features.filterMap fun (k,v) =>
        if v.isNone then some (k,k == key) else none
      if needed.isEmpty then none else some (key,needed)

end DecisionDSL.RivalMotives
