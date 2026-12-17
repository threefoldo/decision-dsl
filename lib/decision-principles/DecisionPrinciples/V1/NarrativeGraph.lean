import DecisionPrinciples.V1

/-!
# NarrativeGraph: Connecting Visible Story Facts Through Common-Sense Rules

Models a narrative decision as a complete narrative graph rather than a flat
option-comparison table:

1. **Visible dots (`storyFact`)**: atomic propositions grounded directly in the
   source text, tagged with `phase` (`before`, `decision`, `after`) and `source`.
2. **Reusable 1-hop rules (`Rule`)**: pattern-matched world-knowledge,
   common-sense, behavioral, and retrospective-coherence rules with zero case IDs
   or story-specific prose.
3. **Invisible dots (`worldKnowledge`, `commonSense`, `derived`)**: intermediate
   nodes materialized step-by-step by deterministic forward chaining (`derive`),
   preserving the full derivation DAG (`Step`) and depth.
4. **Explicit bridge hypotheses (`hypothesis`)**: candidate assumptions supplied
   separately to close genuine story gaps—never injected silently by rules.

Formal guarantees (machine-checked, zero `sorry`, zero custom axioms):
- `phase_filter_sound`: pre-choice rules (`maxPhase = .before`) cannot read
  `decision` or `after` nodes (e.g., later outcomes like "no regrets").
- `derive_preserves_seed`: forward chaining never drops or overwrites extracted
  story facts.
- `no_silent_hypothesis`: rules cannot fabricate `.hypothesis` nodes when none
  are explicitly supplied in the seed.
-/
namespace DecisionDSL.NarrativeGraph
open Lean

/-- Temporal phase of a story fact or derivation. -/
inductive Phase where
  | before
  | decision
  | after
  deriving DecidableEq, Repr, FromJson, ToJson

def Phase.rank : Phase → Nat
  | .before => 0
  | .decision => 1
  | .after => 2

def Phase.le (a b : Phase) : Bool :=
  a.rank ≤ b.rank

def Phase.max (a b : Phase) : Phase :=
  if a.rank ≥ b.rank then a else b

/-- Epistemic origin of a dot in the narrative graph. -/
inductive NodeKind where
  | storyFact
  | worldKnowledge
  | commonSense
  | derived
  | hypothesis
  deriving DecidableEq, Repr, FromJson, ToJson

/-- Atomic proposition `pred(arg1, arg2, ...)`.
    Arguments starting with `"?"` act as pattern variables inside rules. -/
structure Atom where
  pred : String
  args : List String := []
  deriving DecidableEq, Repr, FromJson, ToJson

def Atom.render (a : Atom) : String :=
  if a.args.isEmpty then a.pred
  else s!"{a.pred}({String.intercalate ", " a.args})"

/-- A dot in the narrative graph with explicit provenance, phase, and derivation depth. -/
structure Node where
  atom : Atom
  kind : NodeKind
  phase : Phase := .before
  source : String := ""
  depth : Nat := 0
  deriving DecidableEq, Repr, FromJson, ToJson

/-- One reusable, single-hop inference rule. -/
structure Rule where
  id : String
  layer : NodeKind
  maxPhase : Phase := .before
  summary : String := ""
  premises : List Atom
  conclusions : List Atom
  deriving DecidableEq, Repr, FromJson, ToJson

/-- A recorded 1-hop derivation edge in the narrative graph. -/
structure Step where
  ruleId : String
  layer : NodeKind
  maxPhase : Phase
  premises : List Atom
  conclusion : Atom
  deriving DecidableEq, Repr, FromJson, ToJson

/-- Complete derived narrative graph: all visible + invisible dots and every derivation step. -/
structure Graph where
  nodes : List Node
  steps : List Step := []
  deriving DecidableEq, Repr, FromJson, ToJson

/-! ## Pattern Matching & Substitution -/

abbrev Env := List (String × String)

def isVar (s : String) : Bool :=
  s.startsWith "?"

