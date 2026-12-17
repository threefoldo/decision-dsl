import DecisionPrinciples.V1
open Lean DecisionDSL DecisionDSL.Standards

structure Request where
  situation : Abduction.Situation
  plans : List Plan
  evidence : Evidence
  recorded : String
  position : Option String
  deriving FromJson

/-- Generate the new paths before either comparison sees a label. -/
def evaluate (r : Request) : Json :=
  let baseline := Abduction.directions (Abduction.generate r.situation)
  let clues := supplement r.situation.facts r.evidence
  let rows := tests r.plans clues
  let added := directions rows
  let without := if rows.isEmpty then [] else clues.signals.map fun signal =>
    let rest := {clues with signals := clues.signals.erase signal}
    (signal, directions (tests r.plans rest))
  let combined := (baseline ++ added).eraseDups
  let grade := score (r.plans.map (·.key)) combined
  Json.mkObj [("baseline",toJson baseline),("signals",toJson clues.signals),("tests",toJson rows),
              ("without",toJson without),("additional",toJson added),("combined",toJson combined),
              ("recorded",toJson (grade r.recorded)),("position",toJson (r.position.map grade))]

-- The same conditions applied to a team deciding whether to take a shift.
private def team : List Plan := [⟨"volunteer",some true⟩,⟨"pass",some false⟩]
private def checkTeam (signals : List Signal) := directions (tests team ⟨signals,none,none⟩)

#guard checkTeam [.priorAct] == ["volunteer","pass"]
#guard checkTeam [.priorAct,.routine] == ["volunteer"]
#guard checkTeam [.priorAct,.enough] == ["pass"]
#guard checkTeam [.spareRequired,.affordable] == []
#guard checkTeam [.conditionalPractice,.affordable] == ["volunteer"]
#guard checkTeam [.advice] == []
#guard checkTeam [.adviceAsked] == []
#guard checkTeam [.advice,.adviceAsked] == ["volunteer"]
#guard checkTeam [.adviceAsked,.adviceAgainst] == ["pass"]
#guard checkTeam [.adviceAsked,.adviceAgainst,.advice] == []
#guard checkTeam [.peerAsked,.peerDeclines] == ["pass"]
#guard checkTeam [.peerActs] == []
#guard checkTeam [.peerActs,.peerAsked] == ["volunteer"]
#guard checkTeam [.sharingQuery,.othersParticipate] == []
#guard checkTeam [.sharedBurden] == []
#guard checkTeam [.sharedBurden,.othersParticipate] == ["volunteer"]
#guard checkTeam [.sharedBurden,.othersDecline] == ["pass"]
#guard checkTeam [.sharedBurden,.othersDecline,.othersParticipate] == []
#guard checkTeam [.lowCost] == []
#guard checkTeam [.lowCost,.valuedBenefit,.ineffective] == []
#guard comparePlans [⟨"same",some true⟩,⟨"same",some false⟩] (some true) == []
#guard checkTeam [.lowCost,.valuedBenefit] == ["volunteer"]
#guard checkTeam [.favorableReport] == []
#guard checkTeam [.checkRequired,.verified] == []
#guard checkTeam [.checkRequired,.unverified] == ["pass"]
#guard checkTeam [.checkRequired,.verified,.unverified] == []
#guard checkTeam [.routine,.checkRequired,.unverified] == ["volunteer","pass"]
#guard comparePlans [⟨"volunteer",some true⟩,⟨"pass",none⟩] (some true) == ["volunteer","pass"]
#guard (tests team ⟨[],some 90,some 90⟩).map (·.kept) == [["pass"]]
#guard (tests team ⟨[],some 91,some 90⟩).map (·.kept) == [["volunteer","pass"]]
#guard directions (tests team ⟨[],some 86,some 90⟩) == []

def main : IO Unit := do
  let input ← IO.getStdin
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    match (Json.parse line).bind (fun j => (fromJson? j).map evaluate) with
    | .error err => throw (IO.userError err)
    | .ok output => IO.println output.compress
