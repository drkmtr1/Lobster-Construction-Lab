# D359 independent implementation review plan

This review concerns the Owner-forwarded six-original comparison and the exact topology, arithmetic, controller and retained-evidence paths used by that comparison. The implementation reviewer is separate from the implementers and mathematical reviewer. The matrix below describes proposed fixed checks. A fixture or script enters executed support only after separate approval of its exact bytes, operand and operation. The only operation approved and observed at this point is topology-only registration. [Issued packet](ISSUED_PACKET.md)

## Topology and resource challenge

Independently reconstruct each issued profile using `s:<section>`, `b:<section>:<branch>` and `l:<section>:<branch>:<leaf>`. Reverse the section index and preserve the indices within it. For each original, derive the nonleaf core, enumerate its degree-one vertices in actual-name order and transport the complete reduction log to the actual reversal. Keep the unchanged edge `uv`, replace exactly the edges from `v` to its actual terminal leaves, preserve all names and verify the inverse. Use explicit changed incidences for a flattened source. Case 02's actual `s:2` remains a preexisting pendant of `s:1`. [Issued roster](ISSUED_ROSTER.json) · [Registration](REGISTRATION.json)

The separately approved topology-only command bound the interpreter, model, issued text, roster and writer. It created only the exclusive register. The independent readback matched all six original pairs and all 18 reduction pairs, checked order, actual moved incidence, surviving core and quotas, and rederived all 48 graph SHA-256 occurrences with 40 distinct identities. The 114,028-byte register has SHA-256 `dad087b6a5d5cd6106e8bfa0f87c3320188ede0853a31dbbefb9746b57da6bc6` and Git blob `769d5a1b0df476a22ec2befb1c8c5d3d76231610`.

| Case | Actual terminal names | Source prefix maximum | Complete source placements | Potential pivots | Conditional target placements |
|---|---|---:|---:|---:|---:|
| 01 | b:0:0, b:0:1, b:0:2, b:1:0 | 144,400 | 120,960 | 604,800 | 151,200 |
| 02 | b:0:0, b:1:0, b:1:1 | 17,580 | 15,120 | 90,720 | 30,240 |
| 03 | b:0:1, b:2:0, b:2:1 | 108,300 | 90,720 | 453,600 | 151,200 |
| 04 | b:0:1, b:2:0 | 7,218 | 6,048 | 30,240 | 15,120 |
| 05 | b:0:0, b:0:1, b:0:2 | 1,755 | 1,512 | 9,072 | 3,024 |
| 06 | b:0:0, b:1:1, b:2:0 | 108,300 | 90,720 | 453,600 | 151,200 |
| Total | 18 logs | 387,553 | 325,080 | 1,642,032 | 501,984 |

For positive quotas `q`, let `D(q) = H·2^r·∏(q_i+1)`, where `r` is the quota sum and `H` is the host count. Charge up to `D(q_F)` source proposals per placement and `D(q_T) + binom(L,t)·(1+D(q_surviving))` target and minor proposals per potential pivot. Giving all placements and pivots this allowance yields 4,213,627,488 proposals across the whole primary roster, with case 01 the largest at 1,457,809,920. Conditional target DP contributes at most another 570,737,664 proposals and has 620,338 nonempty injection prefixes. Separately charge actual source/target prefix and completed-proposal events, pivots, retained integer checks, graph/receipt validation, arithmetic, bounded serialization and native polling. These are operation bounds, with no observed timing implication. [Issued limits](ISSUED_PACKET.md)

Only the final science schema can establish the archive bound. For the proposed ASCII rows `["s",log,ordinal,status]`, `["p",b,L,E]`, and `["c",ordinal,status]`, respective maxima 18, 12 and 18 bytes include the newline. The largest raw case trace is then at most 12,156,480 bytes even with the conditional comparator. Bound any additional metadata separately, enforce the issued 256-byte row limit and enforce the 32 MiB archive part limit during writes. A changed format requires a new bound or verified streaming split with exact offsets and hashes. With one trace per case and 128-row polling, at most 6,853 charged poll checks plus setup apply to the largest possible 876,960-row trace. Reserve this explicitly and include all per-row and retained-certificate charges.

## Prospective fixed-operation matrix

