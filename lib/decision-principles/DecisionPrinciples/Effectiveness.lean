import DecisionPrinciples.Priority
import DecisionPrinciples.Evidence

namespace DecisionDSL.Effectiveness
open Reconstruction.Explanation Priority

/-- A link concerns one end under the same success test for both options. -/
structure Link where
  key : String
  goal : End
  deriving Lean.FromJson, Lean.ToJson, DecidableEq, Repr

inductive Basis where
  | expectsYes | expectsNo | planYes | planNo | otherYes | otherNo | laterYes | laterNo | unknown
  deriving Lean.FromJson, Lean.ToJson, DecidableEq, Repr

/-- A report by someone else or a later outcome cannot supply the actor's expectation. -/
def fixed (includePlan : Bool) : Basis → Option Bool
  | .expectsYes => some true
  | .expectsNo => some false
  | .planYes => if includePlan then some true else none
  | .planNo => if includePlan then some false else none
  | _ => none

abbrev Reading := Link × Basis
abbrev Effect := Link × Bool

structure Problem where
  plans : List Standards.Plan
  evidence : Standards.Evidence
  goals : List End
  claims : List Claim
  deriving Lean.FromJson

def links (p : Problem) : List Link :=
  p.goals.flatMap fun goal => p.plans.map fun a => ⟨a.key,goal⟩

/-- Require a complete grid of explicit unknowns or observations. -/
def valid (p : Problem) (xs : List Link) : Bool :=
  let menu := p.plans.map (·.key)
  menu.length == 2 && menu.eraseDups == menu && p.goals == p.goals.eraseDups &&
    xs.length == (links p).length && (links p).all xs.contains

/-- Reference interpretation of the existing route dictionary. -/
def reference (p : Problem) (routes : List (String × List Route)) : List Effect :=
  (links p).map fun l =>
    (l,routes.any fun (k,rs) => k == l.key && rs.any fun r => (serves r).contains l.goal)

structure World where
  effects : List Effect
  reasons : List Reason
  edges : List Edge
  result : Result
  deriving Lean.ToJson

/-- The effectiveness table supplies means, never goal importance. Both success
and joint failure leave a goal unable to distinguish the alternatives. -/
def compareEffects (p : Problem) (xs : List Effect) : World :=
  let menu := p.plans.map (·.key)
  if !valid p (xs.map Prod.fst) then ⟨xs,[],[],⟨"invalid",[],[]⟩⟩ else
  let paths := p.goals.map fun g =>
    let kept := prioritizeAspects menu [fun k => xs.contains (⟨k,g⟩,true)]
    (((Lean.toJson g).getStr?).toOption.getD "",kept)
  let rs := collect paths (Standards.tests p.plans p.evidence)
  let edges := (p.claims.filter (admissible rs) |>.map fun c => (c.first,c.second)).eraseDups
  ⟨xs,rs,edges,resolve menu rs edges⟩

/-- Opposite assumptions for one link at a time, with all other inputs held fixed. -/
def perturb (p : Problem) (xs : List Effect) : List (Effect × World) :=
  xs.map fun (l,b) =>
    let change := (l,!b)
    (change, compareEffects p (xs.map fun x => if x.1 == l then change else x))

def completions (includePlan : Bool) : List Reading → List (List Effect)
  | [] => [[]]
  | (l,b)::rest =>
    let tail := completions includePlan rest
    let values := (fixed includePlan b).map (fun v => [v]) |>.getD [false,true]
    values.flatMap fun v => tail.map fun xs => (l,v)::xs

/-- Partial assignments to unknown links, including leaving a link unspecified. -/
def assumptions : List Link → List (List Effect)
  | [] => [[]]
  | l::rest =>
    let tail := assumptions rest
    tail ++ tail.map ((l,true) :: ·) ++ tail.map ((l,false) :: ·)

/-- All smallest additional sets of assumptions forcing one exclusive winner.
Check every compatible completion. Impossible assumptions receive no credit. -/
def sufficient (ws : List World) (unknown : List Link) (k : String) : List (List Effect) :=
  let tests := (assumptions unknown).mergeSort (fun a b => a.length <= b.length)
  let works := fun (xs : List Effect) =>
    let compatible := ws.filter fun w => xs.all w.effects.contains
    !compatible.isEmpty && compatible.all fun w => w.result.kept == [k]
  match tests.find? works with
  | none => []
  | some first => (tests.takeWhile (·.length <= first.length)).filter works

structure Audit where
  possible : List String
  robust : List String
  worlds : List World
  missing : List (String × List (List Effect))
  deriving Lean.ToJson

/-- Robust means the same single option wins in every completion and under
every compatible priority order. Invalid evidence cannot yield a winner. -/
def audit (p : Problem) (xs : List Reading) (includePlan : Bool) : Audit :=
  if !valid p (xs.map Prod.fst) then ⟨[],[],[],[]⟩ else
  let ws := (completions includePlan xs).map (compareEffects p)
  let menu := p.plans.map (·.key)
  if ws.isEmpty || ws.any (·.result.kept.isEmpty) then ⟨[],[],ws,[]⟩ else
  let possible := menu.filter fun k => ws.any fun w => w.result.kept.contains k
  let robust := menu.filter fun k => ws.all fun w => w.result.kept == [k]
  let unknown := xs.filterMap fun (l,b) => if (fixed includePlan b).isNone then some l else none
  let missing := if includePlan then menu.map (fun k => (k,sufficient ws unknown k)) else []
  ⟨possible,robust,ws,missing⟩

theorem laterCannotFix (includePlan : Bool) :
    fixed includePlan .laterYes = none ∧ fixed includePlan .laterNo = none := by
  exact ⟨rfl,rfl⟩

theorem planIsNotTestimony : fixed false .planYes = none ∧ fixed false .planNo = none := by
  exact ⟨rfl,rfl⟩

end DecisionDSL.Effectiveness
