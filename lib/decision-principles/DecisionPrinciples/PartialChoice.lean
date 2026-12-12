import Std

namespace DecisionDSL

/-- Keep the offered implementations of a decision compatible with every supplied
consideration. A known violation rules an implementation out. An unknown answer
leaves it possible. A survivor expresses compatibility, not positive support. -/
def compatibleOptions {α : Type} (menu : List α) (criteria : List (α → Option Bool)) : List α :=
  menu.filter fun a => criteria.all fun criterion => criterion a != some false

theorem mem_compatibleOptions {α : Type} (menu : List α) (criteria : List (α → Option Bool))
    (a : α) : a ∈ compatibleOptions menu criteria ↔
      a ∈ menu ∧ ∀ criterion ∈ criteria, criterion a ≠ some false := by
  simp [compatibleOptions]

end DecisionDSL
