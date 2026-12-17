import DecisionPrinciples.V1

/- One more input ablation. Reuse only the earlier CaseTrace directions
   and the fixed opportunity comparison. -/
open Lean DecisionDSL
namespace Bridge

abbrev Votes := List (String × String)
structure Projection where
  goals : List (String × List String)
  motives : List (String × List String)
  deriving FromJson

structure Input where
  keys : List String
  incumbent : Votes
  original : Projection
  withheld : Bool
  broad : Projection
  precise : Projection
  shared : Projection
  deriving FromJson

def directions (p : Projection) : Votes :=
  (Priority.collect (p.goals ++ p.motives) []).map fun r => (r.name,r.supports)

def backup (first second : Votes) : Votes := if first.isEmpty then second else first

theorem noOverride (v : String × String) (xs ys : Votes) :
    backup (v :: xs) ys = (v :: xs) := rfl

structure Trial where
  name : String
  reasons : Votes
  result : Priority.Result
  deriving ToJson

def forward (p : Input) : Except String Json := do
  unless p.keys.length == 2 && p.keys.eraseDups == p.keys &&
    p.incumbent.all (fun r => p.keys.contains r.2) do throw "invalid menu or comparison"
  for r in [p.original,p.broad,p.precise,p.shared] do
    unless (r.goals ++ r.motives).all (fun (_,ks) => !ks.isEmpty &&
        ks.all p.keys.contains && ks.eraseDups == ks) do throw "invalid projection"
  let original := directions p.original
  let filtered := original.filter (fun r => !(p.withheld && r.1 == "care"))
  let b := directions p.broad
  let n := directions p.precise
  let h := directions p.shared
  let trial := fun name (vs : Votes) =>
    let distinct := vs.eraseDups
    Trial.mk name distinct (Priority.resolve p.keys (distinct.map fun v => ⟨v.1,v.2⟩) [])
  let attempts := [
    trial "withhold" filtered,
    trial "expanded" b,
    trial "narrow" n,
    trial "sharedRoute" h,
    trial "supplement" (backup p.incumbent n),
    trial "extend" (backup p.incumbent b),
    trial "reroute" (backup n p.incumbent),
    trial "alternate" (backup b p.incumbent),
    trial "alongside" (p.incumbent ++ n),
    trial "sharedFirst" (backup h p.incumbent)]
  return Json.mkObj [("attempts",toJson attempts)]
end Bridge

private def fields (j : Json) (names : List String) : Except String Unit := do
  let obj ← j.getObj?
  unless obj.size == names.length && names.all obj.contains do throw s!"expected only {names}"

private def parse (j : Json) : Except String Json := do
  fields j ["keys","incumbent","original","withheld","broad","precise","shared"]
  for name in ["original","broad","precise","shared"] do
    fields (← j.getObjVal? name) ["goals","motives"]
  Bridge.forward (← fromJson? j)

def main (args : List String) : IO Unit := do
  unless args == ["--forward"] do throw (IO.userError "expected --forward")
  let input ← IO.getStdin
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    match (Json.parse line).bind parse with
    | .error e => throw (IO.userError e)
    | .ok j => IO.println j.compress
