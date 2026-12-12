import Std

namespace DecisionDSL

/-- A stated requirement may be satisfied, violated, or unresolved for an option.
Choose only if exactly one distinct option satisfies it and every rival violates it. -/
def chooseByRequirement {α : Type} [DecidableEq α]
    (options : List α) (satisfies : α → Option Bool) : Option α :=
  match options.eraseDups.filter (fun a => satisfies a != some false) with
  | [a] => if satisfies a == some true then some a else none
  | _ => none

theorem chosen_satisfies {α : Type} [DecidableEq α] {options : List α}
    {satisfies : α → Option Bool} {chosen : α}
    (h : chooseByRequirement options satisfies = some chosen) :
    satisfies chosen = some true := by
  unfold chooseByRequirement at h
  split at h
  · split at h
    · cases h
      simpa using ‹(_ == some true) = true›
    · contradiction
  · contradiction

/-- A successful selection ruled out every distinct offered rival. -/
theorem rivals_violate {α : Type} [DecidableEq α] {options : List α}
    {satisfies : α → Option Bool} {chosen rival : α}
    (h : chooseByRequirement options satisfies = some chosen)
    (offered : rival ∈ options) (different : rival ≠ chosen) : satisfies rival = some false := by
  apply Classical.byContradiction
  intro remains
  have mem : rival ∈ options.eraseDups.filter (fun a => satisfies a != some false) := by
    simp [List.mem_filter, List.mem_eraseDups, offered, remains]
  unfold chooseByRequirement at h
  split at h
  · rename_i only eq
    split at h
    · cases h
      rw [eq] at mem
      exact different (by simpa using mem)
    · contradiction
  · contradiction

/-- An option may perform the act in a particular setting or leave it for later. -/
inductive Timing (Setting : Type) where
  | act (setting : Setting)
  | defer

/-- Deferral preserves a prerequisite. Acting now requires checking it in the
present setting. This rule says nothing about whether a later act happens. -/
def preservesPrerequisite {Setting : Type} (met : Setting → Option Bool) :
    Timing Setting → Option Bool
  | .act setting => met setting
  | .defer => some true

end DecisionDSL
