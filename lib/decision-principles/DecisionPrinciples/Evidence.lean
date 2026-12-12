import DecisionPrinciples.Reconstruction
import Lean.Data.Json

namespace DecisionDSL.Reconstruction
open Basic

inductive Grade where
  | unknown | context | stated
  deriving DecidableEq, Repr, Lean.ToJson

/-- Credit requires both independent support and a real contrast. The caller
must check that a claim actually bears on this end, and predates the outcome. -/
def credit (fit : Fit) (distinguishes complete : Bool) (claims : List (Claim String)) : Grade :=
  if !complete || !distinguishes || !(fit == .singlesOut || fit == .narrows) then .unknown
  else if claims.any (grounded .reportedReason) then .stated
  else if claims.any (grounded .observation) then .context
  else .unknown
where
  grounded (kind : EvidenceKind) (c : Claim String) :=
    c.basis == kind && !c.source.trimAscii.isEmpty && !c.content.trimAscii.isEmpty

theorem noCreditWithoutEvidence (fit : Fit) (distinguishes complete : Bool) :
    credit fit distinguishes complete [] = .unknown := by
  simp [credit]

theorem noCreditWithoutContrast (fit : Fit) (complete : Bool) (claims : List (Claim String)) :
    credit fit false complete claims = .unknown := by
  simp [credit]

/-- An item's presence cannot establish a preference for it. Even an observed
preference is supplied separately from the option's name. -/
def Reading.grade {α : Type} (r : Reading α) (comparisonKnown : Bool) : Grade :=
  credit r.fit r.distinguishesFeasible comparisonKnown r.evidence

namespace Explanation

/-- Purposes have no action or item identifiers. -/
inductive End where
  | pleasure | relief | connection | care | health | mastery | progress | income
  | economy | security | autonomy | function | recognition | access | discovery
  | tailoring | improvement | duty | reward | reliability | relevance | parity | preservation | simplicity
  deriving DecidableEq, Repr, Lean.FromJson, Lean.ToJson

/-- A situation can suggest ends even before we know what anyone did. -/
inductive Cue where
  | favorableBid | distress | illness | priorTaste | anticipatedCompany | separation | recipientNeed | recipientTaste
  | breakdown | dependence | priceGap | shortage | newRole | persistentEffort
  | priorAim | skillReady | loomingDelay | difficultSetting | socialOccasion
  | favorableConditions | publicAttention | sourceDoubt
  deriving DecidableEq, Repr, Lean.FromJson

def suggests : Cue → List End
  | .favorableBid => [.income]
  | .distress => [.relief]
  | .illness => [.health]
  | .priorTaste => [.pleasure]
  | .anticipatedCompany | .separation => [.connection]
  | .recipientNeed => [.care]
  | .recipientTaste => [.care, .tailoring]
  | .breakdown => [.function]
  | .dependence => [.autonomy]
  | .priceGap => [.economy]
  | .shortage => [.access]
  | .newRole => [.function, .recognition]
  | .persistentEffort => [.progress, .mastery]
  | .priorAim => [.progress]
  | .skillReady => [.mastery]
  | .loomingDelay => [.duty, .relief]
  | .difficultSetting => [.relief]
  | .socialOccasion => [.connection, .duty]
  | .favorableConditions => [.pleasure]
  | .publicAttention => [.relevance]
  | .sourceDoubt => [.reliability]

/-- Anticipated means, distinct from the source evidence for valuing an end.
These are defeasible possibilities. No causal effect is guaranteed. -/
inductive Route where
  | timedAccess | preserveOption | observe | recognizeReach
  | sensory | recreation | expression | withdrawal | lowerExposure | movement
  | rest | contact | assistance | tailoredOffer | shareSkill | participate
  | create | tryChallenge | organize | finish | train | earn | lowerCost | reserve
  | acquire | restore | selfProvide | delegate | wait | avoidEffort | indulge
  | explore | meetStandard | screenClaims | screenScope | retainRecord
  | combineRecords | equalTreatment | deferToOthers
  deriving DecidableEq, Repr, Lean.FromJson, Lean.ToJson

