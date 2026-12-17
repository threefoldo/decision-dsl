import DecisionPrinciples.V1.Properties

/-!
# Layered Context and Verified 3-Stage Decision Evaluation

Separates four concerns strictly by type:
1. **Observed Context** (`ObservedContext`): pure data (entities, roles, sourced claims
   with speaker, phase/cutoff, and basis; options with explicit basis and typed values).
2. **Knowledge Hierarchy** (`KnowledgeHierarchy`): versioned defeasible OO schemas
   (`domainDefault < groupPrior < roleDomainPrior < personalHistory < observed`).
   Rules use positive premises only (no `unlessPresent` silence-as-evidence).
3. **Explicit Resolution** (`resolveProperty`): deterministic, rule-order-independent
   context completion preserving provenance and emitting explicit `.conflict` on
   equally specific competing defaults (no silent MRO tie-breaking).
4. **Shallow 3-Stage Process** (`evaluate`): `screen → evaluate → resolve` with
   zero `drop` screens, zero `unlessPresent` negations, and provenance carried onto
   every reason. Observed answers never appear in any forward type.
-/
namespace DecisionDSL.LayeredContext
open Lean DecisionDSL DecisionDSL.Properties

inductive Basis where
  | observed | assumed | reported | elicited
  deriving FromJson, ToJson, DecidableEq, Repr

inductive SpeakerRole where
  | actor | counterparty | thirdParty | analyst
  deriving FromJson, ToJson, DecidableEq, Repr

inductive Tier where
  | domainDefault | groupPrior | roleDomainPrior | personalHistory | observed
  deriving FromJson, ToJson, DecidableEq, Repr

def Tier.rank : Tier → Nat
  | .domainDefault => 1
  | .groupPrior => 2
  | .roleDomainPrior => 3
  | .personalHistory => 4
  | .observed => 5

def Tier.min (a b : Tier) : Tier :=
  if a.rank ≤ b.rank then a else b

inductive ResolutionMode where
  | strict | withDomain | withGroup | withPriors
  deriving FromJson, ToJson, DecidableEq, Repr

def ResolutionMode.allows : ResolutionMode → Tier → Bool
  | .strict, .observed => true
  | .strict, _ => false
  | .withDomain, .observed => true
  | .withDomain, .domainDefault => true
  | .withDomain, _ => false
  | .withGroup, .observed => true
  | .withGroup, .domainDefault => true
  | .withGroup, .groupPrior => true
  | .withGroup, .roleDomainPrior => true
  | .withGroup, _ => false
  | .withPriors, _ => true

inductive Val where
  | b (v : Bool)
  | s (v : String)
  | n (v : Nat)
  deriving DecidableEq, Repr

instance : ToJson Val where
  toJson
    | .b v => Json.mkObj [("kind", "bool"), ("value", toJson v)]
    | .s v => Json.mkObj [("kind", "str"), ("value", toJson v)]
    | .n v => Json.mkObj [("kind", "nat"), ("value", toJson v)]

instance : FromJson Val where
  fromJson? j := do
    let kind ← j.getObjValAs? String "kind"
    match kind with
    | "bool" => return .b (← j.getObjValAs? Bool "value")
    | "str" => return .s (← j.getObjValAs? String "value")
    | "nat" => return .n (← j.getObjValAs? Nat "value")
    | other => throw s!"unknown Val kind: {other}"

/-! ## Layer 1: Observed Context (Pure Data) -/

structure Entity where
  id : String
  kind : String
  roles : List String := []
  deriving FromJson, ToJson, DecidableEq, Repr

structure Claim where
  subject : String
  prop : String
  value : Val
  speaker : SpeakerRole := .actor
  phase : Phase := .earlier
  basis : Basis := .observed
  sourceRef : String := ""
  deriving FromJson, ToJson, DecidableEq, Repr

structure OptionItem where
  key : String
  basis : Basis := .observed
  flags : List (String × Option Bool) := []
  measures : List (String × Option Nat) := []
  deriving FromJson, ToJson, DecidableEq, Repr

structure ObservedContext where
  domain : String
  entities : List Entity := []
  claims : List Claim := []
  options : List OptionItem
  priorityClaims : List Priority.Claim := []
  deriving FromJson, ToJson

def OptionItem.toAlternative (o : OptionItem) : Alternative :=
  { key := o.key, flags := o.flags, measures := o.measures }

