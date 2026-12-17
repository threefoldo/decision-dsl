import DecisionPrinciples.V2.Rules

/-! A payload is one decision episode. Its ID scopes the menu, priorities and event
    references. Use distinct IDs for successive actions, even by the same actor. -/
namespace DecisionDSL.V2.NarrativeGraph
open Lean

structure StoryPayload where
  id : String
  dataset : String := ""
  domain : String := ""
  batch : String := ""
  title : String := ""
  dots : List Node
  targets : List String
  bridges : List Node := []
  /-- Menu assumptions and task settings, never observations. -/
  context : Option (List Node) := none
  /-- Optional occurrence-level source inventory, never seeded into the closure. -/
  inventory : Option (List Atom) := none
  deriving FromJson, ToJson

structure EvalRequest where
  worldKB : List Node
  story : StoryPayload
  useBridges : Bool := false
  deriving FromJson, ToJson

def StoryPayload.inputs (s : StoryPayload) := s.dots ++ s.context.getD []

def eventTags := ["initial_plan", "changed_mind", "actual_action", "later_feeling", "later_outcome"]

def actions (ns : List Node) : List (String × String) :=
  ns.filterMap fun n => match n.atom with
    | ⟨"actual_action", [p, a]⟩ => some (p, a)
    | _ => none

def hasAtom (ns : List Node) (a : Atom) : Bool := ns.any (·.atom == a)

def priorities (hs : List Node) : List (String × String × String) :=
  hs.filterMap fun n => match n.atom with
    | ⟨"outweighs", [p, x, y]⟩ => some (p, x, y)
    | _ => none

def orderFor (hs : List Node) (p : String) :=
  ((priorities hs).filter (·.1 == p)).map Prod.snd

/-- A strict order is local to an actor and episode. Reversed orders in separate
    candidate interpretations can each be coherent. -/
def prioritiesConsistent (hs : List Node) : Bool :=
  let edges := priorities hs
  edges.all (fun e => e.2.1 != e.2.2) &&
    (edges.map Prod.fst).eraseDups.all fun p =>
      acyclic (orderFor hs p)

theorem no_self_priority {hs : List Node} (ok : prioritiesConsistent hs = true)
    {p x y : String} (h : (p, x, y) ∈ priorities hs) : x ≠ y := by
  simp only [prioritiesConsistent, Bool.and_eq_true] at ok
  have hx := List.all_eq_true.mp ok.1 _ h
  simpa using hx

theorem consistent_priorities_exclude_loops {hs : List Node} (ok : prioritiesConsistent hs = true)
    (p : String) (xs : List String) : ¬ ClosedPredecessors (orderFor hs p) xs := by
  by_cases present : p ∈ ((priorities hs).map Prod.fst).eraseDups
  · simp only [prioritiesConsistent, Bool.and_eq_true] at ok
    exact acyclic_excludes_cycles (List.all_eq_true.mp ok.2 p present) xs
  · intro loop
    obtain ⟨x,hx⟩ := List.exists_mem_of_ne_nil _ loop.1
    obtain ⟨y,_,edge⟩ := loop.2 x hx
    obtain ⟨e,he,_⟩ := List.mem_map.mp edge
    obtain ⟨mem,eq⟩ := List.mem_filter.mp he
    exact present (List.mem_eraseDups.mpr (List.mem_map.mpr ⟨e,mem,by simpa using eq⟩))

def genericGoal := "personal_fulfillment"
def genericCategory := "valued_activity"

def isGeneric (a : Atom) : Bool :=
  match a with
  | ⟨"has_goal", [_, g]⟩ => g == genericGoal
  | ⟨"instance_of", [_, c]⟩ => c == genericCategory
  | _ => false

def validSeed (n : Node) : Bool :=
  n.depth == 0 && !n.source.toList.all Char.isWhitespace && atomArityValid n.atom &&
    atomGround n.atom && n.atom.args.all (fun x => !x.toList.all Char.isWhitespace)

/-- Generic goal and activity must be replayed together for this exact event.
    The broader source and knowledge vocabularies cannot be passed as bridges. -/
def validBridges (s : StoryPayload) (hs : List Node) : Bool :=
  let generic := hs.filter fun h => isGeneric h.atom
  let paired := generic.isEmpty || match actions s.dots with
    | [(p, a)] => generic.length == 2 &&
        hasAtom generic ⟨"has_goal", [p, genericGoal]⟩ &&
        hasAtom generic ⟨"instance_of", [a, genericCategory]⟩
    | _ => false
  paired && prioritiesConsistent hs &&
    (hs.map Node.atom).eraseDups.length == hs.length &&
    hs.all fun n =>
      n.kind == .hypothesis && n.phase == .before && validSeed n &&
      allowedBridgePredicates.contains n.atom.pred &&
      match n.atom with
      | ⟨"outweighs", p :: _⟩ | ⟨"salience_shift", p :: _⟩ =>
        hasAtom s.dots ⟨"actor", [p]⟩ && (actions s.dots).all (·.1 == p)
      | a => isGeneric a

private def phaseFor : String → Phase
  | "actual_action" | "changed_mind" | "at_decision" => .decision
  | "later_feeling" | "later_outcome" => .after
  | _ => .before

