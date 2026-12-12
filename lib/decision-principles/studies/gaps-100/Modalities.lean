import DecisionPrinciples.V1

open DecisionDSL.Reconstruction DecisionDSL.Reconstruction.Gaps
open DecisionDSL.Reconstruction.Explanation

/-- Candidate overlay. Distinguish sharing a place from exchanging messages.
Presence may matter, but a relationship alone never supplies that preference. -/
inductive Interaction where
  | together | remote | absent | unknown
  deriving DecidableEq

def sharedPlace : Interaction → Option Bool
  | .together => some true
  | .remote | .absent => some false
  | .unknown => none

def presenceProbe {α} (modes : List (α × Interaction)) : Probe α :=
  ⟨"presence",modes.map (fun (a,m) => (a,sharedPlace m))⟩

def compareContact (modes : List Interaction) (unavailable : List Nat := []) :
    List (Search Nat) :=
  let tagged := modes.zipIdx.map fun (m,i) => (i,m)
  let menu : List (OptionModel Nat) := tagged.map fun (i,m) =>
    ⟨i,some (if m == .absent then [] else [.contact]),!unavailable.contains i⟩
  discover menu ⟨"conditional","contact is valued",[],[.connection]⟩ [presenceProbe tagged]

-- Menu fixtures, indexed in source order. Roles refer to the same other
-- person throughout. The last two contacts are extra cases, outside the 100.
-- 78836, 71958, 74323: proposed remote contact competes with a visit.
#guard (compareContact [.together,.absent,.remote]).all fun s =>
  s.before == [0,2] && s.tests.contains ⟨.proposed "presence",[0],[2]⟩
-- 78633 and 72988: alternative physical venues also enable presence.
#guard (compareContact [.together,.absent,.together]).all fun s =>
  s.tests.contains ⟨.proposed "presence",[0,2],[0,2]⟩
-- 74380: a remote contribution supplies no direct contact under this coding.
#guard (compareContact [.together,.together,.absent]).all fun s =>
  s.tests.contains ⟨.proposed "presence",[0,1],[0,1]⟩
-- 72276: a birthday dinner and shared show both afford physical contact.
#guard (compareContact [.together,.together]).all fun s =>
  s.tests.contains ⟨.proposed "presence",[0,1],[0,1]⟩
-- 45651: previous online contact. Continuing online is a proposed alternative.
#guard (compareContact [.together,.remote]).all fun s =>
  s.tests.contains ⟨.proposed "presence",[0],[1]⟩
-- 110046: physical contact was explicitly unavailable. No tie-break needed.
#guard (compareContact [.remote,.together] [1]).all fun s =>
  s.state == .forced && s.before == [0] && s.tests.isEmpty
-- Do not treat a missing channel as known remote contact.
#guard (compareContact [.together,.unknown]).all fun s =>
  s.tests.contains ⟨.proposed "presence",[0,1],[0,1]⟩
