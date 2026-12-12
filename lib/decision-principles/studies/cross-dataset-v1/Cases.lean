import DecisionPrinciples.V1

open DecisionDSL DecisionDSL.Basic DecisionDSL.MeansEnd

namespace CrossDataset
open DecisionDSL.Reconstruction

-- HappyDB 29865. These checks isolate the historical inspection hypothesis;
-- CoffeeMood.lean treats browsing as a possible pleasure after a bad day.
def routes := ["inside", "drive-through"]
def counterOnly : List (String × Bool) := [("inside", true), ("drive-through", false)]
def bothDisplays : List (String × Bool) := [("inside", true), ("drive-through", true)]
def insideConfirmed : List (String × Bool) := [("inside", true)]

#guard chooseByRequirement routes (fun key => counterOnly.lookup key) == some "inside"
#guard chooseByRequirement routes (fun key => bothDisplays.lookup key) == none
#guard chooseByRequirement routes (fun key => insideConfirmed.lookup key) == none

-- Inspecting the display still permits both order formats. Look up the same
-- evidence by route; the subsequent takeaway order is absent from these inputs.
def orders := [("drive-through", "takeaway"), ("inside", "takeaway"), ("inside", "eat in")]
#guard compatibleOptions orders [fun o => counterOnly.lookup o.1] ==
  [("inside", "takeaway"), ("inside", "eat in")]
#guard compatibleOptions orders [fun o => insideConfirmed.lookup o.1] == orders

-- HappyDB 32367. The writer wanted time together. Whether screen activities
-- afforded comparable conversation with her husband is a modeling premise.
def conversation : Feature := .opportunity .conversation (some "husband")
def snuggle : Plan String := ⟨"snuggle", [], [conversation]⟩
def tv : Plan String := ⟨"TV", [], [.opportunity .watchingFilm (some "husband")]⟩
def xbox : Plan String := ⟨"Xbox", [], []⟩
#guard pursue [] [.connectWith "husband"] [snuggle, tv, xbox] == ["snuggle"]
#guard pursue [] [.connectWith "husband"]
  [snuggle, {tv with features := conversation :: tv.features}, {xbox with features := [conversation]}] ==
  ["snuggle", "TV", "Xbox"]

def eveningReadings := reconstruct [] [snuggle, tv, xbox]
  [(.connectWith "husband", [⟨"The writer asked to spend quality time with her husband.",
    .reportedReason, "HappyDB 32367"⟩])] "snuggle"
#guard eveningReadings.any (fun r => r.goal == .connectWith "husband" && r.fit == .singlesOut)
#guard eveningReadings.any (fun r => r.goal == .experience .absorption && r.fit == .conflicts)

-- HappyDB 33484: the daughter's choice of helper is recorded, her criterion is unknown.
#guard chooseByRequirement ["narrator", "other parent"] (fun _ => none) == none

-- Amazon charger review. First filter by fit. Capacity and slimness are competing
-- ordered preferences among the remaining options. The reviewer supplied no weights.
structure Charger where
  name : String
  fits : Bool
  higherCapacity : Bool
  slimmer : Bool
def replacement : Charger := ⟨"replace", true, true, false⟩
def old : Charger := ⟨"keep", true, false, true⟩
#guard (prioritizeAspects (feasiblePlans Charger.fits [replacement, old])
  [Charger.higherCapacity, Charger.slimmer]).map Charger.name == ["replace"]
#guard (prioritizeAspects (feasiblePlans Charger.fits [replacement, old])
  [Charger.slimmer, Charger.higherCapacity]).map Charger.name == ["keep"]
#guard (prioritizeAspects (feasiblePlans Charger.fits [{replacement with fits := false}, old])
  [Charger.higherCapacity, Charger.slimmer]).map Charger.name == ["keep"]

-- Amazon stand review. The buying purpose is known; existing hands-free
-- support is an explicit assumption, then unknown in the second run.
def setups := ["stand and keyboard", "current setup"]
def supportEvidence := [("stand and keyboard", true), ("current setup", false)]
#guard chooseByRequirement setups (fun key => supportEvidence.lookup key) == some "stand and keyboard"
#guard chooseByRequirement setups (fun key => ([("stand and keyboard", true)] : List _).lookup key) == none
-- Carry selectively versus always: paired dimensions are usefulness and lightness.
#guard dominates [(0,0),(1,0)]
#guard !dominates [(0,1),(1,0)]

-- AfD 400000002/004: each voter supplied a different scope and assessment.
def scopeEvidence := [("local", true), ("international", false)]
#guard chooseOnCondition "keep" "delete" (scopeEvidence.lookup "local") == some "keep"
#guard chooseOnCondition "keep" "delete" (scopeEvidence.lookup "international") == some "delete"
#guard chooseOnCondition "keep" "delete" (([("local", true)] : List _).lookup "international") == none

-- AfD 400000056 and 400000085. Column 1 indicates removal, column 2 the
-- expedited procedure. In the second case the voter invoked CSD G1.
def procedures := [("retain", false, false), ("ordinary deletion", true, false),
                   ("speedy deletion", true, true)]
#guard (compatibleOptions procedures [fun p => some p.2.1]).map Prod.fst ==
  ["ordinary deletion", "speedy deletion"]
#guard (compatibleOptions procedures [fun p => some p.2.1, fun p => some p.2.2]).map Prod.fst ==
  ["speedy deletion"]

-- Reverse checks use the decision only after each rule has evaluated the inputs.
#guard assess ["narrator", "other parent"] "narrator"
  (chooseByRequirement ["narrator", "other parent"] (fun _ => none)).toList == .leavesOpen
#guard assess ["replace", "keep"] "replace" ((prioritizeAspects
  (feasiblePlans Charger.fits [replacement, old]) [Charger.higherCapacity]).map Charger.name) == .singlesOut
#guard assess ["replace", "keep"] "replace" ((prioritizeAspects
  (feasiblePlans Charger.fits [replacement, old]) [Charger.slimmer]).map Charger.name) == .conflicts
#guard assess setups "stand and keyboard" (chooseByRequirement setups
  (fun k => ([("stand and keyboard", true)] : List _).lookup k)).toList == .leavesOpen
#guard assess ["keep", "delete"] "keep" (chooseOnCondition "keep" "delete"
  (scopeEvidence.lookup "local")).toList == .singlesOut
#guard assess ["keep", "delete"] "delete" (chooseOnCondition "keep" "delete"
  (scopeEvidence.lookup "international")).toList == .singlesOut
#guard assess (procedures.map Prod.fst) "speedy deletion" ((compatibleOptions procedures
  [fun p => some p.2.1]).map Prod.fst) == .narrows
#guard assess (procedures.map Prod.fst) "speedy deletion" ((compatibleOptions procedures
  [fun p => some p.2.1, fun p => some p.2.2]).map Prod.fst) == .singlesOut
-- The stand's weight can explain selective carrying if it had no benefit on
-- marginal outings. If it was useful on those outings, there is a trade-off.
def carryPlans := ["selective", "always"]
def weightOnly : List (Rat × Rat) := [(0,0),(1,0)]  -- (selective, always), useful support then lightness
#guard assess carryPlans "selective" (strictChoice "selective" "always"
  (takeTheBest [(dominates weightOnly, dominates (weightOnly.map Prod.swap))])).toList == .singlesOut
def weightAndUse : List (Rat × Rat) := [(0,1),(1,0)]
#guard assess carryPlans "selective" (strictChoice "selective" "always"
  (takeTheBest [(dominates weightAndUse, dominates (weightAndUse.map Prod.swap))])).toList == .leavesOpen

end CrossDataset
