import DecisionPrinciples.V1
open DecisionDSL.Sufficiency

private def half : Plan Nat := ⟨1,1,true⟩
private def save : Plan Nat := ⟨2,0,false⟩
private def all : Plan Nat := ⟨3,2,true⟩
private def t : Test := ⟨2,some 1,some true,true,true⟩
#guard survivors [half,save,all] t == [1]
#guard survivors [half,save] {t with minimum := some 2} == [1,2]
#guard survivors [half,save] {t with minimum := none} == [1,2]
#guard survivors [half,save] {t with effective := none} == [1,2]
#guard survivors [half,save] {t with minimum := some 2, effective := some false} == [2]
#guard survivors [half,save] {t with seekBenefit := false, minimum := none} == [1,2]
#guard survivors [half,save] {t with protectReserve := false} == [1]
#guard survivors [half,save] {t with budget := 0} == [2]
#guard survivors [half,all] {t with budget := 0} == []
#guard survivors [all,save,half] t == [1]
#guard survivors [half,save,all] {t with minimum := none} == [1,2,3]
#guard enough 200 199 1 && !(enough 200 200 1)
#guard enough 60 35 25 && !(enough 60 36 25)
