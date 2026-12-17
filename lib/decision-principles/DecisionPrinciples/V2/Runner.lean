import DecisionPrinciples.V2.NarrativeGraph

open Lean DecisionDSL.V2.NarrativeGraph

namespace DecisionDSL.V2.Runner

def handleAccount (line : String) : String :=
  match Json.parse line >>= fromJson? (α := AccountRequest) >>= runAccount with
  | .error e => (Json.mkObj [("ok", toJson false), ("error", toJson e)]).compress
  | .ok result => (Json.mkObj [("ok", toJson true), ("result", toJson result)]).compress

/-- Evaluate one JSON request line and return a compact JSON envelope. -/
def handleLine (mode : String) (line : String) : String :=
  match Json.parse line with
  | .error err =>
    (Json.mkObj [("ok", toJson false), ("error", toJson s!"json parse error: {err}")]).compress
  | .ok j =>
    match fromJson? (α := EvalRequest) j with
    | .error err =>
      (Json.mkObj [("ok", toJson false), ("error", toJson s!"schema error: {err}")]).compress
    | .ok req =>
      if mode == "--validate" then
        match validateRequest req with
        | .error err =>
          (Json.mkObj [("ok", toJson false), ("error", toJson err)]).compress
        | .ok () =>
          (Json.mkObj [("ok", toJson true), ("id", toJson req.story.id),
                       ("dots", toJson req.story.dots.length)]).compress
      else if mode == "--interpret" then
        match runInterpret req with
        | .error err =>
          (Json.mkObj [("ok", toJson false), ("error", toJson err)]).compress
        | .ok resp =>
          (Json.mkObj [("ok", toJson true), ("result", toJson resp)]).compress
      else
        match runEval req with
        | .error err =>
          (Json.mkObj [("ok", toJson false), ("error", toJson err)]).compress
        | .ok resp =>
          (Json.mkObj [("ok", toJson true), ("result", toJson resp)]).compress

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
          (Json.mkObj [("ok", toJson true), ("kbFacts", toJson kb.length),
                       ("wellFormed", toJson true)]).compress
        else
          (Json.mkObj [("ok", toJson false), ("error", toJson "kbWellFormed returned false")]).compress

def handleVerifyRules (raw : String) : String :=
  match Json.parse raw with
  | .error err =>
    (Json.mkObj [("ok", toJson false), ("error", toJson s!"json parse error: {err}")]).compress
  | .ok j =>
    match fromJson? (α := List Rule) j with
    | .error err =>
      (Json.mkObj [("ok", toJson false), ("error", toJson s!"schema error: {err}")]).compress
    | .ok rules =>
      match validateRules rules with
      | .error err =>
        (Json.mkObj [("ok", toJson false), ("error", toJson err)]).compress
      | .ok () =>
        if rulesWellFormed rules then
          (Json.mkObj [("ok", toJson true), ("ruleCount", toJson rules.length),
                       ("wellFormed", toJson true)]).compress
        else
          (Json.mkObj [("ok", toJson false), ("error", toJson "rulesWellFormed returned false")]).compress

def runMain (args : List String) : IO UInt32 := do
  match args with
  | ["--rules"] =>
    IO.println (toJson universalRules).pretty
    return 0
  | ["--verify-kb"] =>
    let raw ← (← IO.getStdin).readToEnd
    IO.println (handleVerifyKB raw.trimAscii.toString)
    return 0
  | ["--verify-rules"] =>
    let raw ← (← IO.getStdin).readToEnd
    IO.println (handleVerifyRules raw.trimAscii.toString)
    return 0
  | ["--eval"] =>
    let raw ← (← IO.getStdin).readToEnd
    IO.println (handleLine "--eval" raw.trimAscii.toString)
    return 0
  | ["--validate"] =>
    let raw ← (← IO.getStdin).readToEnd
    IO.println (handleLine "--validate" raw.trimAscii.toString)
    return 0
  | ["--interpret"] =>
    let raw ← (← IO.getStdin).readToEnd
    IO.println (handleLine "--interpret" raw.trimAscii.toString)
    return 0
  | ["--account"] =>
    IO.println (handleAccount (← (← IO.getStdin).readToEnd))
    return 0
  | ["--batch"] | ["--interpret-batch"] | ["--account-batch"] =>
    let mode := if args == ["--batch"] then "--eval" else "--interpret"
    let input ← IO.getStdin
    repeat
      let line ← input.getLine
      if line.isEmpty then break
      let trimmed := line.trimAscii.toString
      if !trimmed.isEmpty then
        IO.println (if args == ["--account-batch"] then handleAccount trimmed else handleLine mode trimmed)
    return 0
  | _ =>
    IO.eprintln "Usage: narrative-graph-v2 [--rules|--verify-kb|--verify-rules|--validate|--eval|--batch|--interpret|--interpret-batch|--account|--account-batch]"
    return 2

end DecisionDSL.V2.Runner

def main (args : List String) : IO UInt32 :=
  DecisionDSL.V2.Runner.runMain args
