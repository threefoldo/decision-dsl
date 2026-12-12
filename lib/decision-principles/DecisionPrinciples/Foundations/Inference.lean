import Std
namespace DecisionDSL.Basic

theorem modusPonens {p q : Prop} (implication : p → q) (fact : p) : q := implication fact
theorem modusTollens {p q : Prop} (implication : p → q) (denial : ¬q) : ¬p :=
  fun pTrue => denial (implication pTrue)
theorem conjunctLeft {p q : Prop} (both : p ∧ q) : p := both.1

/-- A countermodel witnesses failure of entailment within a finite possibility set. -/
def countermodel {α : Type} (premises conclusion : α → Bool) (worlds : List α) : Option α :=
  worlds.find? fun w => premises w && !conclusion w

def bayes (prior likelihoodIf likelihoodElse : Rat) : Option Rat :=
  let joint := prior * likelihoodIf
  let marginal := joint + (1-prior)*likelihoodElse
  if [prior,likelihoodIf,likelihoodElse].all (fun x => 0 ≤ x && x ≤ 1) && marginal > 0 then
    some (joint/marginal)
  else none

def frequency (events other : Nat) : Option Rat :=
  if events+other == 0 then none else some ((events : Rat)/(events+other))

def contingency (a b c d : Nat) : Option Rat := do
  return (← frequency a b) - (← frequency c d)

def calibrationLoss (forecast : Rat) (occurred : Bool) : Rat :=
  (forecast - (if occurred then 1 else 0)) ^ 2

def informationWorth (valueWithSignal currentBest acquisitionCost : Rat) :=
  valueWithSignal - currentBest - acquisitionCost

def anchorAdjust (anchor target adjustmentFraction : Rat) :=
  anchor + adjustmentFraction * (target-anchor)

/-- Retrieval-frequency proxy for availability. Representativeness of memory is unassumed. -/
def availability (recalled : List Bool) := frequency (recalled.count true) (recalled.count false)

def featureContrast (commonWeight leftWeight rightWeight common onlyLeft onlyRight : Rat) :=
  commonWeight*common - leftWeight*onlyLeft - rightWeight*onlyRight

def cityBlockDistance (dimensions : List (Rat × Rat × Rat)) : Rat :=
  (dimensions.map fun (weight,x,y) => weight * (x-y).abs).sum

def nearest {α : Type} (distance : α → Rat) (exemplars : List α) : List α :=
  match (exemplars.map distance).min? with
  | some d => exemplars.filter fun e => distance e == d
  | none => []

def projectInterval (lo hi x : Rat) : Bool := lo ≤ x && x ≤ hi
def convexSpan (examples : List Rat) : Option (Rat × Rat) := do
  return (← examples.min?, ← examples.max?)

/-- Override by the most specific applicable level. Conflicting values at a level survive. -/
def specificDefaults {α : Type} (levels : List (List α)) : List α :=
  (levels.find? fun xs => !xs.isEmpty).getD []

def analogyByDisplacement (a b c : Rat) := c + (b-a)

def deltaUpdate (rate prediction observed : Rat) := prediction + rate*(observed-prediction)
def qUpdate (rate discount old reward nextBest : Rat) :=
  deltaUpdate rate old (reward + discount*nextBest)

def empiricalMeanUpdate (priorCount : Nat) (old reward : Rat) :=
  old + (reward-old) / ((priorCount : Rat)+1)

def directedExploration (expectedValue uncertainty bonus : Rat) :=
  expectedValue + bonus*uncertainty

/-- Two-option reinforcement heuristic. The caller defines the success criterion. -/
def winStayLoseShift (lastLeft won : Bool) := if won then lastLeft else !lastLeft

def accumulatedEvidence (startingPoint : Rat) (increments : List Rat) := startingPoint + increments.sum
def signalCriterion (evidence criterion : Rat) : Bool := evidence ≥ criterion

end DecisionDSL.Basic
