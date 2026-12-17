import DecisionPrinciples.V1

/-!
# PersuasionForGood Conversation 971 (`20180831-224726_732_live`)

Executable decision program expressing PersuasionForGood conversation `971`
(development split, previously unreviewed `screened-out` cohort) purely as data
over reusable `DecisionPrinciples.V1` rules.

## Evidence boundaries (source: `persuasionforgood_corpus/utterances.jsonl`)
- **Pre-disclosure window (`971..979`)**: before any recipient disclosure.
  - `974` (R): high electric bill straining budget (`limitedFunds` / `scarcity`).
  - `976` (R): single mother supporting 3 children alone, finishing last 2 college
    classes, does not donate now, hopes to donate once able (`limitedFunds` /
    `scarcity` / `spareRequired`).
  - `978` (R): mother diagnosed with breast cancer; yard sale for hospital bills
    (`limitedFunds` / `scarcity`).
  - `979` (P): first donation prompt ("donate any portion of your [payment]").
- **First disclosure (`980`)**:
  - `980` (R): calls Save the Children wonderful, explains she is up late doing
    the survey to afford a cake and a few cheap presents for her 3-year-old
    daughter's birthday today, and will look into donating when she can afford to
    (`earningsGoal`, `otherUse`, `spareRequired`).
- **Later turns (`981..991`)** (kept outside pre-choice evidence):
  - `981` (P): asks for 5 cents from the survey payment; `982` (R): declines,
    citing limited survey payout; `988` (R): notes starving children; `991` (P):
    states the $2.00 payment and repeats the 5-cent ask.
- **Separately recorded decision**: `donation_ee = 0.0` (keep all = `"K"`).
-/

namespace Persuasion971

open DecisionDSL
open DecisionDSL.Reconstruction
open DecisionDSL.Reconstruction.Explanation
open DecisionDSL.Reconstruction.Motives

/-! ## 1. Base menu & pre-disclosure Evidence/Motives (`971..979`) -/

/-- Standard binary PersuasionForGood menu. Option routes are modeling assumptions. -/
def baseMenu : List (OptionModel String) := [
  ⟨"G", some [.assistance], true⟩,
  ⟨"K", some [.reserve], true⟩
]

def baseKeys : List String := baseMenu.map (·.action)

/-- Pre-disclosure evidence (`971..979`): no recipient cue about Save the Children's
beneficiaries yet; independent financial strain signal from turns 974, 976, 978. -/
def preEvidence : Evidence :=
  ⟨"971", "", [], []⟩

def preClue : Clue :=
  ⟨"971", "persuasionforgood_corpus/utterances.jsonl#974,976,978", .additional, .limitedFunds⟩

def noPressure : Pressure String :=
  ⟨"", fun _ => none⟩

/-- Forward prediction before consulting `donation_ee`. -/
def forwardMotives : List (Motive × Comparison String) :=
  Motives.replay baseMenu preEvidence preClue noPressure

def forwardKept : List String :=
  match forwardMotives with
  | [(_, cmp)] => cmp.motiveOnly
  | _ => []

-- Forward checks (independent of observed answer)
#guard preClue.candidates == [.financialResilience]
#guard forwardKept == ["K"]

-- Separate scoring against recorded `donation_ee = 0.0` ("K") vs flipped ("G")
#guard assess baseKeys "K" forwardKept == .singlesOut
#guard assess baseKeys "G" forwardKept == .conflicts

-- Control A: missing evidence removes the signal -> forward set stays empty/open
def missingClue : Clue :=
  ⟨"971", "", .assumed, .limitedFunds⟩
#guard Motives.replay baseMenu preEvidence missingClue noPressure == []
#guard (Explanation.explain baseMenu preEvidence "K").all (·.grade == .unknown)

