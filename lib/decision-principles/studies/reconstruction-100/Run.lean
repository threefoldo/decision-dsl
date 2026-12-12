import DecisionPrinciples.V1
open Lean DecisionDSL.Reconstruction DecisionDSL.Reconstruction.Explanation

private def keys {α} [FromJson α] (s : String) : Except String (List α) :=
  if s == "-" then pure [] else (s.splitOn ",").mapM (fun k => fromJson? (Json.str k))

private def fitName : Fit → String
  | .singlesOut => "single"
  | .narrows => "narrow"
  | .leavesOpen => "open"
  | .invalidMenu => "invalid"
  | .conflicts => "contrary"

private def runRow (challenges : List (String × String × String)) (line : String) : Except String Json := do
  let [id, choice, contrast, audit, cues, stated, routes, other, question] := line.splitOn "|"
    | throw "expected nine columns"
  let e : Evidence := ⟨id, audit, ← keys cues, ← keys stated⟩
  let a : OptionModel String := ⟨choice, some (← keys routes), true⟩
  let b : OptionModel String := ⟨contrast, ← if other == "?" then pure none else some <$> keys other, true⟩
  let menu := [a,b]
  let xs := explain menu e choice
  let leaders := leading xs
  let without := leading (explain menu {e with cues := [], stated := []} choice)
  let comparable := leading (explain [a, {b with routes := a.routes}] e choice)
  let reversed := leading (explain [b,a] e choice)
  let flipped := leading (explain menu e contrast)
  unless without.isEmpty && comparable.isEmpty && reversed == leaders &&
         !flipped.any leaders.contains && !question.isEmpty && choice != contrast do
    throw s!"failed control for {id}"
  let challenge ← match challenges.lookup id with
    | none =>
      unless leaders.isEmpty do throw s!"missing challenge {id}"
      pure Json.null
    | some (third,rs) => do
      unless !leaders.isEmpty && third != choice && third != contrast do throw s!"bad challenge {id}"
      let c : OptionModel String := ⟨third, some (← keys rs), true⟩
      let pair := leading (explain [a,c] e choice)
      let expanded := explain [a,b,c] e choice
      let stillUnique := leaders.filter fun g =>
        expanded.any fun x => x.goal == g && x.fit == .singlesOut
      let narrowed := leaders.filter fun g =>
        expanded.any fun x => x.goal == g && x.fit == .narrows
      unless stillUnique.length + narrowed.length == leaders.length do throw s!"bad split {id}"
      pure (Json.mkObj [("alternative", toJson third), ("routes",toJson c.routes),
        ("pairLeaders", toJson pair), ("stillUnique", toJson stillUnique), ("narrowed", toJson narrowed)])
  let details := xs.map fun x => Json.mkObj [
    ("end", toJson x.goal), ("prediction", toJson x.predicted),
    ("fit", toJson (fitName x.fit)), ("grade", toJson x.grade),
    ("support", toJson (if e.stated.contains x.goal then "stated" else
      if (e.forEnd x.goal).isEmpty then "unknown" else "context")),
    ("via", toJson ((a.routes.getD []).filter fun r => (serves r).contains x.goal)),
    ("alternativeVia", toJson (b.routes.map fun rs => rs.filter fun r => (serves r).contains x.goal))]
  return Json.mkObj [("id", toJson id), ("leaders", toJson leaders), ("challenge",challenge), ("readings", toJson details)]

def main (args : List String) : IO Unit := do
  let [file, probes] := args | throw (IO.userError "pass cases.psv and challenges.psv")
  let challenges ← (← IO.FS.lines probes).toList.mapM fun line => do
    let [id,third,rs] := line.splitOn "|" | throw (IO.userError "invalid challenge")
    pure (id,third,rs)
  let rows := (← IO.FS.lines file).toList.drop 1
  for row in rows do
    match runRow challenges row with
    | .error msg => throw (IO.userError s!"{row}: {msg}")
    | .ok result => IO.println result.compress
