import DecisionPrinciples.V1

/- After the fixed comparison, test whether a more specific concern qualifies
   a general goal. The only possible directions are earlier Lean directions. -/
open DecisionDSL Lean
namespace Challenge

abbrev Vote := String × String
abbrev Votes := List Vote

structure Family where
  name : String
  general : String
  names : List String
  deriving ToJson

def families : List Family := [
  ⟨"doubt","care",["specificDoubt","path.avoidUncertainty"]⟩,
  ⟨"sector","care",["sectorCaution"]⟩,
  ⟨"focus","care",["differentFocus"]⟩,
  ⟨"channel","care",["serviceInstead","separateChannel","noncashPractice"]⟩,
  ⟨"history","care",["pastSuffices"]⟩,
  ⟨"check","care",["reliability"]⟩,
  ⟨"size","financialResilience",["flexibleGift"]⟩,
  ⟨"method","financialResilience",["taskMethod","partialOpportunity"]⟩]

structure Input where
  keys : List String
  incumbent : Votes
  potential : Votes
  deriving FromJson

/-- No new motive is introduced. Only an earlier single reason may be challenged. -/
def competing (q : Input) (family : Family) : Votes :=
  match q.incumbent with
  | [v] =>
    if v.1 == family.general then q.potential.filter (fun r => family.names.contains r.1)
    else []
  | _ => []

theorem earlierOnly (q : Input) (f : Family) (r : Vote)
    (h : r ∈ competing q f) : r ∈ q.potential := by
  unfold competing at h
  split at h
  · split at h
    · exact (List.mem_filter.mp h).1
    · simp at h
  · simp at h

def assignments : Nat → List String
  | 0 => [""]
  | n+1 =>
    let tail := assignments n
    ["0","1","2"].flatMap (fun d => tail.map (d ++ ·))

/-- A 0 omits a family, a 1 admits it with the general goal and a 2 gives it precedence. -/
def leading (original : Votes) (familiesHere : List (String × Votes)) (code : String) : Votes :=
  let rows := familiesHere.zip code.toList
  let layer := fun c => (rows.filter (fun v => v.2 == c)).flatMap (fun v => v.1.2)
  let high := layer '2'
  (if high.isEmpty then original ++ layer '1' else high).eraseDups

theorem noIntervention (original : Votes) (code : String) :
    leading original [] code = original.eraseDups := by simp [leading]

structure Test where
  code : String
  reasons : Votes
  result : Priority.Result
  deriving ToJson

def forward (q : Input) : Except String Json := do
  unless q.keys.length == 2 && q.keys.eraseDups == q.keys &&
    q.keys.all (fun k => !k.isEmpty) && q.potential.all (fun v => q.keys.contains v.2 && !v.1.isEmpty) &&
    q.incumbent.all q.potential.contains && q.incumbent == q.incumbent.eraseDups do
    throw "inconsistent earlier directions"
  let groups := (families.map fun f => (f.name, competing q f)).filter (fun v => !v.2.isEmpty)
  let tests ← (assignments groups.length).mapM fun code => do
    let votes := leading q.incumbent groups code
    unless votes.all q.potential.contains do throw "outside earlier pool"
    let decision := Priority.resolve q.keys (votes.map fun v => ⟨v.1,v.2⟩) []
    return Test.mk code votes decision
  return Json.mkObj [("groups",toJson groups), ("trials",toJson tests)]

#guard (assignments families.length).length == 6561
#guard leading [("care","x")] [("doubt",[("specificDoubt","y")])] "0" == [("care","x")]
#guard leading [("care","x")] [("doubt",[("specificDoubt","y")])] "1" ==
  [("care","x"),("specificDoubt","y")]
#guard leading [("care","x")] [("doubt",[("specificDoubt","y")])] "2" == [("specificDoubt","y")]
#guard competing ⟨["x","y"],[("care","x"),("reserve","y")],[("specificDoubt","y")]⟩
  ⟨"doubt","care",["specificDoubt"]⟩ == []

def parse (mode : String) (j : Json) : Except String Json := do
  let o ← j.getObj?
  if mode == "--catalog" && o.size == 0 then
    return Json.mkObj [("families",toJson families),("codes",toJson (assignments families.length))]
  unless mode == "--forward" && o.size == 3 && ["keys","incumbent","potential"].all o.contains do
    throw "expected keys, incumbent and potential"
  forward (← fromJson? j)
end Challenge

def main (args : List String) : IO Unit := do
  let [mode] := args | throw (IO.userError "expected --forward or --catalog")
  let input ← IO.getStdin
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    match (Json.parse line).bind (Challenge.parse mode) with
    | .error e => throw (IO.userError e)
    | .ok j => IO.println j.compress
