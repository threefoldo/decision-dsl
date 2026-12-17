import DecisionPrinciples.V1

/- Shared comparisons over named properties. No action or subject vocabulary
   is part of the evaluator. Evidence, task settings and rules are separate. -/
namespace DecisionDSL.Properties
open Lean

abbrev Names := List String
abbrev Votes := List Priority.Reason

inductive Phase where
  | earlier | disclosure | later | hypothetical
  deriving FromJson, ToJson, DecidableEq, Repr

structure Observation where
  fact : String
  phase : Phase := .earlier
  deriving FromJson, ToJson, Repr

structure Alternative where
  key : String
  flags : List (String × Option Bool) := []
  measures : List (String × Option Nat) := []
  deriving FromJson, ToJson, Repr

structure Situation where
  evidence : List Observation
  options : List Alternative
  deriving FromJson, ToJson, Repr

structure Settings where
  switches : List (String × Bool) := []
  limits : List (String × Nat) := []
  deriving FromJson, ToJson, Repr

/-- Each clause is a disjunction. A documented exception can stop a proposal.
    A missing observation does not establish the opposite observation. -/
structure Gate where
  all : Names := []
  any : List Names := []
  unlessPresent : Names := []
  deriving FromJson, ToJson, Repr, Inhabited

def Gate.enabled (g : Gate) (facts : Names) : Bool :=
  g.all.all facts.contains && g.any.all (·.any facts.contains) &&
    !g.unlessPresent.any facts.contains

structure Definition where
  name : String
  gate : Gate
  deriving FromJson, ToJson, Repr

inductive Test where
  | present | absent | atLeast | atMost | above | below | highest | lowest
  deriving FromJson, ToJson, DecidableEq, Repr

structure Criterion where
  field : String
  test : Test
  limit : Option String := none
  gate : Gate := {}
  deriving FromJson, ToJson, Repr

structure Rule where
  name : String
  group : String
  gate : Gate := {}
  criteria : List Criterion
  deriving FromJson, ToJson, Repr

/-- A vocabulary can map many observations onto the same comparison.
    The reasons remain distinguishable for later priority and audit. -/
structure Binding where
  fact : String
  name : String
  group : String
  deriving FromJson, ToJson, Repr, DecidableEq

structure Family where
  gate : Gate := {}
  criteria : List Criterion
  bindings : List Binding
  deriving FromJson, ToJson, Repr

def Family.rules (f : Family) : List Rule :=
  f.bindings.map fun b => ⟨b.name,b.group,{ f.gate with all := b.fact :: f.gate.all },f.criteria⟩

/-- Composition works on complete groups of reasons. Nothing is sorted by
    action label or frequency. An earlier conflict is a nonempty group. -/
inductive Combine where
  | collect | first | agree | confirm | extend
  deriving FromJson, ToJson, DecidableEq, Repr

structure Screen where
  names : Names
  gate : Gate
  deriving FromJson, ToJson, Repr

structure Step where
  name : String
  op : Combine
  inputs : Names
  gate : Gate := {}
  only : Names := []
  drop : List Screen := []
  revisable : Names := []
  ordered : Bool := false
  deriving FromJson, ToJson, Repr

structure Model where
  facts : Names
  flags : Names
  measures : Names
  switches : Names
  limits : Names
  externalReasons : Names := []
  definitions : List Definition := []
  requirements : List Criterion := []
  families : List Family := []
  rules : List Rule
  steps : List Step
  outputs : Names
  deriving FromJson, ToJson, Repr

def Model.comparisons (m : Model) : List Rule :=
  m.rules ++ m.families.flatMap Family.rules

/-- Optional groups computed by other library operations in the same run.
    Drivers keep this interface separate from the public evidence format. -/
structure Derived where
  groups : List (String × Votes) := []
  claims : List Priority.Claim := []
  deriving Inhabited

def prior (items : List Observation) : Names :=
  (items.filterMap fun x => if x.phase == .earlier then some x.fact else none).eraseDups

theorem excluded (e : Observation) (xs : List Observation) (h : e.phase ≠ .earlier) :
    prior (e :: xs) = prior xs := by simp [prior, h]

def derive (facts : Names) (ds : List Definition) : Names :=
  ds.foldl (fun acc d => if d.gate.enabled acc then acc ++ [d.name] else acc) facts

def values (options : List Alternative) (field : String) : List (Option Nat) :=
  options.map fun o => (o.measures.lookup field).join