/-! ## Layer 2: Knowledge Hierarchy (Defeasible OO Schemas) -/

structure ClaimMatch where
  subject : String
  prop : String
  value : Val
  speaker : Option SpeakerRole := some .actor
  deriving FromJson, ToJson, DecidableEq, Repr

structure DefaultRule where
  id : String
  tier : Tier
  requiredDomain : Option String := none
  requiredRoles : List (String × String) := []
  whenClaims : List ClaimMatch := []
  subject : String
  prop : String
  value : Val
  deriving FromJson, ToJson, DecidableEq, Repr

structure KnowledgeHierarchy where
  version : String := "1.0"
  rules : List DefaultRule := []
  deriving FromJson, ToJson, Repr

/-! ## Layer 3: Explicit Resolution with Provenance & Conflict Detection -/

structure Provenance where
  tier : Tier
  source : String
  speaker : SpeakerRole
  basis : Basis
  deriving FromJson, ToJson, DecidableEq, Repr

structure Candidate where
  value : Val
  tier : Tier
  prov : Provenance
  deriving FromJson, ToJson, DecidableEq, Repr

structure ConflictBranch where
  value : Val
  sources : List Provenance
  deriving FromJson, ToJson, DecidableEq, Repr

inductive ResolvedValue where
  | value (val : Val) (tier : Tier) (sources : List Provenance)
  | conflict (branches : List ConflictBranch) (tier : Tier)
  | unknown
  deriving DecidableEq, Repr

instance : ToJson ResolvedValue where
  toJson
    | .value v t srcs =>
      Json.mkObj [("status", "value"), ("value", toJson v), ("tier", toJson t), ("sources", toJson srcs)]
    | .conflict bs t =>
      Json.mkObj [("status", "conflict"), ("tier", toJson t), ("branches", toJson bs)]
    | .unknown =>
      Json.mkObj [("status", "unknown")]

/-- Cutoff enforcement: only `.earlier` claims can enter forward resolution. -/
def activeClaims (ctx : ObservedContext) : List Claim :=
  ctx.claims.filter fun c => c.phase == .earlier

def hasRole (ctx : ObservedContext) (entityId role : String) : Bool :=
  ctx.entities.any fun e => e.id == entityId && e.roles.contains role

def speakerMatches (filter : Option SpeakerRole) (s : SpeakerRole) : Bool :=
  match filter with
  | none => true
  | some req => req == s

def claimMatches (active : List Claim) (m : ClaimMatch) : Bool :=
  active.any fun c =>
    c.subject == m.subject && c.prop == m.prop && c.value == m.value &&
      speakerMatches m.speaker c.speaker

def ruleApplies (mode : ResolutionMode) (ctx : ObservedContext) (active : List Claim)
    (r : DefaultRule) : Bool :=
  r.tier != .observed &&
  mode.allows r.tier &&
  (match r.requiredDomain with | none => true | some d => d == ctx.domain) &&
  r.requiredRoles.all (fun p => hasRole ctx p.1 p.2) &&
  r.whenClaims.all (claimMatches active)

def observedCandidates (active : List Claim) (subject prop : String)
    (speakerFilter : Option SpeakerRole) : List Candidate :=
  active.filterMap fun c =>
    if c.subject == subject && c.prop == prop && speakerMatches speakerFilter c.speaker then
      some ⟨c.value, .observed, ⟨.observed, c.sourceRef, c.speaker, c.basis⟩⟩
    else none

def priorCandidates (mode : ResolutionMode) (ctx : ObservedContext) (kh : KnowledgeHierarchy)
    (active : List Claim) (subject prop : String) : List Candidate :=
  kh.rules.filterMap fun r =>
    if r.subject == subject && r.prop == prop && ruleApplies mode ctx active r then
      some ⟨r.value, r.tier, ⟨r.tier, r.id, .analyst, .assumed⟩⟩
    else none

def maxTierOf : List Candidate → Option Tier
  | [] => none
  | c :: cs =>
    some (cs.foldl (fun best x => if x.tier.rank > best.rank then x.tier else best) c.tier)

def resolveCandidates (cands : List Candidate) : ResolvedValue :=
  match maxTierOf cands with
  | none => .unknown
  | some topTier =>
    let top := cands.filter (fun c => c.tier == topTier)
    let vals := (top.map (·.value)).eraseDups
    match vals with
    | [] => .unknown
    | [v] => .value v topTier (top.map (·.prov))
    | _ =>
      let branches := vals.map fun v =>
        ⟨v, (top.filter (fun c => c.value == v)).map (·.prov)⟩
      .conflict branches topTier

