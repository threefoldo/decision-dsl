import DecisionPrinciples.V1
open Lean DecisionDSL.Abduction

structure Request where
  situation : Situation
  recorded : String
  position : Option String
  deriving FromJson

def evaluate (r : Request) : Json :=
  let chains := generate r.situation
  let compareWith := audit (r.situation.menu.map (·.key)) chains
  Json.mkObj [("chains", toJson chains), ("directions", toJson (directions chains)),
    ("recorded", toJson (compareWith r.recorded)), ("position", toJson (r.position.map compareWith))]

-- An unrelated workplace decision. The rule also handles a shared route.
private def project (shared : Bool) (facts : List Fact) : Situation :=
  ⟨[⟨"sign now", if shared then [.meetStandard] else []⟩, ⟨"consult team", [.meetStandard]⟩], facts⟩
#guard directions (generate (project false [.jointApproval])) == ["consult team"]
#guard directions (generate (project true [.jointApproval])) == []
#guard directions (generate (project false [])) == []
#guard directions (generate ⟨[⟨"save", [.reserve]⟩, ⟨"spend", [.assistance]⟩],
  [.room,.scarcity,.failure,.need]⟩) == []
#guard directions (generate ⟨[⟨"ask", [.screenClaims,.lowerExposure]⟩, ⟨"proceed", []⟩],
  [.allocationQuery]⟩) == []

def main : IO Unit := do
  let input ← IO.getStdin
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    match (Json.parse line).bind (fun j => (fromJson? j).map evaluate) with
    | .error err => throw (IO.userError err)
    | .ok output => IO.println output.compress
