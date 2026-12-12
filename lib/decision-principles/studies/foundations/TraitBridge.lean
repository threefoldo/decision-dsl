import DecisionPrinciples.V1

open DecisionDSL
-- The trait-to-sharing link is an exploratory study assumption. Strict comparison
-- is reusable; this behavioral association performed poorly and is not a library rule.
#guard strictChoice "give" "keep" (compareOfLessAndEq (4 : Rat) 4) == none

def main : IO Unit := do
  for ticks in [2:15] do
    let agreeableness := (ticks : Rat) / 2
    let pick := strictChoice "give" "keep" (compareOfLessAndEq agreeableness 4)
    IO.println s!"{ticks} {pick.getD "tie"}"

-- Same measured score, opposite actions (first proposals in CaSiNo 163 and
-- 274). A numerical fit in one case gives no evidence of an individual motive.
open DecisionDSL.Reconstruction in
#guard assess ["give","keep"] "give"
  (strictChoice "give" "keep" (compareOfLessAndEq (6 : Rat) 4)).toList == .singlesOut
open DecisionDSL.Reconstruction in
#guard assess ["give","keep"] "keep"
  (strictChoice "give" "keep" (compareOfLessAndEq (6 : Rat) 4)).toList == .conflicts