/-- Resolve `(subject, prop)` using the explicit precedence lattice:
    `observed > personalHistory > roleDomainPrior > groupPrior > domainDefault > unknown`.
    Conflicting values at the winning tier always produce `.conflict` (never silent MRO). -/
def resolveProperty (mode : ResolutionMode) (ctx : ObservedContext) (kh : KnowledgeHierarchy)
    (subject prop : String) (speakerFilter : Option SpeakerRole := some .actor) : ResolvedValue :=
  let active := activeClaims ctx
  let obs := observedCandidates active subject prop speakerFilter
  let priors := priorCandidates mode ctx kh active subject prop
  resolveCandidates (obs ++ priors)

/-! ## Layer 4: Shallow 3-Stage Process (`screen → evaluate → resolve`) -/

structure Premise where
  subject : String
  prop : String
  expected : Val
  speaker : Option SpeakerRole := some .actor
  allowPrior : Bool := true
  deriving FromJson, ToJson, DecidableEq, Repr

structure PremiseCheck where
  premise : Premise
  resolved : ResolvedValue
  satisfied : Bool
  tier : Option Tier
  sources : List Provenance
  deriving ToJson

def checkPremise (mode : ResolutionMode) (ctx : ObservedContext) (kh : KnowledgeHierarchy)
    (p : Premise) : PremiseCheck :=
  let res := resolveProperty mode ctx kh p.subject p.prop p.speaker
  match res with
  | .value v t srcs =>
    let ok := (v == p.expected) && (p.allowPrior || t == .observed)
    ⟨p, res, ok, if ok then some t else none, if ok then srcs else []⟩
  | _ => ⟨p, res, false, none, []⟩

def checkPremises (mode : ResolutionMode) (ctx : ObservedContext) (kh : KnowledgeHierarchy)
    (ps : List Premise) : Bool × Option Tier × List Provenance × List PremiseCheck :=
  let checks := ps.map (checkPremise mode ctx kh)
  let ok := checks.all (·.satisfied)
  let srcs := checks.flatMap (·.sources)
  let tier :=
    if !ok then none
    else match checks.filterMap (·.tier) with
      | [] => some .observed
      | t :: ts => some (ts.foldl Tier.min t)
  (ok, tier, srcs, checks)

inductive OptionTest where
  | flagTrue (field : String)
  | flagFalse (field : String)
  | measureAtMost (field : String) (bound : Nat)
  | measureAtLeast (field : String) (bound : Nat)
  | measureLowest (field : String)
  | measureHighest (field : String)
  deriving FromJson, ToJson, DecidableEq, Repr

def OptionTest.eval (alts : List Alternative) (t : OptionTest) (o : Alternative) : Option Bool :=
  match t with
  | .flagTrue f => (o.flags.lookup f).join
  | .flagFalse f => (o.flags.lookup f).join.map (!·)
  | .measureAtMost f b => ((o.measures.lookup f).join).map (fun v => decide (v ≤ b))
  | .measureAtLeast f b => ((o.measures.lookup f).join).map (fun v => decide (v ≥ b))
  | .measureLowest f => do
    let rows ← (values alts f).mapM id
    let x ← (o.measures.lookup f).join
    return rows.all (x ≤ ·)
  | .measureHighest f => do
    let rows ← (values alts f).mapM id
    let x ← (o.measures.lookup f).join
    return rows.all (· ≤ x)

/-- Stage 1 hard feasibility screen (monotonic exclusion only). -/
structure ScreenRule where
  name : String
  premises : List Premise := []
  tests : List OptionTest
  deriving FromJson, ToJson, DecidableEq, Repr

/-- Stage 2 independent symmetric reason evaluator (no `drop`, no `unlessPresent`). -/
structure ReasonRule where
  name : String
  premises : List Premise := []
  tests : List OptionTest
  deriving FromJson, ToJson, DecidableEq, Repr

/-- Stage 3 explicit policy configuration (strictly separate from ObservedContext). -/
structure Policy where
  name : String
  mode : ResolutionMode := .strict
  screens : List ScreenRule := []
  reasons : List ReasonRule := []
  policyPriorities : List Priority.Edge := []
  useActorPriorities : Bool := true
  deriving FromJson, ToJson, Repr

