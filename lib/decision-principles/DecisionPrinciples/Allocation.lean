import DecisionPrinciples.Requirement
namespace DecisionDSL

inductive Party where | first | second deriving DecidableEq, Repr
inductive Priority where | high | medium | low deriving DecidableEq, Repr

/-- Amounts of one divisible-in-units resource assigned to two parties. -/
structure Division where
  first : Nat
  second : Nat
  deriving DecidableEq, Repr

/-- In an exchange based on complementary priorities, reserve the units of
a high/low issue for the party that values it highly. Other rankings abstain. -/
def allocateByPriority (stock : Nat) : Option Priority → Option Priority → Option Division
  | some .high, some .low => some ⟨stock, 0⟩
  | some .low, some .high => some ⟨0, stock⟩
  | _, _ => none

/-- If equal sharing governs this issue, divide whole units as evenly as possible.
An odd stock leaves two alternatives, without a preference from list order. -/
def evenDivisions (stock : Nat) : List Division :=
  let small := stock / 2
  let large := stock - small
  if small == large then [⟨small, large⟩] else [⟨small, large⟩, ⟨large, small⟩]

/-- If the actor is returning a concession, assign the advantage on this
otherwise open issue to the earlier giver. A known giver and a unique
qualifying alternative are required. -/
def returnConcession (earlierGiver : Option Party) (choices : List Division) : Option Division :=
  earlierGiver.bind fun giver =>
    chooseByRequirement choices fun d => some (match giver with
      | .first => decide (d.first > d.second)
      | .second => decide (d.second > d.first))

theorem evenDivisions_conserve {stock : Nat} {d : Division} (h : d ∈ evenDivisions stock) :
    d.first + d.second = stock := by
  dsimp only [evenDivisions] at h
  split at h <;> simp at h
  · subst d; dsimp; omega
  · rcases h with rfl | rfl <;> dsimp <;> omega

theorem evenDivisions_balanced {stock : Nat} {d : Division} (h : d ∈ evenDivisions stock) :
    d.first ≤ d.second + 1 ∧ d.second ≤ d.first + 1 := by
  dsimp only [evenDivisions] at h
  split at h <;> simp at h
  · subst d; dsimp; omega
  · rcases h with rfl | rfl <;> dsimp <;> omega

#guard allocateByPriority 3 (some .high) (some .high) == none
#guard allocateByPriority 3 none (some .low) == none
#guard evenDivisions 4 == [⟨2, 2⟩]
#guard returnConcession none (evenDivisions 3) == none
#guard returnConcession (some .first) (evenDivisions 3) == some ⟨2,1⟩
#guard returnConcession (some .second) (evenDivisions 3) == some ⟨1,2⟩
#guard returnConcession (some .first) (evenDivisions 4) == none

end DecisionDSL
