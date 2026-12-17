import DecisionPrinciples.Motives

/- Experimental comparisons. A plan can pursue a benefit while keeping
enough of a resource. The threshold and the effectiveness of the means are
independent questions. This is a conditional calculation, not an attribution. -/
namespace DecisionDSL.Sufficiency
open Reconstruction.Explanation

structure Plan (α : Type) where
  key : α
  cost : Nat
  offers : Bool
  deriving Lean.FromJson, Lean.ToJson

structure Test where
  budget : Nat
  minimum : Option Nat
  effective : Option Bool
  seekBenefit : Bool
  protectReserve : Bool
  deriving Lean.FromJson, Lean.ToJson

def enough (budget minimum cost : Nat) : Bool :=
  decide (cost + minimum ≤ budget)

theorem positiveCostCannotPreserveAll (b c : Nat) (hc : 0 < c) :
    enough b b c = false := by
  simp [enough, hc]

/-- Compare plans under one shared reserve requirement and one shared
delivery condition. The two tests may be satisfied by the same plan. -/
def choose {α} (plans : List (Plan α)) (t : Test) (floor : Nat)
    (works reserveFirst : Bool) : List α :=
  let feasible := plans.filter fun p => decide (p.cost ≤ t.budget)
  let benefit := fun p : Plan α => t.seekBenefit && p.offers && works
  let reserve := fun p : Plan α => t.protectReserve && enough t.budget floor p.cost
  let order := if reserveFirst then [reserve,benefit] else [benefit,reserve]
  (prioritizeAspects feasible order).map (·.key)

/-- If the minimum is unknown, only thresholds at which an option stops
meeting it can change the ranking. Feasible floors go from zero to budget. -/
def thresholds {α} (plans : List (Plan α)) (t : Test) : List Nat :=
  match t.minimum with
  | some n => [n]
  | none => (0 :: (plans.filter fun p => 0 < p.cost && p.cost ≤ t.budget).map
      fun p => t.budget - p.cost + 1).eraseDups

def survivors {α} [DecidableEq α] (plans : List (Plan α)) (t : Test) : List α :=
  let outcomes := (thresholds plans t).flatMap fun n =>
    (t.effective.map (fun b => [b]) |>.getD [true,false]).flatMap fun works =>
      [choose plans t n works true, choose plans t n works false]
  (plans.map (·.key)).eraseDups.filter fun k => outcomes.any (·.contains k)

end DecisionDSL.Sufficiency
