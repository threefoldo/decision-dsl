import DecisionPrinciples.V2.Input

/-! A connection belongs to a concrete event. Trace the rule's actual premises so
    two actions with the same name do not share another person's reasons. -/
namespace DecisionDSL.V2.NarrativeGraph
open Lean

def reasons (g : Graph) (pred p a : String) : List String :=
  g.nodes.filterMap fun n =>
    match n.atom with
    | ⟨t, [q, b, r]⟩ => if n.phase == .before && t == pred && q == p && b == a then some r else none
    | _ => none

def opponents (g : Graph) (p a : String) : List String :=
  let lost := g.nodes.filterMap fun n => match n.atom with
    | ⟨"tension", [q,b,r,_]⟩ =>
      if q == p && hasAtom g.nodes ⟨"avoids", [a,b]⟩ &&
         !hasAtom g.nodes ⟨"pro_reason", [p,a,r]⟩ then some r else none
    | _ => none
  (reasons g "con_reason" p a ++ lost).eraseDups

def unopposedOptionsFor (g : Graph) (p : String) : List String :=
  g.nodes.filterMap fun n => match n.atom with
    | ⟨"option", [a]⟩ =>
      if n.phase == .before && !hasAtom g.nodes ⟨"blocked", [p,a]⟩ &&
        !(reasons g "pro_reason" p a).isEmpty && (opponents g p a).isEmpty then some a else none
    | _ => none

def actors (g : Graph) : List String :=
  g.nodes.filterMap fun n => match n.atom with
    | ⟨"actor", [p]⟩ => some p
    | _ => none

/-- The flat forward list only has a meaning for a single actor. Never use
    the record to choose whose predictions to return. -/
def unopposedOptions (g : Graph) : List String :=
  match actors g with
  | [p] => unopposedOptionsFor g p
  | _ => []

def substituteOptions (g : Graph) : List String :=
  match actors g with
  | [p] =>
    (g.nodes.filterMap fun n => match n.atom with
      | ⟨"forced_substitute", [q, a, _, _]⟩ =>
        if q == p && n.phase == .before then some a else none
      | _ => none).eraseDups
  | _ => []

def isUnopposedAction (g : Graph) : Bool :=
  match actions g.nodes with
  | [(p,a)] => (unopposedOptionsFor g p).contains a
  | _ => false

/-- A goal may be helped and harmed via different effects. It cannot strictly
    outweigh itself. Keep these opposing paths visible until disambiguated. -/
def sameReasonConflict (g : Graph) (p a : String) : Bool :=
  g.nodes.any fun n => match n.atom with
    | ⟨"tension", [q,b,r,s]⟩ =>
      q == p && r == s && (a == b || hasAtom g.nodes ⟨"avoids", [a,b]⟩)
    | _ => false

inductive EventStatus where
  | supported | conditional | generic | unsupported | unresolved | blocked | conflict
  deriving DecidableEq, Repr, FromJson, ToJson

def EventStatus.credited : EventStatus → Bool
  | .supported | .conditional => true
  | _ => false

inductive LinkKind where
  | rule | unopposed | noLink
  deriving DecidableEq, Repr, FromJson, ToJson

def linkKind : List Atom → LinkKind
  | [] => .noLink
  | a :: _ => if a.pred == "pro_reason" then .unopposed else .rule

/-- Evidence of support for exactly this actor and option, without requiring
    that it beat every other option or introducing an extra causal rule. -/
def unopposedRoots (g : Graph) (p a : String) : List Atom :=
  if (unopposedOptionsFor g p).contains a then
    (reasons g "pro_reason" p a).map fun r => Atom.mk "pro_reason" [p,a,r]
  else []

theorem unopposed_root_is_scoped {g : Graph} {p a : String} {root : Atom}
    (mem : root ∈ unopposedRoots g p a) :
    a ∈ unopposedOptionsFor g p ∧ ∃ r ∈ reasons g "pro_reason" p a, root = ⟨"pro_reason",[p,a,r]⟩ := by
  unfold unopposedRoots at mem
  split at mem
  · rename_i h
    obtain ⟨r,hr,eq⟩ := List.mem_map.mp mem
    exact ⟨by simpa using h,r,hr,eq.symm⟩
  · simp at mem

