import DecisionPrinciples.V1.LayeredContext

open DecisionDSL DecisionDSL.Basic DecisionDSL.Interaction
namespace DesignLesson

-- Generated from nbs/1215-decision-dsl-design.rnb.json by design/context-and-process/lean --export

-- Run from lib/decision-principles with lake env lean ../../design/context-and-process/DesignLesson.lean

-- Cell 5 · VISIT
def visit : Situation String := {
  activity := some .onSite
  limitMinutes := none
  plans := [
    { key := "A", channel := some .inPerson, minutes := some 720,
      available := some true, effort := none },
    { key := "B", channel := some .apart, minutes := some 0,
      available := some true, effort := some false },
    { key := "C", channel := some .liveRemote, minutes := some 0,
      available := none, effort := some false }
  ] }

#eval visit.plans.map fun p => (p.key, p.available, p.minutes)

-- Cell 7 · WORLDS
def worldsFor (s : Situation String) :=
  (possibilities s.activity [.onSite, .live, .noTask]).flatMap
    fun task => completions task s.limitMinutes s.limitKm s.plans

def worlds := worldsFor visit

def keys (xs : List (String × Features)) := xs.map Prod.fst

#eval worlds.map keys
#eval offers .liveRemote .onSite 0 false

-- Cell 9 · STEPS
def contact (p : String × Features) := p.2.contact
def here    (p : String × Features) := p.2.presence

#eval worlds.forM fun w => do
  let first := keys (eliminateByAspect contact w)
  let both := keys (prioritizeAspects w [contact, here])
  IO.println s!"menu {keys w} → contact {first} → presence {both}"
  IO.println s!"  choose .presence returns {choose .presence w}"

-- Cell 11
def capped := { visit with limitMinutes := some 719 }

#eval (compareOptions capped).feasible
#eval (worldsFor capped).forM fun w => do
  IO.println s!"feasible {keys w} → kept {choose .presence w}"

-- Cell 14 · FORECAST
def forecast := compareOptions visit
def label {α} [Repr α] (x : α) := (reprStr x).splitOn "." |>.getLast!

#eval forecast.results.forM fun r => do
  let name := label r.priority
  IO.println s!"{name}   possible {r.possible}   guaranteed {r.guaranteed}"

-- Cell 16
open DecisionDSL.Reconstruction
def grade (answer : String) (r : Interaction.Result String) :=
  assess (visit.plans.map (·.key)) answer r.possible

#eval forecast.results.forM fun r => do
  let a := label (grade "A" r)
  let b := label (grade "B" r)
  IO.println s!"{label r.priority}   A {a}   B {b}"

-- Cell 19
theorem softStep {α : Type} (menu : List α) (test : α → Bool)
    (h : menu ≠ []) : eliminateByAspect test menu ≠ [] := by
  unfold eliminateByAspect
  cases menu.filter test with
  | nil => exact h
  | cons first rest => exact List.cons_ne_nil first rest

theorem softChain {α : Type} (menu : List α) (tests : List (α → Bool))
    (h : menu ≠ []) : prioritizeAspects menu tests ≠ [] := by
  induction tests generalizing menu with
  | nil => exact h
  | cons test rest ih => exact ih _ (softStep menu test h)

#print axioms softStep
#print axioms softChain

-- Cell 21
theorem composed (w : List (String × Features)) :
    choose .presence w = keys (prioritizeAspects w [contact, here]) := rfl

example (c : Channel) (t : Nat) (e : Bool) :
    (offers c .onSite t e).joint = (offers c .onSite t e).presence :=
  onSiteRequiresPresence c t e

#print axioms composed
#print axioms onSiteRequiresPresence

-- Cell 23
def trial (task : Option Activity) := { assumeAccess visit with activity := task }

def compareTask (task : Option Activity) : IO Unit := do
  IO.println (task.map label |>.getD "unknown")
  for r in (compareOptions (trial task)).results do
    if r.priority == .presence || r.priority == .sharedActivity then
      IO.println s!"  {label r.priority}   {r.possible} / {r.guaranteed}"

#eval [some Activity.onSite, some .live, none].forM compareTask

