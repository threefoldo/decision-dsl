import DecisionPrinciples.V1.Properties

/- Exhaust the finite three-option model. Each option has an independent
   permission flag and benefit flag. The expected sets below use only the
   raw flags. No evaluator outputs are inputs to another forecast.
   Run from lib/decision-principles with
   lake env lean --run studies/properties-v1/MenuCheck.lean -/
open DecisionDSL.Properties

namespace MenuCheck

def states : List (Option Bool) := [some true, some false, none]

def options (key : String) : List Alternative :=
  states.flatMap fun a => states.map fun b =>
    {key, flags := [("permitted",a),("benefit",b)]}

def menus := (options "x").flatMap fun x => (options "y").flatMap fun y =>
  (options "z").map fun z => [x,y,z]

def model : Model := {
  facts := ["aim"], flags := ["permitted","benefit"], measures := []
  switches := ["binding"], limits := []
  requirements := [{field := "permitted",test := .present,gate := {all := ["@binding"]}}]
  rules := [{name := "use",group := "preference",criteria := [{field := "benefit",test := .present}],
             gate := {all := ["aim"]}}]
  steps := [{name := "choice",op := .first,inputs := ["preference"]}]
  outputs := ["choice"] }

def outcome (menu : List Alternative) (on : Bool) (timing : Phase) : String × Names :=
  let settings : Settings := {switches := [("binding",on)]}
  match run model settings ⟨[⟨"aim",timing⟩],menu⟩ with
  | .error message => (message,[])
  | .ok t => match t.outputs with
    | [s] => (s.result.state,s.result.kept)
    | _ => ("missing output",[])

def check (menu : List Alternative) (on : Bool) (timing : Phase) : Bool :=
  let (state,kept) := outcome menu on timing
  let possible := menu.filter fun a => !on || (a.flags.lookup "permitted").join != some false
  let pending := on && possible.any fun a => (a.flags.lookup "permitted").join.isNone
  let keys := possible.map (·.key)
  let gap := possible.any fun a => (a.flags.lookup "benefit").join.isNone
  let benefits := (possible.filter fun a => (a.flags.lookup "benefit").join == some true).map (·.key)
  (outcome menu.reverse on timing == (state,kept.reverse)) &&
  (if keys.isEmpty then state == "unavailable" && kept.isEmpty
   else if pending then state == "incomplete" && kept == keys
   else if keys.length == 1 then state == "required" && kept == keys
   else if timing != .earlier || gap || benefits.isEmpty || benefits == keys then
     state == "noReason" && kept == keys
   else kept == benefits && state == (if benefits.length == 1 then "single" else "tie"))

#guard menus.length == 729

end MenuCheck

def main : IO Unit := do
  let phases := [Phase.earlier,.disclosure,.later,.hypothetical]
  for menu in MenuCheck.menus do
    for on in [true,false] do
      for timing in phases do
        unless MenuCheck.check menu on timing do
          throw (IO.userError s!"failed {repr menu} {on} {repr timing}")
  IO.println s!"Passed {MenuCheck.menus.length} menus × 2 settings × {phases.length} phases × 2 menu orders"
