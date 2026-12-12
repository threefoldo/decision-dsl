import DecisionPrinciples.Foundations

open DecisionDSL.Basic DecisionDSL.Theory

#guard best id [3,2,3] == [3,3]
#guard satisfice id 2 [1,2,3] == some 2
#guard dominates [(1,0),(2,2)] && !dominates [(1,1)]
#guard takeTheBest [(true,false),(false,true),(false,true)] == .gt
#guard tally [(true,false),(false,true),(false,true)] == .lt
#guard eliminateByAspect (· > 4) [1,2] == [1,2]
#guard worstRegret [(3,1),(8,7)] == some 2
#guard expectedUtility id [(3,1/2)] == none
#guard cumulativeProspect 10 id id id [(5,1/4),(15,3/4)] == some (5/2)
-- Equal outcomes and input permutation preserve the result. Ranking is sign-specific.
#guard cumulativeProspect 0 id (fun p => p^2) (fun p => p^2)
  [(4,1/4),(-2,1/4),(2,1/4),(-4,1/4)] == some 0
#guard cumulativeProspect 0 id (fun p => p^2) id [(1,1/2),(3,1/2)] == some (3/2)
#guard cumulativeProspect 0 id id (fun p => p^2) [(-1,1/2),(-3,1/2)] == some (-3/2)
#guard residualExpectation .equalMass id [(2,some 1)] == expectedUtility id [(2,1)]
#guard residualExpectation .leastFavorable id [] == none
#guard residualExpectation .equalMass id [(1,some 2),(4,none)] == none
#guard residualExpectation .leastFavorable id [(1,some (-1)),(4,none)] == none
#guard residualExpectation .leastFavorable id [(8,some (1/2)),(-2,none),(4,none)] == some 3
#guard residualExpectation .equalMass id [(8,some (1/2)),(-2,none),(4,none)] == some (9/2)
#guard mentalAccounts (lossValue 0 2) [[10],[-10]] == -10
#guard exponential (9/10) 1 100 == 90 && hyperbolic (1/9) 1 100 == 90
#guard presentBias (4/5) (9/10) 0 100 == 100
#guard (bayes (1/2) (3/4) (1/4)) == some (3/4)
#guard bayes 0 0 0 == none
#guard countermodel (fun n : Nat => n ≤ 2) (· == 1) [1,2,3] == some 2
#guard qUpdate (1/2) (1/2) 2 1 6 == 3
#guard directedExploration 3 2 4 == 11
#guard inequityUtility 1 (1/2) 6 2 == 4
#guard titForTat none && !titForTat (some false)
#guard bargainingProduct 3 4 1 1 == some 6
#guard traitMean .agreeableness 1 5 [⟨.agreeableness,true,some 1⟩,⟨.agreeableness,false,some 3⟩] == some 4
#guard traitMean .agreeableness 1 5 [⟨.agreeableness,true,none⟩] == none
#guard poolOpinions [(1/4,0),(3/4,4)] == some 3
#guard relativeStrength (fun n : Nat => (n : Rat)) 2 [1,2,2] == some (2/3)
#guard sampledWins 2 [1,2,3] == some (1/3)
#guard triangularMembership 0 4 8 2 == some (1/2)
#guard catalog.map Theory.number == List.range' 1 83
#guard (catalog.filter (·.status == .graph)).length == 76
#guard (catalog.map fun t => t.claims.length).sum == 2348
#guard directReasons entry8 ["Opportunity"] "Behaviour" == [⟨"Opportunity", .influences, "Behaviour"⟩]
#guard directReasons entry8 ["Intention"] "Behaviour" == []
