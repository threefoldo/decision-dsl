import DecisionPrinciples.V2.ProgramGraph

/-! Fit a scoped hypothesis to the recorded choices, then run the frozen
    hypothesis on earlier circumstances. Classification and execution share
    one function. No event, answer or story ID occurs in a preference. -/
namespace DecisionDSL.V2.Program
open Lean NarrativeGraph

def compatible (v : View) (p : Policy) : Bool :=
  p.actor == v.actor && p.scope == v.scope && validOrder p.order &&
  p.order.all fun (x,y) =>
    !v.comparison.access.any (fun (a,_) => a == x || a == y)

structure Decision where
  result : Priority.Result
  /-- Input provenance of the leading reasons. Access and hypothetical
      priorities are recorded separately. This is not an event-credit label. -/
  leadingEvidence : List (String × EventStatus)
  assumedAccess : List String
  activeOrder : List Priority.Edge
  deriving ToJson, DecidableEq, Repr

def decideWith (v : View) (order : List Priority.Edge) : Decision :=
  let c := v.comparison
  let result := Process.execute c order
  let basis := v.paths.filterMap fun path => match path.root with
    | ⟨"pro_reason",[_,_,r]⟩ => if result.first.contains r then some (r,path.evidence) else none
    | _ => none
  let assumed := if c.assumeOffered then c.access.filterMap fun (a,b) =>
    if b.isNone then some a else none
    else []
  let names := c.votes.map (·.name)
  let active := (Process.closure order).filter fun (x,y) => names.contains x && names.contains y
  ⟨result,basis,assumed,active⟩

def execute (v : View) (p : Policy) : Except String Decision :=
  if compatible v p then .ok (decideWith v p.order)
  else .error "invalid policy, menu key in priorities or actor/scope mismatch"

structure Forecast where
  view : View
  policy : Policy
  decision : Decision
  deriving ToJson

def forward (lib : Library) (w : Window) (p : Policy) : Except String Forecast := do
  validateLibrary lib
  let v ← prepare lib w
  return ⟨v,p,← execute v p⟩

inductive Grade where
  | matchRecord | contrary | openResult | unscored
  deriving ToJson, DecidableEq, Repr

def grade (d : Decision) (answer : Option String) : Grade :=
  match answer with
  | none => .unscored
  | some a =>
    if Process.selects d.result a then .matchRecord
    else if !d.result.kept.contains a then .contrary
    else .openResult

def answer (w : Window) : Option String := (actions w.story.dots).head?.map Prod.snd

structure Assessment where
  forecast : Forecast
  recorded : Option String
  grade : Grade
  deriving ToJson

def assess (lib : Library) (w : Window) (p : Policy) : Except String Assessment := do
  validateWindow lib w
  let f ← forward lib w.earlier p
  return ⟨f,answer w,grade f.decision (answer w)⟩

/-- Scoring can reject a malformed record. Every successful assessment
    contains exactly the forecast produced without the record. -/
theorem assessment_uses_forward {lib : Library} {w : Window} {p : Policy} {r : Assessment}
    (ok : assess lib w p = .ok r) : forward lib w.earlier p = .ok r.forecast := by
  unfold assess at ok
  cases h : validateWindow lib w <;> cases e : forward lib w.earlier p <;>
    simp [h,e,bind,Except.bind,pure,Except.pure] at ok
  subst r
  rfl

theorem fixed_policy_ignores_record {lib : Library} {x y : Window} {p : Policy}
    {a b : Assessment} (hx : assess lib x p = .ok a) (hy : assess lib y p = .ok b)
    (same : x.earlier = y.earlier) : a.forecast = b.forecast := by
  have left := assessment_uses_forward hx
  rw [same, assessment_uses_forward hy] at left
  exact (Except.ok.inj left).symm

structure Trial where
  view : View
  recorded : Option String
  unranked : Decision
  unrankedGrade : Grade
  localOrders : List (List Priority.Edge)
  deriving ToJson

def trial (lib : Library) (w : Window) : Except String Trial := do
  validateWindow lib w
  let v ← prepare lib w.earlier
  let d := decideWith v []
  let orders := match answer w with
    | none => []
    | some a => Process.localOrders v.comparison a
  return ⟨v,answer w,d,grade d (answer w),orders⟩

