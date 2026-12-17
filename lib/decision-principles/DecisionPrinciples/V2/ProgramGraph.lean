import DecisionPrinciples.V2.ProgramInput

/-! Compile earlier observations into inspectable reasons. The two operations
    below feed the existing NarrativeGraph closure. Neither reads any decision. -/
namespace DecisionDSL.V2.Program
open Lean NarrativeGraph

private def truth (ns : List Node) (yes no : Atom) : Option Bool :=
  if hasAtom ns yes then some true else if hasAtom ns no then some false else none

structure EffectTest where
  direct : Bool
  goal : String
  condition : String
  active : Bool
  met : Option Bool
  effects : List (String × Option Bool)
  chances : List String
  pursueChance : Bool
  selected : Option String
  deriving ToJson, DecidableEq, Repr

/-- Only an explicit setting can promote a possible effect to a reason to
    try. Keep the factual prediction unknown even in this mode. -/
def considered (effects : List (String × Option Bool)) (chances : List String)
    (willing : Bool) : List (String × Option Bool) :=
  if willing then effects.map fun (a,x) =>
    (a, if x.isNone && chances.contains a then some true else x)
  else effects

/-- If an unknown effect is selected as progress, the option must have an
    explicit prospect and the caller must enable it. Silence cannot qualify. -/
theorem prospect_needs_both {active required willing : Bool} {met : Option Bool}
    {keys chances : List String} {effects : List (String × Option Bool)} {key : String}
    (unknown : (effects.lookup key).join = none)
    (win : Process.progress active required met keys (considered effects chances willing) = some key) :
    willing = true ∧ key ∈ chances := by
  have effect := (Process.progress_needs_contrast win).2.2.2.1
  cases willing with
  | false => simp [considered,unknown] at effect
  | true =>
    refine ⟨rfl, ?_⟩
    by_cases yes : key ∈ chances
    · exact yes
    have same : (considered effects chances true).lookup key = effects.lookup key := by
      clear win effect unknown
      induction effects with
      | nil => rfl
      | cons a xs ih =>
        obtain ⟨name,value⟩ := a
        by_cases eq : key = name
        · subst name
          simp [considered,yes]
        · simp [considered] at ih
          have diff : (key == name) = false := by simpa using eq
          simp [considered,List.lookup_cons,diff,ih]
    rw [same, unknown] at effect
    contradiction

/-- Compare direct effects on a goal or effects on an explicit prerequisite. Negative
    effects require a premise. Failure to find a positive effect is insufficient. -/
def checkEffect (ns : List Node) (p : String) (keys : List String)
    (goal condition : String) : EffectTest :=
  let active := hasAtom ns ⟨"has_goal",[p,goal]⟩
  let direct := goal == condition
  let required := direct || hasAtom ns ⟨"goal_requires",[p,goal,condition]⟩
  let met := truth ns ⟨"met",[p,condition]⟩ ⟨"unmet",[p,condition]⟩
  let effects := keys.map fun a =>
    (a,truth ns ⟨"establishes",[a,condition]⟩ ⟨"leaves_unmet",[a,condition]⟩)
  let chances := keys.filter fun a => hasAtom ns ⟨"may_establish",[a,condition]⟩
  let willing := hasAtom ns ⟨"pursue_chance",[p,goal]⟩
  let selected := Process.progress active required met keys (considered effects chances willing)
  ⟨direct,goal,condition,active,met,effects,chances,willing,selected⟩

theorem prerequisite_requires_relation {ns : List Node} {p goal c key : String} {keys : List String}
    (distinct : goal ≠ c) (win : (checkEffect ns p keys goal c).selected = some key) :
    hasAtom ns ⟨"goal_requires",[p,goal,c]⟩ = true := by
  simp only [checkEffect] at win
  have needed := (Process.progress_needs_contrast win).2.1
  simpa [distinct] using needed

def EffectTest.step (t : EffectTest) (p : String) : Option Step := do
  let key ← t.selected
  let attempt := t.chances.contains key
  let facts := t.effects.flatMap fun (a,_) =>
    let pred := if a != key then "leaves_unmet" else if attempt then "may_establish" else "establishes"
    [Atom.mk "option" [a], Atom.mk pred [a,t.condition]]
  let setting := if attempt then [Atom.mk "pursue_chance" [p,t.goal]] else []
  let relation := if t.direct then [] else [Atom.mk "goal_requires" [p,t.goal,t.condition]]
  let rule := if attempt then "u_only_prospect"
    else if t.direct then "u_direct_effect" else "u_clear_prerequisite"
  return ⟨rule,.derived,.before,
    [⟨"has_goal",[p,t.goal]⟩,⟨"unmet",[p,t.condition]⟩] ++ relation ++ setting ++ facts,
    ⟨"pro_reason",[p,key,t.goal]⟩⟩

