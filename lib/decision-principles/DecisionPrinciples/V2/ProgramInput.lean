import DecisionPrinciples.V2.NarrativeGraph
import DecisionPrinciples.V1.Process

/-! A window is the existing NarrativeGraph payload plus explicit interpretation
    settings. Extra relations have the same phase and provenance discipline
    as the older vocabulary. The v2.1 reader and its frozen rules do not change. -/
namespace DecisionDSL.V2.Program
open Lean NarrativeGraph

inductive Access where
  | requireKnown
  | assumeOffered
  deriving FromJson, ToJson, DecidableEq, Repr

structure Window where
  scope : String
  access : Access
  story : StoryPayload
  deriving FromJson, ToJson

/-- A defeasible background premise. Antecedents must be observed together
    for this actor and this option. The output must name an existing cost
    property. No output can trigger another default. -/
structure PropertyDefault where
  id : String
  source : String
  circumstances : List String
  properties : List String
  exceptions : List String := []
  property : String
  deriving FromJson, ToJson, DecidableEq, Repr

structure Library where
  worldKB : List Node
  defaults : List PropertyDefault := []
  deriving FromJson, ToJson

/-- A deliberately scoped hypothesis, never a statement from the actor. -/
structure Policy where
  actor : String
  scope : String
  order : List Priority.Edge
  deriving FromJson, ToJson, DecidableEq, Repr

def earlier (s : StoryPayload) : StoryPayload :=
  {s with dots := s.dots.filter (·.phase == .before), bridges := [], inventory := none, targets := []}

def Window.earlier (w : Window) : Window := {w with story := Program.earlier w.story}

def menu (s : StoryPayload) : List String :=
  (s.inputs.filterMap fun n => match n.atom with
    | ⟨"option", [a]⟩ => some a
    | _ => none).mergeSort

def singleActor (s : StoryPayload) : Except String String :=
  match actors ⟨s.dots,[]⟩ with
  | [p] => .ok p
  | _ => .error s!"{s.id}: expected exactly one decision maker"

def validName (x : String) : Bool := !x.trimAscii.isEmpty && x.trimAscii.toString == x && !isVar x

def validateLibrary (lib : Library) : Except String Unit := do
  validateKB lib.worldKB
  let outputs := lib.defaults.map (·.property)
  unless Properties.unique (lib.defaults.map (·.id)) do throw "duplicate default"
  for d in lib.defaults do
    unless validName d.id && validName d.property && !d.source.trimAscii.isEmpty &&
      !d.circumstances.isEmpty && !d.properties.isEmpty &&
      Properties.unique d.circumstances && Properties.unique (d.properties ++ d.exceptions) &&
      (d.circumstances ++ d.properties ++ d.exceptions).all validName do
      throw "a default needs a source, actor circumstances and option properties"
    if (d.properties ++ d.exceptions).any outputs.contains then throw "defaults may read only input properties"
    unless lib.worldKB.any (fun n => n.atom.pred == "imposes_cost" &&
        n.atom.args.head? == some d.property) do throw "unknown cost property"

def extension (n : Node) : Bool :=
  ["goal_requires", "met", "establishes", "may_establish", "leaves_unmet", "pursue_chance"].contains n.atom.pred

private def validateExtension (s : StoryPayload) (p : String) (n : Node) : Except String Unit := do
  let keys := menu s
  let symbol := fun x => validName x && !keys.contains x && x != p && x != genericGoal
  unless n.phase == .before && n.depth == 0 && !n.source.trimAscii.isEmpty &&
      !n.atom.args.any isVar do throw "invalid origin or phase for relation"
  if (n.atom.pred == "pursue_chance") != (n.kind == .setting) then
    throw "only the caller can enable consideration of an uncertain prospect"
  let ok := match n.atom with
    | ⟨"goal_requires", [q,g,c]⟩ => q == p && symbol g && symbol c && g != c
    | ⟨"met", [q,c]⟩ => q == p && symbol c && !hasAtom s.inputs ⟨"unmet",[q,c]⟩
    | ⟨"pursue_chance", [q,g]⟩ => q == p && symbol g
    | ⟨pred, [a,c]⟩ =>
      let forms := ["establishes","may_establish","leaves_unmet"]
      keys.contains a && symbol c && forms.contains pred &&
        !forms.any (fun other => other != pred && hasAtom s.inputs ⟨other,[a,c]⟩)
    | _ => false
  unless ok do throw s!"{s.id}: invalid or contradictory relation {n.atom.render}"

