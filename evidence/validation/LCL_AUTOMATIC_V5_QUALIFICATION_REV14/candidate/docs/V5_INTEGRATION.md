# Lobster Evidence Collector V5 in LCL

For installed V5 engines, exact inputs and qualified scope, see the [canonical V5 capability reference](V5_CAPABILITIES.md).

Use the existing Windows x64 Powerhouse installation under `%USERPROFILE%\Projects\Lobster-Evidence-Collector-V5`. The LCL adapter uses the bundled Python and the installed engines, scheduler, archive exporter and verifier. The database remains under the separate `Lobster-Evidence-Data-v5` directory. Every adapter control directory lives under ignored LCL `runs/`. No historical collector import is provided.

Use V5 when the authorized mathematical question fits its exact engine scope. For A7 it can independently generate smaller sources and compare actual deletions, cuts and matched fixed or freely re-paired allocations. For A4 it can compare exact quota-pool counts and unknown parity on partial counts. Structure experiments and repair receipts can isolate useful mechanisms. V5 5.0.0 does not implement D395's displacement shell or its arbitrary alternating repair. Specialized algorithms and symbolic finite-to-general proofs remain appropriate. [Director baseline](LCL_DIRECTOR_POLICY_BASELINE.md) · [Execution](RESEARCH_EXECUTION.md) · [Selection](RESEARCH_SELECTION.md) · [Qualification](../evidence/validation/LCL_V5_INTEGRATION/QUALIFICATION.md)

## Prepare and bind a campaign

