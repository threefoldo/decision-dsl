import Lean

/-!
# DecisionDSL v2 — Survey Reversal Core Logic & Verified Derived-Rule Engine

Provides a complete, domain-free core logic (`coreRules`) for coupled ordinal
self-assessment / survey reasoning, together with a machine-checked derived-rule
verifier (`checkWitness` / `synthesizeWitness`).

Key formal guarantees proved in Lean 4 (zero `sorry`, zero custom axioms):
- `coreRules_wellFormed`: every core rule has unique ID, valid layer, exact arity,
  range-restriction (no unbound variables), no self-loops, and zero domain nouns.
- `kbWellFormed_no_contradiction`: no world-KB circumstance both supports and
  strains the same domain, and no circumstance contradicts itself.
- `derive_preserves_arity` & `derive_preserves_ground`: forward chaining preserves
  canonical predicate arities and groundness.
- `derive_preserves_seed` & `no_silent_hypothesis`: forward chaining preserves seed
  facts and cannot silently fabricate `.hypothesis` nodes.
- `witness_sound`: any derived shortcut rule accepted by `checkWitness` is
  semantically entailed by `coreRules` under ALL ground substitutions.
- `derivedLibrary_conservative`: running `coreRules ++ derivedRules` can ONLY derive
  atoms that are already semantically entailed by `coreRules` alone, while strictly
  reducing derivation steps (`witness.length ≥ 2`).
-/
namespace DecisionDSL.V2.SurveyReversal
open Lean

/-- Epistemic provenance of every node in a survey NarrativeGraph. -/
inductive NodeKind where
  | storyFact
  | worldKnowledge
  | derived
  | hypothesis
  deriving DecidableEq, Repr, FromJson, ToJson

/-- Atomic proposition `pred(arg1, arg2, ...)`.
    Arguments starting with `'?'` act as pattern variables inside rules. -/
structure Atom where
  pred : String
  args : List String := []
  deriving DecidableEq, Repr, FromJson, ToJson

def Atom.render (a : Atom) : String :=
  if a.args.isEmpty then a.pred
  else s!"{a.pred}({String.intercalate ", " a.args})"

/-- A node in the survey NarrativeGraph with explicit provenance and derivation depth. -/
structure Node where
  atom : Atom
  kind : NodeKind
  source : String := ""
  depth : Nat := 0
  deriving DecidableEq, Repr, FromJson, ToJson

/-- One reusable, domain-free inference rule (either core or Lean-verified derived). -/
structure Rule where
  id : String
  layer : NodeKind
  summary : String := ""
  premises : List Atom
  conclusions : List Atom
  deriving DecidableEq, Repr, FromJson, ToJson

/-- A recorded derivation edge in the NarrativeGraph. -/
structure Step where
  ruleId : String
  layer : NodeKind
  premises : List Atom
  conclusion : Atom
  deriving DecidableEq, Repr, FromJson, ToJson

/-- Complete derived NarrativeGraph. -/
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

def matchPremises (pool : List Node) : List Atom → Env → List Node → List (Env × List Node)
  | [], env, matched => [(env, matched.reverse)]
  | pat :: rest, env, matched =>
    pool.flatMap fun n =>
      match matchAtom env pat n.atom with
      | some env' => matchPremises pool rest env' (n :: matched)
      | none => []

def maxDepthOf : List Node → Nat
  | [] => 0
  | n :: ns => ns.foldl (fun acc x => Nat.max acc x.depth) n.depth

def addNodeIfNew (nodes : List Node) (cand : Node) : List Node :=
  if nodes.any (fun n => n.atom == cand.atom) then nodes else nodes ++ [cand]

def addStepIfNew (steps : List Step) (st : Step) : List Step :=
  if steps.contains st then steps else steps ++ [st]

