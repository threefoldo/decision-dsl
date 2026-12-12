import DecisionPrinciples.ChoiceRules
import DecisionPrinciples.Foundations.Choice
import DecisionPrinciples.Foundations.People
import DecisionPrinciples.MoodRepair

namespace DecisionDSL.MeansEnd
open DecisionDSL.Basic DecisionDSL.MoodRepair

/-- Features attributed to a possible plan before the choice. Persons and named
items are supplied by the caller. An opportunity need not be realized. -/
inductive Feature where
  | usesPreferenceOf (person : String)
  | respondsToConcernOf (person : String)
  | opportunity (activity : Activity) (companion : Option String)
  | changesSetting
  | includesItem (item : String)
  deriving DecidableEq

inductive Goal where
  | offerFavorite (person : String)
  | expressCare (person : String)
  | connectWith (person : String)
  | changeOfScene
  | experience (benefit : Benefit)
  | enjoyItem (item : String)
  deriving DecidableEq

/-- Qualitative means–end hypotheses. A response tailored to the same person's
preference can express care; talking with a particular person can serve connection
with them. A false result means that these features supply no such pathway. -/
def canServe (features : List Feature) : Goal → Bool
  | .offerFavorite p => features.contains (.usesPreferenceOf p)
  | .expressCare p =>
      features.contains (.respondsToConcernOf p) && features.contains (.usesPreferenceOf p)
  | .connectWith p => features.any fun
      | .opportunity activity (some companion) =>
        companion == p && !(pathways [activity] (· == .socialConnection)).isEmpty
      | _ => false
  | .changeOfScene => features.contains .changesSetting
  | .experience benefit => features.any fun
      | .opportunity activity _ => !(pathways [activity] (· == benefit)).isEmpty
      | _ => false
  | .enjoyItem item => features.contains (.includesItem item)

structure Plan (α : Type) where
  action : α
  requires : List String := []
  features : List Feature := []

/-- Use available resources to restrict the menu, then apply each valued end as
an aspect in priority order. A goal that distinguishes no survivors leaves the
menu open. The output lists candidates under this policy, including ties. -/
def pursue {α : Type} (available : List String) (goals : List Goal) (menu : List (Plan α)) :
    List α :=
  let feasible := feasiblePlans (fun plan => plan.requires.all available.contains) menu
  let survivors := prioritizeAspects feasible (goals.map fun goal plan => canServe plan.features goal)
  survivors.map Plan.action

end DecisionDSL.MeansEnd