def matchArgs (env : Env) : List String → List String → Option Env
  | [], [] => some env
  | p :: ps, v :: vs =>
    if isVar p then
      match env.lookup p with
      | some bound => if bound == v then matchArgs env ps vs else none
      | none => matchArgs ((p, v) :: env) ps vs
    else
      if p == v then matchArgs env ps vs else none
  | _, _ => none

def matchAtom (env : Env) (pat fact : Atom) : Option Env :=
  if pat.pred == fact.pred then matchArgs env pat.args fact.args else none

def substArg (env : Env) (s : String) : String :=
  if isVar s then (env.lookup s).getD s else s

def substAtom (env : Env) (pat : Atom) : Atom :=
  ⟨pat.pred, pat.args.map (substArg env)⟩

/-- Only nodes at or before `rule.maxPhase` are visible to `rule`. -/
def eligibleNodes (maxPhase : Phase) (nodes : List Node) : List Node :=
  nodes.filter fun n => Phase.le n.phase maxPhase

/-- Find all variable bindings + matched nodes that satisfy every premise pattern. -/
def matchPremises (pool : List Node) : List Atom → Env → List Node → List (Env × List Node)
  | [], env, matched => [(env, matched.reverse)]
  | pat :: rest, env, matched =>
    pool.flatMap fun n =>
      match matchAtom env pat n.atom with
      | some env' => matchPremises pool rest env' (n :: matched)
      | none => []

def maxPhaseOf : List Node → Phase
  | [] => .before
  | n :: ns => ns.foldl (fun acc x => Phase.max acc x.phase) n.phase

def maxDepthOf : List Node → Nat
  | [] => 0
  | n :: ns => ns.foldl (fun acc x => Nat.max acc x.depth) n.depth

/-! ## Forward-Chaining Closure (Materializing Invisible Dots) -/

def addNodeIfNew (nodes : List Node) (cand : Node) : List Node :=
  if nodes.any (fun n => n.atom == cand.atom) then nodes else nodes ++ [cand]

def addStepIfNew (steps : List Step) (st : Step) : List Step :=
  if steps.contains st then steps else steps ++ [st]

def fireRule (r : Rule) (g : Graph) : Graph :=
  if r.layer == .storyFact || r.layer == .hypothesis || r.premises.isEmpty then g
  else
    let pool := eligibleNodes r.maxPhase g.nodes
    let bindings := matchPremises pool r.premises [] []
    bindings.foldl (fun acc (env, matched) =>
      let premAtoms := matched.map (·.atom)
      let pPhase := maxPhaseOf matched
      let pDepth := maxDepthOf matched + 1
      r.conclusions.foldl (fun acc2 cPat =>
        let cAtom := substAtom env cPat
        let cNode : Node := ⟨cAtom, r.layer, pPhase, r.id, pDepth⟩
        let cStep : Step := ⟨r.id, r.layer, r.maxPhase, premAtoms, cAtom⟩
        ⟨addNodeIfNew acc2.nodes cNode, addStepIfNew acc2.steps cStep⟩
      ) acc
    ) g

def stepAll (rules : List Rule) (g : Graph) : Graph :=
  rules.foldl (fun acc r => fireRule r acc) g

def deriveLoop (rules : List Rule) : Nat → Graph → Graph
  | 0, g => g
  | n + 1, g =>
    let g' := stepAll rules g
    if g'.nodes.length == g.nodes.length && g'.steps.length == g.steps.length then g'
    else deriveLoop rules n g'

/-- Deterministic bounded forward-chaining closure from visible story dots (+ optional hypotheses). -/
def derive (rules : List Rule) (seed : List Node) (maxRounds : Nat := 12) : Graph :=
  deriveLoop rules maxRounds ⟨seed, []⟩

/-! ## Graph Inspection, Path Tracing & Story Coverage Audit -/

def nodesByKind (g : Graph) (k : NodeKind) : List Node :=
  g.nodes.filter (·.kind == k)

