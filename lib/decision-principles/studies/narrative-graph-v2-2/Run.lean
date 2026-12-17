import DecisionPrinciples.V2.ProgramAudit

/-! Strict JSON boundary. One request for the default mode, one request per
    line in batch mode. Errors retain their input position. -/
open Lean DecisionDSL.V2.Program

structure FitRequest where
  op : String
  library : Library
  windows : List Window
  deriving FromJson, ToJson

structure CheckRequest where
  op : String
  library : Library
  window : Window
  deriving FromJson, ToJson

structure RunRequest where
  op : String
  library : Library
  window : Window
  policy : Policy
  deriving FromJson, ToJson

/-- Derived FromJson decoders ignore fields they do not know. Compare each
    supplied field with the decoded request, allowing omitted defaults. -/
private def fields : Nat → Json → Json → Except String Unit
  | 0, _, _ => throw "input nesting limit"
  | n+1, .obj kv, expected => do
    for (key,value) in kv.toList do
      let .ok known := expected.getObjVal? key | throw s!"unexpected field {key}"
      fields n value known
  | n+1, .arr xs, .arr ys => do
    unless xs.size == ys.size do throw "array length changed"
    for x in xs, y in ys do fields n x y
  | _+1, x, y => do
    unless x == y do throw "value changed during decoding"

private def strict (α : Type) [FromJson α] [ToJson α] (j : Json) : Except String α := do
  let x ← fromJson? (α := α) j
  fields 24 j (toJson x)
  return x

private def handle (j : Json) : Except String Json := do
  let op ← j.getObjValAs? String "op"
  match op with
  | "validate" =>
    let r ← strict CheckRequest j
    validateLibrary r.library
    validateWindow r.library r.window
    return Json.mkObj [("id",toJson r.window.story.id)]
  | "fit" =>
    let r ← strict FitRequest j
    return toJson (← fit r.library r.windows)
  | "forward" | "assess" | "explain" =>
    let r ← strict RunRequest j
    if op == "forward" then return toJson (← forward r.library r.window r.policy)
    else if op == "explain" then return toJson (← explain r.library r.window r.policy)
    else return toJson (← assess r.library r.window r.policy)
  | _ => throw "expected validate, fit, forward, assess or explain"

private def process (raw : String) : IO Bool := do
  match Json.parse raw >>= handle with
  | .ok j =>
    IO.println (Json.mkObj [("ok", .bool true), ("result",j)]).compress
    return true
  | .error why =>
    IO.println (Json.mkObj [("ok", .bool false), ("error",.str why)]).compress
    return false

def main (args : List String) : IO UInt32 := do
  let input ← IO.getStdin
  if args.isEmpty then
    return if ← process (← input.readToEnd) then 0 else 2
  if args != ["--batch"] then
    IO.eprintln "usage: lake env lean --run studies/narrative-graph-v2-2/Run.lean [--batch]"
    return 2
  let mut failed := false
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    let ok ← process line
    if !ok then failed := true
  return if failed then 2 else 0
