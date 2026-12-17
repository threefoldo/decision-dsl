import DecisionPrinciples.V1.NarrativeGraph

/-!
# Universal O(1) NarrativeGraph Study (`narrative-graph-v1`)

Demonstrates **compressed, universal reasoning**:
- **Fixed reasoning rule library:** `DecisionDSL.NarrativeGraph.universalRules`
  (**18 rules total — O(1), zero domain words, zero growth across cases**).
- **Declarative common-sense world knowledge:** `sharedWorldKB` (pure `.worldKnowledge`
  facts describing categories, norms, effects, and costs — NOT reasoning rules).
- **8 real cases across 6 domains** from this repository, all solved by the exact
  same 18 universal rules:
  1. `HappyDB-78836`  (Family Holiday)    — Easter 12h drive home
  2. `HappyDB-75932`  (Health & Habit)    — Water instead of usual soda
  3. `HappyDB-114065` (Work & Logistics)  — WFH on appliance delivery day
  4. `HappyDB-110046` (Relationship)      — Weeknight video chat with distant girlfriend
  5. `PFG-15830`      (Charitable Giving) — Parent declines unfamiliar charity
  6. `Scruples-Sad7s15` (Family & Rest)   — Staying home to rest despite host effort
  7. `HappyDB-78466`  (Health & Work)     — Calling in sick on a workday (+0 rules!)
  8. `HappyDB-80675`  (Commute & Wellness)— Walking 2 miles to class vs. Metro (+0 rules!)
-/
open DecisionDSL.NarrativeGraph

namespace NarrativeGraphV1

/-! ## 1. Shared Declarative World Knowledge Base (Pure Data, NOT Reasoning Rules) -/

def kbFact (pred : String) (args : List String) (src : String) : Node :=
  { atom := ⟨pred, args⟩, kind := .worldKnowledge, phase := .before, source := src }

def kbFeeling (feel : String) : Node :=
  { atom := ⟨"instance_of", [feel, "positive_feeling"]⟩,
    kind := .worldKnowledge, phase := .after, source := "kb/affect" }

/-- One shared declarative common-sense KB passed identically to EVERY case.
    Ground-level story predicates (`occasion`, `option`) ensure unrelated KB facts
    never fire or clutter an unrelated story. -/
def sharedWorldKB : List Node := [
  -- Calendar & social norms
  kbFact "instance_of" ["Easter", "major_family_holiday"] "kb/calendar",
  kbFact "instance_of" ["Thanksgiving", "major_family_holiday"] "kb/calendar",
  kbFact "norm_of"     ["major_family_holiday", "gather_with_family_in_person"] "kb/culture",
  kbFact "norm_of"     ["host_special_effort", "reciprocity_attendance"] "kb/social",

  -- Category -> promoted / harmed goals
  kbFact "promotes" ["healthy_drink", "health"] "kb/nutrition",
  kbFact "harms"    ["high_sugar_drink", "health"] "kb/nutrition",
  kbFact "promotes" ["present_for_delivery", "receive_delivery"] "kb/logistics",
  kbFact "promotes" ["in_person_visit", "live_contact"] "kb/communication",
  kbFact "promotes" ["live_video_call", "live_contact"] "kb/communication",
  kbFact "promotes" ["child_welfare_donation", "help_children"] "kb/charity",
  kbFact "promotes" ["rest_while_ill", "recover_from_illness"] "kb/health",
  kbFact "harms"    ["work_while_ill", "recover_from_illness"] "kb/health",
  kbFact "promotes" ["outdoor_walk", "mental_refreshment"] "kb/wellness",

  -- Property -> imposed cost / burden
  kbFact "imposes_cost" ["round_trip_12h", "travel_burden"] "kb/effort",
  kbFact "imposes_cost" ["daily_commute", "travel_burden"] "kb/effort",
  kbFact "imposes_cost" ["long_walk_2mi", "physical_effort"] "kb/effort",
  kbFact "imposes_cost" ["breaks_usual_habit", "habit_inertia"] "kb/psychology",
  kbFact "imposes_cost" ["draining_while_fatigued", "exhaustion_burden"] "kb/health",
  kbFact "imposes_cost" ["strains_ill_body", "physical_strain"] "kb/health",

  -- Positive retrospective evaluations (used only in `.after` coherence)
  kbFeeling "no_regrets",
  kbFeeling "felt_good",
  kbFeeling "felt_valued_settled",
  kbFeeling "cleared_mind"
]

