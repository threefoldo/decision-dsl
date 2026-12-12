import Std
namespace DecisionDSL.Basic

def inequityUtility (disadvantage advantage own other : Rat) :=
  own - disadvantage * max (other-own) 0 - advantage * max (own-other) 0

def utilitarian (individualUtilities : List Rat) := individualUtilities.sum
def prioritarian (v : Rat → Rat) (individualUtilities : List Rat) := (individualUtilities.map v).sum
def worstOff (individualUtilities : List Rat) := individualUtilities.min?
def bargainingProduct (own other outsideOwn outsideOther : Rat) : Option Rat :=
  if own ≥ outsideOwn && other ≥ outsideOther then some ((own-outsideOwn)*(other-outsideOther)) else none

def majority (votes : List Bool) := compare (votes.count true) (votes.count false)
def titForTat (previousCooperation : Option Bool) := previousCooperation.getD true

/-- Separate the five measured domains; the type carries no choice rule. -/
inductive Trait where
  | extraversion | agreeableness | conscientiousness | negativeEmotionality | openMindedness
  deriving DecidableEq, Repr

structure KeyedRating where
  domain : Trait
  reversed : Bool
  response : Option Nat

/-- Complete-case keyed mean for an externally specified instrument and scale. -/
def traitMean (domain : Trait) (lo hi : Nat) (items : List KeyedRating) : Option Rat := do
  let relevant := items.filter (fun i => i.domain == domain)
  if relevant.isEmpty then none else
    let values ← relevant.mapM fun item => do
      let x ← item.response
      if x < lo || x > hi then none else
        return if item.reversed then hi - x + lo else x
    return (values.sum : Rat) / values.length

/-- Six decision-quality assessments, each supplied on the same scale. -/
structure DecisionQuality where
  frame : Rat
  alternatives : Rat
  information : Rat
  values : Rat
  reasoning : Rat
  commitment : Rat

def weakestLink (d : DecisionQuality) : Rat :=
  min d.frame (min d.alternatives (min d.information (min d.values (min d.reasoning d.commitment))))

/-- A simple intention regression for the theory of planned behavior. Coefficients
and measurements are case inputs. Execution is a separate observable event. -/
def plannedIntention (attitude norm control wAttitude wNorm wControl intercept : Rat) :=
  intercept + wAttitude*attitude + wNorm*norm + wControl*control

def feasiblePlans {α : Type} (allowed : α → Bool) (plans : List α) := plans.filter allowed
def bestResponse {α : Type} (payoffAgainstOpponent : α → Rat) (actions : List α) : List α :=
  match (actions.map payoffAgainstOpponent).max? with
  | none => []
  | some u => actions.filter fun a => payoffAgainstOpponent a == u

end DecisionDSL.Basic