/-- Missing values stay missing. Extremes require all values to be known. -/
def checkOne (options : List Alternative) (settings : Settings) (c : Criterion)
    (o : Alternative) : Option Bool := do
  match c.test with
  | .present => (o.flags.lookup c.field).join
  | .absent => return !(← (o.flags.lookup c.field).join)
  | .highest | .lowest =>
    let rows ← (values options c.field).mapM id
    let x ← (o.measures.lookup c.field).join
    return if c.test == .highest then rows.all (· ≤ x) else rows.all (x ≤ ·)
  | .atLeast | .atMost | .above | .below =>
    let v ← (o.measures.lookup c.field).join
    let bound ← settings.limits.lookup (← c.limit)
    return if c.test == .atLeast then decide (v ≥ bound)
      else if c.test == .atMost then decide (v ≤ bound)
      else if c.test == .above then decide (v > bound) else decide (v < bound)

/-- For a conjunction, a known violation suffices to fail it. All conditions
    must be known to pass it. An empty criterion never recommends an action. -/
def meets (tests : List (Option Bool)) : Option Bool :=
  if tests.contains (some false) then some false
  else if tests.isEmpty || tests.contains none then none else some true

structure Comparison where
  name : String
  group : String
  gate : Gate
  active : List Criterion
  checks : List (String × List (Option Bool))
  values : List (String × Option Bool)
  selected : Option String
  supported : Names
  deriving ToJson

def select (keys : Names) (xs : List (String × Option Bool)) : Option String :=
  chooseByRequirement keys fun k => (xs.lookup k).join

theorem selectedPasses {keys : Names} {xs : List (String × Option Bool)} {k : String}
    (h : select keys xs = some k) : (xs.lookup k).join = some true :=
  chosen_satisfies (satisfies := fun x => (xs.lookup x).join) h

theorem unknownRival {keys : Names} {xs : List (String × Option Bool)} {k rival : String}
    (offered : rival ∈ keys) (different : rival ≠ k) (gap : (xs.lookup rival).join = none) :
    select keys xs ≠ some k := by
  intro h
  have bad := rivals_violate (satisfies := fun a => (xs.lookup a).join) h offered different
  simp [gap] at bad

/-- A fully observed contrast may narrow a larger menu without breaking
    a tie among the best options. Equal or incomplete comparisons do not
    give a direction. The binary case uses chooseByRequirement as before. -/
def contrast (xs : List (String × Option Bool)) : Names :=
  if xs.any (·.2.isNone) || !xs.any (·.2 == some false) then []
  else (xs.filter (·.2 == some true)).map Prod.fst

theorem gapAbstains (xs : List (String × Option Bool)) (k : String) (h : (k,none) ∈ xs) :
    contrast xs = [] := by
  have missing : xs.any (·.2.isNone) := List.any_eq_true.mpr ⟨(k, none), h, rfl⟩
  simp [contrast,missing]

def applyRule (options : List Alternative) (settings : Settings) (facts : Names)
    (r : Rule) : Comparison :=
  let tests := if r.gate.enabled facts then r.criteria.filter (·.gate.enabled facts) else []
  let checks := options.map fun o => (o.key,tests.map fun c => checkOne options settings c o)
  let results := checks.map fun x => (x.1,meets x.2)
  let selected := select (options.map (·.key)) results
  let supported := if options.length == 2 then selected.toList else contrast results
  ⟨r.name,r.group,r.gate,tests,checks,results,selected,supported⟩

/-- Binding requirements precede every preference. A failure excludes that
    option. Any remaining gap suspends a recommendation, including when the
    only remaining option has unknown eligibility. -/
structure Eligibility where
  active : List Criterion
  checks : List (String × List (Option Bool))
  values : List (String × Option Bool)
  possible : Names
  pending : Names
  deriving ToJson

def admissible (xs : List (String × Option Bool)) : Names :=
  (xs.filter (·.2 != some false)).map Prod.fst

theorem noViolation {xs : List (String × Option Bool)} {k : String}
    (h : k ∈ admissible xs) : ∃ v, (k,v) ∈ xs ∧ v ≠ some false := by
  simp [admissible] at h
  exact h

def eligibility (options : List Alternative) (p : Settings) (facts : Names)
    (requirements : List Criterion) : Eligibility :=
  let active := requirements.filter (·.gate.enabled facts)
  let checks := options.map fun o => (o.key,active.map fun c => checkOne options p c o)
  let results := checks.map fun x => (x.1,if active.isEmpty then some true else meets x.2)
  ⟨active,checks,results,admissible results,(results.filter (·.2.isNone)).map Prod.fst⟩

def Eligibility.stop (e : Eligibility) : Option Priority.Result :=
  if e.possible.isEmpty then some ⟨"unavailable",[],[]⟩
  else if !e.pending.isEmpty then some ⟨"incomplete",[],e.possible⟩
  else if e.possible.length == 1 then some ⟨"required",[],e.possible⟩
  else none

def first : List Votes → Votes
  | [] => []
  | [] :: tail => first tail
  | group :: _ => group

