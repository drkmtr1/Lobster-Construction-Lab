# D301 C01 mathematical review support

**Recommendation: ACCEPT the new core-A obstruction at its exact frozen-selector scope. No mathematical repair is required.** Retain the computational outputs as PROVISIONAL, as published. The broader independent placement and allocation problem remains open.

## 1. Sources, independence and boundaries

I directly retrieved the following files through the GitHub connector at the exact D301 commit `65259603b77160bfb7a67d38cdcfbeb02c3805bf`: the primary D301 manuscript; `DEVELOPMENT.md`; `FROZEN_STAGE1_PROOF.md`; `SELECTOR.md`; `D1_REVIEWS.md`; `SELECTION_WORKSHEET.md`; `SELECTOR_FREEZE.json`; `REGISTRATION.md`; and the actual `model.py`, `selectors.py`, and `cohort.py` implementations. I also retrieved the imported D293 `Tree.sweep` and `check_final` sources at that commit, and the relevant D299 layer premise at that commit. The parent supplied the live STATE/AGENTS/roadmap/selection snapshots, closeout and policy files, which I inspected. The separate D300 acceptance parent is `33aadd20f5846f54ab6dd917a78db3b999464051`.

Selected exact blob identities:

| Source | Git blob |
|---|---|
| D301 primary manuscript | `447f3446efe0b71694c50218f3208302e6c049cc` |
| Development proof | `467c5b04dc11cf0243be6db911411afe86d61bc1` |
| Frozen Stage 1 manuscript | `f1b17fdfbf5d886f98e6d863659d6c55ed5a3286` |
| Selector implementation | `e7d58aa2595a3caa085a9782e9e473a9c0756756` |
| Cohort implementation | `1715db2bc6100a1adb6f55d9d581a62048d876c8` |
| Allocation implementation | `7a7e143aaa4cbac6c2b45ecc19f312f27b67344a` |

**Independence qualification:** I authored the earlier P3 endpoint-band derivation and resource-path design supplied to the Director before D301. My present check of those inherited Stage 1 arguments is therefore a continuity/consistency check, not a new independent review. The parent Director independently checked those earlier derivations and is arranging a fresh separate challenge of their current reproduction. I did not author D301's block-end selector, its new core-A obstruction, or its implementation; the review of those subjects below is independent.

No solver, search, scientific evaluation, rerun, or remote/repository write was performed in this review. Source reads and textual comparisons do not establish computational qualification. The archive's actual native execution, frozen identity checks, receipts and resource accounting are assigned to the separate evidence reviewer. I have not independently rechecked all 680 literal edge differences.

The baseline revision 3 and Project v34 operative text are unchanged relative to the earlier read copies. An additional terminal blank line in the initial local copies was corrected by the Director through exact Git blob matching; the current live snapshots contain the exact source bytes. The baseline has 85,405 Unicode characters and SHA-256 `efae700b48a69ccda6f55d9f7af1b9eda000c73c8a95c8e97c9fb3ba5008a69b`; v34 has 7,933 Unicode characters and SHA-256 `ac784ada726e687d370e66a9e5923d30943c1f9aca9f8f6551eb5c3c5fbbe1b2`. The published primary Stage 1 manuscript differs from its frozen copy only by correction of the D282 link destination, consistent with the closeout disclosure.

## 2. Disposition by claim

| Claim | Recommended disposition | Qualification |
|---|---|---|
| The canonical positive-K D299/D300 layers require q_r>=b and q_r>=3b respectively | **ACCEPT at scope** | Uses their actual scale/capacity assumptions; it is not a necessity for ordinary gracefulness or a complete classification of the prior supplier union. |
| Some actual core vertex may be placed at zero after complementing | **ACCEPT** | Union over all actual core vertices, including zero-quota vertices; the actual weight-m edge proves the symmetry. |
| Residual arcs decompose into exactly the cardinality of S minus A paths plus cycles | **ACCEPT at scope** | Exact bijection and typed quota conditions; a consumer/formulation, not independent placement supply. Independence qualification above applies. |
| High tail forces q_r>=m-H, and a core label m must be adjacent to core zero | **ACCEPT** | Necessary conditions for the proposed placement. |
| No fixed endpoint width works for all P3 endpoint quotas (2n,3n) | **ACCEPT, subject to preserved separate review** | Same-original explicit graceful control; this reviewer is a prior author of that argument. |
| Frozen selector fails on core A for every independent alpha,beta>=2 | **ACCEPT; independently reviewed here** | Exact deterministic core order, four endpoint patterns, reversed order, and complement normalization. |
| Six Discovery cases supply 24 broad or certified ordinary results | **Do not infer** | Retain their published provisional status; no new ordinary domain is claimed. |
| B/C fixed-list failures prove ordinary nongracefulness or all-choice placement infeasibility | **Do not infer** | They remain provisional outcomes of the declared selector list. |
| This campaign supplies a general quota-adaptive selector or a structural extension | **REJECT as an interpretation, not a manuscript claim** | The frozen hypothesis failed. The independent supplier and general structural bridge remain open. |

