import DecisionPrinciples.V1
open DecisionDSL.Interaction

private def visit : Plan Nat := ⟨0, some .inPerson, some true, some 720, some true, some 480⟩
private def call : Plan Nat := ⟨1, some .liveRemote, some true, some 0, some false, some 0⟩
private def stay : Plan Nat := ⟨2, some .apart, some true, some 0, some false, some 0⟩
private def base : Situation Nat := ⟨some .onSite, none, [visit,call,stay], none⟩
private def keep (s : Situation Nat) (p : Priority) : List Nat :=
  ((compareOptions s).results.filter (·.priority == p)).flatMap (·.possible)

#guard keep base .contact == [0,1]
#guard keep base .presence == [0]
#guard keep base .sharedActivity == [0]
#guard keep {base with activity := some .live} .sharedActivity == [0,1]
#guard keep {base with activity := some .live, plans := [visit,{call with channel := some .message}]} .sharedActivity == [0]
#guard keep base .presenceFirst == [0]
#guard keep base .effortFirst == [1]
#guard keep base .distance == [1]
#guard keep base .ease == [1]
#guard keep {base with limitMinutes := some 719} .presence == [1]
#guard keep {base with limitMinutes := some 720} .presence == [0]
#guard keep {base with limitKm := some 479} .presence == [1]
#guard keep {base with limitKm := some 480} .presence == [0]
#guard keep {base with plans := [visit,{call with channel := some .inPerson}]} .presence == [0,1]
#guard keep {base with plans := [visit,{call with channel := none}]} .presence == [0,1]
#guard keep {base with plans := [visit,{call with available := none}]} .effortFirst == [0,1]
private def forced : Situation Nat := {base with plans := [{visit with available := some false},call]}
#guard state (compareOptions forced) == "forced"
#guard !(distinguishes (compareOptions forced) .distance)
#guard keep (assumeAccess forced) .presence == [1]
#guard state (compareOptions {base with plans := [{visit with available := some false}]}) == "unavailable"
#guard state (compareOptions {base with plans := [{visit with available := none}]}) == "possiblyEmpty"
#guard state (compareOptions {base with plans := [visit,{call with available := none}]}) == "possiblyForced"
#guard (compareOptions {base with plans := [visit,{call with available := none}]}).alwaysAvailable == [0]
#guard keep {base with plans := [call,visit]} .contact == [1,0]
#guard (profiles {call with channel := none} .onSite none none).all fun v =>
  v.all fun f => !f.joint || (f.presence && f.contact)