-- Control B: rival option control (if a small gift also preserved reserve, distinction vanishes)
def rivalMenu : List (OptionModel String) := [
  ⟨"G", some [.assistance, .reserve], true⟩,
  ⟨"K", some [.reserve], true⟩
]
#guard (Motives.replay rivalMenu preEvidence preClue noPressure).map (fun x => x.2.motiveOnly) == [["G", "K"]]

-- Control C: menu-order invariance (swapping menu order preserves the predicted set)
def swappedMenu : List (OptionModel String) := baseMenu.reverse
#guard (Motives.replay swappedMenu preEvidence preClue noPressure).map (fun x => x.2.motiveOnly) == [["K"]]

/-! ## 2. Rival-explanation Abduction (`971..979` vs `971..980` disclosure) -/

/-- Same assumed PersuasionForGood abduction menu used across the 285-case study. -/
def abductionMenu : List Abduction.Alternative := [
  ⟨"G", [.assistance, .participate]⟩,
  ⟨"K", [.reserve, .preserveOption, .screenClaims, .lowerExposure, .wait, .meetStandard]⟩
]

def earlierSituation : Abduction.Situation :=
  ⟨abductionMenu, [.scarcity]⟩

/-- Adding turn 980 disclosure: working late for children (`earningsGoal`) and
daughter's 3rd birthday cake & presents (`otherUse`). -/
def disclosureSituation : Abduction.Situation :=
  ⟨abductionMenu, [.scarcity, .earningsGoal, .otherUse]⟩

def earlierChains : List Abduction.Chain := Abduction.generate earlierSituation
def disclosureChains : List Abduction.Chain := Abduction.generate disclosureSituation

#guard Abduction.directions earlierChains == ["K"]
#guard Abduction.directions disclosureChains == ["K"]
#guard (disclosureChains.filter fun c => !c.anchors.isEmpty).map (·.principle)
    == ["protectReserve", "opportunityCost"]

-- Separate audit: recorded "K" vs flipped "G"
#guard Abduction.audit ["G", "K"] disclosureChains "K" == "alignedOnly"
#guard Abduction.audit ["G", "K"] disclosureChains "G" == "rivalOnly"

-- Control D: empty facts yield no distinguishing direction
#guard Abduction.directions (Abduction.generate ⟨abductionMenu, []⟩) == []

-- Control E: counterfactual empathy (`Fact.need` also active) yields a genuine conflict
-- between `help` ("G") and `protectReserve`/`opportunityCost` ("K")
def conflictSituation : Abduction.Situation :=
  ⟨abductionMenu, [.scarcity, .earningsGoal, .otherUse, .need]⟩
def conflictChains : List Abduction.Chain := Abduction.generate conflictSituation
#guard Abduction.directions conflictChains == ["K", "G"]
#guard Abduction.audit ["G", "K"] conflictChains "K" == "bothSides"

