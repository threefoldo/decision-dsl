import DecisionPrinciples.V2.NarrativeGraph

/- Regression proofs for the four scale-review failures. No new rules and no
   external solver. The kernel evaluates the actual API on these small inputs. -/
open DecisionDSL.V2.NarrativeGraph
namespace ReviewV2
set_option maxRecDepth 12000
set_option maxHeartbeats 4000000

def fact (pred : String) (args : List String) : Node :=
  ⟨⟨pred,args⟩,.storyFact,.before,"control",0⟩
def recAct (p act : String) : Node :=
  { fact "actual_action" [p,act] with phase := .decision }
def k (pred : String) (args : List String) : Node :=
  { fact pred args with kind := .worldKnowledge }

def goalKB := [k "promotes" ["healthy_habit","health_wellbeing"]]
def oneMenu := [fact "option" ["walk"], fact "option" ["rest"],
  fact "instance_of" ["walk","healthy_habit"]]
def people := [fact "actor" ["Ada"],fact "actor" ["Bo"],
  fact "has_goal" ["Ada","health_wellbeing"]]
def data (ds : List Node) : StoryPayload :=
  { id := "control", dots := ds, targets := ["actual_action"] }
def first (kb : List Node) (s : StoryPayload) : Option Interpretation :=
  match runInterpret ⟨kb,s,false⟩ with
  | .ok ir => ir.interpretations.head?
  | .error _ => none

def crossActor : Bool := Id.run do
  let some i := first goalKB (data (oneMenu ++ people ++ [recAct "Bo" "walk"])) | return false
  let pros := (i.materialized.filter fun n => n.atom.pred == "pro_reason").map Node.atom
  return i.tier == .unresolved && i.coverage.unconnected == ["actual_action"] &&
    i.assumptions.isEmpty && pros == [⟨"pro_reason",["Ada","walk","health_wellbeing"]⟩]

/-- Ada alone has a reason. Bo receives no credit. -/
theorem scopedReason : crossActor = true := by decide +kernel

def mixedKB := [k "promotes" ["exercise","health"], k "harms" ["pollution_exposure","health"]]
def commute := data [
  fact "actor" ["Ada"],fact "option" ["bike"],fact "option" ["train"],
  fact "has_goal" ["Ada","health"],fact "instance_of" ["bike","exercise"],
  fact "instance_of" ["bike","pollution_exposure"],recAct "Ada" "bike"]
def sameReason : Bool := Id.run do
  let some i := first mixedKB commute | return false
  return kbWellFormed mixedKB && i.tier == .conflict && i.assumptions.isEmpty &&
    !i.coverage.complete && i.coverage.hasTension && i.coverage.connected.isEmpty

theorem mixedEffectsStayOpen : sameReason = true := by decide +kernel

def reorder : Bool := Id.run do
  let shared := oneMenu ++ people ++ [fact "blocked" ["Bo","walk"]]
  let actions := [recAct "Ada" "walk",recAct "Bo" "walk"]
  return (first goalKB (data (shared ++ actions))).isNone &&
    (first goalKB (data (shared ++ actions.reverse))).isNone

theorem rejectUnscopedActions : reorder = true := by decide +kernel

def reversalKB := goalKB ++ [k "promotes" ["task_execution","task_completion"],
  k "promotes" ["valued_activity","personal_fulfillment"]]
def reversal : StoryPayload :=
  { id := "control", targets := ["initial_plan","changed_mind","actual_action"],
    dots := [fact "actor" ["Ada"],fact "option" ["walk"],fact "option" ["finish_task"],
      fact "instance_of" ["walk","healthy_habit"],fact "instance_of" ["finish_task","task_execution"],
      fact "has_goal" ["Ada","health_wellbeing"],fact "has_goal" ["Ada","task_completion"],
      fact "initial_plan" ["Ada","finish_task"],
      { fact "changed_mind" ["Ada","finish_task","walk"] with phase := .decision },
      recAct "Ada" "walk"] }

def shorter : Bool := Id.run do
  let some i := first reversalKB reversal | return false
  let h := { fact "salience_shift" ["Ada","health_wellbeing"] with kind := .hypothesis }
  let .ok j := runEval ⟨reversalKB,{ reversal with bridges := [h] },true⟩ | return false
  return i.tier == .precedence && i.coverage.complete &&
    i.assumptions.map Node.atom == [h.atom] && j.coverage.complete && j.coverage.hypothesisCount == 1

theorem reuseStatedGoal : shorter = true := by decide +kernel

def strictOrder := [mkHyp "outweighs" ["Ada","x","y"] "test",
                    mkHyp "outweighs" ["Ada","y","z"] "test"]
#guard prioritiesConsistent strictOrder
#guard !prioritiesConsistent (strictOrder ++ [mkHyp "outweighs" ["Ada","z","x"] "test"])
#guard prioritiesConsistent (strictOrder ++ [mkHyp "outweighs" ["Bo","z","x"] "test"])
#guard !prioritiesConsistent [mkHyp "outweighs" ["Ada","x","x"] "test"]

private def forged (c : Atom) : Rule :=
  { id := "forged", layer := .derived,
    premises := [⟨"tension",["?p","?a","?x","?y"]⟩], conclusions := [c] }
#guard !ruleWellFormed (forged ⟨"actual_action", ["?p","?a"]⟩)
#guard !ruleWellFormed (forged ⟨"outweighs", ["?p","?x","?y"]⟩)

#print axioms scopedReason
#print axioms mixedEffectsStayOpen
#print axioms rejectUnscopedActions
#print axioms reuseStatedGoal
#print axioms no_self_priority
#print axioms credited_requires_evidence
#print axioms complete_account_credits_every_event
#print axioms credited_event_of_connected_tag
#print axioms unopposed_root_is_scoped
#print axioms generic_never_credited
#print axioms interpret_priorities_consistent
#print axioms interpretation_no_priority_cycles
#print axioms interpret_bridges_replayable
#print axioms validate_replay
#print axioms interpretation_replays_exactly
#print axioms interpret_assumptions_are_hypotheses
end ReviewV2
