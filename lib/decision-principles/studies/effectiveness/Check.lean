import DecisionPrinciples.V1
open DecisionDSL DecisionDSL.Effectiveness

private def basic : Problem :=
  ⟨[⟨"a",some true⟩,⟨"b",some false⟩],⟨[],none,none⟩,[.progress],[]⟩

private def inputs (x y : Basis) : List Reading :=
  [(⟨"a",.progress⟩,x),(⟨"b",.progress⟩,y)]

#guard (audit basic (inputs .expectsYes .expectsNo) false).robust == ["a"]
#guard (audit basic (inputs .expectsYes .unknown) false).robust == []
#guard (audit basic (inputs .expectsYes .expectsYes) true).robust == []
#guard (audit basic (inputs .expectsNo .expectsNo) true).possible == ["a","b"]
#guard (audit basic (inputs .otherYes .laterNo) true).worlds.length == 4
#guard (audit basic (inputs .planYes .expectsNo) true).robust == ["a"]
#guard (audit basic (inputs .planYes .expectsNo) false).possible == ["a","b"]
#guard (audit basic (inputs .expectsYes .laterNo) true).missing ==
  [("a", [[(⟨"b",.progress⟩,false)]]),("b",[])]
#guard (audit basic (inputs .unknown .unknown) true).missing ==
  [("a",[[(⟨"a",.progress⟩,true),(⟨"b",.progress⟩,false)]]),
   ("b",[[(⟨"a",.progress⟩,false),(⟨"b",.progress⟩,true)]])]
#guard (audit basic [] true).possible == []
#guard (audit basic [(⟨"a",.progress⟩,.expectsYes),(⟨"a",.progress⟩,.expectsNo)] true).possible == []

private def ranked : Problem := {basic with goals := [.progress,.connection], claims := [⟨.actorComparison,"progress","connection"⟩]}
private def other : List Reading :=
  [(⟨"a",.connection⟩,.expectsNo),(⟨"b",.connection⟩,.expectsYes)]
#guard (audit ranked (inputs .expectsYes .expectsNo ++ other) true).robust == ["a"]
#guard (audit ranked (inputs .expectsYes .expectsYes ++ other) true).robust == ["b"]
#guard (audit ranked (inputs .expectsYes .unknown ++ other) true).robust == []
#guard (audit {ranked with claims := ranked.claims ++ [⟨.actorComparison,"connection","progress"⟩]}
  (inputs .expectsYes .expectsNo ++ other) true).possible == []