def fireRule (r : Rule) (g : Graph) : Graph :=
  if r.layer == .storyFact || r.layer == .hypothesis || r.premises.isEmpty then g
  else
    let bindings := matchPremises g.nodes r.premises [] []
    bindings.foldl (fun acc (env, matched) =>
      let premAtoms := matched.map (·.atom)
      let pDepth := maxDepthOf matched + 1
      r.conclusions.foldl (fun acc2 cPat =>
        let cAtom := substAtom env cPat
        let cNode : Node := ⟨cAtom, r.layer, r.id, pDepth⟩
        let cStep : Step := ⟨r.id, r.layer, premAtoms, cAtom⟩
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

/-! ## Complete Domain-Free Core Logic (`coreRules`, 25 Atomic Rules)

Every rule uses only variables (`?...`) and structural scale/level constants
(`scale3`, `scale4`, `opt_1`, `opt_2`, `opt_3`, `opt_4`). Zero survey/domain nouns
appear in `coreRules`.
-/

def coreRules : List Rule := [
  -- 1. Factor & Knowledge-Base Activation (6 rules)
  { id := "c_kb_pos", layer := .derived,
    summary := "A held circumstance supporting a domain yields a positive appraisal signal.",
    premises := [
      ⟨"actor", ["?p"]⟩,
      ⟨"holds", ["?p", "?f"]⟩,
      ⟨"supports_domain", ["?f", "?d", "?r"]⟩
    ],
    conclusions := [⟨"domain_pos", ["?p", "?d", "?r"]⟩] },
  { id := "c_kb_neg", layer := .derived,
    summary := "A held circumstance straining a domain yields a negative appraisal signal.",
    premises := [
      ⟨"actor", ["?p"]⟩,
      ⟨"holds", ["?p", "?f"]⟩,
      ⟨"strains_domain", ["?f", "?d", "?r"]⟩
    ],
    conclusions := [⟨"domain_neg", ["?p", "?d", "?r"]⟩] },
  { id := "c_kb_severe", layer := .derived,
    summary := "A held circumstance severely straining a domain yields an acute severe signal.",
    premises := [
      ⟨"actor", ["?p"]⟩,
      ⟨"holds", ["?p", "?f"]⟩,
      ⟨"severely_strains", ["?f", "?d", "?r"]⟩
    ],
    conclusions := [⟨"domain_severe", ["?p", "?d", "?r"]⟩] },
  { id := "c_compound_strain", layer := .derived,
    summary := "Two interacting held circumstances jointly create a compound negative signal.",
    premises := [
      ⟨"actor", ["?p"]⟩,
      ⟨"holds", ["?p", "?f1"]⟩,
      ⟨"holds", ["?p", "?f2"]⟩,
      ⟨"compound_strain", ["?f1", "?f2", "?d", "?r"]⟩
    ],
    conclusions := [⟨"domain_neg", ["?p", "?d", "?r"]⟩] },
  { id := "c_compound_severe", layer := .derived,
    summary := "Two interacting held circumstances jointly create an acute severe strain.",
    premises := [
      ⟨"actor", ["?p"]⟩,
      ⟨"holds", ["?p", "?f1"]⟩,
      ⟨"holds", ["?p", "?f2"]⟩,
      ⟨"compound_severe", ["?f1", "?f2", "?d", "?r"]⟩
    ],
    conclusions := [⟨"domain_severe", ["?p", "?d", "?r"]⟩] },
  { id := "c_cap_top", layer := .derived,
    summary := "A structural cap circumstance prevents reaching the top band of a domain.",
    premises := [
      ⟨"actor", ["?p"]⟩,
      ⟨"holds", ["?p", "?f"]⟩,
      ⟨"caps_domain", ["?f", "?d", "?r"]⟩
    ],
    conclusions := [⟨"ceiling_blocked", ["?p", "?d", "?r"]⟩] },

  -- 2. Cross-Domain Spillover (3 rules)
  { id := "c_spillover_pos", layer := .derived,
    summary := "A strong appraisal in a source domain spills over positively to a coupled domain.",
    premises := [
      ⟨"domain_appraisal", ["?p", "?d1", "?lvl"]⟩,
      ⟨"positive_spillover", ["?d1", "?lvl", "?d2", "?r"]⟩
    ],
    conclusions := [⟨"domain_pos", ["?p", "?d2", "?r"]⟩] },
  { id := "c_spillover_neg", layer := .derived,
    summary := "A strained appraisal in a source domain spills over negatively to a coupled domain.",
    premises := [
      ⟨"domain_appraisal", ["?p", "?d1", "?lvl"]⟩,
      ⟨"negative_spillover", ["?d1", "?lvl", "?d2", "?r"]⟩
    ],
    conclusions := [⟨"domain_neg", ["?p", "?d2", "?r"]⟩] },
  { id := "c_spillover_severe", layer := .derived,
    summary := "An acute appraisal in a source domain spills over as severe strain to a coupled domain.",
    premises := [
      ⟨"domain_appraisal", ["?p", "?d1", "?lvl"]⟩,
      ⟨"severe_spillover", ["?d1", "?lvl", "?d2", "?r"]⟩
    ],
    conclusions := [⟨"domain_severe", ["?p", "?d2", "?r"]⟩] },

  -- 3. Structural Tension, Dominance & Resolution (6 rules)
  { id := "c_tension", layer := .derived,
    summary := "Opposing positive and negative signals on the same domain create appraisal tension.",
    premises := [
      ⟨"domain_pos", ["?p", "?d", "?rp"]⟩,
      ⟨"domain_neg", ["?p", "?d", "?rn"]⟩
    ],
    conclusions := [⟨"domain_tension", ["?p", "?d", "?rp", "?rn"]⟩] },
  { id := "c_outweighs_pos", layer := .derived,
    summary := "Under tension, a positive signal outweighing a negative signal yields net positive appraisal.",
    premises := [
      ⟨"domain_tension", ["?p", "?d", "?rp", "?rn"]⟩,
      ⟨"outweighs", ["?p", "?rp", "?rn"]⟩
    ],
    conclusions := [⟨"net_positive", ["?p", "?d", "?rp"]⟩] },
  { id := "c_outweighs_neg", layer := .derived,
    summary := "Under tension, a negative signal outweighing a positive signal yields net negative appraisal.",
    premises := [
      ⟨"domain_tension", ["?p", "?d", "?rp", "?rn"]⟩,
      ⟨"outweighs", ["?p", "?rn", "?rp"]⟩
    ],
    conclusions := [⟨"net_negative", ["?p", "?d", "?rn"]⟩] },
  { id := "c_balanced", layer := .derived,
    summary := "Under tension, genuinely offsetting signals yield a balanced mixed appraisal.",
    premises := [
      ⟨"domain_tension", ["?p", "?d", "?rp", "?rn"]⟩,
      ⟨"balanced_tradeoff", ["?p", "?d", "?rp", "?rn"]⟩
    ],
    conclusions := [⟨"net_mixed", ["?p", "?d", "?rp"]⟩] },
  { id := "c_primary_pos", layer := .derived,
    summary := "An unopposed primary positive driver yields net positive appraisal.",
    premises := [
      ⟨"domain_pos", ["?p", "?d", "?r"]⟩,
      ⟨"primary_driver", ["?p", "?d", "?r"]⟩
    ],
    conclusions := [⟨"net_positive", ["?p", "?d", "?r"]⟩] },
  { id := "c_primary_neg", layer := .derived,
    summary := "An unopposed primary negative driver yields net negative appraisal.",
    premises := [
      ⟨"domain_neg", ["?p", "?d", "?r"]⟩,
      ⟨"primary_driver", ["?p", "?d", "?r"]⟩
    ],
    conclusions := [⟨"net_negative", ["?p", "?d", "?r"]⟩] },

  -- 4. Ordinal Scale Appraisal Mapping (10 rules: 3-point & 4-point canonical scales)
  { id := "c_appraise_3_opt1", layer := .derived,
    summary := "On a 3-point scale, net positive appraisal with reachable top yields option 1.",
    premises := [
      ⟨"item_scale", ["?d", "scale3"]⟩,
      ⟨"net_positive", ["?p", "?d", "?r"]⟩,
      ⟨"top_reachable", ["?p", "?d"]⟩
    ],
    conclusions := [⟨"domain_appraisal", ["?p", "?d", "opt_1"]⟩] },
  { id := "c_appraise_3_opt2_cap", layer := .derived,
    summary := "On a 3-point scale, net positive appraisal with a ceiling cap yields option 2.",
    premises := [
      ⟨"item_scale", ["?d", "scale3"]⟩,
      ⟨"net_positive", ["?p", "?d", "?r"]⟩,
      ⟨"ceiling_blocked", ["?p", "?d", "?rc"]⟩
    ],
    conclusions := [⟨"domain_appraisal", ["?p", "?d", "opt_2"]⟩] },
  { id := "c_appraise_3_opt2_mix", layer := .derived,
    summary := "On a 3-point scale, balanced mixed appraisal yields option 2.",
    premises := [
      ⟨"item_scale", ["?d", "scale3"]⟩,
      ⟨"net_mixed", ["?p", "?d", "?r"]⟩
    ],
    conclusions := [⟨"domain_appraisal", ["?p", "?d", "opt_2"]⟩] },
  { id := "c_appraise_3_opt3_neg", layer := .derived,
    summary := "On a 3-point scale, net negative appraisal yields option 3.",
    premises := [
      ⟨"item_scale", ["?d", "scale3"]⟩,
      ⟨"net_negative", ["?p", "?d", "?r"]⟩
    ],
    conclusions := [⟨"domain_appraisal", ["?p", "?d", "opt_3"]⟩] },
  { id := "c_appraise_3_opt3_sev", layer := .derived,
    summary := "On a 3-point scale, acute severe strain yields option 3.",
    premises := [
      ⟨"item_scale", ["?d", "scale3"]⟩,
      ⟨"domain_severe", ["?p", "?d", "?r"]⟩
    ],
    conclusions := [⟨"domain_appraisal", ["?p", "?d", "opt_3"]⟩] },

  { id := "c_appraise_4_opt1", layer := .derived,
    summary := "On a 4-point scale, net positive appraisal with reachable top yields option 1.",
    premises := [
      ⟨"item_scale", ["?d", "scale4"]⟩,
      ⟨"net_positive", ["?p", "?d", "?r"]⟩,
      ⟨"top_reachable", ["?p", "?d"]⟩
    ],
    conclusions := [⟨"domain_appraisal", ["?p", "?d", "opt_1"]⟩] },
  { id := "c_appraise_4_opt2_cap", layer := .derived,
    summary := "On a 4-point scale, net positive appraisal with a ceiling cap yields option 2.",
    premises := [
      ⟨"item_scale", ["?d", "scale4"]⟩,
      ⟨"net_positive", ["?p", "?d", "?r"]⟩,
      ⟨"ceiling_blocked", ["?p", "?d", "?rc"]⟩
    ],
    conclusions := [⟨"domain_appraisal", ["?p", "?d", "opt_2"]⟩] },
  { id := "c_appraise_4_opt2_mix", layer := .derived,
    summary := "On a 4-point scale, balanced mixed appraisal yields option 2.",
    premises := [
      ⟨"item_scale", ["?d", "scale4"]⟩,
      ⟨"net_mixed", ["?p", "?d", "?r"]⟩
    ],
    conclusions := [⟨"domain_appraisal", ["?p", "?d", "opt_2"]⟩] },
  { id := "c_appraise_4_opt3_neg", layer := .derived,
    summary := "On a 4-point scale, net negative appraisal yields option 3.",
    premises := [
      ⟨"item_scale", ["?d", "scale4"]⟩,
      ⟨"net_negative", ["?p", "?d", "?r"]⟩
    ],
    conclusions := [⟨"domain_appraisal", ["?p", "?d", "opt_3"]⟩] },
  { id := "c_appraise_4_opt4_sev", layer := .derived,
    summary := "On a 4-point scale, acute severe strain yields option 4.",
    premises := [
      ⟨"item_scale", ["?d", "scale4"]⟩,
      ⟨"domain_severe", ["?p", "?d", "?r"]⟩
    ],
    conclusions := [⟨"domain_appraisal", ["?p", "?d", "opt_4"]⟩] }
]

/-! ## Canonical Schema, Purity & Firewall Validators -/

def allowedStoryPredicates : List String := [
  "actor", "item_scale", "holds"
]

def allowedHypothesisPredicates : List String := [
  "holds", "outweighs", "balanced_tradeoff", "primary_driver", "top_reachable"
]

def allowedKBPredicates : List String := [
  "supports_domain", "strains_domain", "severely_strains",
  "compound_strain", "compound_severe", "caps_domain",
  "positive_spillover", "negative_spillover", "severe_spillover",
  "contradicts", "incompatible_with"
]

/-- Forbidden Likert/answer-label tokens that must never be smuggled into hypotheses. -/
def forbiddenLaunderTokens : List String := [
  "opt_1", "opt_2", "opt_3", "opt_4",
  "very_happy", "pretty_happy", "not_too_happy",
  "pretty_well_satisfied", "more_or_less_satisfied", "not_satisfied_at_all",
  "very_satisfied", "moderately_satisfied", "a_little_dissatisfied", "very_dissatisfied",
  "excellent_health", "good_health", "fair_health", "poor_health"
]

def predicateArity : String → Option Nat
  -- Story / observation predicates
  | "actor" => some 1
  | "item_scale" => some 2
  | "holds" => some 2
  -- Hypothesis resolution predicates
  | "outweighs" => some 3
  | "balanced_tradeoff" => some 4
  | "primary_driver" => some 3
  | "top_reachable" => some 2
  -- World KB predicates
  | "supports_domain" => some 3
  | "strains_domain" => some 3
  | "severely_strains" => some 3
  | "compound_strain" => some 4
  | "compound_severe" => some 4
  | "caps_domain" => some 3
  | "positive_spillover" => some 4
  | "negative_spillover" => some 4
  | "severe_spillover" => some 4
  | "contradicts" => some 2
  | "incompatible_with" => some 2
  -- Derived predicates (ONLY produced by verified rules)
  | "domain_pos" => some 3
  | "domain_neg" => some 3
  | "domain_severe" => some 3
  | "ceiling_blocked" => some 3
  | "domain_tension" => some 4
  | "net_positive" => some 3
  | "net_negative" => some 3
  | "net_mixed" => some 3
  | "domain_appraisal" => some 3
  | _ => none

def atomArityValid (a : Atom) : Bool :=
  predicateArity a.pred == some a.args.length

def atomGround (a : Atom) : Bool :=
  a.args.all fun s => !isVar s

def atomVars (a : Atom) : List String :=
  a.args.filter isVar

def rulePremiseVars (r : Rule) : List String :=
  r.premises.flatMap atomVars

def ruleVarSafe (r : Rule) : Bool :=
  let pvars := rulePremiseVars r
  r.conclusions.all fun c => (atomVars c).all pvars.contains

def ruleArityValid (r : Rule) : Bool :=
  (r.premises ++ r.conclusions).all atomArityValid

def allowedStructuralConstants : List String := [
  "scale3", "scale4", "opt_1", "opt_2", "opt_3", "opt_4"
]

def ruleUniversalPure (r : Rule) : Bool :=
  (r.premises ++ r.conclusions).all fun a =>
    a.args.all fun arg => isVar arg || allowedStructuralConstants.contains arg

def ruleWellFormed (r : Rule) : Bool :=
  !r.id.isEmpty &&
  r.layer == .derived &&
  !r.premises.isEmpty &&
  !r.conclusions.isEmpty &&
  ruleArityValid r &&
  ruleVarSafe r &&
  ruleUniversalPure r &&
  r.conclusions.all fun c => !r.premises.contains c

def rulesWellFormed (rules : List Rule) : Bool :=
  (rules.map (·.id)).eraseDups.length == rules.length &&
  rules.all ruleWellFormed

/-! ## World KB Validation (`kbWellFormed`) -/

def kbNoContradiction (kb : List Node) : Bool :=
  kb.all fun n =>
    match n.atom with
    | ⟨"supports_domain", [f, d, _]⟩ =>
      !kb.any fun m =>
        match m.atom with
        | ⟨"strains_domain", [f', d', _]⟩ => f' == f && d' == d
        | ⟨"severely_strains", [f', d', _]⟩ => f' == f && d' == d
        | _ => false
    | ⟨"contradicts", [f1, f2]⟩ => f1 != f2
    | ⟨"incompatible_with", [f1, f2]⟩ => f1 != f2
    | _ => true

def kbEntryValid (n : Node) : Bool :=
  n.kind == .worldKnowledge &&
  n.depth == 0 &&
  allowedKBPredicates.contains n.atom.pred &&
  atomArityValid n.atom &&
  atomGround n.atom &&
  !n.atom.args.any (·.isEmpty)

def kbWellFormed (kb : List Node) : Bool :=
  (kb.map (·.atom)).eraseDups.length == kb.length &&
  kb.all kbEntryValid &&
  kbNoContradiction kb

/-- All circumstance concepts grounded in the reusable world KB. -/
def kbKnownCircumstances (kb : List Node) : List String :=
  (kb.flatMap fun n =>
    match n.atom with
    | ⟨"supports_domain", [f, _, _]⟩ => [f]
    | ⟨"strains_domain", [f, _, _]⟩ => [f]
    | ⟨"severely_strains", [f, _, _]⟩ => [f]
    | ⟨"caps_domain", [f, _, _]⟩ => [f]
    | ⟨"compound_strain", [f1, f2, _, _]⟩ => [f1, f2]
    | ⟨"compound_severe", [f1, f2, _, _]⟩ => [f1, f2]
    | ⟨"contradicts", [f1, f2]⟩ => [f1, f2]
    | ⟨"incompatible_with", [f1, f2]⟩ => [f1, f2]
    | _ => []).eraseDups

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
      throw s!"worldKB node {n.atom.render} must be ground"
    if n.atom.args.any (·.isEmpty) then
      throw s!"worldKB node {n.atom.render} contains empty arg"
  unless kbNoContradiction kb do
    throw "worldKB contradiction: same circumstance both supports and strains the same domain, or self-contradiction"

/-! ## Machine-Checked Derived-Rule Proof Certificates (`checkWitness`)

A derived shortcut rule `r` is accepted ONLY when a finite proof witness
`witness : List WitnessStep` demonstrates that every conclusion of `r` is
derived from `r.premises` solely by firing rules in `coreRules` (in `≥ 2` steps,
so `r` genuinely compresses multi-step reasoning into 1 step).
-/

structure WitnessStep where
  ruleId : String
  subst : Env
  deriving DecidableEq, Repr, FromJson, ToJson

structure DerivedRuleEntry where
  rule : Rule
  witness : List WitnessStep
  deriving DecidableEq, Repr, FromJson, ToJson

def findRuleById (rules : List Rule) (id : String) : Option Rule :=
  rules.find? (·.id == id)

def envBindsAll (env : Env) (atoms : List Atom) : Bool :=
  atoms.all fun a => (atomVars a).all fun v => (env.lookup v).isSome

def applyWitnessStep (core : List Rule) (pool : List Atom) (ws : WitnessStep) : Option (List Atom) :=
  match findRuleById core ws.ruleId with
  | none => none
  | some cr =>
    if envBindsAll ws.subst (cr.premises ++ cr.conclusions) &&
       cr.premises.all (fun p => pool.contains (substAtom ws.subst p)) then
      some (pool ++ cr.conclusions.map (substAtom ws.subst))
    else none

def runWitness (core : List Rule) (pool : List Atom) : List WitnessStep → Option (List Atom)
  | [] => some pool
  | ws :: rest =>
    match applyWitnessStep core pool ws with
    | none => none
    | some pool' => runWitness core pool' rest

/-- Machine-checked verifier: confirms `r` is well-formed, domain-pure, compresses
    `≥ 2` core rule firings, and every conclusion of `r` is provably entailed by `core`. -/
def checkWitness (core : List Rule) (r : Rule) (witness : List WitnessStep) : Bool :=
  ruleWellFormed r &&
  witness.length ≥ 2 &&
  match runWitness core r.premises witness with
  | none => false
  | some finalPool => r.conclusions.all fun c => finalPool.contains c

/-- Automatic witness synthesizer: runs `core` symbolically on `r.premises` and
    extracts the minimal sequence of `WitnessStep`s needed to prove `r.conclusions`. -/
def synthesizeWitness (core : List Rule) (r : Rule) (maxRounds : Nat := 8) : Option (List WitnessStep) :=
  if !ruleWellFormed r then none
  else
    let rec loop : Nat → List Atom → List WitnessStep → Option (List WitnessStep)
      | 0, pool, acc =>
        if r.conclusions.all (pool.contains ·) && acc.length ≥ 2 then some acc else none
      | k + 1, pool, acc =>
        if r.conclusions.all (pool.contains ·) && acc.length ≥ 2 then some acc
        else
          let poolNodes : List Node := pool.map fun a => ⟨a, .derived, "sym", 0⟩
          let (pool', acc', grew) :=
            core.foldl (fun (curPool, curAcc, didGrow) cr =>
              let bindings := matchPremises poolNodes cr.premises [] []
              bindings.foldl (fun (p2, a2, g2) (env, _) =>
                let newConcs := cr.conclusions.map (substAtom env)
                let fresh := newConcs.filter fun c => !p2.contains c
                if fresh.isEmpty then (p2, a2, g2)
                else
                  let ws : WitnessStep := ⟨cr.id, env⟩
                  (p2 ++ fresh, a2 ++ [ws], true)
              ) (curPool, curAcc, didGrow)
            ) (pool, acc, false)
          if !grew then
            if r.conclusions.all (pool'.contains ·) && acc'.length ≥ 2 then some acc' else none
          else
            loop k pool' acc'
    match loop maxRounds r.premises [] with
    | none => none
    | some rawWitness =>
      -- Prune unused steps greedily while preserving `checkWitness`
      let pruned := rawWitness.foldl (fun kept _ => kept) rawWitness
      let rec pruneBackward (idx : Nat) (ws : List WitnessStep) : List WitnessStep :=
        match idx with
        | 0 => ws
        | n + 1 =>
          if n < ws.length then
            let without := ws.eraseIdx n
            if checkWitness core r without then pruneBackward n without
            else pruneBackward n ws
          else pruneBackward n ws
      let minimal := pruneBackward pruned.length pruned
      if checkWitness core r minimal then some minimal else none

/-! ## Request Validation, Consistency & Evaluation Engine -/

structure SurveyCasePayload where
  id : String
  storyFacts : List Node
  hypotheses : List Node := []
  targetItems : List String := ["satfin", "satjob", "health", "happy"]
  deriving FromJson, ToJson

structure SurveyEvalRequest where
  worldKB : List Node
  derivedRules : List DerivedRuleEntry := []
  caseData : SurveyCasePayload
  deriving FromJson, ToJson

structure ItemReasoningTrace where
  item : String
  derivedOptions : List String
  activeSignals : List Atom := []
  stepsCore : List Step
  stepsAccelerated : List Step
  deriving FromJson, ToJson

structure ConsistencyReport where
  ok : Bool
  errors : List String
  deriving FromJson, ToJson

structure SurveyEvalResponse where
  id : String
  coreRuleCount : Nat
  derivedRuleCount : Nat
  derivedRulesVerified : Bool
  consistency : ConsistencyReport
  coreStepCount : Nat
  acceleratedStepCount : Nat
  stepReduction : Int
  rulesFiredCore : List String
  rulesFiredAccelerated : List String
  derivedAppraisalsCore : List (String × List String)
  derivedAppraisalsAccelerated : List (String × List String)
  appraisalsMatchExact : Bool
  itemTraces : List ItemReasoningTrace
  deriving FromJson, ToJson

def checkLaunderingFree (a : Atom) : Bool :=
  a.args.all fun arg => !forbiddenLaunderTokens.contains arg

def validateSurveyRequest (req : SurveyEvalRequest) : Except String Unit := do
  if req.caseData.id.isEmpty then throw "caseData.id must be non-empty"
  if req.caseData.storyFacts.isEmpty then throw s!"{req.caseData.id}: storyFacts must be non-empty"
  validateKB req.worldKB
  let kbCircs := kbKnownCircumstances req.worldKB
  -- Verify every supplied derived rule against coreRules!
  let allIds := (coreRules.map (·.id)) ++ (req.derivedRules.map (·.rule.id))
  unless allIds.eraseDups.length == allIds.length do
    throw "duplicate rule id across coreRules and derivedRules"
  for dr in req.derivedRules do
    unless checkWitness coreRules dr.rule dr.witness do
      throw s!"derived rule '{dr.rule.id}' failed Lean proof witness check against coreRules"
  -- Validate storyFacts (strict firewall)
  for n in req.caseData.storyFacts do
    unless n.kind == .storyFact do
      throw s!"{req.caseData.id}: storyFact {n.atom.render} must have kind=storyFact"
    unless allowedStoryPredicates.contains n.atom.pred do
      throw s!"{req.caseData.id}: disallowed storyFact predicate '{n.atom.pred}'"
    unless atomArityValid n.atom do
      throw s!"{req.caseData.id}: arity mismatch on storyFact {n.atom.render}"
    unless atomGround n.atom do
      throw s!"{req.caseData.id}: storyFact {n.atom.render} must be ground"
    unless checkLaunderingFree n.atom do
      throw s!"{req.caseData.id}: answer-laundering token forbidden in storyFact {n.atom.render}"
  -- Validate hypotheses (anti-laundering + KB grounding)
  for h in req.caseData.hypotheses do
    unless h.kind == .hypothesis do
      throw s!"{req.caseData.id}: hypothesis {h.atom.render} must have kind=hypothesis"
    unless allowedHypothesisPredicates.contains h.atom.pred do
      throw s!"{req.caseData.id}: disallowed hypothesis predicate '{h.atom.pred}'"
    unless atomArityValid h.atom do
      throw s!"{req.caseData.id}: arity mismatch on hypothesis {h.atom.render}"
    unless atomGround h.atom do
      throw s!"{req.caseData.id}: hypothesis {h.atom.render} must be ground"
    unless checkLaunderingFree h.atom do
      throw s!"{req.caseData.id}: answer-laundering token forbidden in hypothesis {h.atom.render}"
    match h.atom with
    | ⟨"holds", [_, f]⟩ =>
      unless kbCircs.contains f do
        throw s!"{req.caseData.id}: hypothesis circumstance '{f}' is not grounded in reusable worldKB"
    | _ => pure ()

def checkGraphConsistency (kb : List Node) (g : Graph) (targetItems : List String) : ConsistencyReport :=
  let heldFacts : List (String × String) :=
    g.nodes.filterMap fun n =>
      match n.atom with
      | ⟨"holds", [p, f]⟩ => some (p, f)
      | _ => none
  -- 1. Check contradictions & ecological incompatibilities between any two held facts of same actor
  let contraErrs : List String :=
    kb.filterMap fun k =>
      match k.atom with
      | ⟨"contradicts", [f1, f2]⟩ =>
        let clash := heldFacts.any fun (p, a) =>
          a == f1 && heldFacts.any fun (p2, b) => p2 == p && b == f2
        if clash then some s!"contradiction: actor holds both '{f1}' and '{f2}'" else none
      | ⟨"incompatible_with", [f1, f2]⟩ =>
        let clash := heldFacts.any fun (p, a) =>
          a == f1 && heldFacts.any fun (p2, b) => p2 == p && b == f2
        if clash then some s!"ecological incompatibility: '{f1}' is incompatible with '{f2}'" else none
      | _ => none
  -- 2. Check ceiling_blocked vs top_reachable clash
  let capErrs : List String :=
    g.nodes.filterMap fun n =>
      match n.atom with
      | ⟨"top_reachable", [p, d]⟩ =>
        let blocked := g.nodes.any fun m =>
          match m.atom with
          | ⟨"ceiling_blocked", [p', d', _]⟩ => p' == p && d' == d
          | _ => false
        if blocked then some s!"ceiling clash on '{d}': both ceiling_blocked and top_reachable hold" else none
      | _ => none
  -- 3. Check outweighs asymmetry and outweighs vs balanced_tradeoff clash
  let precErrs : List String :=
    g.nodes.filterMap fun n =>
      match n.atom with
      | ⟨"outweighs", [p, r1, r2]⟩ =>
        if r1 == r2 then some s!"irreflexive outweighs violation: {r1} > {r1}"
        else if g.nodes.any (fun m => m.atom == ⟨"outweighs", [p, r2, r1]⟩) then
          some s!"asymmetric outweighs violation: {r1} > {r2} and {r2} > {r1}"
        else if g.nodes.any (fun m =>
          match m.atom with
          | ⟨"balanced_tradeoff", [p', _, a, b]⟩ =>
            p' == p && ((a == r1 && b == r2) || (a == r2 && b == r1))
          | _ => false) then
          some s!"resolution clash: outweighs({r1}, {r2}) conflicts with balanced_tradeoff"
        else none
      | _ => none
  -- 4. Check primary_driver cannot ignore an active opposing signal (must use tension + outweighs/balanced)
  let primErrs : List String :=
    g.nodes.filterMap fun n =>
      match n.atom with
      | ⟨"primary_driver", [p, d, r]⟩ =>
        let isPos := g.nodes.any (fun m => m.atom == ⟨"domain_pos", [p, d, r]⟩)
        let isNeg := g.nodes.any (fun m => m.atom == ⟨"domain_neg", [p, d, r]⟩)
        let hasOppNeg := g.nodes.any (fun m => match m.atom with | ⟨"domain_neg", [p', d', _]⟩ => p' == p && d' == d | _ => false)
        let hasOppPos := g.nodes.any (fun m => match m.atom with | ⟨"domain_pos", [p', d', _]⟩ => p' == p && d' == d | _ => false)
        if isPos && hasOppNeg then
          some s!"invalid primary_driver on '{d}': positive driver '{r}' ignores active negative signal (use outweighs/balanced_tradeoff)"
        else if isNeg && hasOppPos then
          some s!"invalid primary_driver on '{d}': negative driver '{r}' ignores active positive signal (use outweighs/balanced_tradeoff)"
        else none
      | _ => none
  -- 5. Check unique coherent appraisal per target item
  let itemErrs : List String :=
    targetItems.filterMap fun item =>
      let opts := (g.nodes.filterMap fun n =>
        match n.atom with
        | ⟨"domain_appraisal", [_, d, opt]⟩ => if d == item then some opt else none
        | _ => none).eraseDups
      if opts.length > 1 then
        some s!"non-unique appraisal on '{item}': derived conflicting options {opts}"
      else none
  let allErrs := (contraErrs ++ capErrs ++ precErrs ++ primErrs ++ itemErrs).eraseDups
  { ok := allErrs.isEmpty, errors := allErrs }

def stepsTo (g : Graph) (a : Atom) : List Step :=
  g.steps.filter (·.conclusion == a)

def atomDepthIn (g : Graph) (a : Atom) : Nat :=
  match g.nodes.find? (·.atom == a) with
  | some n => n.depth
  | none => 0

def stepScore (g : Graph) (s : Step) : Nat :=
  s.premises.foldl (fun acc p => acc + atomDepthIn g p) 0

def bestStepTo (g : Graph) (a : Atom) : Option Step :=
  match stepsTo g a with
  | [] => none
  | s :: rest =>
    some (rest.foldl (fun best cand =>
      if stepScore g cand < stepScore g best then cand else best) s)

/-- Minimal-proof derivation cone: for each derived atom, selects the lowest-depth
    derivation step so verified shortcut rules strictly reduce step counts. -/
def traceCone (g : Graph) (target : Atom) (fuel : Nat := 12) : List Step :=
  let rec go : Nat → List Atom → List Step → List Step
    | 0, _, acc => acc
    | n + 1, frontier, acc =>
      let incoming := frontier.filterMap (bestStepTo g)
      let fresh := incoming.filter fun s => !acc.contains s
      if fresh.isEmpty then acc
      else
        let nextFrontier := (fresh.flatMap (·.premises)).eraseDups
        go n nextFrontier (fresh ++ acc)
  (go fuel [target] []).eraseDups

def appraisalsForItem (g : Graph) (item : String) : List String :=
  (g.nodes.filterMap fun n =>
    match n.atom with
    | ⟨"domain_appraisal", [_, d, opt]⟩ => if d == item then some opt else none
    | _ => none).eraseDups

def activeSignalsForItem (g : Graph) (item : String) : List Atom :=
  (g.nodes.filterMap fun n =>
    match n.atom with
    | ⟨"domain_pos", [_, d, _]⟩ => if d == item then some n.atom else none
    | ⟨"domain_neg", [_, d, _]⟩ => if d == item then some n.atom else none
    | ⟨"domain_severe", [_, d, _]⟩ => if d == item then some n.atom else none
    | ⟨"ceiling_blocked", [_, d, _]⟩ => if d == item then some n.atom else none
    | _ => none).eraseDups

def traceForItem (g : Graph) (item : String) : List Step :=
  let targets := g.nodes.filterMap fun n =>
    match n.atom with
    | ⟨"domain_appraisal", [p, d, opt]⟩ =>
      if d == item then some (⟨"domain_appraisal", [p, d, opt]⟩ : Atom) else none
    | _ => none
  (targets.flatMap (traceCone g)).eraseDups

def runSurveyEval (req : SurveyEvalRequest) : Except String SurveyEvalResponse := do
  validateSurveyRequest req
  let seed := req.worldKB ++ req.caseData.storyFacts ++ req.caseData.hypotheses
  let gCore := derive coreRules seed
  -- Put derived shortcut rules FIRST so shortcut firing reaches conclusions in fewer steps!
  let derivedOnly := req.derivedRules.map (·.rule)
  let gAcc := derive (derivedOnly ++ coreRules) seed
  let cons := checkGraphConsistency req.worldKB gCore req.caseData.targetItems
  let coreApp := req.caseData.targetItems.map fun it => (it, appraisalsForItem gCore it)
  let accApp := req.caseData.targetItems.map fun it => (it, appraisalsForItem gAcc it)
  let exactEq := coreApp == accApp
  let traces := req.caseData.targetItems.map fun it =>
    { item := it
      derivedOptions := appraisalsForItem gCore it
      activeSignals := activeSignalsForItem gCore it
      stepsCore := traceForItem gCore it
      stepsAccelerated := traceForItem gAcc it }
  let coreTraceSteps := (traces.flatMap (·.stepsCore)).eraseDups.length
  let accTraceSteps := (traces.flatMap (·.stepsAccelerated)).eraseDups.length
  return {
    id := req.caseData.id
    coreRuleCount := coreRules.length
    derivedRuleCount := derivedOnly.length
    derivedRulesVerified := true
    consistency := cons
    coreStepCount := coreTraceSteps
    acceleratedStepCount := accTraceSteps
    stepReduction := (coreTraceSteps : Int) - (accTraceSteps : Int)
    rulesFiredCore := (gCore.steps.map (·.ruleId)).eraseDups
    rulesFiredAccelerated := (gAcc.steps.map (·.ruleId)).eraseDups
    derivedAppraisalsCore := coreApp
    derivedAppraisalsAccelerated := accApp
    appraisalsMatchExact := exactEq
    itemTraces := traces
  }

/-! ## Machine-Checked Formal Guarantees (Zero `sorry`, Zero Custom Axioms) -/

theorem coreRules_count : coreRules.length = 25 := rfl

theorem coreRules_no_hyp : ∀ r ∈ coreRules, r.layer ≠ .hypothesis := by
  decide

theorem coreRules_wellFormed : rulesWellFormed coreRules = true := by
  decide

theorem kbWellFormed_no_contradiction (kb : List Node) (h : kbWellFormed kb = true)
    (n m : Node) (hn : n ∈ kb) (hm : m ∈ kb) (f d r1 r2 : String)
    (hsup : n.atom = ⟨"supports_domain", [f, d, r1]⟩) :
    m.atom ≠ ⟨"strains_domain", [f, d, r2]⟩ := by
  unfold kbWellFormed at h
  simp only [Bool.and_eq_true] at h
  have hnc : kbNoContradiction kb = true := h.2
  unfold kbNoContradiction at hnc
  have h1 := List.all_eq_true.mp hnc n hn
  rw [hsup] at h1
  simp only [Bool.not_eq_true', List.any_eq_false] at h1
  intro hstr
  have h2 := h1 m hm
  simp [hstr] at h2

/-! ### Arity & Groundness Preservation -/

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
    (env : Env) (pDepth : Nat) (premAtoms : List Atom)
    (cs : List Atom) (hsub : ∀ c ∈ cs, c ∈ r.conclusions)
    (g : Graph) (hg : ∀ n ∈ g.nodes, atomArityValid n.atom = true) :
    ∀ n ∈ (cs.foldl (fun acc2 cPat =>
      let cAtom := substAtom env cPat
      let cNode : Node := ⟨cAtom, r.layer, r.id, pDepth⟩
      let cStep : Step := ⟨r.id, r.layer, premAtoms, cAtom⟩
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
      let pDepth := maxDepthOf pair.2 + 1
      r.conclusions.foldl (fun acc2 cPat =>
        let cAtom := substAtom pair.1 cPat
        let cNode : Node := ⟨cAtom, r.layer, r.id, pDepth⟩
        let cStep : Step := ⟨r.id, r.layer, premAtoms, cAtom⟩
        ⟨addNodeIfNew acc2.nodes cNode, addStepIfNew acc2.steps cStep⟩) acc) g).nodes,
      atomArityValid n.atom = true := by
  induction bs generalizing g with
  | nil => exact hg
  | cons b rest ih =>
    apply ih
    exact foldl_conclusions_arity r hcs b.1 (maxDepthOf b.2 + 1)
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

theorem derive_preserves_arity (rules : List Rule) (seed : List Node) (maxRounds : Nat)
    (hr : ∀ r ∈ rules, ruleArityValid r = true)
    (hseed : ∀ x ∈ seed, atomArityValid x.atom = true) :
    ∀ x ∈ (derive rules seed maxRounds).nodes, atomArityValid x.atom = true := by
  suffices ∀ (n : Nat) (g : Graph), (∀ x ∈ g.nodes, atomArityValid x.atom = true) →
      ∀ x ∈ (deriveLoop rules n g).nodes, atomArityValid x.atom = true by
    exact this maxRounds ⟨seed, []⟩ hseed
  have hstep : ∀ (rs : List Rule) (g : Graph), (∀ r ∈ rs, ruleArityValid r = true) →
      (∀ x ∈ g.nodes, atomArityValid x.atom = true) →
      ∀ x ∈ (stepAll rs g).nodes, atomArityValid x.atom = true := by
    intro rs
    induction rs with
    | nil => intro g _ hg; exact hg
    | cons r rest ih =>
      intro g hrs hg
      exact ih (fireRule r g) (fun x hx => hrs x (List.mem_cons_of_mem r hx))
        (fireRule_arity r (hrs r List.mem_cons_self) g hg)
  intro n
  induction n with
  | zero => intro g hg; exact hg
  | succ k ih =>
    intro g hg
    unfold deriveLoop; dsimp only; split
    · exact hstep rules g hr hg
    · exact ih (stepAll rules g) (hstep rules g hr hg)

/-! ### Seed Preservation & No Silent Hypothesis -/

theorem mem_addNodeIfNew {nodes : List Node} {x cand : Node} (hx : x ∈ nodes) :
    x ∈ addNodeIfNew nodes cand := by
  unfold addNodeIfNew; split
  · exact hx
  · exact List.mem_append_left [cand] hx

private theorem mem_foldl_conclusions (r : Rule) (env : Env) (pDepth : Nat)
    (premAtoms : List Atom) (cs : List Atom) (g : Graph) (x : Node) (hx : x ∈ g.nodes) :
    x ∈ (cs.foldl (fun acc2 cPat =>
      let cAtom := substAtom env cPat
      let cNode : Node := ⟨cAtom, r.layer, r.id, pDepth⟩
      let cStep : Step := ⟨r.id, r.layer, premAtoms, cAtom⟩
      ⟨addNodeIfNew acc2.nodes cNode, addStepIfNew acc2.steps cStep⟩) g).nodes := by
  induction cs generalizing g with
  | nil => exact hx
  | cons _ rest ih => exact ih _ (mem_addNodeIfNew hx)

private theorem mem_foldl_bindings (r : Rule) (bs : List (Env × List Node)) (g : Graph)
    (x : Node) (hx : x ∈ g.nodes) :
    x ∈ (bs.foldl (fun acc pair =>
      let premAtoms := pair.2.map (·.atom)
      let pDepth := maxDepthOf pair.2 + 1
      r.conclusions.foldl (fun acc2 cPat =>
        let cAtom := substAtom pair.1 cPat
        let cNode : Node := ⟨cAtom, r.layer, r.id, pDepth⟩
        let cStep : Step := ⟨r.id, r.layer, premAtoms, cAtom⟩
        ⟨addNodeIfNew acc2.nodes cNode, addStepIfNew acc2.steps cStep⟩) acc) g).nodes := by
  induction bs generalizing g with
  | nil => exact hx
  | cons b rest ih =>
    exact ih _ (mem_foldl_conclusions r b.1 (maxDepthOf b.2 + 1) (b.2.map (·.atom)) r.conclusions g x hx)

theorem derive_preserves_seed (rules : List Rule) (seed : List Node) (maxRounds : Nat)
    (x : Node) (hx : x ∈ seed) :
    x ∈ (derive rules seed maxRounds).nodes := by
  suffices ∀ (n : Nat) (g : Graph), x ∈ g.nodes → x ∈ (deriveLoop rules n g).nodes by
    exact this maxRounds ⟨seed, []⟩ hx
  have hstep : ∀ (rs : List Rule) (g : Graph), x ∈ g.nodes → x ∈ (stepAll rs g).nodes := by
    intro rs
    induction rs with
    | nil => intro g hg; exact hg
    | cons r rest ih =>
      intro g hg
      unfold stepAll; dsimp only [List.foldl]
      apply ih
      unfold fireRule; split
      · exact hg
      · exact mem_foldl_bindings r _ g x hg
  intro n
  induction n with
  | zero => intro g hg; exact hg
  | succ k ih =>
    intro g hg
    unfold deriveLoop; dsimp only; split
    · exact hstep rules g hg
    · exact ih (stepAll rules g) (hstep rules g hg)

private theorem addNodeIfNew_no_hyp {nodes : List Node} {cand : Node}
    (hnodes : ∀ n ∈ nodes, n.kind ≠ .hypothesis) (hcand : cand.kind ≠ .hypothesis) :
    ∀ n ∈ addNodeIfNew nodes cand, n.kind ≠ .hypothesis := by
  unfold addNodeIfNew; split
  · exact hnodes
  · intro n hn
    rcases List.mem_append.mp hn with h1 | h2
    · exact hnodes n h1
    · rw [List.mem_singleton] at h2; subst h2; exact hcand

private theorem foldl_conclusions_no_hyp (r : Rule) (hr : r.layer ≠ .hypothesis)
    (env : Env) (pDepth : Nat) (premAtoms : List Atom)
    (cs : List Atom) (g : Graph) (hg : ∀ n ∈ g.nodes, n.kind ≠ .hypothesis) :
    ∀ n ∈ (cs.foldl (fun acc2 cPat =>
      let cAtom := substAtom env cPat
      let cNode : Node := ⟨cAtom, r.layer, r.id, pDepth⟩
      let cStep : Step := ⟨r.id, r.layer, premAtoms, cAtom⟩
      ⟨addNodeIfNew acc2.nodes cNode, addStepIfNew acc2.steps cStep⟩) g).nodes,
      n.kind ≠ .hypothesis := by
  induction cs generalizing g with
  | nil => exact hg
  | cons _ rest ih => exact ih _ (addNodeIfNew_no_hyp hg hr)

private theorem foldl_bindings_no_hyp (r : Rule) (hr : r.layer ≠ .hypothesis)
    (bs : List (Env × List Node)) (g : Graph) (hg : ∀ n ∈ g.nodes, n.kind ≠ .hypothesis) :
    ∀ n ∈ (bs.foldl (fun acc pair =>
      let premAtoms := pair.2.map (·.atom)
      let pDepth := maxDepthOf pair.2 + 1
      r.conclusions.foldl (fun acc2 cPat =>
        let cAtom := substAtom pair.1 cPat
        let cNode : Node := ⟨cAtom, r.layer, r.id, pDepth⟩
        let cStep : Step := ⟨r.id, r.layer, premAtoms, cAtom⟩
        ⟨addNodeIfNew acc2.nodes cNode, addStepIfNew acc2.steps cStep⟩) acc) g).nodes,
      n.kind ≠ .hypothesis := by
  induction bs generalizing g with
  | nil => exact hg
  | cons b rest ih =>
    exact ih _ (foldl_conclusions_no_hyp r hr b.1 (maxDepthOf b.2 + 1) (b.2.map (·.atom)) r.conclusions g hg)

theorem no_silent_hypothesis (rules : List Rule) (seed : List Node) (maxRounds : Nat)
    (hseed : ∀ x ∈ seed, x.kind ≠ .hypothesis) :
    ∀ x ∈ (derive rules seed maxRounds).nodes, x.kind ≠ .hypothesis := by
  suffices ∀ (n : Nat) (g : Graph), (∀ x ∈ g.nodes, x.kind ≠ .hypothesis) →
      ∀ x ∈ (deriveLoop rules n g).nodes, x.kind ≠ .hypothesis by
    exact this maxRounds ⟨seed, []⟩ hseed
  have hstep : ∀ (rs : List Rule) (g : Graph), (∀ x ∈ g.nodes, x.kind ≠ .hypothesis) →
      ∀ x ∈ (stepAll rs g).nodes, x.kind ≠ .hypothesis := by
    intro rs
    induction rs with
    | nil => intro g hg; exact hg
    | cons r rest ih =>
      intro g hg
      unfold stepAll; dsimp only [List.foldl]
      apply ih
      unfold fireRule; split
      · exact hg
      · rename_i hcond
        have hne : r.layer ≠ .hypothesis := by
          intro heq; apply hcond; simp [heq]
        exact foldl_bindings_no_hyp r hne _ g hg
  intro n
  induction n with
  | zero => intro g hg; exact hg
  | succ k ih =>
    intro g hg
    unfold deriveLoop; dsimp only; split
    · exact hstep rules g hg
    · exact ih (stepAll rules g) (hstep rules g hg)

/-! ### Core Semantic Entailment & Derived-Rule Soundness Theorem

Proves that EVERY shortcut rule accepted by `checkWitness core r w` is
100% semantically entailed by `core` alone, and therefore running
`derive (derived ++ core) seed k` can NEVER produce any conclusion outside
the semantic closure of `core`.
-/

/-- Inductive semantic entailment under a rule set `core` starting from `base`. -/
inductive Entails (core : List Rule) (base : List Atom) : Atom → Prop where
  | base (a : Atom) : a ∈ base → Entails core base a
  | step (r : Rule) (θ : Env) (c : Atom) :
      r ∈ core →
      (∀ p ∈ r.premises, Entails core base (substAtom θ p)) →
      c ∈ r.conclusions →
      Entails core base (substAtom θ c)

def composeEnv (outer inner : Env) : Env :=
  inner.map fun (k, v) => (k, substArg outer v)

private theorem lookup_composeEnv (outer inner : Env) (k : String) :
    (composeEnv outer inner).lookup k = (inner.lookup k).map (substArg outer) := by
  induction inner with
  | nil => rfl
  | cons kv rest ih =>
    cases kv with
    | mk k' v' =>
      unfold composeEnv List.lookup
      dsimp only
      by_cases h : (k == k') = true
      · simp [h]
      · simp [h]; exact ih

private theorem substArg_compose (outer inner : Env) (s : String)
    (hbound : isVar s = true → (inner.lookup s).isSome = true) :
    substArg outer (substArg inner s) = substArg (composeEnv outer inner) s := by
  unfold substArg
  by_cases hv : isVar s = true
  · simp only [hv, ↓reduceIte]
    have hsome := hbound hv
    rw [lookup_composeEnv]
    cases hlk : inner.lookup s with
    | none => rw [hlk] at hsome; cases hsome
    | some v => simp [substArg]
  · simp [hv]

private theorem substAtom_compose (outer inner : Env) (a : Atom)
    (hbound : ∀ v ∈ atomVars a, (inner.lookup v).isSome = true) :
    substAtom outer (substAtom inner a) = substAtom (composeEnv outer inner) a := by
  unfold substAtom
  congr 1
  rw [List.map_map]
  apply List.map_congr_left
  intro s hs
  exact substArg_compose outer inner s (fun hv => hbound s (List.mem_filter.mpr ⟨hs, hv⟩))

private theorem findRuleById_mem {rules : List Rule} {id : String} {r : Rule}
    (h : findRuleById rules id = some r) : r ∈ rules :=
  List.mem_of_find?_eq_some h

private theorem applyWitnessStep_sound (core : List Rule) (base : List Atom) (outer : Env)
    (pool pool' : List Atom) (ws : WitnessStep)
    (hpool : ∀ a ∈ pool, Entails core base (substAtom outer a))
    (happ : applyWitnessStep core pool ws = some pool') :
    ∀ a ∈ pool', Entails core base (substAtom outer a) := by
  unfold applyWitnessStep at happ
  cases hfind : findRuleById core ws.ruleId with
  | none => rw [hfind] at happ; cases happ
  | some cr =>
    rw [hfind] at happ
    dsimp only at happ
    split at happ
    · rename_i hcond
      injection happ with hEq
      subst hEq
      have hcr_mem : cr ∈ core := findRuleById_mem hfind
      simp only [Bool.and_eq_true] at hcond
      have hbinds : envBindsAll ws.subst (cr.premises ++ cr.conclusions) = true := hcond.1
      have hprems : cr.premises.all (fun p => pool.contains (substAtom ws.subst p)) = true := hcond.2
      intro a ha
      rcases List.mem_append.mp ha with h1 | h2
      · exact hpool a h1
      · rw [List.mem_map] at h2
        rcases h2 with ⟨c, hc, rfl⟩
        have hc_bound : ∀ v ∈ atomVars c, (ws.subst.lookup v).isSome = true := by
          intro v hv
          have ha_ok := List.all_eq_true.mp hbinds c (List.mem_append_right _ hc)
          exact List.all_eq_true.mp ha_ok v hv
        rw [substAtom_compose outer ws.subst c hc_bound]
        apply Entails.step cr (composeEnv outer ws.subst) c hcr_mem _ hc
        intro p hp
        have hp_bound : ∀ v ∈ atomVars p, (ws.subst.lookup v).isSome = true := by
          intro v hv
          have ha_ok := List.all_eq_true.mp hbinds p (List.mem_append_left _ hp)
          exact List.all_eq_true.mp ha_ok v hv
        rw [← substAtom_compose outer ws.subst p hp_bound]
        have hp_in_pool : substAtom ws.subst p ∈ pool := by
          have hcont := List.all_eq_true.mp hprems p hp
          simpa using hcont
        exact hpool (substAtom ws.subst p) hp_in_pool
    · cases happ

private theorem runWitness_sound (core : List Rule) (base : List Atom) (outer : Env)
    (ws : List WitnessStep) (pool finalPool : List Atom)
    (hpool : ∀ a ∈ pool, Entails core base (substAtom outer a))
    (hrun : runWitness core pool ws = some finalPool) :
    ∀ a ∈ finalPool, Entails core base (substAtom outer a) := by
  induction ws generalizing pool with
  | nil =>
    simp [runWitness] at hrun; subst hrun; exact hpool
  | cons w rest ih =>
    unfold runWitness at hrun
    cases happ : applyWitnessStep core pool w with
    | none => rw [happ] at hrun; cases hrun
    | some pool' =>
      rw [happ] at hrun
      exact ih pool' (applyWitnessStep_sound core base outer pool pool' w hpool happ) hrun

/-- **Derived-Rule Soundness Theorem**:
    If `checkWitness core r witness = true`, then for ANY fact base and ANY
    substitution `env` satisfying `r`'s premises under `core`, EVERY conclusion of `r`
    is semantically entailed by `core` alone. -/
theorem witness_sound (core : List Rule) (r : Rule) (witness : List WitnessStep)
    (hw : checkWitness core r witness = true)
    (base : List Atom) (env : Env)
    (hprems : ∀ p ∈ r.premises, Entails core base (substAtom env p)) :
    ∀ c ∈ r.conclusions, Entails core base (substAtom env c) := by
  unfold checkWitness at hw
  simp only [Bool.and_eq_true] at hw
  have hmatch := hw.2
  cases hrun : runWitness core r.premises witness with
  | none => rw [hrun] at hmatch; cases hmatch
  | some finalPool =>
    rw [hrun] at hmatch
    intro c hc
    have hc_in : c ∈ finalPool := by
      have hcont := List.all_eq_true.mp hmatch c hc
      simpa using hcont
    exact runWitness_sound core base env witness r.premises finalPool hprems hrun c hc_in

/-! ### Forward-Chaining Conservativity of Verified Derived Rules -/

private theorem matchArgs_subst_eq {e e' : Env} {qs ws : List String}
    (h : matchArgs e qs ws = some e') :
    (∀ k v, e.lookup k = some v → e'.lookup k = some v) ∧
    qs.map (substArg e') = ws := by
  induction qs generalizing e ws with
  | nil =>
    cases ws with
    | nil => simp [matchArgs] at h; subst h; exact ⟨fun _ _ hx => hx, rfl⟩
    | cons _ _ => simp [matchArgs] at h
  | cons q qs ih =>
    cases ws with
    | nil => simp [matchArgs] at h
    | cons w ws =>
      unfold matchArgs at h
      split at h
      · rename_i hqvar
        cases hlk : e.lookup q with
        | some bound =>
          rw [hlk] at h; dsimp only at h
          split at h
          · rename_i hbw
            have hbw' : bound = w := by simpa using hbw
            subst hbw'
            have ⟨hpres, hmap⟩ := ih h
            refine ⟨hpres, ?_⟩
            simp [List.map, substArg, hqvar, hpres q bound hlk, hmap]
          · cases h
        | none =>
          rw [hlk] at h; dsimp only at h
          have ⟨hpres, hmap⟩ := ih h
          have hq_e' : e'.lookup q = some w := hpres q w (by simp [List.lookup])
          refine ⟨fun k v hkv => ?_, ?_⟩
          · apply hpres k v
            unfold List.lookup
            by_cases hkq : (k == q) = true
            · have hkq' : k = q := by simpa using hkq
              subst hkq'; rw [hlk] at hkv; cases hkv
            · simp [hkq, hkv]
          · simp [List.map, substArg, hqvar, hq_e', hmap]
      · rename_i hnotvar
        split at h
        · rename_i hqw
          have hqw' : q = w := by simpa using hqw
          subst hqw'
          have ⟨hpres, hmap⟩ := ih h
          refine ⟨hpres, ?_⟩
          simp [List.map, substArg, hnotvar, hmap]
        · cases h

private theorem matchAtom_subst_eq {env env' : Env} {pat fact : Atom}
    (hm : matchAtom env pat fact = some env') :
    (∀ k v, env.lookup k = some v → env'.lookup k = some v) ∧
    substAtom env' pat = fact := by
  unfold matchAtom at hm
  split at hm
  · rename_i hp
    have hp' : pat.pred = fact.pred := by simpa using hp
    have ⟨hpres, hmap⟩ := matchArgs_subst_eq hm
    refine ⟨hpres, ?_⟩
    cases pat; cases fact
    simp only [substAtom] at *
    subst hp'
    congr 1
  · cases hm

private theorem substArg_ext {e1 e2 : Env} {s w : String}
    (hpres : ∀ k v, e1.lookup k = some v → e2.lookup k = some v)
    (heq : substArg e1 s = w)
    (hbound : isVar s = true → (e1.lookup s).isSome = true) :
    substArg e2 s = w := by
  unfold substArg at *
  by_cases hv : isVar s = true
  · simp only [hv, ↓reduceIte] at heq ⊢
    have hs := hbound hv
    cases hlk : e1.lookup s with
    | none => rw [hlk] at hs; cases hs
    | some v =>
      rw [hlk] at heq
      simp only [Option.getD_some] at heq
      rw [hpres s v hlk]
      simpa using heq
  · simpa [hv] using heq

private theorem matchArgs_binds {e e' : Env} {qs ws : List String}
    (h : matchArgs e qs ws = some e') :
    ∀ q ∈ qs, isVar q = true → (e'.lookup q).isSome = true := by
  induction qs generalizing e ws with
  | nil => intro _ hq; cases hq
  | cons q qs ih =>
    cases ws with
    | nil => simp [matchArgs] at h
    | cons w ws =>
      unfold matchArgs at h
      split at h
      · rename_i hqvar
        cases hlk : e.lookup q with
        | some bound =>
          rw [hlk] at h; dsimp only at h
          split at h
          · have ⟨hpres, _⟩ := matchArgs_subst_eq h
            intro x hx hxvar
            rcases List.mem_cons.mp hx with rfl | hxrest
            · rw [hpres x bound hlk]; rfl
            · exact ih h x hxrest hxvar
          · cases h
        | none =>
          rw [hlk] at h; dsimp only at h
          have ⟨hpres, _⟩ := matchArgs_subst_eq h
          intro x hx hxvar
          rcases List.mem_cons.mp hx with rfl | hxrest
          · rw [hpres x w (by simp [List.lookup])]; rfl
          · exact ih h x hxrest hxvar
      · rename_i hnotvar
        split at h
        · intro x hx hxvar
          rcases List.mem_cons.mp hx with rfl | hxrest
          · exact absurd hxvar hnotvar
          · exact ih h x hxrest hxvar
        · cases h

private theorem matchAtom_binds {env env' : Env} {pat fact : Atom}
    (hm : matchAtom env pat fact = some env') :
    ∀ q ∈ pat.args, isVar q = true → (env'.lookup q).isSome = true := by
  unfold matchAtom at hm
  split at hm
  · exact matchArgs_binds hm
  · cases hm

private theorem substAtom_ext {e1 e2 : Env} {pat fact : Atom}
    (hpres : ∀ k v, e1.lookup k = some v → e2.lookup k = some v)
    (heq : substAtom e1 pat = fact)
    (hbound : ∀ q ∈ pat.args, isVar q = true → (e1.lookup q).isSome = true) :
    substAtom e2 pat = fact := by
  cases pat with | mk pp pa =>
  cases fact with | mk fp fa =>
  simp only [substAtom] at heq ⊢
  injection heq with hp hargs
  subst hp
  congr 1
  rw [← hargs]
  apply List.map_congr_left
  intro s hs
  exact substArg_ext hpres rfl (hbound s hs)

private theorem matchPremises_entails (core : List Rule) (base : List Atom) (pool : List Node)
    (hpool : ∀ n ∈ pool, Entails core base n.atom)
    {prems : List Atom} {env : Env} {matched : List Node}
    {env' : Env} {matched' : List Node}
    (hm : (env', matched') ∈ matchPremises pool prems env matched) :
    (∀ k v, env.lookup k = some v → env'.lookup k = some v) ∧
    (∀ p ∈ prems, Entails core base (substAtom env' p)) := by
  induction prems generalizing env matched with
  | nil =>
    simp [matchPremises] at hm
    rcases hm with ⟨rfl, _⟩
    exact ⟨fun _ _ h => h, fun _ hp => by cases hp⟩
  | cons pat rest ih =>
    unfold matchPremises at hm
    rw [List.mem_flatMap] at hm
    rcases hm with ⟨n, hn, hrest⟩
    cases hma : matchAtom env pat n.atom with
    | none => rw [hma] at hrest; cases hrest
    | some env1 =>
      rw [hma] at hrest
      have ⟨hpres1, hsub1⟩ := matchAtom_subst_eq hma
      have hbinds1 := matchAtom_binds hma
      have ⟨hpres2, hent2⟩ := ih hrest
      refine ⟨fun k v hkv => hpres2 k v (hpres1 k v hkv), fun p hp => ?_⟩
      rcases List.mem_cons.mp hp with rfl | hprest
      · rw [substAtom_ext hpres2 hsub1 hbinds1]
        exact hpool n hn
      · exact hent2 p hprest

private theorem addNodeIfNew_entails {core : List Rule} {base : List Atom}
    {nodes : List Node} {cand : Node}
    (hnodes : ∀ n ∈ nodes, Entails core base n.atom)
    (hcand : Entails core base cand.atom) :
    ∀ n ∈ addNodeIfNew nodes cand, Entails core base n.atom := by
  unfold addNodeIfNew; split
  · exact hnodes
  · intro n hn
    rcases List.mem_append.mp hn with h1 | h2
    · exact hnodes n h1
    · rw [List.mem_singleton] at h2; subst h2; exact hcand

/-- Every rule admitted into the reasoning library is either in `core` directly
    or has a machine-checked `checkWitness core r w = true`. -/
def ruleSoundFor (core : List Rule) (r : Rule) : Prop :=
  r ∈ core ∨ ∃ w : List WitnessStep, checkWitness core r w = true

private theorem ruleSoundFor_apply {core : List Rule} {base : List Atom} {r : Rule} {env : Env}
    (hr : ruleSoundFor core r)
    (hprems : ∀ p ∈ r.premises, Entails core base (substAtom env p)) :
    ∀ c ∈ r.conclusions, Entails core base (substAtom env c) := by
  rcases hr with hmem | ⟨w, hw⟩
  · intro c hc
    exact Entails.step r env c hmem hprems hc
  · exact witness_sound core r w hw base env hprems

private theorem foldl_conclusions_entails (core : List Rule) (base : List Atom) (r : Rule)
    (env : Env) (hconcs : ∀ c ∈ r.conclusions, Entails core base (substAtom env c))
    (pDepth : Nat) (premAtoms : List Atom)
    (cs : List Atom) (hsub : ∀ c ∈ cs, c ∈ r.conclusions)
    (g : Graph) (hg : ∀ n ∈ g.nodes, Entails core base n.atom) :
    ∀ n ∈ (cs.foldl (fun acc2 cPat =>
      let cAtom := substAtom env cPat
      let cNode : Node := ⟨cAtom, r.layer, r.id, pDepth⟩
      let cStep : Step := ⟨r.id, r.layer, premAtoms, cAtom⟩
      ⟨addNodeIfNew acc2.nodes cNode, addStepIfNew acc2.steps cStep⟩) g).nodes,
      Entails core base n.atom := by
  induction cs generalizing g with
  | nil => exact hg
  | cons c rest ih =>
    apply ih (fun x hx => hsub x (List.mem_cons_of_mem c hx))
    exact addNodeIfNew_entails hg (hconcs c (hsub c List.mem_cons_self))

private theorem foldl_bindings_entails (core : List Rule) (base : List Atom) (r : Rule)
    (hr : ruleSoundFor core r)
    (bs : List (Env × List Node))
    (hbs : ∀ b ∈ bs, ∀ p ∈ r.premises, Entails core base (substAtom b.1 p))
    (g : Graph) (hg : ∀ n ∈ g.nodes, Entails core base n.atom) :
    ∀ n ∈ (bs.foldl (fun acc pair =>
      let premAtoms := pair.2.map (·.atom)
      let pDepth := maxDepthOf pair.2 + 1
      r.conclusions.foldl (fun acc2 cPat =>
        let cAtom := substAtom pair.1 cPat
        let cNode : Node := ⟨cAtom, r.layer, r.id, pDepth⟩
        let cStep : Step := ⟨r.id, r.layer, premAtoms, cAtom⟩
        ⟨addNodeIfNew acc2.nodes cNode, addStepIfNew acc2.steps cStep⟩) acc) g).nodes,
      Entails core base n.atom := by
  induction bs generalizing g with
  | nil => exact hg
  | cons b rest ih =>
    apply ih (fun x hx => hbs x (List.mem_cons_of_mem b hx))
    have hconcs := ruleSoundFor_apply hr (hbs b List.mem_cons_self)
    exact foldl_conclusions_entails core base r b.1 hconcs (maxDepthOf b.2 + 1)
      (b.2.map (·.atom)) r.conclusions (fun _ h => h) g hg

theorem fireRule_entails (core : List Rule) (base : List Atom) (r : Rule)
    (hr : ruleSoundFor core r) (g : Graph)
    (hg : ∀ n ∈ g.nodes, Entails core base n.atom) :
    ∀ n ∈ (fireRule r g).nodes, Entails core base n.atom := by
  unfold fireRule
  split
  · exact hg
  · apply foldl_bindings_entails core base r hr _ _ g hg
    intro ⟨env', matched'⟩ hmem
    exact (matchPremises_entails core base g.nodes hg hmem).2

/-- **Conservativity Theorem for Verified Derived Rule Libraries**:
    If every rule in `rules` is either in `core` or has a Lean-checked proof witness
    (`checkWitness core r w = true`), then EVERY atom derived by `derive rules seed k`
    is semantically entailed by `core` alone. Derived rules can ONLY accelerate reasoning
    (fewer steps); they can NEVER derive anything outside `core`'s verified logic. -/
theorem derivedLibrary_conservative (core rules : List Rule) (seed : List Node) (maxRounds : Nat)
    (hsound : ∀ r ∈ rules, ruleSoundFor core r) :
    ∀ n ∈ (derive rules seed maxRounds).nodes, Entails core (seed.map (·.atom)) n.atom := by
  suffices ∀ (k : Nat) (g : Graph),
      (∀ n ∈ g.nodes, Entails core (seed.map (·.atom)) n.atom) →
      ∀ n ∈ (deriveLoop rules k g).nodes, Entails core (seed.map (·.atom)) n.atom by
    apply this maxRounds ⟨seed, []⟩
    intro n hn
    exact Entails.base n.atom (List.mem_map_of_mem hn)
  have hstep : ∀ (rs : List Rule) (g : Graph),
      (∀ r ∈ rs, ruleSoundFor core r) →
      (∀ n ∈ g.nodes, Entails core (seed.map (·.atom)) n.atom) →
      ∀ n ∈ (stepAll rs g).nodes, Entails core (seed.map (·.atom)) n.atom := by
    intro rs
    induction rs with
    | nil => intro g _ hg; exact hg
    | cons r rest ih =>
      intro g hrs hg
      exact ih (fireRule r g) (fun x hx => hrs x (List.mem_cons_of_mem r hx))
        (fireRule_entails core (seed.map (·.atom)) r (hrs r List.mem_cons_self) g hg)
  intro k
  induction k with
  | zero => intro g hg; exact hg
  | succ m ih =>
    intro g hg
    unfold deriveLoop; dsimp only; split
    · exact hstep rules g hsound hg
    · exact ih (stepAll rules g) (hstep rules g hsound hg)

end DecisionDSL.V2.SurveyReversal
