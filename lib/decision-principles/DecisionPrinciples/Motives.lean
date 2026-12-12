import DecisionPrinciples.Evidence

namespace DecisionDSL.Reconstruction.Motives
open Explanation

/-- A motive can make several intermediate ends attractive. These are
hypotheses about why an end might matter, never an attribution of intent. -/
inductive Motive where
  | regulateMood | sustainBond | helpOthers | gainIndependence | buildCompetence
  | avoidHarm | financialResilience | pursueInterest | honorCommitment
  | earnRespect | protectReaders | applyStandards | reduceWaste
  deriving DecidableEq, Repr, Lean.ToJson

/-- Map an intermediate end to possible motives, conditional on the means.
For example, winning recognition is not an automatic consequence of practice. -/
def possibleMotives (r : Route) : End → List Motive
  | .pleasure => [.regulateMood, .pursueInterest]
  | .relief => [.regulateMood, .avoidHarm]
  | .reward => [.regulateMood, .pursueInterest]
  | .care | .tailoring => [.helpOthers, .sustainBond]
  | .connection => [.sustainBond]
  | .health => [.avoidHarm]
  | .mastery => [.buildCompetence, .pursueInterest]
  | .improvement => [.helpOthers, .buildCompetence]
  | .progress => if r == .train || r == .finish then [.buildCompetence, .honorCommitment]
    else [.honorCommitment, .pursueInterest]
  | .income | .economy => [.financialResilience, .gainIndependence]
  | .security => if r == .reserve || r == .wait || r == .preserveOption then
      [.financialResilience, .avoidHarm] else [.avoidHarm]
  | .autonomy => [.gainIndependence]
  | .function => if r == .delegate then [.avoidHarm] else [.gainIndependence, .avoidHarm]
  | .recognition => [.earnRespect]
  | .access => [.pursueInterest]
  | .discovery => [.pursueInterest, .buildCompetence]
  | .duty => [.honorCommitment, .applyStandards]
  | .reliability | .relevance => [.protectReaders, .applyStandards]
  | .parity => [.applyStandards]
  | .preservation => [.protectReaders, .reduceWaste]
  | .simplicity => [.reduceWaste]

structure Path where
  route : Route
  goal : End
  motive : Motive
  deriving DecidableEq, Repr, Lean.ToJson

/-- Generate all chains before consulting either the evidence or the action label. -/
def paths {α} (p : OptionModel α) : List Path :=
  (p.routes.getD []).eraseDups.flatMap fun r =>
    (serves r).flatMap fun g => (possibleMotives r g).map fun m => ⟨r,g,m⟩

inductive Signal where
  | strain | relationship | contactGap | vulnerableRecipient | dependence
  | repeatedPractice | perceivedAbility | threat | limitedFunds | contingency
  | longInterest | personalProject | socialExpectation | publicRole
  | uncertainClaims | comparableExamples | duplication | declaredStandard
  deriving DecidableEq, Repr, Lean.FromJson, Lean.ToJson

/-- Starting from the situation, without consulting the menu. -/
def suggestsMotive : Signal → List Motive
  | .strain => [.regulateMood]
  | .relationship | .contactGap => [.sustainBond]
  | .vulnerableRecipient => [.helpOthers]
  | .dependence => [.gainIndependence]
  | .repeatedPractice | .perceivedAbility => [.buildCompetence]
  | .threat => [.avoidHarm]
  | .limitedFunds | .contingency => [.financialResilience]
  | .longInterest => [.pursueInterest]
  | .personalProject | .socialExpectation => [.honorCommitment]
  | .publicRole => [.earnRespect]
  | .uncertainClaims => [.protectReaders]
  | .comparableExamples | .declaredStandard => [.applyStandards]
  | .duplication => [.reduceWaste]

/-- "shared" means the intermediate goal and the motive draw on the same
source clue. One datum cannot count as two independent observations. -/
inductive Basis where
  | additional | shared | later | assumed
  deriving DecidableEq, Repr, Lean.FromJson, Lean.ToJson

structure Clue where
  source : String
  detail : String
  basis : Basis
  signal : Signal
  deriving Lean.FromJson, Lean.ToJson

def Clue.candidates (c : Clue) : List Motive :=
  if c.source.trimAscii.isEmpty || c.detail.trimAscii.isEmpty then []
  else match c.basis with
    | .additional | .shared => suggestsMotive c.signal
    | .later | .assumed => []

theorem outcomeCannotSupplyMotive (c : Clue) :
    ({ c with basis := .later } : Clue).candidates = [] := by
  simp [Clue.candidates]

/-- A competing consideration is a separate, hypothetical comparison. None
for a particular option means we do not know whether it meets that criterion. -/
structure Pressure (α : Type) where
  criterion : String
  satisfies : α → Option Bool