structure PropertyTest where
  rule : String
  key : String
  required : List Atom
  missing : List Atom
  supplied : Bool
  defeatedBy : List Atom
  property : String
  deriving ToJson, DecidableEq, Repr

def checkProperty (ns : List Node) (p key : String) (d : PropertyDefault) : PropertyTest :=
  let premises := [Atom.mk "actor" [p],Atom.mk "option" [key]] ++
    d.circumstances.map (fun c => ⟨"detail",[p,c]⟩) ++
    d.properties.map (fun x => ⟨"has_property",[key,x]⟩)
  let exceptions := d.exceptions.map fun x => Atom.mk "has_property" [key,x]
  ⟨d.id,key,premises,premises.filter (!hasAtom ns ·),
    hasAtom ns ⟨"has_property",[key,d.property]⟩, exceptions.filter (hasAtom ns), d.property⟩

def PropertyTest.step (t : PropertyTest) : Option Step :=
  if t.missing.isEmpty && !t.supplied && t.defeatedBy.isEmpty then
    some ⟨"u_joint_property",.commonSense,.before,⟨"default",[t.rule]⟩ :: t.required,
          ⟨"has_property",[t.key,t.property]⟩⟩
  else none

theorem joint_step_needs_all {ns : List Node} {p a : String} {d : PropertyDefault} {st : Step}
    (fired : (checkProperty ns p a d).step = some st) :
    ∀ x ∈ (checkProperty ns p a d).required, hasAtom ns x = true := by
  unfold PropertyTest.step at fired
  split at fired
  · rename_i ok
    simp only [checkProperty,Bool.and_eq_true,List.isEmpty_iff,List.filter_eq_nil_iff] at ok
    intro x hx
    simpa using ok.1.1 x hx
  · contradiction

theorem default_yields_to_evidence {t : PropertyTest} {st : Step}
    (fired : t.step = some st) : t.supplied = false ∧ t.defeatedBy = [] := by
  unfold PropertyTest.step at fired
  split at fired
  · rename_i gate
    simp only [Bool.and_eq_true,List.isEmpty_iff] at gate
    exact ⟨by simpa using gate.1.2,gate.2⟩
  · contradiction

/-- Only an unmet intermediate requirement warrants working on its
    prerequisites. An unknown or satisfied intermediate blocks this path. -/
def chain (s : StoryPayload) (p : String) : List Step :=
  -- Choose a deterministic witness if more than one route reaches a condition.
  let edges := (dependencies s.inputs).mergeSort (fun x y => if x.1 == y.1 then x.2 ≤ y.2 else x.1 < y.1)
  let needed := Process.infer edges fun c => hasAtom s.inputs ⟨"unmet",[p,c]⟩
  let link := fun x y => Atom.mk "goal_requires" [p,x,y]
  needed.map fun v => ⟨"u_pending_dependency",.derived,.before,
    [link v.left v.mid,⟨"unmet",[p,v.mid]⟩,link v.mid v.right],link v.left v.right⟩

/-- Check the cited premises against the graph before each insertion,
    including any intermediate requirement. -/
private def attach (g : Graph) (links : List Step) : Except String Graph := do
  let mut ns := g.nodes
  for st in links do
    unless st.premises.all (hasAtom ns) do throw "missing premise in compiled step"
    let depth := maxDepthOf (ns.filter (st.premises.contains ·.atom)) + 1
    ns := addNodeIfNew ns ⟨st.conclusion, st.layer, .before, st.ruleId, depth⟩
  return ⟨ns,g.steps ++ links⟩

private def seed (lib : Library) (s : StoryPayload) (p : String) : Except String Graph := do
  let defaults := lib.defaults.map fun d =>
    Node.mk ⟨"default",[d.id]⟩ .assumption .before d.source 0
  let initial := (lib.worldKB.filter (·.phase == .before)) ++ s.inputs ++ defaults
  attach ⟨initial,[]⟩ (chain s p)

/-- Keep the original root and leaves for each positive and negative reason.
    A default, setting or proposed comparison remains visible in the path. -/
structure Path where
  root : Atom
  premises : List Node
  steps : List Step
  evidence : EventStatus
  deriving ToJson

