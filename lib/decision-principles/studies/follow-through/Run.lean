import DecisionPrinciples.V1
open Lean DecisionDSL DecisionDSL.FollowThrough

structure Social where
  plans : List SocialPlan
  clues : List RivalMotives.Clue
  deriving FromJson

/-- No responses enter this operation. -/
def predict (s : Social) : Except String Json := do
  let menu ← socialMenu s.plans
  unless valid menu do throw "Invalid social menu"
  let supported := RivalMotives.rivals.filter fun a => s.clues.any (RivalMotives.relevant · a)
  return Json.mkObj [("menu",toJson menu),("supported",toJson supported),
    ("available",toJson (s.plans.all (·.available == some true)))]

structure SequenceInput where
  menus : List Menu
  answers : List String
  comparable : Bool
  deriving FromJson

def evaluate (s : SequenceInput) : Except String Json := do
  let strict ← replay s.menus s.answers true
  let broad ← replay s.menus s.answers false
  let credited := if s.comparable then strict.finalRules else strict.initial
  return Json.mkObj [("strict",toJson strict),("includingTies",toJson broad),
    ("comparable",toJson s.comparable),("creditedRemaining",toJson credited)]

def main (args : List String) : IO Unit := do
  let input ← IO.getStdin
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    let run := fun (j : Json) => if args == ["--social"] then (fromJson? j).bind predict
                                else (fromJson? j).bind evaluate
    match (Json.parse line).bind run with
    | .error err => throw (IO.userError err)
    | .ok value => IO.println value.compress