/-- Examine each combination of local witnesses. Reject cycles on the full
    order, even if the conflicting reasons never co-occur in a single menu.
    Abort on overflow instead of reporting a truncated search as exhaustive. -/
structure Frontier where
  orders : List (List Priority.Edge) := [[]]
  tried : Nat := 0
  cyclic : Nat := 0
  exampleCycle : Option (List Priority.Edge) := none
  deriving ToJson

def expand (front : Frontier) (t : Trial) : Except String Frontier := do
  if t.recorded.isNone then return front
  let count := front.orders.length * t.localOrders.length
  if count > 4096 then throw "priority search exceeds 4096 combinations at one step"
  let joint := front.orders.flatMap fun before =>
    t.localOrders.map fun added =>
      (before ++ added).eraseDups.mergeSort (fun x y => if x.1 == y.1 then x.2 ≤ y.2 else x.1 < y.1)
  let (good,bad) := joint.partition (fun order => acyclic order)
  return ⟨good.eraseDups,front.tried + count,front.cyclic + bad.length,
          front.exampleCycle.orElse fun _ => bad.head?⟩

def reproduces (p : Policy) (t : Trial) : Bool :=
  match execute t.view p with
  | .error _ => false
  | .ok d => t.recorded.isNone || grade d t.recorded == .matchRecord

def accepted (ts : List Trial) (ps : List Policy) : List Policy :=
  ps.filter fun p => validOrder p.order && ts.all (reproduces p)

theorem accepted_replays {ts : List Trial} {ps : List Policy} {p : Policy}
    (hp : p ∈ accepted ts ps) {t : Trial} (ht : t ∈ ts) {a : String}
    (record : t.recorded = some a) :
    ∃ d, execute t.view p = .ok d ∧ Process.selects d.result a = true := by
  have ok := (List.mem_filter.mp hp).2
  simp only [Bool.and_eq_true, List.all_eq_true] at ok
  have run := ok.2 t ht
  unfold reproduces at run
  cases e : execute t.view p with
  | error err => simp [e] at run
  | ok d =>
    refine ⟨d, rfl, ?_⟩
    by_cases bad : Process.selects d.result a = true
    · exact bad
    simp [e,record,grade,bad] at run
    split at run <;> contradiction

private theorem trial_ready {lib : Library} {w : Window} {t : Trial}
    (prepared : trial lib w = .ok t) :
    prepare lib w.earlier = .ok t.view ∧ t.recorded = answer w := by
  unfold trial at prepared
  cases h : validateWindow lib w <;> cases e : prepare lib w.earlier <;>
    simp [h,e,bind,Except.bind,pure,Except.pure] at prepared
  subst t
  exact ⟨rfl,rfl⟩

theorem accepted_no_cycles {ts : List Trial} {ps : List Policy} {p : Policy}
    (hp : p ∈ accepted ts ps) (xs : List String) : ¬ ClosedPredecessors p.order xs := by
  have ok := (List.mem_filter.mp hp).2
  simp only [Bool.and_eq_true] at ok
  exact order_excludes_cycles ok.1 xs

structure Solution where
  policy : Policy
  decisions : List Decision
  deriving ToJson

structure Report where
  trials : List Trial
  search : Frontier
  replayRejected : Nat
  solutions : List Solution
  deriving ToJson

private def proposeOrders (ts : List Trial) : Except String (Frontier × List Policy) := do
  let t :: _ := ts | throw "empty training group"
  unless Properties.unique (ts.map (·.view.id)) do throw "duplicate episode"
  unless ts.all (fun u => u.view.actor == t.view.actor && u.view.scope == t.view.scope) do
    throw "a shared policy needs one actor and one explicit scope"
  let search ← if ts.all (·.recorded.isNone) then pure {orders := []} else ts.foldlM expand {}
  return (search, search.orders.map (Policy.mk t.view.actor t.view.scope))

private def runSolution (ts : List Trial) (p : Policy) : Except String Solution := do
  let ds ← ts.mapM (fun x => execute x.view p)
  return ⟨p,ds⟩

