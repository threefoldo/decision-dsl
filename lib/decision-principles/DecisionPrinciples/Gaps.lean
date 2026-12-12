import DecisionPrinciples.Motives

namespace DecisionDSL.Reconstruction.Gaps
open Explanation Motives

/-- A hypothesized difference in opportunities. An unknown value is not a
negative. It is the caller's job to check the proposed facts against the source. -/
structure Probe (α : Type) where
  name : String
  values : List (α × Option Bool)

inductive Criterion where
  | pathway (goal : End) (motive : Motive)
  | proposed (name : String)
  deriving DecidableEq, Repr, Lean.ToJson

inductive State where
  | invalid | incomplete | forced | noObjective | noRoute | unique | tied
  deriving DecidableEq, Repr, Lean.ToJson

structure Contrast (α : Type) where
  criterion : Criterion
  favor : List α
  avoid : List α
  deriving Lean.ToJson, DecidableEq

structure Search (α : Type) where
  objective : Option End
  state : State
  before : List α
  tests : List (Contrast α)
  deriving Lean.ToJson, DecidableEq

/-- Do not synthesize an objective from the fact that an option offers it. -/
def objectives (e : Evidence) : List End :=
  if e.source.trimAscii.isEmpty || e.account.trimAscii.isEmpty then []
  else (e.stated ++ e.cues.flatMap suggests).eraseDups

/-- The same question is asked of every surviving alternative. Opposite
preferences are deliberately retained for falsification. -/
def contrast {α} [DecidableEq α] (survivors : List (OptionModel α)) (c : Criterion)
    (f : OptionModel α → Option Bool) : Contrast α :=
  ⟨c, possibleWinners survivors [f], possibleWinners survivors [fun p => (f p).map (!·)]⟩

def enumerate {α} [DecidableEq α] (survivors : List (OptionModel α))
    (probes : List (Probe α)) : List (Contrast α) :=
  let pairs := ((survivors.flatMap paths).map fun p => (p.goal,p.motive)).eraseDups
  let internal := pairs.map fun (g,m) =>
    contrast survivors (.pathway g m) fun o =>
      o.routes.map fun _ => (paths o).any (fun path => path.goal == g && path.motive == m)
  let external := probes.map fun q =>
    contrast survivors (.proposed q.name) fun o => (q.values.lookup o.action).join
  internal ++ external

/-- Search one step beyond each primary objective. The observed label is
intentionally absent. An ungrounded menu can suggest questions only. -/
def discover {α} [DecidableEq α] (menu : List (OptionModel α)) (e : Evidence)
    (probes : List (Probe α)) : List (Search α) :=
  let live := menu.filter (·.feasible)
  let ids := live.map (·.action)
  let invalid := ids.isEmpty || ids.eraseDups != ids ||
    (probes.map (·.name)).eraseDups.length != probes.length ||
    probes.any fun q =>
      let keys := q.values.map Prod.fst
      q.name.trimAscii.isEmpty || keys.eraseDups != keys ||
        !keys.all (fun k => menu.any (·.action == k))
  if invalid then [⟨none,.invalid,[],[]⟩]
  else if ids.length == 1 then [⟨none,.forced,ids,[]⟩]
  else if live.any (·.routes.isNone) then [⟨none,.incomplete,ids,[]⟩]
  else if (objectives e).isEmpty then [⟨none,.noObjective,ids,enumerate live probes⟩]
  else (objectives e).map fun g =>
    let survivors := live.filter fun p => (opportunities p).contains g
    let offered := survivors.map (·.action)
    if offered.isEmpty then ⟨some g,.noRoute,ids,[]⟩
    else if offered.length == 1 then ⟨some g,.unique,offered,[]⟩
    else ⟨some g,.tied,offered,enumerate survivors probes⟩

structure Challenge (α : Type) where
  rival : α
  added : Route
  prediction : List α
  deriving DecidableEq, Lean.ToJson

/-- Ask whether one missing route could overturn a unique prediction.
Change only one alternative within the tie. A proposed opportunity must be
reviewed separately for realism. This function receives no recorded choice. -/
def challenges {α} [DecidableEq α] (menu : List (OptionModel α)) (s : Search α)
    (t : Contrast α) : List (Challenge α) := Id.run do
  unless s.state == .tied && s.tests.contains t do return []
  let .pathway g m := t.criterion | return []
  let [winner] := t.favor | return []
  let surviving := menu.filter fun p => p.feasible && s.before.contains p.action
  let some best := surviving.find? (·.action == winner) | return []
  let offers := fun p : OptionModel α =>
    (paths p).any fun path => path.goal == g && path.motive == m
  let additions := ((paths best).filter (fun p => p.goal == g && p.motive == m)).map (·.route)
  return (surviving.filter (·.action != winner)).flatMap fun rival =>
    additions.filterMap fun route =>
      let revised := surviving.map fun p =>
        if p.action != rival.action then p else
          {p with routes := p.routes.map (route :: ·)}
      let after := possibleWinners revised [fun p => p.routes.map fun _ => offers p]
      if after.contains winner && after.contains rival.action then
        some ⟨rival.action,route,after⟩ else none

inductive Verdict where

  | uninformative | contradicts | narrows | separates | outsideBaseline
  deriving DecidableEq, Repr, Lean.ToJson

/-- A discriminating prediction is a testable conjecture. No branch here can
upgrade the evidence for the candidate motive. -/
def check {α} [DecidableEq α] (before predicted : List α) (observed : α) : Verdict :=
  match assess before observed predicted with
  | .invalidMenu => .outsideBaseline
  | .conflicts => .contradicts
  | .leavesOpen => .uninformative
  | .narrows => .narrows
  | .singlesOut => .separates

end DecisionDSL.Reconstruction.Gaps