def invisibleDots (g : Graph) : List Node :=
  g.nodes.filter fun n =>
    n.kind == .worldKnowledge || n.kind == .commonSense || n.kind == .derived

/-- Invisible dots actually materialized by firing rules (`depth > 0`),
    excluding unused background entries from a shared declarative knowledge base. -/
def materializedDots (g : Graph) : List Node :=
  g.nodes.filter fun n =>
    n.depth > 0 && (n.kind == .worldKnowledge || n.kind == .commonSense || n.kind == .derived)

/-- True when `actual_action(p, a)` has at least one derived `pro_reason`,
    zero `con_reason`s against `a`, and does not avoid another action currently in `tension`. -/
def isUnopposedAction (g : Graph) : Bool :=
  g.nodes.any fun n =>
    match n.atom with
    | ⟨"actual_action", [p, a]⟩ =>
      let hasPro := g.nodes.any fun x =>
        match x.atom with
        | ⟨"pro_reason", [p', a', _]⟩ => p' == p && a' == a
        | _ => false
      let hasCon := g.nodes.any fun x =>
        match x.atom with
        | ⟨"con_reason", [p', a', _]⟩ => p' == p && a' == a
        | _ => false
      let opposesTension := g.nodes.any fun x =>
        match x.atom with
        | ⟨"avoids", [a', other]⟩ =>
          a' == a && g.nodes.any fun t =>
            match t.atom with
            | ⟨"tension", [p', o', _, _]⟩ => p' == p && o' == other
            | _ => false
        | _ => false
      hasPro && !hasCon && !opposesTension
    | _ => false

def hasAtom (g : Graph) (a : Atom) : Bool :=
  g.nodes.any (·.atom == a)

def stepsTo (g : Graph) (a : Atom) : List Step :=
  g.steps.filter (·.conclusion == a)

/-- Collect all derivation steps in the backward proof cone of `target` (in forward order). -/
def traceCone (g : Graph) (target : Atom) (fuel : Nat := 12) : List Step :=
  let rec go : Nat → List Atom → List Step → List Step
    | 0, _, acc => acc
    | n + 1, frontier, acc =>
      let incoming := frontier.flatMap (stepsTo g)
      let fresh := incoming.filter fun s => !acc.contains s
      if fresh.isEmpty then acc
      else
        let nextFrontier := (fresh.flatMap (·.premises)).eraseDups
        go n nextFrontier (fresh ++ acc)
  (go fuel [target] []).eraseDups

/-- Check whether a story dot (e.g. `initial_plan`, `actual_action`, `later_feeling`)
    is explained or linked by a derived `explains(tag, ...)` or `coherent(tag, ...)` node. -/
def storyLinksFor (g : Graph) (tag : String) : List Atom :=
  g.nodes.filterMap fun n =>
    if (n.atom.pred == "explains" || n.atom.pred == "coherent") &&
       n.atom.args.head? == some tag then
      some n.atom
    else none

structure CoverageReport where
  visibleCount : Nat
  invisibleCount : Nat
  hypothesisCount : Nat
  stepCount : Nat
  connected : List String
  unconnected : List String
  deriving DecidableEq, Repr, FromJson, ToJson

def isStoryTagConnected (g : Graph) (t : String) : Bool :=
  !(storyLinksFor g t).isEmpty || (t == "actual_action" && isUnopposedAction g)

def auditCoverage (g : Graph) (storyTags : List String) : CoverageReport :=
  let conn := storyTags.filter (isStoryTagConnected g)
  let unconn := storyTags.filter fun t => !isStoryTagConnected g t
  { visibleCount := (nodesByKind g .storyFact).length
    invisibleCount := (materializedDots g).length
    hypothesisCount := (nodesByKind g .hypothesis).length
    stepCount := g.steps.length
    connected := conn
    unconnected := unconn }

/-! ## Universal O(1) Reasoning Rules (Fixed, Domain-Free, Case-Independent)

These 18 rules compress general practical reasoning across domains. They never
reference any specific holiday, food, charity, person, or case ID—and their
count stays constant as new cases and domains are added. Domain knowledge lives
separately as declarative `.worldKnowledge` facts (`instance_of`, `norm_of`,
`promotes`, `harms`, `imposes_cost`). -/

def universalRules : List Rule := [
  -- 1. Declarative ontology & property inheritance (4 rules)
  { id := "u_category_norm", layer := .commonSense, maxPhase := .before,
    summary := "An occasion inherits the cultural or social norms of its category.",
    premises := [
      ⟨"occasion", ["?x"]⟩,
      ⟨"instance_of", ["?x", "?cat"]⟩,
      ⟨"norm_of", ["?cat", "?norm"]⟩
    ],
    conclusions := [⟨"active_norm", ["?x", "?norm"]⟩] },
  { id := "u_category_promotes", layer := .commonSense, maxPhase := .before,
    summary := "An option inherits the goals promoted by its category.",
    premises := [
      ⟨"option", ["?a"]⟩,
      ⟨"instance_of", ["?a", "?cat"]⟩,
      ⟨"promotes", ["?cat", "?g"]⟩
    ],
    conclusions := [⟨"promotes", ["?a", "?g"]⟩] },
  { id := "u_category_harms", layer := .commonSense, maxPhase := .before,
    summary := "An option inherits the goals harmed by its category.",
    premises := [
      ⟨"option", ["?a"]⟩,
      ⟨"instance_of", ["?a", "?cat"]⟩,
      ⟨"harms", ["?cat", "?g"]⟩
    ],
    conclusions := [⟨"harms", ["?a", "?g"]⟩] },
  { id := "u_property_cost", layer := .commonSense, maxPhase := .before,
    summary := "An option inherits the effort or burden imposed by its properties.",
    premises := [
      ⟨"option", ["?a"]⟩,
      ⟨"has_property", ["?a", "?prop"]⟩,
      ⟨"imposes_cost", ["?prop", "?cost"]⟩
    ],
    conclusions := [⟨"has_cost", ["?a", "?cost"]⟩] },

  -- 2. Universal motivational reasoning (6 rules)
  { id := "u_norm_expects", layer := .derived, maxPhase := .before,
    summary := "An active norm makes an action that fulfills it expected behavior.",
    premises := [
      ⟨"actor", ["?p"]⟩,
      ⟨"active_norm", ["?x", "?norm"]⟩,
      ⟨"fulfills", ["?a", "?norm"]⟩
    ],
    conclusions := [⟨"expected_behavior", ["?p", "?a", "?norm"]⟩] },
  { id := "u_expectation_motivates", layer := .derived, maxPhase := .before,
    summary := "Expected behavior generates a normative pro-reason for that action.",
    premises := [⟨"expected_behavior", ["?p", "?a", "?norm"]⟩],
    conclusions := [⟨"pro_reason", ["?p", "?a", "?norm"]⟩] },
  { id := "u_goal_promotes", layer := .derived, maxPhase := .before,
    summary := "An option that promotes an active goal generates a pro-reason.",
    premises := [⟨"has_goal", ["?p", "?g"]⟩, ⟨"promotes", ["?a", "?g"]⟩],
    conclusions := [⟨"pro_reason", ["?p", "?a", "?g"]⟩] },
  { id := "u_goal_harms", layer := .derived, maxPhase := .before,
    summary := "An option that harms an active goal generates a con-reason.",
    premises := [⟨"has_goal", ["?p", "?g"]⟩, ⟨"harms", ["?a", "?g"]⟩],
    conclusions := [⟨"con_reason", ["?p", "?a", "?g"]⟩] },
  { id := "u_cost_deters", layer := .derived, maxPhase := .before,
    summary := "A cost deters the costly option and provides a pro-reason for an option avoiding it.",
    premises := [
      ⟨"actor", ["?p"]⟩,
      ⟨"has_cost", ["?a", "?cost"]⟩,
      ⟨"avoids", ["?b", "?a"]⟩
    ],
    conclusions := [
      ⟨"con_reason", ["?p", "?a", "?cost"]⟩,
      ⟨"pro_reason", ["?p", "?b", "?cost"]⟩
    ] },
  { id := "u_unmet_prereq", layer := .derived, maxPhase := .before,
    summary := "An unmet prerequisite deters acting now and favors the option that avoids acting.",
    premises := [
      ⟨"requires_before", ["?p", "?a", "?cond"]⟩,
      ⟨"unmet", ["?p", "?cond"]⟩,
      ⟨"avoids", ["?b", "?a"]⟩
    ],
    conclusions := [
      ⟨"con_reason", ["?p", "?a", "?cond"]⟩,
      ⟨"pro_reason", ["?p", "?b", "?cond"]⟩
    ] },

  -- 3. Universal structural combination (2 rules)
  { id := "u_competing_forces", layer := .derived, maxPhase := .before,
    summary := "Opposing pro- and con-reasons on an option create motivational tension.",
    premises := [
      ⟨"pro_reason", ["?p", "?a", "?r_pro"]⟩,
      ⟨"con_reason", ["?p", "?a", "?r_con"]⟩
    ],
    conclusions := [⟨"tension", ["?p", "?a", "?r_pro", "?r_con"]⟩] },
  { id := "u_blocked_substitute", layer := .derived, maxPhase := .before,
    summary := "When a goal-serving option is blocked, a feasible goal-serving substitute is forced.",
    premises := [
      ⟨"has_goal", ["?p", "?g"]⟩,
      ⟨"promotes", ["?orig", "?g"]⟩,
      ⟨"blocked", ["?p", "?orig"]⟩,
      ⟨"promotes", ["?sub", "?g"]⟩,
      ⟨"feasible", ["?p", "?sub"]⟩
    ],
    conclusions := [⟨"forced_substitute", ["?p", "?sub", "?orig", "?g"]⟩] },

  -- 4. Universal phase-gated story-event connection (6 rules)
  { id := "u_connect_initial_plan", layer := .derived, maxPhase := .before,
    summary := "A pro-reason for the initial plan connects that pre-choice baseline.",
    premises := [⟨"initial_plan", ["?p", "?b"]⟩, ⟨"pro_reason", ["?p", "?b", "?r"]⟩],
    conclusions := [⟨"explains", ["initial_plan", "?b", "?r"]⟩] },
  { id := "u_connect_substitute", layer := .derived, maxPhase := .decision,
    summary := "A forced feasible substitute directly connects the chosen action.",
    premises := [
      ⟨"forced_substitute", ["?p", "?sub", "?orig", "?g"]⟩,
      ⟨"actual_action", ["?p", "?sub"]⟩
    ],
    conclusions := [⟨"explains", ["actual_action", "?sub", "?g"]⟩] },
  { id := "u_connect_action_precedence", layer := .derived, maxPhase := .decision,
    summary := "Under tension, pro_reason outweighing con_reason connects taking the action.",
    premises := [
      ⟨"tension", ["?p", "?a", "?r_pro", "?r_con"]⟩,
      ⟨"actual_action", ["?p", "?a"]⟩,
      ⟨"outweighs", ["?p", "?r_pro", "?r_con"]⟩
    ],
    conclusions := [⟨"explains", ["actual_action", "?a", "?r_pro"]⟩] },
  { id := "u_connect_avoid_precedence", layer := .derived, maxPhase := .decision,
    summary := "Under tension, con_reason outweighing pro_reason connects choosing the avoidance option.",
    premises := [
      ⟨"tension", ["?p", "?a", "?r_pro", "?r_con"]⟩,
      ⟨"avoids", ["?b", "?a"]⟩,
      ⟨"actual_action", ["?p", "?b"]⟩,
      ⟨"outweighs", ["?p", "?r_con", "?r_pro"]⟩
    ],
    conclusions := [⟨"explains", ["actual_action", "?b", "?r_con"]⟩] },
  { id := "u_connect_reversal", layer := .derived, maxPhase := .decision,
    summary := "A salience shift toward a pro-reason connects reversing an initial plan.",
    premises := [
      ⟨"initial_plan", ["?p", "?b"]⟩,
      ⟨"changed_mind", ["?p", "?b", "?a"]⟩,
      ⟨"pro_reason", ["?p", "?a", "?r"]⟩,
      ⟨"salience_shift", ["?p", "?r"]⟩
    ],
    conclusions := [⟨"explains", ["changed_mind", "?a", "?r"]⟩] },
  { id := "u_connect_outcome", layer := .derived, maxPhase := .after,
    summary := "Acting on a valued pro-reason is retrospectively coherent with a positive feeling.",
    premises := [
      ⟨"actual_action", ["?p", "?a"]⟩,
      ⟨"pro_reason", ["?p", "?a", "?r"]⟩,
      ⟨"later_feeling", ["?p", "?feel"]⟩,
      ⟨"instance_of", ["?feel", "positive_feeling"]⟩
    ],
    conclusions := [⟨"coherent", ["later_feeling", "?feel", "?r"]⟩] }
]

/-- Run universal forward chaining combining a declarative world-knowledge base with story dots. -/
def deriveUniversal (kb story : List Node) (maxRounds : Nat := 12) : Graph :=
  derive universalRules (kb ++ story) maxRounds

/-! ## Formal Guarantees (Machine-Checked, Zero `sorry`, Zero Custom Axioms) -/

/-- 1. Phase / Cutoff Soundness:
    A node with phase strictly after `maxPhase` (for instance, a `.decision` or `.after`
    node when `maxPhase = .before`) is excluded from `eligibleNodes`. -/
theorem eligibleNodes_excludes_later (maxPhase : Phase) (n : Node) (ns : List Node)
    (h : Phase.le n.phase maxPhase = false) :
    eligibleNodes maxPhase (n :: ns) = eligibleNodes maxPhase ns := by
  simp [eligibleNodes, h]

/-- In particular, an `.after` outcome (such as "no regrets") can never enter a `.before` rule. -/
theorem after_excluded_from_before (n : Node) (ns : List Node) (h : n.phase = .after) :
    eligibleNodes .before (n :: ns) = eligibleNodes .before ns := by
  apply eligibleNodes_excludes_later
  simp [h, Phase.le, Phase.rank]

/-- A `.decision` fact can never enter a `.before` causal/common-sense rule. -/
theorem decision_excluded_from_before (n : Node) (ns : List Node) (h : n.phase = .decision) :
    eligibleNodes .before (n :: ns) = eligibleNodes .before ns := by
  apply eligibleNodes_excludes_later
  simp [h, Phase.le, Phase.rank]

/-- 2. Preservation of Visible Story Facts:
    `addNodeIfNew` never removes any existing node. -/
theorem mem_addNodeIfNew {nodes : List Node} {x cand : Node} (hx : x ∈ nodes) :
    x ∈ addNodeIfNew nodes cand := by
  unfold addNodeIfNew
  split
  · exact hx
  · exact List.mem_append_left [cand] hx

private theorem mem_foldl_conclusions (r : Rule) (env : Env) (pPhase : Phase) (pDepth : Nat)
    (premAtoms : List Atom) (cs : List Atom) (g : Graph) (x : Node) (hx : x ∈ g.nodes) :
    x ∈ (cs.foldl (fun acc2 cPat =>
      let cAtom := substAtom env cPat
      let cNode : Node := ⟨cAtom, r.layer, pPhase, r.id, pDepth⟩
      let cStep : Step := ⟨r.id, r.layer, r.maxPhase, premAtoms, cAtom⟩
      ⟨addNodeIfNew acc2.nodes cNode, addStepIfNew acc2.steps cStep⟩) g).nodes := by
  induction cs generalizing g with
  | nil => exact hx
  | cons c rest ih =>
    apply ih
    exact mem_addNodeIfNew hx

private theorem mem_foldl_bindings (r : Rule) (bs : List (Env × List Node)) (g : Graph)
    (x : Node) (hx : x ∈ g.nodes) :
    x ∈ (bs.foldl (fun acc pair =>
      let premAtoms := pair.2.map (·.atom)
      let pPhase := maxPhaseOf pair.2
      let pDepth := maxDepthOf pair.2 + 1
      r.conclusions.foldl (fun acc2 cPat =>
        let cAtom := substAtom pair.1 cPat
        let cNode : Node := ⟨cAtom, r.layer, pPhase, r.id, pDepth⟩
        let cStep : Step := ⟨r.id, r.layer, r.maxPhase, premAtoms, cAtom⟩
        ⟨addNodeIfNew acc2.nodes cNode, addStepIfNew acc2.steps cStep⟩) acc) g).nodes := by
  induction bs generalizing g with
  | nil => exact hx
  | cons b rest ih =>
    apply ih
    exact mem_foldl_conclusions r b.1 (maxPhaseOf b.2) (maxDepthOf b.2 + 1)
      (b.2.map (·.atom)) r.conclusions g x hx

theorem mem_fireRule {r : Rule} {g : Graph} {x : Node} (hx : x ∈ g.nodes) :
    x ∈ (fireRule r g).nodes := by
  unfold fireRule
  split
  · exact hx
  · exact mem_foldl_bindings r _ g x hx

theorem mem_stepAll {rules : List Rule} {g : Graph} {x : Node} (hx : x ∈ g.nodes) :
    x ∈ (stepAll rules g).nodes := by
  unfold stepAll
  induction rules generalizing g with
  | nil => exact hx
  | cons r rest ih =>
    apply ih
    exact mem_fireRule hx

theorem mem_deriveLoop {rules : List Rule} {n : Nat} {g : Graph} {x : Node} (hx : x ∈ g.nodes) :
    x ∈ (deriveLoop rules n g).nodes := by
  induction n generalizing g with
  | zero => exact hx
  | succ k ih =>
    unfold deriveLoop
    dsimp only
    split
    · exact mem_stepAll hx
    · exact ih (mem_stepAll hx)

/-- Every extracted story fact in `seed` is preserved verbatim in `(derive rules seed n).nodes`. -/
theorem derive_preserves_seed (rules : List Rule) (seed : List Node) (maxRounds : Nat)
    (x : Node) (hx : x ∈ seed) :
    x ∈ (derive rules seed maxRounds).nodes :=
  mem_deriveLoop hx

/-- 3. No Silent Hypotheses:
    Rules can never fabricate `.hypothesis` nodes; if `seed` contains no `.hypothesis` nodes,
    neither does `(derive rules seed n).nodes`. -/
private theorem addNodeIfNew_no_hyp {nodes : List Node} {cand : Node}
    (hnodes : ∀ n ∈ nodes, n.kind ≠ .hypothesis) (hcand : cand.kind ≠ .hypothesis) :
    ∀ n ∈ addNodeIfNew nodes cand, n.kind ≠ .hypothesis := by
  unfold addNodeIfNew
  split
  · exact hnodes
  · intro n hn
    rcases List.mem_append.mp hn with h1 | h2
    · exact hnodes n h1
    · rw [List.mem_singleton] at h2
      subst h2
      exact hcand

private theorem foldl_conclusions_no_hyp (r : Rule) (hr : r.layer ≠ .hypothesis)
    (env : Env) (pPhase : Phase) (pDepth : Nat) (premAtoms : List Atom)
    (cs : List Atom) (g : Graph) (hg : ∀ n ∈ g.nodes, n.kind ≠ .hypothesis) :
    ∀ n ∈ (cs.foldl (fun acc2 cPat =>
      let cAtom := substAtom env cPat
      let cNode : Node := ⟨cAtom, r.layer, pPhase, r.id, pDepth⟩
      let cStep : Step := ⟨r.id, r.layer, r.maxPhase, premAtoms, cAtom⟩
      ⟨addNodeIfNew acc2.nodes cNode, addStepIfNew acc2.steps cStep⟩) g).nodes,
      n.kind ≠ .hypothesis := by
  induction cs generalizing g with
  | nil => exact hg
  | cons c rest ih =>
    apply ih
    exact addNodeIfNew_no_hyp hg hr

private theorem foldl_bindings_no_hyp (r : Rule) (hr : r.layer ≠ .hypothesis)
    (bs : List (Env × List Node)) (g : Graph) (hg : ∀ n ∈ g.nodes, n.kind ≠ .hypothesis) :
    ∀ n ∈ (bs.foldl (fun acc pair =>
      let premAtoms := pair.2.map (·.atom)
      let pPhase := maxPhaseOf pair.2
      let pDepth := maxDepthOf pair.2 + 1
      r.conclusions.foldl (fun acc2 cPat =>
        let cAtom := substAtom pair.1 cPat
        let cNode : Node := ⟨cAtom, r.layer, pPhase, r.id, pDepth⟩
        let cStep : Step := ⟨r.id, r.layer, r.maxPhase, premAtoms, cAtom⟩
        ⟨addNodeIfNew acc2.nodes cNode, addStepIfNew acc2.steps cStep⟩) acc) g).nodes,
      n.kind ≠ .hypothesis := by
  induction bs generalizing g with
  | nil => exact hg
  | cons b rest ih =>
    apply ih
    exact foldl_conclusions_no_hyp r hr b.1 (maxPhaseOf b.2) (maxDepthOf b.2 + 1)
      (b.2.map (·.atom)) r.conclusions g hg

theorem fireRule_no_hyp (r : Rule) (g : Graph) (hg : ∀ n ∈ g.nodes, n.kind ≠ .hypothesis) :
    ∀ n ∈ (fireRule r g).nodes, n.kind ≠ .hypothesis := by
  unfold fireRule
  split
  · exact hg
  · rename_i hcond
    have hne : r.layer ≠ .hypothesis := by
      intro heq
      apply hcond
      simp [heq]
    exact foldl_bindings_no_hyp r hne _ g hg

theorem stepAll_no_hyp (rules : List Rule) (g : Graph)
    (hg : ∀ n ∈ g.nodes, n.kind ≠ .hypothesis) :
    ∀ n ∈ (stepAll rules g).nodes, n.kind ≠ .hypothesis := by
  unfold stepAll
  induction rules generalizing g with
  | nil => exact hg
  | cons r rest ih =>
    apply ih
    exact fireRule_no_hyp r g hg

theorem deriveLoop_no_hyp (rules : List Rule) (n : Nat) (g : Graph)
    (hg : ∀ x ∈ g.nodes, x.kind ≠ .hypothesis) :
    ∀ x ∈ (deriveLoop rules n g).nodes, x.kind ≠ .hypothesis := by
  induction n generalizing g with
  | zero => exact hg
  | succ k ih =>
    unfold deriveLoop
    dsimp only
    split
    · exact stepAll_no_hyp rules g hg
    · exact ih (stepAll rules g) (stepAll_no_hyp rules g hg)

/-- Without explicit `.hypothesis` nodes in `seed`, `derive` never introduces any hypothesis. -/
theorem no_silent_hypothesis (rules : List Rule) (seed : List Node) (maxRounds : Nat)
    (hseed : ∀ x ∈ seed, x.kind ≠ .hypothesis) :
    ∀ x ∈ (derive rules seed maxRounds).nodes, x.kind ≠ .hypothesis :=
  deriveLoop_no_hyp rules maxRounds ⟨seed, []⟩ hseed

end DecisionDSL.NarrativeGraph
