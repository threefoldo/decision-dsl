import DecisionPrinciples.V1

open DecisionDSL DecisionDSL.Reconstruction DecisionDSL.Reconstruction.Explanation
open DecisionDSL.Reconstruction.Motives

private def savings : OptionModel String := ⟨"reserve", some [.reserve], true⟩
private def spend : OptionModel String := ⟨"spend", some [.indulge], true⟩
private def reward : Pressure String := ⟨"enjoy now",fun a => some (a == "spend")⟩
private def money : Evidence := ⟨"A","wanted a treat",[],[.reward]⟩
private def limited : Clue := ⟨"A","low income",.additional,.limitedFunds⟩

#guard (replay [spend,savings] money limited reward) ==
  [(.financialResilience, ⟨["reserve"], ["reserve"], ["spend"]⟩)]
#guard replay [spend,savings] money {limited with basis := .later} reward == []
#guard replay [spend,savings] money {limited with source := "B"} reward == []
#guard replay [spend,savings] money {limited with detail := "   "} reward == []
#guard replay [spend,savings] money {limited with basis := .assumed} reward == []
#guard support money limited ⟨.indulge,.reward,.regulateMood⟩ == .conjectured
#guard support money {limited with signal := .strain} ⟨.indulge,.reward,.regulateMood⟩ == .additionalClue
#guard support money {limited with signal := .strain,basis := .shared}
  ⟨.indulge,.reward,.regulateMood⟩ == .sharedClue
#guard support money {limited with signal := .strain} ⟨.reserve,.reward,.regulateMood⟩ == .conjectured
#guard support {money with stated := []} {limited with signal := .strain}
  ⟨.indulge,.reward,.regulateMood⟩ == .conjectured

#guard (comparePriorities [spend,{savings with feasible := false}] .financialResilience reward).motiveOnly
  == ["spend"]
#guard (comparePriorities [spend,{savings with routes := none}] .financialResilience reward).motiveOnly
  == ["spend","reserve"]
#guard (comparePriorities [spend,spend] .regulateMood reward).motiveOnly == []

-- A narrow purpose distinguishes tailored gifts. A wish to maintain a bond
-- admits a helping activity as well, through a different intermediate end.
private def gift : OptionModel Nat := ⟨1,some [.tailoredOffer],true⟩
private def help : OptionModel Nat := ⟨2,some [.assistance],true⟩
#guard predict [gift,help] .tailoring == [1]
#guard (comparePriorities [gift,help] .sustainBond ⟨"unspecified",fun _ => none⟩).motiveOnly == [1,2]

-- Exhaustive reference evaluator for two binary priorities and three actions.
-- Enumerate every completion independently of the optimistic algorithm.
private def rows {α} (vs : List α) : List (List α) :=
  vs.flatMap fun x => vs.flatMap fun y => vs.map fun z => [x,y,z]

private def fill : List (Option Bool) → List (List Bool)
  | [] => [[]]
  | v::vs =>
    (match v with | none => [true,false] | some b => [b]).flatMap fun b =>
      (fill vs).map (b :: ·)

private def check : Bool := Id.run do
  let ids := [0,1,2]
  let menu : List (OptionModel Nat) := ids.map fun n => ⟨n,some [],true⟩
  let allRows := rows [none, some true, some false]
  for x in allRows do
    for y in allRows do
      let exact := (fill x).flatMap fun xs => (fill y).flatMap fun ys =>
        prioritizeAspects ids [fun n => xs[n]!,fun n => ys[n]!]
      let possible := possibleWinners menu [fun p => x[p.action]!,fun p => y[p.action]!]
      unless possible == ids.filter exact.contains do return false
  return true

#guard check

-- Invalid observations and repeated action ids cannot earn a supported path.
private def badMood := {limited with signal := Signal.strain}
#guard (Motives.reconstruct [spend,spend] money badMood reward "spend").all
  (fun r => r.fit == .invalidMenu && r.supported.isEmpty)
#guard (Motives.reconstruct [spend,savings] money badMood reward "missing").all
  (fun r => r.fit == .invalidMenu && r.supported.isEmpty)
#guard (Motives.reconstruct [spend,savings] money badMood reward "spend").map (·.predictions) ==
  (Motives.reconstruct [spend,savings] money badMood reward "reserve").map (·.predictions)
#guard throughEnds [gift,help] ⟨"B","favorite",[.recipientTaste],[]⟩ .sustainBond
    ⟨"none",fun _ => none⟩ |>.any (fun (g,r) => g == .tailoring && r.motiveOnly == [1])