structure Comparison (α : Type) where
  motiveOnly : List α
  motiveFirst : List α
  pressureFirst : List α
  deriving Lean.ToJson, DecidableEq

/-- Exact union of possible winners under independent unknown yes/no values.
For each contender its best completion gives it every unknown benefit and
gives rivals none. Under lexicographic filtering improving a contender or
weakening a rival cannot eliminate that contender. -/
def possibleWinners {α} [DecidableEq α] (menu : List (OptionModel α))
    (criteria : List (OptionModel α → Option Bool)) : List α :=
  let feasible := menu.filter (·.feasible)
  let ids := feasible.map (·.action)
  if ids.eraseDups.length != ids.length then [] else
    ids.filter fun a =>
      let tests := criteria.map fun f p => (f p).getD (p.action == a)
      (prioritizeAspects feasible tests).any (·.action == a)

/-- Compare both priority orders. Supplying an intermediate end requires a
path through that end to the motive on the same route. -/
def comparePriorities {α} [DecidableEq α] (menu : List (OptionModel α))
    (m : Motive) (pressure : Pressure α) (through : Option End := none) : Comparison α :=
  let aim := fun p : OptionModel α =>
    p.routes.map fun _ => (paths p).any fun path =>
      path.motive == m && through.all (· == path.goal)
  let rival := fun p : OptionModel α => pressure.satisfies p.action
  ⟨possibleWinners menu [aim], possibleWinners menu [aim,rival],
    possibleWinners menu [rival,aim]⟩

/-- Generate candidate intermediate ends from the entire menu and the source
before reviewing any action. Replay these alternatives in parallel without
presuming that the person thought of them all. -/
def throughEnds {α} [DecidableEq α] (menu : List (OptionModel α)) (e : Evidence)
    (m : Motive) (pressure : Pressure α) : List (End × Comparison α) :=
  let ps := (menu.filter (·.feasible)).flatMap paths
  let ends := (ps.filter (fun p => p.motive == m)).map (·.goal)
  (ends.eraseDups.filter fun g => !(e.forEnd g).isEmpty && !e.account.trimAscii.isEmpty &&
    !e.source.trimAscii.isEmpty).map fun g => (g,comparePriorities menu m pressure (some g))

/-- The cue must belong to this episode. Keep every reachable path, even
when none serves the observation. The caller can then inspect conflicts. -/
def replay {α} [DecidableEq α] (menu : List (OptionModel α)) (e : Evidence)
    (clue : Clue) (pressure : Pressure α) : List (Motive × Comparison α) :=
  if clue.source != e.source then [] else
    clue.candidates.map fun m => (m, comparePriorities menu m pressure)

inductive Support where
  | conjectured | sharedClue | additionalClue
  deriving DecidableEq, Repr, Lean.ToJson

/-- Scopes a bridge to its evidence. Even an explicit purpose cannot by
itself establish the motive behind it. -/
def support (e : Evidence) (clue : Clue) (p : Path) : Support :=
  if clue.source != e.source || !(clue.candidates.contains p.motive) ||
     !(serves p.route).contains p.goal || !(possibleMotives p.route p.goal).contains p.motive ||
     e.account.trimAscii.isEmpty || (e.forEnd p.goal).isEmpty then .conjectured
  else if clue.basis == .shared then .sharedClue else .additionalClue

structure Reading (α : Type) where
  motive : Motive
  predictions : Comparison α
  fit : Fit
  /-- All reachable explanations for this action under this motive. -/
  bridges : List Path
  /-- Subset for which the immediate objective has source evidence too. -/
  supported : List Path

/-- Apply the observation only after generating the hypotheses and replaying
the competing policy orders. Keep failed hypotheses. An open fit may mean
every action works, or that no action has a known path. Inspect bridges. -/
def reconstruct {α} [DecidableEq α] (menu : List (OptionModel α)) (e : Evidence)
    (clue : Clue) (pressure : Pressure α) (observed : α) : List (Reading α) :=
  let feasible := menu.filter (·.feasible)
  let ids := feasible.map (·.action)
  let valid := ids.eraseDups.length == ids.length && ids.contains observed
  let chosenPaths := (feasible.filter (·.action == observed)).flatMap paths
  (replay menu e clue pressure).map fun (m,predictions) =>
    let fit := if valid then assess ids observed predictions.motiveOnly else .invalidMenu
    let bridges := if valid then chosenPaths.filter (·.motive == m) else []
    ⟨m,predictions,fit,bridges,bridges.filter (fun p => support e clue p != .conjectured)⟩

end DecisionDSL.Reconstruction.Motives