structure EventReport where
  event : Node
  status : EventStatus
  link : LinkKind
  /-- Exact rule conclusions or the actor's unopposed reasons. -/
  roots : List Atom
  rules : List String
  /-- Includes the event and the actual input leaves of its proof. -/
  premises : List Node
  opposing : List String
  unanswered : List String
  deriving FromJson, ToJson

/-- For unopposed support, the terminal is a pro reason. Otherwise the
    terminal edge must actually have this occurrence among its premises. -/
private def eventTrace (g : Graph) (e : Atom) : List Atom × List Step :=
  let direct := g.steps.filter fun st =>
    (st.conclusion.pred == "explains" || st.conclusion.pred == "coherent") &&
      st.conclusion.args.head? == some e.pred && st.premises.contains e
  if !direct.isEmpty then
    let upstream := (direct.flatMap (·.premises)).flatMap (traceCone g ·)
    ((direct.map (·.conclusion)).eraseDups, (upstream ++ direct).eraseDups)
  else match e with
    | ⟨"actual_action", [p,a]⟩ =>
      let roots := unopposedRoots g p a
      (roots, (roots.flatMap (traceCone g ·)).eraseDups)
    | _ => ([], [])

def isEvidence (n : Node) : Bool :=
  n.kind == .storyFact && n.phase == .before &&
    !["actor", "option", "avoids", "initial_plan", "detail"].contains n.atom.pred

def classifyEvent (blocked conflict : Bool) (roots : List Atom) (leaves : List Node)
    (unanswered : List String) : EventStatus :=
  if blocked then .blocked
  else if conflict then .conflict
  else if roots.isEmpty then .unresolved
  else if leaves.any (fun n => n.kind == .hypothesis && isGeneric n.atom) then .generic
  else if !unanswered.isEmpty then .unresolved
  else if !leaves.any isEvidence then .unsupported
  else if leaves.any (fun n => n.kind == .hypothesis || n.kind == .assumption || n.kind == .setting)
    then .conditional
  else .supported

theorem credited_requires_evidence {blocked conflict : Bool} {roots : List Atom}
    {leaves : List Node} {unanswered : List String}
    (h : (classifyEvent blocked conflict roots leaves unanswered).credited = true) :
    blocked = false ∧ conflict = false ∧ roots ≠ [] ∧ unanswered = [] ∧
    (∃ n ∈ leaves, isEvidence n = true) ∧
    ¬∃ n ∈ leaves, n.kind = .hypothesis ∧ isGeneric n.atom = true := by
  unfold classifyEvent at h
  repeat' split at h
  all_goals simp_all [EventStatus.credited]

def eventReport (g : Graph) (e : Node) : EventReport :=
  let (roots, trace) := eventTrace g e.atom
  let used := (trace.flatMap (·.premises)).eraseDups
  let leaves := g.nodes.filter fun n => n.depth == 0 && (n == e || used.contains n.atom)
  let (blocked, conflict, opposing) := match e.atom with
    | ⟨"actual_action", [p,a]⟩ =>
      (hasAtom g.nodes ⟨"blocked", [p,a]⟩, sameReasonConflict g p a, opponents g p a)
    | _ => (false, false, [])
  -- A single priority must not close an action with a second unresolved cost.
  let unanswered := match e.atom with
    | ⟨"actual_action", [p,_]⟩ =>
      opposing.filter fun r => !roots.any fun root =>
        hasAtom leaves ⟨"outweighs", [p, root.args.getLast?.getD "", r]⟩
    | _ => []
  let status := classifyEvent blocked conflict roots leaves unanswered
  ⟨e, status, linkKind roots, roots, (trace.map (·.ruleId)).eraseDups, leaves, opposing, unanswered⟩

