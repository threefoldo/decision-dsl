import DecisionPrinciples.V1
open DecisionDSL DecisionDSL.RivalMotives

private def x : Plan := ⟨"x",true,true,false,true,false,some .message,false,none⟩
private def y : Plan := ⟨"y",true,false,true,false,true,some .inPerson,true,none⟩
private def visitor := {y with key := "v", focal := some false}
private def cs : List Clue := [⟨.privateSpace,.reported⟩,⟨.arrangement,.context⟩]
#guard (analyze [x,y] cs).toOption.any fun r =>
  r.evidence.state == "conflict" && r.contextOnly.kept == ["y"]
#guard (predictAim [x,y] [] .contact).kept == ["x","y"]
#guard (predictAim [x,visitor] [] .solitude).kept == ["x"]
#guard (predictAim [x,visitor] [] .avoidPerson).kept == ["x","v"]
#guard (predictAim [visitor,y] [] .avoidPerson).kept == ["v"]
#guard (predictAim [x,y] [] .obligation).kept == ["y"]
#guard (analyze [x,{y with available := none}] [⟨.fatigue,.context⟩]).toOption.any fun r =>
  r.evidence.state == "accessUnknown" && r.ifAvailable.kept == ["x"]
#guard (analyze [x,{y with available := false}] cs).toOption.any fun r =>
  r.ifAvailable.state == "blocked"
#guard (analyze [x,x] []).toOption.isNone
#guard (analyze [x,{y with alone := true}] []).toOption.isNone
#guard (analyze [x,y] [⟨.fatigue,.other⟩,⟨.conflict,.later⟩]).toOption.any fun r =>
  r.evidence.state == "noContrast"
#guard missingFeatures (predictAim [{x with pause := none},y] [] .recovery) == [("x",[("x",true)])]
