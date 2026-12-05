# D360 independent topology and qualification plan

The D359 acceptance is live at `a846a95b7d74e21cf323f4300a88f4fa63e3656b`. This independent review covers actual D360 topology and implementation readiness. The mathematical reviewer and both implementation authors are separate. Initial executable authority is limited to the exact topology freeze and later approved fixed support. [Separate acceptance](D359_ACCEPTANCE.md) [Issued D360 packet](ISSUED_PACKET.md)

## Exact topology freeze and readback

Before the topology-only invocation I checked the actual standard-library source and its graph builder. It expands literal profile names and actual edges, verifies core, caterpillar and reversal incidences, and computes structural counts. No rank or label candidates are proposed. The exact approved invocation was isolated CPython313 `-I -S -B` with the absolute `structure360.py` path and no arguments from the canonical checkout. It can create only the exclusive `REGISTRATION.json`. Its script SHA-256 is `21cf53c4136e7041b9bb0540cf07156e1f33014456dc1495030b233a74f15150`, issued roster SHA-256 is `72b9038315c87866d5936d25cd872590b0fc16947ea05616b3b97ea4df0df20b`, packet SHA-256 is `0938242fb9ed89a6d1e2bcdc1d46d1ee2ed40d2eec12adf2fe9671e311cfd0c0`, builder SHA-256 is `7cfe57895aaf6ec977f3ce6ff948ecdc6ed9d9629c4b28c603d57200db4849a6`, and interpreter SHA-256 is `7c2fc2b303a4ee3cc14cc17b47bc6e8bca98c78792edd123b846a560da44b203`. [Topology source](structure360.py) [Literal issued roster](ISSUED_ROSTER.json)

I separately expanded all six actual profiles and their reversals from the literal list without importing or executing the project builder. Checked every named vertex, edge, role, spelling of reversal, actual core edge, named leaf pool and its quota. The literal section transport bijects actual edges and named host pools. All 12 canonical graph digest occurrences agree. The one-section case 04 has identical literal original/reversal digest, with no loss of either certificate scope. Executed registration is 38,184 bytes with SHA-256 `59acfd0353d01f5562644308775fef872c72a0f459c621b9bcec46877ef12d53`. [Executed registry](REGISTRATION.json)

| Case | `(n,k,L)` | Actual positive host quotas in frozen order | Phase A | Phase B normalized | Loose DP key envelope | Loose positive-host proposal envelope |
|---|---|---|---:|---:|---:|---:|
| 01 | `(10,5,5)` | `(1,1,1,1,1)` | 120 | 15,120 | 1,024 | 77,414,400 |
| 02 | `(11,5,6)` | `(1,2,1,1,1)` | 120 | 25,200 | 3,072 | 387,072,000 |
| 03 | `(10,5,5)` | `(1,2,2)` | 120 | 15,120 | 576 | 26,127,360 |
| 04 | `(11,4,7)` | `(1,2,4)` | 24 | 2,880 | 3,840 | 33,177,600 |
| 05 | `(10,5,5)` | `(1,2,1,1)` | 120 | 15,120 | 768 | 46,448,640 |
| 06 | `(11,6,5)` | `(1,2,1,1)` | 720 | 181,440 | 768 | 557,383,680 |

Phase A has `k!` actual rank permutations. The normalized complete B placements `k(n−1)_(k−1)` first choose the actual zero owner and then place all other actual names injectively. This is a counting proof, with no symmetry quotient of the traversal. Both totals are 1,224 and 254,880. A depth-first traversal that suppresses a no-zero choice only at the last slot has 347,073 nonempty prefix extensions overall for the normalized menus, before separately charged leaf evaluations and attempted rejected siblings. At depth `j<k` each actual prefix remains extendible by zero if necessary. The unused rank domain for each prefix must remain immutable across sibling choices. [Exact issued bounds](ISSUED_PACKET.md)

The coarse proposal bound counts positive-quota actual hosts only. Retaining a zero-quota term in the loop can charge a proposal even though it always rejects, so this filtering must precede proposals for the reported cap reasoning. At depth `j` the difference mask contains exactly `j` bits and each receipt vector sums to `j`. An exact combinatorial upper bound for all keys across layers is `sum_j binomial(L,j) [z^j] product_u (1+z+...+z^q_u)`. The per-case bounds are 252, 672, 132, 674, 182 and 182. For simultaneous adjacent layers the largest respective bounds are 200, 445, 100, 420, 140 and 140. Thus a 4,096-key gate leaves headroom even for L7. Filtering positive hosts gives the tighter full-menu proposal upper bounds 18,975,600, 84,546,000, 5,942,160, 5,814,720, 10,946,880 and 131,362,560. These estimates do not replace actual event charges or proof of the changed L7 kernel. The predecessor D357 parity path explicitly rejects length seven. [D357 parity implementation](../D357_ALGEBRAIC_QUOTA_NONVANISHING/coef357.py)

## Fixed operands and route permissions

The fixed support allowlist must bind actual graphs and operations before execution. The following disjoint hand frames provide independent expected conditions. No D360 case or renamed isomorphic case may run a scientific predicate as a fixture.

