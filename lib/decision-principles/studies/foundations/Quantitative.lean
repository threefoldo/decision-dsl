import DecisionPrinciples.V1

open DecisionDSL DecisionDSL.Basic DecisionDSL.Reconstruction

-- Ruggeri experiment 1, person 100, trial 1: 500 now versus 550 in one year.
-- The observed key S is used only when comparing candidate predictions.
namespace TimeChoice
def menu := ["S", "Q"]
#guard assess menu "S" (strictChoice "S" "Q" (compareOfLessAndEq (500 : Rat) 550)).toList == .conflicts
#guard assess menu "S" (strictChoice "S" "Q"
  (compareOfLessAndEq (exponential (9/10) 0 500) (exponential (9/10) 1 550))).toList == .singlesOut
#guard assess menu "S" (strictChoice "S" "Q"
  (compareOfLessAndEq (hyperbolic (1/9) 0 500) (hyperbolic (1/9) 1 550))).toList == .singlesOut
#guard assess menu "S" (strictChoice "S" "Q"
  (compareOfLessAndEq (presentBias (4/5) (9/10) 0 500) (presentBias (4/5) (9/10) 1 550))).toList == .singlesOut
end TimeChoice

-- Wilson experiment 1, person 7, game 6: long horizon, first free choice M.
-- Both rules see the same four forced rewards; the bonus of four is hypothetical.
namespace Bandit
def left : List Rat := [52]
def right : List Rat := [50,42,68]
#guard assess ["M","J"] "M" (do
  let m ← mean left
  let j ← mean right
  strictChoice "M" "J" (compareOfLessAndEq m j)).toList == .conflicts
#guard assess ["M","J"] "M" (do
  let m ← mean left
  let j ← mean right
  strictChoice "M" "J" (compareOfLessAndEq (directedExploration m (1/(left.length : Rat)) 4)
    (directedExploration j (1/(right.length : Rat)) 4))).toList == .singlesOut
#guard assess ["M","J"] "M" (do
  let m ← left.getLast?
  let j ← right.getLast?
  strictChoice "M" "J" (compareOfLessAndEq m j)).toList == .conflicts
end Bandit

-- Hilbig protected trial 63/1; ratings ordered by source validity, T then Q.
namespace ExpertRatings
def paired := [(false,true),(true,false),(true,false),(false,false)]
#guard assess ["T","Q"] "T" (strictChoice "T" "Q" (tally paired)).toList == .singlesOut
#guard assess ["T","Q"] "T" (strictChoice "T" "Q" (takeTheBest paired)).toList == .conflicts
end ExpertRatings