-- Shared policies from studies/layered-context-v1/Check.lean
open DecisionDSL.LayeredContext
def sharedHierarchy : KnowledgeHierarchy := {
  version := "layered-v1.0"
  rules := [
    -- Domain default: unfamiliar organization is not established as trusted
    { id := "Domain(CharitableGiving).unfamiliar_not_trusted"
      tier := .domainDefault
      requiredDomain := some "CharitableGiving"
      whenClaims := [{ subject := "R", prop := "familiar_with_org", value := .b false }]
      subject := "Org", prop := "org_trusted", value := .s "unknown" },
    -- Group prior: Parent -> child welfare salience
    { id := "Group(Parent).child_welfare_salience"
      tier := .groupPrior
      requiredRoles := [("R", "Parent")]
      subject := "R", prop := "salience_child_welfare", value := .s "high" },
    -- Role x Domain interaction: Parent x CharitableGiving -> values child-focused cause
    { id := "Interaction(Parent×CharitableGiving).values_cause"
      tier := .roleDomainPrior
      requiredDomain := some "CharitableGiving"
      requiredRoles := [("R", "Parent")]
      whenClaims := [{ subject := "Org", prop := "focus", value := .s "child_welfare", speaker := none }]
      subject := "R", prop := "values_cause", value := .b true },
    -- Role x Domain interaction: Parent x Purchase -> values baby gear
    { id := "Interaction(Parent×Purchase).values_baby_gear"
      tier := .roleDomainPrior
      requiredDomain := some "Purchase"
      requiredRoles := [("R", "Parent")]
      whenClaims := [{ subject := "Item", prop := "category", value := .s "baby_gear", speaker := none }]
      subject := "R", prop := "values_item", value := .b true },
    -- Personal history: gives small amounts to trusted orgs -> trust required before giving
    { id := "PersonalHistory(small_to_trusted).trust_required"
      tier := .personalHistory
      requiredDomain := some "CharitableGiving"
      whenClaims := [{ subject := "R", prop := "giving_habit", value := .s "small_to_trusted" }]
      subject := "R", prop := "trust_required_before_giving", value := .b true },
    -- Multi-role conflict demonstration (Student vs Gamer on budget sensitivity)
    { id := "Group(Student).budget_sensitive"
      tier := .groupPrior
      requiredRoles := [("R", "Student")]
      subject := "R", prop := "budget_sensitive", value := .b true },
    { id := "Group(Gamer).high_gpu_spend"
      tier := .groupPrior
      requiredRoles := [("R", "Gamer")]
      subject := "R", prop := "budget_sensitive", value := .b false }
  ]
}

/-! ## Shared 3-Stage Policies (Layer 4: Zero `drop`, Zero `unlessPresent`) -/

def careReason : ReasonRule := {
  name := "care_for_cause"
  premises := [{ subject := "R", prop := "values_cause", expected := .b true }]
  tests := [.flagTrue "supports_cause"]
}

def learnMoreReason : ReasonRule := {
  name := "preserve_review_window"
  premises := [{ subject := "R", prop := "wants_to_learn_more", expected := .b true }]
  tests := [.flagTrue "preserves_review_window"]
}

def trustHistoryReason : ReasonRule := {
  name := "unverified_org_caution"
  premises := [
    { subject := "R", prop := "trust_required_before_giving", expected := .b true },
    { subject := "R", prop := "familiar_with_org", expected := .b false }
  ]
  tests := [.flagTrue "preserves_review_window"]
}

def trustHistoryScreen : ScreenRule := {
  name := "trust_gate"
  premises := [
    { subject := "R", prop := "trust_required_before_giving", expected := .b true },
    { subject := "R", prop := "familiar_with_org", expected := .b false }
  ]
  tests := [.flagTrue "preserves_review_window"]
}

def actorImpactReason : ReasonRule := {
  name := "actor_expects_impact"
  premises := [{ subject := "Org", prop := "immediate_impact", expected := .b true, speaker := some .actor }]
  tests := [.flagTrue "supports_cause"]
}

def policyStrict : Policy := {
  name := "giving_strict"
  mode := .strict
  reasons := [careReason, learnMoreReason, actorImpactReason]
}

def policyPriorGate : Policy := {
  name := "giving_prior_gate"
  mode := .withPriors
  screens := [trustHistoryScreen]
  reasons := [careReason, learnMoreReason, actorImpactReason]
}

def policyPriorSoft : Policy := {
  name := "giving_prior_soft"
  mode := .withPriors
  reasons := [careReason, trustHistoryReason, actorImpactReason]
}