theorem tieStops (a b : Priority.Reason) (vs : Votes) (rest : List Votes) :
    first ((a :: b :: vs) :: rest) = a :: b :: vs := rfl

def sameDirection (rs : Votes) : Bool := (rs.map (·.supports)).eraseDups.length == 1

def combine (op : Combine) (groups : List Votes) (revisable : Names := []) : Votes :=
  match op with
  | .collect => groups.flatten
  | .first => first groups
  | .agree =>
    if groups.all (!·.isEmpty) && sameDirection groups.flatten then groups.flatten else []
  | .confirm => match groups with
    | [a,b] => if sameDirection a then a.filter (fun r => b.any (·.supports == r.supports)) else []
    | _ => []
  | .extend => match groups with
    | [a,b] => if a.all (fun r => revisable.contains r.name) then a ++ b else a
    | _ => []

theorem noReplacement (a b : Votes) (allowed : Names) (r : Priority.Reason)
    (h : r ∈ a) : r ∈ combine .extend [a,b] allowed := by
  simp only [combine]
  split
  · exact List.mem_append_left b h
  · exact h

def resolve (keys : Names) (rs : Votes) (edges : List Priority.Edge) : Priority.Result :=
  if keys.length == 2 then Priority.resolve keys rs edges
  else
    let ns := (rs.map (·.name)).eraseDups
    let top := Priority.leaders ns edges
    let kept := keys.filter fun k => rs.any fun r => r.supports == k && top.contains r.name
    if !Priority.acyclic ns edges then ⟨"cycle",[],[]⟩
    else if rs.isEmpty then ⟨"noReason",[],keys⟩
    else
      let shared := top.all fun reason =>
        kept.all fun k => rs.any fun r => r.name == reason && r.supports == k
      ⟨if kept.length == 1 then "single" else if shared then "tie" else "conflict",top,kept⟩

structure Stage where
  name : String
  enabled : Bool
  used : Names
  removed : Names
  reasons : Votes
  order : List Priority.Edge
  result : Priority.Result
  deriving ToJson

def applyStep (keys facts : Names) (d : Derived) (groups : List (String × Votes))
    (s : Step) : Stage :=
  let inputs := s.inputs.map fun k => (k, (groups.lookup k).getD [])
  let available := inputs.filter (!·.2.isEmpty)
  let enabled := s.gate.enabled facts
  let assembled := if enabled then combine s.op (inputs.map Prod.snd) s.revisable else []
  let blocked := (s.drop.filter (·.gate.enabled facts)).flatMap (·.names)
  let allow := fun r : Priority.Reason =>
    (s.only.isEmpty || s.only.contains r.name) && !blocked.contains r.name
  let chosen := (assembled.filter allow).eraseDups
  let removed := ((assembled.filter (!allow ·)).map (·.name)).eraseDups
  let edges := if s.ordered then
    ((d.claims.filter (Priority.admissible chosen)).map fun c => (c.first,c.second)).eraseDups else []
  let used := if !enabled then [] else
    (match s.op, inputs with
    | .first, _ => available.take 1
    | .extend, [a,_] => if a.2.all (fun r => s.revisable.contains r.name) then available else [a]
    | _, _ => available).map Prod.fst
  ⟨s.name,enabled,used,removed,chosen,edges,resolve keys chosen edges⟩

structure Trace where
  facts : Names
  eligibility : Eligibility
  comparisons : List Comparison
  stages : List Stage
  outputs : List Stage
  deriving ToJson

def unique (xs : Names) : Bool :=
  xs.all (fun x => !x.trimAscii.isEmpty) && xs.eraseDups == xs

def Gate.valid (g : Gate) (known : Names) : Bool :=
  unique g.all && unique g.unlessPresent && g.any.all (fun row => !row.isEmpty && unique row) &&
  (g.all ++ g.any.flatten ++ g.unlessPresent).all known.contains

def validCriterion (model : Model) (known : Names) (t : Criterion) : Bool :=
  t.gate.valid known && match t.test with
  | .present | .absent => model.flags.contains t.field && t.limit.isNone
  | .highest | .lowest => model.measures.contains t.field && t.limit.isNone
  | _ => model.measures.contains t.field && t.limit.any model.limits.contains

/-- Reject missing inputs and forward references in a model before it runs.
    Option fields may be unknown, while parameter values must be specified. -/