private def checkReferences (s : StoryPayload) (a : Atom) : Except String Unit := do
  let ns := s.inputs
  let actor := fun p => hasAtom ns ⟨"actor", [p]⟩
  let option := fun x => hasAtom ns ⟨"option", [x]⟩
  let occasion := fun x => hasAtom ns ⟨"occasion", [x]⟩
  let valid := match a with
    | ⟨"option", [x]⟩ => !occasion x && !actor x
    | ⟨"changed_mind", [p, x, y]⟩ => actor p && option x && option y && x != y &&
        (actions s.dots).all (fun pair => pair == (p, y)) &&
        ns.all (fun n => match n.atom with
          | ⟨"initial_plan", [q, z]⟩ => q != p || z == x
          | _ => true)
    | ⟨"actual_action", [p, x]⟩ => actor p && option x
    | ⟨"avoids", [x, y]⟩ => option x && option y && x != y
    | ⟨"has_property", x :: _⟩ | ⟨"fulfills", x :: _⟩ => option x
    -- Local menu keys cannot serve as categories for other actions. A
    -- positive feeling must be classified by the after-phase knowledge base.
    | ⟨"instance_of", [x, cat]⟩ =>
      (option x || occasion x) && !option cat && !occasion cat && cat != "positive_feeling"
    | ⟨"later_feeling", [p, x]⟩ => actor p && !option x && !occasion x
    | ⟨"blocked", [p, x]⟩ => actor p && option x && !hasAtom ns ⟨"feasible", [p, x]⟩
    | ⟨"feasible", p :: x :: _⟩ | ⟨"requires_before", p :: x :: _⟩ |
      ⟨"initial_plan", p :: x :: _⟩ => actor p && option x
    | ⟨"has_goal", p :: _⟩ | ⟨"unmet", p :: _⟩ |
      ⟨"later_outcome", p :: _⟩ | ⟨"at_decision", p :: _⟩ | ⟨"detail", p :: _⟩ => actor p
    | _ => true
  unless valid do throw s!"{s.id}: inconsistent or undeclared reference in {a.render}"

private def validateSource (s : StoryPayload) : Except String Unit := do
  if s.id.toList.all Char.isWhitespace || s.dots.isEmpty then throw "nonempty story.id and story.dots required"
  if (actions s.dots).length > 1 then
    throw s!"{s.id}: multiple actions require separate episode IDs"
  if (s.dots.filter (·.atom.pred == "changed_mind")).length > 1 then
    throw s!"{s.id}: multiple revisions require separate episode IDs"
  let planners := (s.dots.filter (·.atom.pred == "initial_plan")).map (·.atom.args.head?)
  if planners.eraseDups.length != planners.length then
    throw s!"{s.id}: multiple plans by the same actor require separate episode IDs"
  if !(s.dots.any (·.atom.pred == "actor")) then throw s!"{s.id}: missing actor"
  unless s.targets.all eventTags.contains do throw s!"{s.id}: unknown event target"
  if let some expected := s.inventory then
    unless expected.eraseDups.length == expected.length && expected.all (fun a =>
      eventTags.contains a.pred && atomArityValid a && atomGround a &&
      a.args.all (fun x => !x.toList.all Char.isWhitespace)) do
      throw s!"{s.id}: invalid or duplicate source event in inventory"
  for n in s.dots do
    unless n.kind == .storyFact do throw s!"{s.id}: only source facts belong in dots"
  for n in s.context.getD [] do
    unless (n.kind == .assumption || n.kind == .setting) && n.phase == .before &&
        !eventTags.contains n.atom.pred && n.atom.pred != "actor" do
      throw s!"{s.id}: invalid context premise {n.atom.render}"
  let ns := s.inputs
  if (ns.map Node.atom).eraseDups.length != ns.length then
    throw s!"{s.id}: duplicate fact or ambiguous provenance"
  for n in ns do
    unless allowedStoryPredicates.contains n.atom.pred && validSeed n &&
        n.phase == phaseFor n.atom.pred && !isGeneric n.atom do
      throw s!"{s.id}: invalid source, phase, kind or arguments for {n.atom.render}"
    checkReferences s n.atom

private def validateHypotheses (s : StoryPayload) : Except String Unit := do
  unless validBridges s s.bridges do
    throw s!"{s.id}: invalid hypothesis, incomplete fallback or cyclic priority"

def validateStory (s : StoryPayload) : Except String Unit := do
  validateSource s
  validateHypotheses s

private def validatePremises (kb : List Node) (s : StoryPayload) : Except String Unit := do
  validateKB kb
  validateSource s
  -- A local option named after a category would inherit its benefits without
  -- an explicit classification. Also disallow duplicate provenance across layers.
  for n in s.inputs do
    if hasAtom kb n.atom then
      throw s!"{s.id}: duplicate story and knowledge premise {n.atom.render}"
    if n.atom.pred == "option" && kb.any (fun k =>
        ["promotes", "harms", "instance_of"].contains k.atom.pred &&
        k.atom.args.head? == n.atom.args.head?) then
      throw s!"{s.id}: use a local option key distinct from KB subjects"

def validateRequest (req : EvalRequest) : Except String Unit := do
  validatePremises req.worldKB {req.story with bridges := []}
  validateHypotheses req.story

def replayRequest (req : EvalRequest) (hs : List Node) : EvalRequest :=
  { req with story := {req.story with bridges := hs}, useBridges := true }

/-- Replaying an admissible hypothesis list preserves input validity. -/
theorem validate_replay {req : EvalRequest} (ok : validateRequest req = .ok ())
    {hs : List Node} (valid : validBridges req.story hs = true) :
    validateRequest (replayRequest req hs) = .ok () := by
  have h : validBridges {req.story with bridges := hs} hs = true := valid
  cases prem : validatePremises req.worldKB {req.story with bridges := []} with
  | error err =>
    simp [validateRequest, prem, bind, Except.bind] at ok
  | ok result =>
    cases result
    simp [validateRequest, replayRequest, prem, validateHypotheses, h, bind, Except.bind, pure, Except.pure]

end DecisionDSL.V2.NarrativeGraph