/-! ## 2. Eight Real Cases Expressed Purely as Visible Story Dots -/

structure StoryCase where
  id : String
  domain : String
  title : String
  dots : List Node
  targets : List String
  bridges : List Node := []

def dot (pred : String) (args : List String) (phase : Phase := .before) (src : String := "") : Node :=
  { atom := ⟨pred, args⟩, kind := .storyFact, phase := phase, source := src }

def hyp (pred : String) (args : List String) (src : String) : Node :=
  { atom := ⟨pred, args⟩, kind := .hypothesis, phase := .before, source := src }

-- Case 1: HappyDB 78836 (Family Holiday — Easter 12-hour drive)
def case78836 : StoryCase := {
  id := "HappyDB-78836"
  domain := "Family Holiday"
  title := "Easter 12-hour drive home after planning to stay away"
  targets := ["initial_plan", "changed_mind", "actual_action", "later_feeling"]
  dots := [
    dot "actor"         ["writer"] .before "78836/s1",
    dot "occasion"      ["Easter"] .before "78836/s1",
    dot "option"        ["drive_home"] .before "78836/s1",
    dot "option"        ["stay_away"] .before "78836/s2",
    dot "fulfills"      ["drive_home", "gather_with_family_in_person"] .before "78836/s1",
    dot "has_property"  ["drive_home", "round_trip_12h"] .before "78836/s1",
    dot "avoids"        ["stay_away", "drive_home"] .before "78836/s2",
    dot "initial_plan"  ["writer", "stay_away"] .before "78836/s2",
    dot "changed_mind"  ["writer", "stay_away", "drive_home"] .decision "78836/s3",
    dot "actual_action" ["writer", "drive_home"] .decision "78836/s3",
    dot "later_feeling" ["writer", "no_regrets"] .after "78836/s4"
  ]
  bridges := [
    hyp "outweighs"      ["writer", "gather_with_family_in_person", "travel_burden"] "bridge/tradition_over_travel",
    hyp "salience_shift" ["writer", "gather_with_family_in_person"] "bridge/holiday_salience"
  ]
}

-- Case 2: HappyDB 75932 (Health & Habit — Water instead of usual soda)
def case75932 : StoryCase := {
  id := "HappyDB-75932"
  domain := "Health & Habit"
  title := "Asking for water instead of usual soda while trying to get healthy"
  targets := ["initial_plan", "actual_action", "later_feeling"]
  dots := [
    dot "actor"         ["writer"] .before "75932/s1",
    dot "has_goal"      ["writer", "health"] .before "75932/s1",
    dot "option"        ["order_water"] .before "75932/s2",
    dot "option"        ["order_soda"] .before "75932/s1",
    dot "instance_of"   ["order_water", "healthy_drink"] .before "75932/s2",
    dot "instance_of"   ["order_soda", "high_sugar_drink"] .before "75932/s1",
    dot "has_property"  ["order_water", "breaks_usual_habit"] .before "75932/s1",
    dot "avoids"        ["order_soda", "order_water"] .before "75932/s1",
    dot "initial_plan"  ["writer", "order_soda"] .before "75932/s1",
    dot "actual_action" ["writer", "order_water"] .decision "75932/s2",
    dot "later_feeling" ["writer", "felt_good"] .after "75932/s3"
  ]
  bridges := [
    hyp "outweighs" ["writer", "health", "habit_inertia"] "bridge/health_over_habit"
  ]
}

