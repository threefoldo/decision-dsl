import DecisionPrinciples.Requirement
import DecisionPrinciples.Foundations.Choice

namespace DecisionDSL

/-- Apply each soft preference to the surviving plans. An aspect with no matches
cannot eliminate the menu. Equal candidates survive in their original order. -/
def prioritizeAspects {α : Type} (menu : List α) (aspects : List (α → Bool)) : List α :=
  aspects.foldl (fun choices aspect => Basic.eliminateByAspect aspect choices) menu

/-- Choose between two mutually exclusive responses to an assessed proposition.
Unknown evidence leaves the response open. -/
def chooseOnCondition {α : Type} [DecidableEq α] (ifTrue ifFalse : α)
    (evidence : Option Bool) : Option α :=
  chooseByRequirement [ifTrue, ifFalse] fun a =>
    evidence.map fun b => if a == ifTrue then b else !b

/-- When two scored alternatives are comparable, select the strictly preferred
one. Equal rankings cannot justify selecting either alternative over the other. -/
def strictChoice {α : Type} (left right : α) : Ordering → Option α
  | .gt => some left
  | .lt => some right
  | .eq => none

/-- Select the sole action preserving a prerequisite, given how to interpret
each offered option as acting now or deferring. -/
def choosePreserving {α σ : Type} [DecidableEq α] (options : List α)
    (timing : α → Timing σ) (met : σ → Option Bool) :=
  chooseByRequirement options fun a => preservesPrerequisite met (timing a)

end DecisionDSL
