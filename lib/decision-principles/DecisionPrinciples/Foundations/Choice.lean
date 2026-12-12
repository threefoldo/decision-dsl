import Std

namespace DecisionDSL.Basic

/-- Equal best scores preserve all candidates. An empty menu remains empty. -/
def best {α : Type} (score : α → Rat) (menu : List α) : List α :=
  match (menu.map score).max? with
  | none => []
  | some high => menu.filter fun x => score x == high

def satisfice {α : Type} (score : α → Rat) (aspiration : Rat) (order : List α) : Option α :=
  order.find? fun x => score x ≥ aspiration

def weightedAdd (attributes : List (Rat × Rat)) : Rat :=
  (attributes.map fun (weight, value) => weight * value).sum

/-- An ordered list of paired cues prevents accidental alignment of unrelated features. -/
def takeTheBest (cues : List (Bool × Bool)) : Ordering :=
  match cues.find? (fun (a,b) => a != b) with
  | some (true, false) => .gt
  | some (false, true) => .lt
  | _ => .eq

def tally (cues : List (Bool × Bool)) : Ordering :=
  compare ((cues.map Prod.fst).count true) ((cues.map Prod.snd).count true)

def recognition (leftRecognized rightRecognized : Bool) : Ordering :=
  compare leftRecognized.toNat rightRecognized.toNat

/-- One selected-aspect step of Tversky's EBA; sampling aspects is a separate mechanism. -/
def eliminateByAspect {α : Type} (hasAspect : α → Bool) (options : List α) : List α :=
  let hits := options.filter hasAspect
  if hits.isEmpty then options else hits

def dominates (pairedValues : List (Rat × Rat)) : Bool :=
  pairedValues.all (fun (a,b) => a ≥ b) && pairedValues.any (fun (a,b) => a > b)

def maximin (values : List Rat) := values.min?
def maximax (values : List Rat) := values.max?

def mean (xs : List Rat) : Option Rat :=
  if xs.isEmpty then none else some (xs.sum / xs.length)

def hurwicz (optimism : Rat) (values : List Rat) : Option Rat := do
  let low ← values.min?
  let high ← values.max?
  return optimism * high + (1-optimism) * low

/-- Smaller is preferable. Pairs are (best feasible payoff in state, own payoff). -/
def worstRegret (states : List (Rat × Rat)) : Option Rat :=
  (states.map fun (bestPayoff, own) => bestPayoff - own).max?

def expectedUtility (u : Rat → Rat) (outcomes : List (Rat × Rat)) : Option Rat :=
  if outcomes.all (fun (_,p) => p ≥ 0) && (outcomes.map Prod.snd).sum == 1 then
    some ((outcomes.map fun (x,p) => p * u x).sum)
  else none

inductive AmbiguityPolicy where
  | leastFavorable | equalMass

/-- Each missing probability is free to share the unassigned mass. Over that simplex,
the minimum expected utility puts all remaining mass on the lowest unknown utility.
Equal mass is a separate, symmetry-based completion of the very same evidence. -/
def residualExpectation (policy : AmbiguityPolicy) (u : Rat → Rat)
    (lottery : List (Rat × Option Rat)) : Option Rat := do
  let known := lottery.filterMap fun (x,p) => p.map fun m => (x,m)
  let unknown := lottery.filterMap fun (x,p) => if p.isNone then some (u x) else none
  if unknown.isEmpty then return ← expectedUtility u known
  let mass := (known.map Prod.snd).sum
  if mass > 1 || known.any (fun (_,p) => p < 0) then none else
    let unit ← match policy with
      | .leastFavorable => unknown.min?
      | .equalMass => mean unknown
    return (known.map fun (x,p) => p * u x).sum + (1-mass) * unit

def referenceChange (reference outcome : Rat) := outcome - reference

/-- Piecewise linear value function with an explicit reference and loss multiplier. -/
def lossValue (reference lossWeight outcome : Rat) : Rat :=
  let change := outcome - reference
  if change < 0 then lossWeight * change else change

private def rankSum (v w : Rat → Rat) (ordered : List (Rat × Rat)) : Rat :=
  (ordered.foldl (fun (state : Rat × Rat) (xp : Rat × Rat) =>
    let next := state.1 + xp.2
    (next, state.2 + (w next - w state.1) * v xp.1)) (0,0)).2

/-- Finite cumulative prospect functional. Arguments are value of change and separate
cumulative weighting curves. Gains accumulate from best down, losses from worst up.
The caller supplies monotone normalized weights and a value function with v(0)=0. -/
def cumulativeProspect (reference : Rat) (v wGain wLoss : Rat → Rat)
    (lottery : List (Rat × Rat)) : Option Rat := do
  let _ ← expectedUtility id lottery
  let changes := lottery.map fun (x,p) => (referenceChange reference x, p)
  let gains := (changes.filter fun x => x.1 > 0).mergeSort (fun x y => x.1 ≥ y.1)
  let losses := (changes.filter fun x => x.1 < 0).mergeSort (fun x y => x.1 ≤ y.1)
  return rankSum v wGain gains + rankSum v wLoss losses

/-- Hedonic editing: valuing each change separately can differ from integrating changes. -/
def mentalAccounts (v : Rat → Rat) (accounts : List (List Rat)) : Rat :=
  (accounts.map fun xs => v xs.sum).sum

/-- Explicitly specified insured or risky end wealth is valued in the same scale. -/
def endWealth (initial premium loss indemnity : Rat) := initial - premium - loss + indemnity

def prospectiveNet (futureBenefit futureCost : Rat) := futureBenefit - futureCost

def exponential (retention : Rat) (delay : Nat) (value : Rat) := value * retention ^ delay
def hyperbolic (k : Rat) (delay : Nat) (value : Rat) := value / (1 + k * delay)
def presentBias (beta retention : Rat) (delay : Nat) (value : Rat) :=
  (if delay == 0 then 1 else beta) * exponential retention delay value

end DecisionDSL.Basic