def eventReports (g : Graph) : List EventReport :=
  (g.nodes.filter fun n => n.kind == .storyFact && eventTags.contains n.atom.pred).map (eventReport g)

def connectedTag (events : List EventReport) (tag : String) : Bool :=
  let matching := events.filter (·.event.atom.pred == tag)
  !matching.isEmpty && matching.all (·.status.credited)

theorem credited_event_of_connected_tag {events : List EventReport} {tag : String}
    (ok : connectedTag events tag = true) {e : EventReport} (mem : e ∈ events)
    (sameTag : e.event.atom.pred = tag) : e.status.credited = true := by
  simp only [connectedTag, Bool.and_eq_true] at ok
  exact List.all_eq_true.mp ok.2 e (List.mem_filter.mpr ⟨mem, by simp [sameTag]⟩)

theorem generic_never_credited : EventStatus.generic.credited = false := rfl

def isStoryTagConnected (g : Graph) (tag : String) : Bool :=
  connectedTag (eventReports g) tag

structure CoverageReport where
  visibleCount : Nat
  materializedCount : Nat
  hypothesisCount : Nat
  stepCount : Nat
  unopposedAction : Bool
  unopposedOptions : List String
  substituteOptions : List String
  hasTension : Bool
  hasSubstitute : Bool
  connected : List String
  unconnected : List String
  events : List EventReport
  complete : Bool
  missingTargets : List String
  missingEvents : List Atom
  unexpectedEvents : List Atom
  unusedFacts : List Node
  /-- Unused by any event trace, even an uncredited conjecture. -/
  unusedAssumptions : List Node
  context : List Node
  deriving FromJson, ToJson

/-- Coverage includes every observed event, including ones the caller omitted
    from targets. Additional targets form a lower bound on the event inventory.
    The forward lists always come from the graph without inferred hypotheses. -/
def auditCoverage (g : Graph) (storyTags : List String)
    (forward : Option Graph := none) (inventory : Option (List Atom) := none) : CoverageReport :=
  let base := forward.getD g
  let events := eventReports g
  let observed := events.map (·.event.atom.pred)
  let actual := events.map (·.event.atom)
  let expected := inventory.getD actual
  let missing := expected.filter (!actual.contains ·)
  let extra := actual.filter (!expected.contains ·)
  let tags := (storyTags ++ observed ++ expected.map (·.pred)).eraseDups
  let absent := tags.filter fun tag =>
    observed.count tag < storyTags.count tag || missing.any (·.pred == tag)
  let linked := fun tag => connectedTag events tag && !absent.contains tag
  let conn := tags.filter linked
  let unconn := tags.filter (!linked ·)
  let used := (events.filter (·.status.credited)).flatMap (·.premises)
  let leaves := events.flatMap (·.premises)
  let facts := nodesByKind g .storyFact
  { visibleCount := facts.length
    materializedCount := (materializedDots g).length
    hypothesisCount := (nodesByKind g .hypothesis).length
    stepCount := g.steps.length
    unopposedAction := isUnopposedAction base
    unopposedOptions := unopposedOptions base
    substituteOptions := substituteOptions base
    hasTension := (materializedDots g).any (·.atom.pred == "tension")
    hasSubstitute := (materializedDots g).any (·.atom.pred == "forced_substitute")
    connected := conn
    unconnected := unconn
    events := events
    complete := unconn.isEmpty && extra.isEmpty && missing.isEmpty && observed.contains "actual_action"
    missingTargets := absent
    missingEvents := missing
    unexpectedEvents := extra
    unusedFacts := facts.filter (!used.contains ·)
    unusedAssumptions := g.nodes.filter (fun n =>
      (n.kind == .assumption || n.kind == .setting || n.kind == .hypothesis) && !leaves.contains n)
    context := g.nodes.filter (fun n => n.kind == .setting || n.kind == .assumption) }

end DecisionDSL.V2.NarrativeGraph
