import DecisionPrinciples.V1

open DecisionDSL.Basic

namespace Peterson103

inductive Gamble where
  | P | C
  deriving DecidableEq, Repr

def outcomes : Gamble → List (Rat × Option Rat)
  | .P => [(39, some (1/10)), (13, some (9/10))]
  | .C => [(4, none), (31, none)]

def offerEvidence : Claim String :=
  ⟨"P gives 39 with probability 0.1, otherwise 13. C offers 4 or 31 with unspecified chances.",
   .observation, "Psych-101 Peterson exp1, participant 103, gamble block 2, first response"⟩

def equalMassExplanation : Comparison Gamble :=
  { principle := "Expected points with equal mass on unspecified outcomes"
    premises := [offerEvidence,
      ⟨"The chooser ranks by expected points and treats the two unspecified chances equally.",
       .hypothesis, "Analyst's decision model"⟩]
    score := fun g => residualExpectation .equalMass id (outcomes g)
    left := .P
    right := .C }

example : equalMassExplanation.conclusion = some .C :=
  Comparison.choosesRight equalMassExplanation (78/5) (35/2) (by decide +kernel) (by decide +kernel) (by decide +kernel)

def cautiousExplanation : Comparison Gamble :=
  { equalMassExplanation with
    principle := "Expected points under the least favorable feasible distribution"
    premises := [offerEvidence,
      ⟨"The chooser ranks gambles by their lowest possible expected points.",
       .hypothesis, "Rival decision model"⟩]
    score := fun g => residualExpectation .leastFavorable id (outcomes g) }

example : cautiousExplanation.conclusion = some .P := by decide +kernel

end Peterson103

open DecisionDSL.Reconstruction Peterson103 in
#guard assess [.P, .C] .C equalMassExplanation.conclusion.toList == .singlesOut

open DecisionDSL.Reconstruction Peterson103 in
#guard assess [.P, .C] .C cautiousExplanation.conclusion.toList == .conflicts
