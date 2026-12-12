import Std

namespace DecisionDSL.Basic

/-- A context for deciding, in the sense of Decision Quality. -/
structure Frame (Goal Actor Boundary : Type) where
  purpose : Goal
  perspective : Actor
  scope : Boundary

inductive EvidenceKind where
  | reportedReason | observation | hypothesis
  deriving DecidableEq, Repr

structure Claim (α : Type) where
  content : α
  basis : EvidenceKind
  source : String

/-- Search can supply new options, evidence, or goals before another inference. -/
structure SearchState (α ε γ : Type) where
  alternatives : List α
  evidence : List ε
  goals : List γ

inductive Discovery (α ε γ : Type) where
  | alternative (a : α) | evidence (e : ε) | goal (g : γ)

def incorporate {α ε γ : Type} (s : SearchState α ε γ) : Discovery α ε γ → SearchState α ε γ
  | .alternative a => { s with alternatives := s.alternatives ++ [a] }
  | .evidence e => { s with evidence := s.evidence ++ [e] }
  | .goal g => { s with goals := s.goals ++ [g] }

/-- Explicitly separate a decision at the time, an action later and its consequence. -/
structure DecisionEpisode (α Ω : Type) where
  chosen : α
  executed : Option α
  realized : Option Ω

/-- Luce relative choice strength for an identified alternative in its menu. -/
def relativeStrength {α : Type} [DecidableEq α] (strength : α → Rat)
    (option : α) (menu : List α) : Option Rat :=
  let options := menu.eraseDups
  if options.contains option && options.all (fun a => strength a > 0) then
    some (strength option / (options.map strength).sum)
  else none

/-- Ordinal comparison with a supplied memory sample, the rank component of decision by sampling. -/
def sampledWins (x : Rat) (comparisonSet : List Rat) : Option Rat :=
  if comparisonSet.isEmpty then none else
    some (((comparisonSet.filter (· < x)).length : Rat) / comparisonSet.length)

/-- DeGroot: one listener's one-step update; weights must sum to one. -/
def poolOpinions (neighbors : List (Rat × Rat)) : Option Rat :=
  if neighbors.all (fun (w,_) => w ≥ 0) && (neighbors.map Prod.fst).sum == 1 then
    some ((neighbors.map fun (w,opinion) => w*opinion).sum)
  else none

/-- Relative importance of dissonant cognitions to one focal cognition. -/
def dissonanceRatio (dissonant consonant : List Nat) : Option Rat :=
  let total := dissonant.sum + consonant.sum
  if total == 0 then none else some ((dissonant.sum : Rat)/total)

/-- Basic psychological needs theory supplies three dimensions, without a prescribed aggregation. -/
structure NeedProfile where
  autonomy : Option Rat
  competence : Option Rat
  relatedness : Option Rat

/-- Explicit proposed intervention in a supplied causal response model. -/
def interventionContrast {α σ : Type} (response : α → σ → Rat)
    (treatment reference : α) (background : σ) :=
  response treatment background - response reference background

/-- A bounded two-stage routing policy; a model of the triggers must be supplied. -/
def reflect {σ α : Type} (initial : σ → α) (reconsider : σ → α → Bool)
    (deliberate : σ → α → α) (s : σ) : α :=
  let intuitive := initial s
  if reconsider s intuitive then deliberate s intuitive else intuitive

/-- A concept region and an executable finite-domain inclusion check. -/
def regionEntails {α : Type} (domain : List α) (narrow wide : α → Bool) : Bool :=
  domain.all fun a => !narrow a || wide a

def prototypeMembership (distance radius : Rat) : Bool := distance ≤ radius

/-- One-dimensional fuzzy membership with specified support and peak. -/
def triangularMembership (lo peak hi x : Rat) : Option Rat :=
  if !(lo < peak && peak < hi) then none
  else if x ≤ lo || hi ≤ x then some 0
  else if x ≤ peak then some ((x-lo)/(peak-lo))
  else some ((hi-x)/(hi-peak))

def selectDefault {α : Type} (active : Option α) (otherwise : α) := active.getD otherwise

end DecisionDSL.Basic
