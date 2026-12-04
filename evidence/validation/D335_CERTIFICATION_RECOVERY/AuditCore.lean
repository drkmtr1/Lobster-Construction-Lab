import Lean

open Lean Elab Command Meta

private def binderKinds : Expr → List BinderInfo
  | .forallE _ _ body kind => kind :: binderKinds body
  | _ => []

/-- Check the imported theorem's exact graph contract and rejecting axiom closure. -/
def d335CheckDeclaration (actual expected origin : Name) : CommandElabM Unit := do
  let env ← getEnv
  let decl ← getConstInfo actual
  unless decl.isTheorem && decl.name == actual do
    throwError "D335_TARGET_NOT_THEOREM {actual}"
  let some idx := env.getModuleIdxFor? actual
    | throwError "D335_ORIGIN_MISMATCH {actual} is not imported"
  unless env.allImportedModuleNames[idx.toNat]? == some origin do
    throwError "D335_ORIGIN_MISMATCH {actual}: expected {origin}"
  let contract ← getConstInfo expected
  let .defnInfo expectedDef := contract
    | throwError "D335_BAD_CONTRACT {expected}"
  unless expectedDef.name == expected && (env.getModuleIdxFor? expected).isNone &&
      expectedDef.type == mkSort .zero do
    throwError "D335_BAD_CONTRACT {expected} is not a proposition-valued definition"
  let proposition := expectedDef.value
  unless decl.levelParams.length == contract.levelParams.length do
    throwError "D335_UNIVERSE_MISMATCH {actual}"
  let actualType := decl.type.instantiateLevelParams decl.levelParams (contract.levelParams.map Level.param)
  if actualType.hasMVar || proposition.hasMVar || actualType.hasFVar || proposition.hasFVar ||
      actualType.hasLooseBVars || proposition.hasLooseBVars then
    throwError "D335_OPEN_EXPRESSION {actual}"
  unless binderKinds actualType == binderKinds proposition do
    throwError "D335_BINDER_MISMATCH {actual}"
  let sameType ← liftTermElabM do
    withNewMCtxDepth do
      isDefEq actualType proposition
  unless sameType do
    throwError "D335_CONTRACT_MISMATCH {actual} has type {decl.type}"
  let axioms ← Lean.collectAxioms actual
  let allowed := [`propext, `Classical.choice, `Quot.sound]
  for axiomName in axioms do
    unless allowed.contains axiomName do
      throwError "D335_FORBIDDEN_AXIOM {actual} depends on {axiomName}"
  logInfo m!"D335_EXACT_TYPE {actual}: {decl.type}"
  logInfo m!"D335_TYPE_PASS {actual} FROM {origin}"
  let names := String.intercalate "," (axioms.toList.map Name.toString)
  logInfo m!"D335_AXIOMS {actual} [{names}]"
  logInfo m!"D335_AUDIT_DONE {actual}"
