import Lean

open Lean Elab Command Meta

/-- Match the entire polymorphic proposition and inspect its transitive axiom closure. -/
def d334CheckDeclaration (actual expected : Name) : CommandElabM Unit := do
  let env ← getEnv
  let decl ← getConstInfo actual
  unless decl.isTheorem do
    throwError "D334_TARGET_NOT_THEOREM {actual}"
  let contract ← getConstInfo expected
  let some proposition := contract.value? | throwError "D334_MISSING_CONTRACT {expected}"
  unless decl.levelParams.length == contract.levelParams.length do
    throwError "D334_CONTRACT_MISMATCH universe parameters"
  let actualType := decl.type.instantiateLevelParams decl.levelParams (contract.levelParams.map Level.param)
  let sameType ← liftTermElabM <| isDefEq actualType proposition
  unless sameType do
    throwError "D334_CONTRACT_MISMATCH {actual} has type {decl.type}"
  let allowed := [`propext, `Classical.choice, `Quot.sound]
  let axioms ← Lean.collectAxioms actual
  for axiomName in axioms do
    unless allowed.contains axiomName do
      throwError "D334_FORBIDDEN_AXIOM {actual} depends on {axiomName}"
  logInfo m!"D334_EXACT_TYPE_AND_AXIOMS_PASS {actual}: {decl.type}"
  logInfo m!"D334_AXIOMS {actual}: {axioms}"