structure ActiveScreen where
  name : String
  tier : Tier
  sources : List Provenance
  values : List (String × Option Bool)
  deriving ToJson

structure ScreenTrace where
  active : List ActiveScreen
  possible : Names
  pending : Names
  stopped : Option Priority.Result
  deriving ToJson

structure TaggedReason where
  name : String
  supports : String
  tier : Tier
  sources : List Provenance
  deriving FromJson, ToJson, DecidableEq, Repr

structure ReasonTrace where
  name : String
  active : Bool
  tier : Option Tier
  sources : List Provenance
  values : List (String × Option Bool)
  supported : Names
  deriving ToJson

structure DecisionTrace where
  policy : String
  mode : ResolutionMode
  screen : ScreenTrace
  reasons : List ReasonTrace
  taggedVotes : List TaggedReason
  actorEdges : List Priority.Edge
  policyEdges : List Priority.Edge
  result : Priority.Result
  deriving ToJson

def evalTests (alts : List Alternative) (tests : List OptionTest) (o : Alternative) : Option Bool :=
  meets (tests.map fun t => t.eval alts o)

def runStage1 (mode : ResolutionMode) (ctx : ObservedContext) (kh : KnowledgeHierarchy)
    (screens : List ScreenRule) : ScreenTrace :=
  let alts := ctx.options.map OptionItem.toAlternative
  let active := screens.filterMap fun s =>
    let (ok, tier?, srcs, _) := checkPremises mode ctx kh s.premises
    if ok && !s.tests.isEmpty then
      let vals := alts.map fun o => (o.key, evalTests alts s.tests o)
      some ⟨s.name, tier?.getD .observed, srcs, vals⟩
    else none
  let combined := alts.map fun o =>
    let row := active.map fun a => (a.values.lookup o.key).join
    (o.key, if active.isEmpty then some true else meets row)
  let possible := admissible combined
  let pending := (combined.filter (·.2.isNone)).map Prod.fst
  let stopped :=
    if possible.isEmpty then some ⟨"unavailable", [], []⟩
    else if !pending.isEmpty then some ⟨"incomplete", [], possible⟩
    else if possible.length == 1 then some ⟨"required", [], possible⟩
    else none
  ⟨active, possible, pending, stopped⟩

def runStage2 (mode : ResolutionMode) (ctx : ObservedContext) (kh : KnowledgeHierarchy)
    (eligible : List Alternative) (rules : List ReasonRule) : List ReasonTrace × List TaggedReason :=
  let keys := eligible.map (·.key)
  let traces := rules.map fun r =>
    let (ok, tier?, srcs, _) := checkPremises mode ctx kh r.premises
    if !ok || r.tests.isEmpty then
      ⟨r.name, false, none, [], [], []⟩
    else
      let vals := eligible.map fun o => (o.key, evalTests eligible r.tests o)
      let supported := if eligible.length == 2 then (select keys vals).toList else contrast vals
      ⟨r.name, true, tier?, srcs, vals, supported⟩
  let votes := traces.flatMap fun tr =>
    tr.supported.map fun k => ⟨tr.name, k, tr.tier.getD .observed, tr.sources⟩
  (traces, votes)

def validateContext (ctx : ObservedContext) (kh : KnowledgeHierarchy) : Except String Unit := do
  let keys := ctx.options.map (·.key)
  unless keys.length ≥ 2 && unique keys do throw "need at least two distinct option keys"
  unless kh.rules.all (fun r => r.tier != .observed) do
    throw "knowledge hierarchy rule cannot declare observed tier"

/-- Pure forward evaluation: `(Policy, KnowledgeHierarchy, ObservedContext) → DecisionTrace`.
    Observed answers never appear in any input type. -/
