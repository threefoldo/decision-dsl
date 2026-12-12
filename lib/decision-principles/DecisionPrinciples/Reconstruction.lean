import DecisionPrinciples.MeansEnd
import DecisionPrinciples.Foundations.Representation

namespace DecisionDSL.Reconstruction
open MeansEnd MoodRepair

/-- How much a forward prediction explains about an observed choice, relative
to the original menu. A bare match is compatible with several explanations. -/
inductive Fit where
  | singlesOut | narrows | leavesOpen | conflicts | invalidMenu
  deriving DecidableEq, Repr

def assess {α : Type} [DecidableEq α] (menu : List α) (observed : α) (predicted : List α) : Fit :=
  let offered := menu.eraseDups
  let allowed := predicted.eraseDups
  if !offered.contains observed || !allowed.all offered.contains then .invalidMenu
  else if allowed.isEmpty then .leavesOpen
  else if !allowed.contains observed then .conflicts
  else if allowed.length == offered.length then .leavesOpen
  else if allowed.length == 1 then .singlesOut
  else .narrows

/-- Candidate motives suggested by the supplied opportunities. Generate before
consulting the choice. Resource constraints and competing motives are tested
during forward replay. No frequency or psychological probability is implied. -/
def possibleGoals {α : Type} (menu : List (Plan α)) : List Goal :=
  let candidates := menu.flatMap fun plan => plan.features.flatMap fun f =>
    match f with
    | .usesPreferenceOf person => [.offerFavorite person, .expressCare person]
    | .respondsToConcernOf person => [.expressCare person]
    | .opportunity a companion =>
      (typicalBenefits a).map Goal.experience ++ companion.toList.map Goal.connectWith
    | .changesSetting => [.changeOfScene]
    | .includesItem item => [.enjoyItem item]
  candidates.eraseDups.filter fun g => menu.any fun p => canServe p.features g

structure Reading (α : Type) where
  goal : Goal
  evidence : List (Basic.Claim String)
  predicted : List α
  fit : Fit
  /-- Did applying the goal narrow the feasible menu at all? -/
  distinguishesFeasible : Bool

/-- For each generated single-goal hypothesis, carry forward the separately
supplied provenance and score its prediction against the observation. The same
goal with different feature assumptions can be compared by rerunning the menu.
Missing evidence remains empty. Fit never upgrades evidence to a reported reason. -/
def reconstruct {α : Type} [DecidableEq α] (available : List String) (menu : List (Plan α))
    (evidence : List (Goal × List (Basic.Claim String))) (observed : α) : List (Reading α) :=
  let feasible := pursue available [] menu
  (possibleGoals menu).map fun g =>
    let predicted := pursue available [g] menu
    ⟨g, (evidence.lookup g).getD [], predicted, assess (menu.map Plan.action) observed predicted,
      predicted.eraseDups.length < feasible.eraseDups.length⟩

end DecisionDSL.Reconstruction
