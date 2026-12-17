import DecisionPrinciples.V1.Properties

/- Examples for the public API. Names are local data. The same compiled
   rules work across changed task parameters and a larger menu. -/
open DecisionDSL.Properties

namespace CheckProperties

def specification : Model := {
  facts := ["deadline"]
  flags := ["ready"]
  measures := ["time"]
  switches := ["fast"]
  limits := ["cap"]
  requirements := [
    {field := "ready", test := .present},
    {field := "time", test := .atMost, limit := "cap", gate := {all := ["deadline"]}}]
  rules := [
    {name := "short", group := "speed", gate := {all := ["@fast"]},
     criteria := [{field := "time", test := .lowest}]}]
  steps := [{name := "choose", op := .collect, inputs := ["speed"]}]
  outputs := ["choose"] }

def option (key : String) (time : Nat) (available : Option Bool) : Alternative :=
  { key, flags := [("ready",available)], measures := [("time",time)] }

def earlier : Observation := {fact := "deadline"}

def trial (fast : Bool) (cap : Nat) (menu : List Alternative)
    (timing : Phase := .earlier) : String × Names :=
  let p : Settings := ⟨[("fast",fast)],[("cap",cap)]⟩
  let s : Situation := ⟨[{earlier with phase := timing}], menu⟩
  match run specification p s with
  | .ok trace => match trace.outputs with
    | [x] => (x.result.state,x.result.kept)
    | _ => ("no output",[])
  | .error msg => (msg,[])

def menu := [option "l" 5 true,option "m" 6 true,option "n" 9 true]
#guard trial false 9 menu == ("noReason",["l","m","n"])
#guard trial false 6 menu == ("noReason",["l","m"])
#guard trial false 5 menu == ("required",["l"])
#guard trial false 4 menu == ("unavailable",[])
#guard trial true 9 menu == ("single",["l"])
#guard trial true 9 (option "p" 5 true :: menu) == ("tie",["p","l"])
#guard trial true 9 (option "p" 2 false :: menu) == ("single",["l"])
#guard trial true 9 (option "p" 2 none :: menu) == ("incomplete",["p","l","m","n"])
#guard trial false 4 (option "p" 2 none :: menu) == ("incomplete",["p"])
#guard trial true 4 menu .disclosure == trial true 9 menu
#guard trial true 4 menu .later == trial true 9 menu
#guard trial true 4 menu .hypothetical == trial true 9 menu

example (xs : List (Option Bool)) (bad : some false ∈ xs) :
    meets xs = some false := by
  simp [meets,bad]

example (xs : List (Option Bool)) (gap : none ∈ xs) :
    meets xs ≠ some true := by
  simp [meets,gap]

example (xs : List Observation) (fact : String) :
    prior (⟨fact,.disclosure⟩ :: ⟨fact,.later⟩ :: ⟨fact,.hypothetical⟩ :: xs) = prior xs := by
  simp [prior]

end CheckProperties
