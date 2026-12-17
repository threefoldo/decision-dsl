import DecisionPrinciples.V1

/- Subset and abstention tests. No new reasons are generated. -/
open Lean DecisionDSL
namespace Bounded
abbrev Votes := List (String × String)
structure Input where
  keys : List String
  incumbent : Votes
  narrow : Votes
  potential : Votes
  fallback : Votes
  flexible : Votes
  available : Bool
  personal : Bool
  deriving FromJson

def fill (xs ys : Votes) : Votes := if xs.isEmpty then ys else xs

theorem subset (x y : Votes) (s : String × String) (mem : s ∈ fill x y) :
    s ∈ x ++ y := by
  simp only [fill] at mem
  split at mem
  · exact List.mem_append.mpr (.inr mem)
  · exact List.mem_append.mpr (.inl mem)

def extend (incumbent new : Votes) : Votes :=
  if incumbent.all (fun v => ["feature.routine","feature.prior","priorCommitment","event.repeat",
                        "repeatGiving","infrequentGiving"].contains v.1) then incumbent ++ new
  else incumbent

def compatible (rs : Votes) : Votes :=
  if (rs.map Prod.snd).eraseDups.length == 1 then rs else []

structure Trial where
  name : String
  reasons : Votes
  result : Priority.Result
  deriving ToJson

def forward (p : Input) : Except String Json := do
  unless p.keys.length == 2 && p.keys.eraseDups == p.keys &&
    p.potential.all (fun v => p.keys.contains v.2 && !v.1.isEmpty) do throw "invalid reason pool"
  for vs in [p.incumbent,p.narrow,p.fallback,p.flexible] do
    unless vs.all p.potential.contains do throw "new direction"
  let novel := if p.available then p.narrow.filter (fun v =>
      v.1 == "sustainBond" || v.1 == "reliability" && p.personal) else []
  let approval := extend p.incumbent novel
  let unrestricted := extend p.incumbent (if p.available then p.narrow else [])
  let same := compatible p.potential
  let trial := fun name (vs : Votes) =>
    let distinct := vs.eraseDups
    Trial.mk name distinct (Priority.resolve p.keys (distinct.map fun v => ⟨v.1,v.2⟩) [])
  let attempts := [
    trial "bounded" approval,
    trial "wideCheck" unrestricted,
    trial "partialFirst" (fill p.flexible approval),
    trial "partialLast" (fill approval p.flexible),
    trial "oneWay" same,
    trial "oneWayLast" (fill approval same),
    trial "weaker" (fill approval p.fallback),
    trial "weakThenPartial" (fill approval (fill p.fallback p.flexible)),
    trial "pooled" p.potential]
  return Json.mkObj [("eligible",toJson novel),("attempts",toJson attempts)]
end Bounded

private def parse (j : Json) : Except String Json := do
  let obj ← j.getObj?
  unless obj.size == 8 && ["keys","incumbent","narrow","potential","fallback","flexible",
      "available","personal"].all obj.contains do throw "unexpected fields"
  Bounded.forward (← fromJson? j)

def main (args : List String) : IO Unit := do
  unless args == ["--forward"] do throw (IO.userError "expected --forward")
  let input ← IO.getStdin
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    match (Json.parse line).bind parse with
    | .error e => throw (IO.userError e)
    | .ok j => IO.println j.compress
