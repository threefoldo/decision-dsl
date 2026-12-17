import DecisionPrinciples.Standards

namespace DecisionDSL.Priority

/-- An order compares reasons. Its endpoints are never option keys. -/
abbrev Edge := String × String

inductive Attribution where
  | actorComparison | primaryInScope | otherSpeaker | otherScope | later
  deriving Lean.FromJson, Lean.ToJson, DecidableEq

structure Claim where
  kind : Attribution
  first : String
  second : String
  deriving Lean.FromJson, Lean.ToJson

structure Reason where
  name : String
  supports : String
  deriving Lean.ToJson, DecidableEq, Repr

/-- Collapse repeated paths. A reason with opposing interpretations retains both. -/
def collect (goals : List (String × List String)) (tests : List Standards.Test) : List Reason :=
  let paths := goals ++ (tests.filter (·.status == .conditional)).map (fun t => (t.rule,t.kept))
  (paths.filterMap fun (name,kept) => match kept with
    | [a] => some (Reason.mk name a)
    | _ => none).eraseDups

def admissible (rs : List Reason) (c : Claim) : Bool :=
  (c.kind == .actorComparison || c.kind == .primaryInScope) &&
    rs.any (·.name == c.first) && rs.any (·.name == c.second)

/-- Remaining reasons with no remaining predecessor. -/
def leaders (names : List String) (edges : List Edge) : List String :=
  names.filter fun n => !edges.any fun (x,y) => y == n && names.contains x

/-- Remove one layer per iteration. A cycle can hide beneath a valid leader. -/
def acyclic (names : List String) (edges : List Edge) : Bool :=
  let rest := names.foldl (fun ns _ =>
    let top := leaders ns edges
    ns.filter (!top.contains ·)) names
  rest.isEmpty

structure Result where
  state : String
  first : List String
  kept : List String
  deriving Lean.ToJson, DecidableEq, Repr

/-- On a binary menu the first distinguishing reason settles a strict order.
Each leader can come first in some topological order of an acyclic graph.
Take their union without sorting by frequency or by input position. -/
def resolve (menu : List String) (rs : List Reason) (edges : List Edge) : Result :=
  let names := (rs.map (·.name)).eraseDups
  if menu.eraseDups.length != 2 || menu.length != 2 || !rs.all (menu.contains ·.supports)
    then ⟨"invalid",[],[]⟩
  else if !acyclic names edges then ⟨"cycle",[],[]⟩
  else if rs.isEmpty then ⟨"noReason",[],menu⟩
  else
    let top := leaders names edges
    let kept := menu.filter fun k => rs.any fun r => r.supports == k && top.contains r.name
    ⟨if kept.length == 1 then "single" else "conflict", top, kept⟩

/-- One sufficient set of extra assumptions per exclusive leader. Every rival
leader needs at least one incoming edge. Adding exactly those edges suffices.
These are hypothetical constraints and carry no evidence credit. -/
def witnesses (menu : List String) (rs : List Reason) (edges : List Edge)
    (target : String) : List (List Edge) :=
  let top := (resolve menu rs edges).first
  let rivals := top.filter fun n => rs.any fun r => r.name == n && r.supports != target
  let candidates := top.filter (!rivals.contains ·)
  (candidates.map fun n => rivals.map (n,·)).eraseDups.filter fun extra =>
    (resolve menu rs (edges ++ extra)).kept == [target]

/-- A separate sensitivity test for the assumption that stated ends
outrank an established practice. -/
def statedOverRoutine (rs : List Reason) (stated : List String) (tests : List Standards.Test) :
    List Edge :=
  if tests.any (fun t => t.rule == "priorCommitment" && t.status == .conditional &&
      t.kept.length == 1 && t.basis.contains .routine) then
    (stated.filter fun g => rs.any (·.name == g)).eraseDups.map (·,"priorCommitment")
  else []

section
private def demo : List Reason := [⟨"x","a"⟩,⟨"y","b"⟩,⟨"z","b"⟩]
#guard (resolve ["a","b"] demo []).state == "conflict"
#guard (resolve ["a","b"] demo [("x","y")]).kept == ["a","b"]
#guard (resolve ["b","a"] demo [("x","y"),("y","z")]).kept == ["a"]
#guard (resolve ["a","b"] demo [("x","y"),("y","z"),("z","y")]).state == "cycle"
#guard (resolve ["a","b"] demo [("absent","x")]).state == "conflict"
#guard !(admissible demo ⟨.otherSpeaker,"x","y"⟩)
#guard !(admissible demo ⟨.later,"x","y"⟩)
#guard witnesses ["a","b"] demo [] "a" == [[("x","y"),("x","z")]]
#guard witnesses ["a","b"] demo [] "b" == [[("y","x")],[("z","x")]]
#guard witnesses ["a","b"] [⟨"x","a"⟩,⟨"x","b"⟩] [] "a" == []
end
end DecisionDSL.Priority
