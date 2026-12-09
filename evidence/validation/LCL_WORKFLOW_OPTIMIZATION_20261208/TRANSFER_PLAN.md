# Private Director transfer plan

Use a small explicit JSON plan for the artifacts material to Director review. The generator computes the common mechanical identities and never deploys or changes records.

| Plan field | Expected data |
| --- | --- |
| schema and checkpoint | Schema 1 and the exact Git commit ID |
| ancestry | Array of verified ancestor and descendant commit pairs. Include the intended checkpoint as a descendant. |
| protected_refs | Annotated tag refs as keys and exact object and peel Git IDs as values |
| tracked | Paths at checkpoint or a pinned alternate commit; explicit prior member locators when using already verified bytes |
| custody | Separate path, byte length, SHA-256, retrieval locator, access class and explicit include choice. Include only authorized Owner-mediated payloads. |
| materials | Authority, governing inputs, proofs, reviews, witnesses, audit, admission, accounting, recovery, obligations and classifications. Bind exact paths for material roles and give a reason for inapplicable roles. Current governing sources and actual reviews are required. |
| checks | Distinct direct, reported and unavailable observations |
| prior | Optional pinned previously verified archive identities, access locators and evidence of verification, associated with exact material members |

The builder requires exact source identity, preserves tracked bytes and attaches the Git proof path and the annotated protected reference. Verification checks the manifest, bytes, CRCs, namespace and access dependencies without extracting. Where an expected archive receipt is already known, pass it with `verify-director-package --expected <receipt.json>` to require the exact archive identity. A changed archive needs fresh verification and a deliberate disposition. [Operational command](../../../docs/OPERATIONS.md#private-director-review-package)