def evaluate (pol : Policy) (kh : KnowledgeHierarchy) (ctx : ObservedContext) :
    Except String DecisionTrace := do
  validateContext ctx kh
  let st1 := runStage1 pol.mode ctx kh pol.screens
  if let some stopRes := st1.stopped then
    return ⟨pol.name, pol.mode, st1, [], [], [], [], stopRes⟩
  let eligible := (ctx.options.map OptionItem.toAlternative).filter (fun o => st1.possible.contains o.key)
  let (rTraces, tagged) := runStage2 pol.mode ctx kh eligible pol.reasons
  let votes : Votes := (tagged.map fun v => Priority.Reason.mk v.name v.supports).eraseDups
  let actorEdges : List Priority.Edge :=
    if pol.useActorPriorities then
      ((ctx.priorityClaims.filter (Priority.admissible votes)).map fun c => (c.first, c.second)).eraseDups
    else []
  let activeNames := (votes.map (·.name)).eraseDups
  let policyEdges : List Priority.Edge :=
    (pol.policyPriorities.filter fun e =>
      e.1 != e.2 && activeNames.contains e.1 && activeNames.contains e.2).eraseDups
  let allEdges := (actorEdges ++ policyEdges).eraseDups
  let res := Properties.resolve st1.possible votes allEdges
  if ["cycle", "invalid"].contains res.state then
    throw s!"invalid priority ordering in policy {pol.name}"
  return ⟨pol.name, pol.mode, st1, rTraces, tagged, actorEdges, policyEdges, res⟩

/-! ## Formal Invariants (Machine-Checked, Zero `sorry`, Zero Custom Axioms) -/

/-- 1. Cutoff / Phase Non-Interference:
    Adding any post-cutoff or hypothetical claim (`phase ≠ .earlier`) leaves
    `activeClaims` unchanged. -/
theorem activeClaims_excludes_non_earlier (ctx : ObservedContext) (c : Claim)
    (h : c.phase ≠ .earlier) :
    activeClaims { ctx with claims := c :: ctx.claims } = activeClaims ctx := by
  simp [activeClaims, h]

/-- Adding any post-cutoff or hypothetical claim leaves `resolveProperty` identical. -/
theorem resolveProperty_cutoff_sound (mode : ResolutionMode) (ctx : ObservedContext)
    (kh : KnowledgeHierarchy) (c : Claim) (subject prop : String)
    (speakerFilter : Option SpeakerRole) (h : c.phase ≠ .earlier) :
    resolveProperty mode { ctx with claims := c :: ctx.claims } kh subject prop speakerFilter =
      resolveProperty mode ctx kh subject prop speakerFilter := by
  unfold resolveProperty
  rw [activeClaims_excludes_non_earlier ctx c h]
  rfl

/-- Adding any post-cutoff or hypothetical claim leaves full 3-stage `evaluate` identical. -/
theorem evaluate_cutoff_sound (pol : Policy) (kh : KnowledgeHierarchy) (ctx : ObservedContext)
    (c : Claim) (h : c.phase ≠ .earlier) :
    evaluate pol kh { ctx with claims := c :: ctx.claims } = evaluate pol kh ctx := by
  have hact : activeClaims { ctx with claims := c :: ctx.claims } = activeClaims ctx :=
    activeClaims_excludes_non_earlier ctx c h
  have hres : ∀ s p sf,
      resolveProperty pol.mode { ctx with claims := c :: ctx.claims } kh s p sf =
        resolveProperty pol.mode ctx kh s p sf := fun s p sf =>
    resolveProperty_cutoff_sound pol.mode ctx kh c s p sf h
  have hcp : ∀ ps,
      checkPremises pol.mode { ctx with claims := c :: ctx.claims } kh ps =
        checkPremises pol.mode ctx kh ps := by
    intro ps
    unfold checkPremises checkPremise
    simp [hres]
  unfold evaluate validateContext runStage1 runStage2
  simp [hcp]

/-- 2. Strict-Mode Purity:
    In `.strict` mode, no knowledge-hierarchy rules can fire; `priorCandidates` is always empty. -/
theorem strict_priorCandidates_empty (ctx : ObservedContext) (kh : KnowledgeHierarchy)
    (active : List Claim) (subject prop : String) :
    priorCandidates .strict ctx kh active subject prop = [] := by
  unfold priorCandidates
  apply List.filterMap_eq_nil_iff.mpr
  intro r _
  have h : ruleApplies .strict ctx active r = false := by
    unfold ruleApplies
    cases ht : r.tier <;> simp [ResolutionMode.allows]
  simp [h]

theorem strict_ignores_hierarchy (ctx : ObservedContext) (kh₁ kh₂ : KnowledgeHierarchy)
    (subject prop : String) (speakerFilter : Option SpeakerRole) :
    resolveProperty .strict ctx kh₁ subject prop speakerFilter =
      resolveProperty .strict ctx kh₂ subject prop speakerFilter := by
  simp only [resolveProperty, strict_priorCandidates_empty]