## 3. Independent derivation of the core-A obstruction

The actual core has edges v0-v1, v1-v2, v2-v3, v1-a and v2-b. Its quotas in the named order (v0,v1,v2,v3,a,b) are (2,0,0,1,alpha,beta), alpha,beta>=2. Thus it has s=5 core edges, alpha+beta+3 pendant edges, and m=alpha+beta+8 total edges.

The imported `Tree.sweep` extracts the nonleaf core from the original graph, then uses only its actual adjacency to build the caterpillar sweep. Its internal spine is v1-v2. The first internal vertex is v1 by the frozen vertex order. Its off-spine neighbors v0 and a receive ranks 5 and 4, then v2 receives rank 3. The remaining off-spine vertices v3 and b receive ranks 1 and 2. This gives the manuscript's exact increasing rank order

\[
(v1,v3,b,v2,a,v0).
\]

The quotas therefore give consecutive blocks

\[
\begin{array}{c|c}
v1&\{0\}\\
v3&[1,2]\\
b&[3,\beta+3]\\
v2&\{\beta+4\}\\
a&[\beta+5,m-3]\\
v0&[m-2,m].
\end{array}
\]

The four implemented forward modes are lower everywhere, upper everywhere, upper at even order positions, and upper at odd order positions. The two modes choosing v0 at its lower endpoint have maximum core label m-2. The zero core vertex v1 has quota zero, so the forced-tail requirement q_(v1)>=2 rejects them exactly.

The other two forward modes place v0 at m and v3 at 2. In the rank order above their tuples are

\[
(0,2,\beta+3,\beta+4,m-3,m),
\]

\[
(0,2,3,\beta+4,\beta+5,m).
\]

Their actual core differences are, respectively,

\[
(m,\beta+4,\beta+2,m-3,1),
\]

\[
(m,\beta+4,\beta+2,\beta+5,\beta+1).
\]

For alpha,beta>=2 these are positive and distinct. Every entry except m is strictly below m-2, so weight m-2 still needs an actual edge. Its only possible pairs are {0,m-2}, {1,m-1}, and {2,m}:

- The first requires a pendant at v1=0, whose actual quota is zero; m-2 is not a core label.
- Both labels in the second pair belong to noncore vertices, which are leaves and cannot be adjacent in this original.
- The third pair belongs to v3 and v0, which are nonadjacent actual core vertices.

Thus neither mode has a graceful completion, independently of allocation algorithm, runtime cap, or search result.

For a forward block [P,P+q], the same vertex's reverse-order block is [m-P-q,m-P]. Complementation maps it exactly back onto the forward block and exchanges the selected endpoints. The two uniform patterns exchange and the alternating patterns map into the same two-pattern family. Therefore every reverse-order candidate is the complement of a forward candidate. The normalizer only complements or discards candidates and cannot introduce a new one. This closes all at most eight choices in the actual implementation.

The proof is genuinely quantified over two independent unbounded magnitudes. Neither the six exploratory controls nor the two A holdouts are premises.

## 4. Stage 1 consistency checks

For D299, the current source requires even d, p=d/2-1, dL<=m and K<=Lp. Hence

\[
q_r=m-b-2K\ge dL-b-2Lp=2L-b\ge b\ge s.
\]

For D300, K<=LP and m>=2L(P+2) similarly give q_r>=4L-b>=3b. The inequality L>=b follows from the distinct positive integer labels of the b-edge base. At least two actual hosts have quota at least two in every frozen cohort member; after any choice of a positive-quota root, another host leaves a positive even remainder. Thus K>0. The roster has max q<s, so both canonical tests fail for every considered positive root and every such base labeling. This does not show that an original is outside another supplier, a wider retained-base construction, or the entire ordinary union.

The resource decomposition is correct: R minus D equals S minus A, D minus R equals A minus S, and each selected numeric vertex has indegree/outdegree at most one. Sources start exactly the open paths, sinks end them, and all remaining active components are cycles, including legitimate midpoint or root loops. Exact host colors cannot be merged.

For the tail condition, H=max h bounds both every core label and every core difference. Each value above H lies in both residual palettes. Weight m can only use label m at the zero host, because every other possible source is too small or yields a smaller difference. Descending induction applies to each subsequent value above H after larger labels are occupied. Thus m-H distinct actual root leaves are required. If m is already a core label, the only possible weight-m endpoints are the actual core vertices labeled 0 and m, so they must be adjacent.

