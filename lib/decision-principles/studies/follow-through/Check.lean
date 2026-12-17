import DecisionPrinciples.V1
open DecisionDSL.FollowThrough

private def first : Menu := ⟨["x","y"],[⟨"p",["x"]⟩,⟨"q",["x"]⟩,⟨"r",["x","y"]⟩]⟩
private def splitMenu : Menu := ⟨["x","y"],[⟨"p",["x"]⟩,⟨"q",["y"]⟩,⟨"r",["x","y"]⟩]⟩
#guard nominate first "x" true == ["p","q"]
#guard nominate first "x" false == ["p","q","r"]
#guard (update ["p","q"] splitMenu "y").separates
#guard !(update ["p","r"] splitMenu "x").separates
#guard (update ["p","r"] splitMenu "y").remaining == ["r"]
#guard (replay [first,splitMenu,splitMenu,first] ["x","x","y","x"] true).toOption.any fun r =>
  r.finalRules == [] && r.steps.map (·.remaining) == [["p"],[],[]]
#guard (replay [first,splitMenu] ["x","z"] true).toOption.isNone
#guard (replay [first,splitMenu] ["x"] true).toOption.isNone
#guard (replay [first,{splitMenu with predictions := []}] ["x","x"] true).toOption.isNone
