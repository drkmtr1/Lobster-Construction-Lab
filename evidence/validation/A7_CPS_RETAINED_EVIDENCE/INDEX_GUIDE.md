# Search and recover the local A7-CPS index

Use the standard-library [ingestion tool](../../../tools/a7_cps_ingest.py) from the LCL checkout. The exact portable root is `runs/retained-evidence/a7-cps/7b3121493f04dd2fe048c567c207d61aa65d48f046af0cde2d2cab24ffd44fda/`. See the [custody receipt](CUSTODY.json) for all filename, byte and hash bindings.

```powershell
python -B tools/a7_cps_ingest.py query nonextremal-unit --case 126
python -B tools/a7_cps_ingest.py query separated-pair --limit 5
python -B tools/a7_cps_ingest.py query multi-host-pair --case 11
python -B tools/a7_cps_ingest.py query constructive --family sparse
python -B tools/a7_cps_ingest.py query chains --limit 10
python -B tools/a7_cps_ingest.py query retained-collision
python -B tools/a7_cps_ingest.py query restored-mismatch
python -B tools/a7_cps_ingest.py query refinements --outcome UNRESOLVED_BOUNDED
python -B tools/a7_cps_ingest.py query near --case 43
python -B tools/a7_cps_ingest.py query cases --order 62 --family unequal
python -B tools/a7_cps_ingest.py event 38 6689
python -B tools/a7_cps_ingest.py report
```

Event positions are one-based line numbers in `events-<job>.jsonl` inside the ZIP UUID folder. Case IDs are zero-based global case IDs. Raw events use a job-local case slot, so always resolve through `job_cases`. An indexed `control_diagnostics` step has its actual control's case ID, family and original order. `job_subject_case` still identifies the primary refinement case. Inspect `features.target_order` for an actual intermediate's order. Use `--branches` to group by maximum positive branch-center count in a spine section, then inspect `quota_distribution` for the full quota histogram. `--limit` and `--offset` page the immutable result set. The three final-lift searches use the Director's explicit-final stream denominator. Chain-only and earlier steps are available through `lift_steps`.

## SQLite schema 2

Open `index.sqlite` read-only. The tables use foreign keys and discrete integer case/job IDs.

| Table or view | Contents |
|---|---|
| `metadata`, `members` | Exact ZIP/member identities, effective config, report and preserved origin metadata. |
| `graphs`, `cases` | Exact physical named graph, CPS ordered-payload digest, LCL canonical graph digest, profile, unrooted topology identity and quota features. |
| `jobs`, `job_cases` | Frozen config slice, shard, status, detail, historical reported charges and job-local case slot. |
| `labelings` | Full name-to-rank map, old edge difference inventory in canonical graph edge order, defect and complement key. Exact deduplication uses named graph plus mapping; complement equivalence is separate. |
| `occurrences`, `witness_maps` | Original-bound positive stream occurrences, retained GPU candidates, diagnostics, refinement observations and raw job/line. Distinct occurrences retain methods/rules when final maps coincide. |
| `steps`, `lift_steps` | Linked source/target maps and actual case role. Relation indicates explicit final lift, derivation, legacy chain or diagnostic. Feature JSON stores deleted names, physical hosts and old ranks, cuts, holes, embedding, edge owners, crossing word, missing and restored spectra, nested source provenance and exact verdict. |
| `refinement_cases` | Actual subject/control outcome, label digest and binding scope. `other_job` and `same_job_other_program` bind a map while keeping program provenance distinct. |

To group by actual topology and quota distribution, a read-only SQL client can use:

```sql
SELECT family, original_order, max_section_branches, quota_distribution, COUNT(*) AS hits
FROM lift_steps
WHERE relation = 'explicit_final' AND k = 2 AND hosts > 1
GROUP BY family, original_order, max_section_branches, quota_distribution
ORDER BY hits DESC;
```

## Verify the index before scientific reliance

From the repository root, hash the retained `index.sqlite` at the portable custody path above. The accepted schema-2 index must match this SHA-256:

`423d93ac3581b20f86a21eb6fc097df1c3b8da91bf9cf2a95a322ad63123684c`

```powershell
Get-FileHash -Algorithm SHA256 -LiteralPath 'runs/retained-evidence/a7-cps/7b3121493f04dd2fe048c567c207d61aa65d48f046af0cde2d2cab24ffd44fda/index.sqlite'
```

Hold scientific reliance if the file is missing or its hash differs. Preserve the file and receipts, and reconcile the specific defect. Rebuild or reimport only when a need is demonstrated and applicable authority is in place. [Director acceptance](DIRECTOR_ACCEPTANCE.md)

## Local custody and recovery

The ZIP remains intact. The detached summary has equal parsed JSON to the ZIP's embedded summary and a different SHA-256. The separate Director audit is retained as supplied. No archive code is executed. Progress lines are hashed without expansion into the index.

When a rebuild is demonstrably needed and authorized, keep the three exact supplied files together in a local authorized directory. Verify their SHA-256 values against the receipt, then run:

```powershell
python -B tools/a7_cps_ingest.py import --inputs '<local-directory-with-the-three-unchanged-inputs>' --receipt runs/a7-cps-recovery-receipt.json
```

The importer builds a separate SQLite file, checks its foreign keys and integrity, then publishes exclusively to a vacant final path. An identical reimport returns `ALREADY_INDEXED` and leaves the index bytes unchanged. A corrupted, occupied or wrong-schema index is held. Preserve that derivative under an unused local name before rebuilding at the expected path from the same pinned inputs. The archive and source files are never replaced. Keep the checkout source identities in the [manifest](MANIFEST.json) when rebuilding for comparison. Tool and runtime versions can change SQLite file bytes, so compare exact mathematical row counts and source identities as well as the installed receipt.

The dataset and index were kept on the Owner's workstation. Git contains compact metadata and verification code only. The authorized synchronization covers the compact repository records. Local evidence stays at its exact recorded identities. External backup of the local files needs separate Owner authorization.
