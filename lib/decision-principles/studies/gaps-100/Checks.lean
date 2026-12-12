import DecisionPrinciples.V1
open DecisionDSL.Reconstruction DecisionDSL.Reconstruction.Explanation
open DecisionDSL.Reconstruction.Gaps

private def drive : OptionModel Nat := ⟨1,some [.contact],true⟩
private def call : OptionModel Nat := ⟨2,some [.contact],true⟩
private def skip : OptionModel Nat := ⟨3,some [.wait],true⟩
private def options := [drive,call,skip]
private def e : Evidence := ⟨"test","visit after a long separation",[.separation],[]⟩
private def proposed : Probe Nat := ⟨"presence",[(1,some true),(2,some false),(3,some false)]⟩
private def state (xs : List (OptionModel Nat)) (ps : List (Probe Nat) := []) :=
  (discover xs e ps).map (·.state)

#guard state [] == [.invalid]
#guard state [drive,drive] == [.invalid]
#guard state options [proposed,proposed] == [.invalid]
#guard state options [⟨"bad",[(99,none)]⟩] == [.invalid]
#guard state options [⟨"bad",[(1,some true),(1,some false)]⟩] == [.invalid]
#guard state [{drive with routes := none},call] == [.incomplete]
#guard state [drive,{call with feasible := false}] == [.forced]
#guard state [drive,skip] == [.unique]
#guard state [skip,{skip with action := 4}] == [.noRoute]
#guard state options == [.tied]
#guard (discover options {e with account := ""} [proposed]).map (·.state) == [.noObjective]
#guard (discover options e [proposed]).all fun s =>
  s.before == [1,2] && s.tests.contains ⟨.proposed "presence",[1],[2]⟩
#guard (discover options e [⟨"presence",[(1,some true)]⟩]).all fun s =>
  s.tests.contains ⟨.proposed "presence",[1,2],[1,2]⟩
#guard (discover options e [⟨"presence",[]⟩]).all fun s =>
  s.tests.contains ⟨.proposed "presence",[1,2],[1,2]⟩
#guard (discover [drive,call] e []).all fun s =>
  s.tests.all (fun t => t.favor == s.before && t.avoid == s.before)
#guard Gaps.check [1,2] [1] 1 == .separates
#guard Gaps.check [1,2] [1] 2 == .contradicts
#guard Gaps.check [1,2] [1] 3 == .outsideBaseline
#guard Gaps.check [1,2] [1,2] 2 == .uninformative
#guard Gaps.check [1,2,3] [1,2] 1 == .narrows

-- The shared exercise/sight example is a synthetic control. No recorded
-- label enters either discovery or the missing-route check.
private def coast : OptionModel Nat := ⟨1,some [.timedAccess,.sensory],true⟩
private def hill : OptionModel Nat := ⟨2,some [.timedAccess],true⟩
private def sights : Evidence := ⟨"control","see event",[],[.access]⟩
private def comparison := discover [coast,hill] sights []
#guard comparison.any fun s => s.tests.any fun t =>
  t.criterion == .pathway .pleasure .pursueInterest &&
  challenges [coast,hill] s t == [⟨2,.sensory,[1,2]⟩]
#guard (discover [coast,hill] sights [proposed]).all (fun s => s.state == .invalid)
#guard (discover options e [proposed]).all fun s => s.tests.all fun t =>
  (challenges options s t).isEmpty
