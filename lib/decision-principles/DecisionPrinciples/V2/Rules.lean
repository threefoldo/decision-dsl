import Lean

/-!
# DecisionDSL v2 — NarrativeGraph Universal Reasoning Engine

Models any narrative or dialogue decision as a complete narrative graph using a
strict three-way separation:

1. **Universal Reasoning Rules (`universalRules`, 18 fixed rules):**
   Compressed, domain-free practical reasoning principles (ontology inheritance,
   norms, goal-means, costs, unmet prerequisites, blocked substitutes, tension,
   and phase-gated story connections). Zero domain nouns or case IDs appear in
   any rule, and the rule count never grows with the number of cases.
2. **Declarative World Knowledge (`worldKB`):**
   Pure `.worldKnowledge` data triples (`instance_of`, `norm_of`, `promotes`,
   `harms`, `imposes_cost`) supplied separately from reasoning rules.
3. **Extracted Story Facts (`dots`):**
   Atomic visible `.storyFact` propositions grounded in the source text, tagged
   with temporal `phase` (`before`, `decision`, `after`) and `source`.
   Keep proposed comparisons, task settings and optional hypotheses separate.

Machine-checked formal guarantees (zero `sorry`, zero custom axioms):
- `after_excluded_from_before`: `.after` outcomes cannot enter `.before` rules.
- `decision_excluded_from_before`: `.decision` facts cannot enter `.before` rules.
- `derive_preserves_seed`: forward chaining never drops or mutates seed facts.
- `no_silent_hypothesis`: rules cannot fabricate `.hypothesis` nodes.
- `universalRules_no_hyp`: every rule in `universalRules` has `layer ≠ .hypothesis`.
-/
namespace DecisionDSL.V2.NarrativeGraph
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

/-- Epistemic origin of every node in the narrative graph. -/
inductive NodeKind where
  | storyFact
  | assumption
  | setting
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

/-- One reusable, single-hop universal inference rule. -/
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

/-- Complete derived narrative graph. -/
structure Graph where
  nodes : List Node
  steps : List Step := []
  deriving DecidableEq, Repr, FromJson, ToJson

/-! ## Pattern Matching & Deterministic Forward-Chaining Closure -/

abbrev Env := List (String × String)

def isVar (s : String) : Bool :=
  s.toList.head? == some '?'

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

def eligibleNodes (maxPhase : Phase) (nodes : List Node) : List Node :=
  nodes.filter fun n => Phase.le n.phase maxPhase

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

def addNodeIfNew (nodes : List Node) (cand : Node) : List Node :=
  if nodes.any (fun n => n.atom == cand.atom) then nodes else nodes ++ [cand]

def addStepIfNew (steps : List Step) (st : Step) : List Step :=
  if steps.contains st then steps else steps ++ [st]

def fireRule (r : Rule) (g : Graph) : Graph :=
  if r.layer == .storyFact || r.layer == .hypothesis || r.layer == .setting || r.layer == .assumption || r.premises.isEmpty then g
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

def derive (rules : List Rule) (seed : List Node) (maxRounds : Nat := 12) : Graph :=
  deriveLoop rules maxRounds ⟨seed, []⟩