-- Priority resolution of that counterfactual conflict using turn 980's explicit comparison
-- ("Save the children sounds wonderful... Yet right now I am up late doing this because
-- I am in need for my children. My daughters birthday is today...")
def conflictReasons : List Priority.Reason := [
  ⟨"help", "G"⟩,
  ⟨"protectReserve", "K"⟩,
  ⟨"opportunityCost", "K"⟩
]

def actorPriorityClaims : List Priority.Claim := [
  ⟨.actorComparison, "opportunityCost", "help"⟩,
  ⟨.actorComparison, "protectReserve", "help"⟩
]

def priorityEdges : List Priority.Edge :=
  (actorPriorityClaims.filter (Priority.admissible conflictReasons)).map fun c => (c.first, c.second)

#guard (Priority.resolve ["G", "K"] conflictReasons []).state == "conflict"
#guard (Priority.resolve ["G", "K"] conflictReasons priorityEdges).kept == ["K"]
#guard (Priority.resolve ["G", "K"] conflictReasons priorityEdges).state == "single"
-- Later/other-speaker claims are inadmissible
#guard !(Priority.admissible conflictReasons ⟨.later, "protectReserve", "help"⟩)
#guard !(Priority.admissible conflictReasons ⟨.otherSpeaker, "help", "protectReserve"⟩)

/-! ## 3. Quantitative Sufficiency test on the 5-cent ask (`981`, `991`) -/

/-- Task payment is 200 cents ($2.00, turn 991). Compare keeping all (0c),
giving the requested 5 cents (turn 981), or giving the entire payment (200c). -/
def paymentPlans : List (Sufficiency.Plan String) := [
  ⟨"K", 0, false⟩,
  ⟨"G5", 5, true⟩,
  ⟨"G200", 200, true⟩
]

/-- Unknown exact birthday expense threshold (`minimum = none`): knowing scarcity alone
cannot eliminate `G5` unless the required floor exceeds 195 cents. -/
def unknownFloorTest : Sufficiency.Test :=
  ⟨200, none, some true, true, true⟩

/-- Full-payout reserve (`minimum = some 200`, matching turn 982 "only receiving so much"):
any positive gift breaches the 200-cent floor (`positiveCostCannotPreserveAll`). -/
def fullPayoutTest : Sufficiency.Test :=
  ⟨200, some 200, some true, true, true⟩

#guard Sufficiency.thresholds paymentPlans unknownFloorTest == [0, 196, 1]
#guard Sufficiency.survivors paymentPlans unknownFloorTest == ["K", "G5", "G200"]
#guard Sufficiency.enough 200 200 5 == false
#guard Sufficiency.choose paymentPlans fullPayoutTest 200 true true == ["K"]
-- If helping outranked the reserve (`reserveFirst = false`), `G5` and `G200` would win instead
#guard Sufficiency.choose paymentPlans fullPayoutTest 200 true false == ["G5", "G200"]

/-! ## 4. Standards check (`spareRequired`, turns `976` & `980`) -/

def standardPlans : List Standards.Plan := [
  ⟨"G", some true⟩,
  ⟨"K", some false⟩
]

/-- "hopefully one day soon I will be able to donate" (976) and
"I will look into donating when I can afford to" (980). -/
def spareEvidence : Standards.Evidence :=
  ⟨[.spareRequired], none, none⟩

def spareTests : List Standards.Test :=
  Standards.tests standardPlans spareEvidence

-- Having spare resources only permits action; it cannot by itself single out G or K.
#guard Standards.directions spareTests == []
#guard spareTests.map (fun t => (t.rule, t.status, t.kept))
    == [("priorCommitment", .incomplete, ["G", "K"])]

/-! ## 5. Executable summary -/

def summary : Lean.Json :=
  Lean.Json.mkObj [
    ("source", Lean.toJson "971"),
    ("dialogueId", Lean.toJson "20180831-224726_732_live"),
    ("observedDecision", Lean.toJson "K"),
    ("recordedDonationUsd", Lean.toJson (0 : Nat)),
    ("preDisclosureKept", Lean.toJson forwardKept),
    ("abductionEarlierDirections", Lean.toJson (Abduction.directions earlierChains)),
    ("abductionDisclosureDirections", Lean.toJson (Abduction.directions disclosureChains)),
    ("abductionDisclosureAnchored", Lean.toJson ((disclosureChains.filter fun c => !c.anchors.isEmpty).map (·.principle))),
    ("counterfactualConflictDirections", Lean.toJson (Abduction.directions conflictChains)),
    ("priorityResolved", Lean.toJson (Priority.resolve ["G", "K"] conflictReasons priorityEdges)),
    ("sufficiencyUnknownFloorSurvivors", Lean.toJson (Sufficiency.survivors paymentPlans unknownFloorTest)),
    ("sufficiencyFullPayoutReserveFirst", Lean.toJson (Sufficiency.choose paymentPlans fullPayoutTest 200 true true)),
    ("standardsSpareRequiredDirections", Lean.toJson (Standards.directions spareTests))
  ]

#eval IO.println summary.pretty

end Persuasion971
