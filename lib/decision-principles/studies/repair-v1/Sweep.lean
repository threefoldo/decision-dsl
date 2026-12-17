import DecisionPrinciples.V1

/- Compare all named leaders, then pairs. No reference record is an
   input. Shared paths are sets, never weights. -/
open Lean DecisionDSL
namespace Sweep

abbrev Vote := String × String
abbrev Votes := List Vote

/-- A selected set of reason names unambiguously supports a key. -/
def Exclusive (rs : Votes) (leaders : List String) (key : String) : Prop :=
  (∃ r ∈ rs, r.1 ∈ leaders) ∧ ∀ r ∈ rs, r.1 ∈ leaders → r.2 = key

/-- For any nonempty group of leading names with a unique direction
    one of the individual names already gives that direction on its own.
    This holds even when a name has multiple conflicting instances. -/
theorem oneLeader {rs : Votes} {leaders : List String} {k : String}
    (h : Exclusive rs leaders k) :
    ∃ n ∈ leaders, Exclusive rs [n] k := by
  obtain ⟨⟨v, hv, top⟩, only⟩ := h
  refine ⟨v.1, top, ⟨v, hv, by simp⟩, ?_⟩
  intro r hr hname
  have same : r.1 = v.1 := by simpa using hname
  exact only r hr (by simpa [same] using top)

theorem exhausted {rs : Votes} {k : String}
    (none : ∀ n, ¬ Exclusive rs [n] k) (order : List String) :
    ¬ Exclusive rs order k := by
  intro h
  obtain ⟨n, _, good⟩ := oneLeader h
  exact none n good

def retain (keys : List String) (rs : Votes) (ns : List String) : List String :=
  let paths := rs.filter (fun v => ns.contains v.1)
  (Priority.resolve keys (paths.map fun v => ⟨v.1,v.2⟩) []).kept

def pairs : List String → List (List String)
  | [] => []
  | x :: xs => xs.map (fun n => [x,n]) ++ pairs xs

structure Program where
  keys : List String
  reasons : Votes
  fallback : List String
  names : List String
  deriving FromJson

def forward (q : Program) : Except String Json := do
  let rs := q.reasons.eraseDups
  let active := (rs.map Prod.fst).eraseDups
  unless q.keys.length == 2 && q.keys.eraseDups == q.keys && q.names.eraseDups == q.names &&
    q.names.all (fun n => !n.isEmpty) && active.all q.names.contains &&
    rs.all (fun v => q.keys.contains v.2) && !q.fallback.isEmpty &&
    q.fallback == q.keys.filter q.fallback.contains do throw "invalid menu or reasons"
  let decideFor := retain q.keys rs
  let alone := active.map fun n => (n, decideFor [n])
  let together := (pairs active).map fun ns => (ns, decideFor ns)
  let all := decideFor active
  let possible := q.keys.filter fun k => alone.any (fun t => t.2 == [k])
  for ks in all :: together.map Prod.snd do
    if ks.length == 1 && !ks.all possible.contains then throw "novel direction from a union"
  let promoted := q.names.map fun n => (alone.lookup n).getD q.fallback
  return Json.mkObj [("reasons",toJson rs),("alone",toJson alone),("pairs",toJson together),
                     ("possible",toJson possible),("all",toJson all),("promoted",toJson promoted)]

#guard retain ["a","b"] [("one","a"),("one","b"),("two","b")] ["one"] == ["a","b"]
#guard retain ["b","a"] [("one","a"),("two","b")] ["two"] == ["b"]
#guard retain ["a","b"] [] ["one"] == ["a","b"]
end Sweep

private def parse (j : Json) : Except String Json := do
  let obj ← j.getObj?
  unless obj.size == 4 && ["keys","reasons","fallback","names"].all obj.contains do
    throw "expected keys, reasons, fallback and names"
  Sweep.forward (← fromJson? j)

def main (args : List String) : IO Unit := do
  unless args == ["--forward"] do throw (IO.userError "expected --forward")
  let input ← IO.getStdin
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    match (Json.parse line).bind parse with
    | .error e => throw (IO.userError e)
    | .ok j => IO.println j.compress
