import DecisionPrinciples.V2.SurveyReversal

open Lean DecisionDSL.V2.SurveyReversal

namespace DecisionDSL.V2.SurveyRunner

def handleVerifyKB (raw : String) : String :=
  match Json.parse raw with
  | .error err =>
    (Json.mkObj [("ok", toJson false), ("error", toJson s!"json parse error: {err}")]).compress
  | .ok j =>
    match fromJson? (α := List Node) j with
    | .error err =>
      (Json.mkObj [("ok", toJson false), ("error", toJson s!"schema error: {err}")]).compress
    | .ok kb =>
      match validateKB kb with
      | .error err =>
        (Json.mkObj [("ok", toJson false), ("error", toJson err)]).compress
      | .ok () =>
        if kbWellFormed kb then
          (Json.mkObj [
            ("ok", toJson true),
            ("kbFacts", toJson kb.length),
            ("circumstances", toJson (kbKnownCircumstances kb).length),
            ("wellFormed", toJson true)
          ]).compress
        else
          (Json.mkObj [("ok", toJson false), ("error", toJson "kbWellFormed returned false")]).compress

def handleVerifyDerivedRule (raw : String) : String :=
  match Json.parse raw with
  | .error err =>
    (Json.mkObj [("ok", toJson false), ("error", toJson s!"json parse error: {err}")]).compress
  | .ok j =>
    match fromJson? (α := Rule) j with
    | .error err =>
      (Json.mkObj [("ok", toJson false), ("error", toJson s!"schema error: {err}")]).compress
    | .ok cand =>
      if !ruleWellFormed cand then
        (Json.mkObj [
          ("ok", toJson false),
          ("error", toJson s!"candidate rule '{cand.id}' failed ruleWellFormed (arity/range-restriction/domain-purity/self-loop)")
        ]).compress
      else if coreRules.any (·.id == cand.id) then
        (Json.mkObj [
          ("ok", toJson false),
          ("error", toJson s!"candidate rule id '{cand.id}' collides with coreRules")
        ]).compress
      else
        match synthesizeWitness coreRules cand with
        | none =>
          (Json.mkObj [
            ("ok", toJson false),
            ("error", toJson s!"candidate rule '{cand.id}' could NOT be derived from coreRules in >= 2 steps")
          ]).compress
        | some witness =>
          let entry : DerivedRuleEntry := { rule := cand, witness := witness }
          (Json.mkObj [
            ("ok", toJson true),
            ("verified", toJson true),
            ("coreStepsCompressed", toJson witness.length),
            ("entry", toJson entry)
          ]).compress

def handleEval (line : String) : String :=
  match Json.parse line with
  | .error err =>
    (Json.mkObj [("ok", toJson false), ("error", toJson s!"json parse error: {err}")]).compress
  | .ok j =>
    match fromJson? (α := SurveyEvalRequest) j with
    | .error err =>
      (Json.mkObj [("ok", toJson false), ("error", toJson s!"schema error: {err}")]).compress
    | .ok req =>
      match runSurveyEval req with
      | .error err =>
        (Json.mkObj [("ok", toJson false), ("error", toJson err)]).compress
      | .ok resp =>
        (Json.mkObj [("ok", toJson true), ("result", toJson resp)]).compress

def runMain (args : List String) : IO UInt32 := do
  match args with
  | ["--core-rules"] =>
    IO.println (toJson coreRules).pretty
    return 0
  | ["--verify-kb"] =>
    let raw ← (← IO.getStdin).readToEnd
    IO.println (handleVerifyKB raw.trimAscii.toString)
    return 0
  | ["--verify-derived-rule"] =>
    let raw ← (← IO.getStdin).readToEnd
    IO.println (handleVerifyDerivedRule raw.trimAscii.toString)
    return 0
  | ["--eval"] =>
    let raw ← (← IO.getStdin).readToEnd
    IO.println (handleEval raw.trimAscii.toString)
    return 0
  | ["--batch"] =>
    let raw ← (← IO.getStdin).readToEnd
    for line in raw.splitOn "\n" do
      let trimmed := line.trimAscii.toString
      if !trimmed.isEmpty then
        IO.println (handleEval trimmed)
    return 0
  | _ =>
    IO.eprintln "Usage: survey-reversal-v1 [--core-rules|--verify-kb|--verify-derived-rule|--eval|--batch]"
    return 2

end DecisionDSL.V2.SurveyRunner

def main (args : List String) : IO UInt32 :=
  DecisionDSL.V2.SurveyRunner.runMain args
