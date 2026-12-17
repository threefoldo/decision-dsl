import DecisionPrinciples.V2.ProgramAudit

open DecisionDSL DecisionDSL.V2.Program
namespace ProgramCheck

#print axioms Process.progress_needs_contrast
#print axioms Process.strict_gap_stays_open
#print axioms Process.excludes_blocked
#print axioms prerequisite_requires_relation
#print axioms prospect_needs_both
#print axioms joint_step_needs_all
#print axioms default_yields_to_evidence
#print axioms fixed_policy_ignores_record
#print axioms accepted_replays
#print axioms fit_replays
#print axioms accepted_no_cycles

def xy : Process.Comparison :=
  ⟨[("left",some true),("right",some true)],false,[],[],[],[⟨"x","left"⟩,⟨"y","right"⟩]⟩

theorem absent_middle_preserves_order :
    (Process.execute xy [("x","z"),("z","y")]).kept = ["left"] := by decide +kernel

theorem no_guess :
    Process.progress true true (some false) ["A","B"] [("A",some true), ("B",none)] = none :=
  by decide +kernel

theorem no_rank_for_no_reason :
    Process.localOrders {xy with votes := []} "left" = [] := by decide +kernel

theorem neither_option_wins :
    (Process.execute xy []).kept = ["left","right"] := by decide +kernel

#print axioms absent_middle_preserves_order
#print axioms no_guess
#print axioms no_rank_for_no_reason
#print axioms neither_option_wins

/-- An independent finite reference, restricted to three distinct
    directional reasons. Look up the first available reason in a strict
    total order. No calls to the priority resolver in this definition. -/
def orders : List (List String) :=
  [["x","y","z"],["x","z","y"],["y","x","z"],["y","z","x"],["z","x","y"],["z","y","x"]]

structure Choice where
  votes : List Priority.Reason
  target : String

def matchesFirst (c : Choice) (order : List String) : Bool :=
  let leading := order.findSome? fun name =>
    c.votes.find? fun v => v.name == name
  leading.any (·.supports == c.target)

def choices : List Choice := Id.run do
  let mut rows := []
  for x in ["","left","right"] do
    for y in ["","left","right"] do
      for z in ["","left","right"] do
        let votes := [Priority.Reason.mk "x" x,⟨"y",y⟩,⟨"z",z⟩].filter (·.supports != "")
        for key in ["left","right"] do
          rows := Choice.mk votes key :: rows
  return rows

def asTrial (c : Choice) : Trial :=
  let comparison := {xy with votes := c.votes}
  let v : View := ⟨"example","person","scope",comparison,[],[],[],[],[]⟩
  let plain := decideWith v []
  ⟨v, some c.target, plain, grade plain (some c.target), Process.localOrders comparison c.target⟩

def agreement (a b : Choice) : Bool := Id.run do
  let ts := [asTrial a,asTrial b]
  let .ok frontier := ts.foldlM expand {} | return false
  let ps := frontier.orders.map (Policy.mk "person" "scope")
  let found := !(accepted ts ps).isEmpty
  let reference := orders.any fun order => matchesFirst a order && matchesFirst b order
  return found == reference

def overflowRejected : Bool :=
  let t := asTrial ⟨[⟨"x","left"⟩],"left"⟩
  match expand {orders := List.replicate 4097 []} t with
  | .error message => message.contains "4096"
  | .ok _ => false

#guard overflowRejected
#guard choices.length == 54
-- 54 × 54 ordered pairs including missing reasons, identical decisions
-- and reversed decisions. This finite run is not a completeness theorem.
#guard choices.all fun a => choices.all fun b => agreement a b

end ProgramCheck