def validate (m : Model) (p : Settings) (s : Situation) (d : Derived) : Except String Unit := do
  let keys := s.options.map (·.key)
  unless keys.length ≥ 2 && unique keys do throw "need distinct options"
  unless unique m.facts && unique (m.flags ++ m.measures) && unique (m.switches ++ m.limits) &&
      m.facts.all (fun n => !n.startsWith "@") do throw "duplicate or reserved property"
  let switches := p.switches.map Prod.fst
  let limits := p.limits.map Prod.fst
  unless unique switches && unique limits && switches.all m.switches.contains && m.switches.all switches.contains &&
    limits.all m.limits.contains && m.limits.all limits.contains do throw "unbound parameter"
  unless s.evidence.all (fun x => m.facts.contains x.fact) do throw "unknown observation"
  for o in s.options do
    let bs := o.flags.map Prod.fst
    let ns := o.measures.map Prod.fst
    unless unique (bs ++ ns) && bs.all m.flags.contains && ns.all m.measures.contains do
      throw "invalid option properties"
  let mut known := m.facts ++ m.switches.map ("@" ++ ·)
  for x in m.definitions do
    unless x.gate.valid known && !x.name.trimAscii.isEmpty && !x.name.startsWith "@" &&
        !known.contains x.name do throw ("invalid definition " ++ x.name)
    known := x.name :: known
  unless m.requirements.all (validCriterion m known) do throw "invalid requirement"
  let seeds := d.groups.map Prod.fst
  unless unique seeds && d.groups.all (fun row => row.2.all (fun v => keys.contains v.supports &&
      !v.name.trimAscii.isEmpty)) do throw "invalid library projection"
  unless m.families.all (fun f => !f.bindings.isEmpty && f.bindings.eraseDups == f.bindings) do
    throw "empty or duplicate binding"
  let rules := m.comparisons
  unless unique m.externalReasons && (m.externalReasons.isEmpty || !seeds.isEmpty) do
    throw "invalid external reason vocabulary"
  let reasons := m.externalReasons ++ rules.map (·.name)
  unless d.claims.all (fun c => reasons.contains c.first && reasons.contains c.second && c.first != c.second) do
    throw "unknown or repeated priority endpoint"
  let mut ids := seeds ++ (rules.map (·.group)).eraseDups
  unless unique ids do throw "invalid group"
  for r in rules do
    unless !r.name.trimAscii.isEmpty && r.gate.valid known && !r.criteria.isEmpty &&
      r.criteria.all (validCriterion m known) do throw ("invalid comparison " ++ r.name)
  for t in m.steps do
    unless !t.name.trimAscii.isEmpty && !ids.contains t.name && !t.inputs.isEmpty &&
      unique t.inputs && t.inputs.all ids.contains && t.gate.valid known && unique t.only &&
      (t.only ++ t.revisable ++ t.drop.flatMap (·.names)).all reasons.contains &&
      unique t.revisable && t.drop.all (fun x => !x.names.isEmpty && unique x.names && x.gate.valid known) &&
      ((t.op != .confirm && t.op != .extend) || t.inputs.length == 2) &&
      (t.op == .extend || t.revisable.isEmpty) do throw ("invalid step " ++ t.name)
    ids := t.name :: ids
  unless !m.outputs.isEmpty && unique m.outputs && m.outputs.all (m.steps.map (·.name)).contains do
    throw "invalid outputs"

def run (m : Model) (p : Settings) (s : Situation) (d : Derived := {}) : Except String Trace := do
  validate m p s d
  let parameters := (p.switches.filter Prod.snd).map fun x => "@" ++ x.1
  let facts := derive (prior s.evidence ++ parameters) m.definitions
  let feasible := eligibility s.options p facts m.requirements
  if let some result := feasible.stop then
    let stages := m.outputs.map fun name => Stage.mk name false [] [] [] [] result
    return ⟨facts,feasible,[],stages,stages⟩
  let options := s.options.filter (fun o => feasible.possible.contains o.key)
  let comparisons := m.comparisons.map (applyRule options p facts)
  let mut groups := d.groups.map fun g => (g.1, g.2.filter (fun r => feasible.possible.contains r.supports))
  for id in (comparisons.map (·.group)).eraseDups do
    let entries := (comparisons.filter (·.group == id)).flatMap fun c =>
      c.supported.map fun k => Priority.Reason.mk c.name k
    groups := (id,entries.eraseDups) :: groups
  let mut stages := #[]
  for step in m.steps do
    let stage := applyStep feasible.possible facts d groups step
    if ["cycle","invalid"].contains stage.result.state then throw ("invalid ordering in " ++ step.name)
    stages := stages.push stage
    -- Keep every rival in the trace. Only valid leaders can feed the next step.
    let survivors := stage.reasons.filter fun r => stage.result.first.contains r.name
    groups := (stage.name,survivors) :: groups
  let steps := stages.toList
  let outputs := m.outputs.filterMap fun name => steps.find? (·.name == name)
  return ⟨facts,feasible,comparisons,steps,outputs⟩

end DecisionDSL.Properties