| Fixed operand | Exact hand discrimination |
|---|---|
| Numeric alphabet `{0,1,2}` with length two | All six ordinary injections in exact lexicographic order. The normalized subsequence is `(0,1),(0,2),(1,0),(2,0)`. Verify each retained ordinal, including the zero allowed at the final position. |
| P4 in path labels `(3,0,2,1)` | Unique antitone pool of its two true core hosts. Both inventory orders, literal reversal, and normalization hold. |
| P5 in path labels `(4,0,3,1,2)` | Its core center has rank two, reverse-gap widths `(1,2,2)`, and G2 succeeds while G1 fails. The actual low host receives 4 and next receives 2. G3/oddness follow logically at this G2 placement. |
| P6 in path labels `(3,0,5,1,2,4)` | Monotone succeeds, antitone fails. Core weights 5, 4 and 1, pendant weights 3 and 2. |
| Edge-core double star with actual quotas `(3,4)` and coordinates `(0,5)` | L7 changed path. Exact unique antitone pool `{6,7,8}` at 0 and `{1,2,3,4}` at 5, leaving the actual core weight 5. Integer count one and parity one. |
| Edge-core double star with actual quotas `(2,4)` and coordinates `(0,7)` | Odd without an extremal pool at this fixed placement. Three complementary pairs on `[1,6]` must each go to one host, so exactly three assignments of any one pair to the low host. The extremal low pools `{1,2}` and `{5,6}` split pairs. |
| Path core with raw rank-zero center and outer ranks 1,2, each quota one | Stretched coordinates `(0,2,4)`. Core weights 2 and 4, leaf labels 3 at host 2 and 1 at host 4. Any declared positive center quota uses successive tail labels at 0. Quota zero also works and tests empty boundaries. |

A separate compressed geometry and literal-pool check should reject overlapping or missing weight intervals, repeated core weights and wrong physical assignments. Include both interval signs, exact empty-boundary behavior, duplicate or invalid terms, wrong witness, prefix and sticky-stop checks, physical ready/go, stale identities, current IPC sharing regression, drained cap/interrupt, I/O windows, fresh identities and archival readback. Include a hand-fixed controller path with an earlier first P odd followed by continued G3 and the distinction between actual P checks and logical implications. A complete G2 phase still requires all A placements, even after a prior witness. If A finds G2, B and executed P remain unvisited. A G3 hit yields logical oddness, while any earlier executed independent P odd remains a separate retained witness. The qualified gate must preserve those distinctions and continued B after an earlier P odd.

## Independent retained-only review scope

Bind actual topology/reversal, native source, terminal receipts and physical archives. Independently invert only retained A and B ordinals and check raw row order, actual collisions, phase boundaries and reported first positives. Check exact reconstructed G1/G2/G3 geometry at retained witnesses and literal counts as retained. Reuse the unchanged checker for every distinct retained original/reversal certificate. Independently verify that any logical G3 or P result is linked to the correct G2/G3 witness and is visibly distinct from an executed comparator. Check visited and unvisited counts, metered bytes and actual native read/write partitions. Retained review cannot claim scientific replay of every classification, parity coefficient, integer count or unvisited placement.

## Exact fixed-support approval

All final fixed original/reversal trees were compared for actual incidence transport and for unrooted topology against all six registered scientific trees. The graph operands are order one through order nine, below every registered research original. The rank-zero-host exception is the executed material's order-seven graph with quota two at rank zero and two quota-one outer hosts. The order-nine branched control is separately fixed at actual core coordinates `(0,2,3,6,8)` with core weights `8,6,4,3`; its antitone leaf weights `7,1,2,5` fill the missing spectrum. Its unit raw rank edge stretches to three rather than the G1 first prefix of two, so it exercises a literal G2 success outside G1. The controller's wholly prescribed synthetic phase histories are parser-control inputs. No fixture admits an unreviewed topology or invokes a production roster function for anything except scope denial. [Exact operands](FIXTURES.json)

| Exact fixed-support binding | SHA-256 |
|---|---|
| `driver360.py` | `dcec78def0cbf6ac285256762ccc58a77a986f6e3ebac3253b4783ef006a16f9` |
| `guard360.py` | `13e2437e92814c55d37d0c51f1b90ff295e28806902112995728d311f375d4a0` |
| `entry360.py` | `f96f4e80ac075a0e4a63a51c72f1b6d63f408c034933ed01da29d72e76e48c58` |
| `worker360.py` | `71d59486bbdbffa21e71d5d918fd5e29be68dce5ad6b6c3cef4237b77e40ec38` |
| `selector360.py` | `9ce4651fa77ba80406f62b1e7f5aba288c1cd1b44c221f4b2a5e9ebd97156bc9` |
| `archive360.py` | `e52045aed38c6630f047fca74805a0e59b60b56e216aa373f6e0cff81df0213e` |
| `FIXTURES.json` | `9b8332ffc2e1bbc38ca0ef785f3cb043536d29de832bcffd307f4d4da162085c` |
| `EXECUTION_ALLOWLIST.md` | `0aff4782252e535c46ec4c374da9b6482dbea325cf212e81e518dfb40f0808ff` |

Approved one canonical-CWD isolated stdin `freeze` invocation of exact `entry360.py`, then `fixtures` once with the same `-I -S -B` flags after actual freeze readback. With the same interpreter approved exact direct `archive360.py d360-20261205-r1 qualification` once after sealed output and native drain. This approval is for the 20 fixed controls, including the 17 expected passes and three expected controlled stops. Executed readiness and issuance require later separate review. [Corrected allowlist](EXECUTION_ALLOWLIST.md)