| Fixed operand | Permitted test and expected result |
|---|---|
| Singleton and edge | Check only the supplied literal label and transported reversal certificates. |
| Actual P4 with named path x–u–v–y, source core `h(u)=0` | Flatten the designated `v`, keep the actual source odd, and test only prescribed pivots. Pivot 1 has no target allocation. Pivot 2 forces the actual midpoint label 1 at `v`, with `(L,E)=(1,0)` and a one-row surviving minor. |
| Actual quota-(2,2) double star | At ranks `(0,5)` the two complete reflection-pair allocations are both local, giving integer local count two and `(L,E)=(0,0)`. At `(0,3)` exactly one local pool, with the promoted host receiving 1 and 2, gives `(1,0)`. |
| Actual quota-(3,1) double star at `(0,4)` | Verify the prescribed unique non-FE control. The promoted host receives the midpoint label 2. The fixed actual source and target are checked directly with no alternative core or pivot generation. |
| Fixed nonlocal P5 arithmetic challenge | For named path x–v–u–w–y with retained ranks `(x,v,u,w,y)=(0,4,1,3,2)`, the target residual resources uniquely force x to v and y to w. The actual donor quota at u is zero. This has `(L,E)=(0,1)` and flattened-source parity zero, so it is a prescribed identity test only. |
| Fixed local/nonlocal cancellation challenge | With actual core edges `uv,uw`, remaining quotas `(u,v,w)=(2,1,1)` and ranks `(0,4,6)`, there are two target pools. The local pool gives v=2, u={1,5}, w=3. The nonlocal pool gives v=5, u={2,3}, w=1. Hence `(L,E)=(1,1)` and target parity zero. The independently odd flattened source has quotas `(4,1)`, with w taking midpoint 3. Either this or an independently equivalent frozen operand can exercise cancellation. |
| Fixed synthetic arithmetic boundaries | For exact declared resources, exercise zero quota, empty minor, insufficient quota, malformed/bool inputs, repeated row weights, unavailable promotion weight, and coefficient/count disagreement. Distinguish mathematically impossible valid resources from malformed operands. |
| Fixed parser fixtures separated from candidate execution | Validate literal tiny source and pivot ordinals, ordered eligible pivots, first class records, early joint-positive completion, genuine partial cursor, late-stop retention, full primary completion and comparator-only gate. Reject fabricated omissions, premature negative/comparator, duplicate, wrong original/reversal or inverse host, stale identity, wrong count/parity class, disagreement of source merge and compact record, and row width beyond the cap. A synthetic parser result exercises only schema and disposition. |
| Fixed native controls | Reuse exactly applicable D358 receipts. Exercise actual changed release and terminal readback, one-worker attribution, prewrite stale source, fresh identity, committed-signal access-denial recovery, attempt and time stops, sticky terminal state and drain, process/job committed memory, 16 GiB floor, whole enclosing read/write telescopes, measured fixed payload and between-window I/O, and archive completeness/readback. |

Before science, bind the exact changed sources, frozen originals/reductions, actual runtime/import closure, native configuration, raw schema and execution identities. Independently inspect the executed positive, adverse and stop receipts. The separate mathematical review owns FE/parity meaning and scope. The implementation review owns the launch path and actual controls. The final executed D.1 record and current release require independent readback. A retained-only audit checks the recorded ordinal ranges, stage permissions, physical pairs, declared first-class integer receipts and native accounting without generating new core placements or replaying the count engines. [D358 reusable infrastructure](../D358_ALGEBRAIC_CERTIFICATE_SELECTION/IMPLEMENTATION_REVIEW.md)

## Retained-only audit scope

Bind the actual release, freeze, registered graph and reduction bytes, worker plan/ready/go/result/trace/receipt, and process and native account identities. Independently unrank only already-retained source and comparator ordinals against their actual named cores. Derive the available pivot labels from each retained odd source's literal donor and difference inventory to verify exact order and counts. This checks scope without evaluating a new coefficient. Require complete encountered source and pivot menus before a comparator opens. Reject gaps, repeated rows, extra records after a joint or comparator positive, and premature exhaustion. When a prefix or first positive stops the menu, distinguish the remaining eligible pivots of its retained source from unvisited source placements for which eligibility is unevaluated, untouched terminal logs and any unvisited comparator suffix.

Check source and target label and difference inventories for every retained certificate, including actual reversal transport. For a retained class witness, compare the moved labels' actual old and promoted difference sets and check the unchanged original-target verifier. A retained local witness also checks on the corresponding actual flattened graph at the same labels. Verify reported integer counts and parity consistency, preserving the distinction between a checked witness and an independently replayed count. Compare physical archive members and hashes, bounded row sizes, completed DP peak scope, native drain and interruption records, charged parser checkpoints and whole read/write telescopes. Preserve the exact provisional and incomplete outcomes.

## Exact pre-execution approval for fixed support

The independent implementation review bound this precise changed path before freeze. The actual 22 fixed operations use preselected operands and frames. Their expected disposition inventory is 19 `PASS` and three intentional `INCOMPLETE` results for the assignment cap, interruption and wall stop. The independent parser operates on hand-authored P4/P3 records. The final order-seven cancellation operand was checked against the prescribed same-order original and flattened source. The initial order-nine draft was rejected at topology review because it was isomorphic to a registered flattened source. That draft never reached freeze or execution.

| Binding | SHA-256 |
|---|---|
| `python.exe` | `7c2fc2b303a4ee3cc14cc17b47bc6e8bca98c78792edd123b846a560da44b203` |
| `entry359.py` | `668dc20299b6332498719d3c471068142140d733ee32a212691a350b84940c27` |
| `guard359.py` | `54751ec55509405ace61056f14ab1bdd4424ece152ce958e21a56cf2aa9b245c` |
| `driver359.py` | `fcfa4f59ac5bd4a44c4260070e3b92e1ca0f4c084625f0d7a4cccefae6b8da19` |
| `worker359.py` | `e704566bdc6e3bf8b7421d17fbb24c3feea68de889ec642328a162f711bc42c8` |
| `promotion359.py` | `625f6ebccb1376932122102504d6e375ebd3f0c9cbe3ef93cce1e23e4a993dc0` |
| `archive359.py` | `82cfa808ea2ba4dfa2b3358dfa3209728500cf06a76bb0126381ece37583dd7d` |
| `FIXTURES.json` | `36d94bde85903822318b9b9dfe8962bcf3b4cbca043b43caa7313b3b3479b2a4` |
| `EXECUTION_ALLOWLIST.md` | `21c258825fd7e16f21ec6a10773be27fa9e3b5829e1a7220e44a72a6df9054fd` |

Approved one isolated stdin `freeze` invocation of the exact entry source from the canonical checkout with `-I -S -B`, followed by `fixtures` once its freeze and input identities were read back. Approved the isolated `archive359.py d359-20261205-r1 qualification` command once after sealed native qualification outcomes and drain. The approval is limited to those three fixed-support operations. Executed readiness, admission and the initial science invocation are separately reviewed. [Exact operational scope](EXECUTION_ALLOWLIST.md)