-- Case 3: HappyDB 114065 (Work & Logistics — WFH on appliance delivery day, 0 hypotheses!)
def case114065 : StoryCase := {
  id := "HappyDB-114065"
  domain := "Work & Logistics"
  title := "Working from home when washer/dryer delivery is due"
  targets := ["actual_action"]
  dots := [
    dot "actor"         ["writer"] .before "114065/s1",
    dot "has_goal"      ["writer", "receive_delivery"] .before "114065/s1",
    dot "option"        ["work_from_home"] .before "114065/s1",
    dot "option"        ["go_to_office"] .before "114065/s1",
    dot "instance_of"   ["work_from_home", "present_for_delivery"] .before "114065/s1",
    dot "has_property"  ["go_to_office", "daily_commute"] .before "114065/s1",
    dot "avoids"        ["work_from_home", "go_to_office"] .before "114065/s1",
    dot "actual_action" ["writer", "work_from_home"] .decision "114065/s2"
  ]
  bridges := []
}

-- Case 4: HappyDB 110046 (Relationship — Weeknight video call when in-person is blocked, 0 hypotheses!)
def case110046 : StoryCase := {
  id := "HappyDB-110046"
  domain := "Relationship"
  title := "Video chatting on a weeknight when meeting 2 hours away is infeasible"
  targets := ["actual_action", "later_feeling"]
  dots := [
    dot "actor"         ["writer"] .before "110046/s1",
    dot "has_goal"      ["writer", "live_contact"] .before "110046/s1",
    dot "option"        ["meet_in_person"] .before "110046/s1",
    dot "option"        ["video_chat"] .before "110046/s2",
    dot "instance_of"   ["meet_in_person", "in_person_visit"] .before "110046/s1",
    dot "instance_of"   ["video_chat", "live_video_call"] .before "110046/s2",
    dot "blocked"       ["writer", "meet_in_person"] .before "110046/s1",
    dot "feasible"      ["writer", "video_chat"] .before "110046/s2",
    dot "actual_action" ["writer", "video_chat"] .decision "110046/s2",
    dot "later_feeling" ["writer", "felt_valued_settled"] .after "110046/s3"
  ]
  bridges := []
}

-- Case 5: PersuasionForGood 15830 (Charitable Giving — Parent declines unfamiliar charity)
def casePFG15830 : StoryCase := {
  id := "PFG-15830"
  domain := "Charitable Giving"
  title := "Parent declines unfamiliar charity offer before researching it"
  targets := ["actual_action"]
  dots := [
    dot "actor"           ["recipient"] .before "pfg#15833",
    dot "has_goal"        ["recipient", "help_children"] .before "pfg#15837",
    dot "option"          ["donate_now"] .before "pfg#15846",
    dot "option"          ["keep_payment"] .before "pfg#15846",
    dot "instance_of"     ["donate_now", "child_welfare_donation"] .before "pfg#15848",
    dot "requires_before" ["recipient", "donate_now", "verify_org_trust"] .before "pfg#15845",
    dot "unmet"           ["recipient", "verify_org_trust"] .before "pfg#15847",
    dot "avoids"          ["keep_payment", "donate_now"] .before "pfg#15846",
    dot "actual_action"   ["recipient", "keep_payment"] .decision "pfg#15851/record"
  ]
  bridges := [
    hyp "outweighs" ["recipient", "verify_org_trust", "help_children"] "bridge/vetting_over_immediate_gift"
  ]
}

