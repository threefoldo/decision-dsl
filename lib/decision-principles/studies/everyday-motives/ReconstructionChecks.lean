import DecisionPrinciples.V1
open DecisionDSL.Reconstruction DecisionDSL.MeansEnd

#guard assess ["a","b","c"] "a" ["a"] == .singlesOut
#guard assess ["a","b","c"] "a" ["a","b","a"] == .narrows
#guard assess ["a","b"] "a" ["b","a"] == .leavesOpen
#guard assess ["a","b"] "a" [] == .leavesOpen
#guard assess ["a"] "a" ["a"] == .leavesOpen
#guard assess ["a","b"] "a" ["b"] == .conflicts
#guard assess ["a","b"] "c" [] == .invalidMenu
#guard assess ["a","b"] "a" ["c"] == .invalidMenu

-- A forced choice can fit perfectly against the offered menu without the goal
-- contributing anything beyond feasibility. Missing evidence remains missing.
private def forced : List (Plan String) := [
  ⟨"outside", [], [.changesSetting]⟩, ⟨"home", ["key"], []⟩]
#guard (reconstruct [] forced [] "outside").all fun r =>
  r.fit == .singlesOut && !r.distinguishesFeasible && r.evidence.isEmpty
#guard (reconstruct [] forced [] "outside").length == 1
#guard (reconstruct [] forced [] "home").map (·.goal) ==
  (reconstruct [] forced [] "outside").map (·.goal)