/-! ## Universal reasoning rules (18 fixed rules) -/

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
    premises := [⟨"option", ["?a"]⟩, ⟨"has_goal", ["?p", "?g"]⟩, ⟨"promotes", ["?a", "?g"]⟩],
    conclusions := [⟨"pro_reason", ["?p", "?a", "?g"]⟩] },
  { id := "u_goal_harms", layer := .derived, maxPhase := .before,
    summary := "An option that harms an active goal generates a con-reason.",
    premises := [⟨"option", ["?a"]⟩, ⟨"has_goal", ["?p", "?g"]⟩, ⟨"harms", ["?a", "?g"]⟩],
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
      ⟨"option", ["?orig"]⟩,
      ⟨"promotes", ["?orig", "?g"]⟩,
      ⟨"blocked", ["?p", "?orig"]⟩,
      ⟨"option", ["?sub"]⟩,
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

def deriveUniversal (kb story : List Node) (maxRounds : Nat := 12) : Graph :=
  derive universalRules (kb ++ story) maxRounds

/-! ## Graph Inspection, Coverage Audit & Strict JSON Interface -/

def nodesByKind (g : Graph) (k : NodeKind) : List Node :=
  g.nodes.filter (·.kind == k)

def materializedDots (g : Graph) : List Node :=
  g.nodes.filter fun n =>
    n.depth > 0 && (n.kind == .worldKnowledge || n.kind == .commonSense || n.kind == .derived)

def stepsTo (g : Graph) (a : Atom) : List Step :=
  g.steps.filter (·.conclusion == a)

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

/-- Allowed atomic predicates for raw extracted `.storyFact` dots.
    Derived predicates (`pro_reason`, `con_reason`, `tension`, `expected_behavior`,
    `explains`, `coherent`, `outweighs`, `salience_shift`) are forbidden in raw extraction. -/
def allowedStoryPredicates : List String := [
  "actor", "occasion", "option", "instance_of", "has_goal", "has_property",
  "fulfills", "avoids", "blocked", "feasible", "requires_before", "unmet",
  "initial_plan", "changed_mind", "actual_action", "later_feeling", "later_outcome", "detail", "at_decision"
]

def allowedBridgePredicates : List String := [
  "outweighs", "salience_shift", "has_goal", "instance_of"
]

def allowedKBPredicates : List String := [
  "instance_of", "norm_of", "promotes", "harms", "imposes_cost"
]

/-- Canonical predicate arity schema across story facts, world KB, bridges, and derived dots.
    Every rule premise, rule conclusion, KB fact, and story dot must match this table. -/
def predicateArity : String → Option Nat
  -- Story / visible predicates
  | "actor" => some 1
  | "occasion" => some 1
  | "option" => some 1
  | "instance_of" => some 2
  | "has_goal" => some 2
  | "has_property" => some 2
  | "fulfills" => some 2
  | "avoids" => some 2
  | "blocked" => some 2
  | "feasible" => some 2
  | "requires_before" => some 3
  | "unmet" => some 2
  | "initial_plan" => some 2
  | "changed_mind" => some 3
  | "actual_action" => some 2
  | "later_feeling" => some 2
  -- World KB predicates
  | "norm_of" => some 2
  | "promotes" => some 2
  | "harms" => some 2
  | "imposes_cost" => some 2
  -- Derived predicates
  | "active_norm" => some 2
  | "has_cost" => some 2
  | "expected_behavior" => some 3
  | "pro_reason" => some 3
  | "con_reason" => some 3
  | "tension" => some 4
  | "forced_substitute" => some 4
  | "explains" => some 3
  | "coherent" => some 3
  -- Source-only details and outcomes
  | "detail" | "at_decision" | "later_outcome" => some 2
  -- Bridge predicates
  | "outweighs" => some 3
  | "salience_shift" => some 2
  | _ => none

def atomArityValid (a : Atom) : Bool :=
  predicateArity a.pred == some a.args.length

def atomGround (a : Atom) : Bool :=
  a.args.all fun s => !isVar s

def atomVars (a : Atom) : List String :=
  a.args.filter isVar

def rulePremiseVars (r : Rule) : List String :=
  r.premises.flatMap atomVars

/-- Range-restriction (Datalog variable safety): every variable appearing in any
    conclusion must be bound in at least one premise. -/
def ruleVarSafe (r : Rule) : Bool :=
  let pvars := rulePremiseVars r
  r.conclusions.all fun c => (atomVars c).all pvars.contains

def ruleArityValid (r : Rule) : Bool :=
  (r.premises ++ r.conclusions).all atomArityValid

def rulePhaseSafe (r : Rule) : Bool :=
  let premPreds := r.premises.map (·.pred)
  let concPreds := r.conclusions.map (·.pred)
  match r.maxPhase with
  | .before =>
    !premPreds.contains "actual_action" &&
    !premPreds.contains "changed_mind" &&
    !premPreds.contains "at_decision" &&
    !premPreds.contains "later_feeling" &&
    !premPreds.contains "later_outcome" &&
    !concPreds.contains "coherent"
  | .decision =>
    !premPreds.contains "later_feeling" &&
    !premPreds.contains "later_outcome" &&
    !concPreds.contains "coherent"
  | .after => true

/-- Only structural event/affect markers may appear as literal arguments in universal rules.
    Zero domain nouns (Easter, soda, charity, commute, ...) are permitted. -/
def allowedStructuralConstants : List String := [
  "initial_plan", "actual_action", "changed_mind", "later_feeling", "positive_feeling"
]

def ruleUniversalPure (r : Rule) : Bool :=
  (r.premises ++ r.conclusions).all fun a =>
    a.args.all fun arg => isVar arg || allowedStructuralConstants.contains arg

/-- New rules may neither manufacture observations nor silently assert preferences.
    Derived consequences and background inheritance each have a closed vocabulary. -/
def validOutput (layer : NodeKind) (a : Atom) : Bool :=
  match layer with
  | .commonSense => ["active_norm", "promotes", "harms", "has_cost"].contains a.pred
  | .derived => ["expected_behavior", "pro_reason", "con_reason", "tension", "forced_substitute",
                 "explains", "coherent"].contains a.pred
  | _ => false

def ruleWellFormed (r : Rule) : Bool :=
  !r.id.isEmpty &&
  r.conclusions.all (validOutput r.layer) &&
  !r.premises.isEmpty &&
  !r.conclusions.isEmpty &&
  ruleArityValid r &&
  ruleVarSafe r &&
  rulePhaseSafe r &&
  ruleUniversalPure r &&
  r.conclusions.all fun c => !r.premises.contains c

def rulesWellFormed (rules : List Rule) : Bool :=
  (rules.map (·.id)).eraseDups.length == rules.length &&
  rules.all ruleWellFormed

/-! ## Lean Verification of Declarative World Knowledge (`kbWellFormed`) -/

def kbNoContradiction (kb : List Node) : Bool :=
  kb.all fun n =>
    match n.atom with
    | ⟨"promotes", [cat, g]⟩ => !kb.any fun m => m.atom == ⟨"harms", [cat, g]⟩
    | _ => true

def kbInstanceEdges (kb : List Node) : List (String × String) :=
  kb.filterMap fun n =>
    match n.atom with
    | ⟨"instance_of", [x, cat]⟩ => some (x, cat)
    | _ => none

/-- Any nonempty set whose members all have a predecessor in the set contains
    a cycle. In particular, the vertices of every directed loop satisfy this. -/
def ClosedPredecessors (edges : List (String × String)) (xs : List String) : Prop :=
  xs ≠ [] ∧ ∀ x ∈ xs, ∃ y ∈ xs, (y,x) ∈ edges

private def prune (edges : List (String × String)) (ns : List String) (_ : String) :=
  let roots := ns.filter fun n => !edges.any fun e => e.2 == n && ns.contains e.1
  ns.filter (!roots.contains ·)

/-- Repeatedly remove all vertices without incoming edges. An acyclic graph
    has at most as many such rounds as vertices. -/
def acyclic (edges : List (String × String)) : Bool :=
  let nodes := (edges.flatMap fun e => [e.1, e.2]).eraseDups
  (nodes.foldl (prune edges) nodes).isEmpty

theorem acyclic_excludes_cycles {edges : List (String × String)}
    (ok : acyclic edges = true) (xs : List String) : ¬ ClosedPredecessors edges xs := by
  intro loop
  let nodes := (edges.flatMap fun e => [e.1, e.2]).eraseDups
  have persists (fuel ns : List String) (within : ∀ x ∈ xs, x ∈ ns) :
      ∀ x ∈ xs, x ∈ fuel.foldl (prune edges) ns := by
    induction fuel generalizing ns with
    | nil => exact within
    | cons v vs ih =>
      apply ih
      intro x hx
      obtain ⟨y, hy, edge⟩ := loop.2 x hx
      simp [prune, within x hx]
      exact ⟨y, x, edge, rfl, within y hy⟩
  have seed : ∀ x ∈ xs, x ∈ nodes := by
    intro x hx
    obtain ⟨y, _, edge⟩ := loop.2 x hx
    apply List.mem_eraseDups.mpr
    exact List.mem_flatMap.mpr ⟨(y,x), edge, by simp⟩
  change (nodes.foldl (prune edges) nodes).isEmpty = true at ok
  have result := persists nodes nodes seed
  simp only [List.isEmpty_iff] at ok
  rw [ok] at result
  cases xs with
  | nil => exact loop.1 rfl
  | cons x xs => simpa using result x (by simp)

def kbInstanceOfAcyclic (kb : List Node) : Bool := acyclic (kbInstanceEdges kb)

def kbEntryValid (n : Node) : Bool :=
  n.kind == .worldKnowledge &&
  !n.source.toList.all Char.isWhitespace &&
  n.depth == 0 &&
  allowedKBPredicates.contains n.atom.pred &&
  atomArityValid n.atom &&
  atomGround n.atom &&
  !n.atom.args.any (fun x => x.toList.all Char.isWhitespace) &&
  (if n.atom.pred == "instance_of" && n.atom.args.getLast? == some "positive_feeling"
   then n.phase == .after
   else n.phase == .before)

def kbWellFormed (kb : List Node) : Bool :=
  (kb.map (·.atom)).eraseDups.length == kb.length &&
  kb.all kbEntryValid &&
  kbNoContradiction kb &&
  kbInstanceOfAcyclic kb

/-- Detailed diagnostic validator for a candidate rule library. -/
def validateRules (rules : List Rule) : Except String Unit := do
  unless (rules.map (·.id)).eraseDups.length == rules.length do
    throw "duplicate rule id in rule library"
  for r in rules do
    if r.id.isEmpty then throw "rule id must be non-empty"
    unless r.conclusions.all (validOutput r.layer) do
      throw s!"rule {r.id}: invalid conclusion predicate or layer"
    if r.premises.isEmpty then throw s!"rule {r.id}: premises must be non-empty"
    if r.conclusions.isEmpty then throw s!"rule {r.id}: conclusions must be non-empty"
    unless ruleArityValid r do
      throw s!"rule {r.id}: predicate arity mismatch against canonical schema"
    unless ruleVarSafe r do
      throw s!"rule {r.id}: unbound variable in conclusion (violates range-restriction)"
    unless rulePhaseSafe r do
      throw s!"rule {r.id}: phase violation for maxPhase={reprStr r.maxPhase}"
    unless ruleUniversalPure r do
      throw s!"rule {r.id}: non-structural domain literal found in universal rule"
    if r.conclusions.any r.premises.contains then
      throw s!"rule {r.id}: self-loop conclusion already present in premises"

/-- Detailed diagnostic validator for a declarative world knowledge base. -/
def validateKB (kb : List Node) : Except String Unit := do
  unless (kb.map (·.atom)).eraseDups.length == kb.length do
    throw "worldKB contains duplicate fact atoms"
  for n in kb do
    unless n.kind == .worldKnowledge do
      throw s!"worldKB node {n.atom.render} must have kind=worldKnowledge"
    unless n.depth == 0 do
      throw s!"worldKB node {n.atom.render} must have depth=0"
    unless allowedKBPredicates.contains n.atom.pred do
      throw s!"worldKB predicate not allowed: {n.atom.pred}"
    unless atomArityValid n.atom do
      throw s!"worldKB arity mismatch on {n.atom.render}"
    unless atomGround n.atom do
      throw s!"worldKB node {n.atom.render} must be ground (no '?' variables)"
    if n.source.toList.all Char.isWhitespace then
      throw s!"worldKB node {n.atom.render} requires a source"
    if n.atom.args.any (fun x => x.toList.all Char.isWhitespace) then
      throw s!"worldKB node {n.atom.render} contains an empty argument"
    let expectedPhase : Phase :=
      if n.atom.pred == "instance_of" && n.atom.args.getLast? == some "positive_feeling"
      then .after else .before
    unless n.phase == expectedPhase do
      throw s!"worldKB node {n.atom.render} must have phase={reprStr expectedPhase}"
  unless kbNoContradiction kb do
    throw "worldKB contradiction: same category both promotes and harms the same goal"
  unless kbInstanceOfAcyclic kb do
    throw "worldKB taxonomy cycle detected in instance_of facts"

/-! ## Machine-Checked Formal Guarantees (Zero `sorry`, Zero Custom Axioms) -/

theorem universalRules_count : universalRules.length = 18 := rfl

theorem universalRules_no_hyp : ∀ r ∈ universalRules, r.layer ≠ .hypothesis := by
  decide

/-- Machine-checked verification that the entire universal rule library satisfies
    unique IDs, valid layers, non-empty premises/conclusions, schema arity,
    range-restriction (no unbound variables), phase safety, no self-loops, and
    domain purity (zero domain nouns). -/
theorem universalRules_wellFormed : rulesWellFormed universalRules = true := by
  decide

/-- If a KB passes `kbWellFormed`, no category simultaneously promotes and harms the same goal. -/
theorem kbWellFormed_no_contradiction (kb : List Node) (h : kbWellFormed kb = true)
    (n m : Node) (hn : n ∈ kb) (hm : m ∈ kb) (cat g : String)
    (hprom : n.atom = ⟨"promotes", [cat, g]⟩) :
    m.atom ≠ ⟨"harms", [cat, g]⟩ := by
  unfold kbWellFormed at h
  simp only [Bool.and_eq_true] at h
  have hnc : kbNoContradiction kb = true := h.1.2
  unfold kbNoContradiction at hnc
  have h1 := List.all_eq_true.mp hnc n hn
  rw [hprom] at h1
  simp only [Bool.not_eq_true', List.any_eq_false] at h1
  intro hharm
  have h2 := h1 m hm
  simp [hharm] at h2

/-! ### Arity Preservation Theorem -/

theorem substAtom_arityValid (env : Env) (pat : Atom) :
    atomArityValid (substAtom env pat) = atomArityValid pat := by
  simp [atomArityValid, substAtom]

private theorem addNodeIfNew_arity {nodes : List Node} {cand : Node}
    (hnodes : ∀ n ∈ nodes, atomArityValid n.atom = true)
    (hcand : atomArityValid cand.atom = true) :
    ∀ n ∈ addNodeIfNew nodes cand, atomArityValid n.atom = true := by
  unfold addNodeIfNew
  split
  · exact hnodes
  · intro n hn
    rcases List.mem_append.mp hn with h1 | h2
    · exact hnodes n h1
    · rw [List.mem_singleton] at h2; subst h2; exact hcand

private theorem foldl_conclusions_arity (r : Rule)
    (hcs : ∀ c ∈ r.conclusions, atomArityValid c = true)
    (env : Env) (pPhase : Phase) (pDepth : Nat) (premAtoms : List Atom)
    (cs : List Atom) (hsub : ∀ c ∈ cs, c ∈ r.conclusions)
    (g : Graph) (hg : ∀ n ∈ g.nodes, atomArityValid n.atom = true) :
    ∀ n ∈ (cs.foldl (fun acc2 cPat =>
      let cAtom := substAtom env cPat
      let cNode : Node := ⟨cAtom, r.layer, pPhase, r.id, pDepth⟩
      let cStep : Step := ⟨r.id, r.layer, r.maxPhase, premAtoms, cAtom⟩
      ⟨addNodeIfNew acc2.nodes cNode, addStepIfNew acc2.steps cStep⟩) g).nodes,
      atomArityValid n.atom = true := by
  induction cs generalizing g with
  | nil => exact hg
  | cons c rest ih =>
    apply ih (fun x hx => hsub x (List.mem_cons_of_mem c hx))
    apply addNodeIfNew_arity hg
    rw [substAtom_arityValid]
    exact hcs c (hsub c List.mem_cons_self)

private theorem foldl_bindings_arity (r : Rule)
    (hcs : ∀ c ∈ r.conclusions, atomArityValid c = true)
    (bs : List (Env × List Node)) (g : Graph)
    (hg : ∀ n ∈ g.nodes, atomArityValid n.atom = true) :
    ∀ n ∈ (bs.foldl (fun acc pair =>
      let premAtoms := pair.2.map (·.atom)
      let pPhase := maxPhaseOf pair.2
      let pDepth := maxDepthOf pair.2 + 1
      r.conclusions.foldl (fun acc2 cPat =>
        let cAtom := substAtom pair.1 cPat
        let cNode : Node := ⟨cAtom, r.layer, pPhase, r.id, pDepth⟩
        let cStep : Step := ⟨r.id, r.layer, r.maxPhase, premAtoms, cAtom⟩
        ⟨addNodeIfNew acc2.nodes cNode, addStepIfNew acc2.steps cStep⟩) acc) g).nodes,
      atomArityValid n.atom = true := by
  induction bs generalizing g with
  | nil => exact hg
  | cons b rest ih =>
    apply ih
    exact foldl_conclusions_arity r hcs b.1 (maxPhaseOf b.2) (maxDepthOf b.2 + 1)
      (b.2.map (·.atom)) r.conclusions (fun _ h => h) g hg

theorem fireRule_arity (r : Rule) (hr : ruleArityValid r = true) (g : Graph)
    (hg : ∀ n ∈ g.nodes, atomArityValid n.atom = true) :
    ∀ n ∈ (fireRule r g).nodes, atomArityValid n.atom = true := by
  unfold fireRule
  split
  · exact hg
  · have hcs : ∀ c ∈ r.conclusions, atomArityValid c = true := by
      intro c hc
      exact List.all_eq_true.mp hr c (List.mem_append_right _ hc)
    exact foldl_bindings_arity r hcs _ g hg

theorem stepAll_arity (rules : List Rule) (hr : ∀ r ∈ rules, ruleArityValid r = true)
    (g : Graph) (hg : ∀ n ∈ g.nodes, atomArityValid n.atom = true) :
    ∀ n ∈ (stepAll rules g).nodes, atomArityValid n.atom = true := by
  unfold stepAll
  induction rules generalizing g with
  | nil => exact hg
  | cons r rest ih =>
    apply ih (fun x hx => hr x (List.mem_cons_of_mem r hx))
    exact fireRule_arity r (hr r List.mem_cons_self) g hg

theorem deriveLoop_arity (rules : List Rule) (hr : ∀ r ∈ rules, ruleArityValid r = true)
    (n : Nat) (g : Graph) (hg : ∀ x ∈ g.nodes, atomArityValid x.atom = true) :
    ∀ x ∈ (deriveLoop rules n g).nodes, atomArityValid x.atom = true := by
  induction n generalizing g with
  | zero => exact hg
  | succ k ih =>
    unfold deriveLoop
    dsimp only
    split
    · exact stepAll_arity rules hr g hg
    · exact ih (stepAll rules g) (stepAll_arity rules hr g hg)

/-- Schema Arity Preservation: well-formed rules operating on arity-valid seed facts
    never produce any node with a mismatched predicate arity. -/
theorem derive_preserves_arity (rules : List Rule) (seed : List Node) (maxRounds : Nat)
    (hr : ∀ r ∈ rules, ruleArityValid r = true)
    (hseed : ∀ x ∈ seed, atomArityValid x.atom = true) :
    ∀ x ∈ (derive rules seed maxRounds).nodes, atomArityValid x.atom = true :=
  deriveLoop_arity rules hr maxRounds ⟨seed, []⟩ hseed

/-! ### Groundness Preservation Theorem (Range-Restriction Soundness) -/

private def envGround (env : Env) : Prop :=
  ∀ k v, env.lookup k = some v → isVar v = false

private theorem lookup_cons_ground {k v : String} {env : Env}
    (hv : isVar v = false) (henv : envGround env) :
    envGround ((k, v) :: env) := by
  intro k' v' hlook
  unfold List.lookup at hlook
  by_cases heq : (k' == k) = true
  · simp [heq] at hlook; subst hlook; exact hv
  · simp [heq] at hlook; exact henv k' v' hlook

private theorem matchArgs_ground {env env' : Env} {ps vs : List String}
    (henv : envGround env) (hvs : ∀ v ∈ vs, isVar v = false)
    (hm : matchArgs env ps vs = some env') :
    envGround env' ∧
    (∀ k, (∃ v, env.lookup k = some v) → ∃ v', env'.lookup k = some v') ∧
    (∀ p ∈ ps, isVar p = true → ∃ v, env'.lookup p = some v) := by
  induction ps generalizing env vs with
  | nil =>
    cases vs with
    | nil =>
      simp [matchArgs] at hm; subst hm
      exact ⟨henv, fun _ h => h, fun _ hp => by cases hp⟩
    | cons _ _ => simp [matchArgs] at hm
  | cons p ps ih =>
    cases vs with
    | nil => simp [matchArgs] at hm
    | cons v vs =>
      have hv : isVar v = false := hvs v List.mem_cons_self
      have hvs' : ∀ x ∈ vs, isVar x = false := fun x hx => hvs x (List.mem_cons_of_mem v hx)
      unfold matchArgs at hm
      split at hm
      · rename_i hpvar
        cases hlk : env.lookup p with
        | some bound =>
          rw [hlk] at hm
          dsimp only at hm
          split at hm
          · have ⟨hg', hpres, hbind⟩ := ih henv hvs' hm
            refine ⟨hg', hpres, fun q hq hqvar => ?_⟩
            rcases List.mem_cons.mp hq with rfl | hqrest
            · exact hpres q ⟨bound, hlk⟩
            · exact hbind q hqrest hqvar
          · cases hm
        | none =>
          rw [hlk] at hm
          dsimp only at hm
          have henv1 : envGround ((p, v) :: env) := lookup_cons_ground hv henv
          have ⟨hg', hpres, hbind⟩ := ih henv1 hvs' hm
          refine ⟨hg', ?_, ?_⟩
          · intro k ⟨v0, hk⟩
            apply hpres k
            unfold List.lookup
            by_cases heq : (k == p) = true
            · exact ⟨v, by simp [heq]⟩
            · exact ⟨v0, by simp [heq, hk]⟩
          · intro q hq hqvar
            rcases List.mem_cons.mp hq with rfl | hqrest
            · exact hpres q ⟨v, by simp [List.lookup]⟩
            · exact hbind q hqrest hqvar
      · rename_i hnotvar
        split at hm
        · have ⟨hg', hpres, hbind⟩ := ih henv hvs' hm
          refine ⟨hg', hpres, fun q hq hqvar => ?_⟩
          rcases List.mem_cons.mp hq with rfl | hqrest
          · exact absurd hqvar hnotvar
          · exact hbind q hqrest hqvar
        · cases hm

private theorem matchAtom_ground {env env' : Env} {pat fact : Atom}
    (henv : envGround env) (hfact : atomGround fact = true)
    (hm : matchAtom env pat fact = some env') :
    envGround env' ∧
    (∀ k, (∃ v, env.lookup k = some v) → ∃ v', env'.lookup k = some v') ∧
    (∀ p ∈ pat.args, isVar p = true → ∃ v, env'.lookup p = some v) := by
  unfold matchAtom at hm
  split at hm
  · have hvs : ∀ v ∈ fact.args, isVar v = false := by
      intro v hv
      have h1 := List.all_eq_true.mp hfact v hv
      simpa using h1
    exact matchArgs_ground henv hvs hm
  · cases hm

private theorem matchPremises_ground {pool : List Node}
    (hpool : ∀ n ∈ pool, atomGround n.atom = true)
    {prems : List Atom} {env : Env} {matched : List Node}
    (henv : envGround env)
    {env' : Env} {matched' : List Node}
    (hm : (env', matched') ∈ matchPremises pool prems env matched) :
    envGround env' ∧
    (∀ k, (∃ v, env.lookup k = some v) → ∃ v', env'.lookup k = some v') ∧
    (∀ pat ∈ prems, ∀ p ∈ pat.args, isVar p = true → ∃ v, env'.lookup p = some v) := by
  induction prems generalizing env matched with
  | nil =>
    simp [matchPremises] at hm
    rcases hm with ⟨rfl, _⟩
    exact ⟨henv, fun _ h => h, fun _ hp => by cases hp⟩
  | cons pat rest ih =>
    unfold matchPremises at hm
    rw [List.mem_flatMap] at hm
    rcases hm with ⟨n, hn, hrest⟩
    cases hma : matchAtom env pat n.atom with
    | none => rw [hma] at hrest; cases hrest
    | some env1 =>
      rw [hma] at hrest
      have ⟨hg1, hpres1, hbind1⟩ := matchAtom_ground henv (hpool n hn) hma
      have ⟨hg2, hpres2, hbind2⟩ := ih hg1 hrest
      refine ⟨hg2, fun k hk => hpres2 k (hpres1 k hk), fun q hq p hp hpvar => ?_⟩
      rcases List.mem_cons.mp hq with rfl | hqrest
      · exact hpres2 p (hbind1 p hp hpvar)
      · exact hbind2 q hqrest p hp hpvar

private theorem substAtom_ground {env : Env} {pat : Atom}
    (henv : envGround env)
    (hbound : ∀ p ∈ pat.args, isVar p = true → ∃ v, env.lookup p = some v) :
    atomGround (substAtom env pat) = true := by
  unfold atomGround substAtom
  apply List.all_eq_true.mpr
  intro s hs
  rw [List.mem_map] at hs
  rcases hs with ⟨p, hp, rfl⟩
  unfold substArg
  by_cases hpvar : isVar p = true
  · simp only [hpvar, ↓reduceIte]
    rcases hbound p hp hpvar with ⟨v, hlk⟩
    rw [hlk]
    simp [henv p v hlk]
  · simp [hpvar]

private theorem addNodeIfNew_ground {nodes : List Node} {cand : Node}
    (hnodes : ∀ n ∈ nodes, atomGround n.atom = true)
    (hcand : atomGround cand.atom = true) :
    ∀ n ∈ addNodeIfNew nodes cand, atomGround n.atom = true := by
  unfold addNodeIfNew
  split
  · exact hnodes
  · intro n hn
    rcases List.mem_append.mp hn with h1 | h2
    · exact hnodes n h1
    · rw [List.mem_singleton] at h2; subst h2; exact hcand

private theorem foldl_conclusions_ground (r : Rule)
    (env : Env) (henv : envGround env)
    (hbound : ∀ c ∈ r.conclusions, ∀ p ∈ c.args, isVar p = true → ∃ v, env.lookup p = some v)
    (pPhase : Phase) (pDepth : Nat) (premAtoms : List Atom)
    (cs : List Atom) (hsub : ∀ c ∈ cs, c ∈ r.conclusions)
    (g : Graph) (hg : ∀ n ∈ g.nodes, atomGround n.atom = true) :
    ∀ n ∈ (cs.foldl (fun acc2 cPat =>
      let cAtom := substAtom env cPat
      let cNode : Node := ⟨cAtom, r.layer, pPhase, r.id, pDepth⟩
      let cStep : Step := ⟨r.id, r.layer, r.maxPhase, premAtoms, cAtom⟩
      ⟨addNodeIfNew acc2.nodes cNode, addStepIfNew acc2.steps cStep⟩) g).nodes,
      atomGround n.atom = true := by
  induction cs generalizing g with
  | nil => exact hg
  | cons c rest ih =>
    apply ih (fun x hx => hsub x (List.mem_cons_of_mem c hx))
    apply addNodeIfNew_ground hg
    exact substAtom_ground henv (hbound c (hsub c List.mem_cons_self))

private theorem foldl_bindings_ground (r : Rule)
    (bs : List (Env × List Node))
    (hbs : ∀ b ∈ bs, envGround b.1 ∧
      ∀ c ∈ r.conclusions, ∀ p ∈ c.args, isVar p = true → ∃ v, b.1.lookup p = some v)
    (g : Graph) (hg : ∀ n ∈ g.nodes, atomGround n.atom = true) :
    ∀ n ∈ (bs.foldl (fun acc pair =>
      let premAtoms := pair.2.map (·.atom)
      let pPhase := maxPhaseOf pair.2
      let pDepth := maxDepthOf pair.2 + 1
      r.conclusions.foldl (fun acc2 cPat =>
        let cAtom := substAtom pair.1 cPat
        let cNode : Node := ⟨cAtom, r.layer, pPhase, r.id, pDepth⟩
        let cStep : Step := ⟨r.id, r.layer, r.maxPhase, premAtoms, cAtom⟩
        ⟨addNodeIfNew acc2.nodes cNode, addStepIfNew acc2.steps cStep⟩) acc) g).nodes,
      atomGround n.atom = true := by
  induction bs generalizing g with
  | nil => exact hg
  | cons b rest ih =>
    apply ih (fun x hx => hbs x (List.mem_cons_of_mem b hx))
    have ⟨hb1, hb2⟩ := hbs b List.mem_cons_self
    exact foldl_conclusions_ground r b.1 hb1 hb2 (maxPhaseOf b.2) (maxDepthOf b.2 + 1)
      (b.2.map (·.atom)) r.conclusions (fun _ h => h) g hg

theorem fireRule_ground (r : Rule) (hr : ruleVarSafe r = true) (g : Graph)
    (hg : ∀ n ∈ g.nodes, atomGround n.atom = true) :
    ∀ n ∈ (fireRule r g).nodes, atomGround n.atom = true := by
  unfold fireRule
  split
  · exact hg
  · apply foldl_bindings_ground r _ _ g hg
    intro ⟨env', matched'⟩ hmem
    have hpool : ∀ n ∈ eligibleNodes r.maxPhase g.nodes, atomGround n.atom = true := by
      intro n hn
      exact hg n (List.mem_filter.mp hn).1
    have hempty : envGround [] := fun _ _ h => by cases h
    have ⟨hg', _, hbind⟩ := matchPremises_ground hpool hempty hmem
    refine ⟨hg', fun c hc p hp hpvar => ?_⟩
    have hc_ok := List.all_eq_true.mp hr c hc
    have hp_in_cvars : p ∈ atomVars c := List.mem_filter.mpr ⟨hp, hpvar⟩
    have hp_in_pvars : p ∈ rulePremiseVars r := by
      have hcont := List.all_eq_true.mp hc_ok p hp_in_cvars
      simpa using hcont
    have hp_flat : p ∈ r.premises.flatMap atomVars := hp_in_pvars
    rw [List.mem_flatMap] at hp_flat
    rcases hp_flat with ⟨pat, hpat, hpin⟩
    exact hbind pat hpat p (List.mem_filter.mp hpin).1 hpvar

theorem stepAll_ground (rules : List Rule) (hr : ∀ r ∈ rules, ruleVarSafe r = true)
    (g : Graph) (hg : ∀ n ∈ g.nodes, atomGround n.atom = true) :
    ∀ n ∈ (stepAll rules g).nodes, atomGround n.atom = true := by
  unfold stepAll
  induction rules generalizing g with
  | nil => exact hg
  | cons r rest ih =>
    apply ih (fun x hx => hr x (List.mem_cons_of_mem r hx))
    exact fireRule_ground r (hr r List.mem_cons_self) g hg

theorem deriveLoop_ground (rules : List Rule) (hr : ∀ r ∈ rules, ruleVarSafe r = true)
    (n : Nat) (g : Graph) (hg : ∀ x ∈ g.nodes, atomGround x.atom = true) :
    ∀ x ∈ (deriveLoop rules n g).nodes, atomGround x.atom = true := by
  induction n generalizing g with
  | zero => exact hg
  | succ k ih =>
    unfold deriveLoop
    dsimp only
    split
    · exact stepAll_ground rules hr g hg
    · exact ih (stepAll rules g) (stepAll_ground rules hr g hg)

/-- Groundness Preservation (Range-Restriction Soundness):
    Range-restricted rules operating on ground seed facts can NEVER emit any node
    containing an unbound `'?'` pattern variable. -/
theorem derive_preserves_ground (rules : List Rule) (seed : List Node) (maxRounds : Nat)
    (hr : ∀ r ∈ rules, ruleVarSafe r = true)
    (hseed : ∀ x ∈ seed, atomGround x.atom = true) :
    ∀ x ∈ (derive rules seed maxRounds).nodes, atomGround x.atom = true :=
  deriveLoop_ground rules hr maxRounds ⟨seed, []⟩ hseed

theorem eligibleNodes_excludes_later (maxPhase : Phase) (n : Node) (ns : List Node)
    (h : Phase.le n.phase maxPhase = false) :
    eligibleNodes maxPhase (n :: ns) = eligibleNodes maxPhase ns := by
  simp [eligibleNodes, h]

theorem after_excluded_from_before (n : Node) (ns : List Node) (h : n.phase = .after) :
    eligibleNodes .before (n :: ns) = eligibleNodes .before ns := by
  apply eligibleNodes_excludes_later
  simp [h, Phase.le, Phase.rank]

theorem decision_excluded_from_before (n : Node) (ns : List Node) (h : n.phase = .decision) :
    eligibleNodes .before (n :: ns) = eligibleNodes .before ns := by
  apply eligibleNodes_excludes_later
  simp [h, Phase.le, Phase.rank]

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

theorem derive_preserves_seed (rules : List Rule) (seed : List Node) (maxRounds : Nat)
    (x : Node) (hx : x ∈ seed) :
    x ∈ (derive rules seed maxRounds).nodes :=
  mem_deriveLoop hx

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

theorem no_silent_hypothesis (rules : List Rule) (seed : List Node) (maxRounds : Nat)
    (hseed : ∀ x ∈ seed, x.kind ≠ .hypothesis) :
    ∀ x ∈ (derive rules seed maxRounds).nodes, x.kind ≠ .hypothesis :=
  deriveLoop_no_hyp rules maxRounds ⟨seed, []⟩ hseed

end DecisionDSL.V2.NarrativeGraph