-- Case 6: Scruples Sad7s15 (Family & Rest — Staying home to rest despite host's special effort)
def caseSad7s15 : StoryCase := {
  id := "Scruples-Sad7s15"
  domain := "Family & Rest"
  title := "Keeping planned rest after stressful trip despite host's special effort"
  targets := ["initial_plan", "actual_action"]
  dots := [
    dot "actor"         ["writer"] .before "Sad7s15/s1",
    dot "occasion"      ["family_party"] .before "Sad7s15/s1",
    dot "instance_of"   ["family_party", "host_special_effort"] .before "Sad7s15/s2",
    dot "option"        ["attend_party"] .before "Sad7s15/s1",
    dot "option"        ["stay_home_rest"] .before "Sad7s15/s1",
    dot "fulfills"      ["attend_party", "reciprocity_attendance"] .before "Sad7s15/s2",
    dot "has_property"  ["attend_party", "draining_while_fatigued"] .before "Sad7s15/s1",
    dot "avoids"        ["stay_home_rest", "attend_party"] .before "Sad7s15/s1",
    dot "initial_plan"  ["writer", "stay_home_rest"] .before "Sad7s15/s1",
    dot "actual_action" ["writer", "stay_home_rest"] .decision "Sad7s15/r2"
  ]
  bridges := [
    hyp "outweighs" ["writer", "exhaustion_burden", "reciprocity_attendance"] "bridge/recovery_over_reciprocity"
  ]
}

-- Case 7 (NEW! +0 rules!): HappyDB 78466 (Health & Work — Calling in sick on a workday, 0 hypotheses!)
def case78466 : StoryCase := {
  id := "HappyDB-78466"
  domain := "Health & Work"
  title := "Calling in sick rather than forcing oneself to work while ill"
  targets := ["actual_action"]
  dots := [
    dot "actor"         ["writer"] .before "78466/s1",
    dot "has_goal"      ["writer", "recover_from_illness"] .before "78466/s1",
    dot "option"        ["call_in_sick"] .before "78466/s2",
    dot "option"        ["go_to_work_sick"] .before "78466/s1",
    dot "instance_of"   ["call_in_sick", "rest_while_ill"] .before "78466/s2",
    dot "instance_of"   ["go_to_work_sick", "work_while_ill"] .before "78466/s1",
    dot "has_property"  ["go_to_work_sick", "strains_ill_body"] .before "78466/s1",
    dot "avoids"        ["call_in_sick", "go_to_work_sick"] .before "78466/s2",
    dot "actual_action" ["writer", "call_in_sick"] .decision "78466/s2"
  ]
  bridges := []
}

-- Case 8 (NEW! +0 rules!): HappyDB 80675 (Commute & Wellness — Walking 2 miles to class instead of Metro)
def case80675 : StoryCase := {
  id := "HappyDB-80675"
  domain := "Commute & Wellness"
  title := "Walking two miles to class instead of taking the Metro"
  targets := ["actual_action", "later_feeling"]
  dots := [
    dot "actor"         ["writer"] .before "80675/s1",
    dot "has_goal"      ["writer", "mental_refreshment"] .before "80675/s1",
    dot "option"        ["walk_to_class"] .before "80675/s2",
    dot "option"        ["take_metro"] .before "80675/s1",
    dot "instance_of"   ["walk_to_class", "outdoor_walk"] .before "80675/s2",
    dot "has_property"  ["walk_to_class", "long_walk_2mi"] .before "80675/s1",
    dot "avoids"        ["take_metro", "walk_to_class"] .before "80675/s1",
    dot "actual_action" ["writer", "walk_to_class"] .decision "80675/s2",
    dot "later_feeling" ["writer", "cleared_mind"] .after "80675/s3"
  ]
  bridges := [
    hyp "outweighs" ["writer", "mental_refreshment", "physical_effort"] "bridge/refreshment_over_effort"
  ]
}

def allCases : List StoryCase :=
  [case78836, case75932, case114065, case110046, casePFG15830, caseSad7s15, case78466, case80675]

/-! ## 3. Machine-Checked Compression, Purity & Cross-Domain Invariants -/

-- 1. Constant O(1) rule count: exactly 18 universal rules for 1, 6, or 8 cases
#guard universalRules.length == 18

-- 2. Zero domain nouns inside `universalRules` (rules are strictly domain-free)
def forbiddenDomainWords : List String :=
  ["Easter", "Thanksgiving", "soda", "water", "charity", "party",
   "commute", "video", "sick", "walk", "delivery", "no_regrets"]

def ruleMentionsWord (r : Rule) (w : String) : Bool :=
  (r.premises ++ r.conclusions).any fun a =>
    a.pred == w || a.args.contains w

#guard universalRules.all fun r => !forbiddenDomainWords.any (ruleMentionsWord r)

-- 3. Zero silent hypotheses on all 8 cases when no bridges are supplied
#guard allCases.all fun c =>
  (nodesByKind (deriveUniversal sharedWorldKB c.dots) .hypothesis).isEmpty

-- 4. Post-outcome isolation across all 8 cases: removing `.after` dots leaves all `.before` nodes identical
def beforeMaterialized (g : Graph) : List Atom :=
  ((materializedDots g).filter (·.phase == .before)).map (·.atom)

#guard allCases.all fun c =>
  beforeMaterialized (deriveUniversal sharedWorldKB c.dots) ==
  beforeMaterialized (deriveUniversal sharedWorldKB (c.dots.filter (·.phase != .after)))

-- 5. Decision-blindness across all 8 cases: removing `.decision` & `.after` dots leaves `.before` identical
#guard allCases.all fun c =>
  beforeMaterialized (deriveUniversal sharedWorldKB c.dots) ==
  beforeMaterialized (deriveUniversal sharedWorldKB (c.dots.filter (·.phase == .before)))

-- 6. Zero-hypothesis closure on all 3 unopposed / blocked-substitute stories (114065, 110046, 78466)
#guard (auditCoverage (deriveUniversal sharedWorldKB case114065.dots) case114065.targets).unconnected.isEmpty
#guard (auditCoverage (deriveUniversal sharedWorldKB case110046.dots) case110046.targets).unconnected.isEmpty
#guard (auditCoverage (deriveUniversal sharedWorldKB case78466.dots) case78466.targets).unconnected.isEmpty

-- 7. Honest open gap on all 5 tension stories until explicit bridges are supplied
#guard [case78836, case75932, casePFG15830, caseSad7s15, case80675].all fun c =>
  (auditCoverage (deriveUniversal sharedWorldKB c.dots) c.targets).unconnected.contains "actual_action"

-- 8. 100% story target closure across ALL 8 cases with explicit bridges
#guard allCases.all fun c =>
  (auditCoverage (deriveUniversal sharedWorldKB (c.dots ++ c.bridges)) c.targets).unconnected.isEmpty

/-! ## 4. Print Compression & Cross-Domain Reuse Matrix -/

#eval IO.println s!"=== Universal O(1) NarrativeGraph Matrix ({allCases.length} Real Cases, 6 Domains, {universalRules.length} Fixed Rules) ==="
#eval allCases.forM fun (c : StoryCase) => do
  let g0 := deriveUniversal sharedWorldKB c.dots
  let g1 := deriveUniversal sharedWorldKB (c.dots ++ c.bridges)
  let r0 := auditCoverage g0 c.targets
  let r1 := auditCoverage g1 c.targets
  IO.println s!"  {c.id} ({c.domain})"
  IO.println s!"    0-hyp:   visible={r0.visibleCount}  materialized={r0.invisibleCount}  connected={r0.connected}  open={r0.unconnected}"
  IO.println s!"    +bridge: hyps={r1.hypothesisCount}  materialized={r1.invisibleCount}  connected={r1.connected}  open={r1.unconnected}"

#eval IO.println "\n=== Universal Rule Reuse Across All 8 Cases ==="
#eval universalRules.forM fun r => do
  let fired := allCases.filterMap fun (c : StoryCase) =>
    let g := deriveUniversal sharedWorldKB (c.dots ++ c.bridges)
    if g.steps.any (·.ruleId == r.id) then some c.id else none
  IO.println s!"  {r.id} ({fired.length}/8 cases): {fired}"

#print axioms DecisionDSL.NarrativeGraph.after_excluded_from_before
#print axioms DecisionDSL.NarrativeGraph.decision_excluded_from_before
#print axioms DecisionDSL.NarrativeGraph.derive_preserves_seed
#print axioms DecisionDSL.NarrativeGraph.no_silent_hypothesis

end NarrativeGraphV1
