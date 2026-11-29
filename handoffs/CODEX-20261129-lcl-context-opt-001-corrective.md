# Director handoff — LCL-CONTEXT-OPT-001 corrective closeout

November 29, 2026, Pacific/Honolulu. **Corrective closeout pending Director review.**

The Director accepted the context architecture, measured reduction, live-state refactor, instruction reconciliation and historical custody at `9e10537b557df3d8472123f7a101de25cc3c405c`. Historical reference resolution and index integrity required revision. This is the sole authorized corrective cycle. The accepted D250 scientific checkpoint `756c74bff48d1212e14835337e849149b9c918e4`, separate acceptance `61a6da1ebb0b3b8eb2df2a379b322cd1fffc3be7`, [original maintenance handoff](CODEX-20261129-lcl-context-opt-001.md) and prior evidence remain preserved.

## Root causes and corrections

The archive resolver formerly used the copied file's storage directory to resolve links authored at the repository root. [Historical state](../evidence/validation/LCL_CONTEXT_OPT_001/STATE_PRE_REFACTOR.md) keeps its exact 198,516 bytes and SHA-256 `38845e947807954e94d5e00424239317e95e62c3ad474bf4d5f46262c854aea2`. Its link origin is the original root `STATE.md` at the separate acceptance checkpoint, blob `529140f706e5138e2bbfedadc06aca0d81f0da5e`. Historical lookup distinguishes past and present destination membership, missing and ambiguous paths, and an unavailable historical tree. Membership in both trees is a path observation. The original text remains in the archive and full export.

The index checker formerly verified hashes and ranges but trusted identifier and mention lists. A surviving match concealed a removed declaration or mention. Retrieval now derives the complete canonical records from the live sources and checks the stored records for exact deterministic agreement. It diagnoses and bypasses inconsistent metadata. [Retrieval source](../lcl/research_context.py) · [Protocol](../docs/CONTEXT_PROTOCOL.md)

## Verification and continuity

The two new tests reproduced both defects against the published code, including separate declaration and mention reductions with surviving matches. The corrected 15-test suite and separate read-only implementation review passed. [Reproductions](../evidence/validation/LCL_CONTEXT_OPT_001/CORRECTIVE_001/REPRODUCTIONS.log) · [Focused tests](../evidence/validation/LCL_CONTEXT_OPT_001/CORRECTIVE_001/REGRESSION_001.log)

The real corpus and every distinct archived Markdown destination are audited in `evidence/validation/LCL_CONTEXT_OPT_001/CORRECTIVE_001/VALIDATION.json`. That record gives exact destination counts, before/after views and remaining aggregate allowance. The generated [index](../research/INDEX.json) includes this handoff. The staged path/hash inventory and review disposition are in the corrective evidence folder. The exact containing commit and remote ref are reported after synchronization.

The four research ledgers, adopted reliability v17, defect register, protected checker, science evidence, baseline tag and both upstream pins remain in custody. The proposed-baseline adoption question remains unresolved. There was no scientific execution, replay, settings change or upstream modification. No repair cycle remains.

## Sole next action

Director review of LCL-CONTEXT-OPT-001 corrective closeout.