/-- 3. Observation Dominance:
    Any observed candidate has strictly higher rank (5) than every non-observed tier (≤ 4). -/
theorem non_observed_rank_lt (t : Tier) (h : t ≠ .observed) : t.rank < Tier.observed.rank := by
  cases t <;> simp [Tier.rank] at h ⊢

private theorem foldl_maxTier_observed (cs : List Candidate) :
    cs.foldl (fun best x => if x.tier.rank > best.rank then x.tier else best) .observed = .observed := by
  induction cs with
  | nil => rfl
  | cons c rest ih =>
    have hle : ¬ (c.tier.rank > Tier.observed.rank) := by
      cases c.tier <;> decide
    simp [List.foldl, hle, ih]

theorem maxTierOf_cons_observed (c : Candidate) (rest : List Candidate)
    (h : c.tier = .observed) :
    maxTierOf (c :: rest) = some .observed := by
  simp [maxTierOf, h, foldl_maxTier_observed]

/-- All prior candidates produced by `priorCandidates` strictly have `tier ≠ .observed`. -/
theorem priorCandidates_non_observed (mode : ResolutionMode) (ctx : ObservedContext)
    (kh : KnowledgeHierarchy) (active : List Claim) (subject prop : String)
    (c : Candidate) (hc : c ∈ priorCandidates mode ctx kh active subject prop) :
    c.tier ≠ .observed := by
  unfold priorCandidates at hc
  rw [List.mem_filterMap] at hc
  rcases hc with ⟨r, _, hr⟩
  split at hr
  · rename_i hcond
    injection hr with hceq
    subst hceq
    have hrule : ruleApplies mode ctx active r = true := by
      simp only [Bool.and_eq_true] at hcond
      exact hcond.2
    unfold ruleApplies at hrule
    simp only [Bool.and_eq_true] at hrule
    simpa [bne_iff_ne] using hrule.1.1.1.1
  · cases hr

/-- Observation Dominance Theorem:
    Whenever at least one direct observation exists for `(subject, prop)`,
    knowledge-hierarchy priors (`priorCandidates`) cannot change `resolveProperty`. -/
theorem observed_dominates_priors (mode : ResolutionMode) (ctx : ObservedContext)
    (kh : KnowledgeHierarchy) (subject prop : String) (speakerFilter : Option SpeakerRole)
    (c₀ : Candidate) (rest : List Candidate)
    (hobs : observedCandidates (activeClaims ctx) subject prop speakerFilter = c₀ :: rest) :
    resolveProperty mode ctx kh subject prop speakerFilter =
      resolveProperty .strict ctx kh subject prop speakerFilter := by
  simp only [resolveProperty, strict_priorCandidates_empty, hobs, List.append_nil]
  have hc0 : c₀.tier = .observed := by
    have hmem : c₀ ∈ observedCandidates (activeClaims ctx) subject prop speakerFilter := by
      rw [hobs]; exact List.mem_cons_self
    unfold observedCandidates at hmem
    rw [List.mem_filterMap] at hmem
    rcases hmem with ⟨cl, _, hcl⟩
    split at hcl
    · injection hcl with hceq; subst hceq; rfl
    · cases hcl
  have hpriors_filter :
      (priorCandidates mode ctx kh (activeClaims ctx) subject prop).filter
        (fun c => c.tier == .observed) = [] := by
    apply List.filter_eq_nil_iff.mpr
    intro c hc
    have hne := priorCandidates_non_observed mode ctx kh (activeClaims ctx) subject prop c hc
    simp [hne]
  unfold resolveCandidates
  rw [List.cons_append,
      maxTierOf_cons_observed c₀ (rest ++ priorCandidates mode ctx kh (activeClaims ctx) subject prop) hc0,
      maxTierOf_cons_observed c₀ rest hc0]
  have hfilt :
      (c₀ :: (rest ++ priorCandidates mode ctx kh (activeClaims ctx) subject prop)).filter
        (fun c => c.tier == .observed) =
      (c₀ :: rest).filter (fun c => c.tier == .observed) := by
    rw [← List.cons_append, List.filter_append, hpriors_filter, List.append_nil]
  simp only [hfilt]

/-- 4. Speaker Boundary Theorem:
    A claim spoken by `.counterparty` (or `.thirdParty`) can never match an `.actor` speaker filter. -/