The P3 proof in the current publication preserves the previously reviewed argument and its explicit same-original construction. In particular, its necessary relation a=tb and quota bound q=t-2+z, 0<=z<=b-1, are not silently strengthened into a sufficiency theorem. The fixed-band rejection remains a restriction on core placements.

## 5. Semantic implementation review

`cohort.py` constructs the actual named graph before numerical work, checks the extracted core and physical leaf pools, and fixes the independent quota vectors. A has m=alpha+beta+8 and diameter five. B has m=alpha+beta+11 and diameter six. C has m=18+q, q in {0,1}, and diameter six. The maximum order is 20. These geometric facts agree with the worksheet's separation of the diameter-five ordinary scope from B/C; primary literature attribution is left to the Director's portfolio review.

`selectors.py` uses the original's actual core sweep, not an ordinary target solution. Block endpoints depend only on the original quotas, actual core order and the four declared modes. The reverse and normalization logic agree with the proof. The allocator is free to use leftover labels at any eligible physical host: the blocks constrain only core positions, not ownership of the leaves or differences. A failure of these core positions therefore cannot be repaired by merely changing the allocator's leaf-bank order.

`allocate` constructs all eligible typed arcs for the supplied placement and branches on an unused label or difference with the fewest currently feasible arcs. Every remaining solution must choose one such arc, so this branching preserves completeness for that fixed placement. It removes exactly one live left and right port, decrements a positive remaining host quota, and restores the state on backtracking. At a terminal state, all quotas are zero because their initial sum equals the number of residual labels and one unit has been used per label. This last invariant relies on the already checked cohort input. No inference about arbitrary core placements follows from this allocator.

`components` checks a complete bijection of both actual residual palettes before extracting paths and cycles. `pack` separately verifies the arithmetic at the physical host, exact host quota, named leaf assignment, full original certificate, and transported reversal. Candidate label deduplication does not merge hosts or quotient different actual core identities.

`evaluate` samples explicit core placements with a declared seed, charges repeated proposals, and stops at four distinct successful placements or a cap. The random ordering is not an infeasibility argument. In selector mode it visits only the supplied finite list. A typed `CaseCap` yields INCOMPLETE; an empty completed list retains the published bounded-observation status. The current code does not claim an exhaustive ordinary search.

These are semantic observations, not a new executed readiness certificate. Actual source/runtime closure and receipt custody remain with the separate audit.

## 6. Evidence and contribution

The aggregate receipt counts are arithmetically consistent with the roster: four placements, each with original/reversal differences, give 8*(12+13+13+15+16+16)=680 differences; original-side colored arcs give 4*(7+8+8+9+10+10)=208. This arithmetic does not replace checking the literal receipts, which I have not rerun.

The correct mathematical contribution is a necessary-condition interface and an independently proved unbounded exclusion of one frozen selector. There is no newly supplied ordinary family, arbitrary-quota core selector, or general extension across spines. The A obstruction can be accepted by proof without retrospectively promoting the Discovery software or treating its failures as certified exhaustion. B/C outcomes retain their declared provisional status.

## 7. Separate review deductions and possible obligations

The attached `D301_REVIEW_DERIVATIONS.md` proves a stronger review deduction: on A, every placement anywhere inside the same fixed quota blocks fails, not only the frozen endpoint modes. It also states a general high-weight actual-incidence lemma and a general ordered-block obstruction. These are separate review deductions, not retroactive edits to the D301 frozen record. The parent independently checked the core-A extension and the general lemmas before reliance.

The resulting mathematical obligation is broader than adding endpoint modes. A future selector must change an assumption responsible for the obstruction: placement ranges, core order, block organization, or the actual zero/high sites. It must still supply joint residual allocation independently. Checking more necessary high-weight conditions can guide such selection, but cannot alone become the missing supplier theorem.

If a transfer route is considered, the important issue is availability and renewal from an independently supplied source, with exact original reconstruction and structural coverage. The midpoint/pair-transfer identities alone do not establish those obligations. Fixed-core restrictions and fixed resource palettes must be challenged before claiming arbitrary independent quota transport. No successor is selected or launched by this report.

## Final recommendation

**ACCEPT the exact mathematical D301 closeout, led by the unbounded core-A frozen-selector obstruction. KEEP all finite exploratory outcomes provisional and all broader ordinary and structural gaps open.** No mathematical correction or computational replay is required for that acceptance. Preserve the independence qualification for this reviewer's inherited Stage 1 contributions and rely on the parent/separate review for those portions. Final Director disposition, repository synchronization and next-action selection remain outside this reviewer report.