Apply the [canonical H02/D.3 qualification duty](LCL_DIRECTOR_POLICY_BASELINE.md#d3--qualified-task-specific-execution-environments). During authorized mathematical task preparation inspect supported operations, available processors, workload concurrency and safe shared-memory headroom. Reuse applicable qualification for the actual adapter, source and runtime. Automatically qualify each applicable existing path for maximum supported and safely available CPU workers. Qualify and enable Radeon on each applicable, technically supported path within the issued envelope. Use the maximum safely available memory appropriate to the workload and bind the actual settings within the issued envelope. Carry out necessary correctness and safety qualification without repeat Owner approval. Correct safely resolvable in-scope restrictions with separate review and affected requalification. Earlier adapters and qualifications retain their actual interfaces and tested limits until a wider path qualifies. Apply all admission gates and exact independent CPU checks. Record actual research utilization and disclose genuine limitations or unavailable acceleration without silent fallback. Routine performance benchmarks, worker-scaling studies and hardware optimization campaigns are outside this procedure.

Run the following with LCL's existing Python from the repository root. Commands which use a research packet require the current E02 intake and the actual issued packet. Draft preparation produces no database or campaign.

```powershell
python tools/lcl_v5.py inventory
python tools/lcl_v5.py production-counts
python tools/lcl_v5.py config path/to/packet.json --out runs/v5-config.json
python tools/lcl_v5.py preview runs/v5-config.json --packet path/to/packet.json --out runs/v5-plan
python tools/lcl_v5.py preview path/to/draft.json --out runs/v5-draft
```

The optional machine-readable packet extension is `"v5":{"config":{...}}`. It copies the exact reviewed V5 configuration with ten explicit finite stage ceilings and a literal integer seed. It leaves the complete scientific question, bounds, resource authority, originals, admission and closure linkage in their canonical LCL records. A prose packet needs Codex to map the issued field values explicitly. DRAFT preview can assign a seed and preserves it in `CONFIG.json`. Zero ceilings are explicit and prevent an omitted field from enabling a V5 default engine.

Add `--named path/to/originals.json` for a separately retained array of actual graphs with `names`, `edges` and ordered witnessing `spine`. The named path checks the V5 independent tree identity and freezes each original once. It preserves names and literal incidences, keeps shape-based cohorts and uses V5's exact job/placement schema. Its preview rejects duplicated names, invalid spine/edge structure, unregistered placements and shape metadata inconsistencies at verification. A normal generated preview uses the installed V5 generator, freezes actual output and reports attempted draws, duplicates, filled strata and vacancies. Keep `PLAN.json`, `CONFIG.json`, `FROZEN.json` and any named input under the control directory. Review their exact hashes before registration. Independent original freeze is still required before science. Existing V5 source-bank archive sharing is outside this adapter's qualified scope.

## Register, execute and checkpoint

The following forms describe the historical one-worker CPU adapter. Their exact qualification remains available where applicable. A wider path needs separately reviewed admission and real executed qualifications.

```powershell
python tools/lcl_v5.py register runs/v5-plan --packet path/to/packet.json --release path/to/release.json
python tools/lcl_v5.py run runs/v5-plan --packet path/to/packet.json --release path/to/release.json
python tools/lcl_v5.py status runs/v5-plan
python tools/lcl_v5.py inspect runs/v5-plan
python tools/lcl_v5.py pause runs/v5-plan
python tools/lcl_v5.py resume runs/v5-plan --packet path/to/packet.json --release path/to/release.json
```

The release has schema 1, explicit `disposition=RELEASED`, `plan_sha256`, `packet_sha256`, exact `checkpoint` and `state_blob`, a LCL `campaign_mode`, a finite `max_launches` and `recovery=orderly-checkpoints-only`. Its `bindings` object identifies independently preserved repository files by `path` and `sha256` for `authority`, `admission`, `mathematics`, `readiness` and `io_headroom`. The resource `limits` bind `memory_bytes`, `processes`, `cpu_ms`, `wall_ms`, `read_stop_bytes`, `write_stop_bytes`, `log_stop_bytes`, `read_bytes`, `write_bytes`, `storage_bytes`, `retained_bytes`, `read_headroom_bytes` and `write_headroom_bytes`. The historical adapter path uses one mathematical worker, four allowed native processes, CPU only, ≤1 GiB Job commit and a ≥24 GiB disk floor. Those are qualified-envelope conditions and the packet can require smaller limits. The gate consumes explicit authorized evidence and compares current inputs. It cannot decide whether the signed-off mathematics, I/O headroom proof or authority is substantively adequate.

The Windows Job bounds process and tree commit, active process count and user CPU. A measured supervisor bounds active wall and observes combined Job CPU and native I/O. Each native drain and final measurement remains in the shared allowance. I/O thresholds are sampled guards and need packet-specific headroom for in-flight work and finalization. Device and kernel resources outside the process tree are separate. Registered storage accounting and adapter evidence budgets have different scopes. Packet review must establish applicability and additional caps as needed before release.

A clean pause drains the worker and leaves a stable V5 cursor and spent account. Resume requires the same released plan, preserved native receipt and unchanged checkpoint. An unresolved lease, hard interruption or stop caused by an actual bound requires preservation and applicable LCL recovery disposition. V5's disposable crash control shows a lost lease can be debited and revisited. Production use needs explicit disposition under H04/D.4. The adapter supplies no rerun entitlement, new allocation, scientific status promotion or successor. Apply the three separately allocated packet-wide ceiling where authorized.

The installed dashboard remains available as an optional monitor. It is outside the LCL release path. Use read-only monitoring during an admitted campaign and keep Codex as the sole writer. The adapter uses no dashboard action.

## Export and synthesize

```powershell
python tools/lcl_v5.py export runs/v5-plan
python tools/lcl_v5.py export runs/v5-plan --finding <finding-id>
python tools/lcl_v5.py export runs/v5-plan --after <verified-cursor>
python tools/lcl_v5.py verify runs/v5-plan <archive-path-returned-by-export>
```

Each export selects a transaction-consistent V5 view. Preserve ZIP digest, frozen prior originals, record IDs and exact selected/unvisited scope. Verification runs the installed portable verifier under the native supervisor, then compares the exact reader-retained original to the exported graph and uses unchanged `lcl.verify` for original and smaller spectra. The LCL replay independently checks induced physical incidence, rank insertion and named collision edges. The retained audit reports candidate findings and a proof duty. Keep the raw V5 ZIP, immutable LCL audit, released identities and accounting. Do not track the SQLite database, WAL, mutable lock or caches. The adapter caps bounded replay at 64 MiB and supports narrower selected or incremental archives when necessary.

At C01 use the existing worksheet and closeout. Extract a named witness or matched counterexample, explain the changed physical choice and competing explanations, and state the strongest structural generalization and exact missing proof. A fixed/free nonfinding or unequal exposure leaves necessity unknown. Discovery observations stay provisional. Checkpoints and exports preserve incomplete/unvisited work. An independently verified positive holds at its actual named graph and no more. For broader statements use the applicable independent proof/Audit and Director acceptance process. [Qualification and limits](../evidence/validation/LCL_V5_INTEGRATION/QUALIFICATION.md)