theorem counterparty_not_actor :
    speakerMatches (some .actor) .counterparty = false := rfl

theorem thirdParty_not_actor :
    speakerMatches (some .actor) .thirdParty = false := rfl

theorem observedCandidates_ignores_counterparty (active : List Claim) (c : Claim)
    (subject prop : String) (h : c.speaker = .counterparty) :
    observedCandidates (c :: active) subject prop (some .actor) =
      observedCandidates active subject prop (some .actor) := by
  simp [observedCandidates, speakerMatches, h]

/-- 5. No Silent MRO Tie-Breaking (Conflict Preservation):
    If two candidates at the same tier assert distinct values (`v₁ ≠ v₂`) and no higher-tier
    candidate exists, `resolveCandidates` returns `.conflict`, never silently picking one. -/
theorem equal_tier_conflict_preserved (c₁ c₂ : Candidate)
    (htier : c₁.tier = c₂.tier) (hval : c₁.value ≠ c₂.value) :
    ∃ bs, resolveCandidates [c₁, c₂] = .conflict bs c₁.tier := by
  unfold resolveCandidates
  have hmax : maxTierOf [c₁, c₂] = some c₁.tier := by
    simp [maxTierOf, htier]
  rw [hmax]
  have hneq : (c₂.value == c₁.value) = false := by
    simpa [beq_eq_false_iff_ne] using Ne.symm hval
  have hdups : ([c₁.value, c₂.value]).eraseDups = [c₁.value, c₂.value] := by
    simp [List.eraseDups, List.eraseDupsBy, List.eraseDupsBy.loop, hneq]
  simp only [List.filter_cons, List.filter_nil, htier, beq_self_eq_true, ↓reduceIte,
    List.map_cons, List.map_nil, hdups]
  exact ⟨_, rfl⟩

/-- 6. Unknown-Safety in Stage 2:
    If any eligible option evaluates to `none` on an active reason test, that reason produces
    zero votes (`supported = []`), never coercing unknown to pass or fail. -/
theorem unknown_blocks_select {keys : Names} {xs : List (String × Option Bool)}
    {k : String} (hk : k ∈ keys) (hnone : (xs.lookup k).join = none) :
    select keys xs = none := by
  cases h : select keys xs with
  | none => rfl
  | some winner =>
    by_cases heq : k = winner
    · subst heq
      have hpass := selectedPasses h
      rw [hnone] at hpass
      cases hpass
    · exfalso
      exact unknownRival hk heq hnone h

private theorem mem_nodup_fst_eq {α β : Type} {xs : List (α × β)} {k : α} {v₁ v₂ : β}
    (huniq : (xs.map Prod.fst).Nodup) (h₁ : (k, v₁) ∈ xs) (h₂ : (k, v₂) ∈ xs) : v₁ = v₂ := by
  induction xs with
  | nil => cases h₁
  | cons p rest ih =>
    rw [List.map_cons, List.nodup_cons] at huniq
    rcases List.mem_cons.mp h₁ with hp₁ | h₁'
    · rcases List.mem_cons.mp h₂ with hp₂ | h₂'
      · have hpair : (k, v₁) = (k, v₂) := hp₁.trans hp₂.symm
        exact (Prod.mk.inj hpair).2
      · exfalso
        have : p.1 = k := congrArg Prod.fst hp₁.symm
        rw [this] at huniq
        exact huniq.1 (List.mem_map.mpr ⟨(k, v₂), h₂', rfl⟩)
    · rcases List.mem_cons.mp h₂ with hp₂ | h₂'
      · exfalso
        have : p.1 = k := congrArg Prod.fst hp₂.symm
        rw [this] at huniq
        exact huniq.1 (List.mem_map.mpr ⟨(k, v₁), h₁', rfl⟩)
      · exact ih huniq.2 h₁' h₂'

/-- 7. Monotonicity of Hard Screening:
    If an option evaluates to `some false` on eligibility, it is never in `admissible`. -/
theorem failed_option_excluded {xs : List (String × Option Bool)} {k : String}
    (huniq : (xs.map Prod.fst).Nodup) (hfail : (k, some false) ∈ xs) :
    k ∉ admissible xs := by
  intro hmem
  rcases noViolation hmem with ⟨v, hv, hne⟩
  exact hne (mem_nodup_fst_eq huniq hv hfail)

end DecisionDSL.LayeredContext