def path (g : Graph) (root : Atom) : Path :=
  let steps := traceCone g root (g.steps.length + 1)
  let used := steps.flatMap (·.premises)
  let leaves := g.nodes.filter fun n => n.depth == 0 && used.contains n.atom
  ⟨root,leaves,steps,classifyEvent false false [root] leaves []⟩

structure View where
  id : String
  actor : String
  scope : String
  comparison : Process.Comparison
  effects : List EffectTest
  properties : List PropertyTest
  paths : List Path
  unused : List Node
  steps : List Step
  deriving ToJson

/-- An observed equality is different from two missing effects. The equality
    is relative to the caller's stated criterion, such as having a chance. -/
def EffectTest.knownEqual (t : EffectTest) : Bool :=
  let values := (considered t.effects t.chances t.pursueChance).map Prod.snd
  t.active && t.met == some false && !values.isEmpty && !values.contains none &&
    values.eraseDups.length == 1

private def compareReasons (g : Graph) (p : String) (keys : List String)
    (access : Access) (effects : List EffectTest) : Process.Comparison :=
  let availability := keys.map fun a =>
    (a, truth g.nodes ⟨"feasible",[p,a]⟩ ⟨"blocked",[p,a]⟩)
  let pos := fun a => reasons g "pro_reason" p a
  let neg := fun a => reasons g "con_reason" p a
  -- Avoiding an option is no advantage when the rival has the same
  -- burden. Preserve any independent positive route as a mixed effect.
  let commonBurden := (keys.flatMap neg).eraseDups.filter fun r =>
    keys.all fun a => (neg a).contains r &&
      (stepsTo g ⟨"pro_reason",[p,a,r]⟩).all fun st =>
        ["u_cost_deters","u_unmet_prereq"].contains st.ruleId
  let commonBenefit := (keys.flatMap pos).eraseDups.filter fun r => keys.all fun k => (pos k).contains r
  let shared := commonBenefit ++ commonBurden
  let mixed := (keys.flatMap fun a => (pos a).filter fun r =>
    (neg a).contains r && !commonBurden.contains r).eraseDups.mergeSort
  -- An objection cannot silently vanish just because it has no positive
  -- counterpart. The existing cost and avoidance rules often supply one.
  let unpaired := (keys.flatMap fun a => (neg a).filter fun r =>
    !commonBurden.contains r && !keys.any (fun b => b != a && (pos b).contains r)).eraseDups.mergeSort
  let votes := keys.flatMap fun a =>
    ((pos a).eraseDups.mergeSort.filter (!shared.contains ·)).map (fun r => Priority.Reason.mk r a)
  let equal := effects.filterMap fun t =>
    if t.knownEqual && !votes.any (·.name == t.goal) then some t.goal else none
  ⟨availability,access == .assumeOffered,(shared ++ equal).eraseDups.mergeSort,mixed,unpaired,votes⟩

/-- The only graph used for selection. All references are scoped to a
    validated, single-actor, two-option window. -/
def prepareGraph (lib : Library) (w : Window) : Except String (View × Graph) := do
  validateForward lib w
  let s := w.story
  let p ← singleActor s
  let keys := menu s
  let initial ← seed lib s p
  let effects := initial.nodes.filterMap fun n => match n.atom with
    | ⟨"goal_requires",[_,g,c]⟩ => some (checkEffect initial.nodes p keys g c)
    | ⟨"has_goal",[_,g]⟩ =>
        if s.inputs.any (fun x => ["establishes","may_establish","leaves_unmet"].contains x.atom.pred &&
            x.atom.args.getLast? == some g) then some (checkEffect initial.nodes p keys g g)
        else none
    | _ => none
  let tests := lib.defaults.flatMap fun d => keys.map fun a => checkProperty s.inputs p a d
  let links := effects.filterMap (·.step p) ++ tests.filterMap (·.step)
  let start ← attach initial links
  let g := deriveLoop universalRules 12 start
  unless stepAll universalRules g == g && maxDepthOf g.nodes ≤ 12 do
    throw "reason graph did not reach closure within the v2.1 audit bound"
  let paths := g.nodes.filterMap fun n =>
    if ["pro_reason","con_reason"].contains n.atom.pred then some (path g n.atom) else none
  let used := paths.flatMap (·.premises)
  let unused := s.inputs.filter fun n => !used.contains n && !["actor","option","avoids"].contains n.atom.pred
    && !["blocked","feasible"].contains n.atom.pred
  return (⟨s.id,p,w.scope,compareReasons g p keys w.access effects,effects,tests,paths,unused,g.steps⟩,g)

def prepare (lib : Library) (w : Window) : Except String View :=
  (prepareGraph lib w).map Prod.fst

end DecisionDSL.V2.Program
