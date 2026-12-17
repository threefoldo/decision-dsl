import DecisionPrinciples.V1
open DecisionDSL.Sufficiency

/- Post-run check for the two-plan comparison. The identifiers G and K
   distinguish spending part of a budget from keeping it all. -/
def menu : List (Plan String) := [⟨"G",1,true⟩, ⟨"K",0,false⟩]

def baseline (benefit reserve : Bool) : Test :=
  ⟨2,some 2,some true,benefit,reserve⟩

def uncertain (benefit reserve doubt : Bool) : Test :=
  ⟨2,none,if doubt then none else some true,benefit,reserve⟩

/-- With no measured minimum, the uncertainty test can only keep the
original result or open the entire menu. This covers all eight inputs. -/
theorem unchangedOrOpen (benefit reserve doubt : Bool) :
    let revised := survivors menu (uncertain benefit reserve doubt)
    revised = survivors menu (baseline benefit reserve) ∨ revised = ["G","K"] := by
  cases benefit <;> cases reserve <;> cases doubt <;> decide

/- An independently known minimum can instead distinguish two options
that previously tied. Both goals matter and delivery is assumed here. -/
#guard survivors menu (baseline true true) == ["G","K"]
#guard survivors menu {uncertain true true false with minimum := some 1} == ["G"]
