import DecisionPrinciples.V1
import Lean

/- Inspect the imported library modules by origin, including generated declarations.
   "DecisionDSL" is their main namespace. The module prefix is "DecisionPrinciples". -/
open Lean

set_option maxHeartbeats 8000000 in
run_cmd do
  let env ← getEnv
  let mut modules : Array Name := #[]
  let mut declarations : Nat := 0
  let mut used : NameSet := {}
  for mod in env.header.moduleNames, data in env.header.moduleData do
    unless (`DecisionPrinciples).isPrefixOf mod do continue
    modules := modules.push mod
    for info in data.constants do
      declarations := declarations + 1
      if let .axiomInfo _ := info then
        throwError "Axiom declared in {mod} by {info.name}"
      for dep in ← collectAxioms info.name do
        unless [``propext, ``Classical.choice, ``Quot.sound].contains dep do
          throwError "{info.name} in {mod} depends on {dep}"
        used := used.insert dep
  unless modules.contains `DecisionPrinciples.V1 && declarations > 0 do
    throwError "Missing DecisionPrinciples.V1 import"
  logInfo m!"{modules.size} project modules, {declarations} declarations including generated code"
  logInfo m!"No local axiom declarations. Dependencies across these modules {used.toList}"

#print axioms DecisionDSL.Basic.modusPonens
#print axioms DecisionDSL.chosen_satisfies
#print axioms DecisionDSL.rivals_violate
#print axioms DecisionDSL.mem_compatibleOptions
#print axioms DecisionDSL.Reconstruction.Explanation.predict
#print axioms DecisionDSL.Reconstruction.noCreditWithoutEvidence