def serves : Route → List End
  | .timedAccess => [.access, .discovery]
  | .preserveOption => [.autonomy, .security]
  | .observe => [.discovery, .connection]
  | .recognizeReach => [.relevance, .preservation]
  | .sensory => [.pleasure, .relief]
  | .recreation => [.pleasure, .connection]
  | .expression => [.relief, .recognition]
  | .withdrawal => [.relief, .security]
  | .lowerExposure => [.health, .security]
  | .movement => [.health, .relief]
  | .rest => [.health, .relief]
  | .contact => [.connection, .care]
  | .assistance => [.care, .duty]
  | .tailoredOffer => [.care, .connection, .tailoring]
  | .shareSkill => [.care, .improvement]
  | .participate => [.connection, .duty, .recognition]
  | .create => [.mastery, .recognition, .pleasure]
  | .tryChallenge => [.mastery, .pleasure]
  | .organize => [.progress, .relief]
  | .finish => [.progress, .relief, .duty]
  | .train => [.mastery, .progress]
  | .earn => [.income, .autonomy]
  | .lowerCost => [.economy, .access]
  | .reserve => [.security, .progress, .autonomy]
  | .acquire => [.access, .function, .progress]
  | .restore => [.function, .relief]
  | .selfProvide => [.autonomy, .mastery]
  | .delegate => [.function, .relief]
  | .wait => [.security, .economy]
  | .avoidEffort => [.simplicity, .relief]
  | .indulge => [.reward, .pleasure]
  | .explore => [.discovery, .pleasure]
  | .meetStandard => [.duty, .recognition]
  | .screenClaims => [.reliability, .duty]
  | .screenScope => [.relevance, .simplicity]
  | .retainRecord => [.preservation, .access]
  | .combineRecords => [.simplicity, .preservation]
  | .equalTreatment => [.parity, .duty]
  | .deferToOthers => [.simplicity, .connection]

structure OptionModel (α : Type) where
  action : α
  routes : Option (List Route) -- none means missing information, not inability
  feasible : Bool := true

structure Evidence where
  source : String
  account : String
  cues : List Cue := []
  stated : List End := []

def Evidence.forEnd (e : Evidence) (g : End) : List (Claim String) :=
  (if e.stated.contains g then [⟨e.account, .reportedReason, e.source⟩] else []) ++
  (if e.cues.any (fun c => (suggests c).contains g) then
    [⟨e.account, .observation, e.source⟩] else [])

structure Interpretation (α : Type) where
  goal : End
  predicted : List α
  fit : Fit
  grade : Grade

def opportunities {α} (p : OptionModel α) : List End :=
  (p.routes.getD []).flatMap serves

/-- Two independent paths into the candidate set. A cue may also suggest an
end served only by a rival, or one that neither option can advance. -/
def hypotheses {α} (menu : List (OptionModel α)) (e : Evidence) : List End :=
  (e.stated ++ e.cues.flatMap suggests ++ menu.flatMap opportunities).eraseDups

def predict {α} (menu : List (OptionModel α)) (goal : End) : List α :=
  let feasible := menu.filter (·.feasible)
  if feasible.any (·.routes.isNone) then feasible.map (·.action)
  else (prioritizeAspects feasible [fun p => (opportunities p).contains goal]).map (·.action)

def explain {α} [DecidableEq α] (menu : List (OptionModel α)) (e : Evidence) (observed : α) :
    List (Interpretation α) :=
  let feasible := menu.filter (·.feasible)
  let options := feasible.map (·.action)
  let complete := feasible.all (·.routes.isSome) && options.eraseDups.length == options.length
  (hypotheses menu e).map fun g =>
    let prediction := predict menu g
    let fit := assess options observed prediction
    ⟨g, prediction, fit,
      credit fit (prediction.length < options.length) complete (e.forEnd g)⟩

def leading {α} (xs : List (Interpretation α)) : List End :=
  let reported := xs.filter (·.grade == .stated)
  (if reported.isEmpty then xs.filter (·.grade == .context) else reported).map (·.goal)

end Explanation
end DecisionDSL.Reconstruction