def dependencies (ns : List Node) : List Priority.Edge :=
  ns.filterMap fun n => match n.atom with
    | ⟨"goal_requires",[_,g,c]⟩ => some (g,c)
    | _ => none

private def validateDependencies (s : StoryPayload) (p : String) : Except String Unit := do
  let edges := dependencies s.inputs
  unless acyclic edges do throw "cyclic prerequisite"
  for (g,c) in Process.closure edges do
    if hasAtom s.inputs ⟨"met",[p,g]⟩ && hasAtom s.inputs ⟨"unmet",[p,c]⟩ then
      throw "goal achieved with a known unmet prerequisite"
    for a in menu s do
      if (hasAtom s.inputs ⟨"establishes",[a,g]⟩ || hasAtom s.inputs ⟨"may_establish",[a,g]⟩) &&
          hasAtom s.inputs ⟨"leaves_unmet",[a,c]⟩ then
        throw "an action cannot attain a goal while leaving a necessary condition unmet"

def validateWindow (lib : Library) (w : Window) : Except String Unit := do
  let s := w.story
  unless validName w.scope && s.bridges.isEmpty && s.title.isEmpty do
    throw "supply a scope and keep text and hypotheses outside the story"
  let base := {s with
    dots := s.dots.filter (!extension ·)
    context := s.context.map (fun ns => ns.filter (!extension ·))}
  validateRequest ⟨lib.worldKB, base, false⟩
  let p ← singleActor s
  let keys := menu s
  unless keys.length == 2 && keys.all validName && validName p do
    throw s!"{s.id}: this comparison requires two distinct options"
  unless s.dots.all (·.kind == .storyFact) &&
    (s.context.getD []).all (fun n => n.kind == .assumption || n.kind == .setting) &&
    (s.inputs.map (·.atom)).eraseDups.length == s.inputs.length do
    throw "duplicate relation or invalid provenance"
  for n in s.inputs do
    if extension n then validateExtension s p n
    if ["has_goal","unmet","requires_before","fulfills","detail","has_property"].contains n.atom.pred then
      unless n.atom.args.getLast?.any (fun x => validName x && !keys.contains x) do
        throw "a menu key cannot be a goal, condition, property or reason"
  for n in lib.worldKB do
    if ["promotes","harms","imposes_cost","norm_of"].contains n.atom.pred &&
        n.atom.args.getLast?.any keys.contains then throw "a menu key cannot be a knowledge reason"
  validateDependencies s p
  for d in lib.defaults do
    if (d.circumstances ++ d.properties ++ d.exceptions ++ [d.property]).any keys.contains then
      throw "a default cannot reference menu keys"
  if let some inventory := s.inventory then
    let observed := (s.dots.filter (fun n => eventTags.contains n.atom.pred)).map Node.atom
    unless observed.length == inventory.length && observed.all inventory.contains do
      throw s!"{s.id}: event inventory differs from the record"

def validateForward (lib : Library) (w : Window) : Except String Unit := do
  validateWindow lib w
  unless w.story.inputs.all (·.phase == .before) && w.story.targets.isEmpty &&
    w.story.inventory.isNone do throw "forward input must contain only earlier circumstances"

def validOrder (order : List Priority.Edge) : Bool :=
  order.eraseDups.length == order.length &&
    order.all (fun (x,y) => validName x && validName y && x != y) && acyclic order

theorem order_excludes_cycles {order : List Priority.Edge} (h : validOrder order = true)
    (cycle : List String) : ¬ ClosedPredecessors order cycle := by
  simp only [validOrder, Bool.and_eq_true] at h
  exact acyclic_excludes_cycles h.2 cycle

end DecisionDSL.V2.Program
