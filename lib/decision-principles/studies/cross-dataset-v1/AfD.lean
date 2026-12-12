import DecisionPrinciples.V1

namespace CrossDataset.AfD
open DecisionDSL

/-- Analyst coding of a voter's stated grounds. A remark about the subject being
covered elsewhere is insufficient to select among deletion, merging and redirecting. -/
inductive Grounds where
  | promotionOnly | workDocumented | noStandaloneNeed | noNotabilityClaim
  | trivialSubject | nonsense | speculation | originalResearch | insufficient
  deriving Repr, DecidableEq

/-- Original analyst hypothesis about how a cited ground bears on eligibility.
Omitted assessments carry no direction. All decisions use the shared binary rule. -/
def groundsEvidence : List (Grounds × Bool) := [
  (.workDocumented, true), (.promotionOnly, false), (.noNotabilityClaim, false),
  (.trivialSubject, false), (.nonsense, false), (.speculation, false), (.originalResearch, false)]

/-- First two voting comments per selected discussion (one in discussion 10).
Codes were fixed from masked rationales before opening the recorded labels. -/
def assessments : List (String × Grounds) := [
  ("400000017", .promotionOnly), ("400000018", .insufficient),
  ("400000023", .workDocumented), ("400000024", .insufficient),
  ("400000033", .insufficient), ("400000034", .insufficient),
  ("400000039", .noStandaloneNeed), ("400000040", .insufficient),
  ("400000046", .insufficient), ("400000047", .insufficient),
  ("400000051", .insufficient), ("400000052", .insufficient),
  ("400000056", .noNotabilityClaim), ("400000057", .insufficient),
  ("400000074", .trivialSubject), ("400000075", .trivialSubject),
  ("400000085", .nonsense), ("400000086", .speculation),
  ("400000087", .originalResearch)]

#guard chooseOnCondition "keep" "delete" (groundsEvidence.lookup .workDocumented) == some "keep"
#guard chooseOnCondition "keep" "delete" (groundsEvidence.lookup .promotionOnly) == some "delete"
#guard chooseOnCondition "keep" "delete" (groundsEvidence.lookup .noStandaloneNeed) == none

end CrossDataset.AfD

open DecisionDSL CrossDataset.AfD in
def main : IO Unit := do
  for (key, grounds) in assessments do
    let guess := chooseOnCondition "keep" "delete" (groundsEvidence.lookup grounds)
    IO.println (key ++ "\t" ++ guess.getD "open")