def policyColdStart : Policy := {
  name := "giving_cold_start"
  mode := .withGroup
  reasons := [careReason, learnMoreReason, actorImpactReason]
}

-- Cell 27 · OFFER
def actions : List OptionItem := [
  { key := "G", basis := .observed, flags :=
    [("supports_cause", some true), ("preserves_review_window", some false)] },
  { key := "K", basis := .assumed, flags :=
    [("supports_cause", some false), ("preserves_review_window", some true)] } ]

#eval actions.map fun o => (o.key, Lean.toJson o.basis)

-- Cell 29 · GIFT
def earlier (ref who prop : String) (value : Val)
    (speaker : SpeakerRole := .actor) : LayeredContext.Claim :=
  { subject := who, prop, value, speaker, sourceRef := ref }

def gift : ObservedContext := {
  domain := "CharitableGiving"
  entities := [⟨"R", "Actor", ["Parent"]⟩, ⟨"P", "Counterparty", ["Fundraiser"]⟩,
               ⟨"Org", "Charity", ["ChildCharity"]⟩]
  options := actions
  claims := [
    earlier "P@15846" "Org" "focus" (.s "child_welfare") .counterparty,
    earlier "R@15837" "R" "values_cause" (.b true),
    earlier "R@15845" "R" "giving_habit" (.s "small_to_trusted"),
    earlier "R@15847" "R" "familiar_with_org" (.b false),
    earlier "R@15849" "R" "wants_to_learn_more" (.b true),
    earlier "P@15850" "Org" "immediate_impact" (.b true) .counterparty ] }

#eval (activeClaims gift).map (·.sourceRef)

-- Cell 31
def trust (mode : ResolutionMode) :=
  resolveProperty mode gift sharedHierarchy "R" "trust_required_before_giving"

#eval Lean.toJson (trust .strict)
#eval Lean.toJson (trust .withPriors)
#eval Lean.toJson (resolveProperty .strict gift sharedHierarchy
  "Org" "immediate_impact")

-- Cell 33 · REASONS
def direct := { policyPriorGate with mode := .strict }
def runGift (p : Policy) := evaluate p sharedHierarchy gift

#eval [direct, policyPriorGate].forM fun p => do
  let t ← IO.ofExcept (runGift p)
  let screens := t.screen.active.map ActiveScreen.name
  IO.println s!"{Lean.toJson p.mode}   screens {screens}   kept {t.screen.possible}"
  for r in t.reasons do
    IO.println s!"  {r.name}   active {r.active}   supports {r.supported}"
  IO.println s!"  {t.result.state} {t.result.kept}"

-- Cell 35
def checkGift (p : Policy) (choice : String) : IO Unit := do
  let t ← IO.ofExcept (runGift p)
  let keys := actions.map OptionItem.key
  let fit := Reconstruction.assess keys choice t.result.kept
  let grade := (reprStr fit).splitOn "." |>.getLast!
  IO.println s!"{Lean.toJson p.mode}   record {choice}   {grade}"

#eval checkGift direct "K"
#eval checkGift policyPriorGate "K"
#eval checkGift policyPriorGate "G"

-- Cell 37
example (p : Policy) (h : KnowledgeHierarchy) (s : ObservedContext)
    (c : LayeredContext.Claim) (late : c.phase ≠ .earlier) :
    evaluate p h { s with claims := c :: s.claims } = evaluate p h s :=
  evaluate_cutoff_sound p h s c late

#print axioms evaluate_cutoff_sound

-- Cell 42
def rooms := [("East", true, false), ("West", false, true)]
def quiet (r : String × Bool × Bool) := r.2.1
def closer (r : String × Bool × Bool) := r.2.2

#eval (prioritizeAspects rooms [quiet, closer]).map Prod.fst
#eval (prioritizeAspects rooms [closer, quiet]).map Prod.fst

-- Cell 45
def draw : List (Rat × Rat) := [(10, 1/2), (-4, 1/2)]
def ticket (w : Rat) := do
  let score ← expectedUtility (lossValue 0 w) draw
  let menu := [("fixed", (2 : Rat)), ("draw", score)]
  return (w, score, (best Prod.snd menu).map Prod.fst)

#eval [(1 : Rat), 3/2, 2].forM fun w => do
  let some (_, score, keep) := ticket w
    | throw (IO.userError "Check probabilities")
  IO.println s!"weight {w}   fixed 2   draw {score}   keep {keep}"

end DesignLesson