def fit (lib : Library) (ws : List Window) : Except String Report := do
  validateLibrary lib
  let ts ← ws.mapM (trial lib)
  let pair ← proposeOrders ts
  let keep := accepted ts pair.2
  let results ← keep.mapM (runSolution ts)
  return ⟨ts,pair.1,pair.2.length - keep.length,results⟩

private theorem okBind {α β : Type} {act : Except String α} {f : α → Except String β} {b : β}
    (ok : act >>= f = .ok b) : ∃ a, act = .ok a ∧ f a = .ok b := by
  cases act with
  | error e => contradiction
  | ok a => exact ⟨a,rfl,ok⟩

private theorem mapPairs {α β : Type} {f : α → Except String β} {xs : List α} {ys : List β}
    (ok : xs.mapM f = .ok ys) :
    (∀ x ∈ xs, ∃ y ∈ ys, f x = .ok y) ∧ (∀ y ∈ ys, ∃ x ∈ xs, f x = .ok y) := by
  induction xs generalizing ys with
  | nil =>
    simp [pure,Except.pure] at ok
    subst ys
    simp
  | cons a xs ih =>
    rw [List.mapM_cons] at ok
    obtain ⟨b,hab,ok⟩ := okBind ok
    obtain ⟨bs,hbs,rest⟩ := okBind ok
    have eq : b :: bs = ys := Except.ok.inj rest
    subst ys
    obtain ⟨left,right⟩ := ih hbs
    constructor
    · intro x hx
      rcases List.mem_cons.mp hx with h | h
      · exact ⟨b,List.mem_cons_self, h.symm ▸ hab⟩
      obtain ⟨y,mem,run⟩ := left x h
      exact ⟨y,List.mem_cons_of_mem _ mem,run⟩
    · intro y hy
      rcases List.mem_cons.mp hy with h | h
      · exact ⟨a,List.mem_cons_self, h.symm ▸ hab⟩
      obtain ⟨x,mem,run⟩ := right y h
      exact ⟨x,List.mem_cons_of_mem _ mem,run⟩

/-- Soundness at the public boundary. Every solution actually returned by
    fit selects the recorded action at every scored window when run again
    without the story record. The replayed decision is in the report. -/
theorem fit_replays {lib : Library} {ws : List Window} {report : Report}
    (ok : fit lib ws = .ok report) {s : Solution} (found : s ∈ report.solutions)
    {w : Window} (member : w ∈ ws) {a : String} (recorded : answer w = some a) :
    validOrder s.policy.order = true ∧
    ∃ f, forward lib w.earlier s.policy = .ok f ∧ f.decision ∈ s.decisions ∧
      Process.selects f.decision.result a = true := by
  unfold fit at ok
  obtain ⟨⟨⟩,good,ok⟩ := okBind ok
  obtain ⟨ts,trials,ok⟩ := okBind ok
  obtain ⟨pair,_,ok⟩ := okBind ok
  obtain ⟨results,ran,ok⟩ := okBind ok
  have eq : Report.mk ts pair.1 (pair.2.length - (accepted ts pair.2).length) results =
      report := Except.ok.inj ok
  subst report
  obtain ⟨p,kept,run⟩ := (mapPairs ran).2 _ found
  unfold runSolution at run
  obtain ⟨ds,executions,run⟩ := okBind run
  have eq : Solution.mk p ds = s := Except.ok.inj run
  subst s
  obtain ⟨t,mem,prepared⟩ := (mapPairs trials).1 _ member
  obtain ⟨d,inside,exec⟩ := (mapPairs executions).1 _ mem
  have ready := trial_ready prepared
  have valid := (List.mem_filter.mp kept).2
  simp only [Bool.and_eq_true] at valid
  obtain ⟨d',run,selected⟩ := accepted_replays kept mem (ready.2.trans recorded)
  have same := Except.ok.inj (exec.symm.trans run)
  subst d'
  refine ⟨valid.1,⟨t.view,p,d⟩,?_,inside,selected⟩
  simp [forward,good,ready.1,exec,bind,Except.bind,pure,Except.pure]

end DecisionDSL.V2.Program
