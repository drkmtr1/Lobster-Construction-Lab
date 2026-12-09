# Retained findings and project dispositions

This file owns scientific findings. See the [preceding detailed audit](../references/MDL_General_Construction_Review_2026-11-20.md) for broader explanations and pinned primary links, and [source provenance](../references/upstream/MANIFEST.json) for exact excerpt identities. Upstream mathematical reviews are retained reviews, not a claim of human peer review or formal certification.

## 1. Construction assets retained from MDL

| Finding | Actual useful result | Limitation / implementation disposition |
|---|---|---|
| [N33](../references/upstream/mdl/N033_retained_record.md) | Explicit label formula for every parameter in a fixed family (h>=8), with a complete difference inventory | A real infinite construction; restricted topology, not a universal lobster formula. Preserved as reference, not reimplemented in v0.1 |
| [N68](../references/upstream/mdl/N068_retained_record.md), [N69](../references/upstream/mdl/N069_retained_record.md), [N70](../references/upstream/mdl/N070_retained_record.md) | Fresh-label and patch/tile constructions, including success on a family obstructing an earlier model | Shows why a failed fixed labeling model should be redesigned rather than mistaken for a nongraceful target |
| [N107](../references/upstream/mdl/N107_retained_record.md) | Independent compatible-input supply under paired-profile restrictions, with explicit allocation/permutation machinery | Arbitrary unpaired profiles remain outside the supplied domain; retained reference |
| [N121](../references/upstream/mdl/N121_retained_record.md) | Arbitrary-length unequal-factor composition with all positive odd terminal sizes, odd first branch degree and even later branch degrees in its stated domain | Genuine independently supplied composition, with parity assumptions and known-source overlap |
| [N135](../references/upstream/mdl/N135_retained_record.md), [N141](../references/upstream/mdl/N141_retained_record.md) | Exact binary recurrence/capacity criterion and assignment within a restricted loop model | Model-specific finite state, not lossless finite compression of all lobster states |
| [N145](../references/upstream/mdl/N145_retained_record.md) | Paired unequal-order composition with two actual ports | Pairing and correct physical interfaces are required |
| [R226](../references/upstream/mdl/N226_R226_two_host_completion.md) | Exact constructive two-host leaf completion through balanced difference components, reflected pairs and host quotas | Implemented. Core labels and the original residual palettes are inputs; fixed-core failure is restricted |
| [R232](../references/upstream/mdl/N232_R232_joint_allocation.md) | Joint completion under reserved palette partitions, forest, parity and capacity conditions | Coordinates several consumers; does not independently supply a general successful palette partition. Preserved, not implemented |
| [R241](../references/upstream/mdl/N241_relational_ports.md), [R246](../references/upstream/mdl/N246_reconstruction_and_count_correction.md) | Reusable relational ports, independently supplied modules and actual-leaf attachments under exact compatibility | Useful alternative composition route; alpha/design/domain conditions remain. Preserved, not implemented |
| [R243](../references/upstream/mdl/N243_fixed_leaf_connectors.md) | Fixed-leaf connectors and exact offset ranges | Connector insertion changes the target; any application must reconstruct the original target separately |
| [R244](../references/upstream/mdl/N244_contraction_corrections.md), [R248](../references/upstream/mdl/N248_component_palette_reflection.md) | Conditional reconstruction and palette-preserving source transformations | Require an appropriate source and a reachability/reconstruction argument; no universal target supply |
| [N240](../references/upstream/mdl/N240_resource_algebra_counting.md) and exact recurrence | Exact named graceful-labeling count using label/difference resource exclusion | The new DFS/DP evaluate finite instances. General positivity and useful universal state compression remain unproved here |

## 2. Construction assets retained from Bounded Search

The [mathematical specification](../references/upstream/bounded/MATHEMATICS.md.archive.md), [lemmas](../references/upstream/bounded/research__LEMMAS.md.archive.md), [hypotheses](../references/upstream/bounded/research__HYPOTHESES.md.archive.md) and [proof/review sources](../references/upstream/README.md) preserve exact domains.

- **L007:** independently supplies an equal-branch cluster and its terminal next edge for `q,r>=1,z>=0`; no later suffix is supplied. Implemented.
- **L010:** a one-branched-section high-label construction with an explicit sufficient budget and a caterpillar suffix. Implemented.
- **H010:** a denser branch-interval placement under its sum and direct-leaf conditions, returning the actual endpoint interval for a caterpillar suffix. Implemented.
- **Caterpillar interval consumer:** consumes a supplied interval from an actual endpoint. Implemented, including singleton and path cases.

The previous finite P004 campaign's 680 fixed-prefix cases, 160 successful joint completions and 520 failures describe that archived scope; they are not a census of all lobsters or isomorphism classes. No old campaign was resumed. Failures and adopted corrections are preserved in `FAILED_HYPOTHESES.md` and the archived counterexample ledger.

## 3. B2-BASELINE-COMP: reviewed project corollary

**Disposition: adopted as a restricted project baseline.** Independent reasoning roles recalculated the composition of two one-positive-branch L010 prefixes. For arbitrary `q,r,K>=1`, let `K1=r+z1+K+2`; require `z1>=K+1` and `z0>=K1+1`. Reflection of the second local labeling returns

\[
R=[K_1-K+1,K_1],\quad D=[1,K],\quad f(s:2)=K_1-K.
\]

The exact remaining K-edge path has an explicit endpoint-interval completion. `two_section_padded` implements this from parameters with no whole-solution search. Its independent tests check complete and partial certificates, domain boundaries and larger branch sizes beyond the generic H010 bound. The proof calculation is in `PROOF_OBLIGATIONS.md`.

This is a derived use of retained formulas, not a new upstream statement, a formalized proof or a historical novelty claim. The real next gap is a useful smaller-budget domain or broader repeatable interface.

## 4. B2-BALANCED-SUPPLY: independent zero-padding family

**Disposition: adopted as a reviewed project construction.** For every integer `t,K>=1`, set `q=r=t,z0=z1=0` and `m=2t+K+4`. Label the seven vertex roles (with t leaves in each leaf group) by

```text
s:0 = m                         b:0:0 = 0
l:0:0:j = K+t+4+j               for j=0,...,t-1
s:1 = t+1                       b:1:0 = K+t+3
l:1:0:j = j+1                   for j=0,...,t-1
s:2 = K+t+2
```

These are explicit formulas from the parameters. They use labels `0..t+1` and `K+t+2..m`; their actual edge differences partition `K+1..m`. The unused label interval is `[t+2,K+t+1]`, unused differences are `1..K`, and actual port `s:2` is labeled one above the interval. The endpoint path consumer finishes the original target.

Two separate reasoning roles checked the symbolic label/edge partitions. `two_section_balanced(t,K)` implements the rule and `two_section_unit(K)` is its t=1 specialization. The full proof, exact domain and source-overlap caution are in [B2_BALANCED_SUPPLIER.md](B2_BALANCED_SUPPLIER.md). This supplies a genuine parameterized zero-padding interface, rather than only finite extraction. No historical novelty, formal proof-assistant check or universal lobster result is claimed. The next selected question is the unequal pair (1,2), specified in `NEXT_TASK.md`.

## 5. B2-UNEQUAL-SEED-001: exhausted restricted negative

**Disposition: ACCEPT — independently reviewed restricted negative at revision `2cfb2df`; see [Codex acceptance review](B2_CODEX_ACCEPTANCE_REVIEW.md) and D018.** The named eight-vertex prefix `[[1],[2],[]]` (the seven actual edges listed in [B2_UNEQUAL_SEED.md](B2_UNEQUAL_SEED.md) section 1), subject to exactly the declared restrictions — A-side `s:1,b:0:0,l:1:0:0,l:1:0:1` bijectively labeled `0..3`, B-side `s:0,b:1:0,l:0:0:0,s:2` bijectively labeled `4..7`, physical port pin `h(s:2)=4`, and no further root pin, complement quotient, symmetry assumption or automorphism quotient — **has no graceful labeling**.

The proposed analytic obstruction is correct in every step: difference 1 forces `h(s:1)=3`; the sum identity `a+2b−x=18` admits only `(a,b,x) ∈ {(5,7,1),(6,7,2),(7,6,1)}`; in all six resulting assignments difference 4 is duplicated on at least two actual original edges (three times in the third triple). The declared bounded DFS (65 nodes of the 10,000 cap) and the independent direct permutation oracle (5,040/5,040 permutations, 144 domain-admissible, 0 graceful) both exhausted the declared scope with 0 solutions on the same original graph digest. A separate reviewer subagent challenge confirmed every step; two minor reporting omissions in the record's step 5 were corrected (both strengthen the obstruction).

Scope: this falsifies exactly this alpha/physical-port template. It is not a nongracefulness certificate for the unrestricted eight-vertex tree, for any other restriction set, or for the unequal B2 family at any K. The all-K high-side-shift transport is retained as a conditional identity only (its antecedent is false) and discharges no P07 obligation. Failure-ledger entry: F-UNEQUAL-SEED; decision: D015; full record: [B2_UNEQUAL_SEED.md](B2_UNEQUAL_SEED.md).

## 6. B2-INTERFACE-OBSTRUCTION: the all-K adjacent-port interface is impossible for K>=6

**Disposition: ACCEPT — independently reviewed scoped interface obstruction at revision `2cfb2df`; see [Codex acceptance review](B2_CODEX_ACCEPTANCE_REVIEW.md) and D018.** For `q=1`, `r=2`, `z0=z1=0` and every integer `K>=6`, the exact eight-vertex prefix through `s:2` of the B2-P1 tree (profile `[[1],[2]]+[[]]*(K+1)`, the seven original edges of [B2_UNEQUAL_SEED.md](B2_UNEQUAL_SEED.md) section 1) admits **no** injective labeling in the final alphabet `0..K+7` with unused labels exactly `[ell,ell+K-1]`, prefix-edge differences exactly `K+1..K+7` (equivalently unused differences `1..K`), and physical port `f(s:2)=ell+K` or `f(s:2)=ell-1`, for any `ell` and either side. No alpha condition is assumed and no root label is pinned.

Argument in outline (full proof with scope in [B2_INTERFACE_OBSTRUCTION.md](B2_INTERFACE_OBSTRUCTION.md)): the maximum difference `K+7` forces labels `0` and `K+7` into the prefix, giving `1<=ell<=7`; the assigned labels are therefore two blocks `0..ell-1` and `ell+K..K+7`, each of span at most six; for `K>=6` every prefix edge must cross between the blocks; the connected prefix's `4/4` bipartition forces `ell=4`; subtracting `K` from the high block yields a graceful alpha labeling of the original seed graph; the above-side port becomes exactly the forbidden p=4 seed, and the below-side port becomes, after complementing labels by `7-g`, the same forbidden seed (a proof map, not a counting quotient). Both sides are impossible.

Scope limits: the threshold 6 is sufficient, not claimed sharp; `K=1` is feasible at `ell=1`, above, by the preserved pilot; `K=2..5` are not adjudicated here; this is an obstruction to the particular returned interface at the exact prefix — not a nongracefulness proof for the full tree, for any other family, or for any other restriction set; the balanced `q=r` supplier and the padded construction (different parameter domains) are unaffected. Provenance: new deduction of an independent external acceptance review of checkpoint `0f0a39c` (pack `LCL_B2_Independent_Review_2026-11-21`, custody at `evidence/reviews/B2_UNEQUAL_SEED_001/`), challenged there by two separate reasoning agents and independently re-derived step by step by the integrating session. Failure-ledger entry F-INTERFACE-K6; decision D016.

## 7. B2-NONADJACENT-CONSUMER-001: conditional path completion

**Disposition: ACCEPT — separate proof and implementation review.** For every integer `K>=2` and integer `ell`, a valid supplied prefix with actual port `s:2=ell+K+1`, unused labels `[ell,ell+K-1]`, unused differences `1..K` and the exact original K-edge path from `s:2` can be completed without changing the prefix. The K−3 recurrence, induction, physical requirements and independent reviewer disposition are in [B2_NONADJACENT_CONSUMER.md](B2_NONADJACENT_CONSUMER.md). For K=1 the sole edge would have difference 2, so this particular interface cannot be consumed.

The separate helper `lcl.consumers.complete_nonadjacent_path` validates the caller-supplied original graph, prefix and exact path, and the unchanged certificate verifier checks the complete result. `interval_boundary` remains the adjacent-port predicate. This consumer is not itself an independent supplier; the separate port-5 seed and supplier are recorded in the next finding. No historical novelty, formal verification or universal-lobster claim is made. Decision D019; finite regression and reviewer receipts: `evidence/validation/B2_NONADJACENT_CONSUMER_001/`.

## 8. B2-NONADJACENT-SEED-P5-001: explicit unequal-family supply

**Disposition: ACCEPT — explicit independent supplier for `q=1,r=2,z0=z1=0` and all integer `K>=2`.** One bounded first-witness DFS found the fixed alpha seed on the original eight-vertex prefix with physical port `s:2=5`; separate original-graph, domain and edge checks verified it. The result is SAT, not exhausted, exact count unknown, lower bound 1; 144 is the total number of domain-admissible named assignments, not the number tested. Fixing the verified finite seed and shifting its high-side labels by K gives direct prefix formulas, exact inventories `[4,K+3]` and `1..K`, and physical port `K+5`; the accepted nonadjacent path consumer completes the original target for all K>=2 without a solver input. The complete proof, exact labels, reduction and reviewers are in [B2_NONADJACENT_SEED_P5.md](B2_NONADJACENT_SEED_P5.md), with preserved run and verification in `evidence/runs/b2-nonadjacent-seed-p5-001-20261121-dfs/`. Decision D020.

For K>=6 the precise nonadjacent interface forces `ell=4` and compresses on original named incidences to a port-5 alpha seed of the declared type; conversely the displayed fixed witness supplies the interface for all K>=2. The separate existing K=1 adjacent-port witness remains a finite checked result, not a new K=1 constructor. Together these establish gracefulness of this exact family for all positive K. The adjacent-port obstruction and p=4 negative are unaffected. The p=5 result alone did not address other unequal profiles; the separate construction in §9 extends the zero-padding domain. The broader lobster problem remains open; no novelty claim or p=6/7 search is made.

## 9. B2-UNPADDED-ALL-QR-001: explicit two-section supply

**Disposition: ACCEPT — independently supplied zero-padding prefix for every integer `q,r>=1`, `K>=2`.** On the exact named profile `[[q],[r]]+[[]]*(K+1)`, the explicit formula in [B2_UNPADDED_ALL_QR.md](B2_UNPADDED_ALL_QR.md) assigns prefix labels exactly `[0,r+1] ∪ [K+r+2,m]` and actual prefix-edge differences exactly `[K+1,m]`. It supplies unused labels `[r+2,K+r+1]`, unused differences `1..K`, and original physical port `s:2=K+r+3`; the accepted nonadjacent path consumer completes the original target without changing the prefix. The proof is symbolic, and the new parameterized implementation is `two_section_nonadjacent`. Decision D021; targeted original-target evidence: `evidence/validation/B2_UNPADDED_ALL_QR_001/`.

The `(q,r)=(1,2)` prefix is exactly the earlier p=5 construction. For `q=r` the existing balanced supplier covers the same graph family with a different adjacent-port labeling and also covers K=1; the padded L010 composition needs direct leaves and does not apply here. This result expands the project’s supplied zero-padding parameter domain but makes no historical novelty or universal-lobster claim. K=1 is outside this formula/consumer theorem; no K=1 search was run in this task. An independently supplied prefix and actual path are the stated construction, not a general branched-suffix or repeatable-transition theorem.

## B2-UNPADDED-K1-001: R241 singleton completion and combined coverage

**Disposition: ACCEPT** after separate AI mathematical and implementation reviews. For every integer `q,r>=1`, the explicit labeling in [B2_UNPADDED_K1.md](B2_UNPADDED_K1.md) gracefully labels the original `[[q],[r],[],[]]` target, with `m=q+r+5`. Its prefix excluding `s:3` leaves `R={q+4}`, `D={q+3}`, and physical port `s:2=1`; the actual final edge consumes exactly these singleton resources. It is an explicit corollary of retained R241 binary composition and the R212-B module, with the original edge `s:0--s:1` as connector. The previously accepted K>=2 construction uses instead `R=[r+2,K+r+1]`, `D=1..K`, and port `s:2=K+r+3`. By cases, the exact unpadded profile `[[q],[r]]+[[]]*(K+1)` is graceful for all positive integer `q,r,K`. This is ordinary-family coverage, not a common prescribed-boundary theorem, historical novelty, human review or formal verification. The adjacent-port P04/P05/P08 obligations and previous scoped obstructions remain unchanged. Decision D022; 12 prescribed original-target certificates and an audit of those same certificates are preserved under `evidence/validation/B2_UNPADDED_K1_001/`.

## B3-UNPADDED-QGE-R-001: reviewed three-section supplier

**Disposition: ACCEPT**, after separate AI mathematical and implementation reviews, for integers `q>=r>=1`, `t>=1`, `K>=2`, zero padding, and exactly `[[q],[r],[t]]+[[]]*(K+1)`. The explicit named prefix in [B3_UNPADDED_QGE_R.md](B3_UNPADDED_QGE_R.md) uses original-edge differences `[K+1,m]` and leaves `R=[a,a+K-1]`, `D=[1,K]`, physical `s:3=a+K+1`, where `a=q+t+3`. The accepted recurrence completes the original path from `s:3` without changing the prefix. The proof is a project corollary of retained R241 and L008 plus a directly proved left-component supplier; no historical novelty is claimed. The separate B3 constructor applies the sequence to `s:3`; it does not broaden the existing B2 fixed-`s:2` helper. Decision D023; 12 original-target cases and a separate audit of those same certificates: `evidence/validation/B3_UNPADDED_QGE_R_001/`.

The domain `q<r` is outside this formula, not proved nongraceful. K=1 requires a different boundary; padding, extra branches, a fourth branched section and arbitrary repetition remain unproved here. Finite tests corroborate the symbolic proof. The earlier B2 resource contracts, scoped negatives and obstructions are unchanged; this review is not human peer review or formal verification.

## B3-UNPADDED-QLT-R-ADJACENT-001

**ACCEPT** for the exact zero-padding profile `[[q],[r],[t]]+[[]]*(K+1)` with integers `1<=q<r`, `1<=t<=q+1`, and `K>=1`. The independent prefix returns labels `[a,a+K-1]`, differences `1..K`, and adjacent port `s:3=a+K`, where `a=q+t+3`. The retained adjacent completion uses the original path, including its single edge for K=1. The proof applies R241 to the directly proved left component and the class-reversed L008 labeling. Separate AI mathematical and implementation reviews accepted the proof and implementation. The 12 original-target certificates and a separate arithmetic audit of those same 12 corroborate the proof. These reviews are at project AI review scope. See [proof](B3_UNPADDED_QLT_R_ADJACENT.md), [evidence](../evidence/validation/B3_UNPADDED_QLT_R_ADJACENT_001/README.md), and D024.

The prior q>=r, K>=2 branch retains the nonadjacent port `a+K+1`. The q<r region with `t>=q+2` lies outside the adjacent construction, with gracefulness unresolved by this result. Padding, extra positive branches, further sections and arbitrary repetition are separate duties. No historical novelty is claimed.

## B3-UNPADDED-QLT-R-LARGE-T-001

**ACCEPT** for the exact original zero-padding profile `[[q],[r],[t]]+[[]]*(K+1)` with integers `1<=q<r`, `r>=3`, `t>=q+2`, and `K>=2`. The direct parity seed has labels `0..M` and original prefix differences `1..M`, where `M=q+r+t+6`. Its high-side shift leaves unused labels `[a,a+K-1]`, differences `1..K`, and nonadjacent physical port `s:3=a+K+1`, where `a=q+t+3`. The retained recurrence completes the original path. Separate AI reviewers accepted the proof and implementation. The seed and full certificates were checked on 12 declared original targets, and a separate arithmetic audit passed on the same saved targets. See [proof](B3_UNPADDED_QLT_R_LARGE_T.md), [evidence](../evidence/validation/B3_UNPADDED_QLT_R_LARGE_T_001/README.md), and D025.

For K>=2, combining this domain with the earlier q>=r nonadjacent branch and the q<r, t<=q+1 adjacent branch leaves exactly `q=1,r=2,t>=3` outside the three suppliers. This is a coverage statement only. K=1 outside the adjacent domain, padding, added branches, further sections, and arbitrary repetition remain separate.

## B3-UNPADDED-Q1-R2-001 and the four-case corollary

**ACCEPT** for `q=1,r=2`, integers `t>=3,K>=2`, zero padding and the exact original profile `[[1],[2],[t]]+[[]]*(K+1)`. The seed assigns `0..M` and uses original prefix differences `1..M` with `M=t+9`. The fixed `t=1` prefix and the prescribed leaf extension at the least-high third center give a second derivation of the seed. The high-side shift supplies unused labels `[a,a+K-1]`, unused differences `1..K`, and nonadjacent physical port `s:3=a+K+1`, with `a=t+4`. The retained recurrence completes the original path. Separate AI reviewers accepted the proof and implementation. One base-prefix certificate is recorded separately from the 12 completed original targets and the audit of those same 12. See [proof](B3_UNPADDED_Q1_R2.md), [evidence](../evidence/validation/B3_UNPADDED_Q1_R2_001/README.md), and D026.

The four disjoint supplier domains exhaust positive integers `q,r,t` and `K>=2` on the original zero-padding profile `[[q],[r],[t]]+[[]]*(K+1)`. Select the first applicable constructor for `q>=r`, for `q<r,t<=q+1`, for `q<r,t>=q+2,r>=3`, or for the remaining `q=1,r=2,t>=3`. This proves ordinary gracefulness for the exact family. Each branch retains its own resource contract and consumer. Remaining K=1 cases outside the adjacent domain, padding, multiple positive branches per section, further sections, and arbitrary repetition require separate results.

## B3-UNPADDED-K1-001 and the all-K corollary

**ACCEPT** for all positive integers `q,r,t` on the exact original zero-padding profile `[[q],[r],[t],[],[]]`. The named formula gives an alpha graceful labeling. The prefix supplies `R={q+2}`, `D={t+3}`, and physical `s:3=q+t+5`, and the original `s:3--s:4` edge consumes the singleton resources. The proof is a project corollary of retained R241 and L008 with a directly proved left component and an explicitly proved last-vertex extension of the right component. Separate AI reviewers accepted the mathematics and implementation. [Proof](B3_UNPADDED_K1.md) · [Validation](../evidence/validation/B3_UNPADDED_K1_001/README.md) · D027

For every positive integer `q,r,t,K`, the exact original unpadded profile `[[q],[r],[t]]+[[]]*(K+1)` admits a graceful labeling. Select the direct singleton for K=1 and the accepted four-case rule for K>=2. The branches retain distinct resource contracts and consumers, including the earlier adjacent branch on its original domain. This corollary establishes ordinary gracefulness for the stated family. Padding, multiple positive branches per section, further sections, and arbitrary repetition remain separate.

## B4-UNPADDED-UNIT-001

**ACCEPT** for the exact original `[[1],[1],[1],[1]]+[[]]*(K+1)` profile with integer K>=1, excluding booleans. A fixed R241 seed with a directly proved left component and class-reflected L008 right component supplies the shifted prefix. Its unused labels and differences are `[6,K+5]` and `1..K`, with the actual above-side adjacent port `s:4=K+6`. The retained consumer completes the named path. The full labeling is alpha with low-class size `6+(K+1)//2`. Separate AI reviewers accepted the proof and implementation. Evidence includes one separate fixed seed and 12 completed targets, audited on those same saved targets. Other branch sizes on four sections, padding, extra branches, further sections and arbitrary repetition remain separate proof duties. [Proof](B4_UNPADDED_UNIT.md) · [Validation](../evidence/validation/B4_UNPADDED_UNIT_001/README.md) · D028

## 10. Finite validation and current literature

The authoritative executed results are in `evidence/validation/VALIDATION_REPORT.md` and its linked JSON records. Positive witnesses are bound to original graphs and requested restrictions. Count controls and the four B2 pairs have only their stated finite meaning. They do not prove a new supplier family.

The [current literature note](../docs/LITERATURE_UPDATE.md) records the author-posted subcubic Lean archive, almost-graceful asymptotics and graceful supertree construction with their exact inspection limits. All three small pilot profiles fall within the subcubic archive's stated ordinary-gracefulness scope; the prescribed interval/port condition is an additional question. The source was inspected, not locally rebuilt in Lean. No exhaustive worldwide novelty or status audit is claimed.

## 11. Promotion criteria

New findings must name their quantifiers/domain, independent inputs, unchanged original topology, returned physical interface, proof/verification evidence, applicable sources and remaining dependencies. Universal coverage requires a coverage and termination argument, not a large finite record. Keep unproved candidate statements in proof obligations and preserve failed attempts in the failure ledger.

## B4-UNPADDED-111T-001

**ACCEPT** for the exact zero-padding profile `[[1],[1],[1],[t]]+[[]]*(K+1)`
with integers `t>=2,K>=1`, excluding booleans. At K=1 the direct singleton
uses `R={4}`, `D={t+3}`, and `s:4=t+7`; the complete labeling is alpha
with low-class size t+6. For K>=2 set a=t+5. The shifted seed supplies
`R=[a,a+K-1]` and `D=[1,K]` at physical `s:4=a+K+1`. The retained
nonadjacent consumer completes the original path. The full K>=2 claim is
ordinary gracefulness. The R241 and L008 derivations use the actual
`s:2--s:3` join with two directly verified left components. The unit
route retains its adjacent contract and alpha conclusion for t=1, giving
ordinary-gracefulness coverage for all positive t,K on this exact profile.
Separate AI mathematical and implementation reviews accepted. There are
12 completed original targets and an audit of those same 12, with two
left-component certificates counted separately. [Proof](B4_UNPADDED_111T.md)
· [Validation](../evidence/validation/B4_UNPADDED_111T_001/README.md) · D029

## B4-UNPADDED-1121-001

**ACCEPT** for the exact unpadded `[[1],[1],[2],[1]]+[[]]*(K+1)` profile
with integer K>=1, excluding booleans. An explicit extension of the
B4-111T left component puts `l:2:0:1` at the original `b:2:0`.
R241 restores the original `s:2--s:3` edge to the reflected L008
right component and yields a 14-vertex seed with low-class size 6.
Shifting its eight highs leaves `R=[6,K+5]`, `D=[1,K]`, and actual
`s:4=K+6`. The adjacent consumer labels the original suffix and the
complete alpha low-class size is `6+(K+1)//2`. Separate AI
mathematical and implementation reviews accepted. The 12 original
targets passed and their same-certificate audit passed. The left
component and the fixed seed each have a separate certificate.
[Proof](B4_UNPADDED_1121.md) · [Validation](../evidence/validation/B4_UNPADDED_1121_001/README.md) · D030

## B4-UNPADDED-1211-001

**ACCEPT** for the exact zero-padding `[[1],[2],[1],[1]]+[[]]*(K+1)`
profile for integer K>=1, excluding booleans. Two within-class
exchanges and a prescribed leaf at `b:1:0` supply the left component
with exit offset one. R241 restores the original `s:2--s:3` edge
to reflected L008, producing the 14-vertex seed with low-class size
7. Shifting its highs supplies `R=[7,K+6]`, `D=[1,K]` and actual
`s:4=K+7`. The retained adjacent completion gives a full alpha
low-class size `7+(K+1)//2`. Separate AI reviews accepted. The 12
completed certificates and their same-target audit passed. The
relabeled and expanded components and the fixed seed have separate
certificates. [Proof](B4_UNPADDED_1211.md) · [Validation](../evidence/validation/B4_UNPADDED_1211_001/README.md) · D031

## B4-UNPADDED-2111-001

**ACCEPT** for integer K>=1, excluding booleans, on the exact
ordered zero-padding profile `[[2],[1],[1],[1]]+[[]]*(K+1)`.
Extending the fixed R241/L008 unit skeleton at physical `b:0:0=0`
adds the edge to `l:0:0:1=13` and leaves both port identities
intact. The shifted prefix distinguishes root label m-1 and
new leaf label m. It supplies `R=[6,K+5]`, `D=[1,K]`, and physical
`s:4=K+6`. The retained adjacent consumer gives an alpha completion
with low-class size `6+(K+1)//2` and cutoff one less. Separate AI
reviews accepted. The 12 original targets, their same-certificate
audit and one separate fixed seed certificate passed.
[Proof](B4_UNPADDED_2111.md) · [Validation](../evidence/validation/B4_UNPADDED_2111_001/README.md) · D032

## Conditional zero-port extension and B4-UNPADDED-3111-001

**ACCEPT.** From an independently supplied witnessed alpha state
A(n,p0;0,y), any finite number h>=0 of prescribed fresh leaves may
be appended at the same physical label-zero port, preserving old
labels, both ports, offsets and the witness. Their labels and new
differences are n..n+h-1. The high-side shift reserves the two
path inventories. Adjacent completion applies at y=0 on the
actual original K-edge path and gives low-class size p0+ceil(K/2).

From the retained unit seed this proves the exact zero-padding
`[[q],[1],[1],[1]]+[[]]*(K+1)` family alpha graceful for all integers
q,K>=1, with p0=6 and actual port s:4=K+6 after the shift.
The general-q result is symbolic. The only new executable route
is the exact q=3 construction, `four_section_3111(K)`, for integers
K>=1 excluding booleans. The 12 declared targets, audit of those same
certificates, and one separately recorded seed passed. Separate
AI mathematics and implementation reviews accepted.
[Lemma and corollary](ALPHA_ZERO_PORT_LEAF_EXTENSION.md) ·
[3111 proof](B4_UNPADDED_3111.md) · [Validation](../evidence/validation/B4_UNPADDED_3111_001/README.md) · D033

## Conditional minimum-high extension and B4-UNPADDED-1311-001

**ACCEPT.** For a supplied witnessed alpha state A(n,p;x,y), prescribed
fresh leaves at the same actual minimum-high host within one edge of
the witness give A(n+h,p+h;x,y) for each integer h>=0. The ports and
witness are preserved, including under finite ordered batches.
The h=1 insertion appears in the retained 1211 left component.

Minimum-high extension in the left component before R241 and
zero-port extension at the returned first center after composition
prove alpha gracefulness of `[[q],[r],[1],[1]]+[[]]*(K+1)` for
all positive integers q,r,K. The actual adjacent port is
`s:4=K+r+5` and completed low-class size is r+5+ceil(K/2).
New executable coverage is only `four_section_1311(K)` for
positive integer K, excluding booleans. Twelve original targets
and their same-certificate audit passed. One expanded left component
and one fixed prefix seed passed separately. Separate AI reviews accepted.
[Proofs](ALPHA_MINIMUM_HIGH_LEAF_EXTENSION.md) · [1311 proof](B4_UNPADDED_1311.md)
· [Validation](../evidence/validation/B4_UNPADDED_1311_001/README.md) · D034

## Conditional upper-block insertion and B4-UNPADDED-QR21-001

**ACCEPT.** At a supplied label-one host within one edge of the
witness, the upper-block insertion preserves both ports and their
offsets. It requires all incident differences on the selected
high block to be [c-1,n-1] with multiplicity one. After h prescribed
additions the threshold is c+h, selecting the same physical block with
the updated complete incident multiset. This gives finite same-host
closure with the extra predicate retained.

The original relabeled nine-vertex left graph supplies the
predicate at c=7. Upper-block growth, minimum-high extension,
the original R241/L008 join and zero-port extension in that order
prove the exact unpadded `[[q],[r],[t],[1]]+[[]]*(K+1)` family
alpha graceful for positive integers q,r,t,K. Completed low-class
size is r+5+ceil(K/2). Only the t=2 route
`four_section_qr21(q,r,K)` was added and finitely validated.
All 12 declared targets, their same-certificate audit, and three
separate auxiliary certificates passed. Separate AI reviews accepted.
[Insertion and symbolic proof](ALPHA_UPPER_BLOCK_LEAF_INSERTION.md)
· [QR21 proof](B4_UNPADDED_QR21.md) · [Validation](../evidence/validation/B4_UNPADDED_QR21_001/README.md) · D035

## B4-FOURTH-2-SUPPLY-001

**ACCEPT.** With low entrance s:3=1 the exact five-vertex right
component cannot supply either allowed high exit. States
A(5,3;2,0) and A(5,3;0,1) exist on the same original graph.
The retained left exit offset one is incompatible with this
right component under the unchanged R241 rule.

The direct witnessed A(14,7;1,0) seed supplies the complete
upper-block predicate at c=12. Prescribed first leaves at the
label-one center preserve that predicate and port offsets.
The original adjacent suffix gives alpha gracefulness for
`[[q],[1],[1],[2]]+[[]]*(K+1)` for positive integers q,K.
The only new executable route is `four_section_q112(q,K)`.
Twelve original certificates and their same-target audit
passed, with one separate 14-vertex seed in the completed run.

The four restricted first-witness DFS queries on the exact
1212 and 1122 prefixes each found a verified finite candidate.
There are two above-side offsets per target and no exact solution
counts. These diagnostics leave arbitrary (q,r,t,2) supply open.
[Proof](B4_FOURTH_2_SUPPLY.md) · [Validation](../evidence/validation/B4_FOURTH_2_SUPPLY_001/README.md)
· [Diagnostics](../evidence/validation/B4_FOURTH_2_SUPPLY_001/DIAGNOSTICS.md) · D036

## B4-UNPADDED-QR12-001

**ACCEPT** the conditional lower-block insertion, including same-host
finite closure with fixed threshold and descending fresh-name
assignment. The full supplied incident multiset, physical ports
and witness are part of its hypotheses.

The explicit 1212 labeling and both incident predicates discharge
the initial hypotheses. Second-branch growth followed by first-branch
upper-block growth gives the exact ordered family
`[[q],[r],[1],[2]]+[[]]*(K+1)` for positive integers q,r,K,
using Q112 at r=1. Its adjacent s:4 consumes R=[r+6,K+r+5]
and D=[1,K], with completed alpha low size r+6+ceil(K/2).
Twelve declared completed targets and the same-target audit passed,
with one separate 1212 seed. Two separate AI reviews accepted the
corrected proof and implementation. General (q,r,t,2) remains open.
[Conditional rule](ALPHA_LOWER_BLOCK_LEAF_INSERTION.md)
· [Family proof](B4_UNPADDED_QR12.md)
· [Evidence](../evidence/validation/B4_UNPADDED_QR12_001/README.md) · D037

## B4-THIRD-ZERO-HOST-SEED-001

**ACCEPT** the fixed-low obstruction on the exact original
`[[1],[1],[t],[2],[]]` prefix for all integers t>=3 with the
retained seven named lows, the alpha cut, and adjacent physical
s:4=7. The other highs start free. The spectrum forces the root
and rules out difference M-2, where M=t+12.

**ACCEPT, conditional** the arithmetic of maximum-label leaf
extension at a supplied zero host within one edge of the actual
witness. The two physical ports and offsets are preserved whether
or not the host is the low port. Ordered batches agree pointwise.

**ACCEPT, restricted computation** the zero count for one
exhausted named 1122 alpha DFS at b:2:0=0 and s:4=7. All other
labels were free within their classes. The run visited 17,514
nodes without reaching a limit. The independent audit checked
the original, retained control and receipt. It added zero
queries. The query supplied no new seed, so there is no new
all-t,K theorem or direct completed target. Other suppliers
remain open.
[Proof and scope](B4_THIRD_ZERO_HOST_SEED.md)
· [Conditional extension](ALPHA_ZERO_HOST_LEAF_EXTENSION.md)
· [Evidence](../evidence/validation/B4_THIRD_ZERO_HOST_SEED_001/README.md) · D038

## B4-THIRD-ZERO-HOST-NONADJACENT-001

**ACCEPT** the fixed explicit 1122 seed and its original-edge
ledger. One exact first-witness DFS at b:2:0=0 and s:4=8
returned SAT after 2,368 nodes, with count null and lower bound
one. The normalized seed gives A(15,7;4,1) at physical
b:0:0 and s:4. Its zero host is distinct from its low port
and one edge from the supplied witness.

**ACCEPT** ordinary gracefulness for the exact original
`[[1],[1],[t],[2]]+[[]]*(K+1)` for integers t>=2,K>=2.
The zero-host extension, high shift and retained recurrence
use the actual s:4 path and both inventories. The K=2
suffix (10,8,7) rules out a blanket alpha claim. This exact
resource interface fails at K=1. The retained t=1 and
adjacent t=2 evidence keep their existing scope.

One retained control was rechecked. Four declared direct
targets passed and the independent audit of those same
four added zero targets or queries. Separate AI reviews
accepted. No public route was added.
[Proof and scope](B4_THIRD_ZERO_HOST_NONADJACENT.md)
· [Evidence](../evidence/validation/B4_THIRD_ZERO_HOST_NONADJACENT_001/README.md) · D039

## B4-THIRD-ZERO-HOST-K1-001

**ACCEPT** the single derived complete control on the original
`[[1],[1],[2],[2],[],[]]`. The retained adjacent prefix was
lifted by shifting its highs by one and assigning the actual
s:5=7. The control is graceful and has b:2:0=2.

**ACCEPT, conditional** the ordinary zero-host extension
arithmetic, including the named K=1 leaf formula 14+j and
singleton resource transport if a complete zero-host seed
is supplied. The alpha zero-host theorem keeps its own
hypotheses.

**INCOMPLETE** the only complete-target first-witness DFS
with sole pin b:2:0=0. It reached max_nodes at 100,000
nodes with no witness, no exhaustion and no exact count.
The control and receipt passed the arithmetic/custody audit.
It added zero targets or queries. Separate AI reviews
accepted this scope. The one full control certificate
represents one distinct parameter case. There is no
new seed, growth check or combined all-positive theorem.
[Proof and scope](B4_THIRD_ZERO_HOST_K1.md)
· [Evidence](../evidence/validation/B4_THIRD_ZERO_HOST_K1_001/README.md) · D040

## B4-THIRD-ZERO-HOST-K1-DIRECT-001

**ACCEPT** the exact terminal-maximum reduction, physical leaf
transport and reversible 13-vertex core lift. The explicit
supplier gives ordinary gracefulness on `[[1],[1],[t],[2],[],[]]`
for every positive integer t. The singleton is R={5}, D={6}
at s:4=11 and assigning original s:5=5 completes it. The path
(3,4,8) excludes an alpha threshold for this particular labeling.

**ACCEPT** the exhaustive ordinary-gracefulness case split
for `[[1],[1],[t],[2]]+[[]]*(K+1)` at all positive integers t,K.
Use the direct singleton for K=1, Q112 at q=1 for t=1,K>=2,
and the retained nonadjacent zero-host construction for t,K>=2.

One auxiliary core and four completed K=1 originals passed,
including t=2 counted once. The audit, same-target batch and
both separate AI reviews added zero targets or solver queries.
The historical original-bound DFS stays INCOMPLETE at the
node cap. This result is independent direct evidence.
[Proof and selector](B4_THIRD_ZERO_HOST_K1_DIRECT.md)
· [Evidence](../evidence/validation/B4_THIRD_ZERO_HOST_K1_DIRECT_001/README.md) · D041

## B4-UNPADDED-Q1T2-001

**ACCEPT** conditional general low-host upper-block insertion
with the full incident difference multiset [c-a,n-1].
It preserves the actual ports, witness and low size, and
returns threshold c+h and the corresponding full predicate.
Repeated batches in the same name order agree pointwise.

**ACCEPT** pointwise compatibility with growth at a distinct
supplied zero host. In the zero-first order the new zero
leaves join the selected set before the upper shift. In the
upper-first order they enter above the returned threshold.
The final named graphs, labels and incident spectrum agree.

**ACCEPT** ordinary gracefulness of the exact original
`[[q],[1],[t],[2]]+[[]]*(K+1)` for exact integers q>=1,t>=2,K>=2.
The normalized state is A(q+t+12,7;4,1), with threshold q+8
and selected spectrum [q+4,q+t+11]. Its high shift supplies
R=[7,K+6], D=[1,K] at physical s:4=K+8. The actual path
uses the retained recurrence. The K=1 interface restriction
and K=2 alpha-threshold counterexample continue to apply.

Six new completed targets passed. One retained seed recheck,
one retained completed q=1 control and 12 domain rejections
are separate. The same-target comparisons, independent audit,
and two separate read-only AI reviews added zero targets or
solver queries. The historical K1 receipts remain INCOMPLETE.
[Insertion proof](ALPHA_UPPER_BLOCK_GENERAL_HOST.md)
· [Family proof](B4_UNPADDED_Q1T2.md)
· [Evidence](../evidence/validation/B4_UNPADDED_Q1T2_001/README.md) · D042

## B4-Q1T2-K1-ROOTED-CORE-001

**REJECT** the fixed retained q=1 labeling's one-leaf single-cut
template at b:0:0=3. Every candidate cut fails its necessary
crossing spectrum. Zero-host growth by fresh maxima is also
unavailable with the original s:2 pinned to the maximum, since
zero must be at a physical neighbor of s:2. These restrictions
leave other graceful relabelings available.

**ACCEPT** the explicit rooted core for each exact integer q>=2
on `[[q],[1],[],[2],[],[]]`. Relabel the retained topology, then
increase the labels of s:0 and s:2 by q-1. Prescribed first
leaves fill between the fixed labels and those two vertices.
The edge partition [1,8], [9,q+7], [q+8,q+11] realizes all
core differences and puts q+11 at the original s:2.

**ACCEPT** the translated core and zero third host for all exact
integers q,t>=2 at K=1 on `[[q],[1],[t],[2],[],[]]`. The
original final edge completes R={5}, D={1} at physical s:4=6
by s:5=5. The singleton difference is derived. With the retained
t=1, q=1 and K>=2 constructions, ordinary gracefulness now
holds on the exact (q,1,t,2) family for all positive q,t,K,
each case with its own interface. The new construction has no
alpha claim.

Four completed originals, three distinct auxiliary cores and
ten domain rejections passed. The same-record independent audit
and two read-only AI reviews added no cases. There were zero
solver queries and zero enumeration. The original historical
DFS remains INCOMPLETE.
[Proof and selector](B4_Q1T2_K1_ROOTED_CORE.md)
· [Evidence](../evidence/validation/B4_Q1T2_K1_ROOTED_CORE_001/README.md) · D043

## B4-UNPADDED-1R22-SUPPLIER-001

**REJECT** the second-center lower-block template on the two
saved 1122 diagnostic ledgers and the distinct third zero-host
ledger. Their complete selected incidence multisets fail for
every allowed threshold. The failure is specific to those
fixed labelings and that insertion premise.

**ACCEPT** the independently supplied normalized alpha state
A(r+14,r+6;r+4,1) on `[[1],[r],[2],[2],[]]` for every exact
integer r>=2. The explicit base puts the maximum at b:1:0 and
zero at its original terminal. Fixed-cut growth preserves the
single maximum incident edge at c=1 and moves the actual low
port to r+4. Finite insertion preserves all named incidences and
the actual witness, and keeps the exit at p+1 for p=r+6.

**ACCEPT** ordinary gracefulness for the exact full profile
`[[1],[r],[2],[2]]+[[]]*(K+1)` for integers r,K>=2. Raising
the normalized highs by K leaves R=[r+6,r+K+5], D=[1,K],
and physical s:4=r+K+7. The unchanged nonadjacent sequence
completes the original K-edge path. The K=1 case remains
outside this interface. The normalized alpha cut is not
claimed for the completed labels.

The four completed cases, three distinct prefixes, two retained
diagnostic rechecks and eight domain rejections passed. The
same-record audit and separate read-only AI reviews add zero
cases. No solver calls, labeling enumeration or production
changes occurred.
[Proof](B4_UNPADDED_1R22_SUPPLIER.md)
· [Evidence](../evidence/validation/B4_UNPADDED_1R22_SUPPLIER_001/README.md) · D044

## B4-1R22-K1-ROOTED-CORE-001

**ACCEPT** the explicit graceful labeling of the exact
`[[1],[],[2],[2],[],[]]` auxiliary core with s:1=0. Its
14 labels and 13 original weights fill their respective
alphabets. The derived s:4=8 and s:5=3 determine the
terminal weight 5.

**ACCEPT** the conditional rooted-core lift and its instantiation
for every exact integer r>=2 on `[[1],[r],[2],[2],[],[]]`.
Translate the rooted core by r, put the maximum r+14 on b:1:0,
and use zero and descending positive labels on the second
terminals. The original attachment has weight 14, followed
by [15,r+13] on nonzero terminals and r+14 on the zero edge.
The direct prefix leaves R={r+3}, D={5}, and actual s:4=r+8
on the sole original edge to s:5.

**ACCEPT** repeatable named second-branch growth and ordinary
gracefulness of the exact (1,r,2,2) family for all positive
integers r,K. Keep the retained r=1 constructions and the
r,K>=2 nonadjacent construction under their own interfaces.
The separate retained-prefix one-step high-shift restriction
keeps its original K=1 scope.

One core certificate and four completed cases passed the
unchanged checker and independent arithmetic audit. Four
invalid inputs were rejected. The same r=4 named comparison
adds zero cases. Separate read-only AI reviews accepted.
There were zero solver queries, computational enumeration
or historical search replays.
[Proof and selector](B4_1R22_K1_ROOTED_CORE.md)
· [Evidence](../evidence/validation/B4_1R22_K1_ROOTED_CORE_001/README.md) · D045

## B4-12T2-ZERO-HOST-SUPPLIER-001

**ACCEPT** the explicit 17-vertex alpha seed on
`[[1],[2],[3],[2],[]]` with Z=b:2:0 at zero. The physical
L=b:0:0 has label 1, U=s:4 has label 9, and the witness
passes through L and the whole prefix spine. The exact
seed state is A(17,8;1,1).

**ACCEPT** the retained zero-host lemma application for
exact integer t>=3, giving A(t+14,8;1,1) with all original
labels preserved and pointwise ordered-batch closure.
For exact t>=3,K>=2 the high shift leaves R=[8,K+7],
D=[1,K] and physical s:4=K+9. The nonadjacent numeric
path sequence proves ordinary gracefulness on the exact
ordered (1,2,t,2) family. Together with the separate
retained t=1 and t=2 interfaces this covers all positive
t at K>=2. The t>=3,K=1 case remains open.

**REJECT** the port-preserving upper-block premise only
on the specified retained 1222 ledger at the actual
third host. At c=14 the counts agree but the spectrum is
{8,12,13,14,15} instead of [11,15].

Three normalized prefixes, four completed targets, one
retained recheck and eight invalid-input probes passed.
The same-record audit, normalized batch comparison and
two separate read-only AI reviews added zero cases. No
solver queries, enumeration or historical replay occurred.
[Proof](B4_12T2_ZERO_HOST_SUPPLIER.md)
· [Evidence](../evidence/validation/B4_12T2_ZERO_HOST_SUPPLIER_001/README.md) · D046

## B4-12T2-K1-ROOTED-CORE-001

**ACCEPT** the conditional ordinary crossing-cut leaf insertion.
When the complete crossing spectrum is [b-c+1,m], raising
the upper labels by h and supplying the named leaves at the
upper host gives a graceful labeling. The raised cut retains
old crossing edges and adds precisely the new leaf edges.
Physical labels follow the actual shift, and ordered finite
batches agree pointwise.

**ACCEPT** the single insertion on the retained rooted core
`[[1],[1],[],[2],[],[]]`. Its six crossing edges at cut 2 use
[7,12]. Adding l:1:0:1 at label 2 yields the exact 14-vertex
`[[1],[2],[],[2],[],[]]` core with physical s:2=13 and
complete crossing spectrum [7,13] at cut 3. Counting all
upper incidences is rejected on the retained core.

**ACCEPT** the conditional and instantiated lift for integer
t>=3 at K=1 on the exact original `[[1],[2],[t],[2],[],[]]`.
The translated core and restored third branch leave R={6},
D={6} at physical s:4=12 and complete with s:5=6. Named
third-leaf growth preserves every earlier assignment. The
four-case selector with the retained branches proves ordinary
gracefulness of the exact (1,2,t,2) family for all positive
integers t,K.

One retained recheck, one new core and four completed
targets passed, with four invalid probes rejected. Both
read-only AI reviews accepted. The same-record audit and
t=5 batch comparison add zero cases. No solver, enumeration
or historical replay ran.
[Insertion lemma](ORDINARY_CUT_LEAF_INSERTION.md)
· [Lift and selector](B4_12T2_K1_ROOTED_CORE.md)
· [Evidence](../evidence/validation/B4_12T2_K1_ROOTED_CORE_001/README.md) · D047

## B4-1R32-MINIMUM-HIGH-SUPPLIER-001

**ACCEPT** the retained 1232 seed as a supplied
minimum-high instance at actual b:1:0=8, one edge from
the witness. Its third center stays zero. The extension
adds only the named second leaves, keeping the old lows
and shifting the old highs. At fixed third size three,
the normalized state is A(r+15,r+6;1,1) for exact integer
r>=3, with finite named batch closure at the same host.

**ACCEPT** the updated shift and original nonadjacent
path completion for exact r>=3,K>=2 on
`[[1],[r],[3],[2]]+[[]]*(K+1)`. The resources are
R=[r+6,r+K+5], D=[1,K] and physical s:4=r+K+7.
Together with the retained r=1 and r=2 routes this
gives ordinary gracefulness for the exact (1,r,3,2)
family over all positive r at K>=2. The r>=3,K=1
singleton is outside this route.

**REJECT** using the seed's cut 8 in the final shift.
That fixed transformation keeps the fresh edge weights
[1,r-2] assigned and violates the required inventories.

One retained recheck, three new normalized prefixes,
four completed targets and eight invalid-input probes
passed. The audit and same-prefix comparison add zero
cases. Separate read-only AI reviews accepted, with
zero solver calls, labeling enumeration or historical
search replays.
[Proof](B4_1R32_MINIMUM_HIGH_SUPPLIER.md)
· [Evidence](../evidence/validation/B4_1R32_MINIMUM_HIGH_SUPPLIER_001/README.md) · D048

## B4-1R32-K1-ROOTED-CORE-001

**ACCEPT** the ordinary core `[[1],[r],[],[2],[],[]]`
for exact integer r>=3, with physical s:2=r+11.
The retained 14-vertex core supplies the complete
crossing premise at cut 3. The new core returns cut
r+1 with crossings [7,r+11] and noncrossings [1,6].

**ACCEPT** the fixed-third-size-three lift and direct
K=1 singleton on `[[1],[r],[3],[2],[],[]]`. It leaves
R={r+4}, D={6} at physical s:4=r+10 and assigns
s:5=r+4 on the sole crossing edge. The full graceful
labeling returns cut r+2 with crossings [7,r+15]
and noncrossings [1,6]. Finite same-host growth on
the core and the full target agrees pointwise in either
order with the lift, including the prescribed leaf names.

**ACCEPT** the exact ordinary-gracefulness selector
for (1,r,3,2) over all positive integers r,K. The
retained r=1 and r=2 singletons and three K>=2
nonadjacent cases retain their own interfaces.
Simultaneous arbitrary second and third sizes remain open.

One retained core, three new cores, three completed targets
and four invalid-input probes passed. Same-record comparisons,
the audit and two read-only AI reviews added zero cases.
No solver, enumeration, replay or production edits.
[Proof](B4_1R32_K1_ROOTED_CORE.md)
· [Evidence](../evidence/validation/B4_1R32_K1_ROOTED_CORE_001/README.md) · D049

## B4-1RT2-TWO-HOST-COMPATIBILITY-001

**ACCEPT** conditional compatibility of minimum-high and zero-host
leaf growth on one supplied witnessed alpha state. Every finite
interleaving with prescribed names yields the same named labeling
and incidences and preserves both host predicates, actual ports,
offsets and witness.

**ACCEPT** A(r+t+12,r+6;1,1) on the exact normalized (1,r,t,2)
prefix for exact integers r>=3,t>=4, and ordinary original-path
completion for K>=2. The shifted prefix leaves R=[r+6,r+K+5]
and D=[1,K] at physical s:4=r+K+7. The disjoint selector gives
ordinary gracefulness of the exact family for all positive r,t
at K>=2. The K=1 corner r>=3,t>=4 requires separate supply.

**REJECT** extending the old third-terminal formula to index 3,
because it duplicates s:2. Use the proved piecewise formula.

Four retained normalized controls, three new normalized prefixes,
four new completed targets and twelve invalid-input probes passed.
Both separate AI reviews accepted. The same-record audit and five
route and subdivision comparisons add zero graph cases. No solver,
enumeration, historical replay or production change.
[Lemma](ALPHA_MINIMUM_HIGH_ZERO_HOST_COMPATIBILITY.md)
· [Family proof](B4_1RT2_TWO_HOST_COMPATIBILITY.md)
· [Evidence](../evidence/validation/B4_1RT2_TWO_HOST_COMPATIBILITY_001/README.md) · D050

## B4-1RT2-K1-DIRECT-SINGLETON-001

**ACCEPT** the direct singleton and ordinary gracefulness of
`[[1],[r],[t],[2],[],[]]` for exact integers r>=3,t>=4. The
independently supplied maximum-rooted core translates by one.
The restored third center is zero, its attachment has weight
r+12, and its terminal edges have weights [r+13,r+t+12].
The original s:4=r+10 leaves R={r+4}, D={6}, consumed by
s:5=r+4 on the sole unfinished edge.

**ACCEPT** finite named third growth and restricted ordinary
two-host compatibility on these completed states. At cut r+2
the full crossing and noncrossing spectra are [7,r+t+12] and
[1,6]. Second-host crossing-cut insertion and third zero-host
growth preserve both premises and agree pointwise under finite
interleavings with the prescribed leaf orders.

**ACCEPT** the seven-case selector for ordinary gracefulness of
the exact ordered (1,r,t,2) family for all positive integers r,t,K.
Its separate cases retain their own boundary contracts.

Three retained cores, one retained completed control and four
new completed targets passed, with eight pre-expansion domain
rejections and one wrong-digest rejection. Both read-only AI
reviews and the same-record audit accepted the bounded checks.
Batch comparisons and the adverse check add no graph cases. No
solver, enumeration or replay ran.
[Proof](B4_1RT2_K1_DIRECT_SINGLETON.md)
· [Evidence](../evidence/validation/B4_1RT2_K1_DIRECT_SINGLETON_001/README.md) · D051

## B4-1342-UPPER-BLOCK-OBSTRUCTION-001

**ACCEPT** the retained named alpha states and complete incidence
checks. With H=b:0:0=1 and U=s:4=10, the fixed 1342 thresholds
11..18 have selected-edge counts 13,10,8,7,6,5,4,1 against
required 9,8,7,6,5,4,3,2. The retained 1122 positive control
with H=4, U=8 and c=9 supplies the ten weights [5,14].

**ACCEPT** the necessary difference-sum condition. Every
affected original edge gains h and the new edges run from
c-1 through c+h-2. The excess sum is h*(s_c+c-20).
**REJECT** the exact fixed-ledger first-branch operation at
all permitted thresholds and every positive integer h.
Supply by another labeling or interface remains open.
The existing all-positive (1,r,t,2) theorem stays in scope.

Two retained rechecks and one new attempted original give
three distinct graph records. Eight one-leaf assignments on
the same original were correctly rejected. Five invalid
threshold values were rejected before evaluating incidences.
Independent audit and separate AI reviews added zero cases.
No solver, labeling enumeration or historical replay ran.
[Proof](B4_1342_FIXED_LEDGER_UPPER_BLOCK_OBSTRUCTION.md)
· [Evidence](../evidence/validation/B4_1342_UPPER_BLOCK_OBSTRUCTION_001/README.md) · D052

## B4-1342-ALL-LEDGER-PINNED-OBSTRUCTION-001

**ACCEPT A.** For any normalized graceful alpha labeling of
`[[1],[3],[4],[2],[]]` with low labels [0,8], high labels
[9,18] and b:0:0=1, b:2:0=0, s:4=10, the complete selected
edge count s_c differs from 20-c at every c=11..18.
The first two thresholds have minimum degrees 13 and 10.
At c>=13 equality would select degree-two s:0 and exclude
s:2. Descending from the maximum difference then forces
every selected high vertex to be a terminal at the pinned
zero. That contradicts selection of s:0.

**ACCEPT B.** The signed edge-sum defect h*(s_c+c-20) is
nonzero for every exact integer h>=1. **REJECT** the exact
prescribed port-preserving insertion throughout this pinned
class. The class contains the retained 1342 certificate.
This supersedes the proposed three-pin relabeling direction,
while preserving the separate fixed-ledger evidence and
the accepted all-positive (1,r,t,2) theorem.

The two retained originals, including the 1122 positive
spectrum [5,14], passed. The same-record audit verified
eight structural threshold cases and five guard rejections.
No new graphs, assignments, solver queries, labeling
enumeration or historical replay occurred.
[Proof](B4_1342_ALL_LEDGER_PINNED_OBSTRUCTION.md)
· [Evidence](../evidence/validation/B4_1342_ALL_LEDGER_PINNED_OBSTRUCTION_001/README.md) · D053

## B4-1342-RELAXED-HOST-SEED-001

**ACCEPT** the necessary structural prefilter and exact edge-band
equivalence. The degree excess is a, s:2 must be selected, and
unselected zero-neighbor labels fit below c-a with 10 unavailable.
The three checks exclude 33 of the 56 a=2..8,c=11..18 pairs.

**EXHAUSTED RESTRICTED NEGATIVE.** One exact task-local DFS
exhausted all 23 survivors and 68 named subsets on the original
1342 graph at b:2:0=0 and s:4=10, with low classes [0,8] and
high classes [9,18] and full selected spectrum [c-a,18].
It used 13,171 assignment nodes and 1.109 cooperative seconds
without hitting either cap. This is a reviewed implementation
exhaustion result for the exact predicate under those pins.
No witness exists within that scope. The prior label-one
obstruction and all-positive (1,r,t,2) construction are preserved.

Both retained controls rechecked, including [5,14] on 1122.
Ten invalid inputs were rejected before search. Two separate
AI reviews and the independent audit added no graph cases or
searches. With no seed, the conditional transport and the
two optional graph checks did not run.
[Prefilter proof](B4_1342_RELAXED_HOST_SEED.md)
· [Result and coverage](B4_1342_RELAXED_HOST_SEED_RESULT.md)
· [Evidence](../evidence/validation/B4_1342_RELAXED_HOST_SEED_001/README.md) · D054

## B4-1342-U9-STRUCTURAL-OBSTRUCTION-001

**ACCEPT** the analytic obstruction on exact named 1342 with
alpha labels [0,8] and [9,18], b:2:0=0, physical s:4=9,
host a=2..8 and c=10..18. The degree excess, forced labels
and zero-neighbor edges reduce 63 pairs to six unique named
selected sets. Each contradicts its required difference band.

**ACCEPT** that the operation requires the complete selected
spectrum [c-a,18] for every positive h, including a fresh band
extending above 18. **REJECT** the prescribed first-host
upper-block insertion throughout this exact domain. Alpha
existence without the insertion predicate remains outside the
proof. The all-positive (1,r,t,2) theorem remains accepted.

The two retained controls, all six residual cases and 15
invalid-input probes passed independent arithmetic audit.
There were zero new graphs, insertion attempts, solver
queries, graceful-labeling enumerations or historical replays.
[Proof](B4_1342_U9_STRUCTURAL_OBSTRUCTION.md)
· [Evidence](../evidence/validation/B4_1342_U9_STRUCTURAL_OBSTRUCTION_001/README.md) · D055

## B4-1342-U9-A1-ANALYTIC-CLOSEOUT-001

**ACCEPT Claims A and B.** For the exact named 1342 graceful
alpha domain with bands [0,8] and [9,18], physical b:2:0=0,
b:0:0=1 and s:4=9, the selected incidence count cannot be
20-c at any integer c=10..18. The first three thresholds
fail the degree bound. All later ones force s:0 and exclude
s:2, contradicting the descent through the original zero-host
differences. The necessary spectrum [c-1,18] therefore fails
and the prescribed operation fails for every positive batch.

The combined rejected domain has exact host labels a=1..8
at physical s:4=9 (analytic) and s:4=10 (analytic at a=1,
reviewed predicate exhaustion at a=2..8 with analytic batch
necessity). This disposition concerns the specified operation
and pins. The ordinary all-positive (1,r,t,2) construction
remains accepted.

Nine thresholds and both retained originals passed the
independent arithmetic audit and separate AI reviews. Zero
new profiles, queries, labeling enumeration or historical
replay. [Proof](B4_1342_U9_A1_ANALYTIC_CLOSEOUT.md)
· [Evidence](../evidence/validation/B4_1342_U9_A1_CLOSEOUT_001/README.md) · D056

## B4-JOINT-MAX-ROOTED-CORE-PILOT-001

**ACCEPT** the two retained comparison cores and their
complete original-edge ledgers. Neither fixed labeling
supplies one-leaf crossing-cut insertion at its other
physical branch center at any cut. **REJECT** those two
exact transfers. Their failure concerns the stated operation.

**INCOMPLETE** for the exact named `[[2],[2],[],[2],[],[]]`
core with sole pin s:2=14 and ordinary graceful differences.
The sole first-witness DFS stopped at max_nodes=100,000
after about 0.774 seconds, with no witness and no exhaustion.
The two possible zero neighbors s:1 and s:3 remained in the
query. Feasibility is open. The conditional t=2 lift and
joint-growth assessment were not activated.

The independent arithmetic audit checked three graph records
and added no query. No repeat or historical replay occurred.
[Proof](B4_JOINT_MAX_ROOTED_CORE_PILOT.md)
· [Evidence](../evidence/validation/B4_JOINT_MAX_ROOTED_CORE_PILOT_001/README.md) · D057

## B4-JOINT-22-DIRECT-LEDGER-001

**ACCEPT** the direct Case B ledger on the exact named
`[[2],[2],[],[2],[],[]]` core. It has physical s:2=14,
s:3=0, label bijection [0,14] and actual-edge spectrum [1,14].
**REJECT** the displayed Case A candidate, which repeats 2
and omits 6. Other Case A labelings remain open.

**ACCEPT** the ordinary all-positive-t lift for fixed
q=r=2,K=1. Translating by one and restoring the third
zero center separates the old [1,14], attachment 15,
and terminal weights [16,t+15]. The original prefix
uses physical s:4=8 with R={6}, D={2}, completed by
s:5=6. Arbitrary q,r supply and K>=2 remain separate.

Two retained cores, one joint core and one completed t=2
original passed the independent audit, including the two
candidate ledgers and an adverse digest rejection.
Zero solver queries or labeling enumeration nodes.
The previous DFS remains historically INCOMPLETE.
[Proof](B4_JOINT_22_DIRECT_LEDGER.md)
· [Evidence](../evidence/validation/B4_JOINT_22_DIRECT_LEDGER_001/README.md) · D058

## B4-JOINT-22-CUT-COMPAT-001

**ACCEPT** full first-center crossing tails at c=11,12,13
on the exact Case B ledger. The c=11 operation has a closed
named batch rule supplying `C(q,2)=[[q],[2],[],[2],[],[]]`
for every exact integer q>=2 with maximum q+12 at physical
s:2. Its zero-host lift at K=1 supplies the original
`[[q],[2],[t],[2],[],[]]` for every exact t>=1, with R={6},
D={2} and s:4=8. The final original edge uses label 6 and
weight 2.

**REJECT** the prescribed positive second-center cut
operation on the Case B seed and its c=11 one-leaf output.
The complete required crossing tail fails at every
applicable threshold. The result concerns these two fixed
ledgers and leaves joint compatibility and K>=2 open.

The audit records 49 full host/threshold ledgers, two
retained control certificates on one original, four new
originals and one adverse digest rejection. No search or
enumeration. [Proof](B4_JOINT_22_CUT_COMPAT.md)
· [Evidence](../evidence/validation/B4_JOINT_22_CUT_COMPAT_001/README.md) · D059

## B4-JOINT-23-MAX-ROOTED-CORE-001

**ACCEPT** an independent graceful ledger on the exact
named `[[2],[3],[],[2],[],[]]` core with physical s:2=15
and s:3=0. **REJECT** the specified Case A partial
allocation only. Its pending weight 7 requires the
nonadjacent centers labeled 4 and 11.

**ACCEPT** the K=1 lift for q=2,r=3 and every exact integer
t>=1. It gives R=D={4} at s:4=8 and consumes both on the
original s:4--s:5 by assigning s:5=4. **ACCEPT** first-host
cuts 6,12,13,14 on the new ledger and repeatable first
growth at c=12 with r=3 fixed. **REJECT** the specified
second-host operation on this exact ledger only.

The independent audit covers three new originals, two retained
positive controls, the preserved D059 negative, 34 host/cut
rows and one adverse digest rejection. No solver, enumeration
or replay. [Proof](B4_JOINT_23_MAX_ROOTED_CORE.md)
· [Evidence](../evidence/validation/B4_JOINT_23_MAX_ROOTED_CORE_001/README.md) · D060

## B4-JOINT-SECOND-CENTER-CUT-READY-22-001

**ACCEPT** an independent alternative ledger on exact
C(2,2), with s:2=14, s:1=0 and second center b:1:0=2.
Exactly cut 13 supplies the complete tail [11,14] at
this host. **REJECT** the s:3=0 branch of the displayed
top-two cut plan only.

**ACCEPT** repeatable second growth to every C(2,r),
r>=2, with maximum r+12 at s:2 and updated cut r+11.
Its all-r,t K=1 lift at q=2, r>=2,t>=1 has R={11},
D={1}, s:4=10, s:5=11. **ACCEPT** the distinct r=3
symbolic first-growth lift for q>=2,t>=1,K=1 with
R=D={4} at s:4=8. Joint growth and K>=2 remain open.

The audit rechecks two retained original controls,
the alternative r=3 ledger on a retained original,
two new originals, the D059 negative without replay,
and one adverse digest rejection. Zero search and
labeling enumeration. [Proof](B4_JOINT_SECOND_CENTER_CUT_READY_22.md)
· [Evidence](../evidence/validation/B4_JOINT_SECOND_CENTER_CUT_READY_22_001/README.md) · D061

## B4-JOINT-NESTED-CUT-TWO-HOST-001

**ACCEPT** both full crossing spectra on the same retained
D061 C(2,2) ledger and their returned predicates after any
finite named interleaving. For exact q,r>=2 the resulting
ordinary graceful original core has maximum q+r+10 at physical
s:2. **ACCEPT** its K=1 original lift for every exact t>=1,
with R={q+9}, D={1} at s:4=q+8 and completion s:5=q+9.
The retained q=1 and r=1 routes give all positive q,r,t at
K=1. At K>=2, retained routes cover q=1, r=1, or t=1.
The q,r,t>=2,K>=2 continuation remains open. The earlier
D059 and D060 growth failures retain their fixed-ledger scope.

Two new originals, two retained positives, twelve cut checks
and one wrong-digest rejection passed the independent audit.
The archived D059 negative was bound without replay. No
solver or labeling enumeration ran.
[Proof](B4_JOINT_NESTED_CUT_TWO_HOST.md) · [Evidence](../evidence/validation/B4_JOINT_NESTED_CUT_TWO_HOST_001/README.md) · D062

## B4-K2-D062-TWO-EDGE-TRANSPORT-001

**ACCEPT** the D062 K=1 control on the archived original and
the complete original-bound arithmetic audit. **REJECT** the
single-gap embedding of that exact F for q=r=t=K=2, under
either placement of the two leftover labels on s:5 and s:6.
All 38 prescribed cases were checked. Eleven thresholds repeat
an assigned difference. The other eight supply distinct prefix
weights, but neither order consumes their actual difference
complements. The fixed prefix has R={11,18} and D={1,18} at
physical s:4=10, and both orders fail there too.

One new named original, 19 cut thresholds, 38 saved assignments,
26 control assertions and an independent audit. Zero solver
queries or replay. The negative is confined to the tested
transport. [Proof](B4_K2_D062_TWO_EDGE_TRANSPORT.md) ·
[Evidence](../evidence/validation/B4_K2_D062_TWO_EDGE_TRANSPORT_001/README.md) · D063

## B4-K2-D062-TWO-GAP-ORDER-PRESERVING-001

**ACCEPT** the original-bound rank-map model, complete 171-pair
audit, independent source controls and 18/17 incidence deduction.
**REJECT** both suffix orders for every two-gap embedding of the
17 fixed D062 prefix ranks on the exact q=r=t=K=2 original.
The 342 cases give 342 distinct full maps. In 161 pairs an
assigned difference repeats. Neither suffix order supplies D
on the remaining ten, which include two new valid prefixes with
R={5,6} and R={10,11}. The top two differences exclude 51 pairs
by named incidences. All of them were checked as part of the grid.

One retained target, zero new graph identities, solver queries
or historical replays. The negative concerns this fixed prefix
order and leaves other orders and broader K>=2 supply open.
[Proof](B4_K2_D062_TWO_GAP_ORDER_PRESERVING.md) ·
[Evidence](../evidence/validation/B4_K2_D062_TWO_GAP_ORDER_PRESERVING_001/README.md) · D064

## B4-K2-D062-S4-ADJACENT-RANK-001

**ACCEPT** the original-bound model, named incidence audit,
18/17 deduction and structural repetition argument for R.
**REJECT** both prescribed physical s:4 adjacent rank exchanges
at q=r=t=K=2. All 684 distinct full maps were checked. L has
170 repeating prefixes and one valid prefix at R={11,12},
D={1,7}, s:4=9. Its suffix weights (2,1) and (3,1) both miss 7.
R repeats an assigned difference at all 171 pairs. Three named
rank-span-seven edges and two further named incidences explain
the R obstruction for all hole placements in that template.

Both templates retain the 51 extreme-hole exclusions proved for
their actual ports. All excluded pairs still received full checks.
Zero new graph identities, solver queries, historical replays, or
additional cases. The result leaves other rank orders and wider
K>=2 continuation open.
[Proof](B4_K2_D062_S4_ADJACENT_RANK.md) ·
[Evidence](../evidence/validation/B4_K2_D062_S4_ADJACENT_RANK_001/README.md) · D065

## B4-K2-ALPHA-PREFIX-S4-9-001

**ACCEPT — SUPPLIED EXACT FINITE WITNESS.** On the named induced
original P=`[[2],[2],[2],[2],[]]`, the direct analytic construction
gives all 16 required differences using the prescribed alpha classes
and physical s:4=9. The proof supplies this prefix from its named
incidences and weighted degree identity. Its high shift by two
leaves R={8,9}, D={1,2}, physical s:4=11. The actual s:5=9 and s:6=8
supply weights 2 and 1, proving ordinary gracefulness of the retained
full original at q=r=t=K=2.

The unchanged checker and independent arithmetic audit accepted both
complete certificates and their distinct graph/ledger identities.
One new P original, zero new T originals, zero feasibility calls,
zero visited nodes, and both positive/adverse controls passed.
D063–D065 retain their restricted negatives. A quantified interior
K>=2 supplier remains open.
[Proof](B4_K2_ALPHA_PREFIX_S4_9.md) ·
[Evidence](../evidence/validation/B4_K2_ALPHA_PREFIX_S4_9_001/README.md) · D066

## B4-2222-NONADJACENT-ALL-K-001

**ACCEPT** ordinary gracefulness of the exact named
`[[2],[2],[2],[2]]+[[]]*(K+1)` for every exact integer K>=2.
The independent D066 alpha supplier at physical s:4=9
gives R=[8,K+7], D=[1,K] and s:4=K+9 after shifting
only the high class by K. The translated nonadjacent
recurrence consumes the actual original suffix. The
strong induction accounts for its bridge as the first
difference of the reflected smaller path. The unchanged
public B2 wrapper retains its physical s:2 interface.

Retained K=2 and new K=3,4,5,8 passed the unchanged
full checker and independent audit. Four new originals,
five full certificate calls, zero queries and nodes.
The K=1 nonadjacent interface fails on its only edge.
D062's separate K=1 supplier and all earlier restricted
negatives stand. Arbitrary interior q,r,t remain open.
[Proof](B4_2222_NONADJACENT_ALL_K.md) ·
[Evidence](../evidence/validation/B4_2222_NONADJACENT_ALL_K_001/README.md) · D067

## B4-22T2-ZERO-HOST-ALL-TK-001

**ACCEPT** ordinary gracefulness of the exact named
`[[2],[2],[t],[2]]+[[]]*(K+1)` for exact integers t,K>=2.
The independently supplied D066 alpha state extends at physical
b:2:0=0 by assigning 15+j to each added original third terminal.
All finite partitions in name order produce the same named labeling.
The normalized state A(t+15,8;6,1) retains both ports and its witness.
High shift supplies R=[8,K+7], D=[1,K] and physical s:4=K+9.
D067's numerical recurrence consumes both inventories on the
original suffix. The K=1 failure stays confined to this interface.

D037 at t=1, D062 at t>=2 and K=1, and the new t,K>=2 construction
form an exhaustive disjoint selector for fixed first, second and
fourth sizes two and all positive integer t,K. The bounded grid
contains four new prefixes, four new full originals and two retained
controls. All ten certificates, two batch partitions on P5 and six
adverse rejections passed independent audit. Zero queries or nodes.
[Proof](B4_22T2_ZERO_HOST_ALL_TK.md) ·
[Evidence](../evidence/validation/B4_22T2_ZERO_HOST_ALL_TK_001/README.md) · D068

## B4-D068-FIRST-HOST-UPPER-BLOCK-001

**ACCEPT — EXHAUSTED RESTRICTED NEGATIVE.** On the exact D066
named 2222 ledger with physical first host b:0:0=6 and exit
s:4=9, the complete selected-edge counts at c=10,…,16 are
12,10,9,8,7,4,3. The required counts are 13,12,11,10,9,8,7.
The full named incidence spectra and missing/excess weights were audited.
The required-minus-actual edge-difference sum for the prescribed
operation is h times the corresponding positive deficit. This
rules out every positive batch. The zero batch is the D066 identity.

Seven cuts, two retained positives and one actual wrong-digest
rejection passed independent audit and separate AI reviews.
Zero new originals, queries, labeling enumeration or replay.
The result preserves D067 and D068 and leaves alternative prefix
supply open. [Proof](B4_D068_FIRST_HOST_UPPER_BLOCK.md) ·
[Evidence](../evidence/validation/B4_D068_FIRST_HOST_UPPER_BLOCK_001/README.md) · D069

## B4-D069-ALT-ALPHA-FIRST-HOST-001

**ACCEPT** an independently supplied alpha certificate on the exact
original D066 2222 prefix with a distinct named ledger ID. The
first host b:0:0=5, zero host b:2:0=0 and physical exit s:4=9
give A(17,8;5,1). At c=10 the complete selected spectrum is
[5,16]. The sound degree-count prefilter admits 34 of 49 pairs.

**ACCEPT** pointwise compatibility and finite repeatability of
first-host upper insertion and third zero-host growth, then
ordinary gracefulness on the original `[[q],[2],[t],[2]]+[[]]*(K+1)`
for all exact integers q,t,K>=2. High shifting leaves
R=[8,K+7], D=[1,K] and physical s:4=K+9 for the numerical
nonadjacent sequence. The second and fourth branch sizes remain two.
The D069 negative remains scoped to the earlier D066 ledger.

The two retained controls, new ledger on the retained original,
three new named originals and two adverse rejections passed
independent verification. Both growth orders agree on P(3,3).
No search or assignment nodes. [Proof](B4_D069_ALT_ALPHA_FIRST_HOST.md) ·
[Evidence](../evidence/validation/B4_D069_ALT_ALPHA_FIRST_HOST_001/README.md) · D070

## B4-D070-SECOND-HOST-LOWER-BLOCK-001

**ACCEPT** a quantified restricted obstruction on the supplied
D070 `[[q],[2],[t],[2],[]]` maps for exact q,t>=2. At physical
b:1:0 with label B=13+h, h=q−2 and k=t−2, all three admissible
cuts have surplus selected edges. Their counts are 12+h+k,
15+h+k and 16+h+k at c=6,7,8, with required length c+k+3.
A positive batch j of the prescribed lower-block insertion
gives a correct named graph and label bijection but its difference
sum exceeds gracefulness by j(h+3), j(h+5) and j(h+5),
respectively. The zero batch returns the input.

Two retained originals, six complete spectra and one wrong-digest
rejection passed the independent audit and separate read-only
AI reviews. Zero new originals or solver queries. The D070
positive theorem remains accepted. Other suppliers stay open.
[Proof](B4_D070_SECOND_HOST_LOWER_BLOCK.md) ·
[Evidence](../evidence/validation/B4_D070_SECOND_HOST_LOWER_BLOCK_001/README.md) · D071

## B4-D071-PINNED-DUAL-BLOCK-OBSTRUCTION-001

**ACCEPT — PINNED DUAL-BLOCK STRUCTURAL OBSTRUCTION.**
No single normalized alpha-graceful labeling of the exact named
`[[2],[2],[2],[2],[]]` with b:0:0=5, b:2:0=0 and s:4=9 supplies
both retained complete incidence spectra. The upper selection uses
u=10..16 and the lower d=6..8. Lower counting forces the second
host label B into {8,10,12}. Upper excess five forces s:0 and
exactly two degree-three highs. Nested tails rule out B=10 and
B=12 on named incidences. For B=8 the unselected weight range
forces a forbidden zero-terminal weight or leaves no source for
weight 2. This is a symbolic obstruction on the pinned interface.

The independent audit rechecked two distinct co-original ledgers,
all six archived D071 receipts, one wrong-digest rejection and
168 numerical triples. There were no new originals, labelings,
queries or replay. Separate AI reviews accepted. D070 and D071
retain their distinct scopes. [Proof](B4_D071_PINNED_DUAL_BLOCK_OBSTRUCTION.md) ·
[Evidence](../evidence/validation/B4_D071_PINNED_DUAL_BLOCK_OBSTRUCTION_001/README.md) · D072

## B4-D072-UNPIN-FIRST-HOST-DUAL-BLOCK-001

**ACCEPT a structural obstruction.** No normalized alpha-graceful
labeling of the exact named 2222 original with s:4=9 and b:2:0=0
simultaneously supplies both retained complete incidence spectra
for any a=f(b:0:0)=1..7. The cuts are 10≤u≤16 and a<d≤8.
Lower counting leaves B=8,10,12. A descending weight argument
forces upper-selected s:2. Named edge containment rules out
B=10 and B=12. The residual weight contradictions and the
retained D072 case rule out B=8.

The separate audit accounts for 1,568 numerical tuples and rechecks
two archived ledgers on their shared original. One wrong-digest
probe rejected. A draft residual-weight omission was corrected
before execution and recorded in the bundle. Both reviews accepted.
Zero new originals, seed ledgers, searches or assignment nodes.
D070's positive theorem and D071–D072 remain scoped as before.
[Proof](B4_D072_UNPIN_FIRST_HOST_DUAL_BLOCK.md) ·
[Evidence](../evidence/validation/B4_D072_UNPIN_FIRST_HOST_DUAL_BLOCK_001/README.md) · D073

## B4-D073-U8-DUAL-BLOCK-STRUCTURAL-001

**ACCEPT a structural obstruction.** No normalized alpha-graceful
labeling of the exact named 2222 original with s:4=8 and b:2:0=0
supplies both complete block spectra on one ledger for any a=1..7,
9≤u≤16 and a<d≤8. Lower counting leaves B=10 or 12. At u=9
the counts require B=8, already occupied by the exit. For u≥10
the descending weight argument forces upper-selected s:2.
Containment then forces conflicting named incidences for both
remaining B values.

The unchanged checker revalidated two archived maps on their shared
original and rejected the wrong digest. The independent arithmetic
audit checks the structural premises with no numerical tuple sweep,
new original, solver call or label enumeration. Separate AI reviews
accepted. D066–D070 and D073 keep their scopes. An adjacent original-path
consumer remains a separate obligation for any future supplier.
[Proof](B4_D073_U8_DUAL_BLOCK_STRUCTURAL.md) ·
[Evidence](../evidence/validation/B4_D073_U8_DUAL_BLOCK_STRUCTURAL_001/README.md) · D074

## B4-D074-U10-DUAL-BLOCK-FEASIBILITY-001

**ACCEPT — EXHAUSTED RESTRICTED NEGATIVE by structural proof.**
On the exact named 2222 alpha original with s:4=10 and b:2:0=0,
no a=1..7 supplies both complete spectra on one ledger. The lower
count and named edge containment exclude B=10 and B=12, leaving
minimum-high B=8 with d=8. Mandatory upper-selected s:2 gives
19 necessary (a,u) count pairs. All fail by parity, the weighted
degree identity or the residual weights on actual named edges.

**REJECT** the distinct proposed high-shift interface at K=2.
Its physical port 12 and R={8,9} give first edge weights 4 or 3
against D={1,2}. The same difference obstruction persists with
low size p=8+j after hypothetical second-host growth. No joint
growth or all-K theorem follows. Two retained controls, one
wrong-digest rejection and an independent arithmetic audit passed
separate read-only reviews with zero queries, nodes or new graphs.
[Proof](B4_D074_U10_DUAL_BLOCK_FEASIBILITY.md) ·
[Evidence](../evidence/validation/B4_D074_U10_DUAL_BLOCK_FEASIBILITY_001/README.md) · D075

## B4-D075-DIRECT-2322-ALPHA-S4-10-001

**ACCEPT** the independent explicit alpha supplier A(18,9;4,1) on the named `[[2],[3],[2],[2],[]]` with physical s:4=10. Large and small weight bands, a signed degree sum and a forced weight 13 yield the complete ledger on the prefix itself.

**ACCEPT** ordinary gracefulness of the exact `[[2],[3],[2],[2]]+[[]]*(K+1)` for every exact integer K≥2. The high shift gives R=[9,K+8], D=[1,K] and physical s:4=K+10. The retained recurrence uses exactly those inventories on the actual suffix. **REJECT** K=1 under this interface only. The third and second centers carry 7 and 17, so this ledger supplies neither optional growth predicate.

One new prefix, two completions at K=2 and K=5, two retained co-original controls and two adverse rejections passed the independent arithmetic audit and separate reviews. There were zero feasibility calls or assignment nodes. [Proof](B4_D075_DIRECT_2322_ALPHA_S4_10.md) · [Evidence](../evidence/validation/B4_D075_DIRECT_2322_ALPHA_S4_10_001/README.md) · D076

## LCL-R241-PAIRED-BRANCHED-SPINE-001

**ACCEPT** the independent S/M normalized suppliers and R241 original-connector induction. They label an arbitrary finite number of consecutive original sections with one center each and all positive quotas. The disjoint extensions are even n with nonnegative quotas and at least one zero, and odd n with positive first quota and nonnegative later quotas including a zero. Zero denotes a retained direct-leaf center. The prefix is alpha graceful at L=0.

**ACCEPT** ordinary gracefulness of those exact originals with L≥2 trailing empty sections. The prefix shift produces R=[P,P+L−1], D=[1,L] and physical s:(n−1)=P+L+1. The retained recurrence uses both inventories on the actual suffix. In the B4 convention L=K+1 the all-positive case now covers the entire four-section, one-center-per-section family for K≥1, including varying fourth quotas. D076 and its other ledger remain preserved.

**REJECT** the specified shifted interface at L=1. The odd first-zero regime, arbitrary numbers of centers, and interior empty sections remain outside this construction. Nine certificates, thirteen joins, seven new original records, two reused originals and three in-memory adverse checks passed separate review and independent audit. Zero search, enumeration or replay. [Proof](R241_PAIRED_BRANCHED_SPINE.md) · [Evidence](../evidence/validation/LCL_R241_PAIRED_BRANCHED_SPINE_001/README.md) · D078

## LCL-R241-TWO-CENTER-PORT-001

**ACCEPT** the analytic obstruction on original `[[1,1],[1]]` at normalized cut P=4 and physical pins s:0=1, s:1=5. The largest required difference forces a repeated weight on two actual edges in every case. **REJECT** the universal fixed-(1,1) positive-quota supplier on `[[a,b],[c]]`.

**ACCEPT** the finite controls A(8,4;1,0) on that same original and A(9,4;1,1) on `[[1,1],[2]]`. The completed counts are 0/36 strict and 4/576 orientation-only on the smaller original, and 4/144 strict on the neighbor. The smaller graph has two ledgers each at (1,0) and (2,3). Its entering and outgoing offset sets are disjoint in that physical orientation, excluding a direct R241 join of two such copies by the same placement. A compatible return transition remains open.

Two originals, two explicit certificates and two adverse rejections passed independent audit and separate reviews. The three products used 756 visits including 36 shared rows, with no fresh audit enumeration, solver calls, retries or replays. [Proof](R241_TWO_CENTER_PORT_FALSIFIER.md) · [Evidence](../evidence/validation/LCL_R241_TWO_CENTER_PORT_001/README.md) · D079

## LCL-R241-ZERO-TO-ONE-BRIDGE-001

**ACCEPT** the analytic obstruction to physical offsets (0,1) on the original `[[1],[1]]` under the stated alpha orientation. Difference 5 forces the first center label and either remaining terminal value repeats an original weight. **REJECT** that exact bridge interface. The same original has the verified (0,0) state.

**ACCEPT** independent H(a)=`[[a],[a+1]]` for every exact integer a≥1, with state A(2a+5,a+2;0,1). **ACCEPT** its original R241 join to D079 B at physical s:1–s:2, giving Q(a)=`[[1,1],[1],[a],[a+1]]` with state A(2a+13,a+6;1,1). The actual connector weighs 2a+5 and the two original vertex sets remain disjoint.

**ACCEPT** alpha supply for any finite nonempty sequence of Q blocks with freely chosen positive parameters and zero trailing sections, plus ordinary gracefulness for L≥2 trailing empty sections. For prefix low size P the shifted physical port is P+L+1 and the exact remaining inventories are R=[P,P+L−1], D=[1,L]. L=1 fails only the prescribed suffix interface. This supplies a repeatable two-center pattern. Arbitrary center numbers, arbitrary independent quotas and interior empty sections remain open.

Seven positive certificates on six new originals and retained D079 B, three adverse rejections, and 160 pinned visits with counts 0/4, 2/12, 12/144 passed independent audit and separate reviews. No additional audit visits, solver calls, replays or retries. [Proof](R241_ZERO_TO_ONE_BRIDGE.md) · [Evidence](../evidence/validation/LCL_R241_ZERO_TO_ONE_BRIDGE_001/README.md) · D080

## LCL-R241-UNEQUAL-TWO-CENTER-RETURN-001

**ACCEPT** the signed-degree and named-edge proof excluding offsets (1,0) on exact `[[1,2],[1]]` under its physical alpha orientation. **REJECT** only that pinned supplier on this original. The same graph supplies (2,0), and neighbor `[[1,2],[2]]` supplies (1,0). The audited exact counts are 0/144, 2/144 and 4/576 in the three pinned domains.

**ACCEPT** independent supply of F(b)=`[[1,b],[b]]` for each exact integer b≥0 with state A(2b+6,b+3;1,0). The b=0 centers remain attached direct leaves. F(1) matches the retained D079 original ledger exactly. **ACCEPT** the actual R241 join to D080 H(a) for every exact a≥1, giving the four-section R(b,a)=`[[1,b],[b],[a],[a+1]]` with state A(2a+2b+11,a+b+5;1,1).

**ACCEPT** finite nonempty repetitions with independently chosen b_i≥0 and a_i≥1, normalized alpha at L=0 and ordinary gracefulness with L≥2 empty trailing sections. Physical high exit P+L+1 and inventories R=[P,P+L−1], D=[1,L] fit the exact original path. L=1 fails this suffix interface. The same equality proves the exact symbolic mixed-list consequence with independently supplied D078 M(c,d), c,d≥0, without numerical expansion. Arbitrary multiple-center profiles remain open.

Seven new originals and one retained F(1), eight fixed certificates, six successful diagnostic certificates (two duplicate the corresponding controls), 864 diagnostic visits and three adverse rejections passed independent audit and separate review. No fresh audit visits, solvers, replays or retries. [Proof](R241_UNEQUAL_TWO_CENTER_RETURN.md) · [Evidence](../evidence/validation/LCL_R241_UNEQUAL_TWO_CENTER_RETURN_001/README.md) · D081

## LCL-R241-222-STRICT-RETURN-001

**ACCEPT** the signed-degree and actual-edge proof that original `[[2,2],[2]]` cannot supply A(11,6;1,0) at s:0=1 and s:1=6. Weight 10 forces a center placement, and the only two surviving alternatives repeat weight 5 or omit weight 3. **REJECT** the specified fixed-port state and its J(a) route at the missing B premise. No J(a) original or repeat/suffix family from that seed was evaluated. Other ports and ordinary gracefulness remain outside the obstruction.

The strict 2,880 named visits are complete with zero successes and 2,880 checked duplicate-edge receipts. There was one new original. The D081 positive recheck, archived negative and three adverse rejections passed independent audit and separate read-only reviews. No new audit visits, historic replay, solver, retry, or alternative-port search. [Proof](R241_222_STRICT_RETURN.md) · [Evidence](../evidence/validation/LCL_R241_222_STRICT_RETURN_001/README.md) · D082

## LCL-R241-223-STRICT-RETURN-001

**ACCEPT** the structural obstruction on the original `[[2,2],[3]]` with the six-low/six-high alpha orientation and physical pins s:0=1 and s:1=6. **REJECT** the exact state `A(12,6;1,0)`. The signed sum leaves three center-label cases. Weight 11 forces the left-center pair {8,11} and right center 4. The right terminal labeled 9 repeats the spine weight 5 in both named center orders. The specific J(a) route lacks its B premise. The adopted conditional join and H(a) retain their accepted scopes.

One new original, the retained D081 positive, the archived D082 negative binding and three adverse rejections were saved with zero assignment visits or states. The separate mathematical reviewer verified the actual original and proof. The implementation reviewer accepted the producer evidence and marked the executable audit **INCOMPLETE** after its binding error. No retry or alternative-port sweep. [Proof](R241_223_STRICT_RETURN.md) · [Evidence](../evidence/validation/LCL_R241_223_STRICT_RETURN_001/README.md) · D083

### D083 audit-only closeout

**PASS** for the separately versioned audit. It verified 39 input bindings, independently reconstructed the exact named incidences and reached the proof-arithmetic contradiction. The historical execution remains **INCOMPLETE**. The accepted scoped obstruction and missing J(a) premise retain their original dispositions. One invocation used 0.125 process-CPU seconds and added zero graphs, named assignments or solver calls. [Versioned evidence](../evidence/validation/LCL_R241_223_AUDIT_CLOSEOUT_001/README.md)

## LCL-R241-222-OFFSET-MENU-001

**ACCEPT** the complete physical offset menu on the retained named `[[2,2],[2]]` original at cut six with actual low s:0 and high s:1. Explicit independent ledgers witness (2,0) and (3,4). The signed-degree sum and mandatory original-edge weights exclude the other 28 pairs, leaving zero unresolved. These exclusions concern the prescribed alpha states. The menu supplies exit zero to the physical H(a) entrance and a separate conditional exit-four match at the designated R212 entrance. No new join, suffix or repeat family was constructed.

The unchanged checker, independent arithmetic audit and separate reviews passed two new ledgers, all 30 offset records, 108 numerical center cases, retained D081 and D082 controls, and three adverse rejections. One worker used 0.09375 combined process-CPU seconds with zero new graph identities, assignment enumeration, solver calls or replays. [Proof and matrix](R241_222_OFFSET_MENU.md) · [Evidence](../evidence/validation/LCL_R241_222_OFFSET_MENU_001/README.md) · D084

## LCL-R241-232-TWO-PORT-001

**REJECT** prescribed state (2,0) on the exact named `[[2,3],[2]]` original at cut seven. The signed degree equation distinguishes the two first centers, and the 12 ordered center cases each contradict a necessary original-edge condition. **ACCEPT** independently supplied A(12,7;3,4) on the same original. Its sole surviving center choice (A,B,z)=(8,7,0) determines a complete fixed ledger by residual terminal incidences. Its physical ports have labels 3 and 11. This exit conditionally matches the retained R212 Z entrance with u=5. The tested exit-zero route to H(a) is unavailable on this profile. No new join or repeatable family was constructed.

One original and one witness, both retained D084 ledgers, the D082 negative binding, 24 ordered arithmetic cases and three adverse rejections passed the official verification and separate reviews. One worker used 0.0625 process-CPU seconds with no complete assignment enumeration, solver, replay or retries. [Proof](R241_232_TWO_PORT.md) · [Evidence](../evidence/validation/LCL_R241_232_TWO_PORT_001/README.md) · D085

## LCL-R241-242-PORT-34-001

**ACCEPT — WITNESSED** independent A(13,8;3,4) on exact named `[[2,4],[2]]`. The signed degree sum and required weight 12 force `(A,B,z)=(9,8,0)`. The provided first terminal palettes {1,2} and {4,5,6,7} exhaust the exact residual inventories, yielding the complete original certificate with physical ports 3 and 12. The D085 comparison verifies the old quota-three palette is retained as a set and extended by 7, with the existing indexed leaves relabeled. This is fixed-graph supply. Exit four conditionally matches R212-B.1 at Z with u=5, while H(a) requires zero. No join was constructed.

The audit and separate reviews passed one original, one certificate, four forced numerical center cases, both retained (3,4) witnesses, the D082 negative binding and three adverse rejections. One process used 0.171875 process-CPU seconds without solver calls, enumeration, replay, retries or restarts. [Proof](R241_242_PORT_34.md) · [Evidence](../evidence/validation/LCL_R241_242_PORT_34_001/README.md) · D086

## LCL-R241-2B2-SYMBOLIC-PORT34-001

**ACCEPT** the direct symbolic supplier A(b+9,b+4;3,4) on exact original `[[2,b],[2]]` for all integers b≥2. The named label bands are [0,b+3] and [b+4,b+8]. The indexed edges at the second first-section center partition [1,b], and the remaining eight original edges supply [b+1,b+8] once each. The physical spine ports are 3 and b+8. The terminating indexed procedure supplies the state from b. Conditional R241 matching at the retained R212 entrance Z with u=5 retains that topology and witness requirement. The other quotas stay fixed.

The unchanged checker, independent audit and separate reviews passed one new b=5 certificate, three retained controls at b=2,3,4 and three adverse rejections. The named terminal orders differ in the b=2 and b=3 archives, with agreement of per-center palettes and physical ports. The only official sequence used 0.203125 process-CPU seconds, with no solver, enumeration, joins, retries or replay. [Proof](R241_2B2_SYMBOLIC_PORT34.md) · [Evidence](../evidence/validation/LCL_R241_2B2_SYMBOLIC_PORT34_001/README.md) · D087

## LCL-R241-3B2-PORT44-SYMBOLIC-001

**ACCEPT** the symbolic fixed-port obstruction and **REJECT — EXCLUDED** A(b+10,b+5;4,4) on exact `[[3,b],[2]]` for every integer b≥2. The top three weights force the right attachment and both right terminal labels. All four representations of m−3 are incompatible with the original incidences. The signed-degree route uses the shared maximum-edge deduction and leaves b=2 and b=4, with absent weights 9 and 10 exceeding the corresponding remaining left-terminal upper bounds. The b=4 case agrees with the three largest weights before the fourth fails. This closes the selected simultaneous ports at the exact cut and orientation.

One official sequence passed one b=2 boundary original, ten extremal representations, two retained positives and three adverse rejections in 0.203125 process-CPU seconds. No new certificate, assignment enumeration, solver, join, retry or replay. The saved Python receipt records PASS. A separate post-run display incident is documented. [Proof](R241_3B2_PORT44_SYMBOLIC.md) · [Evidence](../evidence/validation/LCL_R241_3B2_PORT44_SYMBOLIC_001/README.md) · D088


## LCL-R241-3B3-PORT45-SYMBOLIC-001

**ACCEPT** the independently supplied state A(b+11,b+5;4,5) on exact named `[[3,b],[3]]` for every integer b≥2. The indexed lows and highs exhaust [0,b+4] and [b+5,b+10]. The b variable edges give [1,b], and the remaining ten original edges give [b+1,b+10]. The three right terminals and their attachment supply the top four weights. The physical spine witness has entrance 4 and exit b+10. The direct loop terminates on b. D088 remains a scoped exclusion at (4,4) on `[[3,b],[2]]`. D087's exit four matches D089's entrance four numerically, pending the original join proof.

One official producer and independent audit passed one b=2 named original and certificate, two retained positive rechecks, the D088 provenance binding and three adverse rejections. The separate mathematics and implementation reviews accepted the stated scope. One worker used 0.171875 process-CPU seconds, with zero solver calls, enumeration, search, joins, retries or replay. [Proof](R241_3B3_PORT45_SYMBOLIC.md) · [Evidence](../evidence/validation/LCL_R241_3B3_PORT45_SYMBOLIC_001/README.md) · D089

## LCL-R241-2B2-3B3-JOINT-001

**ACCEPT** the independently supplied state A(a+b+20,a+b+9;3,5) on exact named `[[2,a],[2],[3,b],[3]]` for all integers a,b≥2. Old B=D087 occupies sections 0 and 1, and new A=D089 occupies sections 2 and 3 with the original branch and terminal indices. The sole connecting edge s:1–s:2 has weight b+11, between A's differences [1,b+10] and shifted B's differences [b+12,a+b+19]. Four disjoint consecutive label bands give cut P=a+b+9 and the actual s:0=3, s:3=P+5 return. The original spine witnesses the composition, the two quotas vary independently and both inventories are exhausted. This result concerns the exact four-section family.

One a=b=2 original and certificate, one connector, two retained positive rechecks, D088 provenance and three adverse rejections passed the one official producer/audit sequence and separate reviews. One worker used 0.203125 process-CPU seconds with zero assignment visits, solvers, search states, retries, restarts or replays. [Proof](R241_2B2_3B3_JOINT.md) · [Evidence](../evidence/validation/LCL_R241_2B2_3B3_JOINT_001/README.md) · D090

## LCL-R241-42-PORT53-RETURN-001

**ACCEPT** the extremal and corrected signed-degree obstructions and **REJECT — EXCLUDED** A(10,6;5,3) on the exact named `[[4],[2]]` original with s:0 low, cut six and physical labels 5 and 9. The three largest weights force z=0 and fill the two terminal positions at that center, eliminating all pairs for weight six. The signed sum 45=19+4A−2z shares the forced zero premise and gives 2A=13, an integer contradiction. The packet's A=6 inference from that equality is corrected. A=6 follows instead from the extremal palette, whose weights repeat 4, omit 6 and total 43. D078 still supplies (1,1) on the same original and D090's (3,5) family is unaffected.

The unchanged checker, independent audit and separate reviews passed one original, one state, ten extremal representations, the retained D090 positive and three adverse rejections in 0.171875 process-CPU seconds. No new certificate, solver, assignment visits, joins, retries or replay. [Proof](R241_42_PORT53_RETURN.md) · [Evidence](../evidence/validation/LCL_R241_42_PORT53_RETURN_001/README.md) · D091

## LCL-R241-43-PORT53-RETURN-001

**ACCEPT** the structural proof and **REJECT — EXCLUDED** A(11,6;5,3) on exact named `[[4],[3]]` with s:0 low, cut six and physical labels 5 and 9. The signed-degree identity 55=29+4A−3z leaves center pair (8,2) uniquely. Its right terminal labeled 6 repeats the original spine's difference four. Labels 0 and 10 are on nonadjacent terminal groups, so the maximum weight is absent. D078's (1,1) state and D090's (3,5) family retain their accepted scopes. The D091 corrected proof is preserved separately.

One original, one state, four numerical cases, the retained D090 positive and three adverse rejections passed the independent audit and separate reviews. One worker used 0.03125 process-CPU seconds with zero new certificates, solvers, assignment visits, joins, retries or replay. [Proof](R241_43_PORT53_RETURN.md) · [Evidence](../evidence/validation/LCL_R241_43_PORT53_RETURN_001/README.md) · D092

## LCL-R241-D090-REVERSE-BANDSWAP-001

**ACCEPT at mathematical review** the symbolic supply of A(a+b+20,11;5,3) on exact named `[[3],[3,b],[2],[2,a]]` for integers a,b≥2. Reversal preserves every incidence and index, and each target weight is N−d. The actual reversed spine has labels (5,a+19,10,14). The offsets match D090 numerically in either order. This is the reviewed single-component theorem.

**INCOMPLETE** executable verification. The sole invocation stopped on the frozen auditor's import-time syntax error before any target, certificate, positive recheck or adverse probe. Process CPU was not recorded. The failed sources and external receipt are preserved without retry. D091 and D092 retain their exact scopes. [Proof](R241_D090_REVERSE_BANDSWAP.md) · [Failure evidence](../evidence/validation/LCL_R241_D090_REVERSE_BANDSWAP_001/README.md) · D093

## LCL-R241-D090-REVERSE-BANDSWAP-RECOVERY-001

**PASS** the separate executable verification of the accepted D093 reversal at a=b=2. The sole new reversed original and certificate satisfy the cut, physical (5,3) ports, each transported edge weight 24−d, connector singleton {11}, and complete label and weight alphabets with empty residuals. The target digest and ledger ID are distinct from D090's. The quantified proof and the original **INCOMPLETE** run retain their recorded dispositions.

The exact duplicate auditor suffix was removed in the versioned source. One `ast.parse` preflight, one official sequence with the unchanged checker and independent audit, one retained positive and three adverse rejections passed separate reviews. The official sequence used 0.078125 process-CPU seconds, with zero solver calls, enumeration, search, new joins, retries or replays. [Recovery evidence](../evidence/validation/LCL_R241_D090_REVERSE_BANDSWAP_RECOVERY_001/README.md) · [Frozen failure](../evidence/validation/LCL_R241_D090_REVERSE_BANDSWAP_001/README.md) · D093 recovery

## LCL-R241-D090-D093-JOINT-001

**ACCEPT** A(a+b+c+d+40,a+b+20;3,3) for all independently chosen exact integers a,b,c,d≥2 on exact named `[[2,a],[2],[3,b],[3],[3],[3,d],[2],[2,c]]`. D090 is the old B on sections 0–3. D093 is the new A on sections 4–7. Their connecting physical offsets both equal five. The actual edge s:3–s:4 fills {c+d+20} between [1,c+d+19] and [c+d+21,a+b+c+d+39]. The four consecutive label bands give cut a+b+20, the original eight-section spine witnesses the labeling, and both inventories are exhausted. This accepts the one binary composition.

One syntax preflight and one official sequence passed independent audit and separate reviews. One new 48-vertex original and certificate, two retained positive checks and three adverse rejections used 0.203125 process-CPU seconds. No solver, assignment visits, retries or replay. [Proof](R241_D090_D093_JOINT.md) · [Evidence](../evidence/validation/LCL_R241_D090_D093_JOINT_001/README.md) · D094

## LCL-R241-D094-BINARY-SELF-COMPOSITION-001

**ACCEPT** A(a+b+c+d+e+f+g+h+80,a+b+e+f+40;3,3) on the exact original 16-section ordered concatenation of D094(a,b,c,d) and D094(e,f,g,h), for eight independently chosen integers at least two. Old B retains its named sections 0–7. New A has its section index increased by eight, preserving every other index. The actual s:7–s:8 edge gives e+f+g+h+40 between the unchanged A and shifted B spectra. The four disjoint label bands and original 16-section witness give the complete state. This is one exact binary specialization of retained R241.1.

One parse-only preflight and sole official sequence passed. One new original and certificate, one D094 recheck, two verified embeddings and three adverse rejections used 0.109375 process-CPU seconds with no solver, enumeration, retry or replay. Both separate reviews accepted. [Proof](R241_D094_BINARY_SELF_COMPOSITION.md) · [Evidence](../evidence/validation/LCL_R241_D094_BINARY_SELF_COMPOSITION_001/README.md) · D095

## LCL-R241-2AR-ZERO-HOST-001

**ACCEPT** A(a+r+7,a+4;3,4) on exact named `[[2,a],[r]]` for independently chosen exact integers a,r≥2. D087 retains every named label and edge. Fresh terminals at physical `b:1:0=0` supply exactly [a+9,a+r+6] in both inventories, with the r=2 identity. The cut a+4, physical spine and offsets (3,4) are preserved.

The sole boundary certificate a=2,r=3 passed the unchanged checker, independent audit and both reviews. It shares the original digest of D083's exclusion at (1,0), with distinct pins and ledger. One syntax preflight, one retained positive control and three adverse rejections passed. The official sequence used 0.171875 process-CPU seconds with zero joins, solver calls, enumeration, retries or replays. [Proof](R241_2AR_ZERO_HOST.md) · [Evidence](../evidence/validation/LCL_R241_2AR_ZERO_HOST_001/README.md) · D096

## LCL-R241-QAR-ALPHA-SUPPLIER-001

**ACCEPT** A(q+a+r+5,q+a+2;q+1,q+2) on ordered named `[[q,a],[r]]` for exact integers q,a≥2 and r≥q. At r=q the seven original-edge groups exhaust [1,a+2q+4]. Fresh named right terminals at zero supply consecutive new labels and differences with unchanged cut, original spine and physical ports. The high class of size r+3 makes r≥q the exact capacity condition for exit offset q+2. The construction specializes pointwise to D087, D089 and D096 at their corresponding parameters.

One new certificate on `[[4,2],[4]]`, two retained positives and three adverse rejections passed the unchanged checker, independent audit and separate reviews. The official verification used 0.09375 process-CPU seconds with zero joins, solver calls, assignment visits, retries or replays. [Proof](R241_QAR_ALPHA_SUPPLIER.md) · [Evidence](../evidence/validation/LCL_R241_QAR_ALPHA_SUPPLIER_001/README.md) · D097

## LCL-R241-NAMED-CENTER-ROLE-TRANSPORT-001

**ACCEPT** A(q+a+r+5,q+a+2;a+1,a+2) on exact ordered `[[q,a],[r]]` for exact integers q>r≥a≥2. The indexed transport from D097 on `[[a,q],[r]]` swaps both left-center names and their matching terminal groups. All actual incidences, differences, the alpha cut and physical spine ports are preserved. D097 and D098 together supply q,a≥2 and r≥min(q,a), with the ports specified by the selected family.

The unchanged checker and independent audit verified the sole new target `[[4,2],[2]]` and its actual incidence bijection with retained `[[2,4],[2]]`, on distinct original digests. Both inventories are empty. One retained check and three adverse rejections passed both reviews. The official sequence used 0.171875 process-CPU seconds with zero joins, solvers, assignments, retries or replays. [Proof](R241_NAMED_CENTER_ROLE_TRANSPORT.md) · [Evidence](../evidence/validation/LCL_R241_NAMED_CENTER_ROLE_TRANSPORT_001/README.md) · D098

## LCL-R241-43-2-LOWER-BLOCK-001

**REJECT** the exact single lower-block placement on `[[4,3],[2]]` at physical `b:0:1` and named leaf `l:0:1:2`, from the two prescribed `[[4,2],[2]]` ledgers. All nine allowed cuts have extra old premise weights. Direct calculation of the transformed incidences gives a duplicate and a missing weight for each cut, independently of the theorem's sufficient premise. The unchanged original-target checker and separate audit confirm every row. This is a fixed-ledger insertion failure. Other labelings and the general lower-block theorem keep their own scope.

One target identity, two source ledgers on one retained original, nine threshold cases and three adverse rejections passed the official audit and separate reviews. The operation supplied zero target certificates. The one-worker sequence used 0.15625 process-CPU seconds, with no assignment search, solvers, joins, retries or replays. [Proof](R241_43_2_LOWER_BLOCK.md) · [Evidence](../evidence/validation/LCL_R241_43_2_LOWER_BLOCK_001/README.md) · D099

## LCL-R241-43-2-FIXED-EXIT3-001

**ACCEPT** the structural obstruction and **REJECT** A(14,9;x,3) on frozen ordered `[[4,3],[2]]` for all entrance labels x in [0,8]. The signed-degree identity forces B=10, and maximum-weight incidences lead to eight exhaustive scalar cases. Original edge weights or the residual terminal capacities rule out every case, irrespective of named terminal order. The result leaves other exits and ordinary gracefulness open.

The one official executable audit is **INCOMPLETE** after 0.125 process-CPU seconds. In the x=6,z=5 row the auditor expected only weight 7 to repeat, while 4, 6 and 7 all repeat. The mathematical contradiction uses two actual attachments of weight 7 and survives read-only review. The frozen failure receipt was retained with no result file, recovery or retry. [Proof](R241_43_2_FIXED_EXIT3.md) · [Evidence](../evidence/validation/LCL_R241_43_2_FIXED_EXIT3_001/README.md) · D100

## LCL-R241-43-2-FIXED-EXIT3-AUDIT-RECOVERY-001

**PASS** the one separately versioned executable recovery of D100. The independent audit verifies the same frozen original, signed-degree and extremal reductions, eight scalar contradictions, retained D098 positive and three adverse checks. In the formerly blocked case it records all fixed repeats and verifies the two actual weight-7 incidences. Both separate reviews accepted. The official recovery used 0.15625 process-CPU seconds and created zero new graph identities or target certificates, with no solver calls, enumeration, port tests, joins, replays or retries. The original D100 **INCOMPLETE** disposition and proof scope are preserved. [Recovery evidence](../evidence/validation/LCL_R241_43_2_FIXED_EXIT3_AUDIT_RECOVERY_001/README.md)

## LCL-R241-42-2-MAXIMUM-HOST-001

**ACCEPT** the structural obstruction and **REJECT** the normalized cut-8 state on ordered `[[4,2],[2]]` with physical b:0:1=12 and both spine ports free. The original signed-degree and extremal incidence constraints leave eleven scalar cases. Every case misses or repeats a required difference. The conditional target extension had no supplied source and was not executed.

The official audit **PASSED** with one retained positive, three genuine adverse controls, eleven verified cases, independent reconstruction and two separate reviews. It used 0.078125 process-CPU seconds and created no graph identities or certificates. [Proof](R241_42_2_MAXIMUM_HOST.md) · [Evidence](../evidence/validation/LCL_R241_42_2_MAXIMUM_HOST_001/README.md) · D101

## LCL-R241-43-2-RIGHT-ZERO-HOST-001

**ACCEPT** the structural obstruction and **REJECT** the cut-9 state on exact frozen ordered `[[4,3],[2]]` with physical right center `b:1:0=0` and both ports free. The disjoint original incidences force the spine to carry M=max(A,B). Substituting in the signed degree sum requires 4A+3B+2M=72+Y. The two left-center order cases bound the left side below by 87 and 86, while the right side is at most 85.

The official audit and two read-only reviews **PASSED**. One worker checked both order cases, rechecked the retained D098 positive and rejected all three adverse probes. It used 0.171875 process-CPU seconds and created zero graph identities or certificates. [Proof](R241_43_2_RIGHT_ZERO_HOST.md) · [Evidence](../evidence/validation/LCL_R241_43_2_RIGHT_ZERO_HOST_001/README.md) · D102

## LCL-R241-43-2-ZERO-ENTRANCE-001

**ACCEPT** the structural obstruction and **REJECT** the cut-9 state on frozen ordered `[[4,3],[2]]` with physical entrance `s:0=0` and free exit. Weight 13 constrains the ordered high triple to the actual three entrance neighbors. The signed degree identity gives 2z=4A+3B+Y−72 and leaves seven of 36 triples. Actual incidence palettes exclude six rows by absent required weights and one row by a forced repeated weight 9.

The official audit and two read-only reviews **PASSED**. One worker rechecked the retained D098 positive and rejected three adverse probes, using 0.15625 process-CPU seconds and producing zero new graph identities or certificates. [Proof](R241_43_2_ZERO_ENTRANCE.md) · [Evidence](../evidence/validation/LCL_R241_43_2_ZERO_ENTRANCE_001/README.md) · D103

## LCL-R241-43-2-LEFT-TERMINAL-ZERO-001

**ACCEPT** the shared obstruction and **REJECT** the cut-nine state on frozen ordered `[[4,3],[2]]` with zero on any left terminal and both ports free. The largest differences force a block of low labels onto terminals of the maximum center. The signed degree identity leaves 19 of 84 scalar checks across 24 role pairs. Each survivor misses a required difference even when the remaining labels are allowed at either left center.

D102, D103 and D104 cover every zero location in the same size-nine class of the same original. A cut-five labeling would give a cut-nine labeling under `f(v) → 13−f(v)`, so the original has no alpha labeling. Ordinary gracefulness remains undecided by these results. The official audit and both reviews **PASSED** with one retained positive, three adverse probes and 0.1875 process-CPU seconds. [Proof](R241_43_2_LEFT_TERMINAL_ZERO.md) · [Evidence](../evidence/validation/LCL_R241_43_2_LEFT_TERMINAL_ZERO_001/README.md) · D104

## LCL-ORDINARY-43-2-EXTREME-SPINE-001

**ACCEPT** direct ordinary graceful supply on frozen ordered `[[4,3],[2]]` with `s:0=0` and `s:1=13`. The deterministic certificate exhausts [0,13] on the exact original vertices and [1,13] on the exact original incidences. In the traversal-derived orientation the sole negative signed edge is `l:0:0:3--b:0:0` with signed difference −1. The signed degree sum is 89 and neither class order separates. D104's alpha exclusion remains accepted.

The official audit and both reviews **PASSED** with one new certificate, no new graph identity, one retained positive, three genuine adverse controls and 0.125 process-CPU seconds. [Proof](ORDINARY_43_2_EXTREME_SPINE.md) · [Evidence](../evidence/validation/LCL_ORDINARY_43_2_EXTREME_SPINE_001/README.md) · D105

## LCL-ORDINARY-43-3-EXTREME-SPINE-001

**ACCEPT** the exact ordinary graceful transition from D105's `[[4,3],[2]]` to ordered `[[4,3],[3]]`. Raising `s:1` to 14 and giving the new right terminal 13 preserves the differences [1,11] and supplies 12, 13 and 14 on the new terminal, right attachment and spine. The physical labels (0,14) and sole signed reversal −1 at `l:0:0:3 → b:0:0` hold on the new original. Signed degree sum is 103. The target has a separate alpha labeling through D098. D104 remains accepted on the source.

The official audit and both reviews **PASSED** with one new graph identity, one accepted certificate, one retained D105 recheck and three adverse controls in 0.09375 process-CPU seconds. The within-center swap passes ordinary gracefulness and fails the exact physical signed interface. [Proof](ORDINARY_43_3_EXTREME_SPINE.md) · [Evidence](../evidence/validation/LCL_ORDINARY_43_3_EXTREME_SPINE_001/README.md) · D106

## LCL-ORDINARY-43R-EXTREME-SPINE-001

**ACCEPT** one symbolic induction and the direct indexed ordinary graceful supplier on exact ordered `[[4,3],[r]]` for every integer r≥2. The actual physical spine labels are (0,r+11) and the sole negative signed difference remains −1 at `l:0:0:3 → b:0:0`. Both inventories close at every induction step and signed degree sum is (r+11)(r+12)/2−2. D104 and D097/D098 retain their distinct alpha results.

The official audit and both independent reviews **PASSED** with the two retained boundary rechecks, three controls, zero new graphs or certificates, and 0.203125 process-CPU seconds. [Proof](ORDINARY_43R_EXTREME_SPINE.md) · [Evidence](../evidence/validation/LCL_ORDINARY_43R_EXTREME_SPINE_001/README.md) · D107

## LCL-ORDINARY-53-2-SIGNED-SEED-001

**ACCEPT** the structural obstruction and **REJECT** the exact ordered `[[5,3],[2]]` seed at `s:0=0`, `s:1=14`, `b:1:0=1`, with sole signed difference −1 on `l:0:0:3 → b:0:0`. The signed degree sum gives 7A+5B+2(P+Q)=168. Splitting by the only possible locations for label 13 leaves three center rows, each with a forced repeated weight on distinct incidences. D107 remains proved on its own profiles.

The official audit and both reviews **PASSED** with one new original, zero certificates, one retained D106 recheck and three probes in 0.1875 process-CPU seconds. [Proof](ORDINARY_53_2_SIGNED_SEED.md) · [Evidence](../evidence/validation/LCL_ORDINARY_53_2_SIGNED_SEED_001/README.md) · D108

## LCL-ORDINARY-53-2-FREE-REVERSAL-001

**ACCEPT** the structural obstruction and **REJECT** ordinarily graceful supply on frozen ordered `[[5,3],[2]]` at `s:0=0`, `s:1=14`, `b:1:0=1` with exactly one signed difference −1 at any actual left terminal. The three possible placements of label 13 leave four scalar rows, which force repeated weights 9, 11, 10 and 10. D107 and D108 retain their accepted scopes.

The official audit and both reviews **PASSED**, with one retained D106 recheck, four declared controls and zero new graphs or certificates. The complemented control stayed graceful and failed both pin and independently evaluated sign tests. The invocation used 0.125 process-CPU seconds. [Proof](ORDINARY_53_2_FREE_REVERSAL.md) · [Evidence](../evidence/validation/LCL_ORDINARY_53_2_FREE_REVERSAL_001/README.md) · D109

## LCL-ORDINARY-53-2-MAGNITUDE-TWO-001

**ACCEPT** the structural proof and **REJECT** the location-free sole signed difference −2 on a left terminal of frozen ordered `[[5,3],[2]]` with `s:0=0`, `s:1=14` and `b:1:0=1`. Orient from the traversal class containing `s:0`. The signed degree sum gives `7A+5B+2(P+Q)=166`. The three possible locations of label 13 yield two injectivity collisions, one row repeating both weights 9 and 11 and one impossible inequality excluding the entire third case. Ordinary supply at these pins without a signed restriction remains open in this record. D107–D109 retain their scopes.

The official audit and both independent reviews **PASSED**, with one retained D106 recheck, four declared controls and zero new originals or certificates. The magnitude-two fixture passed the signed predicate and failed the ordinary verifier. The invocation used 0.1875 process-CPU seconds. [Proof](ORDINARY_53_2_MAGNITUDE_TWO.md) · [Evidence](../evidence/validation/LCL_ORDINARY_53_2_MAGNITUDE_TWO_001/README.md) · D110

## LCL-ORDINARY-53-2-DIRECT-SEED-001

**ACCEPT** the direct ordinary graceful seed on frozen ordered `[[5,3],[2]]` with `s:0=0`, `s:1=14`, `b:1:0=1`. A nine-vertex core supplies eight weights. Two reflected pairs, one forced singleton and one midpoint exhaust the remaining six labels, six weights and quotas five and one. R226's fixed-input two-host geometry applies to these explicitly supplied data. All 15 labels and 14 actual absolute differences occur once. The witness has three negative incidences of −1, −5 and −11, so D108–D110 retain their single-reversal exclusions. The seed is finite and gives a possible premise for a separately proposed symbolic growth theorem.

The independent audit and both reviews **PASSED**. The unchanged checker validated one new certificate on the frozen original and rechecked D106 once on its own original. Four controls distinguished graph identity, graceful validity and physical pins. No new original was created. Process CPU was 0.21875 seconds. [Proof](ORDINARY_53_2_DIRECT_SEED.md) · [Evidence](../evidence/validation/LCL_ORDINARY_53_2_DIRECT_SEED_001/README.md) · D111

## LCL-ORDINARY-EXTREME-SPINE-GROWTH-001

**ACCEPT** the conditional sign-independent theorem for a supplied graceful lobster whose terminal spine exit of degree two carries the maximum m, its predecessor carries zero, and its off-spine neighbor carries one. Raising the exit to m+1 and adding a fresh terminal of label m at the off-spine neighbor preserves the named spine, exhausts the new label and weight inventories, and returns the same premises for iteration. The host's degree increases by one, including when the host was degree one. D107's prior fixed-left family and signed conclusion remain as proved.

**ACCEPT** the independent symbolic supply of every ordered `[[5,3],[r]]` for exact integer r≥2 using the D111 base and the indexed formula. The three second-left negative differences are consequences of this family. Arbitrary compatible seeds and arbitrary left quotas remain open. The official audit and separate reviews **PASSED** on three retained certificates, the archived D105-to-D106 transition and four D111 probes. No new numerical profile, original or finite certificate was produced. [Proof](ORDINARY_EXTREME_SPINE_GROWTH.md) · [Evidence](../evidence/validation/LCL_ORDINARY_EXTREME_SPINE_GROWTH_001/README.md) · D112

## LCL-ORDINARY-Q3-2-ODD-COMPLEMENTARY-SUPPLIER-001

**ACCEPT** direct ordinary graceful supply of ordered `[[q,3],[2]]` at exact odd q≥5 with pins `s:0=0`, `s:1=q+9`, `b:1:0=1`. An explicit nine-vertex core leaves labels [4,q+4] and weights [3,q+3]. R226 partitions them into (q−1)/2 reflected pairs, one forced half-edge and one midpoint loop. The midpoint alone supplies the lower-host quota one, and the higher host receives q labels. The explicit indexed allocation independently gives the complete weight spectrum. The signed differences −1, −(q+5)/2 and −(q+6) at the second-left terminals describe these certificates.

Every seed satisfies D112's original-spine growth premises, making `[[q,3],[r]]` for odd q≥5 and r≥2 a prospective application. The audit and separate reviews **PASSED** for the retained D111 boundary and four probes. No new numerical profile, original or certificate was produced. [Proof](ORDINARY_Q3_2_ODD_COMPLEMENTARY_SUPPLIER.md) · [Evidence](../evidence/validation/LCL_ORDINARY_Q3_2_ODD_COMPLEMENTARY_SUPPLIER_001/README.md) · D113

## LCL-ORDINARY-Q3-2-EVEN-COMPLEMENTARY-SUPPLIER-001

**ACCEPT** direct ordinary graceful supply of ordered `[[q,3],[2]]` for exact even integers q≥6 at pins `s:0=0`, `s:1=q+9` and `b:1:0=1`. The necessary degree-parity identity forces the second physical left-center label to be odd. The independently supplied core reverses the numerical host order from D113. Its q/2 reflected pairs and forced higher-host singleton attain the lower/higher quotas (q−2,3) without a midpoint. The indexed assignment independently exhausts both full inventories.

The supplied seeds satisfy the D112 conditional growth premises. With D107 and D113, this identifies prospective combined coverage of `[[q,3],[r]]` for q≥4 and r≥2. The official q=6 certificate, retained D111 positive, four probes and two independent reviews **PASSED**. The pair flip conserved both inventories and failed quotas. [Proof](ORDINARY_Q3_2_EVEN_COMPLEMENTARY_SUPPLIER.md) · [Evidence](../evidence/validation/LCL_ORDINARY_Q3_2_EVEN_COMPLEMENTARY_SUPPLIER_001/README.md) · D114

## LCL-ORDINARY-QA-2-ODD-ODD-COMPLEMENTARY-SUPPLIER-001

**ACCEPT** direct ordinary supply of exact ordered `[[q,a],[2]]` at `s:0=0`, `s:1=q+a+6` and `b:1:0=1` for independently chosen exact odd integers q≥5 and a≥3. The independent core leaves R=[4,m−5], D=[3,m−6]. Its R226 integral lower quota is a−2, supplied by the midpoint and `j=(a−3)/2` complete pairs. The centered interval is reflection invariant and its complement gives the q higher-host labels. The direct image identity gives exact weight multiplicities, independently of the R226 projection.

The formula agrees pointwise with D113 at a=3 throughout its odd q domain. D112's physical premises hold for every seed, and the corresponding three-parameter application remains prospective. The retained D111 positive, sole (5,3) boundary, all four probes and the independent reviews **PASSED**. [Proof](ORDINARY_QA_2_ODD_ODD_COMPLEMENTARY_SUPPLIER.md) · [Evidence](../evidence/validation/LCL_ORDINARY_QA_2_ODD_ODD_COMPLEMENTARY_SUPPLIER_001/README.md) · D115

## LCL-ORDINARY-QA-2-PARITY-COMPLEMENTARY-SUPPLIER-001

**ACCEPT** direct ordinary supply of exact ordered `[[q,a],[2]]` at pins `s:0=0`, `s:1=q+a+6` and `b:1:0=1` for independently chosen exact integers q≥5, a≥3 with at least one even quota. All three numerical host selections satisfy the necessary degree parity identity. An explicit core leaves complementary palettes, and the lower even host receives the innermost (ell−2)/2 whole reflected pairs. The higher host receives the forced singleton and the midpoint if present. The integral R226 quotas and direct multiplicity-one inventories both hold.

The a=3 even-q formula specializes symbolically to D114. With D115, the seeds cover all four parity combinations. Every seed meets D112's premises, and the consolidated three-parameter application is prospective. The (6,3) boundary, both retained positive rechecks, all four probes and separate reviews **PASSED**. [Proof](ORDINARY_QA_2_PARITY_COMPLEMENTARY_SUPPLIER.md) · [Evidence](../evidence/validation/LCL_ORDINARY_QA_2_PARITY_COMPLEMENTARY_SUPPLIER_001/README.md) · D116

## LCL-ORDINARY-QAR-ALL-PARITY-SUPPLIER-001

**ACCEPT** direct ordinary gracefulness of exact ordered `[[q,a],[r]]` for independent exact integers q≥5, a≥3 and r≥2 with pins `s:0=0`, `s:1=m=q+a+r+4` and `b:1:0=1`. With seed edge count n=q+a+6, the supplied R226 core and parity-dependent host selection fill the residual lower quota by j complete reflected pairs and an available midpoint precisely when the quota is odd. The seed agrees pointwise with D115 and D116, and its physical exit satisfies D112. Right growth preserves every named old incidence, introduces precisely the designated terminal indices, and completes the label and weight spectra by explicit disjoint intervals, including the empty additions at r=2.

The `[[5,3],[r]]` subfamily agrees symbolically with D112, and D107 retains its separate q=4 scope. The two retained boundaries, four controls, resource checks and separate reviews **PASSED**. [Proof](ORDINARY_QAR_ALL_PARITY_SUPPLIER.md) · [Evidence](../evidence/validation/LCL_ORDINARY_QAR_ALL_PARITY_SUPPLIER_001/README.md) · D117

## LCL-ORDINARY-QA2-2-DISJOINT-R226-SUPPLIER-001

**ACCEPT** direct ordinary graceful supply for exact ordered `[[q,a,2],[2]]` at independent exact odd integers q≥5 and a≥3 and pins `(0,m,1)` on the entrance, exit and right center, where m=q+a+9. An independently labeled ten-vertex core leaves R=D=[3,m−7]. The independently reserved L/C batch supplies two leaves at each host. The complementary L/H batch assigns whole reflected pairs and the two forced higher leaves, meeting quotas a−3 and q−1. The two reserved label palettes and two difference palettes partition the global residual inventories. The physical L is shared, with distinct named slots and unchanged label. The direct multiplicity-one proof supplies the exact original and verifies D112's prerequisites.

The sole boundary for `[[5,3,2],[2]]`, retained D111 recheck, four controls and separate reviews **PASSED**. In particular, the overlap probe demonstrates that both local feasibility checks can pass while the global resource partition fails. [Proof](ORDINARY_QA2_2_DISJOINT_R226_SUPPLIER.md) · [Evidence](../evidence/validation/LCL_ORDINARY_QA2_2_DISJOINT_R226_SUPPLIER_001/README.md) · D118

## LCL-ORDINARY-QAC-2-EVEN-C-DISJOINT-R226-SUPPLIER-001

**ACCEPT** direct ordinary graceful supply of exact ordered `[[q,a,c],[2]]` at independent exact odd q≥5, odd a≥3 and even c≥2, with `s:0=0`, `s:1=q+a+c+7` and `b:1:0=1`. On the D118 core, opposite-parity progressions reserve Batch B even when their spans interleave. Its reflection leaves two forced lower endpoints and c/2 complete pairs for C. The other reflection preserves the complementary Batch A pairs. Exact integral local quotas, disjoint named slots, and global label and weight partitions complete the original, with symbolic agreement with D118 at c=2. The seeds meet D112’s premise.

The sole `[[5,3,4],[2]]` certificate, retained D118 formula agreement and recheck, four controls and separate reviews **PASSED**. [Proof](ORDINARY_QAC_2_EVEN_C_DISJOINT_R226_SUPPLIER.md) · [Evidence](../evidence/validation/LCL_ORDINARY_QAC_2_EVEN_C_DISJOINT_R226_SUPPLIER_001/README.md) · D119

## LCL-ORDINARY-QAC-2-ODD-C-DISJOINT-R226-SUPPLIER-001

**ACCEPT** direct ordinary graceful supply of exact ordered `[[q,a,c],[2]]` for independent exact odd q≥5, a≥3 and c≥3 at pins `(0,q+a+c+7,1)` on entrance, exit and right center. The centered Batch B interval removes the arithmetic A midpoint from A and gives B a distinct eligible midpoint. Exact local R226 projections, direct edge-weight bijections and globally disjoint reservations fill every original named slot. D112's physical premises hold. D119's parity progressions and D120's centered interval together cover every exact c≥2 at the stated odd q and a bounds, with right quota two.

The sole `[[5,3,3],[2]]` certificate, retained D119 checker-only comparison, four controls and separate reviews **PASSED**. [Proof](ORDINARY_QAC_2_ODD_C_DISJOINT_R226_SUPPLIER.md) · [Evidence](../evidence/validation/LCL_ORDINARY_QAC_2_ODD_C_DISJOINT_R226_SUPPLIER_001/README.md) · D120

## LCL-ORDINARY-QAC-2-TWO-ODD-ONE-EVEN-ROLE-TRANSPORT-001

**ACCEPT** the D119 transport on exact ordered `[[q,a,c],[2]]` with one even left quota at least two and two odd left quotas at least three, one at least five, at pins `(0,q+a+c+7,1)`. Use the even index for C, the least qualifying odd index for H, and the remaining index for L. The bijection retains each terminal index and every original incidence, with no change to D119's numerical allocations, R226 projections or spectra. The physical D112 premises hold. The retained D119 identity-order formula agreement and checker recheck, all four probes and both reviews passed. Nonidentity placements follow from the symbolic proof. [Proof](ORDINARY_QAC_2_TWO_ODD_ONE_EVEN_ROLE_TRANSPORT.md) · [Evidence](../evidence/validation/LCL_ORDINARY_QAC_2_TWO_ODD_ONE_EVEN_ROLE_TRANSPORT_001/README.md) · D121

## LCL-ORDINARY-QAC-2-TWO-EVEN-FIXED-CORE-CLASSIFICATION-001

**ACCEPT** the exact classification for the D118 labeled core, with physical H,L,C at indices 0,1,2 on `[[q,a,c],[2]]` at even q≥6, even c≥2 and odd a≥3. Completion exists exactly when a≥5 or c≤q−4. At a=3 within the cutoff, the opposite-parity progression gives two lower vacancies in B. At a≥5 the interval with its midpoint removed gives four lower vacancies in B for every even c≥2. Each branch uses two disjoint R226 reservations and supplies both original graceful bijections and D112 premises.

At a=3 and c≥q−2, the residual permutation preserves each parity sum and forces 3 and 4 to H. It requires all c+2 L/C labels to share one parity class, whose capacity is too small. This excludes all completions of the specified core. Two new certificates, the independently bound obstruction, retained D119 checker recheck, four controls and separate reviews **PASSED**. [Proof](ORDINARY_QAC_2_TWO_EVEN_FIXED_CORE_CLASSIFICATION.md) · [Evidence](../evidence/validation/LCL_ORDINARY_QAC_2_TWO_EVEN_FIXED_CORE_CLASSIFICATION_001/README.md) · D122

## LCL-ORDINARY-U3U-2-MODIFIED-SHARED-MIDDLE-CORE-001

**ACCEPT** direct ordinary graceful supply for exact ordered `[[u,3,u],[2]]` at all exact even integers u≥6 and pins (0,2u+10,1). The independent ten-vertex labeled core preserves the original incidences and moves the reserved weight-one edge to physical M at center label m−6. A central interval with one label and difference removed forces M's index 1 in Batch A. Batch B supplies M's index 2 by an isolated half-edge and uses four forced translation chains at Z. The local R226 projections, disjoint named slots and complete global resource partitions yield both full graceful bijections. The seeds meet D112's physical premises. The new original and certificate, retained D122 positive and adverse bindings, and four controls **PASSED** separate reviews. D122's exact obstruction retains its own fixed-core scope. [Proof](ORDINARY_U3U_2_MODIFIED_SHARED_MIDDLE_CORE.md) · [Evidence](../evidence/validation/LCL_ORDINARY_U3U_2_MODIFIED_SHARED_MIDDLE_CORE_001/README.md) · D123

## LCL-ORDINARY-Q3C-2-UNEQUAL-MODIFIED-SHARED-MIDDLE-CORE-001

**ACCEPT** the direct modified-core ordinary graceful supplier for exact ordered `[[q,3,c],[2]]` with independently chosen exact even q,c≥6 and q≠c at pins (0,q+c+10,1). The q+1 central interval and c-element complement separate the two physical outer quotas. Deletion of one reflected resource in A forces M index 1. An isolated half-edge supplies M index 2 while four translation chains force the Z assignments in B. Both local integral allocations and the named global partitions give the full original graceful bijections. D123 is the pointwise symbolic specialization at equality and D112's physical premises hold. The sole unequal certificate, one D123 recheck and comparison, four controls and separate reviews **PASSED**. D122's obstruction retains its original fixed-core scope. [Proof](ORDINARY_Q3C_2_UNEQUAL_MODIFIED_SHARED_MIDDLE_CORE.md) · [Evidence](../evidence/validation/LCL_ORDINARY_Q3C_2_UNEQUAL_MODIFIED_SHARED_MIDDLE_CORE_001/README.md) · D124

## LCL-ORDINARY-QACR-CONSOLIDATED-SEED-D112-GROWTH-001

**ACCEPT** the ordinary graceful supplier for exact ordered `[[q,a,c],[r]]`, exact r≥2, on precisely the positive D118–D124 left-quota union at pins (0,q+a+c+r+5,1). The dispatch separates the all-odd, one-even and ordered even–odd–even cases, including the accepted priority where two cores apply. With seed edge count n=q+a+c+7, the indexed D112 application preserves every old label except the exit and supplies each new named right terminal with n+k−2. The direct partitions prove both complete original spectra, including the empty inserted bands at r=2. The all-even parity obstruction persists at these physical pins for every r≥2. Seven retained positive rechecks and dispatches, the D121 and D122 read-only inspections, four controls and separate reviews **PASSED**. [Proof](ORDINARY_QACR_CONSOLIDATED_SEED_D112_GROWTH.md) · [Evidence](../evidence/validation/LCL_ORDINARY_QACR_CONSOLIDATED_SEED_D112_GROWTH_001/README.md) · D125

## LCL-ORDINARY-634-2-MODIFIED-SHARED-MIDDLE-CORE-001

**ACCEPT** ordinary graceful supply on the single retained `[[6,3,4],[2]]` original at pins (0,20,1) via the D123 modified core. The A deletion and B's three complementary translation chains fill exact disjoint named slots, with one M vacancy filled per batch. The direct inventories are complete and D112's physical premises hold. The new certificate, retained D124 recheck, D122 read-only inspection, four controls and separate reviews **PASSED**. This supplies the sole previously uncovered seed within D125's ordered even–odd–even minima, preserving D122's original fixed-core obstruction and the historical D125 coverage record. [Proof](ORDINARY_634_2_MODIFIED_SHARED_MIDDLE_CORE.md) · [Evidence](../evidence/validation/LCL_ORDINARY_634_2_MODIFIED_SHARED_MIDDLE_CORE_001/README.md) · D126

## LCL-ORDINARY-QAC-2-TWO-EVEN-OUTER-ODD-ROLE-TRANSPORT-001

**ACCEPT** ordinary graceful supply by named incidence transport on exact ordered `[[q,a,c],[2]]` with the unique odd quota at index 0 or 2 and at least three, both evens at least two and one even at least six. At pins (0,q+a+c+7,1), the canonical supplier dispatch and least qualifying even index preserve actual slots, all numeric inventories and R226 projections by a proved forward and inverse correspondence. D112's physical premises hold. D122–D126 supply the canonical middle-odd order with first even quota at least six. D128 records the literal middle-odd scope gap. Five retained rechecks and canonical comparisons, a D122 obstruction inspection, all four controls and separate reviews **PASSED**. [Proof](ORDINARY_QAC_2_TWO_EVEN_OUTER_ODD_ROLE_TRANSPORT.md) · [Evidence](../evidence/validation/LCL_ORDINARY_QAC_2_TWO_EVEN_OUTER_ODD_ROLE_TRANSPORT_001/README.md) · D127

## LCL-ORDINARY-4A4-2-MODIFIED-SHARED-MIDDLE-CORE-001

**ACCEPT** ordinary graceful supply for exact ordered `[[4,a,4],[2]]` for every exact odd integer a≥3 at pins (0,a+15,1). The modified core retains the A midpoint at X while every intact reflected pair goes to M. The M contributions are a−2 and one, and the actual indexed inventories are complete. The proof handles the a=3 endpoint equalities and its zero intact-pair count symbolically. The sole `[[4,5,4],[2]]` certificate, D126 retained recheck and four controls **PASSED** separate reviews. D112's physical premises hold. D127's literal theorem covers outer odd positions. The earlier canonical middle-odd suppliers require the first even quota to reach six, so middle-odd orders with first even quota below six and last even quota at least six remain outside those literal statements. The same role correspondence suggests a separate consolidation. [Proof](ORDINARY_4A4_2_MODIFIED_SHARED_MIDDLE_CORE.md) · [Evidence](../evidence/validation/LCL_ORDINARY_4A4_2_MODIFIED_SHARED_MIDDLE_CORE_001/README.md) · D128

## D129 unified modified-core quota supplier

**ACCEPT** the unified modified-core supplier on exact ordered `[[q,a,c],[2]]` for independent even q,c≥4 and odd a≥3, at pins (0,q+a+c+7,1). The central interval's intact pairs split into (q−4)/2 for X and (a−3)/2 for M. The midpoint and forced rows complete A's quotas (q−1,a−2), and B's forced chains and isolated middle row complete (1,c). Exact named reconstruction supplies both full inventories. The sole `[[6,5,8],[2]]` certificate, D126 and D128 pointwise comparisons and rechecks, four controls and separate reviews **PASSED**. D123 and D124 agree symbolically. D112's premises hold. [Proof](ORDINARY_QAC_2_UNIFIED_MODIFIED_SHARED_MIDDLE_CORE.md) · [Evidence](../evidence/validation/LCL_ORDINARY_QAC_2_UNIFIED_MODIFIED_SHARED_MIDDLE_CORE_001/README.md) · D129

## D130 exact quota-two modified-core classification

**ACCEPT** the exact D123 modified-core classification on `[[2,a,c],[2]]` at (0,a+c+9,1) for independently chosen odd a≥3 and even c≥4. The unique X vacancy must receive t+a−1 by the residual weight sum. A completion exists exactly at a≤c−1. In every completion the coordinate cycle from U through L forces all M labels, with the complement fixed at Z. Two disjoint R226 reservations explicitly supply the positive sector and the independent sum bound excludes all completions of the specified core in the negative sector. The positive boundary certificate, adverse original binding, D129 retained recheck, four controls and separate reviews **PASSED**. The positive supplier meets D112's physical premises. [Proof](ORDINARY_2AC_2_MODIFIED_CORE_CLASSIFICATION.md) · [Evidence](../evidence/validation/LCL_ORDINARY_2AC_2_MODIFIED_CORE_CLASSIFICATION_001/README.md) · D130

## D131 repeatable ordinary spine deficit transition

**ACCEPT** the conditional sign-independent ordinary spine transition from a supplied named graceful prefix with n edges and frontier deficit δ. Appending one actual one-center section with exact positive quota r is admitted by the fixed reflection and reserved palettes precisely at r≥δ, and returns r−δ. Every admitted finite sequence closes, including constant and nondecreasing positive sequences from a D112-compatible seed. The fixed-final-alphabet realization writes each physical label once, preserves both resource inventories and leaves only the next actual connector crossing each completed boundary. D105 and D130 seed rechecks, D104 scope custody, four controls and both independent reviews **PASSED**. [Proof](ORDINARY_SPINE_DEFICIT_TRANSITION.md) · [Evidence](../evidence/validation/LCL_ORDINARY_SPINE_DEFICIT_TRANSITION_001/README.md) · D131

## D132 two-center affine ordinary spine transition

**ACCEPT** a conditional ordinary affine transition from a supplied D131 state to one actual two-center section with independently specified positive quotas q,a. The canonical construction admits reflection when δ matches a quota and translation when n−δ matches one, and returns the other quota. For n≥q+a+2 this is the exact existence condition for any single affine embedding of the supplied old labels. The normalized state closes on admitted mixed lists, with an immutable fixed-final-alphabet realization and a symbolic bridge from deficit zero. Both retained seed rechecks, D131 and D104 bindings, four controls and both reviews **PASSED**. [Proof](ORDINARY_SPINE_TWO_CENTER_AFFINE_TRANSITION.md) · [Evidence](../evidence/validation/LCL_ORDINARY_SPINE_TWO_CENTER_AFFINE_TRANSITION_001/README.md) · D132

## D133 arbitrary-center affine obstruction

**ACCEPT** the quantified obstruction to appending one original spine section with h≥3 positive-quota centers, total terminal quota Q and n≥h+Q, under a single integer affine isometry of the supplied prefix. After complement if necessary, the only canonical bands are center labels [0,h−1], old labels [h,n+h] and high suffix labels [n+h+1,m]. The original connector forces a high index κ at w. Exact sums and an independent weight induction force lower terminals to h−1 and upper terminals to zero, leaving intermediate centers without terminals. The obstruction also holds for any old relabeling that retains one consecutive old label interval and actual old spectrum [1,n]. The h=2 degeneration recovers D132's matching rule. The two retained checker rechecks, three archived bindings, four controls and both separate reviews **PASSED**. [Proof](ORDINARY_SPINE_ARBITRARY_CENTER_AFFINE_OBSTRUCTION.md) · [Evidence](../evidence/validation/LCL_ORDINARY_SPINE_ARBITRARY_CENTER_AFFINE_OBSTRUCTION_001/README.md) · D133

## D134 repeatable piecewise cut-spectrum spine transition

**ACCEPT** the exact two-translation old-spectrum criterion: (C+s) must avoid the old noncrossing weights. **ACCEPT** the D134 ordinary piecewise spine transition for every fixed odd h=2p+1≥3 under its explicit symmetric quotas, cut-spectrum and split conditions. It allocates disjoint terminal transpositions, flips actual frontier polarity, and returns n_new−2c_new=h−1 and d_new−c_new=p+1. A symbolic path initializer from a supplied maximum-port prefix makes the domain nonvacuous and yields repeatable vectors for every such h. Admitted finite lists close, with exact changing weight bands and immutable assigned labels in the final alphabet. Both retained rechecks and cut inspections, all four bindings, four controls and both separate reviews **PASSED**. [Proof](ORDINARY_SPINE_PIECEWISE_CUT_SPECTRUM_TRANSITION.md) · [Evidence](../evidence/validation/LCL_ORDINARY_SPINE_PIECEWISE_CUT_SPECTRUM_TRANSITION_001/README.md) · D134

## D135 general displacement-cycle allocation

**ACCEPT** a sufficient nonsymmetric displacement supplier for the D134 return state at fixed odd h=2p+1≥3 with even Q≥h+1, n≥h+Q and zero physical quota moment. A bounded integer walk and stack extract directed displacement cycles. The chosen widths W and maximal lower prefix T give a sufficient test W−T≤Q−k, with independent uniform sufficient capacity Q≥pN+2p−1. The admitted nonsymmetric family is infinite for every fixed odd h≥5. Each accepted allocation preserves both named inventories, the physical frontier and its returning cut-spectrum invariant. Mixed finite lists retain immutable final emission and exact transformed difference bands. D134's symmetric rule retains its own sufficient domain. Both archived rechecks, both cut inspections, five archive bindings, four controls and separate reviews passed. [Proof](ORDINARY_SPINE_GENERAL_DISPLACEMENT_CYCLE_ALLOCATION.md) · [Evidence](../evidence/validation/LCL_ORDINARY_SPINE_GENERAL_DISPLACEMENT_CYCLE_ALLOCATION_001/README.md) · D135

## D136 interleaved rotation-packet allocation

**ACCEPT** a coefficient-one sufficient supplier in D134's exact fixed odd return state with the necessary zero weighted quota moment. Rotation packets interleave disjoint residue-class cycles, matching virtual masses while charging only integer complete-packet token uses. The balanced residue has R<2p(2p−1), so the combined two-band packing passes at Q≥N+(2p−1)(2p(p−1)+1). A symbolic family at every p≥2 exceeds D135's total available width under its selected separate spans and passes D136. For p≥3 this family can be nonsymmetric. Admitted lists can mix D134–D136 at fixed h and retain both inventories, exact physical return and immutable final labels. Both archived rechecks, both cut inspections, all six bindings, four controls and separate reviews passed. [Proof](ORDINARY_SPINE_INTERLEAVED_ROTATION_PACKET_ALLOCATION.md) · [Evidence](../evidence/validation/LCL_ORDINARY_SPINE_INTERLEAVED_ROTATION_PACKET_ALLOCATION_001/README.md) · D136

## D137 mixed-multiplicity cut-state bridge and rigidity

**ACCEPT** the general two-translation compatibility h=p+p'+1 and forced polarity flip on exact D134 cut states with even H and n≥h+Q, one physical section and preserved old cut membership. The exterior forest and actual incidence widths force every new center below the return cut, giving the necessary crossing count. For h=2p'+1 the state is fixed in this scope. The canonical bridge works with either physical multiplicity parity, Q≥h+1, zero canonical moment at p' and a band-preserving asymmetric allocation. Q≥N+L(L−1)(L−2)/2+L−1 for L=p+p' suffices. Compatible finite lists retain both exact inventories and immutable final labels. Two retained rechecks, two declared cut inspections, seven archive bindings, four controls and separate reviews passed. [Proof](ORDINARY_SPINE_MIXED_MULTIPLICITY_CUT_STATE_BRIDGE.md) · [Evidence](../evidence/validation/LCL_ORDINARY_SPINE_MIXED_MULTIPLICITY_CUT_STATE_BRIDGE_001/README.md) · D137

## D138 canonical placement rigidity and role-independent moment obstruction

**ACCEPT** that A=h, s=Q and B=1 are forced throughout the exact D137 single-section placement class. Distinct actual incidence collisions rule out a nonsingleton upper exterior, and exact gap-coordinate capacity excludes every gap center. The independent actual-weight identity includes the signed reversal correction before rigidity. Feasibility is equivalent to a numerical role bijection and a jointly band-preserving displacement permutation attaining the physical quotas. A symbolic role exchange improves on fixed-index moment admission, while a dominant-increment family prevents zero moment for all roles. Moment balance leaves the exact displacement problem open. Two archived rechecks, two cut inspections, eight bindings, five controls and separate reviews passed. [Proof](ORDINARY_SPINE_CANONICAL_PLACEMENT_RIGIDITY.md) · [Evidence](../evidence/validation/LCL_ORDINARY_SPINE_CANONICAL_PLACEMENT_RIGIDITY_001/README.md) · D138

## D139 two-cut boundary-leaf bridge

**ACCEPT** the exact four-class old-incidence resource calculus and the three-translation bridge for a strengthened D134 p=1 state with a named degree-one boundary leaf. The declared physical quotas (2t+1,2b,1) for t,b≥1 with n≥Q+4 escape every D138 role assignment. One distinguished old edge changes by Q−t and the two different terminal coordinate holes allow moment 2t. The ordinary return always holds, and b≥2 is exact for the stronger return in this construction. The symbolic D134/D137 preparation, admitted finite-list closure and immutable final-label composition are proved. Two retained rechecks and cut inspections, nine bindings, seven controls and separate reviews passed. [Proof](ORDINARY_SPINE_TWO_CUT_BOUNDARY_LEAF_BRIDGE.md) · [Evidence](../evidence/validation/LCL_ORDINARY_SPINE_TWO_CUT_BOUNDARY_LEAF_BRIDGE_001/README.md) · D139

## D140 exact two-cut quota classification

**ACCEPT** the exact physical quota domain (2t+z,2b,z) with t,b,z≥1 and b+z≥3 in the fixed D139 positive-gap placement with K fixed, the strengthened input and n≥Q+4. Both unit-shift chains are forced. The remaining interval bijections consist of fixed points and adjacent transpositions, and their total capacity is z+b−1. The deterministic lower-first rule returns the actual center-1 leaf at zero-based index L−2ell and preserves the exact resource inventories. It recovers D139 pointwise on z=1,b≥2 and adds b=1,z≥2, with all-role D138 escape on b=1,z≥3. The unchanged symbolic preparation and finite composition with immutable final labels persist. Two retained comparisons and rechecks, two cut inspections, ten archived bindings, seven controls and separate reviews passed. [Proof](ORDINARY_SPINE_TWO_CUT_EXACT_QUOTA_CLASSIFICATION.md) · [Evidence](../evidence/validation/LCL_ORDINARY_SPINE_TWO_CUT_EXACT_QUOTA_CLASSIFICATION_001/README.md) · D140

## D141 canonical boundary-block spectral obstruction

**ACCEPT** the quantified obstructions for the exact canonical exterior three-translation class with preserved designated membership and a D134 return. The missing maximum forces R⊆[d,h+c−1] and the actual crossing count imposes h=p+p'+1, giving R⊆[d,d+p'−1]. The noncrossing minimum and empty-P first-gap exclusions apply to actual reserved incidences. At p=p'=1 a successful singleton uses a degree-one vertex with weight d and neighbor n−1 in oriented coordinates. D140 and D139 preparatory leaf strips exclude k≥2 for p'=1. Every additional cut and positive gap choice fails for the independently supplied D134 p=1 non-leaf family at h=3, within this class. The valid D139 and D140 singleton domains persist. Two retained comparisons and rechecks, two cut inspections, eleven archived bindings, eight controls and separate reviews passed. [Proof](ORDINARY_SPINE_BOUNDARY_BLOCK_SPECTRAL_OBSTRUCTION.md) · [Evidence](../evidence/validation/LCL_ORDINARY_SPINE_BOUNDARY_BLOCK_SPECTRAL_OBSTRUCTION_001/README.md) · D141

## D142 variable exteriors on the D141 non-leaf family

**ACCEPT** the exact actual old-image tests and the scoped necessary conditions. For a≤gamma, P is empty and R=[d,n−2a−2]. For a>gamma, R is empty, max P=gamma+1 and [gamma+2,d−1] is unchanged. The new frontier must have oriented label m. Membership and the shifted crossing threshold give exact old-only admission, and the resulting residual weights split by side. For B≤a the exterior forest forces B=1 and A≤h. The physical crossing balance h−3=2h_U+T_UU−T_UL holds independent of center multiplicity. The required weight r+s imposes the proved endpoint window when a≤gamma and r>A+c−1. Both actual polarities are covered. Full fresh feasibility in the remaining class and reusable supply remain unresolved. Two retained builder comparisons and checker rechecks, two cut inspections, twelve archive bindings, eight controls and separate reviews passed. [Proof](ORDINARY_SPINE_VARIABLE_EXTERIOR_BRIDGE.md) · [Evidence](../evidence/validation/LCL_ORDINARY_SPINE_VARIABLE_EXTERIOR_BRIDGE_001/README.md) · D142

## Hybrid pilot finite D105 discovery evidence

**ACCEPT** the independently reviewed finite D105 evidence for the eight ordered suffixes and both frozen embeddings, with matching named originals, old pins and ordinary final-deficit domains. Intermediate rank-gracefulness distinguishes the normalized arm. All sixteen discovery pairs were independently decided within the declared budgets. The affine control `[1],[1]` and the affine direct-leaf suffix `[0,1],[1,0]` were feasible in both arms. The other fourteen pairs reported exhaustion in both arms under the exact frozen restrictions. No joint-only feasibility contrast was observed.

Two retained direct-leaf witnesses were graceful on the complete original and failed intermediate rank gracefulness. Another witness for that same pair satisfied the rank condition. Rank validity can therefore differ between witnesses of a matched pair, without showing an existence-level separation. Optional relation extraction was unavailable because SymPy was absent. Restricted exhaustion concerns only the frozen restrictions and supplies no claim of nongracefulness.

The saved campaign reports completion of all 64 planned attempts, and the restricted integrity audit reports PASS. These operational facts are separate from the independently reviewed D105 findings. Detailed D130 data remain sealed. Old embeddings and residual difference inventories can constrain both arms before the rank predicate is applied. The completed symbolic arguments have a separate Director acceptance below. [Closeout and evidence](../handoffs/CODEX-20261124-hybrid-pilot-closeout-symbolic-reversion.md)

## Director acceptance of the pilot symbolic proof challenge

**ACCEPT** the [byte-identical proof](ORDINARY_SPINE_PILOT_AFFINE_TWO_SECTION_REDUCTION.md) at SHA-256 `fc0b5f06fbd3c00d1a739b8838c3b19f2732ba5262aa2970e40b45049a676474` within its written premises. The fixed affine translation by A of an independently supplied ordinary graceful maximum-frontier prefix reduces two-section feasibility in both directions when A≥1, B≥3 and n≥A+B+1, preserving the exact final deficit menu and normalized intermediate rank predicate. The exact maximum-cut-gap placement with maximum-cut weights n−1,n, shift B−2 and max(A−1,B)<n−1 cannot supply n−1. The affine branch-entry balance and the actual difference-sum obstruction for the balanced `[2],[1]` case are confined to that placement. All three fixed `[0,1],[1,0]` ordinary maximum-return formulas, the rank-valid first-section supplier, and their admitted finite block repetition and immutable final labels are accepted. The corresponding D105/D130 prediction concerns mathematical feasibility under the verified input premises. The observed D130 outcomes remain sealed. This historical acceptance does not establish a D134 return or historical novelty.

## D143 two-section cut-state return

**DIRECTOR ACCEPTED** within the exact written scope. For a supplied D134 p=1 prefix and a membership-preserving two-translation embedding with n≥H=2K, all completions in the declared class preserve frontier polarity. The actual two new spine vertices lie in a connected exterior tree, in opposite exteriors. Gap vertices are leaves at exterior hosts. A≥2, B≥1 and s≥K are necessary. A named reduced exterior graceful labeling and a physically compatible gap permutation give an exact equivalence for this class.

For A=2, B=3, s=2K−5 and independent integers r,t≥0, K≥5+2t+r, the proof supplies sections `(t,0^(1+2r+t))` and `(t,1,0^(s−2−2r−3t))`. Both actual section sizes are odd. An independently chosen five-vertex exterior extension and explicit cycle allocation determine the first used and remaining inventories and actual crossing spectrum before the second section is assembled. Exact external D134 p=1 closure at the same polarity, finite admitted repetition and immutable final-alphabet emission follow. There are zero generated numerical originals, solver calls or research searches. General allocation for arbitrary declared profiles remains open. [Proof](ORDINARY_SPINE_TWO_SECTION_CUT_STATE.md) · [Evidence](../evidence/validation/LCL_ORDINARY_SPINE_TWO_SECTION_CUT_STATE_001/README.md) · D143

## D144 physical gap allocation

**DIRECTOR ACCEPTED** within the written scope. In the declared D143 two-section class, put g=s−K. If x counts lower gap sources at upper hosts and y counts upper sources at lower hosts, then x+y=g, L=B+2y and U=A+2x. Exact individual source windows give further physical constraints. A global quota parity test follows from summing actual gap images.

For arbitrary A≥2, B≥2 with a supplied named D143 exterior labeling, the sufficient rule reserves the middle boundary and packs three explicitly mapped types into paired columns. One arithmetic test of the independently supplied quota vector determines the lower rotations, reflection pairs and mixed cycles and their required width. Admitted blocks preserve actual hosts, both gap difference bands, the named intermediate connector, exact D134 p=1 return, finite closure and immutable final labels. The proof supplies an independent exterior family for all these widths. On D143's five-vertex exterior it recovers the original cycles and admits two further independent upper-host pair quotas, extending the same odd intermediate family. The sufficient rule leaves other quota vectors outside its domain. D145 addresses exact feasibility on the fixed five-vertex exterior. [Proof](ORDINARY_SPINE_TWO_SECTION_GAP_ALLOCATION.md) · [Evidence](../evidence/validation/LCL_ORDINARY_SPINE_TWO_SECTION_GAP_ALLOCATION_001/README.md) · D144

## D145 fixed-exterior quota criterion

**DIRECTOR ACCEPTED** within its written scope. For the fixed D143 five-vertex exterior and every K≥5, the exact eligible assignments have folded distance at most two and each column has at most two coordinates. An eight-bit relative destination mask with formal physical host counts gives a proved necessary and sufficient coefficient criterion. Backward extraction preserves every physical host, endpoint, incidence and original leaf index. The middle transfer stabilizes and gives a rational generating series. The D143 and D144 positive families and the parity-passing D144 negative are recovered symbolically.

A separate admitted family uses a reflection pair at the last low source, giving a direct legal allocation for the quota vector (3,0,1+2r,2,1) in host order w,a,u,b_2,b_3 at k=r+4 for every r≥0. Rule 2 of D144 rejects by width and rule 1 by the negative computed mixed count. Exact D134 return, both intermediate inventories and finite composition hold. The criterion is confined to the fixed exterior and its D143 embedding. [Proof](ORDINARY_SPINE_TWO_SECTION_EXACT_GAP_CRITERION.md) · [Evidence](../evidence/validation/LCL_ORDINARY_SPINE_TWO_SECTION_EXACT_GAP_CRITERION_001/README.md) · D145

## D146 general-width gap criterion

**DIRECTOR ACCEPTED** within its written scope. For A,B≥2, g≥0 and all independently supplied named D143 exteriors, φ_s(i)=min(i,s+1−i) bounds each eligible folded displacement by W=max(1,A−2,B−1). Both fold parities, physical crossing predicates and all short-gap overlaps are handled by exact raw source windows and target slot tests. The 4W-bit destination mask with formal variables for every physical host and W flush stages gives a necessary and sufficient coefficient test for prescribed quotas. Predecessor extraction preserves original named leaves, both intermediate inventories, the unfinished connector, the exact D134 p=1 return in both polarities, and admitted finite composition. Fixed widths and allowed roles also give a rational generating series with a stable interior for g≥2W.

D145 is recovered pointwise, including its strict separation from the two D144 packet recipes. The D144 obstruction at B=1, the A=2 forced endpoint and the full D144 sufficient packet domain retain their scopes. The result is conditional on the supplied exterior and addresses exact allocation in the unchanged embedding. Independent exterior supply and general original-topology coverage remain open. [Proof](ORDINARY_SPINE_TWO_SECTION_GENERAL_GAP_CRITERION.md) · [Evidence](../evidence/validation/LCL_ORDINARY_SPINE_TWO_SECTION_GENERAL_GAP_CRITERION_001/README.md) · D146

## D147 independent exterior supply reassessment

**DIRECTOR ACCEPTED** within the written scope. For every supplied D143-compatible named exterior, the forced spine value is u=A+1 and the maximum label is at an actual neighbor of w. The sums of the lower host labels and the upper host indices less one over their respective exterior terminal incidences are equal. Thus either both sections have exterior terminals or neither has them. The paired exchange rule supplies named compatible exterior labelings with disjoint terminal slots, protecting actual center roles. Gap compatibility remains a separate duty in the general rule.

The original profiles (3) and (2g+4,0,0,0), g≥0, admit an independent paired-terminal exterior and explicit exact gap assignment at A=3,B=4, with a D134 return and finite composition under the D143 size conditions. Every terminal-free exterior for the same named target fails at the first upper gap source or at the three forced early gap assignments. This proves a matched existence-level advantage within D143. The separate first-no-direct and second-single-center-no-direct topology is impossible throughout the declared D143 class even with exterior terminals. [Proof and future proposal](ORDINARY_SPINE_EXTERIOR_SUPPLY_REASSESSMENT.md) · [Evidence](../evidence/validation/LCL_ORDINARY_SPINE_EXTERIOR_SUPPLY_REASSESSMENT_001/README.md) · D147

## D148 matched exterior preparation and symbolic obstruction

**DIRECTOR ACCEPTED PREPARATION.** The D105/D134 initializer has least admissible parameter c_0=12, n=54 and actual maximum frontier s:25. The independent ordered corpus comprises 320 original graphs, with 86 one-center and 234 two-center second sections. No official labeling or transfer evaluation occurred.

**DIRECTOR ACCEPTED** within the stated scope. In the D143 terminal-free arm, a first section with one center and no direct leaves and a second with two centers and at most two direct leaves has A=2, B=3+e. The first three gap sources must use w, at which at most two gap direct leaves are available. This proves complete Arm T exclusion on this topology within D143, covering 68 prespecified cases. Their audited Arm E outcomes are recorded below. [Contract and proof](../research/matched_exterior_001/CONTRACT.md) · [Preparation handoff](../handoffs/CODEX-20261124-matched-exterior-preparation.md)

## D148 official matched exterior execution

**INCOMPLETE EXECUTION / FINITE HYPOTHESIS SUPPORTED / PENDING DIRECTOR REVIEW.** The frozen one-time run recorded 451 completed audited arm dispositions and 225 complete pairs. Of the 222 complete two-center pairs, 43 have two positives, 174 have two negatives, and five are E-only. Those targets are 0132, 0134, 0140, 0142 and 0188, with all five T negatives independently computationally exhausted. All 68 high-value targets have symbolic T exclusion and independently exhausted E negatives. The three one-center controls and the independent allocator control agreed with their expected results. The first exhausted ceiling was 50,000,000 exterior recursion nodes, during Arm E of target-0226. Its completed independent T negative was retained. No paired conclusion is recorded for the remaining 12 two-center targets or the unentered one-center cases. [Execution evidence](../evidence/runs/d148-matched-exterior-001/README.md)

## Director acceptance of D148's completed finite evidence

**DIRECTOR ACCEPTED** within the frozen D143 interface and named corpus. Of the 222 complete two-center pairs, five are E-only and support finite existence. All five use independently audited computational exhaustion for Arm T. In the separate 68-case priority stratum, the symbolic Arm T obstruction and independently exhausted Arm E negatives both hold. The campaign remains **INCOMPLETE_EXTERIOR_NODE_CAP**, including 12 two-center pairs without a complete disposition. This acceptance leaves parameterized two-center exterior supply open. [Original execution evidence](../evidence/runs/d148-matched-exterior-001/README.md) · [Acceptance handoff](../handoffs/CODEX-20261124-d148-director-acceptance.md)

## D149 two-center terminal-enabled symbolic separation

**PROVED / PENDING DIRECTOR REVIEW.** For ordered original profiles (3) and (2p,2q,0,0,0,0) with independent exact integers p,q≥1 and a supplied D134 p=1 prefix of size n≥2(p+q+6), an explicit D143 supplier uses one actual exterior terminal from each section. Its reduced exterior has A=3 and B=4 for q≥2, or B=5 for q=1. Direct cycles and reflections realize every prescribed named gap quota and actual crossing predicate, including p=q=1. The exact D134 return preserves polarity and supplies both first-section inventories, the unfinished connector, admitted finite composition and immutable final labels.

The symbolic terminal-free exclusion applies more broadly to an odd-quota sole first center with no first direct leaves and all second-center quotas even. D144's parity identity rules out every terminal-free width and selected second direct-leaf subset within D143. The two-center result gives an infinite matched separation under the same interface. It extends the four specified D148 controls by topology and quotas while leaving the original finite records and their execution statuses intact. [Proof](ORDINARY_SPINE_TWO_CENTER_EVEN_QUOTA_SUPPLIER.md) · [Evidence](../evidence/validation/LCL_ORDINARY_SPINE_TWO_CENTER_EVEN_QUOTA_SUPPLIER_001/README.md)

## Director acceptance of D149

**DIRECTOR ACCEPTED** the terminal-enabled construction for ordered (3), (2p,2q,0,0,0,0) throughout its independent exact p,q≥1, n≥2(p+q+6) and D134 p=1 state domain. The acceptance includes its same-polarity return, exact intermediate and final inventories and admitted finite composition. The separate terminal-free exclusion retains its odd first-center quota, no first direct leaves and even positive second-center quotas. The target-0188 proposal remains open and unstarted. [Proof](ORDINARY_SPINE_TWO_CENTER_EVEN_QUOTA_SUPPLIER.md) · [Acceptance handoff](../handoffs/CODEX-20261124-d149-director-acceptance.md)

## D150 two-to-one exterior terminals

**PROVED / PENDING DIRECTOR REVIEW.** On the same-polarity D143 interface, every ordered (4), (2p,2q,0,0,0) with independently prescribed exact p,q≥1 and n≥2(p+q+6) on a supplied D134 p=1 prefix admits a terminal-enabled completion. The named exterior cycles reduced differences 3,5,7 and the prescribed gap allocation uses complementary parity chains. In the exact same interface, a terminal-free completion exists if and only if max(p,q)≥2. The positive terminal-free rule shifts two reflected intervals and uses the four actual terminals at a to supply the missing coordinates. Both rules have exact crossing and noncrossing spectra, full and intermediate inventories, named connectors, admitted finite composition and immutable final labels. The symbolic formula recovers the archived target-0188 witness pointwise. [Proof](ORDINARY_SPINE_TWO_TO_ONE_TERMINAL_SUPPLIER.md) · [Evidence](../evidence/validation/LCL_ORDINARY_SPINE_TWO_TO_ONE_TERMINAL_SUPPLIER_001/README.md)

## Director acceptance of D150

**DIRECTOR ACCEPTED** both D150 results on the exact named profiles (4), (2p,2q,0,0,0), input and return interface and size domain. The construction with exterior terminals covers every admitted ordered pair and the terminal-free class is feasible exactly when max(p,q)≥2. [Proof](ORDINARY_SPINE_TWO_TO_ONE_TERMINAL_SUPPLIER.md)

## D151 forced exterior roles and one-direct-leaf obstruction

**PROVED / PENDING DIRECTOR REVIEW.** Within D143, one positive first center a and no first direct leaves force reduced a=A−1 and actual terminals of a at all upper slots b=2,…,A−1. This removes the corresponding hosts from the gap. The remaining host options require that both source 0 and source A−1 use actual direct leaves of w. With at most one such leaf there is no completion, even with exterior terminals permitted. The argument applies to all 145 planned cases, independently of their ordered quotas and exterior choices. The retained n=54 prefix meets their entire size range. [Proof](ORDINARY_SPINE_ONE_DIRECT_LEAF_EXTERIOR_OBSTRUCTION.md) · [Evidence](../evidence/validation/LCL_ORDINARY_SPINE_ONE_DIRECT_LEAF_EXTERIOR_STUDY_001/README.md)

## Director acceptance of D151

**DIRECTOR ACCEPTED** within its exact D143 interface. One first center and no first direct leaves force two distinct direct gap leaves at w, and at most one available direct leaf at w excludes every allowed exterior or gap completion. The symbolic result covers the entire former 145-case stratum. [Proof](ORDINARY_SPINE_ONE_DIRECT_LEAF_EXTERIOR_OBSTRUCTION.md)

## D152 exact two-direct-leaf D143 boundary

**PROVED / PENDING DIRECTOR REVIEW.** For ordered (2r+1), (2p,2q,0,0) under the exact supplied D134 p=1 and D143 return contract with exact r,p,q≥1 and n≥2(r+p+q+4), the terminal-enabled arm is feasible precisely when r≥2 and max(p,q)≥3, or (r,p,q)=(4,2,2). The reduced exterior requires B=A+Δ, Δ dividing A−1, and lower terminal slots divisible by Δ at P, the others at Q. Under the width and actual quota conditions this describes exactly the reduced exteriors after keeping both direct leaves in the gap. The gap parity forces odd A. Explicit packets give the infinite domain, and A=5, Δ=2 gives the sole small-quota residual solution. Both positive rules preserve all names, actual spectra, both boundary inventories, both polarities and admitted finite D134 composition. [Proof](ORDINARY_SPINE_TWO_DIRECT_LEAF_BOUNDARY.md) · [Evidence](../evidence/validation/LCL_ORDINARY_SPINE_TWO_DIRECT_LEAF_BOUNDARY_001/README.md)

## Director acceptance of D152

**DIRECTOR ACCEPTED** D152 in its exact domain. The exterior deficits give the reduced classification, the terminal-enabled arm is feasible precisely in the proved general and exceptional cases, and D149 still excludes the terminal-free arm under its stated premises. The planned 76-case residual remains symbolically resolved. [D152 proof](ORDINARY_SPINE_TWO_DIRECT_LEAF_BOUNDARY.md)

## D153 topological parity and exact aggregate crossing counts

**PROVED / PENDING DIRECTOR REVIEW.** For any successful two-section D143 completion, the fresh original graph classes oriented at v have cardinalities N_low=1+C₁+D₁+T₂ and N_high=1+C₂+D₂+T₁. They satisfy N_low=2(A+x), N_high=2(B+y), where x,y count actual gap crossings by source and host side. Thus both cardinalities are even, independently of exterior selections, role assignments and actual polarity. At selected widths the necessary nonnegative counts are x=N_low/2−A and y=N_high/2−B. This is exact aggregate counting with individual host and actual image feasibility still required. The selected ordered profiles force two odd cardinalities, excluding both D143 arms. [Proof](ORDINARY_SPINE_TWO_SECTION_TOPOLOGICAL_PARITY.md) · [Evidence](../evidence/validation/LCL_ORDINARY_SPINE_TWO_FIRST_CENTER_ONE_DIRECT_LEAF_001/README.md)

## Director acceptance of D153

**DIRECTOR ACCEPTED** D153's topological parity and exact aggregate restrictions within D143. The selected D153 ordered family remains excluded in both arms. The aggregate count test is necessary and leaves per-host and image feasibility open. [Proof](ORDINARY_SPINE_TWO_SECTION_TOPOLOGICAL_PARITY.md)

## D154 symbolic preparation qualifications

**PROVED / PENDING DIRECTOR REVIEW.** On ordered (2r,2t), (2p,2q+1,0), K=r+t+p+q+4 and the fresh graph classes have sizes 2(p+q+2), 2(r+t+2). For exterior terminal counts τ₁,τ₂ and direct selection e, A=3+τ₂, B=3+e+τ₁ and the necessary crossing counts are p+q−1−τ₂ and r+t−1−e−τ₁. One actual first center has reduced label A−1. In Arm T the odd-quota second center has b=3 for either choice of e. Same-parent terminal labels can be represented by slots with exact named reconstruction. The finite hypothesis is still open. No numerical labeling or arm outcome was produced. [Qualification proof](ORDINARY_SPINE_PARITY_COMPATIBLE_EXTERIOR_QUALIFICATION.md)

## Director acceptance of D154 symbolic qualification

**DIRECTOR ACCEPTED** the D154 width and crossing-count restrictions, physical weight-two pin, terminal-free odd-center index condition and same-parent existence representation within their written scopes. The Director also accepted the separately frozen preparation. [Qualification](ORDINARY_SPINE_PARITY_COMPATIBLE_EXTERIOR_QUALIFICATION.md) · [Preparation](../evidence/validation/LCL_ORDINARY_SPINE_PARITY_COMPATIBLE_TWO_FIRST_CENTER_001/MANIFEST.json)

## D154 complete finite matched study

**INDEPENDENTLY AUDITED / PENDING DIRECTOR REVIEW.** On all 256 ordered originals with r,t,p,q∈[1,4], profiles (2r,2t) and (2p,2q+1,0), the retained n=54 D134 p=1 prefix and the exact D143 interface, 252 targets are YES/YES and four are NO/NO. Every positive uses a checked terminal-free witness, included in E on the same original. Both arms of all four negatives independently exhausted their exact domains. They have (r,t,p)=(1,1,1) and q∈[1,4]. The finite universal E claim and the finite existence of an E-only case are falsified. There are no symbolic exclusions and no incomplete arms in the run. In all saved positives A=B=3 and the sole direct leaf is in the gap, at 0→1 when p≥2 and at K−1→K when p=1. All wider parameterized construction and obstruction claims remain open. [Result and exact scope](../evidence/runs/d154-parity-two-first-center-001/README.md)

## Director acceptance of D154 execution

**DIRECTOR ACCEPTED** the 256 matched outcomes, 252 distinct positive certificates and four independently exhausted negative pairs, scoped to the frozen corpus and exact D143 return on its supplied prefix. Both finite hypotheses remain falsified. [D154 evidence](../evidence/runs/d154-parity-two-first-center-001/README.md)

## D155 exact parameterized two-first-center classification

**PROVED / PENDING DIRECTOR REVIEW.** On ordered (2r,2t), (2p,2q+1,0) for exact r,t,p,q≥1, with an independently supplied D134 p=1 prefix and n≥2(r+t+p+q+4), both D143 arms are feasible exactly when max(r,t,p)≥2. An independent terminal-free exterior with A=B=3 and two explicit gap packets supplies all positive cases. For r=t=p=1 an exhaustive reduced exterior classification and gap obstructions exclude every permitted choice for arbitrary q≥1. Both polarities, actual named quotas, first-section inventories and port, and admitted finite immutable composition are included. [D155 primary proof](ORDINARY_SPINE_TWO_FIRST_CENTER_PARAMETERIZED_CLASSIFICATION.md)

## Director acceptance of D155

**DIRECTOR ACCEPTED WITHIN EXACT WRITTEN SCOPE.** D155 establishes both-arm feasibility exactly when max(r,t,p)≥2 on its even-first ordered profiles and fixed D143/D134 return. All positives are terminal-free. The exceptional negative covers all allowed exteriors for every admitted q. The accepted scope includes exact physical and intermediate resources, both polarities and admitted immutable finite composition. [D155 proof](ORDINARY_SPINE_TWO_FIRST_CENTER_PARAMETERIZED_CLASSIFICATION.md)

## D156 exact odd-first-center D143 classification

**PROVED / PENDING DIRECTOR REVIEW.** For ordered (2r+1,2t+1), (2p,2q+1,0) with exact r,t≥0, p,q≥1 and an independently supplied D134 p=1 prefix with n≥2(r+t+p+q+5), both arms are feasible exactly when r+t≥1. Displacement parity puts the odd second center at upper index 2 for terminal-free A=B=3. An explicit two-row packet supplies all positives. For r=t=0 the width constraints and exterior-terminal balance force A=B=3 in both arms. The first three sources exhaust the lower quotas, and the remaining upper-host image sum is incompatible with the even center's positive quota. The proof gives exact inventories, the actual unfinished connector, both polarities and immutable finite composition. [D156 proof](ORDINARY_SPINE_ODD_FIRST_CENTER_PARAMETERIZED_CLASSIFICATION.md)

## Director acceptance of D156

**DIRECTOR ACCEPTED WITHIN EXACT WRITTEN SCOPE.** D156 determines both arms on its odd-first ordered profiles as feasible exactly when r+t≥1. Its accepted scope includes terminal-free supply, the all-exterior obstruction at r=t=0, exact named resources, both polarities and admitted immutable composition. [D156 primary proof](ORDINARY_SPINE_ODD_FIRST_CENTER_PARAMETERIZED_CLASSIFICATION.md)

## D157 exact alternating ordinary cut-spectrum cycle

**PROVED / PENDING DIRECTOR REVIEW.** Supply an ordinary D134 p=1 state S₀ at n=2c+2 and write d=c+2. State S₋₁ has exact crossing spectrum [d−1,n] at c. In the declared connected exterior and leaf-gap arrangement, a phase change δ=ε′−ε gives N_low=2(A+x)+δ and N_high=2(B+y)+δ. For ordered (2r+1,2t), (2p,4,0) with exact r≥2,t≥1,p≥t and n≥2(r+t+p+6), the explicit A=3,B=4 construction gives both alternating legs. D153 excludes the same original profiles in the strict interface. The proved cycle preserves physical incidences, exact full and first-boundary inventories and both polarities, and admits immutable finite composition. Every even number of admitted alternating blocks from S₀ restores its strict phase. [D157 proof](ORDINARY_SPINE_ALTERNATING_EXCEPTIONAL_SPECTRUM.md)

## Director acceptance of D157

**DIRECTOR ACCEPTED WITHIN EXACT WRITTEN SCOPE.** D157's independent S₀→S₋₁ and S₋₁→S₀ legs, phase-dependent crossing counts, exact named resources and admitted finite composition are accepted in the stated original scope. The strict D153 obstruction retains its hypotheses. [D157 proof](ORDINARY_SPINE_ALTERNATING_EXCEPTIONAL_SPECTRUM.md)

## D158 exact S₋₁ return on a sufficient mixed-column domain

**PROVED / PENDING DIRECTOR REVIEW.** For ordered (2r,2t), (2p,2q+1,0) with exact r,t,p,q≥1, a supplied D157 S₋₁ state and n≥2(r+t+p+q+4), the A=3,B=4 exterior has an independently supplied S₋₁ return when max(r,t)≥3 or when max(r,t)≥2 and q≥2. The packet's two endpoint closures have exact host quotas and crossing counts. Both phase inventories, first-boundary resources, actual unfinished uw and frontier polarities are preserved. Admitted D157 phase changes, D158 bridges and supplied strict D143 blocks compose with immutable final labels. Feasibility beyond the stated sufficient domain remains open. [D158 proof](ORDINARY_SPINE_EXCEPTIONAL_PHASE_PRESERVING_BRIDGE.md)

## D159 exact exceptional-phase boundary-state allocation

**PROVED / PENDING DIRECTOR REVIEW.** For a supplied D158 S₋₁ prefix and fixed A=3,B=4 four-host exterior, gap feasibility is exactly the prescribed quota coefficient support of a two-state transfer. For positive quotas (α,β,γ,η) at (a,b,Q,P) summing to the gap size, feasibility is equivalent to β≥4, γ≥2, α≡β≡η modulo two and γ of opposite parity. A deterministic one-switch assignment realizes the admitted quotas. For ordered (2r,2t), (2p,2q+1,0) with exact positive parameters and n≥2(r+t+p+q+4), choosing the larger first-center half-quota at b gives feasibility on this exterior exactly when max(r,t)≥2. The result includes exact named partial and full resources, the physical unfinished uw, both polarities, and admitted immutable mixed-phase composition. Other exceptional exteriors remain open. The Director accepted D158 within its original sufficient scope. [D159 proof](ORDINARY_SPINE_EXCEPTIONAL_BOUNDARY_STATE_ALLOCATION.md) · [Evidence](../evidence/validation/LCL_ORDINARY_SPINE_EXCEPTIONAL_BOUNDARY_STATE_ALLOCATION_001/README.md)

## D160 five-host exceptional-phase exterior supply

**PROVED / PENDING DIRECTOR REVIEW.** For the declared ordered three-first-center and two-second-center profiles with one actual direct leaf at the second spine vertex, an independently supplied S₋₁ input with n≥2K, and s≥K, D160 supplies named exteriors at A=B=4 and A=B=5. The wider exterior uses one actual terminal at a and one at Q. In both widths, the two-column conversion and double-displacement continuation give exact host quotas on the stated (b,Q) and (Z,P) opening domains. Both actual polarities, complete inventories, partial resources and admitted immutable composition are proved. Section terminal sums must both be even in the declared fixed-phase arrangement. All first quotas at most three exclude every allocation there, including terminal-enabled exteriors, because the neutral first center needs four gap leaves. Feasibility outside the supplied domains and scoped obstruction remains open. The Director accepted D159 without extending its four-host scope. [D160 proof](ORDINARY_SPINE_EXCEPTIONAL_FIVE_HOST_EXTERIOR_SUPPLY.md) · [Evidence](../evidence/validation/LCL_ORDINARY_SPINE_EXCEPTIONAL_FIVE_HOST_EXTERIOR_SUPPLY_001/README.md)

## D161 symbolic qualifications for the first-quota-four boundary

Within the D157 fixed S₋₁ connected crossing exterior and leaf gap, the unique actual first quota-four center is neutral at A−1 and must retain all its terminals for sources 0 through 3. Destination four forces i=s−1 at a second center of upper index two, distinct from the first upper source. B=4 forces both there. The physical parity bounds and reduced terminal-balance calculation exclude all completions at T₂=2 and exterior-terminal completions at T₂=4. Both raw exterior classes exist on every frozen original. Feasible placement bounds are A≤6, B≤7 and s≤18. The frozen default symbolic strata are 3, 36 and 60. Independent reviews are recorded as preparation evidence. Numerical arm dispositions remain unstarted. [D161 contract](exceptional_quota_four_001/CONTRACT.md) · [Evidence](../evidence/validation/LCL_ORDINARY_SPINE_EXCEPTIONAL_FIVE_HOST_QUOTA_FOUR_MATCHED_001_PREP/README.md)

## D161 matched finite separating evidence

One complete official execution on the 99 frozen named originals produced 12 YES/YES, 36 YES/NO, 33 NO/YES and 18 NO/NO matched T/E+ dispositions. Both exact gap inventories, the actual connector and the S₋₁ return on the n=74 common prefix were checked on each of the 93 affirmative arm records. All 63 numerical negatives passed independent allocation exhaustion; the distinct 42 symbolic negatives follow the frozen topology counts. Neither raw arm is absent. All completed separating witnesses in this run share A=5,B=4 with actual exterior terminal incidences 8 at host 3 and 1 at host 9 in reduced labels, and the actual direct leaf at w is a crossing in the gap. This supports the scoped finite existence hypothesis. The witness structure is a finite observation pending Director review. [D161 closeout](../evidence/runs/d161-exceptional-quota-four-001/README.md) · [Raw and derived identities](../evidence/runs/d161-exceptional-quota-four-001/MANIFEST.json)

## D162 exact odd-quota exceptional exterior classification

**PROVED / PENDING DIRECTOR REVIEW.** For actual first quotas 4,2r+1,2t+1 and second quotas 2,4 plus one direct leaf, all physical orders, an independently supplied D157 S₋₁ prefix with n≥2(r+t+10), and the declared connected crossing exterior and leaf gap, E+ is feasible for all exact r,t≥0. Terminal-free feasibility is equivalent to max(r,t)≥2. Separation occurs exactly for r,t∈{0,1}. The A=5,B=4 E+ exterior and both exact gap closures give named independent supply. The all-terminal-free parity necessity and three constructive T cases provide the converse classification. Exact first-section inventories, unfinished uw, both polarities and finite immutable composition are proved. D161 COMPLETE finite evidence is Director accepted in its original scope. [D162 proof](ORDINARY_SPINE_EXCEPTIONAL_ODD_FIRST_QUOTA_CLASSIFICATION.md) · [Evidence](../evidence/validation/LCL_ORDINARY_SPINE_EXCEPTIONAL_ODD_FIRST_QUOTA_CLASSIFICATION_001/README.md)

## D163 even second quota supply and exact scope

**PROVED / PENDING DIRECTOR REVIEW.** Under the declared connected crossing exterior and leaf gap with independent D157 exact S₋₁ input and n≥2(r+t+p+9), all physical orders of first quotas 4,2r+1,2t+1 and second positive quotas 2p,4 with the direct leaf admit the fixed D162 E+ exterior exactly when p=1 or r+t≥1, with the stated numerical role selection. The b and P double pairs have identical images and distinct host usage and crossings. Across all T exteriors feasibility is equivalent to max(r,t)≥2 for every exact integer p≥1. At p=2 the full E+ feasibility criterion is r+t≥1, by supply and exact symbolic transport of the accepted D161 finite exhaustion. The nine selected four/four separators follow by symbolic supply and the terminal-free obstruction. For p≥3 and r=t=0 the full E+ question on alternate exteriors is open. Both exact partial inventories, uw, both polarities and admitted immutable composition are proved. [D163 proof](ORDINARY_SPINE_EXCEPTIONAL_EVEN_SECOND_QUOTA_EXTENSION.md) · [Evidence](../evidence/validation/LCL_ORDINARY_SPINE_EXCEPTIONAL_EVEN_SECOND_QUOTA_EXTENSION_001/README.md)

## D164 — Four-first-center exceptional exterior qualification and diagnostic preparation

On the declared S₋₁-preserving connected crossing-exterior arrangement with four positive first centers, two positive second centers and one second direct leaf, the named original gives 2K=T₁+T₂+9, N_low=5+T₂ and N_high=4+T₁. Fixed-phase compatibility requires T₁ even and T₂ odd. For e₁,e₂ selected exterior terminals and h exterior direct leaf, A=5+e₂ and B=3+e₁+h. Compatible placements require e₂≤(T₂−5)/2 and e₁+h≤(T₁−2)/2. Reduced terminal balance gives e₁=0 iff e₂=0. The declared raw classes have T throughout and E+ iff K≥10. Within the frozen profiles, compatibility forces a physical quota-four center as the neutral host, reserves source s−1 at upper index two, and at B=4 also reserves that host at the first physically upper source. Retain every eligible physical neutral.

The frozen census has 2,304 originals, 912 both-arm symbolic exclusions and 348 additional E+ exclusions. It leaves 1,392 T and 1,044 E+ decisions. The 26 raw E+ absences belong to the both-arm exclusion stratum. No numerical outcomes were generated. The finite separation question remains open, pending Director review and separate execution authorization. [Proof and contract](exceptional_four_first_001/CONTRACT.md)

## D164 — Official partial matched results

**INCOMPLETE / PENDING DIRECTOR REVIEW.** One official invocation on the frozen 2,304-original corpus entered 429 originals and 857 arms, completing 428 pairs and 856 arms. T/E+ outcomes are 108 YES/YES, 48 YES/NO, zero NO/YES and 272 NO/NO. Independent saved-record replay of the unchanged checker and exact named reconstruction passed for all 264 completed positives. The eight numerical E+ negatives have independently exhausted incompatible gaps and matching physical strata. The other 584 negatives are symbolic, including 18 E+ raw absences. No numerical T negative completed.

The finite separation hypothesis is **UNDECIDED**. There are 1,876 unmatched pairs and 3,752 absent official arm records. Frozen symbolic qualifications already decide 1,588 of those arms. The remaining 2,164 arms on 1,236 originals genuinely lack scientific decisions within the declared arrangement. There are 928 unpaired eligible separation candidates. The observed E+ certificates all use width (6,4), terminal incidences 3–9 and 10–1, and upper index two at a second center retaining three through six gap leaves. The T certificates all use width (5,4) and the exterior direct leaf. These are observations about retained certified positives. [Official evidence](../evidence/runs/d164-exceptional-four-first-001/README.md) · [Structural contrasts](../evidence/runs/d164-exceptional-four-first-001/STRUCTURE.md)

## D165 — Exact exceptional parity-chain allocation

PROVED / PENDING DIRECTOR REVIEW. For the declared D157 exceptional arrangement on first quotas (1,1,2,4) in any physical order, the unique actual second direct leaf, and positive second quotas of odd total R, require an independently supplied prefix with n≥R+17. At fixed exterior width (6,4) and p at reduced label 10, q at 8, the exact criterion is q≥3 and R≥7 for even p, q≥4 for odd p≥3, and q≥8 for p=1. The proof uses two physical lower-host reservations per row and exact residual parity paths, including the same-parity no-P completion. It produces the original named palettes, crossing spectrum, unfinished connector, both polarities and admitted immutable finite composition.

With selectable second roles the exact criterion is R≥7 except {1,6}. This is also the full E+ criterion on the selected topology. The R<7 full-class obstruction is symbolic and the {1,6} full-class obstruction uses accepted finite exhaustion and proved symbolic transport. The T question and overall D164 separation hypothesis retain their distinct scopes. [Proof](ORDINARY_SPINE_EXCEPTIONAL_FOUR_FIRST_CENTER_PARITY_CHAIN.md)

## D166 — Exact eight-defect exceptional classification

PROVED / PENDING DIRECTOR REVIEW. In the declared D157 S₋₁ arrangement, use first quotas (1,3,4,4) in every physical order, two positive second quotas of odd total R, an actual second direct leaf, and an independent named prefix with n≥R+21. The fixed width-(6,4) exterior is feasible exactly when R≥7 and q≥3, where q is the full quota at reduced label 8. The necessary bound permits every compatible first-role selection. The four constructions use the specific roles with actual first capacities 1,3,4,4 at b,a,c₁,Z and include the zero-gap P case. They supply both exact label and weight inventories, the connector, both polarities and immutable admitted sequences.

With selectable second roles the fixed exterior and full E+ class are feasible iff R≥7. Both full-class directions are symbolic and the q bound stays fixed-exterior. Target-0428 matches the direct-leaf feature at source 11/image 16. The frozen original target-0429 admits symbolic E+ supply with source 12/image 17. Neither historical target-0429 arm is complete and its T question remains undecided. The D164 finite separation result remains UNDECIDED. [Proof](ORDINARY_SPINE_EXCEPTIONAL_FOUR_FIRST_CENTER_EIGHT_DEFECT.md)

## D167 — Exact exceptional reservation types and semilinear quota support

PROVED / PENDING DIRECTOR REVIEW. For the common D165/D166 named terminal-exchange geometry of width (6,4), fix any positive actual first-center quota inventory of even total F and use positive second quotas p,q of odd total R on their selected physical roles. An independently supplied D157 S₋₁ prefix requires n≥F+R+9. The feasible second pairs are exactly a finite union of the valid type bases plus their available nonnegative combinations of (0,4), (2,2), (4,0). The exact weak-order type definition and reversible compression give k₀≤14F−8. The arithmetic membership table and unique residual parity matching reconstruct the named requested pair with both exact resource inventories, the literal unfinished connector, both polarities and immutable admitted finite composition. The catalog can be empty.

The four forced neutral leaves require α_Z≥4. The right boundary gives q≥2 even with residual neutral capacity, and q=2 additionally forces neutral images 4 and 5, so α_Z≥6. Both D165 and D166 controls are represented and all three period vectors occur symbolically. No general claim over alternate width-(6,4) geometries, other widths, T or ordinary nongracefulness follows. [Proof](ORDINARY_SPINE_EXCEPTIONAL_RESERVATION_SEMILINEAR.md)

## D167 Director acceptance and D168 residue-class compression

The Director accepted D167 within its exact written scope at scientific checkpoint `05858980436e518817f03cd9454e672c1573dc0a`. The sharper bound, all three generators and both boundary-capacity conclusions retain their original premises. The intervening documentation-only commit `3fe3b4ef04695d6527196d2e3572281e089e55fe` is the amended start of D168. The Director accepted its literature records as scoped preparation. D167's evidence identities and the unresolved source checks remain in their original files.

**D168 PROVED / PENDING DIRECTOR REVIEW.** For a fixed independently supplied D157 exceptional crossing exterior and fixed named lower-gap inventory, exactly two eligible upper hosts at any fixed separation `ρ≥1` admit unique residual matches after legal reservations. The actual source and destination rows can have different endpoints. Reversible long-gap compression gives a finite catalog with `k₀+A≤(N_marks−1)(G+ρ−1)`. Both directional flow counts include the offset `−ℓ` and give the same `a`. The exact residual upper-quota support is a union of base-plus-generator sets using the available `(2a,2ρ−2a)`. Auxiliary bases can have zero residual capacities. Topology, full center positivity and prefix size are required on the requested pair. Bounded integer extraction reconstructs the actual named original, exact return and inventories, unfinished connector, both polarities and admitted immutable composition.

D167's separation-two controls recover all three generators. The frozen D164 target-0428 T record agrees with the separation-one formulation and has no expandable gap for its saved reservation. Neither target-0429's T status nor the D164 historical record changes. The result is conditional on supplied exterior data. [D168 proof](ORDINARY_SPINE_EXCEPTIONAL_TWO_UPPER_HOST_RESIDUE_COMPRESSION.md)

## D168 Director acceptance and D169 role-exchanged supplier

The Director accepted D168 within its exact supplied-exterior scope at checkpoint `372a88fa6aba52e1b6749f8dab0ef2e9d695adf9`. D167's scientific checkpoint and the separate accepted literature documentation checkpoint retain their distinct evidence identities.

**D169 PROVED / PENDING DIRECTOR REVIEW.** In D163's open corner r=t=0 and p≥3, put the actual quota-2p second center at Q and the quota-four second center at P, retaining the width-(5,4) E+ reduced template and all original named incidences. The four neutral reservations, L_4 at b and H_10 at w leave exact displacement-two residue repairs with three P gap leaves and 2p Q gap leaves. The construction applies at p=3 where the direct-leaf image first meets K, and gives the exact S₋₁ return, both intermediate palettes, literal unfinished connector, both polarities and admitted immutable finite composition.

On the full declared D163 family, E+ and the union of both arms are feasible iff p≠2 or r+t≥1. T remains feasible iff max(r,t)≥2. Separation holds exactly when r,t∈{0,1} and (p,r,t)≠(2,0,0). D163's original ordered fixed-exterior classification remains in force. The full E+ negative at p=2,r=t=0 still uses the accepted D161 finite exhaustion and D163 symbolic transport. The T obstructions are symbolic. These conclusions concern the specified placement and phase class. [D169 proof](ORDINARY_SPINE_EXCEPTIONAL_SECOND_ROLE_EXCHANGE.md)

## D170 — Width-(6,4) witnessed-population coverage and Q-tail supply

**PROVED — PENDING DIRECTOR REVIEW.** The D165–D166 numerical role menu contains the actual saved E+ certificates for all 108 completed D164 E+ positives. The four first-inventory counts are 40, 12, 48 and 8 for (1,1,2,4), (1,1,4,4), (1,2,3,4) and (1,3,4,4), respectively. Verified original and archive bindings, actual ports and resource inventories are in the D170 evidence. D167 gives independent inventory-driven selection and extraction. No scientific engine was run.

On that template a compatible ((p,q)) assignment supplies ((p,q+2j)) on the requested independently initialized original for every integer (jge0) with its own size admission. Each tail step fills precisely the added folded source and destination cells at Q, preserving all old folded assignments. For first inventories (1,1,4,4) and (1,2,3,4), twelve verified fixed bases and this growth prove exact ordered template feasibility for (1le ple6), (q>0) of opposite parity, iff (qge3) and (p+qge7). With selectable second roles and (min(p,q)le6), full E+ on the declared D157 arrangement is feasible iff (p+qge7). Named inventories, both polarities and admitted immutable composition are proved. D164 remains INCOMPLETE / UNDECIDED. Target-0429 is separate from the selected population and its T remains unresolved.

[Proof](ORDINARY_SPINE_EXCEPTIONAL_ROLE_MENU_COVERAGE.md) · [Evidence](../evidence/validation/LCL_ORDINARY_SPINE_EXCEPTIONAL_ROLE_MENU_COVERAGE_001/README.md)

## D171 — Unbounded P-growth on the two additional first inventories

**PROVED — PENDING DIRECTOR REVIEW.** On the declared D157 connected crossing-exterior arrangement with independent named S₋₁ input, four positive first centers of inventory (1,1,4,4) or (1,2,3,4), two positive second quotas of odd sum R and the original direct leaf at w, the ordered width-(6,4) template is feasible exactly when q≥3 and R≥7. The full E+ class with selectable second roles is feasible exactly when R≥7. Both quota magnitudes are unrestricted subject to the individual size and phase hypotheses. Four parameterized minimum-Q constructions, four directly proved boundary tables and D170 Q-tail growth supply the result. Exact named resources, both polarities and admitted immutable composition follow. D170's earlier fixed-base evidence and scoped theorem are Director accepted. [D171 proof](ORDINARY_SPINE_EXCEPTIONAL_P_GROWTH.md) · [Evidence](../evidence/validation/LCL_ORDINARY_SPINE_EXCEPTIONAL_P_GROWTH_001/README.md)

## D172 — Alternate exceptional exterior diagnostic preparation

**PREPARED / PENDING DIRECTOR REVIEW.** The matched question is whether an independently verified alternative E+ exterior succeeds on a frozen original whose complete width-(6,4) role menu is independently excluded. The exact named population has 396 originals outside four previously classified first inventories, zero historical D164 completed pairs, and the same independently supplied D157 prefix in both arms. The D167 translation moment excludes all 180 all-even first-inventory M menus. The remaining cases and alternative arm outcomes are undecided. The new folded consumer retains exact live destination occupancy and all physical quotas, with a distinct raw audit. No scientific run or fixture evaluation occurred. [Contract](exceptional_alternate_exterior_001/CONTRACT.md) · [Evidence](../evidence/validation/LCL_ORDINARY_SPINE_EXCEPTIONAL_ALTERNATE_EXTERIOR_MATCHED_001_PREP/README.md)

## D172 official execution — Frozen finite separator

**SEPARATOR_VERIFIED / PENDING DIRECTOR REVIEW.** Target-0780, with physical profiles (2,2,2,4), (2,5,0), is a separator in the authorized 396-original domain. The D167 parity moment excludes every M role choice. A has a verified width-(6,5) certificate with the actual direct leaf exterior, crossing spectrum [50,100] at actual cut 52 and literal unfinished connector s:28–s:29 of weight 96. The actual original labels and exact intermediate resources are preserved. Target-0777 gave M NO / A NO with 72 independently exhausted qualified A representatives. These are the only two entered pairs, and the run stopped at the first verified separator. [Official evidence](../evidence/runs/d172-exceptional-alternate-exterior-001/README.md)

## D173 — Width-(6,5) separator ray and residue obstruction

**PROVED / PENDING DIRECTOR REVIEW.** The independent D172 exterior with the direct leaf exterior and separation three has an explicit fixed-reservation allocation exactly for (p,q)=(2+2t,5+4t), t≥0, under the declared D157 admission. All physical first and second orders are supplied. The all-even first inventory excludes the complete M menu by its permutation moment. The realized (2,4) ray has exact named partial resources, both polarities and immutable finite composition. For arbitrary valid reservations on this specified width-(6,5) geometry, the residue argument excludes internal generator (6,0). D168's exact finite union then gives the conservative necessary bound p≤2q+539. D172 official execution is Director accepted within its distinct frozen finite scope. [Symbolic proof](ORDINARY_SPINE_EXCEPTIONAL_ALTERNATE_EXTERIOR_RESIDUE_GROWTH.md)

## D174 — Five-first-center placement diagnostic preparation

**PREPARED / PENDING DIRECTOR REVIEW.** The exact 3,519 named originals and shared independent prefix are frozen for H0/H1, the complete terminal-enabled direct-leaf-in-gap and direct-leaf-exterior partition. Both arms have independent raw reduced exterior supply on every original. The full-quota parity moment is a necessary candidate gate and supplies zero complete arm exclusions. The primary folded allocator retains eight host capacities and the independent audit uses a distinct exterior and allocation traversal. No numerical search or campaign was executed. [Contract](exceptional_five_first_direct_001/CONTRACT.md) · [Evidence](../evidence/validation/LCL_ORDINARY_SPINE_EXCEPTIONAL_FIVE_FIRST_DIRECT_PLACEMENT_MATCHED_001_PREP/README.md)

## D174 official execution — Frozen finite direct-leaf placement separator

**SEPARATOR_VERIFIED / DIRECTOR ACCEPTED WITHIN EXACT FROZEN FINITE SCOPE.** D174 target-0991, profiles (2,2,2,2,4), (2,6,0), graph digest `6e054fa01f6f7d59ebfe6be9874dae92c8a22fe0d7d62d8e32290fef19cb6f9c`, is a separator in the authorized 3,519-original domain. H0 is raw-exterior positive and independently exhausted after compatibility qualification, with zero qualified representatives and empty strata in both traversals. H1 has an independently reconstructed width-(7,5) certificate with the original direct leaf exterior. It returns S₋₁ at maximum frontier s:29=104 and cut 54 with crossing weights [52,104], both exact intermediate inventories and the actual unfinished s:28–s:29 connector of weight 100. The authorized stop left 3,518 originals unentered after one pair. [Execution evidence](../evidence/runs/d174-exceptional-five-first-direct-001/README.md)

## D175 — Odd first-center direct-leaf placement

**PROVED / DIRECTOR ACCEPTED WITHIN EXACT WRITTEN SCOPE.** On the declared named D157 S₋₁-to-S₋₁ arrangement, take odd r≥3, r first quotas in {2,4} with a quota four, and two positive even second quotas of total r+3 with one direct leaf. H0 admits an independent raw exterior but every compatible completion is excluded. A missing reduced difference forces the single first exchange, then the actual residual quota moment is odd. For odd r≥5 with first inventory consisting of r−1 twos and a four and second quotas (2,r+1,0), an explicit width-(r+2,5) H1 assignment supplies every named order under the independent input and size premises. It proves both exact inventories, both polarities and immutable admitted finite composition. The finite D174 result is separately Director accepted. [D175 proof](ORDINARY_SPINE_EXCEPTIONAL_ODD_FIRST_CENTER_DIRECT_PLACEMENT.md)

## D176 — Complete odd first-center H1 geometry and exact one-four classification

**PROVED / DIRECTOR ACCEPTED WITHIN EXACT WRITTEN SCOPE.** In the broad D175 odd-center domain, exact restoration of the missing reduced weight, the independently derived parity moment and an upper-slot weight recurrence leave exactly the five reduced H1 geometries I-a, I-b, II-a, II-b and II-c subject to their physical role and capacity qualifications. The five independent raw spectra are verified. For exactly one quota-four first center, both physical second orders are covered and H1 is feasible exactly at odd r≥5 for every positive even second split of total r+3. The sole r=3 geometry I-a fails its two possible lower reservations at the first H image. For positives, put the smaller second quota at P. Use retained D175 II-a when it is two and I-a with explicit separation-two paths when it is at least four. Both exact intermediate inventories, actual crossing spectra and connector, both polarities and admitted immutable finite composition follow. The broader multiple-four inventory retains its separate gap-allocation question. [D176 proof](ORDINARY_SPINE_EXCEPTIONAL_ODD_FIRST_CENTER_H1_MENU.md)

## D177 — Expandable odd first-center quota allocations

**PROVED / DIRECTOR ACCEPTED WITHIN EXACT WRITTEN SCOPE.** In the declared D157 arrangement, for every odd r≥5, every 1≤g≤r, and every positive even second split of r+3, all physical orders of the first inventory of r−g twos and g fours admit H1 with selectable numerical roles. The three independently expandable I-a block promotions preserve both shifted assignments. Ordinary pairs and a translated II-a or I-a tail give the regular domain g≤r−4. Six fixed core patterns and prepended pairs give all four remaining tail multiplicities. The named allocation preserves each actual quota and incidence, the full crossing spectra, both exact first-section resources, literal connector, both polarities and immutable finite composition. D175 excludes H0 throughout this domain. Together they give symbolic matched separation on the entire 93-original D174 all-even R=8 stratum, Director accepted. Historical dispositions remain unchanged. D176 is Director accepted within its exact geometry and one-four scopes. [D177 proof](ORDINARY_SPINE_EXCEPTIONAL_ODD_FIRST_CENTER_QUOTA_EXPANSION.md)

## D178 — Arbitrary even first-quotas on width-five exteriors

**PROVED / DIRECTOR ACCEPTED WITHIN EXACT WRITTEN SCOPE.** On the stated independent named D157 input, for odd r≥5 with arbitrary positive even first quotas and at least one quota at least four, the named construction supplies the actual exterior direct leaf and exact S₋₁ return for every positive even second split of r+3 and every physical order with selectable numerical roles. The neutral and all regular hosts admit arbitrary pair and active-block growth. A bounded four-host tail is supplied by D177's translated lists. With unrestricted tail magnitudes, select the smallest tail quota for the lowest deficit and use explicit consecutive permutation groups in I-a or II-a. Original incidences, individual capacities, both polarity lifts, both intermediate resource inventories, literal connector and admitted immutable composition are exact. D178 is an independent ordinary positive supplier. The H0 obstruction and complete menu retain only their D175 and D176 scopes. [D178 proof](ORDINARY_SPINE_EXCEPTIONAL_ARBITRARY_EVEN_FIRST_QUOTA_LIFT.md)

## D179 — Independent second-quota growth and exact H1 threshold

**PROVED / DIRECTOR ACCEPTED WITHIN EXACT WRITTEN SCOPE.** In the exact terminal-enabled H1 D157 S₋₁-to-S₋₁ arrangement, for odd r≥9 with arbitrary positive even first quotas including one at least four, positive even second quotas, no first direct leaf and the actual second direct leaf exterior, feasibility with selectable numerical roles holds exactly when the second total R≥r+3, subject to the independent admitted prefix and full size n≥2K. The connected crossing exterior and actual parent-color counts give necessity. Q-only strip growth and anchored balanced I-a growth, together with the direct verification of the reversed near-balanced baseline, give sufficiency. Named capacity assignments, exact cut spectra and inventories, actual unfinished connector, both polarities and admitted immutable finite composition are proved. D178 is Director accepted within its exact written scope. [D179 proof](ORDINARY_SPINE_EXCEPTIONAL_INDEPENDENT_SECOND_QUOTA_GROWTH.md)

## D180 — Odd second quotas on the width-five I-a exterior

**PROVED / DIRECTOR ACCEPTED WITHIN EXACT WRITTEN SCOPE.** For odd r≥17, arbitrary positive even first quotas including one at least four, and positive odd second quotas p,q≥3, terminal-enabled H1 under exact admitted D157 same-phase placement is feasible exactly when R≥r+3. The two-shift odd tail supplies p₀=3+2a₀ whenever 3a₀≤r−5 at total R₀=r+3. D179 growth strips preserve the odd parities and exact capacities, including after the verified reversed baseline. Exact named incidences, cut spectra, both intermediate resources, actual unfinished connector, both polarities and admitted immutable finite composition follow. The folded index moment forces even full quota at P in the specific width-five II-a and I-b geometries. Smaller directly supplied scopes are recorded separately. D179 is Director accepted within its exact written scope. [D180 proof](ORDINARY_SPINE_EXCEPTIONAL_ODD_SECOND_QUOTA_SUPPLIER.md)

## D181 — Mixed first-quota parity packets and exact H1 threshold

**PROVED / DIRECTOR ACCEPTED WITHIN EXACT WRITTEN SCOPE.** For integers g≥1 and odd r≥6g+17, take exactly 2g odd first quotas ≥3 and otherwise positive even quotas including an even quota ≥4. With the admitted independent named D157 S₋₁ input, no first direct leaf, the sole actual second direct leaf exterior and selectable numerical roles, terminal-enabled H1 for same-parity second quotas p,q≥g+3 is feasible iff R≥r+3. The mixed three-host packet supplies all capacities (3+2a,2+2b,3+2c) independently with one shifted P assignment. The independent baseline combines g such packets with even active triples and the appropriate two- or three-shift tail. Exact balanced and Q-only strips give the target quotas. The proof includes sharper sufficient bounds, the folded moment, all named incidences and cut predicates, both intermediate inventories and polarities, the literal connector, and admitted immutable composition. [D181 proof](ORDINARY_SPINE_EXCEPTIONAL_MIXED_FIRST_QUOTA_PARITY.md)

## D182 — Parity-neutral packets and an exact H1 threshold with first quota one

**PROVED / DIRECTOR ACCEPTED WITHIN EXACT WRITTEN SCOPE.** D182 proves the exact terminal-enabled H1 threshold R≥r+3 for g≥1, odd r≥8g+4e+21 with e=g mod 2, exactly 2g positive odd first quotas, other positive even quotas including one ≥4, and same-parity second quotas p,q≥2. The named independent D157 input and full target size admission, selectable roles, actual direct leaf exterior and no first direct leaf are retained. Both expandable parity-neutral packets use zero shifted P assignments. Their regular regions and separated tails fit at h≥−g. The exact threshold also holds for smaller second quota two, three or four at odd r≥2g+5+e. The proof supplies sharper sufficient cases and verifies both inventories, polarities, the connector and immutable admitted composition. D181 is Director accepted within its exact scope. [D182 proof](ORDINARY_SPINE_EXCEPTIONAL_PARITY_NEUTRAL_PACKETS.md)

## D183 — Unbounded multi-host exceptional exterior and quota growth

**PROVED / DIRECTOR ACCEPTED WITHIN EXACT WRITTEN SCOPE.** D183 supplies terminal-enabled H1 on an independently constructed exterior of widths (r+2,ν+3) with any even number ν≥4 of actual second centers, in the stated first-inventory, role and size domain. The widened tail places four shifted baseline arrows at separation ν−1. Reusable strips independently grow each actual shifted quota by 2b at a Q cost of 2(ρ−1)b, with the same first anchor retained at each stage. The proof gives the exact sufficient Q inequality, all named inventories and polarities, the complementary connector label B−1 and immutable admitted composition. R≥r+3 and even graph-class counts are necessary in the declared placement. D182 is Director accepted within its exact scope. In the positive domain the actual independent prefix is admitted for the full target, and the second role parities and lower bounds are those needed by the baseline plus strips. Q satisfies the explicit reservoir bound as a sufficient construction hypothesis. [D183 proof](ORDINARY_SPINE_EXCEPTIONAL_UNBOUNDED_MULTI_UPPER_HOST.md)

## D184 — Neutral anchor-bank growth and zero Q surcharge

**PROVED / DIRECTOR ACCEPTED WITHIN EXACT WRITTEN SCOPE.** D184 supplies neutral anchor-bank growth on D183's wider named exterior with neutral quota at least six and the separate even deficit-two quota at least ν. A full bank at separation ρ permits any even increase at that host with zero Q cost. A smaller bank gives the stated partial cost and scoped residue obstruction. Scheduling by nonincreasing bank width proves the exact sufficient Q bound. At neutral quota ≥4+2ν only the odd baseline floor r−2 at Q remains. The proof tracks every named baseline neutral arrow and verifies the unfolded palettes, both intermediate inventories, polarities, literal connector and immutable admitted composition. D183 is Director accepted within its exact scope. For t=(neutral quota−4)/2 and b_ρ equal to half the increase over the D183 baseline, the sufficient growth cost C_ρ is zero at ρ≤t and 2(ρ⌈b_ρ/t⌉−b_ρ) otherwise. The symbolic control separates the two suppliers' sufficient bounds. [D184 proof](ORDINARY_SPINE_EXCEPTIONAL_NEUTRAL_ANCHOR_BANK_GROWTH.md)

## D185 — Redistributed upper quotas at the same baseline width

**PROVED / DIRECTOR ACCEPTED WITHIN EXACT WRITTEN SCOPE.** D185 supplies baseline quota redistribution on D183's wider named exterior with the same first and second topology and D184 neutral premises. Each disjoint adjacent ordinary-host tile replaces one baseline Q identity by a shifted P assignment. Even tile multiplicity at each separation preserves the role parities and gives baseline Q count r−2−M. The exact D184 bank schedule supplies dominating quotas under the stated reduced Q bound. With t≥ν only the reduced odd baseline floor remains. The proof derives the changed first-resource sets and gives both inventories, polarities, literal connector and immutable admitted composition. D184 is Director accepted within its exact scope. In the all-even first domain the floor r−2−M is supplied for every even M≤⌊(r−6)/2⌋ when t≥ν and odd P₂≥1+M, subject to all retained admissions and role minima. The symbolic controls compare sufficient domains at Q=7 and Q=9. [D185 proof](ORDINARY_SPINE_EXCEPTIONAL_BASELINE_QUOTA_REDISTRIBUTION.md)

## D186 — Cumulative-imbalance matching and new upper parity domains

**PROVED / DIRECTOR ACCEPTED WITHIN EXACT WRITTEN SCOPE.** D186 gives an exact cumulative-imbalance gap and matching criterion within the eligible ordinary footprint. It retains the accepted D185 disjoint-tile domain and adds dominating baseline-parity targets via the D184 bank. With a full bank, the all-even first domain has sufficient Q floor five when P₂ meets the corresponding quota r−6 and the retained role and size requirements. Odd redistribution counts permit all-even second quotas, and the composed control supplies odd-separation matches and four odd second quotas. The proof derives the exact named resources, both inventories and polarities, the literal connector and immutable admitted composition. D185 is Director accepted within its exact scope. At fixed imbalances the legal permutations match H gaps c_j−u_j to L gaps c_j+u_j with differences in {0,2,…,ν}. Each positive match lowers Q by one relative to the original baseline, with total r+3 fixed. The scoped exact matching test and extended sufficient quota inequality are in the proof. [D186 proof](ORDINARY_SPINE_EXCEPTIONAL_CUMULATIVE_IMBALANCE_ALLOCATION.md)

## D187 — Unified construction for all four center-count parity classes

**PROVED / DIRECTOR ACCEPTED WITHIN EXACT WRITTEN SCOPE.** D187 gives a unified named exterior, regular allocation and four-arrow tail for both parities of r and ν≥4 under the stated first quotas, qualifying neutral and deficit-two roles, and independent full-size admission. The odd-ν tail assigns one extra L cell to the actual odd deficit-two parent and shifts its four terminal matches to separation ν−1. The D186 local allocation and D184 bank supply the stated baseline-dominating target quotas. The proof retains the complete D186 domain, verifies all four parity controls and the mixed-packet boundary, and gives both inventories, polarities, literal connector and immutable finite composition across different parity blocks. D186 is Director accepted within its exact scope. The exact signed moment gains r+2 when η changes from zero to one, while the two folded H windows retain their endpoints. Baseline parities and the sufficient Q test govern actual positive target quotas. [D187 proof](ORDINARY_SPINE_EXCEPTIONAL_PARITY_UNIFIED_MULTI_HOST.md)

## D188 — Direct-leaf exterior slots and sparse actual upper hosts

**PROVED / DIRECTOR ACCEPTED WITHIN EXACT WRITTEN SCOPE.** D188 supplies the stated wider exceptional construction with arbitrary nonnegative actual direct-leaf counts on both new sections, subject to the effective width, qualifying actual roles, target quotas and full input admission. All direct leaves occupy exterior slots at their original parents. Zero first quota slots have empty terminal groups, and gap matching and growth use only the actual sparse upper menu Γ. The proof retains the complete D187 domain, includes the three-positive-second-center control, and verifies the constant baseline Q floor for the stated direct-leaf-assisted allocation, both inventories and polarities, the literal connector and immutable composition. D187 is Director accepted within its exact scope. The unredistributed upper counts and the D186 local criterion use the effective widths r*=r+z₁ and ω=ν+z₂−1, and the full-bank test is t≥max Γ. The all-zero eligible footprint admits only its Q identity matching. The scope includes ν≥3 and ω≥4 with the retained named host and size conditions. [D188 proof](ORDINARY_SPINE_EXCEPTIONAL_DIRECT_LEAF_SLOT_CONSTRUCTION.md)

## D189 — Whole-section monotone baseline and small effective widths

**PROVED / DIRECTOR ACCEPTED WITHIN EXACT WRITTEN SCOPE.** D189 supplies an exact baseline criterion within a whole-section monotone split. The nonneutral first slots use increasing-shift L and H lists. The exact intermediate gaps consist of ordered separators and a three-cell suffix, and an allowed actual-host matching determines the baseline. Its new domain admits at least two actual positive centers per section, a≥3, ω≥1, distinct neutral quota 4+2t and positive selected first parent, and F≡ω modulo two with F≥4+2t+ω. A matched baseline plus the proved growth conditions supplies the target under full D157 admission. The symbolic controls include widths one and two, s=K, an empty bank with Q-only growth, and Q baseline one. Both exact inventories, polarities, literal connector and immutable admitted composition are proved. General H1 feasibility remains open, and D188 remains a separate accepted arm. [D189 proof](ORDINARY_SPINE_EXCEPTIONAL_WHOLE_SECTION_MONOTONE_ALLOCATION.md)

## D190 — Movable exchange, variable folded origin and single-center supply

**PROVED / DIRECTOR ACCEPTED WITHIN EXACT WRITTEN SCOPE.** D190 supplies the movable exterior exchange, a variable folded origin, arbitrary feasible residual neutral groups and an exact monotone baseline matching test. The proved domains include one positive center on either section, coincident neutral and selected first roles, odd neutral quotas, actual separation one, and a zero auxiliary Q count grown to a positive original quota. The first γ numeric gap images force neutral identities on the fixed exterior independently of the split. The proof gives exact selected-role incidences, named growth, both inventories and polarities, the literal connector and immutable admitted composition, including 74→126→150→166. D189 embeds exactly; D188 remains a separate accepted supplier. General H1 feasibility remains open. [D190 proof](ORDINARY_SPINE_EXCEPTIONAL_MOVABLE_TERMINAL_EXCHANGE.md)

## D191 — Strict-phase symbolic matched separator and frozen preparation

**DIRECTOR ACCEPTED WITHIN EXACT WRITTEN SCOPE / SYMBOLICALLY_RESOLVED / NO_EXECUTION_NEEDED.** D191 resolves its registered main existential question by an exact symbolic separator on match II-02-06. On the independently supplied 94-edge S₀ input, the low profile (3,3,0),(2,6,0) and companion (4,2,0),(2,6,0) both return S₀ at 116 edges, actual maximum cut 60, crossing differences [59,116] and noncrossings [1,58]. On the distinct 74-edge S₋₁ context the low original is excluded by the broader four-residual neutral guard for every declared all-direct-exterior same-phase allocation. The proof supplies the main family at frozen totals R=8,10,12,14,16, the separate strict R≥8 quota-one boundary family, and both strict R=6 boundary negatives. The 584 original records, exact input spectra and preparation algorithms are frozen. The registered question needs no numerical campaign. Each uses two exterior selections, the minimum forced by the terminal moment. [D191 proof](ORDINARY_SPINE_LOW_CAPACITY_STRICT_PHASE_MATCHED.md)

## D192 — Strict-phase movable defect and independent first-quota growth

**PROVED / DIRECTOR ACCEPTED WITHIN EXACT WRITTEN SCOPE.** D192 proves the exact movable-defect baseline split domains on the specified strict exterior with first shifts +1 and −1 and upper separations zero and one. For h≥2 and even quotas p,q in numerical Q,P order, the low baseline takes p≥2, q≥2h+2 and the companion takes p≥2, q≥2h. For p≥4 one Q pair supplies even growth at either one signed first host. For p≥6 two named Q pairs supply arbitrary independently specified even increases at both first hosts while retaining the original second quotas. The full named constructions preserve both inventories, polarities, the literal connector and immutable admitted composition with D191 and compatible D157 legs. The read-only D191 projection verifies 24 low originals, 27 companions and 24 matched pairs within the new sufficient baseline domains. All positive claims require the exact independent S₀ input and full target admission. [D192 proof](ORDINARY_SPINE_STRICT_SIGNED_INDEPENDENT_GROWTH.md)

## D193 — Strict residue-two baseline and one-anchor independent growth

**PROVED / DIRECTOR ACCEPTED WITHIN EXACT WRITTEN SCOPE.** D193 proves exact baseline support on the two specified strict exteriors. Forced adjacent transpositions leave a single signed defect, and the upper assignments are uniquely determined at each admissible defect by their residue chains. At separation one the parity obstruction requires even second quotas for every successful allocation on that fixed exterior. Separation two supplies new parity and lower P-quota domains with p≥q+2. Balanced even growth on either baseline uses no Q pair. One named Q pair suffices for arbitrary independent even growth when p≥4 at separation one or p≥q+4 at separation two. Both inventories, polarities, literal connector and immutable admitted phase composition are proved. The exact D191 baseline projection is 42 low originals, 27 companions and 24 matched pairs, including 18 newly supplied odd low originals. All positive claims require the actual indexed roles and independent full-size admission. [D193 proof](ORDINARY_SPINE_STRICT_RESIDUE_TWO_ANCHOR_ECONOMY.md)

## D194 — Bidirectional phase toggle on a common original profile

**PROVED / PENDING DIRECTOR REVIEW.** D194 proves a bidirectional phase toggle on the same indexed original profiles (h+4,h) and (p,h+3) with respectively 2h−3 and 2h−2 direct leaves. Its two phase-dependent numerical exteriors use distinct first roles on the same physical vertices. The outbound companion uses separation one at h=2,4 with even p≥4, or separation three at h≡2 modulo six with even p≥2(h+3)+4. The reverse uses five fixed neutral identities and a Q growth strip. The signed baseline theorem gives exact residue support for the two baseline first inventories on the fixed strict-input layouts, and its moment forbids even separation on the stated outbound exterior beyond baseline. Both inventories and polarities, named anchor transport and immutable admitted composition are proved. D157's threshold corrects the proposed crossing starts in E reverse, E outbound and H final to 51, 60 and 77, with the original cuts and sizes retained. All supplies require the actual independent D157 input and full target admission. [D194 proof](ORDINARY_SPINE_BIDIRECTIONAL_PHASE_TOGGLE_SUPPLIER.md)

## D195 — Size-independent constructive lift and exact original one-section seeds

D194 is Director accepted at `415eb2edca5c154bebef3ab0ff6e4b46488987f5` within its written scope, including the corrected E reverse, E outbound and H final crossing starts 51, 60 and 77 and its final connector pairs (17,142), (11,147), (5,152).

D195 proves that a supplied named D157 incoming state, connected crossing exterior and exact physical gap allocation suffice at any prefix size. The size comparison (n≥2K) drops out of the constructive palette proof. D143's necessity and original size-dependent obstructions retain their hypotheses. The exact original one-positive-center seed classification at (q+z+1=2c+2, c≥1) gives strict seeds for positive even (q) and positive odd (z), and exceptional seeds for positive odd (q) and positive even (z). The theorem supplies both polarities and exact installed and remaining resources. The original seven-section control composes 4→30→70→160 with all three blocks larger than their prefixes, final maximum cut 82, crossing [81,160] and noncrossing [1,80]. The single empty two-section strict-to-exceptional step is also proved. The positive transfer table covers D157 and D188–D194 and the explicit D143 constructive arm under their retained local conditions. Both independent reviews passed. D195 awaits Director review. [D195 proof](ORDINARY_SPINE_SIZE_INDEPENDENT_LIFT_AND_ORIGINAL_SEED.md) · [Named controls](../evidence/validation/LCL_ORDINARY_SPINE_SIZE_INDEPENDENT_LIFT_AND_ORIGINAL_SEED_001/NAMED_CONTROLS.json)

## D196 — Exact generalized one-section transition

The Director accepted D195 at `ab18b567a9cc674d99319bb351d7652b7d55deb7` within its written scope, including its size-independent constructive D157 lift, exact original one-center seeds, supplier transfers, and all named controls. The seven-section 4→30→70→160 composition and its final spectra remain accepted. D143's size-dependent necessity and wider placement results remain in scope as written.

D196 proves the generalized state P(n,c,D) and a size-independent one-section lift with old-side preservation and physical polarity reversal. In its declared placement the exact local test is a quota-respecting permutation preserving the two bands. When either used sign is confined to unit magnitude, the exact test reduces to signed balance and a bounded packet-length split. The four exact D157 phase cases, generalized one-center seeds for D>c, arbitrary terminal-free suffixes and the infinite even-run bridge are proved. The mixed original composes 4→12→20→46→54→55 with final crossing [28,55] and noncrossing [1,27]. Both resource inventories, polarities and immutable named transport were independently reviewed. D196 is Director accepted within its written scope. [D196 proof](ORDINARY_SPINE_GENERALIZED_ONE_SECTION_CUT_SPECTRUM.md) · [Named controls](../evidence/validation/LCL_ORDINARY_SPINE_GENERALIZED_ONE_SECTION_CUT_SPECTRUM_001/NAMED_CONTROLS.json)

## D197 — Exact odd-run relaxed-cut exclusion

D196 is Director accepted at `28f2a345e435cb46058a4ff697e8b2458d5624df` within its written scope, including the generalized one-section lift, exact unit-sided packets and phase returns, seed and run theorems, and the complete 4→12→20→46→54→55 named composition at maximum cut 26.

D197 reproduces every proper cut of the frozen 15-edge odd prefix. The all-lower-host guard fails at all fifteen, and no membership-preserving increasing two-translation placement supplies a strict return in either extreme polarity. Releasing old cut membership still gives no strict return on the exact registered original: the old-edge bands reduce the changed-cut possibilities, and the last case fails the exact fresh crossing moment. This settles the registered question symbolically. D197 is SYMBOLICALLY_RESOLVED / NO_EXECUTION_NEEDED and Director accepted within this exact scope. An independent eight-edge named control does realize a relaxed-cut return, and a birth-boundary step-function rule supplies immutable transport for any admitted monotone sequence. The same-size D196 even control remains positive, with its accepted ordered graph and corrected digest. [D197 proof](ORDINARY_SPINE_ODD_RUN_CUT_REPARTITION.md) · [Symbolic controls](../evidence/validation/LCL_ORDINARY_SPINE_ODD_RUN_CUT_REPARTITION_001_PREP/SYMBOLIC_CONTROLS.json)

## D198 — Exact odd-run positive by nested-cut rank interleaving

D197 is Director accepted at `65e27305d949b5f95dc17a0a52b8f8d711321d78` within its written scope, including both two-translation negatives, the eight-edge relaxed positive, exact named custody and increasing immutable transport.

D198 proves the reversible old-weight representation for nested-cut prefixes and their independent supply through arbitrary terminal-free runs. The exact frozen 15-edge odd prefix has a strict P(30,14,16) return under a three-gap increasing embedding, with gaps (g_3=g_4=1, g_{14}=11), actual frontier 30 and cut 17. Exact old resources, actual indexed allocations, changed physical sides and both output polarity inventories follow by direct arithmetic. This solves the registered existential question without a numerical run. The original 11-edge control composes D197 and D196 and verifies transport with more than one breakpoint. Output nesting has its own exact merged-interval condition. D198 is SYMBOLICALLY_RESOLVED / NO_EXECUTION_NEEDED and Director accepted within its exact scope. [D198 proof](ORDINARY_SPINE_NESTED_CUT_RANK_INTERLEAVING.md) · [Named controls](../evidence/validation/LCL_ORDINARY_SPINE_NESTED_CUT_RANK_INTERLEAVING_001_PREP/SYMBOLIC_CONTROLS.json)

## D199 — Partial-safe-cut ranks and three-gap chain supplier

D198 is Director accepted at `709789da387a2a3c32a266b6551c1c695b68f426` in its exact scope, including the frozen odd positive at frontier 30 and cut 17, nested-cut rank theorem, independent seed supply, merged-interval closure criterion, eleven-edge control and immutable transport.

D199 proves that robust independent nonnegative width support consists exactly of safe cuts, with reversible rank gaps and an exact terminal-free safe-cut update. For every p≥1, an independently supplied graceful 4p+7-edge prefix with the three specified safe cuts admits the actual next section (p,3p+1,0,1) by the prescribed three-gap map and displacement chain. Full nesting is unnecessary. All three independent prefix families, the exact D198 reproduction and the 30→38→46 mixed composition passed. The two cut ranges and extremal exclusions classify every safe cut of the template output, including the 13 observed D198 safe cuts. The Director accepted D199 within its exact written scope. [D199 proof](ORDINARY_SPINE_PARTIAL_SAFE_CUT_THREE_GAP_CHAIN.md) · [Named controls](../evidence/validation/LCL_ORDINARY_SPINE_PARTIAL_SAFE_CUT_THREE_GAP_CHAIN_001/SYMBOLIC_CONTROLS.json)

## D200 — Generalized safe-gap shell and independent multi-gap composition

D199 is Director accepted at `0b5433c08cd1960e48bbd489ec53dbdcb4c4b7a5` within its exact written scope, including the complete template safe-cut classification, all independent families and the admitted mixed composition.

D200 proves the generalized three-gap shell with an exact deterministic two-host residue consumer. The two D199 numerical roles work independently of incoming size under their exact moments K=4p+7 and K=6p+7, and relocated safe cuts give the distinct step-(z+3) chain. D199's independently supplied nonnested Family C feeds D199, an actual terminal-free section and the relocated lift. The fixed compositions reach 63 and 86 edges with the exact shared initial pullback map. The complete relocated cut classification identifies surviving safe coordinates and the small control demonstrates failure of unconditional pair renewal. The Director accepted the theorem and controls within their exact written scope. [D200 proof](ORDINARY_SPINE_GENERALIZED_SAFE_GAP_SHELL_COMPOSITION.md) · [Named controls](../evidence/validation/LCL_ORDINARY_SPINE_GENERALIZED_SAFE_GAP_SHELL_COMPOSITION_001/SYMBOLIC_CONTROLS.json)

## D201 — Expanded-exterior multi-host residue packets

D200 is Director accepted at b13185e26e627ec4261e63c877b4fffac8273ce4 within its exact written scope. The complete 30→33→63 and 30→43→86 named compositions and connector triples passed. The Director's 27,411 selected cut-incidence checks and Codex's 49,004 cut-incidence checks reflect separate schedules. Both adverse scopes and the small nonrenewal control remain accepted. [D200 proof](ORDINARY_SPINE_GENERALIZED_SAFE_GAP_SHELL_COMPOSITION.md)

D201 proves translation of the D200 shell across the actual expanded exterior and the exact residue path and cycle classification for the declared shifts. The step-four, step-six and relocated geometries have exact packet capacities and constructive finite count extraction. The independently supplied eleven-edge Family C supports arbitrary finite additional-host multiplicity and independently prescribed additional quotas, with actual additional direct leaves and the two coupled quotas included in the original. The fixed equal-moment packet negative and the full 86→89→204 composition are verified with both physical polarities and exact original-boundary transport. The Director accepted D201 within its exact written scope. [D201 proof](ORDINARY_SPINE_EXPANDED_EXTERIOR_MULTI_HOST_RESIDUE_PACKETS.md) · [Named controls](../evidence/validation/LCL_ORDINARY_SPINE_EXPANDED_EXTERIOR_MULTI_HOST_RESIDUE_PACKETS_001/SYMBOLIC_CONTROLS.json)

## D202 — Zero-direct-leaf multi-host detour path

D201 is Director accepted at 9399d1916b05366a6cc839874fce2dfa9f122570 within its exact scope. The complete 204-edge original, all five corrected positive partial snapshots, and the separate fixed equal-moment capacity negative passed. Individual birth-label records and pointwise boundary maps retain their distinct meanings. [D201 proof](ORDINARY_SPINE_EXPANDED_EXTERIOR_MULTI_HOST_RESIDUE_PACKETS.md)

D202 proves a descending detour-path supplier for the standard and relocated expanded shells with an all-positive receiving section. The complete interval and the aggregate negative-token bound give a simple unmatched-endpoint path that consumes every signed quota. At d=0 the moment is necessary and sufficient under the declared interval premises. Independently supplied relocated prefixes support arbitrary finite receiving-center multiplicity and independently specified additional quotas, with the neutral quota coupled and the upper center of quota one. The 89-edge input independently supplies an alternative 280-edge continuation with exact immutable labels, both inventories and all five connectors. The Director accepted D202 within its exact written scope. [D202 proof](ORDINARY_SPINE_ZERO_DIRECT_LEAF_MULTI_HOST_DETOUR_PATH.md) · [Controls](../evidence/validation/LCL_ORDINARY_SPINE_ZERO_DIRECT_LEAF_MULTI_HOST_DETOUR_PATH_001/SYMBOLIC_CONTROLS.json)

## D203 — Consecutive all-positive safe-gap return

D202 is Director accepted at 163359f82dcc138d1a295ad22450c699a385833b within its exact scope. Its 15→30→43→86→89→280 composition, independent detour supplier and fixed-shell adverse are preserved. [D202 proof](ORDINARY_SPINE_ZERO_DIRECT_LEAF_MULTI_HOST_DETOUR_PATH.md)

D203 gives a complete symbolic negative for both extreme frontiers within the registered safe-supported embedding class for the exact frozen 32-edge input, actual (1,1,1,1) receiving section and required P(41,c,c+2) return. The matched positive reaches P(41,20,22) and then P(48,26,22) on its actual further (1,1,1) section. Four original target identities, the nine safe input cuts and the matched immutable transports are frozen. The numerical lane is SYMBOLICALLY_RESOLVED / NO_EXECUTION_NEEDED. The Director accepted D203 within its exact written scope. [D203 proof](ORDINARY_SPINE_CONSECUTIVE_POSITIVE_SAFE_GAP_RETURN_PREPARATION.md) · [Controls](../evidence/validation/LCL_ORDINARY_SPINE_CONSECUTIVE_POSITIVE_SAFE_GAP_RETURN_001_PREP/SYMBOLIC_CONTROLS.json)

## D204 — Coordinated-gap and weight-reordering preparation

D203 is Director accepted at b0463d5baa5792b2e9083ff20a1fdb0f6785e0cc within its exact safe-supported class. Both strict output branches fail there; the separate matched progression 32→41→48 and final connectors (5,45),(45,0) are retained. Its numerical lane is permanently closed for that question. [D203 proof](ORDINARY_SPINE_CONSECUTIVE_POSITIVE_SAFE_GAP_RETURN_PREPARATION.md)

D204 proves exact weight and cut conditions for arbitrary supported or unsupported coordinated gaps, including reordered old differences. Both improper cuts and the full maximum-frontier branch are symbolically excluded. The proper minimum branch reduces to h=14,C=18 or 19 with exact forced child plans. Existence there is unresolved. The Director accepted the prepared exact consumers, their finite limits and prior matched evidence. [D204 proof](ORDINARY_SPINE_CONSECUTIVE_POSITIVE_COORDINATED_GAP_RETURN_PREPARATION.md) · [Contract](coordinated_gap_return_001/CONTRACT.md)

## D204 execution admission — Director acceptance and scope

The Director accepted preparation at 6ace7ca113a8f4fd4f68bb1cb7e1bd326979cfb7, including the improper-cut and complete maximum-frontier exclusions, the exact residual predicates, and the frozen consumers. The admitted invocation required independently enforceable hard combined process CPU and elapsed limits. Admission stopped before launch because that total CPU guard could not be established on the bound Windows runtime. The registered existence question remains unresolved for both surviving minimum-frontier cuts and both rank classes. [Admission](../evidence/runs/d204-consecutive-positive-coordinated-gap-return-001/HARD_LIMIT_REVIEW.md)

## D204 execution-environment recovery preparation

The Director accepted the admission stop at 50b5d979cd8977d20602bb379cf7b6b9b9176a2c, with no added exclusion. Both phases remain NOT_STARTED. Bounded inventory found no qualifying existing Linux environment. The prepared native Windows proposal distinguishes native user-mode CPU stopping, sampled combined CPU and elapsed watchdogs, and post-exit measured acceptance. It is a proposal for separate Owner review, with unchanged scientific code and limits and no environment admitted. The registered question remains unresolved. [Recovery assessment](../evidence/validation/LCL_D204_EXECUTION_ENVIRONMENT_RECOVERY_PREP_001/ENFORCEMENT.md)

## D204 Windows supervisor qualification stopped at review

The Director accepted the previous revised Windows recovery design at bc08b72dac7e02a3be61058e5794f52ea5babfbb. This task implemented and froze a supervisor candidate. Static review denied the native gate because the emergency waits can exceed the approved probe window, the helper can bypass matrix admission and a candidate receipt can be lost after acknowledgement. The disposition is WINDOWS_SUPERVISOR_QUALIFICATION_BLOCKED. All probes and both scientific phases remain NOT_STARTED. The D204 registered existence question is UNRESOLVED. [Evidence](../evidence/validation/LCL_D204_WINDOWS_SUPERVISOR_QUALIFICATION_001/RESULT.json)

## D204 comprehensive Windows readiness outcome

Native V3 verified the inert positive in the same worker after durable candidate and receipt, then failed lifetime reconciliation. Native V4 observed conhost.exe as a second live Job member before grant and stopped with confirmed exit and zero active members. Lifetime two blocks qualification under the exact rule. V3 extra association remains unattributed. The 85 pure infrastructure regressions passed. The two observed probes do not qualify the full matrix. D204 remains UNRESOLVED and both phases NOT_STARTED. [Outcome](../evidence/validation/LCL_D204_COMPREHENSIVE_EXECUTION_READINESS_001/RESULT.json)

## D204 console-detached qualification outcome

V5 through V8 demonstrated console-detached ordinary launch with one lifetime Job process in the completed V8 phase receipts. V8 passed 26 pure regression methods and ten matrix cases with twelve measured phase receipts. In the thirteenth entry both retained process handles signaled, but the frozen interruption classifier rejected child exit code 0 and could not seal the phase. Three cases were unentered and the four-version allowance was exhausted. This is an infrastructure blocker only. Both D204 scientific phases remain NOT_STARTED, and the registered question remains UNRESOLVED. The registered mathematical domain is unchanged. [Outcomes](../evidence/validation/LCL_D204_CONSOLE_DETACHED_EXECUTION_READINESS_002/RESULT.json)

## D204 V9 interruption-evidence qualification outcome

The Director accepted V5–V8 and their historical BLOCKED disposition at aa99a057721705cb79283854534f5b8d703bdad6. Exact V9 passed all 42 pure regressions and sealed all 14 native cases and 16 measured phases on the existing Windows host. The interruption evidence retained both observed process exits and qualified the deliberate owner-only sequence. Independent native and integration reviews passed. Both scientific phases remain NOT_STARTED and the existence question remains UNRESOLVED. The exact V9 gate requires separate Owner authorization and fresh admission checks. The defined inert interruption case supplies observed host evidence with exact accounting. It adds no mathematical finding or worst-case Windows guarantee. [Qualified evidence](../evidence/validation/LCL_D204_INTERRUPTION_EVIDENCE_QUALIFICATION_003/RESULT.json)

## D204 V9 — Complete registered increasing-embedding negative

The one authorized `d204-science-v9` run ended in `STOP_REGISTERED_NEGATIVE`. Primary and independent audit each exhausted 8,518,360 cut-geometry occurrences with complete measured reconciliation and a sealed terminal record. Combined with the accepted symbolic exclusions, neither registered extreme frontier admits an increasing embedding of the exact old labeling into the named 41-edge `P(41,c,c+2)` return. The result leaves alternative prefixes, nonmonotone embeddings, other returned interfaces and ordinary gracefulness outside its scope. The two engines used width vectors and independent actual raw subsets respectively. Neither produced a candidate and no positive verifier or checker was invoked. [Outcome and measurement](../evidence/validation/LCL_D204_V9_SCIENTIFIC_EXECUTION_001/ASSESSMENT.md)

## D205 — Exact independent path-order menu and reduced continuation domain

The named D202 alternatives B and C independently return P(32,20,12). Their actual endpoint intervals and safe pairs change. The whole maximum-frontier branch, improper cuts and safe-supported extensions fail for each. General coordinated gaps in the six remaining minimum-frontier cases per variant remain unresolved. Inactive width-primary and raw-subset audit cover 15,067,066 raw cut-geometry occurrences each across both inputs. No numerical or checker execution occurred. In the specified negative-only fixed shell every allocation is a descending path of the prescribed order multiset and off-path neutral identities. This is a scoped supply result. [Primary proof](../research/ORDINARY_SPINE_INDEPENDENT_PATH_ORDER_MENU_PREPARATION.md)

## D205 V9-derived execution qualification

The exact V9-derived D205 V1 revision passed 58 pure regression methods and one sealed inert Windows matrix with 14 cases and 16 measured phases. Both independent reviews passed. The native source is byte-identical to V9 and the twelve-stream/candidate and separate Director/Owner gate bind D205. Current readiness is D205_EXECUTION_READY_AWAITING_OWNER_AUTHORIZATION, pending Director review of the qualification. The scientific question remains UNRESOLVED and the future official entry has not been invoked. Physical RSS ceilings are deferred, with the exact logical live-record ceilings preserved. This is an infrastructure finding only. [Exact result](../evidence/validation/LCL_D205_INDEPENDENT_PATH_ORDER_EXECUTION_QUALIFICATION_001/RESULT.json)

## D205 V1 â€” Complete registered B/C increasing-embedding negative

The single authorized D205 V1 invocation ended in `STOP_REGISTERED_NEGATIVE`, pending Director scientific review. Primary and independent audit each exhausted 15,067,066 geometry occurrences across all twelve B/C streams under the exact measured contract. Both found zero compatible rank-preserving occurrences and 133 compatible rank-changing occurrences, with no full completion. The accepted symbolic exclusions and dual exhaustion exclude every strictly increasing embedding of each exact B/C input under the named extreme-frontier `P(41,c,c+2)` return. D204's separate accepted A negative completes the exact three-member fixed-shell path-order menu obstruction under its stated embedding and return premises. Broader input and return classes and ordinary gracefulness remain open. No candidate triggered original-checker or conditional 48-edge verification. [Assessment](../evidence/validation/LCL_D205_V1_SCIENTIFIC_EXECUTION_001/ASSESSMENT.md)

## D206 boundary-root joint-block construction

A supplied ordinary graceful extreme-frontier prefix and a supplied alpha block with its one common actual entry at the lower alpha boundary compose by inserting the translated old label interval at the boundary. Old differences remain intact and block differences are raised by the old edge count. With the 16-edge independent block of ordered quotas (1,1,1,1),(1,1,1), the exact D205 A/B/C 32-edge labels each supply the named 48-edge original in P(48,41,33). Every positive number of repetitions gives P(n+16r,n+16r-7,n+16r-15) within the stated spine and frontier premises. The two-block A certificate gives P(64,57,49). Independent mathematical and evidence reviews and all ten unchanged original-checker calls passed. Submitted for Director review. [D206 proof](../research/ORDINARY_SPINE_BOUNDARY_ROOT_JOINT_BLOCK.md) [Fixed checks](../evidence/validation/LCL_ORDINARY_SPINE_BOUNDARY_ROOT_JOINT_BLOCK_001/RESULT.json)

## D207 source-linked supplier and coverage assessment

The separate mathematical review confirmed that retained independent suppliers and exact allocation mechanisms discharge specific existence and closure duties under their actual premises. Arbitrary original section words have an exact representation. Universal compatible initialization, decomposition, joint supply and continuation remain open. For a pendant-entry D206 block, the weight-one edge gives exact alpha compression to the receiver. D104 therefore excludes this interface on (4,3),(2), including every pure translation of a supplied minimum-oriented prefix with n≥14 for the specified attachment. D105 remains the ordinary graceful supplier of the isolated receiver. D206's proved block and repetition are Director accepted within exact scope. [D207 assessment](D207_INDEPENDENT_SUPPLIER_ARCHITECTURE.md) · [Supplier inventory](D207_SUPPLIER_INVENTORY.md)

## D208 reverse-block ordinary composition

A supplied pendant-entry alpha block at the lower boundary with an actual zero exit supplies the reversed local shape with boundary k−A, pendant entry attached to the original last receiver and exit at the original first receiver. The surviving actual weights map by k+2−d and the local new-entry edge has weight one. From an independently supplied ordinary T at its actual extreme adjoining port, finite D206 reverse composition preserves every original name and branch, with an optional actual initial singleton restored at the far end. This supplies ordinary gracefulness on every exact D207 original of 16r+14 edges, r≥1, and every corresponding D117 original of 16r+q+a+b+5 edges for independent q≥5, a≥3, b≥2. Four fixed hand checks and separate mathematical review passed. [Primary proof](ORDINARY_SPINE_REVERSE_BLOCK_COMPOSITION.md)

## D209 independent two-sided ordinary supplier

The exact [p],[q,a],[b],[t] original is graceful for every positive D105 flank pair and throughout the D117 subdomain listed in the proof. D131 and an independently supplied opposite-extreme core give all unequal flanks and equal magnitude s≥n, including the boundary s=n. Adjacent-top and more general near-top residual paths, along with an applicable R241 alpha composition, supply additional parameterized equal domains. The original spine connectors, indexed quotas and both resource partitions are proved. Independent review and three positive hand controls passed. [Proof and independent mathematical review](ORDINARY_SPINE_TWO_SIDED_ORDINARY_SUPPLIER.md)

## D210 independent simultaneous ordinary supplier

For independently selected integers q≥5, even a≥4, b≥2 and at least one of q and b even, the exact original [[1],[q,a],[b],[1]] has an ordinary graceful labeling. An independently placed eleven-vertex partial tree meets both flanks. Base label and weight palettes partition the remaining resources, and reflection-invariant transfer supplies all three actual central quotas. This adds the all-even unit-flank family and the other stated cases beyond D209's divisibility menu. Four fixed positive originals and the restricted adverse control passed separate mathematical and hand-arithmetic review. [Proof and independent review](ORDINARY_SPINE_SIMULTANEOUS_ORDINARY_SUPPLIER.md)

## D211 coordinated four-host ordinary supplier

For independently selected even q≥6, a≥4, b≥2, the exact original [[p],[q,a],[b],[t]] is ordinary graceful for all independently selected positive flank quotas p,t. D209 supplies all unequal pairs and D210 supplies equal unit flanks. D211 supplies equal s=2 by a withheld central pair and a split reflection pair, and all s≥3 by a jointly reserved reflection menu. The partial tree is on the actual original, and provisional quota numbers determine palettes only. The joint invariant-palette operation preserves the difference multiset across both physical donor and recipient pairs. Six prescribed fixed controls passed separate mathematical review. [Proof and independent review](ORDINARY_SPINE_COORDINATED_FOUR_HOST_SUPPLIER.md)

## D212 independent matched safe-gap growth

For a named graceful input with distinct safe cuts and distinct receiving hosts, the prescribed safe-gap old maps plus new original terminals yield arbitrary independent quota growth in the declared matched placement exactly when the host constants and cut/rank coefficient sets agree. If only the difference-gap pairing is unspecified, robustness under independent widths forces the same criterion by distinct-width tests. Exterior insertion follows from safe cuts alone, and exact host-span relations give the additional compatibility test. The prescribed path supplies two independent terminal quotas. Separate mathematical and static implementation/admission reviews passed. [Proof and hand controls](SIMULTANEOUS_SAFE_GAP_QUOTA_GROWTH.md)

## Official D212 diagnostic outcome

The one authorized D212 invocation ran the exact B2, B3 and B4 in frozen order. Each reached its respective label-node cap at 2,000,000, 4,000,000 or 8,000,000. All three cases are INCOMPLETE, with no complete graceful labeling reached and zero join nodes. No candidate, original-target checker invocation, audit result or new structural signature exists from the run. The orderly terminal and external exit reconcile with the admitted evidence and resource limits. The accepted D212 theorem and path controls retain their exact scopes. [Official outcome evidence](../evidence/runs/d212-multi-center-quota-growth-001/SESSION_RECEIPT.json)

## D213 component bound and all-center structural limit

For a nonempty D212-compatible selection, each separating band between successive upper-host cuts has no lower-side exit at the minimum-threshold cut. It contains an original nonleaf, since an all-leaf band would make the two upper-host constants equal. The disjoint bands force h₊≤C₋+1; the complementary orientation gives h₋≤C₊+1. Counting the original nonleaf components in the named four-section family [[p],[q_1,...,q_ell],[b],[t]] with all quotas positive gives ℓ≤10 whenever every branch center is certified simultaneously. The separate review and both hand controls passed. [Primary proof](ALL_CENTER_SAFE_GAP_STRUCTURAL_LIMIT.md)

## D214 root-zero cluster and exterior-shell supply — Director accepted within exact proved scope

The exact named original `[[p],[q_1,...,q_ell],[1],[t]]` is ordinary graceful for independently chosen positive integers p,t,qᵢ and ℓ≥3. Van Bussel's primary thesis Theorem 4.5 gives a center-zero ordinary supply for the isolated diameter-four central cluster at the actual vertex `s:1`. The independent outer alpha shell has a boundary label at that same vertex. The shared-root map puts the cluster and shell differences into [1,n] and [n+1,n+k], respectively, with the original four-vertex spine and every indexed incidence preserved. The manuscript proves the arithmetic at an interior root directly and attributes the underlying operation to canonical amalgamation. Four prescribed hand controls and separate mathematical and evidence/scope reviews support the result. [Proof](ROOTED_CLUSTER_EXTERIOR_SHELL_COMPOSITION.md) · [Source assessment](../evidence/validation/D214_ROOTED_CLUSTER_EXTERIOR_SHELL/PRIMARY_SOURCES.md) · [Reviews](../evidence/validation/D214_ROOTED_CLUSTER_EXTERIOR_SHELL/SEPARATE_REVIEWS.md)

## D215 independent nonnegative exterior shell — Director accepted within exact proved scope

The exact shell `[[p],[],[b],[t]]` is alpha graceful with `s:1` at the maximum lower label for all independently chosen nonnegative p,b,t. With a separately supplied root-zero ordinary cluster at that same vertex, canonical amalgamation gives ordinary gracefulness of the exact original `[[p],[q_1,...,q_ell],[b],[t]]`. The theorem supplies an empty central section, stars, one positive central branch with any direct leaves, and diameter-four clusters of central degree at least three including direct leaves. For two positive central branches alone, the shared-root interface requires independent supply. The prescribed two-unit cluster supplies ordinary B2, with no decision of its D212 certificate question. The alternate nine-edge shell proves a compatible three-host D212 growth instance for positive exterior quotas. Zero exterior quotas are supplied directly. [Proof](INDEPENDENT_NONNEGATIVE_EXTERIOR_SHELL.md) · [Six hand controls](../evidence/validation/D215_NONNEGATIVE_EXTERIOR_SHELL/HAND_CONTROLS.md) · [Separate reviews](../evidence/validation/D215_NONNEGATIVE_EXTERIOR_SHELL/SEPARATE_REVIEWS.md)

## D216 exact pooled reflection criterion and two-interior supply — Director accepted within exact proved scope

The exact exterior shell `[[p],[],[],[t]]` is alpha graceful for independent nonnegative p,t. On a supplied root-zero pool with fixed final receiver branches R, reflecting whole branches in E gives the exact named graceful original if and only if P(E) and S(E△R) are each invariant under ρ(x)=N+δ−x. The independent equal-quota formula realizes the stated transfer domain, including all two-interior unit-quota multiplicities with unit flanks by appropriate physical orientation. The 20-edge and selected 26-edge mixed-quota originals have explicit hand certificates, the latter with all three receiving branches and the quota-three branch reflected. Both separate reviews passed. The selected compatibility question is settled positively and no dormant diagnostic was prepared. [Proof](JOINT_POOLED_CLUSTER_REFLECTION.md) · [Named controls](../evidence/validation/D216_JOINT_POOLED_CLUSTER_REFLECTION/HAND_CONTROLS.md) · [Reviews](../evidence/validation/D216_JOINT_POOLED_CLUSTER_REFLECTION/SEPARATE_REVIEWS.md)

## D217 marked folded-source solution and independent growth — Director accepted within exact proved scope

Folding just the two exterior branch attachments inward gives an ordinary graceful source of diameter at most five, with both interior groups at their original parents. A supplied graceful labeling restores the exact original with labels fixed if and only if the multiset of its two changed differences is preserved. The selected `[[1],[1,2,3],[1,2,4],[1]]` has a named hand solution exchanging weights 1 and 24. Common safe cuts at 11 and 25 give `[[1],[1,2,3+α],[1,2+β,4],[1]]` for independent nonnegative α,β, with the marked exchange preserved. Either chosen extreme root also admits arbitrary added direct leaves by the stated formula. The unmarked Hrnčiar–Haviar theorem is used only for ordinary source existence. [Proof](MARKED_DIAMETER_FIVE_EXTERIOR_RECONSTRUCTION.md) · [Named controls](../evidence/validation/D217_MARKED_DIAMETER_FIVE_RECONSTRUCTION/HAND_CONTROLS.md) · [Separate reviews](../evidence/validation/D217_MARKED_DIAMETER_FIVE_RECONSTRUCTION/SEPARATE_REVIEWS.md)

## D218 independent reserved-mark supplier — Director accepted within exact proved scope

The named family `[[p],[q_1,...,q_ell],[r_1,...,r_j],[t]]` is graceful with p,t independently positive odd, ℓ≥2 even with one positive even quota, j≥3 odd with one or two positive even quotas, and ℓ+j≥7. All other interior quotas are positive odd and magnitudes vary independently. The proof includes physical reversal. The reserved marks leave a single-interval transfer sequence with two nonfinal even slots and arbitrary final quota. Complementary branch moves give the exact D217 fold, and the exterior weights exchange (2,m−3) under fixed-label restoration. The exact minimum-size hand control and two independent reviews passed. [Proof](INDEPENDENT_RESERVED_MARK_TRANSFER_SUPPLIER.md) · [Control](../evidence/validation/D218_RESERVED_MARK_TRANSFER_SUPPLIER/HAND_CONTROL.md) · [Reviews](../evidence/validation/D218_RESERVED_MARK_TRANSFER_SUPPLIER/SEPARATE_REVIEWS.md)

## D219 independent marked phase-switch supplier — Director accepted within exact proved scope

Equal-length two-interval trimming with each interval losing a labels and jump Δ is feasible exactly when |Δ|≤a<n for this reflected prescription. With the D218 reserved slots, the parity-count menu is exact for the declared single-switch recipe and keeps the D217 fixed-label exterior exchange. The named original is supplied in the stated unbounded odd-flank count domain, and with all quotas independently positive even when a right interior quota is at least four, with physical reversal. The 30- and 32-edge controls passed on both named graphs and their transitions. [Proof](INDEPENDENT_MARKED_PHASE_TRANSITION_SUPPLIER.md) · [Controls](../evidence/validation/D219_MARKED_PHASE_TRANSITION_SUPPLIER/HAND_CONTROLS.md) · [Reviews](../evidence/validation/D219_MARKED_PHASE_TRANSITION_SUPPLIER/SEPARATE_REVIEWS.md)

## D220 direct nine-host fixed-mark allocation — Director accepted within exact proved scope

The folded source of `[[2],[2,2],[2,2,2,2,2],[2]]` admits the exact marks (0,30,29,5,2,3) inside the retained D219 slot bands. Joint allocation to all nine actual hosts uses each of the eighteen residual labels and each of the eighteen residual differences once, with two terminals at every host. The exact named reconstruction exchanges weights 2 and 27 and yields spectrum [1,30]. The proof also gives the full fixed-mark complementary-slot criterion, the Arm A moment 43, and a tagged exact-cover equivalence conditional on a lawful skeleton. The one positive decides registered existence. No diagnostic was prepared. [Proof](DIRECT_JOINT_FIXED_MARK_ALLOCATION.md) · [Named control](../evidence/validation/D220_DIRECT_JOINT_FIXED_MARK_ALLOCATION/HAND_CONTROLS.md) · [Separate reviews](../evidence/validation/D220_DIRECT_JOINT_FIXED_MARK_ALLOCATION/SEPARATE_REVIEWS.md)

## D221 independent all-even marked supply — Director accepted for the full registered domain

Every original `[[p],[q_1,...,q_ell],[r_1,...,r_j],[t]]` in the registered domain with independently positive even quotas, even ℓ≥2, odd j≥3 and ℓ+j≥7 is graceful, including physical reversal. The D220 fixed-band seed grows four independent even quotas, including its stated (4,3) extension. Flexible marks cover even h. A shifted reserve handles odd h with a left interior quota at least four. With both interior lists all twos, the four-host allocation returns a contiguous palette and reduces the odd-h case to the enlarged D220 pattern. D219 covers the remaining case with a right interior quota at least four. The two changed exterior weights exchange on each new named construction. [Proof](INDEPENDENT_ALL_EVEN_MARKED_SUPPLY.md) · [Named controls](../evidence/validation/D221_INDEPENDENT_ALL_EVEN_MARKED_SUPPLY/HAND_CONTROLS.md) · [Independent reviews](../evidence/validation/D221_INDEPENDENT_ALL_EVEN_MARKED_SUPPLY/SEPARATE_REVIEWS.md)

## D222 parity-compatible all-odd supply — Director accepted within exact partial-positive scope

The D217 extreme-root fold and fixed-label restoration require E≡C, where E sums the even-quota center labels and C sums all slot labels. The generalized complementary bands have C=Hm+δ(h+1) and exact terminal resources. At imbalance three the new marked skeleton fits every registered multiplicity. The 21-edge named seed grows independently at both flanks and one odd-side interior host at h=5, for both multiplicity splits. Separately, a matched lift of a double star gives any selected original branch label zero at every registered multiplicity, supplying arbitrary growth at that one branch. Physical reversal holds for both constructions. The general multi-branch complement remains unresolved. [Proof](PARITY_COMPATIBLE_ALL_ODD_SUPPLY.md) · [Controls](../evidence/validation/D222_PARITY_COMPATIBLE_ALL_ODD_SUPPLY/HAND_CONTROLS.md) · [Reviews](../evidence/validation/D222_PARITY_COMPATIBLE_ALL_ODD_SUPPLY/SEPARATE_REVIEWS.md)

## D223 affine-cycle cross-interior odd supply — Director accepted within exact partial-positive and unbounded-multiplicity scope

With unit flanks, any two chosen named interior branches on opposite sides can independently receive arbitrary positive odd quotas, all others unit, for every registered split at h=5,6,7,8 and for all ℓ≥4 at every registered h. The h→h+3 shift and six-row insertion return exact unit alphabets and a shared insertion cut with the two actual recipients. Three direct unit bases give all size classes. The h=5 packet families retain their additional independent quotas. The exact earlier D222 proposed discriminator and the exact h=8 single-gap discriminator both have named symbolic positives. Physical reversal is included. [Proof](AFFINE_CYCLE_CROSS_INTERIOR_ODD_SUPPLY.md) · [Named controls](../evidence/validation/D223_AFFINE_CYCLE_CROSS_INTERIOR_ODD_SUPPLY/HAND_CONTROLS.md) · [Reviews](../evidence/validation/D223_AFFINE_CYCLE_CROSS_INTERIOR_ODD_SUPPLY/SEPARATE_REVIEWS.md)

## D224 two-left-pair parity-adapted supplier — Director accepted for the full registered domain

With unit flanks, ℓ=2, j=2h−5 and h≥9, any chosen actual interior branch on each side can independently have an arbitrary odd quota at least three, all remaining quotas unit. The Director's proposed marks have exact h=9 and h=10 positives. For unbounded supply, a different marking puts the low receiver on the left and the sole high suffix row on the right. Its h→h+4 recurrence preserves the cut, both terminal alphabets and the physical roles, using exactly two left pairs. Four direct unit bases and a shared gap give the complete domain and its physical reversal. [Proof](TWO_LEFT_PAIR_PARITY_ADAPTED_SUPPLIER.md) · [Named controls](../evidence/validation/D224_TWO_LEFT_PAIR_PARITY_ADAPTED_SUPPLIER/HAND_CONTROLS.md) · [Reviews](../evidence/validation/D224_TWO_LEFT_PAIR_PARITY_ADAPTED_SUPPLIER/SEPARATE_REVIEWS.md)


## D225 three-interior odd-quota supplier — Director accepted within exact proved scopes

For h≥5, ℓ+j=2h−3, even ℓ≥2 and odd j≥3, fix unit flanks and all unchosen interior quotas at one. D225 supplies two chosen branches on the ℓ side and one on the j side for every registered split, and one on the ℓ side and two on the j side for j≥5 or h=6. The three chosen odd quotas are independent, including the unit boundary, and may be attached to arbitrary selected actual branches. Physical reversal preserves the construction. Pair placement plus the low-3 outer identity lift extends D224 or the D223 h=6 seed as applicable. At ℓ=2,h≥6 a new h→h+4 unit recurrence maintains a top identity row. After shared insertion, moving this row to the new maximum leaves two intervals exchanged by high offset 1. That enlarges the second selected ℓ-side quota independently. The D223 h=5 packets handle the other two-left-pair case. [Proof](THREE_INTERIOR_ODD_QUOTA_SUPPLIER.md) · [Named controls](../evidence/validation/D225_THREE_INTERIOR_ODD_QUOTA_SUPPLIER/HAND_CONTROLS.md).


## D226 movable anchor-bank supply — Director accepted within exact proved scopes

For h≥6, ℓ+j=2h−3, even ℓ≥2 and odd j≥3, the marked fold independently supplies all requested positive odd quotas, including nonunit flanks, whenever the selected actual L₃ and H₁ quotas meet r+1≥K and s≥P+D in a lawful pair placement. One even-side interior quota ≥2h+3 and one odd-side interior quota ≥2h−5 suffice uniformly, or ≥2h+1 on the even side with unit flanks. A top identity block at L₃ suffices for decreasing high offsets. Two installments at H₁ fund the two orientations of low growth while preserving all other named quotas and the top identity. The construction and literal two-edge restoration include physical reversal and no upper bound on the number of independently variable hosts. The separate two-cross-interior corollary uses the retained odd–odd, mixed singleton and even–even routes for arbitrary positive integer quotas at the two chosen interiors, with unit flanks and all others unit. [Proof](UNBOUNDED_MULTI_HOST_ANCHOR_BANK_SUPPLY.md) · [69-edge control](../evidence/validation/D226_UNBOUNDED_MULTI_HOST_ANCHOR_BANK_SUPPLY/HAND_CONTROLS.md).


## D227 capacity-free paired packets — Director accepted within exact proved scopes

Centered outer addition sends q to q+2b for independently supplied auxiliary allocations, and indexed block multiplication sends q to aq. D225 unit seeds therefore supply the all-three and all common-quota families. Embedded smaller unit packets give nonuniform binary families at unbounded multiplicity, including the four-unit-host family h≥9 that fails every D226 identity-bank admission. Named roles admit an exact pair-count test. Any supplied degree-two projected graph lifts exactly when each cycle has even high parity. A binary witness strictly separates a joint lift from one duplicated packet at fixed offsets and counts. Low-only binary centered support is classified, with direct independent packets for all its admissible cases. An unbounded sparse family with a named 29-edge control lies outside centered completion and has direct marked positives. A separate named 31-edge positive uses a preexisting depth-three bank beyond the D226 admission guarantee. [Proof](INDEPENDENT_CAPACITY_FREE_PAIRED_PACKET_SUPPLY.md) · [Named controls](../evidence/validation/D227_INDEPENDENT_CAPACITY_FREE_PAIRED_PACKET_SUPPLY/HAND_CONTROLS.md).


## D228 size-independent packets and exact four-state obstruction — Director accepted within exact symbolic scopes

Shifting roles by four and ordinary coordinates by (n,n−4), then returning the prescribed two anchors, gives exact finite vacancies and an F-independent row model with both inventories and all host demands. Control A recovers D225 and Control C supplies the alternative-state X transition. For X=(3,1,1,1;1,1,1,1), no β=1 state can depart and every valid departure returns β′=1. The word XX is impossible from the entire four-state subset, so no diagnostic preparation is needed. The former D227 named 33-edge comparison is centered negative and general marked positive, with the two exterior weights 1 and 27 exchanged. [Proof](FINITE_STATE_BINARY_MULTIPLICITY_GROWTH.md) · [Named controls](../evidence/validation/D228_FINITE_STATE_BINARY_MULTIPLICITY_GROWTH/HAND_CONTROLS.md).


## D229 homogeneous-pair finite kernel — Director accepted within exact proved and static preparation scopes

Every registered physical quota list allows homogeneous free complementary pairs after choosing five special quotas. Both U/V self-transitions at both retained states and the size-independent terminal cap are verified. At h≥14 four removable actual pairs of one quota type reduce h by four, and compatible core/cap witnesses at 10≤h≤13 extend through homogeneous growth with exact named reconstruction and reversal. The two 57-edge V controls and the D228 matched cap check give full spectra. The reduction is conditional on covering 13,632 physical count types. The frozen diagnostic uses 416 aggregate core keys (3,840 placements) and 64 cap keys, with independent endpoint audit and exact negative exhaustion before arithmetic physical coverage. [Proof](HOMOGENEOUS_PAIR_FINITE_KERNEL_SUPPLY.md) · [Preparation](../evidence/validation/D229_HOMOGENEOUS_PAIR_FINITE_KERNEL_SUPPLY/PREPARATION.md).


## D229 scientific execution and exact binary theorem — Director accepted

The single authorized frozen run independently verified 416 positive core keys and 63 positive cap keys, retaining the exact symbolic X/S1 cap negative. All 13,632 count types at 10≤h≤13 have verified compatible core/cap joins, with no unresolved or architecture-excluded types. Both separate reviewers reconstructed every named original and fold and verified both spectra and digests. The complete positive S2 relation also proves the finite compatibility requirement directly. The accepted homogeneous-pair reduction therefore establishes graceful supply for the exact registered four-section family at h≥10 with even ℓ≥2, odd j≥3, ℓ+j=2h−3 and independent binary quotas, including physical reversal. The Director accepted this exact instantiation at `973674e55493d7d212bd6c59984c6e0e7e16aa4f`. No claim extends below h=10 or to other families. [Execution report](../evidence/runs/d229-homogeneous-pair-finite-kernel-001/EXECUTION_REPORT.md) · [Independent closeout reviews](../evidence/runs/d229-homogeneous-pair-finite-kernel-001/SEPARATE_REVIEWS.md).

## D230 parameterized pair-quota growth — Director accepted within exact partial-positive scope

At the registered D229 geometry, D227 composition supplies independent quotas in {d(2r+1),d(2r+3)} for r≥0, d≥1 at h≥10. The S2 P₂ base and a fixed 16-row augmentation prove returning P_q for every positive integer q, with one replacement each at L₇,L₈ and both S2 anchors. Any finite sequence of these homogeneous four-pair groups may be inserted before a compatible D229 binary cap, with retained named removal/restoration, variable parity between groups and physical reversal. The 49- and 73-edge named controls verify both actual spectra, including the P₃-to-P₅ augmentation. For equal quotas within each of four pairs the exact crossing count and first moment are necessary, and uniform even growth in every component of any supplied S2 packet is constructive. Unequal four-pair universality is unresolved. [Proof](PARAMETERIZED_INDEPENDENT_PAIR_QUOTA_GROWTH.md) · [Named controls](../evidence/validation/D230_PARAMETERIZED_INDEPENDENT_PAIR_QUOTA_GROWTH/HAND_CONTROLS.md).

## D231 independent coordinate insertion — Director accepted with a finite remainder

The reflected upper-track change makes all four tag-specific endpoint maps signed displacements. The exact sparse allocation at offset 3 returns S2 for every odd Q≥9 with other quotas one. Aligned insertions preserve the actual rows and provide independent even augmentations at the other three pairs whenever Q≥19, including the split distance-two insertion. Every unordered positive odd four-tuple with maximum at least 19 therefore has a returning placement. Shorter cuts supply all normalized keys of maximum at least 11 and the five keys (1,1,c,9). Both exact named originals with 57 and 101 edges and their folds and reversals have verified spectra and literal exchanges. [Proof](INDEPENDENT_COORDINATE_INSERTION_SUPPLIER.md) · [Named controls](../evidence/validation/D231_INDEPENDENT_COORDINATE_INSERTION_SUPPLIER/HAND_CONTROLS.md).

## D231 complete finite-kernel instantiation — Director accepted

The single V3-admitted frozen invocation covered all 29 residual aggregates with independently audited first-placement positives, leaving 293 of 322 placements unvisited after coverage. Both independent closeout reviews checked every complete lift, all 116 named original, fold and reversal spectra and digests, and 7,636 edge differences. Combined with 136 accepted symbolic normalized positives, D231 independent insertion for maximum at least 19, and D230 common even augmentation, this proves every unordered four-tuple of positive odd quotas admits a returning S2 packet at some numerical placement. This conclusion is numerical and retains the accepted exact S2 source and lift premises. Broader physical, heterogeneous-pair and nonbinary core/cap supply are outside its scope. [Execution and theorem](../evidence/runs/d231-unequal-pair-return-kernel-001/EXECUTION_REPORT.md) · [Independent reviews](../evidence/runs/d231-unequal-pair-return-kernel-001/SCIENTIFIC_REVIEWS.md).

## D232 independent host chains and heterogeneous physical pair supply

D232 proves the unequal sparse returning S2 supplier at odd A≥9, B≥3 and A+B≥18. Disjoint chain insertion grows each other low or high quota independently to any positive odd value provided A≥9+2R_H, B≥3+2R_L and (A+B+6)/2≥12+R_L+R_H, using the exact displacement sums R_L,R_H. The uniform sufficient bounds are A≥17, B≥11 and A+B≥34. The result also admits the established common even augmentation. Whole same-side branch pairs may be restored in four-pair groups with either equal-within-pair D231 supply or the D232 reservoir test at some lawful placement, before a compatible D229 binary cap. It includes a globally distinct nonbinary family outside both the prior equal-pair removal architecture and D226 admission. Three complete named certificates check the 57-, 85- and 115-edge cases, with exact folds, literal restoration and reversals. Director accepted within these exact scopes at scientific checkpoint `36bf9cbec4d92631b387388da516ade717014cd7`. [Proof](INDEPENDENT_HOST_CHAIN_HETEROGENEOUS_PAIR_SUPPLY.md) · [Named controls](../evidence/validation/D232_INDEPENDENT_HOST_CHAIN_SUPPLY/HAND_CONTROLS.md).

## D233 single-reservoir supplier and unit-partner decomposition

For independently odd A≥1, B≥5 and A+B≥10 the alternative sparse packet returns S2. Independent chain growth admits A≥1+2R_H, B≥5+2R_L and (A+B+6)/2≥8+R_L+R_H, with uniform sufficient bounds A≥9, B≥13, A+B≥26. Under the stated exact lift a sole positive odd quota Q admits a placement except Q=3; dominant L4 admits every Q≥5, and the lower moment gives no blanket low-role exclusion. Seven named positives include the exact former dominant-17 original by whole-branch name transport and both small H1 values. Seven extra unit-partner aggregates follow from low-3/4 path allocations. Same-side unit-partner removal and restoration with an independently supplied compatible binary D229 remainder admits the two stated padding regimes, including a singleton-nonbinary family outside both prior group architectures. Director accepted within exact proof and static scopes. [Proof](SINGLE_RESERVOIR_UNIT_PARTNER_SUPPLY.md) · [Controls](../evidence/validation/D233_SINGLE_RESERVOIR_UNIT_PARTNER_SUPPLY/HAND_CONTROLS.md).

## D233 one-shot unit-partner evidence

The one frozen D233 V1 invocation covered 202 aggregate keys with independently audited rank-zero placements. All 99 keys containing a quota-three partner and 103 of 149 nonbinary-only keys are covered. The Director accepted the exact partial result and the V1 qualification. Both committed independent reviews checked 6,992 residual rows, 9,214 lifted rows, 808 graph spectra and digests, and 54,632 actual endpoint differences. The symbolic threshold and unit-partner results remain accepted. Positive certificates may supply their exact packet profiles in lawful same-side restoration. No new aggregate exclusion or theorem instantiation follows. [Execution report](../evidence/runs/d233-unit-partner-return-kernel-001/EXECUTION_REPORT.md) · [Verified exact inventory](../evidence/runs/d233-unit-partner-return-kernel-001/VERIFICATION.json).

## D234 reduced padding, finite-band supply and exact arithmetic

The D233 accepted one-, two- and three-nonbinary unit-partner suppliers give a reduced-padding physical theorem at g=ceil(M/3), p=4g−M under the exact side capacities and compatible binary remainder. The h=14, ℓ=2, j=23 comparison lies outside the two previously stated D233 tests when one nonbinary quota is below seventeen. D234 makes exact returning S2 feasibility a constructive finite-band semilinear/arithmetic predicate. Its short bridge path permits independent even increases at all eight hosts above a new base. Exact widths six and seven and all fourteen normalized {3,5} multisets are supplied. The fixed-width reservoir exchange supplies additional heterogeneous pairs and an already supplied terminal cap can become a returning packet after common +2. Director accepted the exact constructive and arithmetic scopes. General min-one supply and the conditional K_s physical extension remain uninstantiated. [Proof](FINITE_BAND_HETEROGENEOUS_PAIR_SUPPLY.md) · [Controls](../evidence/validation/D234_FINITE_BAND_HETEROGENEOUS_PAIR_SUPPLY/CONTROLS.md).

## D235 finite growth-marked coverage

The exact exchange resolves D234's 24-placement discriminator and yields a 51-edge named control with all four graph-and-label digests independently reproduced. Its (S_1) and (S_0) cuts independently increase all four designated odd quotas, proving unconstrained growth of the two nonunit pairs in its exact two-unit-pair domain. Additional parallel exchanges, frontier bridges and signed blocks, together with retained suppliers, give 67 of 97 normalized whole parameter types. The finite sufficient marked-base theorem lifts every quota clamped to five by exact independent two-row loops at the required offset states. The registered residual is 30 types and 2,136 placements. The broadened conditional physical decomposition retains same-side capacity, binary partners and padding, binary flanks and a compatible D229 remainder. [Proof](FINITE_GROWTH_MARKED_HETEROGENEOUS_PAIR_COVERAGE.md) · [Crosswalk](../evidence/validation/D235_FINITE_GROWTH_MARKED_PAIR_COVERAGE/CROSSWALK.md) · [Static contract](../evidence/validation/D235_FINITE_GROWTH_MARKED_PAIR_COVERAGE/PREPARATION.md) · [Director handoff](../handoffs/CODEX-20261128-d235-growth-marked-coverage.md).

The Director accepted D235 at `b33ee51272a319399fb4ad41883e69f7ba728372` within its exact symbolic resolution, independent two-pair growth, parallel reservoir exchanges, signed shift word, frontier excursions and growth-mark sufficiency scopes. Acceptance includes 67/97 complete types, the frozen 30-type and 2,136-placement residual registration, exact frontier traversal and the independent endpoint and mark audit. [D235 handoff](../handoffs/CODEX-20261128-d235-growth-marked-coverage.md).

## D235 mathematical discharge of D233 unit-partner supply

Independent review confirms the D235 CCCC theorem supplies the 46 historically unresolved nonbinary-only t=4 profiles. Together with the exact D233 thresholds and audited positives, this supplies every four positive odd unit-partner pair collection except singleton-three in returning S2. The minimal-padding physical consequence holds with actual same-side unit partners and side capacities, binary flanks, p=−M mod 4 available unit padding, and a compatible binary D229 remainder h−M−p≥10. The exact h=14 comparison with right nonbinary quotas 5,7,9,11 needs zero padding. [Reviewed mathematical closure](D235_D233_UNIT_PARTNER_MATHEMATICAL_CLOSURE.md).

## D235 execution disposition

The reviewed D235 mathematical closure is independent of the frozen residual diagnostic. The 67 accepted whole-type constructions remain valid. D235 V1 is blocked before scientific release by WinError 1314 when setting the exact hard working-set limit for the at-creation Job. All 30 residual types remain unresolved, with 2,136 unvisited placements, zero scientific records and no architecture exclusion. [Independent closure](D235_D233_UNIT_PARTNER_MATHEMATICAL_CLOSURE.md) · [Blocker](../evidence/validation/D235_OPERATIONAL_QUALIFICATION_001/QUALIFICATION_BLOCKER.md).

The Director accepted the D233 mathematical closure and the exact D235 V1 pre-release stop at `fc199f952e8caec6513fa73d7a9c4a9691a6d344`. Suitable pair placement and orientation are existential. The D233 historical experiment and all V1 bytes remain preserved.

## D235 V2 marked coverage after one bounded invocation

V2 qualified the new exact native committed-memory contract and released once. Independent arithmetic reconstructed 24 audited positives in the 30-key residual. The exact accepted marked-cut loop theorem extends each to its whole parameter type. Adding these to the 67 proved types gives 91 of 97 normalized min-one types in this evidence. D234's minimum-three supply remains retained. The corresponding exact named D229-compatible reconstruction applies where every actual removed group is supplied. The broader universal returning S2 and general K_s consequences remain conditional. [Scientific report and reviews](../evidence/runs/d235-growth-marked-pair-kernel-002/EXECUTION_REPORT.md).

The Director accepted the D235 V2 result at `bb2dd610c453c523430abdee6c827ae59f4991e0` within its exact qualification, witnessed supply and shared-node-limited scopes. Preserve the 91-type union and the six unresolved types with no exclusion.

## D236 physical reductions and exact compatible-kernel scope

The retained D234 minimum-three result only covers spread at most two. For wider quotas subtract the actual minimum minus one, pair adjacent selected names by quota on each physical side, and apply the D235 91-type union: each side contributes at most one C/E straddler, whereas each historical unresolved type needs at least three. D230 restores the common even amount. This supplies all groups containing a nonbinary branch under the chosen same-side pairing. It proves the K_s binary-remainder restoration with its exact capacities and gives reduction of arbitrary positive odd originals, including arbitrary flanks, to h=10..13 in floor((h−10)/4) steps. The 175-edge named control has eight distinct nonbinary right quotas and no right units. The exact core/cap bounded frontier and independent common growth produce a compatible subfamily. A 45-edge one-extra-row cap repair and a size-independent Q=5 one-donor repair after a lawful final P3 are proved by exact named arithmetic. General alternative kernel supply remains open. [Proof](ARBITRARY_ODD_PHYSICAL_REDUCTION_AND_COMPATIBLE_KERNEL.md) · [Controls](../evidence/validation/D236_ARBITRARY_ODD_PHYSICAL_KERNEL/CONTROLS.md).

The Director accepted D236 at `8f2b897b79baf08b5273b77351767546ed324645` within its exact proved mathematical and evidentiary scopes, including the two physical reductions, scoped standard-cap exclusion, restricted repairs and independent component growth. [Accepted D236 proof](ARBITRARY_ODD_PHYSICAL_REDUCTION_AND_COMPATIBLE_KERNEL.md).

## D236 verified supplement and D237 paired-matching closure

The exact 81-edge cap and the arbitrary odd Q≥9 growth statement are proved for a compatible final P3 with the declared two donor releases and seven other unit cap demands. The 81- and 83-edge named original, fold and both reversals pass independent checks. The original proposal is preserved and superseded symbolically. [Supplement](../evidence/validation/D236_P3_FLANK_GROWTH_SUPPLEMENT/SUPPLEMENT.md).

D237 derives a simple auxiliary of diameter at most five by genuine matching and actual sibling pairs, and proves that its graceful labeling lifts exactly when τ restores the odd inventory. Independent supply is proved for the single-host dilation subsequence, for all odd single-host quotas on the side with one more branch via α labeling, and for two restricted two-flank families. Both α orientations are excluded for the frozen 49-edge both-five target. This is not a general paired exclusion or an ordinary nongracefulness finding. [Proof](PAIRED_MATCHING_ODD_INVENTORY_CLOSURE.md) · [Controls](../evidence/validation/D237_PAIRED_MATCHING_ODD_INVENTORY/CONTROLS.md).

The Director accepted the D236 supplemental growth and D237 results at `0f7a1de166b277dcecc5c169b8a7dc27d76511ba` within their exact proved and evidentiary scopes. The Director checked all nine artifact byte identities and sizes, 20 D237 and eight D236 supplemental graph-and-label digests, and all 1,275 and 656 respective endpoint differences. [Primary proof](PAIRED_MATCHING_ODD_INVENTORY_CLOSURE.md).

## D238 conditional completion of the paired auxiliary

Fix both hubs, each extra-bearing parent and every extra in a D237 auxiliary. This is a connected tree core. Exact τ closure is fixed on it. The other vertices are precisely unit branch-pair leaves on their actual hubs, leaving an exact R226 instance on the unused label and difference palettes. The proof applies to any registered D237 auxiliary under those premises, while the prepared discriminator has one frozen target only. The 49-edge both-five case leaves the actual 2/15 auxiliary quotas. [Contract](../evidence/validation/D238_EXACT_PAIRED_CLOSURE/MATHEMATICAL_CONTRACT.md).

The Director accepted D238's exact conditional reduction and static single-target preparation at `d54ffd15b27f39b4a754b5ab641ea3236adcdfcb`. Direct review covered all eleven handoff artifact identities and sizes, exact frozen target reconstruction, ancestry, pins, tag and peel. The remaining manifest bindings are supported by committed independent reviews and preflight. No paired-closure decision or operational qualification is accepted by this disposition.

## D238 inert operational readiness

The D238-specific V9/V2 binding passed one normal and one controlled inner Job-stop qualification, independently reviewed. Both retained native two-member containment and complete terminal accounting. The interrupted staged bytes and the prior committed bytes were preserved without publication of a final interrupted record. The 21 scientific bindings are unchanged and the paired-closure question remains unresolved. [Qualification](../evidence/validation/D238_OPERATIONAL_QUALIFICATION_001/QUALIFIED.json).

The Director accepts D238 operational readiness at `85d8edf4706e29fc19daf2bdea6c4e1aa4bf5df2` within the exact two observed inert qualification cases. Direct checks covered ten qualification identities and sizes, eight operational bindings, 22 raw records totaling 29,325 bytes, 21 unchanged scientific bindings, protected refs and exact ancestry. Measured inert CPU 2.4375 s and foreground wall 4.078 s retain their documented boundary. [Readiness acceptance](../evidence/validation/D238_OPERATIONAL_QUALIFICATION_001/READINESS_ACCEPTANCE.json).

## D238 first audited paired-positive on the exact 49-edge original

The one authorized D238 run produced an auxiliary graceful labeling of the frozen both-flank-five comparison with the exact τ permutation 16→8→4→7→16. The actual odd inventory restores {15,17,21,33}. The 49-edge original and physical reversal both passed the protected checker in the run and separate exact endpoint/digest review. This resolves existence in the D237 complementary-pair architecture for the exact target only and proves a finite graceful witness. The primary stopped early at the audited positive. [Witness](../evidence/runs/d238-exact-paired-closure-001/PAIRED_WITNESS.md).

The Director accepts D238's finite paired-positive result and exact natural-execution/evidence scopes at `72ce68a376bfb3b22257aab0f6d1edc0f4e7dcab`. Direct checks covered all 122 endpoint differences, both graph-and-label digests, all 14 records/28,889 bytes, five closeout artifact hashes, readiness and Owner hashes, 21/8 frozen paths, protected pins and exact ancestry. [Acceptance](../evidence/validation/D239_STRUCTURAL_SUPPLY_AND_RELIABILITY/D238_ACCEPTANCE.json).

## D239 exact two-flank extensions

All registered h=10 both-flank-five splits follow by transferring whole reflection pairs, with their finite paired construction and unilateral odd dilation preserved. A variable small-hub family supplies h=9v+1 over its exact quota ranges. The zero-hub reflection supplies every registered ℓ≥4 split at h≥78. Two scale families admit ℓ=2 at h≡6 mod33 and h≡39 mod55 (each h≥39), and the h≡26 mod113 progression supplies every split at h≥26. Smaller special cases and exact fixed-core quota ranges are in the proof. [Proof](D239_BOTH_FLANK_FIVE_STRUCTURAL_SUPPLY.md).

The Director accepts the exact D239 construction domains and their limitations, historical evidence and prospective v17 policy at `562b167f344640af5de85b8ed7dcd41ce3a43de5`. Direct checks covered 13 changed paths, seven artifact hashes and byte lengths, the mathematical sources and separate reviews, and both protected remote upstream pins. The Director relied on Codex's report for local cleanliness, refs and baseline custody. [Acceptance](../evidence/validation/D240_UNIT_STEP_AFFINE_OBSTRUCTION/D239_ACCEPTANCE.json).

## D240 unit-step affine obstruction

The registered D239 order-stable, constant-parity integer affine hub-zero model for the full narrow \(h=11+k\) ray is impossible. Exact slope-one multiplicities and the spectrum slope sum leave constant parents or the slope tuple \((2,0,2,0,1)\) for hub, parents and units up to swapping the two units. Closure rejects both cases. The remaining grouped signed cycle forces equal left and right pendant increments, with the full coefficient geometry also yielding the Director's two contradictions. Independent review found no material error. This is a symbolic restricted exclusion, with no new finite-target or D236 cap classification. [Proof](D240_UNIT_STEP_AFFINE_OBSTRUCTION.md) · [Reviews](../evidence/validation/D240_UNIT_STEP_AFFINE_OBSTRUCTION/SEPARATE_MATHEMATICAL_REVIEW.md).

D240 is Director accepted at `7a14bcc034e43cdd492158dee2a6832d5876972c` within its exact symbolic affine obstruction, separate review and historical custody scopes. The original D239 proposal is symbolically resolved and superseded; it was never implemented or executed. The Director directly checked ten artifact hashes and byte lengths, proof, reviews, ledgers, live ancestry, both remote upstream pins and v17 continuity. Local cleanliness, local protected refs and baseline custody are Codex-verified. [Acceptance](../evidence/validation/D241_MOVABLE_EXTERIOR_MARKS/D240_ACCEPTANCE.json).

## D241 movable exterior marks and independent arbitrary-odd flank supply

**PROVED WITHIN REGISTERED SCOPES.** In the registered four-section geometry with h≥10, every homogeneous positive odd interior q admits independently arbitrary positive odd flank quotas p,t≥q. The new marks move the flanks to L3 and L_(h−1), and the shifted spine reserves preserve the exact S2 transport. Four independent seeds grow the inherited right flank, returning packets supply multiplicity, and the final identity host grows the actual left flank. Every admitted D236 deletion log leaving such a homogeneous kernel at h*=10..13 can restore its recorded same-side pairs before the homogeneous cap. Both theorems preserve exact branch and terminal names and physical reversal. The three fixed named certificates have 49, 113 and 159 edges and pass separate symbolic reviews. [Proof](D241_MOVABLE_EXTERIOR_MARKS.md) · [Named controls](../evidence/validation/D241_MOVABLE_EXTERIOR_MARKS/HAND_CONTROLS.md) · [Reviews](../evidence/validation/D241_MOVABLE_EXTERIOR_MARKS/SEPARATE_REVIEWS.md).

D241 is Director accepted at `07fff1e094691b9bacee62017f71f91fbdbcb7b0` in exact levels A–D. The Director checked the five declared hashes and byte counts, the 5,858-byte handoff and its SHA-256, mathematical and review records, live remote ancestry and path scope, and both protected remote main refs. Local cleanliness, protected local refs and baseline custody are Codex-reported and were rechecked at intake. KEEP v17. [Acceptance](../evidence/validation/D242_BINARY_INTERIOR_KERNEL_SUPPLY/D241_ACCEPTANCE.json).

## D242 complete compatible binary-interior kernel and adjacent-odd supply

**COMPLETE — FULL REGISTERED COMPATIBLE COVERAGE.** The alternate marks compose with independently supplied cut-certified S2 cores and pre-anchor caps for every registered h=10..13 binary-interior representative. The single qualified attempt verified 352 core and 16 cap keys and supplied all 3,408 actual physical count types. It ran 6,816 protected original and reversal checks. A separate independent reconstruction checked all 13,632 named spectra and graph identities. Right cut growth and final left identity growth supply independently arbitrary positive odd flanks. Same-side homogeneous pair deletion and exact reconstruction prove the unbounded h≥10 theorem, including reversal and independently admitted D236 returning groups. Common even augmentation preserves the core cut and cap compatibility, giving adjacent-odd interiors {q,q+2} and arbitrary independently odd flanks p,t≥q. [Proof](D242_BINARY_INTERIOR_KERNEL_SUPPLY.md) · [Closeout](../evidence/validation/D242_BINARY_INTERIOR_KERNEL_SUPPLY/SCIENTIFIC_CLOSEOUT.md) · [Separate reviews](../evidence/validation/D242_BINARY_INTERIOR_KERNEL_SUPPLY/SCIENTIFIC_REVIEWS.md).

D242 is Director accepted at `5036f838e5e4c085cffba3e3a3346f459552703b` in its exact registered compatible, binary and adjacent-odd, restoration, qualification and recovery scopes. The Director directly verified live remote ancestry, both upstream pins, the baseline tag and peel, all 19 artifact identities and the 8,766-byte handoff. Actual local execution and full archive and endpoint audits remain Codex-reviewed. Retain the CPU overlap correction, unmetered post-attempt review limitation and distinction between the embedded historical module list and the recorded live D242 closure. Project instructions KEEP v18 and repository reliability policy KEEP v17. [Acceptance](../evidence/validation/D243_EXTERIOR_NEUTRAL_AUGMENTATION/D242_ACCEPTANCE.json).

## D243 exterior-neutral augmentation and independent component growth

**SYMBOLICALLY PROVED.** Four explicit zero-exterior core auxiliaries with both S2 anchors preserve every certified D242 core cut. The seven-row cap auxiliary fills the exact two tagged pre-anchor complements and preserves L7/L8 replacement counts without raising L3. Therefore all registered positive adjacent-odd interiors {q,q+2} allow independently arbitrary positive odd flank quotas, including reversal and admitted D236 restoration. Independent core and cap shifts supply an exact two-component menu, using eligible actual singles, parity at every side/quota and exactly three cap free pairs. Any eligible all-size profile reduces by removing four same-quota core pairs at a time. All four fixed controls pass actual named spectrum and protected original/reversal checking. [Proof](D243_EXTERIOR_NEUTRAL_AUGMENTATION.md) · [Controls and reviews](../evidence/validation/D243_EXTERIOR_NEUTRAL_AUGMENTATION/CONTROLS_AND_REVIEWS.md).

D243 is Director accepted at `f0d9f4cc06b89a634a7791ca7198ccd8598f8a75` in its full proved scopes. Direct Director checks covered live ancestry, both upstream pins, baseline tag and peel, eight artifact identities, the separate 6,752-byte handoff, five numerical auxiliaries, 16 named spectra and 1,432 endpoint differences. Local execution, protected checker invocations and raw/archive custody remain Codex-reviewed. KEEP Project instructions v18 and repository reliability v17. [Acceptance](../evidence/validation/D244_ARBITRARY_ODD_TERMINAL_CAP/D243_ACCEPTANCE.json).

## D244 complete arbitrary-odd physical terminal-cap supply

**COMPLETE — FULL PHYSICAL CAP COVERAGE.** All 336 normalized physical types are supplied by 233 constructive and 103 newly audited marked results. The one qualified attempt has 82 exact numerical certificates, both variants and reversals for every actual original, 1,344 protected checks and 2,688 independently verified spectra. Finite minimum normalization, independent marked loops and the exterior-neutral common shift prove arbitrary positive odd cap interior demands for some lawful arrangement respecting each actual side. Both exact replacements survive and the actual left flank grows independently. A remaining adjacent-odd core with the stipulated side counts yields compatible physical gracefulness and exact admitted D236 restoration and full eligible larger reduction. [Proof](D244_ARBITRARY_ODD_TERMINAL_CAP.md) · [Closeout](../evidence/validation/D244_ARBITRARY_ODD_TERMINAL_CAP/SCIENTIFIC_CLOSEOUT.md) · [Reviews](../evidence/validation/D244_ARBITRARY_ODD_TERMINAL_CAP/SCIENTIFIC_REVIEWS.md).

## D245 adaptive h=10 core supply and guarded exterior-neutral growth

D245 proves the cut-free common normalization, exact uniform-band core loops and adaptive same-side subset relation with D244 cap supply. The retained 21,900 types and 2,595 added by independently audited supplied operands give an exact recorded crosswalk of 24,495 of 36,575 global types. The two-reservoir D227 alternative is constructive under exact dose inequalities, with uniform guards H1≥25 and L3≥39 for a lawful placement and other core interiors ≥3. In particular all 17 interiors independently odd and at least 39 suffice, with arbitrary odd flanks. These domains admit exact D236 restoration when reached by the recorded deletion log. [Proof](D245_ADAPTIVE_ARBITRARY_ODD_CORE.md) · [Reviews](../evidence/validation/D245_ADAPTIVE_ODD_CORE/REVIEWS.md).

## D246 bounded free pairs and complete selected L2/right-exterior returning supply

The exact width-six/width-twelve free-only auxiliaries give selective common increments and anchor reinstatement. A D227 reservoir budget with H1≥27 and L3≥41 and the lawful physical packing argument reduce arbitrary-odd h=10 supply to six free core quotas ≤39 with the four singles and right flank still independently arbitrary. Separately, D246 proves all independently positive odd L2 and L5 quotas with every other g=6 core host unit and exact S2. The closed midpoint, two skew rays and balanced (4,2) insertion cover all magnitudes. This supplies the actual two-left-exceptional, all-other-interior-unit family at every lawful split for h=10+4r and arbitrary positive odd flanks, via D244 and admitted D236 restoration. The common-baseline nine-core-interior extension also follows by D243. [Proof](D246_FREE_PAIR_AND_COMPULSORY_SINGLE.md).

## D247 shared H5 reservoir and complete selected triple supply

The shared H5 gap can supply simultaneous low growth through disjoint reflected-output exchanges under the exact support guard; it renews its shared cut and can be preceded by an anchored D227 outer addition. This supplies arbitrary right singles with L2/free hosts unit. The closed midpoint axis/rays and two-row calibration or adjacent H5 absorption prove independently arbitrary positive odd L2,H5,L5 with every other g=6 host unit, including all seven proposed residual pairs. Closed L6/L7 blocks supply the exact dominant-L2 domain. Actual D244 cap composition, reversal and admitted D236 restoration follow for the stated named exceptional subfamilies. [Proof](D247_SHARED_HIGH_RESERVOIR.md).

## D248 complete arbitrary-odd unit-free core

The odd adjacent-row reservoir returns an exact exterior cut. Together with the balanced blocks it regenerates the constructive crosswalk 733+240+101 out of 1,155, leaving 81 canonical types. Exact tail and small matches and two raw three-band constructions supply all 81 whole exterior rays from t=1. Thus with the six free hosts unit, every positive odd L2,H5,L6,L7,L5 demand is supplied after canonical matching of the actual right-singleton quotas, with both S2 anchors. D244 supplies the actual cap. The same-side capacity condition selects three actual unit pairs for a full h=10 kernel; D246 common free shifts and D243 common interior shifts give the stated extensions. [Proof](D248_COMPLETE_UNIT_FREE_CORE.md).

## D249 anchor-relocation shells and independent one-triple core supply

Rigid relocation preserves the two actual S2 anchor identities and independently adds rows at only the six free hosts over every supplied D248 core. The exact finite relation has nine supplied masks including zero and all-three, and 55 rigid exclusions. Side projection supplies 28 of 44 physical binary free keys. The alternative corner, closed-band and calibrated suppliers give all six one-triple keys with independently arbitrary positive odd compulsory and exterior demands, for a combined 34 keys. The all-host shell repeats to any common positive odd free quota. D244 cap supply and admitted D236 reconstruction apply in these exact physical domains. [Proof](D249_INDEPENDENT_ANCHOR_RELOCATION.md) · [One-triple supplement](D249_ONE_TRIPLE_SUPPLY.md).

## D250 complete adjacent-odd free-host supply

Exact nine-corner, closed-prefix and raw three-band transports, with 12 calibrated bases, supply the three missing pair patterns for arbitrary positive odd compulsory and right exterior demands. The complete 44-key binary relation and its common even free-only lifts support every physical choice of three same-side pairs within a common adjacent-odd alphabet. The capacity implication holds at h=10 and h≡10 mod 4 via six reserved actual names, an admitted D236 deletion log and D244 cap reconstruction. This remains a sufficient kernel domain. [Proof](D250_INDEPENDENT_PAIR_PATTERN_SUPPLY.md) · [Crosswalk](../evidence/validation/D250_PAIR_PATTERN/CROSSWALK.json).


## D251 compatible arbitrary-odd kernel and residue supply

**PROVED CONSTRUCTIVELY, PENDING DIRECTOR REVIEW.** D226's raw banks may act on D248's independently supplied source, reserving eight exact outer rows to restore the original L3 and L4 S2 identities. For the fixed free roles the sufficient gates are H1 and L3 at least nine and L4 at least five. The actual side capacity split gives either a bank placement or D250 common-adjacent-odd supply for every physical h=10 kernel, without fixing the cap's H3 name prematurely. D244 chooses and supplies the exact cap, and D241 restores the original and physical reversal. D236's admitted removal can then reach this kernel at every registered h≥10 with h≡10 mod 4. Select the six names after reaching it and restore in reverse before the cap. [Proof](D251_ADAPTIVE_MOVABLE_BANK_KERNEL.md) · [Fixed evidence](../evidence/validation/D251_ADAPTIVE_BANKS/FIXED_001.json).

```lcl-capability
{
  "schema": 1,
  "investigations": [
    "D251"
  ],
  "status": "accepted",
  "id": "K-D251-BANK-RETURN",
  "kind": "extension-supplier",
  "title": "Guarded movable free-host banks with restored S2 anchors",
  "aliases": [
    "anchor restoration",
    "extreme reflection bank",
    "independent free quotas",
    "width-four outer addition"
  ],
  "mechanism": "Grow L3 identities, manufacture successive H1 banks, exchange arithmetic coordinates for positive growth and finish with an independent D227 outer packet.",
  "input": "D248 unit-free g=6 allocation with arbitrary odd compulsory and right exterior demands; Q(H1) and Q(L3) at least nine, Q(L4) at least five.",
  "topology": "Movable-mark g=6 numerical core for named four-section originals.",
  "domain": "Arbitrary positive odd free quotas satisfying the three sufficient guards at their fixed numerical roles; canonical right-single orientation; ordinary.",
  "ports": "Both exact original S2 anchor indices at L3 and L4; six actual free roles; unchanged four compulsory roles and right exterior.",
  "resources": "Two exact palettes, top identity bank, two freshly manufactured H1 orientations, eight reserved outer rows.",
  "output": "Independent complete heterogeneous fixed-placement allocation with both exact S2 anchors.",
  "exclusion": "Failure of a guard leaves this construction inapplicable; no classification of that fixed vector follows.",
  "dependencies": [
    "D226",
    "D227",
    "D248"
  ],
  "compatibility": [
    {
      "mode": "verified",
      "target": "D241 S2 insertion",
      "basis": "The exact S2 anchor coordinates and indices return and size remains at least eleven."
    }
  ],
  "primary": [
    "research/D251_ADAPTIVE_MOVABLE_BANK_KERNEL.md"
  ],
  "disposition": [
    "research/DECISIONS.md::## D251 Director acceptance"
  ],
  "navigation": [],
  "supersedes": []
}
```

```lcl-capability
{
  "schema": 1,
  "investigations": [
    "D251"
  ],
  "status": "accepted",
  "id": "K-D251-ODD-H10",
  "kind": "standalone-supplier",
  "title": "Complete adaptive movable-core and cap supply at h*=10",
  "aliases": [
    "arbitrary odd kernel",
    "same-side pair capacity",
    "large-bearing pairs",
    "adjacent odd alphabet"
  ],
  "mechanism": "Classify actual selected pair capacities in three quota bins, use restored bank supply or common adjacent-odd free supply, then attach independent arbitrary cap.",
  "input": "Actual named original with even left at least two, odd right at least three, seventeen interiors, and every quota positive odd.",
  "topology": "Named four-section lobster with two actual exterior branches and h=10.",
  "domain": "All positive odd interior and exterior magnitudes, with adaptive physical pair placement and orientations; ordinary original and reversal.",
  "ports": "Three same-side core pairs, four actual core singles, right exterior, seven cap interiors with odd left count, both S2 anchors.",
  "resources": "Actual names and full terminal palettes, D248 seed, D250 common alphabet or D251 bank, D244 compatible cap.",
  "output": "A complete compatible core and cap for every registered h=10 kernel with exact reconstructions and reversal.",
  "exclusion": "No assertion that any prescribed partition or fixed numerical role assignment works. Other reduced residues remain open.",
  "dependencies": [
    "D241",
    "D244",
    "D248",
    "D250",
    "K-D251-BANK-RETURN"
  ],
  "compatibility": [
    {
      "mode": "verified",
      "target": "D236 arbitrary-odd deletion log",
      "basis": "Choose free names after reaching h*=10; returning packets attach to the supplied core before its compatible cap."
    }
  ],
  "primary": [
    "research/D251_ADAPTIVE_MOVABLE_BANK_KERNEL.md"
  ],
  "disposition": [
    "research/DECISIONS.md::## D251 Director acceptance"
  ],
  "navigation": [],
  "supersedes": []
}
```

```lcl-capability
{
  "schema": 1,
  "investigations": [
    "D251"
  ],
  "status": "accepted",
  "id": "K-D251-ODD-RESIDUE",
  "kind": "reconstruction",
  "title": "Arbitrary-odd h congruent to 10 mod 4 reconstruction",
  "aliases": [
    "reverse deletion log",
    "unbounded multiplicity",
    "no reserve six condition"
  ],
  "mechanism": "Use the D236 removable same-side group rule to reach h=10, supply that kernel adaptively, and restore in reverse before D244 cap and left growth.",
  "input": "Actual named all-positive-odd four-section original, h at least ten and congruent to ten mod four, with the registered side minima and parity.",
  "topology": "Four-section movable marked lobster and its physical reverse.",
  "domain": "Ordinary gracefulness and compatible reconstruction on exactly the stated residue and physical geometry.",
  "ports": "Both literal exteriors, original side and names of every restored pair, exact S2 returning core and final cap.",
  "resources": "Admitted D236 packet operands and full terminal and skeleton difference partitions.",
  "output": "Independently supplied graceful original and reversal at every admitted multiplicity.",
  "exclusion": "Other h residues, mixed parity, zero quotas, direct leaves, empty sections and general spine words remain separate.",
  "dependencies": [
    "D236",
    "D241",
    "D244",
    "K-D251-ODD-H10"
  ],
  "compatibility": [],
  "primary": [
    "research/D251_ADAPTIVE_MOVABLE_BANK_KERNEL.md"
  ],
  "disposition": [
    "research/DECISIONS.md::## D251 Director acceptance"
  ],
  "navigation": [],
  "supersedes": []
}
```


## D252 complete widened cap and odd residue supply

The size-five cap's exact width-independent interface has a joint even common shell and independent marked pumps. All 18 hard physical types have whole-type symbolic rays. The constructive prepass supplies 837 and the 18 marked search positives supply the other 54, exhausting all 891 physical keys by independently audited positives. This proves arbitrary odd cap supply, and the D251 core and D236 reconstruction give every registered h≥11 with h≡11 mod 4 in the independently positive odd domain. Physical reversals and both exterior reconstructions are exact. [Proof](D252_SIZE_FIVE_TERMINAL_CAP.md) · [Instantiation](../evidence/validation/D252_SIZE_FIVE_CAP/SCIENTIFIC_CLOSEOUT.md).

```lcl-capability
{
  "schema": 1,
  "investigations": [
    "D252"
  ],
  "status": "accepted",
  "primary": [
    "research/D252_SIZE_FIVE_TERMINAL_CAP.md",
    "evidence/validation/D252_SIZE_FIVE_CAP/SCIENTIFIC_CLOSEOUT.md"
  ],
  "disposition": [
    "research/DECISIONS.md::## D252 complete physical size-five cap",
    "research/DECISIONS.md::## D252 Director acceptance at the separate checkpoint"
  ],
  "navigation": [],
  "supersedes": [],
  "id": "K-D252-JOINT-CAP-SHELL",
  "kind": "extension-supplier",
  "title": "Size-five cap common two-row growth through a joint two-layer shell",
  "aliases": [
    "common even shift",
    "joint nine-wide outer shell",
    "odd single-copy moment"
  ],
  "mechanism": "Translate both tagged raw alphabets by nine and fill four admitted outer blocs with two-lane row matching.",
  "input": "Any exact size-five D252 terminal allocation with unit L3 and both one-row inherited replacements.",
  "topology": "Widened movable terminal cap with five offsets and nine interior roles.",
  "domain": "Supplied positive odd demands; ordinary labels; even common interior additions.",
  "ports": "Fixed L3, L8 and L9; compatible incoming S2.",
  "resources": "Two exact tagged palettes and four output and input blocks.",
  "output": "Adds two to all nine cap interiors and preserves the flank and both replacements.",
  "exclusion": "Single-copy width-nine moment is impossible, but the joint shell is exact. Other widths are separate.",
  "dependencies": [
    "D227",
    "D241"
  ],
  "compatibility": [
    {
      "mode": "verified",
      "target": "K-D252-WIDENED-CAP",
      "basis": "After marked lift apply a common even translation without growing L3."
    }
  ]
}
```

```lcl-capability
{
  "schema": 1,
  "investigations": [
    "D252"
  ],
  "status": "accepted",
  "primary": [
    "research/D252_SIZE_FIVE_TERMINAL_CAP.md",
    "evidence/validation/D252_SIZE_FIVE_CAP/SCIENTIFIC_CLOSEOUT.md"
  ],
  "disposition": [
    "research/DECISIONS.md::## D252 complete physical size-five cap",
    "research/DECISIONS.md::## D252 Director acceptance at the separate checkpoint"
  ],
  "navigation": [],
  "supersedes": [],
  "id": "K-D252-WIDENED-CAP",
  "kind": "standalone-supplier",
  "title": "Complete arbitrary-positive-odd nine-interior terminal-cap supply",
  "aliases": [
    "size-five cap",
    "891 physical types",
    "four free cap pairs",
    "dominant marked hard gate"
  ],
  "mechanism": "Exact reflected cuts and independent pumps plus the joint common shell, using 891 audited marked bases.",
  "input": "Nine positive odd actual interiors with odd number on left, even right; compatible incoming S2 with F≥11.",
  "topology": "Movable terminal widening by five, with H3 left and four whole free pairs.",
  "domain": "All independently positive odd cap interiors and lawful side counts, existential placement.",
  "ports": "Both exact inherited replacements L8,L9, unit L3 for optional final left growth.",
  "resources": "Separate raw input/weight complements, exact endpoint checked coefficients and required marks.",
  "output": "An exact independent widened cap for each physical type and all its odd lifts.",
  "exclusion": "Individual fixed placements and outgoing returns are not a covered obligation. Other cap sizes are separate.",
  "dependencies": [
    "D227",
    "D241",
    "D244",
    "K-D252-JOINT-CAP-SHELL"
  ],
  "compatibility": [
    {
      "mode": "verified",
      "target": "K-D251-ODD-H10",
      "basis": "One withheld actual pair is added to the seven residual cap names, while the independently supplied returning core remains valid."
    }
  ]
}
```

```lcl-capability
{
  "schema": 1,
  "investigations": [
    "D252"
  ],
  "status": "accepted",
  "primary": [
    "research/D252_SIZE_FIVE_TERMINAL_CAP.md",
    "evidence/validation/D252_SIZE_FIVE_CAP/SCIENTIFIC_CLOSEOUT.md"
  ],
  "disposition": [
    "research/DECISIONS.md::## D252 complete physical size-five cap",
    "research/DECISIONS.md::## D252 Director acceptance at the separate checkpoint"
  ],
  "navigation": [],
  "supersedes": [],
  "id": "K-D252-ODD-RESIDUE",
  "kind": "reconstruction",
  "title": "Exact arbitrary-odd h*=11 and residue reconstruction",
  "aliases": [
    "one withheld pair",
    "D236 reverse log",
    "h≡11 mod 4"
  ],
  "mechanism": "Reduce via D236, use D251 after withholding one pair, restore admitted logs before the size-five cap and grow the left flank.",
  "input": "Actual registered four-section original with all quotas positive odd and h≥11, h≡11 mod 4.",
  "topology": "Even left degree count at least two and odd right at least three; two actual exterior branches.",
  "domain": "Ordinary graceful original and physical reversal in the exact registered residue.",
  "ports": "Exact original names, both inherited S2 rows, reserved spine slots, actual cap pair orientations and exterior ties.",
  "resources": "D251 returning g=6 core, D236 returning packets and the widened cap's full allocations.",
  "output": "Full named original and reversal graceful certificate for arbitrary quotas and admitted multiplicity.",
  "exclusion": "Other reduced residues, general parity and prescribed unsupplied external layouts remain separate.",
  "dependencies": [
    "D236",
    "D241",
    "K-D251-ODD-H10",
    "K-D252-WIDENED-CAP"
  ],
  "compatibility": []
}
```
## D253 partial movable size-six cap supply

Pending Director review, D253 supplies arbitrary positive odd magnitudes for 1,972 of 2,002 exact normalized physical eleven-interior cap types, with independent left exterior growth after the cap. Exact wide excursions and the common shell prove the lift. All 22 hard types have symbolic witnesses. The normalized terminal partition, mathematical premises and independent evidence boundaries are retained in the [proof](D253_SIZE_SIX_TERMINAL_CAP.md) and [partial closeout](../evidence/validation/D253_SIZE_SIX_CAP/SCIENTIFIC_CLOSEOUT.md). A lawful D251 selection after withholding two actual same-side pairs proves the named h*=12 original when its remaining cap key is supplied. The admitted D236 log extends that conditional result to the same residue. The 30 missing cap types, full h*=12 and universal residue claims remain open.

```lcl-capability
{
  "schema": 1,
  "id": "K-D253-SIZE-SIX-CAP",
  "investigations": [
    "D253"
  ],
  "kind": "standalone-supplier",
  "status": "accepted",
  "title": "Partial movable size-six cap supply and exact unbounded magnitude lift",
  "aliases": [
    "eleven interiors",
    "wider pending excursions",
    "1972 physical keys"
  ],
  "mechanism": "Exact tagged row cover and symbolic state excursions, independent marked quota insertion and eleven-wide common augmentation.",
  "input": "Actual odd-left and even-right eleven-interior type whose minimum-one clamped key is in the certified partition.",
  "topology": "Four-section lobster, five actual whole cap pairs and one left single.",
  "domain": "Ordinary positive odd, exact 1972-key physical set, any compatible returning source width at least eleven.",
  "ports": "H3 left single, inherited S2 terminal-index replacements L9 and L10, base left flank L3 unit.",
  "resources": "Both exact endpoint palettes, independent required Sigma marks, common exterior-neutral shell.",
  "output": "Complete arbitrary-odd cap allocation for each admitted type, independent of core width.",
  "exclusion": "Thirty unresolved types; no complete registered physical domain or architecture exclusion.",
  "dependencies": [
    "D241",
    "D252"
  ],
  "compatibility": [],
  "primary": [
    "research/D253_SIZE_SIX_TERMINAL_CAP.md",
    "evidence/validation/D253_SIZE_SIX_CAP/SCIENTIFIC_CLOSEOUT.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D253 partial movable size-six cap supply",
    "research/DECISIONS.md::## D253 Director acceptance of partial size-six supply"
  ],
  "navigation": [
    "evidence/runs/d253-size-six-cap-001/terminal.json"
  ],
  "supersedes": []
}
```

```lcl-capability
{
  "schema": 1,
  "id": "K-D253-ADAPTIVE-BRIDGE",
  "investigations": [
    "D253"
  ],
  "kind": "reconstruction",
  "status": "conditional",
  "title": "Exact adaptive D251 bridge to movable size-six cap",
  "aliases": [
    "two withheld pairs",
    "h equals twelve",
    "restoration before terminal cap"
  ],
  "mechanism": "Withhold two lawful actual whole pairs, use the temporary h=10 geometry for D251 selection, attach the exact widened cap and grow the actual exterior.",
  "input": "Registered reduced odd h=12 original admitting an independently supplied compatible cap after actual core selection, or an admitted D236 deletion log to it.",
  "topology": "Four sections, even left count at least two, odd right count at least three, interior sum 2h minus three.",
  "domain": "Ordinary named original and literal reversal, registered h≡12 mod 4 under the cap premise.",
  "ports": "Both actual S2 anchors, both physical sides, original branch and terminal indices, movable exterior.",
  "resources": "D251 returning core, D236 restored returning packets and compatible terminal cap.",
  "output": "Complete named original graceful labeling and physical reversal.",
  "exclusion": "No universal h=12 kernel supply from incomplete cap coverage; other residues, imposed placements and arbitrary parity remain separate.",
  "dependencies": [
    "D236",
    "D241",
    "K-D251-ODD-H10",
    "K-D253-SIZE-SIX-CAP"
  ],
  "compatibility": [],
  "primary": [
    "research/D253_SIZE_SIX_TERMINAL_CAP.md::## Physical bridge",
    "evidence/validation/D253_SIZE_SIX_CAP/SCIENTIFIC_CLOSEOUT.md::## Exact partial magnitude and physical theorem"
  ],
  "disposition": [
    "research/FINDINGS.md::## D253 partial movable size-six cap supply",
    "research/DECISIONS.md::## D253 Director acceptance of partial size-six supply"
  ],
  "navigation": [],
  "supersedes": []
}
```
## D254 constructive donor closure and bounded excursion positives

Pending Director review, exact inherited-mark matching across 389 archived allocations and all 32 whole-pair masks supplies six former residual keys. A qualified bounded uniform-column excursion run supplied another 17. All 23 are verified named original/reversal witnesses and lift to independent arbitrary odd magnitudes by their exact marks and the common D253 shell. A complete scoped constructive pass over the 17 new return states added none. Combined supply is 1,995 of 2,002 physical cap keys. D253's 1,972-type INCOMPLETE disposition remains historical. [Proof](D254_ARCHIVED_DONOR_CLOSURE.md) · [Closeout](../evidence/validation/D254_ARCHIVED_DONOR/SCIENTIFIC_CLOSEOUT.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D254-DONOR-EXTENSION",
  "investigations": [
    "D254"
  ],
  "kind": "extension-supplier",
  "status": "accepted",
  "title": "Inherited-mark donor matching and verified size-six closed excursions",
  "aliases": [
    "within-side quota dominance",
    "archived donor closure",
    "1995 size-six cap keys"
  ],
  "mechanism": "Recover exact marked frontiers, fix unmarked quotas, match residual physical categories in sorted order and apply exact pumps. A verified uniform-column closed excursion can expose additional marks.",
  "input": "An independently certified size-six cap donor, a compatible mask, actual marked cuts or an exact returned block, and registered target demands.",
  "topology": "Five whole cap pairs and one actual left single on eleven cap interiors.",
  "domain": "Complete inherited-mark relation for fixed donors and masks. Twenty-three certified new physical types from the exact D253 residual, with arbitrary positive odd lifts.",
  "ports": "Two exact inherited cap replacements L9 terminal zero and L10 terminal zero, both tagged frontiers and arbitrary final left exterior.",
  "resources": "Both original tagged palettes, exact host quotas, independent returned marks and common shell.",
  "output": "Exact independent cap supplier on the combined 1995-key domain, with exact reconstruction under compatible core selection.",
  "exclusion": "Seven unresolved cap keys; bounded excursion output gives zero physical exclusions and leaves universal h*=12 open.",
  "dependencies": [
    "K-D253-SIZE-SIX-CAP",
    "K-D253-ADAPTIVE-BRIDGE"
  ],
  "compatibility": [],
  "primary": [
    "research/D254_ARCHIVED_DONOR_CLOSURE.md",
    "evidence/validation/D254_ARCHIVED_DONOR/SCIENTIFIC_CLOSEOUT.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D254 constructive donor closure and bounded excursion positives",
    "research/DECISIONS.md::## D254 Director acceptance of partial donor and bypass results"
  ],
  "navigation": [
    "evidence/validation/D254_ARCHIVED_DONOR/DIRECT_CROSSWALK.json"
  ],
  "supersedes": []
}
```

## D254 exact physical bypass families

Two new D249 anchor-relocation shells lift two free pairs in common even increments while preserving the other free pair, compulsory demands and both literal S2 anchors. This supplies the Director's homogeneous four-left/seventeen-right adverse family for arbitrary odd quota levels u≤v and arbitrary odd flanks. The cap selects an already supplied hard key at gaps at least four. Every registered reduced original with the global minimum present on both sides also has an exact bypass using lawful whole-pair withholding, suitable singles and an already supplied cap. D236 restoration then applies in these exact domains. [Proof](D254_ARCHIVED_DONOR_CLOSURE.md) · [Exact domains](../evidence/validation/D254_ARCHIVED_DONOR/SCIENTIFIC_CLOSEOUT.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D254-ADAPTIVE-BYPASS",
  "investigations": [
    "D254"
  ],
  "kind": "reconstruction",
  "status": "accepted",
  "title": "Size-six bypass with a common minimum or two homogeneous hot pairs",
  "aliases": [
    "key 220 adverse original",
    "width eight twelve shell",
    "shared physical minimum"
  ],
  "mechanism": "Preserve simultaneous side minima in cap, or use returning equal-tag and opposite-tag anchor shells to enlarge two designated whole free pairs together.",
  "input": "Registered h*=12 original with the interior minimum on both sides, or the exact homogeneous four-left/seventeen-right family with left quota weakly below the right quota.",
  "topology": "Exact named four-section geometry with compatible ten-interior core and eleven-interior cap.",
  "domain": "The two proved physical families and their admitted D236 restorations, ordinary graceful including physical reversal.",
  "ports": "Both original S2 anchor indices, all actual side pairs and singles, both flanks.",
  "resources": "D248 unit-free source, D249 return and common shells, D251 selection, a supplied D253 cap.",
  "output": "Exact physical named reconstruction despite a restricted old selector using a missing cap key.",
  "exclusion": "Bypass does not supply cap key 220 or every two-level original. Other cap architectures remain separate.",
  "dependencies": [
    "D248",
    "D249",
    "K-D251-ODD-H10",
    "K-D253-SIZE-SIX-CAP"
  ],
  "compatibility": [],
  "primary": [
    "research/D254_ARCHIVED_DONOR_CLOSURE.md::## Gap compression and the adverse physical family",
    "evidence/validation/D254_ARCHIVED_DONOR/SCIENTIFIC_CLOSEOUT.md::## Exact residual and bypass domains"
  ],
  "disposition": [
    "research/FINDINGS.md::## D254 exact physical bypass families",
    "research/DECISIONS.md::## D254 Director acceptance of partial donor and bypass results"
  ],
  "navigation": [],
  "supersedes": []
}
```
## D255 complete registered physical h*=12 and residue supply

Pending Director review, every registered arbitrary-positive-odd named h*=12 original has an independently supplied compatible returning core and exact terminal cap. D236 extends the construction to registered h≥12 with h≡12 mod4, including both flanks and literal reversal. The separate bounded shell attempt remains INCOMPLETE at 146/158 relative keys, and the explicit donor-311 splice supplies key 81 as a 147th key. Exact physical selection avoids the remaining eleven. The Director's homogeneous-side table and the generalized independently unequal nine-corner pair are included in precise scopes. [Adaptive proof](D255_ADAPTIVE_CLOSURE.md) · [Selective proof](D255_SIDE_SELECTIVE_SUPPLY.md) · [Closeout](../evidence/validation/D255_SIDE_SELECTIVE/CLOSEOUT.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D255-ODD-RESIDUE-12",
  "investigations": [
    "D255"
  ],
  "kind": "reconstruction",
  "status": "accepted",
  "title": "Complete registered arbitrary-odd h*=12 and residue construction",
  "aliases": [
    "side-selective terminal cap",
    "adaptive singleton reassignment",
    "relative key81",
    "complete residue twelve"
  ],
  "mechanism": "Independent movable D251 core, exact coefficient and marked relative cap growth, literal key81 cut and a physical singleton or same-side pair bypass for the remaining standalone keys.",
  "input": "Any registered named four-section original with h≥12 congruent to twelve mod four, and positive odd quotas.",
  "topology": "Even left interior count at least two, odd right count at least three, their sum 2h−3; two actual exterior branches.",
  "domain": "Complete ordinary graceful named original and reversal throughout the registered residue, pending Director review.",
  "ports": "Two exact incoming S2 terminal indices, actual side names, ordinary carried rows, movable flanks and final exterior exchange.",
  "resources": "D236 reverse packet log, actual D251/D248/D249/D250 returning cores, D253/D254 cap suppliers plus D255 side-selective relative coverage and literal splice.",
  "output": "Independently constructed exact graceful original and literal section reversal on the registered residue.",
  "exclusion": "The eleven standalone relative keys remain unresolved and are physically bypassed. Other residues, arbitrary parity and new spine roles remain separate.",
  "dependencies": [
    "D236",
    "D241",
    "K-D251-ODD-H10",
    "K-D253-ADAPTIVE-BRIDGE",
    "K-D254-DONOR-EXTENSION"
  ],
  "compatibility": [],
  "primary": [
    "research/D255_ADAPTIVE_CLOSURE.md",
    "research/D255_SIDE_SELECTIVE_SUPPLY.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D255 complete registered physical h*=12 and residue supply",
    "research/DECISIONS.md::## D255 Director acceptance of complete h*=12 physical supply"
  ],
  "navigation": [
    "evidence/validation/D255_SIDE_SELECTIVE/CLOSEOUT.md"
  ],
  "supersedes": []
}
```

```lcl-capability
{
  "schema": 1,
  "id": "K-D255-SELECTIVE-RELATIVE-CAP",
  "investigations": [
    "D255"
  ],
  "kind": "extension-supplier",
  "status": "accepted",
  "title": "Exact selective outer growth and relative cap suppliers",
  "aliases": [
    "two-layer joint shell",
    "same support plus four six",
    "high-side relative normalization",
    "key 81 literal return"
  ],
  "mechanism": "Translate the exact retained packet and duplicate a projected permutation or insert a joint two-layer shell on exactly the matched support. Key81 instead visits the missing mark in a literal four-column excursion.",
  "input": "A compatible returning source, actual relative donor marks and an exact shell or the explicit key81 donor.",
  "topology": "D253 five-pair eleven-interior cap, both named inherited anchors and its left exterior.",
  "domain": "147 of 158 normalized elevated-side physical keys and their independent positive-odd magnitudes.",
  "ports": "Same numerical side assignment, both tagged inventories, all retained marks and both actual anchor rows.",
  "resources": "Bound exact old donor, marks for every required excess, +2 or compatible +4 and +6 shells, or fixed key81 excursion.",
  "output": "Exact cap allocation with independently raised high-side quotas and unchanged low side until common growth.",
  "exclusion": "No cross-mask inference, eleven remaining standalone relative keys. The historical shell result stays INCOMPLETE at 146/158.",
  "dependencies": [
    "K-D253-SIZE-SIX-CAP",
    "K-D254-DONOR-EXTENSION"
  ],
  "compatibility": [],
  "primary": [
    "research/D255_SIDE_SELECTIVE_SUPPLY.md::## Selective terminal outer transport",
    "research/D255_ADAPTIVE_CLOSURE.md::## Key 81 at exact support 1150-26"
  ],
  "disposition": [
    "research/FINDINGS.md::## D255 complete registered physical h*=12 and residue supply",
    "research/DECISIONS.md::## D255 Director acceptance of complete h*=12 physical supply"
  ],
  "navigation": [],
  "supersedes": []
}
```

```lcl-capability
{
  "schema": 1,
  "id": "K-D255-NINE-CORNER-PAIR",
  "investigations": [
    "D255"
  ],
  "kind": "extension-supplier",
  "status": "accepted",
  "title": "Generalized nine-corner exact independently elevated pair",
  "aliases": [
    "unequal pair",
    "D250 A",
    "guarded D248 adjacent reservoir"
  ],
  "mechanism": "Exact nine-corner replacement with one independent identity/crossed choice at each paired new slot.",
  "input": "Actual unit-free D250 A source with the nine fixed old rows and exact S2 anchor indices. Guard supplies it for canonical right compulsory demands all at least u+4.",
  "topology": "Movable ten-interior returning core and a single independently raised whole free pair at L3/H3.",
  "domain": "Independently odd target P,Q≥3 at L3 and H3 under the exact source premise, composed with common-free shift for the physical application.",
  "ports": "Actual L4 and L3 zero-terminal anchors, compulsory roles and independent right exterior.",
  "resources": "Four exact released tagged palettes and nine old terminal identities.",
  "output": "An anchored returning core with exact independent elevated pair and all other quotas retained.",
  "exclusion": "D248 arbitrary returning supply alone does not imply the nine-corner incidence premise.",
  "dependencies": [
    "D248",
    "D250"
  ],
  "compatibility": [],
  "primary": [
    "research/D255_SIDE_SELECTIVE_SUPPLY.md::## Generalized nine-corner elevated pair"
  ],
  "disposition": [
    "research/FINDINGS.md::## D255 complete registered physical h*=12 and residue supply",
    "research/DECISIONS.md::## D255 Director acceptance of complete h*=12 physical supply"
  ],
  "navigation": [
    "evidence/validation/D255_SIDE_SELECTIVE/UNEQUAL_CHECKS.json"
  ],
  "supersedes": []
}
```

## D256 independent size-seven cap, exceptional-left ray and sparse hard supply

**Pending Director review.** The exact size-seven terminal consumer returns the two actual inherited terminal identities at L10/L11 and preserves the D251/D236 named interface. Independent G=13 common and G=12 selective shells preserve marked cuts, the unit L3 exterior and both inherited replacements. The H3 ray supplies every odd quota with all other interiors unit, including exact lower unmarked seeds. The marked H4 operand supplies one arbitrary elevated right interior. These supply all 13 one-exception-five hard physical types after relative and common magnitude lift. Independently, every registered h*=13 original with common odd interior quota outside at most two left and three right exceptions is supplied, with both arbitrary positive odd flanks. This includes the forced exceptional-left family and independently arbitrary two left quotas at ℓ=2 with uniform right interiors. D236 reverse restoration extends those exact domains to registered larger h≡13 mod 4 whose reductions land in them. [Proof](D256_SIZE_SEVEN_CAP.md) · [Closeout](../evidence/validation/D256_SIZE_SEVEN_CAP/CLOSEOUT.md).

```lcl-capability
{
  "schema": 1,
  "id": "K-D256-SIZE-SEVEN-EXCEPTION",
  "investigations": ["D256"],
  "kind": "extension-supplier",
  "status": "accepted",
  "title": "Size-seven cap exceptional-left ray and sparse supply",
  "aliases": ["size-seven terminal", "H3 downstep", "H4 mark", "joint common shell", "selective pair shell"],
  "mechanism": "Reflection-tagged terminal vacancies, exact two-row growth and its literal H3 inverse, plus joint and projected outer strips.",
  "input": "Independent named D251 returning g=6 S2 core, possibly after admitted D236 restoration. Widen cap by three physically withheld pairs.",
  "topology": "Registered four-section positive-odd lobsters, h*=13, six cap pairs and H3 left singleton.",
  "domain": "All 13 sparse hard cap types and common interior quota outside up to two left and three right exceptions, with arbitrary flanks.",
  "ports": "Incoming S2 designated terminal indices move to L10/L11, no outgoing anchor contract.",
  "resources": "Two actual tagged palettes, signed host equations, exact projected shell rows and preserved terminal names.",
  "output": "Compatible named original and reversal in the stated domains and their admitted D236 restoration families.",
  "exclusion": "Universal size-seven cap and h*=13 physical supply open. The 13 dense independent growth hard types are not established.",
  "dependencies": ["D236", "D241", "D248", "D249", "D251", "D253"],
  "compatibility": [],
  "primary": ["research/D256_SIZE_SEVEN_CAP.md::## Exceptional-left arbitrary odd ray and right-type supply"],
  "disposition": ["research/FINDINGS.md::## D256 independent size-seven cap, exceptional-left ray and sparse hard supply", "research/DECISIONS.md::## D256 Director acceptance"],
  "navigation": ["evidence/validation/D256_SIZE_SEVEN_CAP/CLOSEOUT.md"],
  "supersedes": []
}
```

## D257 independent relative size-seven growth and selective shells

**Pending Director review.** Exact returned frontier walks supply Menu A on up to eight independently growable elevated paired hosts and Menu B under independently growable per-side thresholds. A separate spur admits higher H3 when its L1 payment fits the seed support. The relative and common shells restore exact actual odd quotas while preserving both named inherited replacements. Projected G=2…8 shells independently give each required unmarked adjacent system, and a literal downstep gives a single triple. Retained D255 projected G=6 on three complete pairs transfers to the size-seven alphabet. [Proof](D257_RELATIVE_CAP_GROWTH.md) · [Fixed certificates](../evidence/validation/D257_RELATIVE_CAP/FIXED_CERTIFICATES.json).

```lcl-capability
{
  "schema": 1,
  "id": "K-D257-RELATIVE-SIZE-SEVEN",
  "investigations": ["D257"],
  "kind": "extension-supplier",
  "status": "accepted",
  "title": "Relative size-seven cap menus and exact selective shells",
  "aliases": ["size-seven terminal", "threshold dominance", "unmarked adjacent shells", "paired minimum", "frontier excursion"],
  "mechanism": "Uniform frontier returns with nested excursions and literal projected two-block permutations.",
  "input": "D256 size-seven terminal resources at lawful S2 interface. Per-side actual relative quota matching.",
  "topology": "Six movable interior pairs and one left H3 singleton in the four-section size-seven cap.",
  "domain": "Independent sparse and threshold demand menus, and exact two-level support increments at displayed projected masks.",
  "ports": "Both designated incoming L10/L11 replacements and arbitrary H3 under stated seed or spur premises.",
  "resources": "Two independent tagged alphabets, actual marks and exact host multiplicities.",
  "output": "A filled cap with exact independently requested demands under the chosen menu and preserved names.",
  "exclusion": "No all-mask claim. Supra-baseline H3 in Menu A needs at least two elevated hosts; literal one-triple seed retains its lower-H3 premise.",
  "dependencies": ["D252", "D255", "K-D256-SIZE-SEVEN-EXCEPTION"],
  "compatibility": [],
  "primary": ["research/D257_RELATIVE_CAP_GROWTH.md::## Menus A and B with independently growable demands", "research/D257_RELATIVE_CAP_GROWTH.md::## Literal selective shells without marks"],
  "disposition": ["research/FINDINGS.md::## D257 independent relative size-seven growth and selective shells", "research/DECISIONS.md::## D257 Director acceptance"],
  "navigation": ["evidence/validation/D257_RELATIVE_CAP/FIXED_CERTIFICATES.json"],
  "supersedes": []
}
```

## D257 adaptive physical supply for two-level, sparse and spaced families

**Pending Director review.** Under the D256 named geometry at h*=13, every physical split in a common adjacent-odd interior alphabet is supplied with arbitrary positive odd flanks. At ℓ=2,j=21 both left demands may be independently arbitrary, with right demands at any two odd levels, or common minimum outside at most eight independent elevations by at least four, or pairwise gaps at least four. Real side capacities and exact interfaces govern all selections. An admitted D236 reduction into these domains has exact reverse restoration before the cap, exterior exchange and literal reversal. [Proof](D257_RELATIVE_CAP_GROWTH.md) · [Handoff](../handoffs/CODEX-20261129-d257-relative-cap.md).

```lcl-capability
{
  "schema": 1,
  "id": "K-D257-ADAPTIVE-H13-SUBDOMAINS",
  "investigations": ["D257"],
  "kind": "standalone-supplier",
  "status": "accepted",
  "title": "Adaptive adjacent-odd h13 and two-left-name physical families",
  "aliases": ["all-splits adjacent alphabet", "two left names", "spaced right quotas", "adaptive complete pair assignment"],
  "mechanism": "Physical quota-level and side capacity matching with independent returning core and terminal cap selection.",
  "input": "Registered named positive-odd geometry and actual quota multiset in one of the proved families.",
  "topology": "All physical h*=13 splits in one adjacent alphabet, and selected ell=2,j=21 right quota families.",
  "domain": "Arbitrary odd flanks, exact named adjacent, two-level, sparse or spaced conditions as specified by physical split.",
  "ports": "D250 or D251 core with exact S2 anchors, D256 seven-cap, and admitted D236 log where present.",
  "resources": "Real same-side pairs and reserved singles, independent returning allocations and exact both cap palettes.",
  "output": "Ordinary graceful named original and reversal, and admitted restored originals with reductions in these domains.",
  "exclusion": "Universal arbitrary odd h*=13 and general wider-gap mixed splits remain open.",
  "dependencies": ["D236", "D241", "D248", "D249", "D250", "D251", "K-D257-RELATIVE-SIZE-SEVEN"],
  "compatibility": [],
  "primary": ["research/D257_RELATIVE_CAP_GROWTH.md::## Two left names and 21 rights", "research/D257_RELATIVE_CAP_GROWTH.md::## All splits in one adjacent-odd alphabet"],
  "disposition": ["research/FINDINGS.md::## D257 adaptive physical supply for two-level, sparse and spaced families", "research/DECISIONS.md::## D257 Director acceptance"],
  "navigation": ["handoffs/CODEX-20261129-d257-relative-cap.md"],
  "supersedes": []
}
```

## D258 independent calibrated and closed raised-pair core

**Pending Director review.** With unit right singles, the q=L2=5 or 7 calibrated D250 skew yields independently arbitrary odd L3=P≥3, H3=Q≥3 and actual odd right exterior. Two moved nonfocus tagged rows expose disjoint four-resource components. Diagonal q=P=Q=5 or 7 is supplied by exact small rays F=23 or 29 at t=1. On the D247 closed-prefix q≥11 domain and the exact q=9 midpoint, a closed band gives independent P≥7,Q≥1, and any P when Q=1, with both named S2 anchors. This supplies the normalized diagonal for all odd R≥5. The D243 width-ten common interior rise needs no incoming cut for the exact palette and anchor conclusion. [Proof](D258_RAISED_PAIR_TWO_LEVEL.md) · [Fixed evidence](../evidence/validation/D258_RAISED_PAIR/FIXED_CERTIFICATES.json).

```lcl-capability
{
  "schema":1,
  "id":"K-D258-INDEPENDENT-RAISED-PAIR",
  "investigations":["D258"],
  "kind":"extension-supplier",
  "status":"accepted",
  "title":"Independent raised L3/H3 pair with both returning anchors",
  "aliases":["calibrated L5 H5 skew patch","closed reflected raised pair","diagonal R5 R7 R9"],
  "mechanism":"Exact two-slot components in released skew palettes or an independently closed reflected band before D247's midpoint.",
  "input":"D250 calibrated q5/q7 source or D247 closed-prefix source with unit right singles.",
  "topology":"Returning g=6 core at its actual L2, L3, H3 and right exterior roles.",
  "domain":"Independent odd P,Q≥3 at q5/7; independent P≥7,Q≥1 at odd q≥9, or all positive odd P when Q=1; actual odd exterior.",
  "ports":"Actual terminal-zero S2 L4 and L3 anchors and raw skew exterior growth for the calibrated variants.",
  "resources":"Complete raw input and weight permutations; two skew relocated rows or a two-lane closed band.",
  "output":"Returning named core with the supplied independent quotas, including every diagonal R≥5.",
  "exclusion":"No general heterogeneous returning-core claim.",
  "dependencies":["D243","D247","D250","D255"],
  "compatibility":[],
  "primary":["research/D258_RAISED_PAIR_TWO_LEVEL.md::## Independent closed raised-pair blocks","research/D258_RAISED_PAIR_TWO_LEVEL.md::## Calibrated small raised-pair rays"],
  "disposition":["research/FINDINGS.md::## D258 independent calibrated and closed raised-pair core","research/DECISIONS.md::## D258 Director acceptance"],
  "navigation":["evidence/validation/D258_RAISED_PAIR/FIXED_CERTIFICATES.json"],
  "supersedes":[]
}
```

## D258 complete registered two-level h*=13 physical supply

**Pending Director review.** Every registered original with the interiors in any two positive odd levels and independently arbitrary odd flanks has a compatible construction at h*=13. At positive gap at least four the exact arithmetic crosswalk supplies 1,174+42+5+6+3=1,230 physical count patterns, with canonical actual roles; D243/D257 cover equality and adjacency. The final three patterns use the independent D258 diagonal source. Exact admitted D236 restoration before the terminal cap supplies the larger registered h≡13 mod 4 two-level originals, with actual named terminal carries and literal reversal. D243 already supplies ordinary gracefulness in the adjacent domain. [Proof](D258_RAISED_PAIR_TWO_LEVEL.md) · [Named count crosswalk](../evidence/validation/D258_RAISED_PAIR/CROSSWALK.json).

```lcl-capability
{
  "schema":1,
  "id":"K-D258-ALL-TWO-LEVEL-H13",
  "investigations":["D258"],
  "kind":"standalone-supplier",
  "status":"accepted",
  "title":"All two-level registered physical profiles in the h*=13 residue",
  "aliases":["two odd levels","all physical splits","1,230 count crosswalk","arbitrary flanks"],
  "mechanism":"Side-respecting actual quota/count selection with independent cap and returning-core suppliers.",
  "input":"Registered arbitrary positive odd flanks and one or two positive odd levels on all 23 kernel interiors.",
  "topology":"Four-section h*=13 geometry and accepted D236 restoration to h≡13 mod 4.",
  "domain":"All registered splits at any two levels, with no magnitude gap bound.",
  "ports":"Two actual S2 designations restored before the terminal size-seven cap, exact L10/L11 index carries.",
  "resources":"Six actual cap pairs, three actual core pairs, exact quotas, named singletons and two complete palettes.",
  "output":"Ordinary graceful literal original and reversal, with independent lift and admitted restoration.",
  "exclusion":"No all-heterogeneous h*=13 or dense standalone cap-family claim. Adjacent ordinary existence overlaps D243.",
  "dependencies":["D236","D241","D243","D248","D249","D254","D255","K-D257-RELATIVE-SIZE-SEVEN","K-D258-INDEPENDENT-RAISED-PAIR"],
  "compatibility":[],
  "primary":["research/D258_RAISED_PAIR_TWO_LEVEL.md::## Complete physical count crosswalk","research/D258_RAISED_PAIR_TWO_LEVEL.md::## Three remaining physical profiles and exact restoration"],
  "disposition":["research/FINDINGS.md::## D258 complete registered two-level h*=13 physical supply","research/DECISIONS.md::## D258 Director acceptance"],
  "navigation":["handoffs/CODEX-20261129-d258-raised-pair.md"],
  "supersedes":[]
}
```

## D259 exact smaller returning skew and independent reservoir menu

**Director disposition — ACCEPTED**, within the exact mathematical and fixed-verification scope of D259. The pending text below is the original submission. [Separate acceptance](../evidence/validation/D260_H2_BANK/D259_ACCEPTANCE.md).

**Pending Director review.** The g=5 unit source and both A/B discriminators have exact returning skew rays, preserving actual L4 exterior index zero and the L3 maximum. The guarded H4 gap gives independent low gains; literal balanced rotation blocks reduce its needed reserve. B admits unequal H2=3,H3=5 before any common rise. Every seed supports arbitrary positive odd exterior growth. [Proof](D259_SMALL_RETURN_BYPASS.md) · [Fixed evidence](../evidence/validation/D259_SMALL_RETURN/FIXED_CERTIFICATES.json).

```lcl-capability
{
  "schema":1,"id":"K-D259-SMALL-RETURN-SKEW","investigations":["D259"],
  "kind":"standalone-supplier","status":"accepted",
  "title":"g5 returning skew seeds and H4 reservoir",
  "aliases":["independent right exterior","balanced hole permutation","unequal free high partners","A B literal cuts"],
  "mechanism":"Exact skew-lane cores, disjoint reflection exchanges and balanced index rotations.",
  "input":"Positive odd desired roles in the explicit unit/A/B seed and guard menu.",
  "topology":"g=5 small returning core with L4 itself the right exterior and lower defining anchor.",
  "domain":"Equal normalized high partners one or the stated 3,5 branch; low gains under the exact reserve or packed guard.",
  "ports":"L4(2,1,index zero), L3(max,max,index zero), arbitrary actual right exterior.",
  "resources":"Both complete raw alphabets and exact shared/skew-cut inequalities.",
  "output":"Independently supplied named S2 core under the exact demand conditions.",
  "exclusion":"No universal g5 numerical supply or pure free-host gap augmentation.",
  "dependencies":["D241","D247","D248"],"compatibility":[],
  "primary":["research/D259_SMALL_RETURN_BYPASS.md::## Skew seed, exchanges and independent exterior","research/D259_SMALL_RETURN_BYPASS.md::## Balanced blocks and exact small alternatives"],
  "disposition":["research/FINDINGS.md::## D259 exact smaller returning skew and independent reservoir menu","research/DECISIONS.md::## D259 Director acceptance"],
  "navigation":["evidence/validation/D259_SMALL_RETURN/FIXED_CERTIFICATES.json"],"supersedes":[]
}
```

## D259 g=5 exterior-neutral common rise

**Director disposition — ACCEPTED** in the same exact scope. The pending text below is the original submission. [Separate acceptance](../evidence/validation/D260_H2_BANK/D259_ACCEPTANCE.md).

**Pending Director review.** An exact G=8 relocation shell adds two at each of eight actual g=5 interior hosts, preserves the right exterior at L4 and both defining terminal indices, and carries an existing skew and shared sum under the stated bounds. Thus the actual core baseline is independent of the first returning packet's magnitude floor. [Proof](D259_SMALL_RETURN_BYPASS.md#independent-common-baseline-already-at-g5).

```lcl-capability
{
  "schema":1,"id":"K-D259-G5-NEUTRAL-RELOCATION","investigations":["D259"],
  "kind":"extension-supplier","status":"accepted",
  "title":"g5 exterior-neutral G8 exact anchor relocation",
  "aliases":["common interior +2 shell","independent packet and core floors","skew-preserving relocation"],
  "mechanism":"Sixteen literal shell rows consume exact vacant endpoints after both old zero-index anchors relocate.",
  "input":"An exact g=5 S2 core at F≥9; existing cut optional for the palette theorem.",
  "topology":"Eight interior roles of the g=5 core and inherited L4 right exterior.",
  "domain":"Any number of common two-row interior rises with actual right exterior fixed.",
  "ports":"Two defining anchors stay at their actual parents and index zero; skew persists with the exact threshold bounds.",
  "resources":"Disjoint raw lower/upper vacancy sets and complete host equations.",
  "output":"Same named returning core with independently raised common baseline and no exterior change.",
  "exclusion":"Can shift a supplied demand menu but does not supply every heterogeneous core.",
  "dependencies":["D227","D249","K-D259-SMALL-RETURN-SKEW"],"compatibility":[],
  "primary":["research/D259_SMALL_RETURN_BYPASS.md::## Independent common baseline already at g=5"],
  "disposition":["research/FINDINGS.md::## D259 g=5 exterior-neutral common rise","research/DECISIONS.md::## D259 Director acceptance"],"navigation":[],"supersedes":[]
}
```

## D259 conditional h=13→9 smaller-core physical bypass

**Director disposition — ACCEPTED**, with all selector and packet conditions retained. The pending text below is the original submission. [Separate acceptance](../evidence/validation/D260_H2_BANK/D259_ACCEPTANCE.md).

**Pending Director review.** Select eight actual core interiors in the g=5 menu, four admissible independently supplied packet pairs and seven compatible D244 cap names. The first width-four return works at F=9 and carries exactly the exterior's inherited index zero at L8. Either postpone common interior growth to g=9 or use the new early G8 lift and an independently lower or higher packet floor. Both supply stated new multi-level families outside the compared prior domains. D241 literal naming and reversal and admitted larger D236 restorations apply. The generalized deletion rule gives no universal g=5 supplier. [Proof](D259_SMALL_RETURN_BYPASS.md) · [Handoff](../handoffs/CODEX-20261129-d259-small-return.md).

```lcl-capability
{
  "schema":1,"id":"K-D259-PHYSICAL-SMALL-RETURN","investigations":["D259"],
  "kind":"conditional-consumer","status":"accepted",
  "title":"h13 smaller-core bypass through a named width-four return",
  "aliases":["h=13 to 9 reducer","independent lower packet floor","exterior L4 L8 carry","D244 terminal reuse"],
  "mechanism":"Actual physical partition into supplied smaller core, exact width-four return and arbitrary D244 cap.",
  "input":"Legal named eight/eight/seven interior partition and independent core and packet witnesses; actual odd flanks.",
  "topology":"Registered four-section h*=13 original and its admitted larger D236 log.",
  "domain":"Early neutral or postponed common-rise sufficient domains, with actual same-side whole pairs.",
  "ports":"Exact outgoing S2 return followed by D244 cap; old exterior zero index remains at its inherited parent.",
  "resources":"Both reflected tagged complements, independent quotas and exact name/terminal assignments.",
  "output":"Literal original and reversal with all graceful labels/differences and named restoration.",
  "exclusion":"General heterogeneous h*=13 and thirteen dense standalone cap duties remain unresolved.",
  "dependencies":["D230","D236","D241","D243","D244","K-D259-SMALL-RETURN-SKEW","K-D259-G5-NEUTRAL-RELOCATION"],"compatibility":[],
  "primary":["research/D259_SMALL_RETURN_BYPASS.md::## A genuine width-four return from F=9","research/D259_SMALL_RETURN_BYPASS.md::## Exact physical selection and new sufficient domain"],
  "disposition":["research/FINDINGS.md::## D259 conditional h=13→9 smaller-core physical bypass","research/DECISIONS.md::## D259 Director acceptance"],
  "navigation":["handoffs/CODEX-20261129-d259-small-return.md"],"supersedes":[]
}
```

## D260 independent g=5 H2 bank

**Director disposition — ACCEPTED** within the proved D260 scope. The original pending text is retained below. [Separate acceptance](../evidence/validation/D261_EXCEPTIONAL_BASIS/D260_ACCEPTANCE.md).

**Pending Director review.** Exact S2 supply with H2≥15, L3≥11 and every other active quota independently positive odd follows from a closed prefix and midpoint, independent H3/H4 blocks and an H2 skew reservoir. The high-hole variant supplies arbitrary H3/H4 with L3≥3 and H2≥H4+4+2(c+p) under its exact support guard. Both defining indices and the arbitrary odd exterior persist. Two small unit-free rays give separate literal positives. [Proof](D260_INDEPENDENT_H2_BANK.md) · [Fixed certificates](../evidence/validation/D260_H2_BANK/FIXED_CERTIFICATES.json).

```lcl-capability
{
  "schema":1,"id":"K-D260-INDEPENDENT-H2-BANK","investigations":["D260"],
  "kind":"standalone-supplier","status":"accepted",
  "title":"Independent g5 H2 bank and high-hole skew supplier",
  "aliases":["H2 reservoir","closed prefix","high-hole moves","independent H3 H4","arbitrary right exterior"],
  "mechanism":"Closed reflected prefix and exact midpoint, offset block insertion, disjoint H2 reflection exchanges or decreasing high holes.",
  "input":"Actual odd role demands with H2/L3 absolute or actual support-dependent guard.",
  "topology":"g=5, free offsets 2 and 3, right exterior L4.",
  "domain":"H2 at least 15 and L3 at least 11, or L3 at least 3 with H2 at least H4+4+2(c+p) in the high-hole menu.",
  "ports":"Designated L4(2,1) and L3 maximum, exact skew W=I−1, independent right exterior.",
  "resources":"Both complete raw palettes, physical indices and disjoint matching reserve.",
  "output":"Independent named S2 returning core for each guarded demand vector.",
  "exclusion":"No universal bounded-free core supplier and no physical negatives.",
  "dependencies":["K-D259-SMALL-RETURN-SKEW","K-D259-PHYSICAL-SMALL-RETURN"],"compatibility":[],
  "primary":["research/D260_INDEPENDENT_H2_BANK.md::## Closed high growth and the H2 reservoir","research/D260_INDEPENDENT_H2_BANK.md::## Complementary high-hole supplier"],
  "disposition":["research/FINDINGS.md::## D260 independent g=5 H2 bank","research/DECISIONS.md::## D260 Director acceptance"],
  "navigation":["evidence/validation/D260_H2_BANK/FIXED_CERTIFICATES.json"],"supersedes":[]
}
```

## D260 guarded physical h*=13 supply

**Director disposition — ACCEPTED** within the proved D260 scope. The original pending text is retained below. [Separate acceptance](../evidence/validation/D261_EXCEPTIONAL_BASIS/D260_ACCEPTANCE.md).

**Pending Director review.** A lawful pair slot for an actual quota≥15 nominee and another for a distinct quota≥11 nominee suffice. In particular U≥2 and every all-distinct list are supplied. Select the D236 packet before compulsory singles, then consume the seven-name D244 cap. The exact exterior transport, admitted further D236 restoration and literal named reversal follow. [Proof](D260_INDEPENDENT_H2_BANK.md) · [Handoff](../handoffs/CODEX-20261129-d260-h2-bank.md).

```lcl-capability
{
  "schema":1,"id":"K-D260-GUARDED-H13-PHYSICAL","investigations":["D260"],
  "kind":"standalone-supplier","status":"accepted",
  "title":"Adaptive h13 large nominees with independent returning packet",
  "aliases":["large same-side nominees","15/11 quota threshold","all distinct interiors","h13 smaller-core reduction"],
  "mechanism":"Reserve two feasible bank pairs, use the remaining seven slots to select one exact D236 packet, then choose singles and a D244 cap.",
  "input":"Registered actual odd h*=13 list with two lawful distinct nominees of quota at least 15 and 11, and arbitrary odd flanks.",
  "topology":"Two smaller core pairs and four packet pairs, with a seven-interior terminal cap.",
  "domain":"U at least two is sufficient; wider domains follow from the exact smaller-core guards. Applies after admitted D236 reduction.",
  "ports":"Exact S2 and actual designated exterior and replacement indices.",
  "resources":"Same-side capacities, adjacent nonbinary packet or homogeneous binary pump, and separate cap palettes.",
  "output":"Graceful named original and literal reversal in the supplied register.",
  "exclusion":"Universal heterogeneous h*=13 supply and dense standalone cap duties remain open.",
  "dependencies":["D236","D241","D244","K-D259-PHYSICAL-SMALL-RETURN","K-D260-INDEPENDENT-H2-BANK"],"compatibility":[],
  "primary":["research/D260_INDEPENDENT_H2_BANK.md::## Exact adaptive selection and bounded-free reduction","research/D260_INDEPENDENT_H2_BANK.md::## Reconstruction, overlap and termination"],
  "disposition":["research/FINDINGS.md::## D260 guarded physical h*=13 supply","research/DECISIONS.md::## D260 Director acceptance"],
  "navigation":["handoffs/CODEX-20261129-d260-h2-bank.md"],"supersedes":[]
}
```

## D261 complementary H4 guarded supply

**Director disposition — ACCEPTED** in the exact scope, with the successive lower-coordinate correction recorded separately. The original pending text is retained below. [Acceptance and erratum](../evidence/validation/D262_COMMON_SEVEN/D261_ACCEPTANCE.md).

**Pending Director review.** Exact H4 hole chains and the shared skew supply H2,H3≥3 independently, then all low demands and right exterior under H4≥H2+10 or its exact support guard. D259's unit-high alternative applies when both partners are unit. [Proof](D261_EXCEPTIONAL_COORDINATE_BASIS.md) · [Fixed evidence](../evidence/validation/D261_EXCEPTIONAL_BASIS/repair-001/FIXED_CERTIFICATES.json).

```lcl-capability
{
  "schema":1,"id":"K-D261-H4-COMPLEMENT","investigations":["D261"],
  "kind":"standalone-supplier","status":"accepted",
  "title":"Complementary g5 H4 hole and shared-skew bank",
  "aliases":["high hole steps","independent high partners","H4 reservoir","right exterior"],
  "mechanism":"Reroute default H4 neighbors in two exact reflected lanes and use guarded disjoint low swaps.",
  "input":"Independent odd H2,H3 at least three and enough H4 reserve; arbitrary odd active lows.",
  "topology":"g=5 returning core with complete pairs at offsets 2,3 and L4 right exterior.",
  "domain":"H4 at least H2+10 suffices, with sharper support-dependent guard and retained both-unit alternative.",
  "ports":"Exact designated S2 identities and a shared skew for arbitrary exterior.",
  "resources":"Exact tagged permutations, rows with named indices, reserve and threshold signs.",
  "output":"Independent exact returning allocation in the guarded magnitudes.",
  "exclusion":"No claim of positivity at every bounded or arbitrary g5 vector.",
  "dependencies":["K-D259-SMALL-RETURN-SKEW","K-D260-INDEPENDENT-H2-BANK"],"compatibility":[],
  "primary":["research/D261_EXCEPTIONAL_COORDINATE_BASIS.md::## Complementary H4 bank"],
  "disposition":["research/FINDINGS.md::## D261 complementary H4 guarded supply","research/DECISIONS.md::## D261 Director acceptance and H4 erratum"],
  "navigation":[],"supersedes":[]
}
```

## D261 exact exceptional-coordinate finite reduction

**Director disposition — ACCEPTED** as a finite reduction at its exact thresholds. General representative positivity remains open. The original pending text is retained below. [Acceptance](../evidence/validation/D262_COMMON_SEVEN/D261_ACCEPTANCE.md).

**Pending Director review.** Joint L1/L4 growth and exact one-dominant transport reduce the registered physical remainder to a finite sufficient representative menu of width at most 1,135. The elementary threshold is N0=CK+3 for K exceptional rows and C=6 or 3 according to the dominant shift. The condition is feasible tail pattern transport, preserving exceptional identities and constructing new dominant indices. Separate core supply remains required. [Proof](D261_EXCEPTIONAL_COORDINATE_BASIS.md) · [Handoff](../handoffs/CODEX-20261129-d261-exceptional-basis.md).

```lcl-capability
{
  "schema":1,"id":"K-D261-EXCEPTIONAL-FINITE-BASIS","investigations":["D261"],
  "kind":"reduction","status":"accepted",
  "title":"Finite g5 basis via joint low growth and signed exceptional components",
  "aliases":["dominant L1 L4","finite magnitude reduction","eventual constancy","joint augmentation","boundary anchored paths","free fixed cycles"],
  "mechanism":"Joint +2/+4 anchored shell, exact exceptional path and cycle encoding, affine anchored coordinates and central magnitude packing.",
  "input":"Actual registered odd h*=13 selection or a supplied exact g5 one-dominant S2 pattern in its justified width regime.",
  "topology":"g=5 smaller core, actual first return, later admissible D236 restoration and seven-name D244 cap.",
  "domain":"Exact C-specific tail threshold and physical finite menu width at most 1135. No order cap on the mathematical original.",
  "ports":"Prescribed actual anchor indices, independent cap and flanks, exact literal reversal.",
  "resources":"Actual same-side capacities, both complete alphabets and exact boundary, integrality and distinctness conditions.",
  "output":"Finite sufficient numerical obligation and constructive lift of every supplied representative.",
  "exclusion":"No enumeration or universal positivity; isolated small patterns can fail to stabilize.",
  "dependencies":["D236","D241","D244","K-D259-PHYSICAL-SMALL-RETURN","K-D260-GUARDED-H13-PHYSICAL","K-D261-H4-COMPLEMENT"],"compatibility":[],
  "primary":["research/D261_EXCEPTIONAL_COORDINATE_BASIS.md::## Exact exceptional patterns","research/D261_EXCEPTIONAL_COORDINATE_BASIS.md::## Stabilization and explicit bound","research/D261_EXCEPTIONAL_COORDINATE_BASIS.md::## Finite sufficient menu and actual reconstruction"],
  "disposition":["research/FINDINGS.md::## D261 exact exceptional-coordinate finite reduction","research/DECISIONS.md::## D261 Director acceptance and H4 erratum"],
  "navigation":["handoffs/CODEX-20261129-d261-exceptional-basis.md"],"supersedes":[]
}
```

## D262 explicit exceptional rays

**Director disposition — ACCEPTED** in the exact D262 scope. Earlier pending text is retained below. [Separate acceptance](../evidence/validation/D263_BALANCED_PAIR/D262_ACCEPTANCE.md).

**Pending Director review.** The Director's raw L1-default rays supply every odd q≥9 at exterior t=1, and q=7 or any odd q≥13 at t=3, with seven interior units. An independent alternate t=3 ray supplies every odd q≥11. All inequalities and designated anchors are exact. [Proof](D262_COMMON_SEVEN_CORE.md).

```lcl-capability
{
  "schema":1,"id":"K-D262-EXCEPTIONAL-RAYS","investigations":["D262"],
  "kind":"standalone-supplier","status":"accepted",
  "title":"g5 dominant L1 exceptional-row rays at exterior one and three",
  "aliases":["default shift two","odd q ray","alternate exterior-three ray","boundary paths"],
  "mechanism":"Explicit exceptional rows and exact complementary output set, with all other rows at L1.",
  "input":"Seven unit interiors, specified low quota q and exterior t in the ray domains.",
  "topology":"g=5 returning core with L4 the right exterior.",
  "domain":"Odd q≥9 at t=1; q=7 or odd q≥11 at t=3 using the two distinct formulas.",
  "ports":"L4(2,1,index zero) and L3 maximum index zero; no skew required.",
  "resources":"Both exact raw palettes and distinct exceptional input and output positions.",
  "output":"Independent S2 seed for every specified ray quota.",
  "exclusion":"Reported formula collisions are restricted to those placements.",
  "dependencies":["K-D261-EXCEPTIONAL-FINITE-BASIS"],"compatibility":[],
  "primary":["research/D262_COMMON_SEVEN_CORE.md::## Exact palette and two Director rays","research/D262_COMMON_SEVEN_CORE.md::## Seven small certificates and a sharper t=3 ray"],
  "disposition":["research/FINDINGS.md::## D262 explicit exceptional rays","research/DECISIONS.md::## D262 Director acceptance"],
  "navigation":[],"supersedes":[]
}
```

## D262 balanced four-shift augmentation

**Director disposition — ACCEPTED** in the exact D262 scope. Earlier pending text is retained below. [Separate acceptance](../evidence/validation/D263_BALANCED_PAIR/D262_ACCEPTANCE.md).

**Pending Director review.** The exact nonrotation matching e=(2,0,3,1) at f=(0,1,2,3) is a zero-added-H4 block increasing L2,L3,L5,L6 equally from the D261 bank with three equal highs. The skew and both anchor identities return and independently admit exterior growth. [Proof](D262_COMMON_SEVEN_CORE.md).

```lcl-capability
{
  "schema":1,"id":"K-D262-FOUR-SHIFT-BLOCK","investigations":["D262"],
  "kind":"extension-supplier","status":"accepted",
  "title":"Zero-reserve simultaneous four-low growth at g5",
  "aliases":["balanced four positions","nonrotation permutation","H4 retained","four low conversion"],
  "mechanism":"Pair each distinct reflected half index with the exact four-permutation neighbor and swap reflected weights.",
  "input":"Exact D261 shared H4 seed, H2=H3=H4=v≥3, all lows unit.",
  "topology":"g=5 right-exterior shared skew and four distinct low interior roles.",
  "domain":"Positive odd v; repeat (v−1)/2 disjoint four-position blocks for the common-seven supply.",
  "ports":"Both actual S2 indices and renewed D259 exterior skew.",
  "resources":"Complete disjoint matchings at zero reserve, with actual same-parent terminal indices.",
  "output":"L2,L3,L5,L6 raised to v, retaining H4 and enabling independent exterior.",
  "exclusion":"No general heterogeneous numerical coverage.",
  "dependencies":["K-D261-H4-COMPLEMENT","K-D259-SMALL-RETURN-SKEW"],"compatibility":[],
  "primary":["research/D262_COMMON_SEVEN_CORE.md::## Independent common magnitude and exterior"],
  "disposition":["research/FINDINGS.md::## D262 balanced four-shift augmentation","research/DECISIONS.md::## D262 Director acceptance"],
  "navigation":[],"supersedes":[]
}
```

## D262 seven literal finite certificates

**Director disposition — ACCEPTED** in the exact D262 scope. Earlier pending text is retained below. [Separate acceptance](../evidence/validation/D263_BALANCED_PAIR/D262_ACCEPTANCE.md).

**Pending Director review.** All seven registered unit-seven t=1 or t=3 exceptions have explicit raw row certificates, exact palettes and both designated anchors. The gate was closed symbolically before any search. [Tables](D262_COMMON_SEVEN_CORE.md#seven-small-certificates-and-a-sharper-t3-ray) · [Fixed certificates](../evidence/validation/D262_COMMON_SEVEN/FIXED_CERTIFICATES.json).

```lcl-capability
{
  "schema":1,"id":"K-D262-SEVEN-FINITE-CERTIFICATES","investigations":["D262"],
  "kind":"finite-certificate","status":"accepted",
  "title":"Seven explicit common unit-seven exceptional allocations",
  "aliases":["finite gate closed by hand","q3 q5 q7","exterior three","no cut"],
  "mechanism":"Exact boundary path and cycle row placements with L1 defaults.",
  "input":"Exact seven pairs (q,t) in the primary table and u=1.",
  "topology":"g=5 exact S2 original core numerical roles.",
  "domain":"Seven named numerical systems of widths 11,13,15,13,15,19,21.",
  "ports":"L4 and L3 actual defining index zero.",
  "resources":"Both raw palettes and exact named demands.",
  "output":"Complete literal certificates for all seven registered keys.",
  "exclusion":"No general D261 registry coverage asserted.",
  "dependencies":["K-D261-EXCEPTIONAL-FINITE-BASIS"],"compatibility":[],
  "primary":["research/D262_COMMON_SEVEN_CORE.md::## Seven small certificates and a sharper t=3 ray"],
  "disposition":["research/FINDINGS.md::## D262 seven literal finite certificates","research/DECISIONS.md::## D262 Director acceptance"],
  "navigation":["evidence/validation/D262_COMMON_SEVEN/FIXED_CERTIFICATES.json"],"supersedes":[]
}
```

## D262 complete independent common-seven supply

**Director disposition — ACCEPTED** in the exact D262 scope. Earlier pending text is retained below. [Separate acceptance](../evidence/validation/D263_BALANCED_PAIR/D262_ACCEPTANCE.md).

**Pending Director review.** Every positive odd q,t,u has the independent g=5 S2 common-seven supplier. This supplies the exact named T(q,u,p,t) family and any lawful common-seven partition with the independently supplied width-four return and D244 cap. The former selected width-49 representative now has an explicit reconstructed original and reversal. [Proof](D262_COMMON_SEVEN_CORE.md) · [Handoff](../handoffs/CODEX-20261129-d262-common-seven.md).

```lcl-capability
{
  "schema":1,"id":"K-D262-COMMON-SEVEN-SUPPLY","investigations":["D262"],
  "kind":"standalone-supplier","status":"accepted",
  "title":"Arbitrary odd g5 common-seven interior and independent left single and exterior",
  "aliases":["complete common seven","T family","width49","joint common restoration"],
  "mechanism":"Joint plus two plus four, exact low-dominant rays and seven seeds, zero-reserve balanced top branch, and G8 common lift.",
  "input":"Actual odd q,t,u independent, and independently supplied packets and cap for a named original.",
  "topology":"g=5 with seven equal interior demands, L1 independent and L4 exterior, compatible h*=13 return and cap.",
  "domain":"All positive odd q,t,u; T(q,u,p,t) with odd p and admitted further returns.",
  "ports":"Exact both S2 designations and actual exterior index carried into L8.",
  "resources":"Exact named incidence, disjoint raw slot inventories, exact D230 homogeneous pump and D244 cap.",
  "output":"Independent returning common-seven core and graceful original and reversal on the stated choices.",
  "exclusion":"General heterogeneous h*=13 and D261 residual finite positivity remain open.",
  "dependencies":["K-D262-EXCEPTIONAL-RAYS","K-D262-FOUR-SHIFT-BLOCK","K-D262-SEVEN-FINITE-CERTIFICATES","K-D259-PHYSICAL-SMALL-RETURN","D244"],"compatibility":[],
  "primary":["research/D262_COMMON_SEVEN_CORE.md::## Independent common magnitude and exterior","research/D262_COMMON_SEVEN_CORE.md::## Literal physical selection and scope"],
  "disposition":["research/FINDINGS.md::## D262 complete independent common-seven supply","research/DECISIONS.md::## D262 Director acceptance"],
  "navigation":["handoffs/CODEX-20261129-d262-common-seven.md"],"supersedes":[]
}
```

## D263 balanced paired increments at fixed reserve

**Director disposition — ACCEPTED** within its exact scope. [Separate acceptance](../evidence/validation/D264_SMALL_RIGHT/D263_ACCEPTANCE.md).

**Pending Director review.** At g=5 with H2=H3=u, L2=L6=x, L3=L5=y, H4=v and L1=q, pack balanced rotations and one D262 mixed four-slot block if needed. For q,x,y≥u, v≥u+6 and either (x−u)/2 even or y>u, only −3 shifts remain and the half-reserve three suffices. Right exterior and both anchors remain exact. [Proof](D263_BALANCED_PAIR_AND_LARGE_LEFT.md).

```lcl-capability
{
  "schema":1,"id":"K-D263-BALANCED-PAIR-CANCELLATION","investigations":["D263"],
  "kind":"standalone-supplier","status":"accepted",
  "title":"Balanced equal low pairs with fixed H4 reserve",
  "aliases":["balanced opposite shifts","D262 mixed block","H4 half-reserve three","arbitrary L1"],
  "mechanism":"Disjoint four- and two-position matchings cancel opposite increments before a sorted one-sign tail.",
  "input":"Actual equal pair quotas H2/H3=u, L2/L6=x and L3/L5=y, all positive odd.",
  "topology":"g=5 exact returning core with independent right exterior.",
  "domain":"q,x,y at least u; v at least u+6; a even or b at least one.",
  "ports":"Exact L4 and L3 designated indices, returned H4 skew and exterior ray.",
  "resources":"Both exact inventories and disjoint two-half conversion slots.",
  "output":"Independent g5 allocation in the stated balanced domain.",
  "exclusion":"No inference for unbalanced demands or an unavailable mixed block.",
  "dependencies":["K-D259-SMALL-RETURN-SKEW","K-D262-FOUR-SHIFT-BLOCK"],"compatibility":[],
  "primary":["research/D263_BALANCED_PAIR_AND_LARGE_LEFT.md::## Balanced-pair cancellation"],
  "disposition":["research/FINDINGS.md::## D263 balanced paired increments at fixed reserve","research/DECISIONS.md::## D263 Director acceptance"],
  "navigation":[],"supersedes":[]
}
```

## D263 large-left physical supply and narrower finite reduction

**Director disposition — ACCEPTED** within its exact scope. [Separate acceptance](../evidence/validation/D264_SMALL_RIGHT/D263_ACCEPTANCE.md).

**Pending Director review.** Actual left quota at least seven at (2,21), or at least twenty-one at (4,19), suffices with independently arbitrary odd flanks and admitted D236 restorations. Exact dense H2 assignments and common-seven or balanced selections remove the unbounded L1 branch. The remaining finite sufficient width is 703, driven by the unchanged small-right exterior branch. [Proof](D263_BALANCED_PAIR_AND_LARGE_LEFT.md) · [Handoff](../handoffs/CODEX-20261129-d263-balanced-pair.md).

```lcl-capability
{
  "schema":1,"id":"K-D263-LARGE-LEFT-REDUCTION","investigations":["D263"],
  "kind":"reduction","status":"accepted",
  "title":"Large-left physical supply eliminates unbounded L1",
  "aliases":["width703","two-left quota seven","four-left quota twenty-one","dense maximum 11 or 13"],
  "mechanism":"Adaptive actual-name selection with D260 bank, common-seven, balanced cancellations, and dense high-hole escape.",
  "input":"Registered odd h*=13 named topology with exact same-side capacities and arbitrary odd flanks.",
  "topology":"(2,21) and (4,19) large-left kernels, then D261 selector on their complement.",
  "domain":"Left at least seven or twenty-one respectively; remaining sufficient numerical width 703.",
  "ports":"Exact actual returning indices and independent D244 cap.",
  "resources":"Exact packet and cap names, threshold counts and D261 exterior transport.",
  "output":"Named positivity on the large-left domains and a narrower sufficient finite obligation.",
  "exclusion":"Remaining representative positivity and dense D256 cap duties stay open.",
  "dependencies":["K-D263-BALANCED-PAIR-CANCELLATION","K-D260-GUARDED-H13-PHYSICAL","K-D261-EXCEPTIONAL-FINITE-BASIS","K-D262-COMMON-SEVEN-SUPPLY","D236","D244"],"compatibility":[],
  "primary":["research/D263_BALANCED_PAIR_AND_LARGE_LEFT.md::## Large-left selection at (2,21)","research/D263_BALANCED_PAIR_AND_LARGE_LEFT.md::## Large-left selection at (4,19)","research/D263_BALANCED_PAIR_AND_LARGE_LEFT.md::## Finite basis and literal reconstruction"],
  "disposition":["research/FINDINGS.md::## D263 large-left physical supply and narrower finite reduction","research/DECISIONS.md::## D263 Director acceptance"],
  "navigation":["handoffs/CODEX-20261129-d263-balanced-pair.md"],"supersedes":[]
}
```

## D264 weighted exterior stabilization

**Director disposition — ACCEPTED** in the exact D264 scope. [Separate acceptance](../evidence/validation/D265_ADJACENT_FIVE/D264_ACCEPTANCE.md).

**Pending Director review.** An exactly feasible dominant-L4 tail pattern transports to every N≥ceil(S/2)+K/2+3. A margin of six gives a constructible local exterior mark. The sufficient representative widths are 329 generally and 257 in the bounded-right branch, or 335 and 263 with the stronger marked-tail guarantee. Remaining representative positivity is open. [Proof](D264_WEIGHTED_EXTERIOR_AND_SMALL_RIGHT.md).

```lcl-capability
{
  "schema":1,"id":"K-D264-WEIGHTED-EXTERIOR","investigations":["D264"],"kind":"reduction","status":"accepted",
  "title":"Weighted stabilization of an exterior-dominant g5 pattern",
  "aliases":["width 329","width 335 marked tail","signed paths and cycles","weighted exception compression"],
  "mechanism":"Pack signed fixed and free cycles in the center and bound the anchored path by half its constant weight.",
  "input":"Exact D261 signed exceptional pattern, feasible at an admitted tail width, with dominant L4.",
  "topology":"g5 returning S2 rows with literal maximum and exterior index-zero anchors.",
  "domain":"N at least ceil(S/2)+K/2+3; +6 margin for a genuine exterior mark.",
  "ports":"Literal boundary input, terminal L3 and dominant L4 index zero.",
  "resources":"Both permutations, integral centered coordinates, exact identity pattern.",
  "output":"Equivalent tail feasibility with narrower finite representatives and optional marked tail.",
  "exclusion":"No assertion of unsolved representative positivity or analogous bound for other dominant hosts.",
  "dependencies":["K-D261-EXCEPTIONAL-FINITE-BASIS","K-D263-LARGE-LEFT-REDUCTION"],"compatibility":[],
  "primary":["research/D264_WEIGHTED_EXTERIOR_AND_SMALL_RIGHT.md::## Weighted exterior stabilization","research/D264_WEIGHTED_EXTERIOR_AND_SMALL_RIGHT.md::## A marked tail and exact local pump"],
  "disposition":["research/FINDINGS.md::## D264 weighted exterior stabilization","research/DECISIONS.md::## D264 Director acceptance"],
  "navigation":["handoffs/CODEX-20261129-d264-small-right.md"],"supersedes":[]
}
```

## D264 local exterior pump

**Director disposition — ACCEPTED** in the exact D264 scope. [Separate acceptance](../evidence/validation/D265_ADJACENT_FIVE/D264_ACCEPTANCE.md).

**Pending Director review.** The genuine reflected Σ−1 cut admits repeated L4-only +2 growth while preserving all old physical terminal indices. A literal common-five seven control uses it in place of the global skew. [Proof](D264_WEIGHTED_EXTERIOR_AND_SMALL_RIGHT.md).

```lcl-capability
{
  "schema":1,"id":"K-D264-LOCAL-EXTERIOR-PUMP","investigations":["D264"],"kind":"extension-supplier","status":"accepted",
  "title":"Local reflected exterior pump without global skew",
  "aliases":["Sigma minus one","pending output mark","independent t plus two"],
  "mechanism":"Retain earlier inputs and claimed outputs, translate the entire suffix and add two L4 rows.",
  "input":"Exact g5 source with 3≤c≤N−4 and the stated tagged output frontier.",
  "topology":"Returning g5 core with legal central exceptional sum rows.",
  "domain":"Any witnessed local cut, arbitrary repetition.",
  "ports":"Preserves both physical designations and every old index.",
  "resources":"Both tagged palettes and exact mark equality.",
  "output":"Exact arbitrary odd exterior ray above the witnessed seed.",
  "exclusion":"A missing sufficient mark does not exclude unrestricted S2 supply.",
  "dependencies":["D236","K-D259-SMALL-RETURN-SKEW"],"compatibility":[],
  "primary":["research/D264_WEIGHTED_EXTERIOR_AND_SMALL_RIGHT.md::## A marked tail and exact local pump"],
  "disposition":["research/FINDINGS.md::## D264 local exterior pump","research/DECISIONS.md::## D264 Director acceptance"],
  "navigation":["evidence/validation/D264_SMALL_RIGHT/fixed-001/arithmetic.json"],"supersedes":[]
}
```

## D264 independent small-right common-five supplier

**Director disposition — ACCEPTED** in the exact D264 scope. [Separate acceptance](../evidence/validation/D265_ADJACENT_FIVE/D264_ACCEPTANCE.md).

**Pending Director review.** The three literal skew seeds, width-six/seven selective blocks, width-ten repeatable common rise and G8 transfer supply all 28 registered keys, and every positive odd common quota, with binary right singles and arbitrary exterior. The small-right physical selector at (18,5) or (20,3) composes with exact D236 and D244 and admits independently arbitrary flanks. The hard frozen originals also have a retained size-seven bypass. [Proof](D264_WEIGHTED_EXTERIOR_AND_SMALL_RIGHT.md).

```lcl-capability
{
  "schema":1,"id":"K-D264-COMMON-FIVE-SUPPLY","investigations":["D264"],"kind":"standalone-supplier","status":"accepted",
  "title":"Common-five independent returning core with binary right singles",
  "aliases":["small right","binary right multiset","closed prefix","28 keys","common-five plus four"],
  "mechanism":"Literal skew operands, H4 exchange, closed reflected permutation blocks and exterior-neutral G8 lift.",
  "input":"Positive odd common quota u, any binary right multiset and positive odd exterior",
  "topology":"g5 or named h*=13 small-right geometries with five actual equal left quotas.",
  "domain":"All odd u and t. Physical scope (18,5) or (20,3) and admitted continuations.",
  "ports":"L1,L2,L3,H2,H3 common. Actual H4,L5,L6 orientation selected by the construction. Both fixed S2 designations.",
  "resources":"Exact skew and independent returning packet, same-side name capacities and terminal D244 cap.",
  "output":"All 28 registered keys and arbitrary common magnitude, with compatible named ordinary labelings.",
  "exclusion":"No coverage assertion for a required arbitrary orientation or general heterogeneous h*=13 positivity.",
  "dependencies":["K-D259-SMALL-RETURN-SKEW","D260","D236","D244"],"compatibility":[],
  "primary":["research/D264_WEIGHTED_EXTERIOR_AND_SMALL_RIGHT.md::## Independent common-five supply at every odd level","research/D264_WEIGHTED_EXTERIOR_AND_SMALL_RIGHT.md::## Physical use"],
  "disposition":["research/FINDINGS.md::## D264 independent small-right common-five supplier","research/DECISIONS.md::## D264 Director acceptance"],
  "navigation":["handoffs/CODEX-20261129-d264-small-right.md"],"supersedes":[]
}
```

## D265 adjacent-five arbitrary-right supplier

**Director disposition — ACCEPTED** at exact scope. [Separate acceptance](../evidence/validation/D266_BOUNDED_FREE/D265_ACCEPTANCE.md).

**Pending Director review.** Every common odd quota and every mixed adjacent-five base u≡1 mod 4 admits independent arbitrary positive odd right demands and exterior. Four exact shared H4 skew seeds, closed blocks, and a terminal width-six completion handle all 32 registered keys and the u=9 lift. [Proof](D265_ADJACENT_FIVE_SMALL_RIGHT.md).

```lcl-capability
{
  "schema":1,"id":"K-D265-ADJACENT-FIVE-ARBITRARY-RIGHT","investigations":["D265"],"kind":"standalone-supplier","status":"accepted",
  "title":"Adjacent-five returning core with unrestricted right singles",
  "aliases":["arbitrary right-singleton extension","mixed five seeds","terminal width-six 333","closed-prefix plus four"],
  "mechanism":"Shared H4 reservoir with distinct positive shift conversions, closed projected lifts and terminal binary completion.",
  "input":"Five common-role positive odd quotas at one level or selected counts at u and u+2.",
  "topology":"g5 exact S2 core with three independent right singleton demands and independent exterior.",
  "domain":"All positive odd common quotas. Mixed bases u≡1 mod 4, with free assignments among the five roles.",
  "ports":"L1,L2,H2,L3,H3 in the supplied orientation; H4,L5,L6 independently odd; L4 exterior; both anchors.",
  "resources":"Two raw permutations, H4 shared cut before growth and exact terminal index sets.",
  "output":"Exact S2 source ready for the independent D259 return; all 32 base keys and u=9 lifts.",
  "exclusion":"No arbitrary prescribed orientation or mixed base u≡3 mod 4 is asserted. The terminal 333 block need not keep a skew.",
  "dependencies":["K-D264-COMMON-FIVE-SUPPLY","K-D259-SMALL-RETURN-SKEW","D260"],"compatibility":[],
  "primary":["research/D265_ADJACENT_FIVE_SMALL_RIGHT.md::## Exact right-singleton continuation","research/D265_ADJACENT_FIVE_SMALL_RIGHT.md::## Unit-right mixed-five literals and adjacent lift"],
  "disposition":["research/FINDINGS.md::## D265 adjacent-five arbitrary-right supplier","research/DECISIONS.md::## D265 Director acceptance"],
  "navigation":["handoffs/CODEX-20261129-d265-adjacent-five.md"],"supersedes":[]
}
```

## D265 complete small-right physical supply

**Director disposition — ACCEPTED** at exact scope. [Separate acceptance](../evidence/validation/D266_BOUNDED_FREE/D265_ACCEPTANCE.md).

**Pending Director review.** Every registered arbitrary-positive-odd profile at (18,5) and (20,3) is supplied, with independent odd flanks, both named designations and literal reversal. The quota-u single and two same-side common-pair multiplicity criterion is sufficient more generally. [Proof](D265_ADJACENT_FIVE_SMALL_RIGHT.md).

```lcl-capability
{
  "schema":1,"id":"K-D265-COMPLETE-SMALL-RIGHT-PHYSICAL","investigations":["D265"],"kind":"standalone-supplier","status":"accepted",
  "title":"Complete registered small-right odd physical supply",
  "aliases":["eighteen left five right","twenty left three right","packet before singles","common-five multiplicity criterion"],
  "mechanism":"D260 large-bank split or five names in one four-bin left alphabet; packet selected before right singles.",
  "input":"Registered odd h*=13 profile on the two small-right splits, or a common-five actual name selection at any split.",
  "topology":"Named h*=13 kernel and admitted greater D236 restorations.",
  "domain":"All odd quotas in (18,5),(20,3); conditional common-five other splits.",
  "ports":"Actual pairs, both L7/L8 replacements, independent cap and both original flanks.",
  "resources":"Capped homogeneous binary pairs or a sorted same-side nonbinary packet; D244 cap from the residual names.",
  "output":"Complete physical supply in scope, exact original and reversal, with both independent flanks.",
  "exclusion":"No universal heterogeneous claim at other splits, and no change to historical dense cap obligations.",
  "dependencies":["K-D265-ADJACENT-FIVE-ARBITRARY-RIGHT","K-D260-GUARDED-H13-PHYSICAL","D236","D244"],"compatibility":[],
  "primary":["research/D265_ADJACENT_FIVE_SMALL_RIGHT.md::## Complete physical selector and reconstruction"],
  "disposition":["research/FINDINGS.md::## D265 complete small-right physical supply","research/DECISIONS.md::## D265 Director acceptance"],
  "navigation":["handoffs/CODEX-20261129-d265-adjacent-five.md"],"supersedes":[]
}
```

## D266 exact shared L1 pump and bounded-free symbolic menu

**Director disposition — ACCEPTED** within the exact D266 scopes at `6f873de791e63d84d01745feb083d54e2f979ff5`. [Separate acceptance](../evidence/validation/D267_EVEN_PACKETS/D266_ACCEPTANCE.md).

**Pending Director review.** The witnessed shared mark permits independent L1+2 growth and transports through FREE4. All 130 upper-bin keys and 27 binary-bin keys have exact shared-skew suppliers. Seven pure unit-free cells are restricted shared-skew negatives and 26 remain bypassed. [Proof](D266_BOUNDED_FREE_PHYSICAL_CLOSURE.md).

```lcl-capability
{
  "schema":1,"id":"K-D266-SELECTIVE-L1-BOUNDED-FREE","investigations":["D266"],"kind":"extension-supplier","status":"accepted",
  "title":"Selective L1 pump and independent bounded-free shared cores",
  "aliases":["shared H4 skew","selective L1 pump","FREE4","closed marked block","157 shared positives"],
  "mechanism":"Actual tagged frontier permutation pump, marked closed block, pure seeds, identity weight exchanges and independent projected free rise.",
  "input":"Exact witnessed shared skew mark for the pump, or one of the exact literal and constructive seeds.",
  "topology":"g5 S2 returning core with both actual designations.",
  "domain":"All upper bins at q odd, exact lower binary subdomains. Width-75 register of 190 shapes.",
  "ports":"L1 and two complete free pairs, independent right/exterior continuation via D265.",
  "resources":"Both exact permutations, genuine mark, old and fresh terminal index sets.",
  "output":"Repeated selective L1 growth or an independently supplied exact bounded-free unit-right core.",
  "exclusion":"Seven scoped shared negatives and 26 bypassed cells remain distinct. No necessary physical cut or mark.",
  "dependencies":["K-D265-ADJACENT-FIVE-ARBITRARY-RIGHT","K-D264-LOCAL-EXTERIOR-PUMP","D259","D260"],"compatibility":[],
  "primary":["research/D266_BOUNDED_FREE_PHYSICAL_CLOSURE.md::## Selective L1 pump","research/D266_BOUNDED_FREE_PHYSICAL_CLOSURE.md::## Closed insertions and exact symbolic menu"],
  "disposition":["research/FINDINGS.md::## D266 exact shared L1 pump and bounded-free symbolic menu","research/DECISIONS.md::## D266 Director acceptance"],
  "navigation":["evidence/validation/D266_BOUNDED_FREE/fixed-001/CROSSWALK.json"],"supersedes":[]
}
```

## D266 complete registered odd physical supply in all four residues

**Director disposition — ACCEPTED** at the same checkpoint, for every registered positive-odd original at h≥10. [Separate acceptance](../evidence/validation/D267_EVEN_PACKETS/D266_ACCEPTANCE.md).

**Pending Director review.** All registered positive-odd h*=13 splits have compatible S2 core/cap supply and literal named reconstruction. Together with D251, D252, D255 and D236 this supplies every h≥10 in the registered geometry. [Proof](D266_BOUNDED_FREE_PHYSICAL_CLOSURE.md).

```lcl-capability
{
  "schema":1,"id":"K-D266-COMPLETE-REGISTERED-ODD-RESIDUES","investigations":["D266"],"kind":"standalone-supplier","status":"accepted",
  "title":"Complete registered positive-odd physical supply for h at least ten",
  "aliases":["all h*=13 splits","four reduced residues","adaptive binary bypass","named exact restoration"],
  "mechanism":"Bounded-bin same-side pair selection, exact upper-bin or binary supplier, common-seven exception, compatible D236 reverse restoration.",
  "input":"Registered four-section geometry with even left at least two, odd right at least three, sum 2h−3, and independently odd interior and flank quotas.",
  "topology":"Registered named four-section lobster family and literal reversal.",
  "domain":"All h≥10 in the registered geometry, using the four reduced residues.",
  "ports":"Actual named whole pairs, both inherited anchors, independent terminal cap and two exterior incidences.",
  "resources":"Exact finite D236 packet log, shared or alternate compatible core, and D241 reconstruction.",
  "output":"Independent compatible S2 supply and graceful named original/reversal in scope.",
  "exclusion":"No general lobster theorem, no parity or smaller-geometry extension, and no change to standalone D256 dispositions.",
  "dependencies":["K-D266-SELECTIVE-L1-BOUNDED-FREE","K-D265-COMPLETE-SMALL-RIGHT-PHYSICAL","D251","D252","D255","D236"],"compatibility":[],
  "primary":["research/D266_BOUNDED_FREE_PHYSICAL_CLOSURE.md::## Adaptive physical selection, including the binary branch","research/D266_BOUNDED_FREE_PHYSICAL_CLOSURE.md::## Names, restoration and all four residues"],
  "disposition":["research/FINDINGS.md::## D266 complete registered odd physical supply in all four residues","research/DECISIONS.md::## D266 Director acceptance"],
  "navigation":["handoffs/CODEX-20261129-d266-bounded-free.md"],"supersedes":[]
}
```

## D267 independent adaptive even returning packets

**Director disposition — ACCEPTED** at the exact D267 scope. [Separate acceptance](../evidence/validation/D268_PARITY_SKELETON/D267_ACCEPTANCE.md).

**Pending Director review.** Every selected group of eight positive-even names in four same-side slots has compatible S2 supply by adjacent sorting within each side and assigning the pairs to exact numerical offsets. The table resolves all 104 normalized physical pair words with independent magnitude lift. S0 and S1 parity blocks, a repaired P2 corner and exact wide compositions close the gate symbolically. [Proof](D267_EVEN_RETURNING_PACKETS.md) · [Crosswalk](../evidence/validation/D267_EVEN_PACKETS/fixed-002/crosswalk.json).

```lcl-capability
{
  "schema":1,"id":"K-D267-ADAPTIVE-EVEN-RETURN","investigations":["D267"],"kind":"standalone-supplier","status":"accepted",
  "title":"Independent adaptive four-pair even returning S2 packets",
  "aliases":["positive-even restoring packet","threshold straddling pairs","adjacent sorted even packet","empty frontier parity block","S1 parity change","P2 corner"],
  "mechanism":"Exact reflected insertions at S0/S1, a literal P2 replacement move, marked quota loops and parity-neutral common growth.",
  "input":"Eight positive even quotas on actual selected names, an independently supplied S2 incoming allocation for attachment, and freedom to form adjacent quota-sorted pairs within each side.",
  "topology":"Four complete same-side pairs in a size-four returning packet with two actual replaced and two fresh designated terminals.",
  "domain":"All independently positive even selected quotas in the stated adaptive geometry, incoming F at least nine.",
  "ports":"Incoming exact S2 anchors, their inherited L7/L8 identities, both fresh S2 anchors, two complete raw alphabets.",
  "resources":"104 clamped pair words, exact permutations and checked offset marks at every clamped six. D230 common +2 restores minima.",
  "output":"Independent returning S2 allocation with exact names and arbitrary even magnitudes.",
  "exclusion":"Arbitrary forced pairings and universal mixed-parity cores or caps are separate. No ordinary novelty asserted.",
  "dependencies":["D230","D234","D235","D259"],"compatibility":[],
  "primary":["research/D267_EVEN_RETURNING_PACKETS.md::## 1. Transport and the exact reflected splice","research/D267_EVEN_RETURNING_PACKETS.md::## 3. Wide symbolic crosswalk and magnitude lift"],
  "disposition":["research/FINDINGS.md::## D267 independent adaptive even returning packets"],
  "navigation":["handoffs/CODEX-20261129-d267-even-packets.md"],"supersedes":[]
}
```

## D267 mixed-parity structural reduction and odd-remainder supply

**Director disposition — ACCEPTED** for the structural reduction and stated unconditional families. [Separate acceptance](../evidence/validation/D268_PARITY_SKELETON/D267_ACCEPTANCE.md).

**Pending Director review.** At h≥14 the capped parity and binary homogeneous pair counts give an admissible removable packet. Every reduction stops at a compatible-kernel obligation of height 10–13. Independently, every registered odd-flank original with even counts separately even, total divisible by eight and registered odd remainder is supplied. One exact selectable mixed packet with two even names and six odd names gives an additional named domain. [Proof](D267_EVEN_RETURNING_PACKETS.md#4-name-transport-physical-selector-and-termination).

```lcl-capability
{
  "schema":1,"id":"K-D267-MIXED-PARITY-REDUCTION","investigations":["D267"],"kind":"reduction","status":"accepted",
  "title":"Mixed parity reduction to compatible kernels at heights ten through thirteen",
  "aliases":["bounded mixed multiplicity","parity floor count","four pair deletion","odd remainder supply","odd flank even removal"],
  "mechanism":"Capped pair counts split by parity and odd homogeneous levels, followed by exact reverse restoration before the independent cap.",
  "input":"Registered four-section original at h>=10 with arbitrary positive quotas and the exact side minima.",
  "topology":"Even left, odd right, two physical flank branches, matched named restoration.",
  "domain":"Structural reduction for all positive quota parities. Unconditional when compatible all-odd remainder and odd-flank deletion predicates hold.",
  "ports":"Actual same-side pairs and all terminal indices, exact returning core and independent compatible cap.",
  "resources":"Both side capacities, each recorded group independently supplied, same original flanks retained.",
  "output":"Four reduced kernel heights; named original and reversal when a compatible kernel is supplied.",
  "exclusion":"No assertion of universal compatible mixed kernel supply, even flank completion or ordinary gracefulness outside the represented domains.",
  "dependencies":["K-D267-ADAPTIVE-EVEN-RETURN","K-D266-COMPLETE-REGISTERED-ODD-RESIDUES","D236","D241"],"compatibility":[],
  "primary":["research/D267_EVEN_RETURNING_PACKETS.md::## 4. Name transport, physical selector and termination"],
  "disposition":["research/FINDINGS.md::## D267 mixed-parity structural reduction and odd-remainder supply"],
  "navigation":["handoffs/CODEX-20261129-d267-even-packets.md"],"supersedes":[]
}
```

## D268 exact parity-adaptive skeleton selection

**Director-accepted at exact scope.** The exchange skeleton's necessary parity gate has exactly two homogeneous-side obstruction classes. No alternate sign choice removes them while retaining the same extreme-root assignments, complete pairs and right unpaired band. A second imbalance-one skeleton preserving exterior differences individually admits both classes. All named positive-quota parity counts therefore admit one of two exact skeletons, at the parity layer only. [Proof](D268_PARITY_ADAPTIVE_RECONSTRUCTION.md).

```lcl-capability
{
  "schema":1,"id":"K-D268-ADAPTIVE-PARITY-SKELETON","investigations":["D268"],"kind":"reduction","status":"accepted",
  "title":"Exact parity selection across two complementary-pair skeletons",
  "aliases":["generalized exterior exchange","individual preservation","homogeneous-side parity exceptions","imbalance one","imbalance three"],
  "mechanism":"Four exchange mark choices, exact side-count intervals for even quotas on odd labels, alternate band with fixed exterior weights.",
  "input":"Registered four-section profile of positive integer quotas, including both flank parities.",
  "topology":"Even left and odd right with their exact minima, h>=10; same named folded vertices and exact restoration.",
  "domain":"Necessary parity admission for all actual parity counts in the union; exact two restricted failures for the exchange band.",
  "ports":"Extreme roots, both spine-end marks and both actual exterior centers; shifted or alternate reserve roles.",
  "resources":"Two exact residual terminal palettes with low intercept 3 or 1, respectively.",
  "output":"A parity-admitted actual skeleton and exact unsolved terminal allocation interface.",
  "exclusion":"Parity admission is not terminal allocation or ordinary gracefulness.",
  "dependencies":["D217","D222","D241","K-D267-MIXED-PARITY-REDUCTION"],"compatibility":[],
  "primary":["research/D268_PARITY_ADAPTIVE_RECONSTRUCTION.md::## 2. Exact necessary parity classification","research/D268_PARITY_ADAPTIVE_RECONSTRUCTION.md::## 3. Exact second marking for both parity obstructions"],
  "disposition":["research/FINDINGS.md::## D268 exact parity-adaptive skeleton selection"],
  "navigation":["handoffs/CODEX-20261130-d268-parity-skeleton.md"],"supersedes":[]
}
```

## D268 exchange reserve transport and exact exterior supply

**Director-accepted at exact scope.** All four exchange topologies accept independently supplied D267 returns and terminal caps under their exact inherited and fresh host premises. Unit g=6 sources and independently supplied unit caps of widths 4–7 suffice for all four topologies. Two alternate core rays have odd exterior quota exactly when the other demands are unit. The remaining two rays admit both right-exterior parities. A guarded H5 bank also supplies independently variable odd lows in the alternate (2,1) topology. The shorter g=5 source and F=9/F=10 controls retain the actual right-exterior anchor through the return. [Proof](D268_PARITY_ADAPTIVE_RECONSTRUCTION.md#4-returning-compatibility-in-the-exchange-architecture).

```lcl-capability
{
  "schema":1,"id":"K-D268-EXCHANGE-RETURN-PORTS","investigations":["D268"],"kind":"extension-supplier","status":"accepted",
  "title":"Four exchange reserve topologies with independent returning interface",
  "aliases":["alternate S2 reserves","even right exterior","dominant L4 rays","H5 reservoir"],
  "mechanism":"Four exact seed types, raw skew growth or exceptional paths and cycles, displacement-correct four-pair transport with exact anchor replacements.",
  "input":"Independently supplied incoming S2 source, each actual same-side packet, and matching independently supplied terminal cap.",
  "topology":"Four reduced exchange heights with positive magnitudes in the proved source domains.",
  "domain":"Unit-other right exterior rays and the exact H5 reserve guard; at least width nine for the exhibited incoming core.",
  "ports":"Both index-zero S2 designations and exact shifted exterior, low/high reserves and fresh left cap roles.",
  "resources":"Separate complete input/output palettes and matching cap/packet demands.",
  "output":"Exact named packet restoration at compatible alternate marks.",
  "exclusion":"No generic supply of nonunit even left cap flanks or of the preservation-band return algebra.",
  "dependencies":["D230","D241","D259","K-D267-ADAPTIVE-EVEN-RETURN"],"compatibility":[],
  "primary":["research/D268_PARITY_ADAPTIVE_RECONSTRUCTION.md::## 4. Returning compatibility in the exchange architecture"],
  "disposition":["research/FINDINGS.md::## D268 exchange reserve transport and exact exterior supply"],
  "navigation":["evidence/validation/D268_PARITY_SKELETON/fixed-001/receipt.json"],"supersedes":[]
}
```

## D268 ordinary two quota-two flank construction

**Director-accepted at exact scope.** Every registered h≥10 split with unit interiors and both flank quotas two has a graceful original and literal reversal. A reflected subset of a double-star auxiliary permits one indexed leaf shift before the complementary lift. The second unmatched edge realizes the missing odd weight. Both single-enlargement controls are supplied by the previously available zero-pinned matching argument. This discharges all four hard originals by exact ordinary reconstruction. [Proof](D268_PARITY_ADAPTIVE_RECONSTRUCTION.md#5-exact-ordinary-bypass-for-the-adverse-controls).

```lcl-capability
{
  "schema":1,"id":"K-D268-TWO-EVEN-FLANK-ORDINARY","investigations":["D268"],"kind":"standalone-supplier","status":"accepted",
  "title":"Ordinary exact lift for two quota-two flanks with unit interiors",
  "aliases":["two unmatched terminals","missing complementary index","double-star contree","two even flanks"],
  "mechanism":"Reflected small-side leaves, auxiliary edge moved at a midpoint, complementary pair lift plus one independent odd missing difference.",
  "input":"Registered four-section unit interiors and both actual flank quotas exactly two.",
  "topology":"Every registered split at each h>=10 and literal reversal.",
  "domain":"Unbounded h with both flanks two; one-enlarged branch comparison is separate.",
  "ports":"Original matched spine ends and the original two flank centers and extra terminal indices.",
  "resources":"Complete even auxiliary spectrum and all odd terms of the matching formula.",
  "output":"Complete ordinary graceful labeling of the actual name graph and its reversal.",
  "exclusion":"No compatible D268 folded/S2 supply for those even left-flank originals is inferred.",
  "dependencies":["D222","D237"],"compatibility":[],
  "primary":["research/D268_PARITY_ADAPTIVE_RECONSTRUCTION.md::## 5. Exact ordinary bypass for the adverse controls"],
  "disposition":["research/FINDINGS.md::## D268 ordinary two quota-two flank construction"],
  "navigation":["handoffs/CODEX-20261130-d268-parity-skeleton.md"],"supersedes":[]
}
```


## D269 exact transfer admission and unbounded parity families

**Director-accepted at exact scope.** The individually preserving marks give exact terminal palettes, and an odd x+y passes both D268 exception classes. Single and even equal-interval phases have exact signed trim, magnitude and final-retention rules. An eight-state criterion decides fixed-mark parity order admission under the nonfinal magnitude guard. The append operates at an exact endpoint in its phase, and explicit mixed-block, guarded A and guarded B orders supply actual ordinary originals at unbounded heights and independent magnitudes within their domains. [Proof](D269_PARITY_ADAPTIVE_TRANSFER_ORDERS.md).

```lcl-capability
{
  "schema":1,"id":"K-D269-TRANSFER-ORDERS","investigations":["D269"],"kind":"standalone-supplier","status":"accepted",
  "title":"Exact alternating transfer admission and mixed-parity multiplicity closure",
  "aliases":["preservation skeleton","signed end counts","equal intervals","Euler trail","parity order","append lemma"],
  "mechanism":"Exact opposite-host reflection, single or equal-interval trims, an eight-state parity test under a magnitude guard, and explicit offset orders.",
  "input":"Positive actual branch quotas, lawful same-side whole-pair assignment and preservation marks; actual ordered demand minima or an independently proved order formula.",
  "topology":"Registered positive four-section original with even left and odd right interior counts, h at least ten; ordinary labeling with no alpha constraint.",
  "domain":"Single or even-suffix orders passing exact signed counts, with an eight-state single-phase criterion when nonfinal quotas are at least h. Explicit unbounded guarded mixed-parity domains.",
  "ports":"Individually preserved exterior edges and actual named singleton; same-phase append requires the order to end at the last high and unpaired low.",
  "resources":"Exact two terminal alphabets and nonempty moving reflection palette; equal disjoint intervals in the split phase.",
  "output":"Independent ordinary graceful construction with literal reversal and independent same-parity magnitude lift on admitted orders.",
  "exclusion":"B exception with three right interiors defeats the order at all magnitudes. No general S2, mixed-kernel or arbitrary lobster theorem.",
  "dependencies":["D217","D218","D219","K-D268-ADAPTIVE-PARITY-SKELETON"],"compatibility":[],
  "primary":["research/D269_PARITY_ADAPTIVE_TRANSFER_ORDERS.md::## 2. Exact alternating-order criterion","research/D269_PARITY_ADAPTIVE_TRANSFER_ORDERS.md::## 3. Multiplicity closure and explicit domains"],
  "disposition":["research/FINDINGS.md::## D269 exact transfer admission and unbounded parity families"],
  "navigation":["handoffs/CODEX-20261130-d269-transfer-orders.md"],"supersedes":[]
}
```

## D269 hard originals and ordinary complementary bypasses

**Director-accepted at exact scope.** Three exact symbolic operands cover A1, A2 and B1. A2's minimum-demand family lifts in height; a zero-pinned left branch in the B1 family lifts independently in quota and the formula holds for all even h≥10. One order-free 42-row B2 allocation at mark (1,4) supplies its exact frozen ordinary original and reversal. It is a finite witness, with no inferred lift or return. [Ordinary proofs](D269_PARITY_ADAPTIVE_TRANSFER_ORDERS.md#5-independently-supplied-ordinary-bypasses) · [B2 rows](../evidence/validation/D269_TRANSFER_ORDERS/repair-003/science-001/B2-raw.json).

```lcl-capability
{
  "schema":1,"id":"K-D269-COMPLEMENTARY-BYPASS","investigations":["D269"],"kind":"standalone-supplier","status":"accepted",
  "title":"Complementary-pair bypasses for mixed-parity hard originals",
  "aliases":["ordinary mixed parity","auxiliary double-star","omitted complementary labels","zero-pinned growth"],
  "mechanism":"Complementary indexed labels, flipped branch orientation, exact unused even and odd weight replacement, and zero-host augmentation.",
  "input":"A1 exact minima, the A2 minimum-quota pattern, or B1's fixed other quotas and one arbitrary left quota, under each proof's height and side guard.",
  "topology":"Registered four-section originals and literal reversals, ordinary without alpha pins.",
  "domain":"A1 fixed minima, A2 at every stated height, B1 for all even h at least ten with independently arbitrary first left quota.",
  "ports":"Actual spine ends, flanks and named extra terminals; B1 first left branch at zero.",
  "resources":"Complete matched-index spectrum and disjoint unmatched terminal labels and differences.",
  "output":"Independent gracefulness of the actual named originals.",
  "exclusion":"Does not supply a D267 returning interface. B2 is a separate finite witness.",
  "dependencies":["D222","D237","K-D268-TWO-EVEN-FLANK-ORDINARY"],"compatibility":[],
  "primary":["research/D269_PARITY_ADAPTIVE_TRANSFER_ORDERS.md::## 5. Independently supplied ordinary bypasses"],
  "disposition":["research/FINDINGS.md::## D269 hard originals and ordinary complementary bypasses"],
  "navigation":["handoffs/CODEX-20261130-d269-transfer-orders.md"],"supersedes":[]
}
```

```lcl-capability
{
  "schema":1,"id":"K-D269-B2-EXACT-CERTIFICATE","investigations":["D269"],"kind":"finite-certificate","status":"accepted",
  "title":"Order-free exact preservation-band allocation for B2",
  "aliases":["three odd right interiors","B2","42 tagged rows","even left quotas"],
  "mechanism":"Two-inventory host-quota matching with all legal tagged rows in one fixed preservation marking.",
  "input":"Frozen B2 minimum-quota profile, left count eighteen and right count three at height twelve.",
  "topology":"Actual four-section original and reversal, with verified individually preserving fold.",
  "domain":"One named minimum-quota original and its literal reversal.",
  "ports":"Mark (1,4), all eight free pairs on the actual left, literal exterior incidences.",
  "resources":"F=42 with each exact input and weight used once and exact per-host demands.",
  "output":"Named ordinary certificate outside the strict transfer grammar.",
  "exclusion":"No height or independent magnitude lift, no returning compatibility.",
  "dependencies":["K-D268-ADAPTIVE-PARITY-SKELETON","K-D269-TRANSFER-ORDERS"],"compatibility":[],
  "primary":["research/D269_PARITY_ADAPTIVE_TRANSFER_ORDERS.md::## 6. Exact order-free B2 allocation"],
  "disposition":["research/FINDINGS.md::## D269 hard originals and ordinary complementary bypasses"],
  "navigation":["evidence/validation/D269_TRANSFER_ORDERS/repair-003/science-001/B2-raw.json"],"supersedes":[]
}
```

## D270 complete reflected row language and magnitude bases

**Director-accepted at exact scope.** Exact finite-band feasibility for a fixed bounded-offset roster, including both width parities, all central exceptions and exact host counts. Connected Euler extraction gives bounded bases with simple-cycle generators, including a finite reduction on each sparse stratum. A pure-run argument gives a linear-in-fixed-demand cutoff and one marked representative for a single growing host in each width parity. Neither reduction asserts general seed positivity.

```lcl-capability
{
  "schema":1,"id":"K-D270-REFLECTED-MAGNITUDE-BASES","investigations":["D270"],"kind":"formulation","status":"accepted",
  "title":"Exact reflected allocation language with finite and single-host magnitude bases",
  "aliases":["width parity","central exceptions","Euler support","pure-run compression","finite parity tail"],
  "mechanism":"Folded bandwidth, free and scheduled tagged outputs, boundary masks, exact weighted Euler extraction, connected-support cycle removal and single-host self-loop cutoff.",
  "input":"Fixed finite positive-offset roster and exact raw equations for the supplied numerical architecture, with independently specified boundary pins when required.",
  "topology":"Both registered preservation and exchange terminal bands, with arbitrary positive quotas and actual center slots.",
  "domain":"Exact feasibility for each fixed roster; independently bounded sparse complement and explicit one-host cutoff.",
  "ports":"Exact dual inventories, optional designated raw boundary rows, and fixed active roles.",
  "resources":"Actual tagged rows and integer host-quota transition vectors.",
  "output":"Exact arithmetic predicate and witness extraction with bounded bases, explicit one-coordinate parity representative.",
  "exclusion":"No universal positivity evaluation or unrestricted named geometry is asserted.",
  "dependencies":["K-D234-BAND","K-D268-ADAPTIVE-PARITY-SKELETON"],"compatibility":[],
  "primary":["research/D270_GENERAL_REFLECTED_ALLOCATION.md::## 1. Exact reflected rows and masks","research/D270_GENERAL_REFLECTED_ALLOCATION.md::## 2. Frontier equivalence and arithmetic extraction"],
  "disposition":["research/FINDINGS.md::## D270 complete reflected row language and magnitude bases"],
  "navigation":["handoffs/CODEX-20261130-d270-reflected-allocation.md"],"supersedes":[]
}
```

## D270 independent shells, sparse B2 lifts and exact compatible predicates

**Director-accepted at exact scope.** Outer shells visit every active shift of both skeletons with independent even increments above bridge costs. An explicit prefix restores both S2 designations for the exchange incoming cores. A separate cap shell preserves both inherited replacements for the even-total uniform carry. B2 grows independently at six specified hosts without a full bridge. All four D268 topologies have the displayed conditional named preparation, not general compatible mixed-kernel positivity.

```lcl-capability
{
  "schema":1,"id":"K-D270-INDEPENDENT-SHELLS","investigations":["D270"],"kind":"extension-supplier","status":"accepted",
  "title":"Independent even outer shells and anchored exchange growth",
  "aliases":["sparse B2","return-compatible shell","S2 reanchor","two output lanes","cap bridge"],
  "mechanism":"Reflected returning excursions, host-specific self-loops, raw middle translation, and an exact three-column S2 reanchor.",
  "input":"A supplied legal base with actual same-side ports; for compatible closure an independently supplied anchored core, admissible packet log and even-total independent cap.",
  "topology":"Ordinary preservation or exchange and four exchange return/cap topologies at reduced heights 10–13.",
  "domain":"Same-parity coordinate growth above explicit bridge costs. Six B2 roles grow with all other quotas fixed at their retained base.",
  "ports":"Actual outer terminal roles, both actual index-zero S2 designations and both later cap replacements.",
  "resources":"Exact dual palettes, actual tagged frontier states, and original named edges.",
  "output":"Repeatable independent magnitude lift and exact conditional named reconstruction after a D267 log.",
  "exclusion":"Odd-total cap needs an alternative carry or separate exterior insertion; arbitrary mixed-kernel coverage remains open.",
  "dependencies":["K-D269-B2-EXACT-CERTIFICATE","K-D267-ADAPTIVE-EVEN-RETURN","K-D268-EXCHANGE-RETURN-PORTS","K-D270-REFLECTED-MAGNITUDE-BASES"],"compatibility":[],
  "primary":["research/D270_GENERAL_REFLECTED_ALLOCATION.md::## 3. Outer shells and independent growth","research/D270_GENERAL_REFLECTED_ALLOCATION.md::## 5. Exact compatible predicates and reconstruction"],
  "disposition":["research/FINDINGS.md::## D270 independent shells, sparse B2 lifts and exact compatible predicates"],
  "navigation":["handoffs/CODEX-20261130-d270-reflected-allocation.md"],"supersedes":[]
}
```

## D271 parity-complete local shells and uniform dense supply

**Director-accepted at exact scope.** Every registered four-section original at h≥10 is graceful with literal reversal when all actual quotas are at least 57, with arbitrary parity and physical split. A basis of local returning parity blocks and explicit numerical seeds independently supplies every moment-admitted dense complete roster; the two D268 skeletons jointly supply actual parity admission. The result needs no height reduction or deletion log.

```lcl-capability
{
  "schema":1,"id":"K-D271-DENSE-QUOTA-SUPPLY","investigations":["D271"],"kind":"standalone-supplier","status":"accepted",
  "title":"All-height all-parity ordinary dense-quota supply at 57",
  "aliases":["parity-complete local shells","binary kernel","diagonal seed","uniform dense quota","skeleton fallback"],
  "mechanism":"Two low parity chains, one high chain, weighted returning splices, independent bridge and residual +2 growth.",
  "input":"Actual positive named target at registered four-section geometry, every quota at least 57.",
  "topology":"Even left interior count at least two, odd right interior count at least three, h at least ten, and literal reversal.",
  "domain":"Every actual parity pattern and split above a uniform height-independent threshold.",
  "ports":"D268 individually preserved or exchanged exterior edges with actual same-side whole pairs.",
  "resources":"Both exact terminal palettes, tagged free/scheduled states and constructive count vectors.",
  "output":"Independent ordinary graceful labeling of every dense original and reversal.",
  "exclusion":"General sparse positive-quota and arbitrary lobster geometry remain open. The direct construction gives no automatic compatible return.",
  "dependencies":["K-D268-ADAPTIVE-PARITY-SKELETON","K-D270-INDEPENDENT-SHELLS","K-D270-REFLECTED-MAGNITUDE-BASES"],"compatibility":[],
  "primary":["research/D271_PARITY_COMPLETE_LOCAL_SHELLS.md::## 2. A local basis for every listed roster","research/D271_PARITY_COMPLETE_LOCAL_SHELLS.md::## 3. Uniform cost and direct dense construction"],
  "disposition":["research/FINDINGS.md::## D271 parity-complete local shells and uniform dense supply"],
  "navigation":["handoffs/CODEX-20261130-d271-parity-shells.md"],"supersedes":[]
}
```

## D272 support-separated sparse supply and named selection

**Director-accepted at exact scope.** A real marked bridge allows exact sparse low and high insertions whose auxiliary counts are borne by supporting roles. Componentwise budgets and actual binary span give an explicit sufficient construction. For either complete roster, isolated sparse roles of quota at most Q and support quotas at least 57+2Q suffice under the exact moment. A parity-adaptive selector with disjoint adjacent free-pair windows supplies all physical parities when s_s≤C_s, s_L+s_R≤W(h), and both flanks support. An alternate preservation marking supplies sparse flanks in the two stated exception classes. General sparse positivity remains open. [Director acceptance](../evidence/validation/D273_SHARED_ROW_PARITY/D272_ACCEPTANCE.md).

```lcl-capability
{
  "schema":1,"id":"K-D272-SEPARATED-SPARSE-SUPPLY","investigations":["D272"],"kind":"standalone-supplier","status":"accepted",
  "title":"Support-separated sparse allocation with physical parity selection",
  "aliases":["sparse holes","support budget","neutral splice","parity-adaptive whole-pair selector","sparse flank"],
  "mechanism":"Exact sparse-count blocks, support-only marked bridge, restricted binary basis and independent residual loops.",
  "input":"Moment-admitted separated sparse roles with quota at most Q and supporting quotas 57+2Q, or the exact componentwise budget, actual marks and generator span.",
  "topology":"Both complete D268 rosters and the stated registered named physical selector, h at least ten.",
  "domain":"Isolated shifted indices at separation at least five. Named windows allow unbounded count with height. A separate preservation mark admits the exact sparse flank exception domains.",
  "ports":"Actual whole same-side pairs, compulsory ports and fixed flank identities with literal reversal.",
  "resources":"Both exact tagged slot inventories, actual marked frontier, and componentwise quota accounting.",
  "output":"Exact ordinary allocation, original reconstruction and literal reversal in the named count domain.",
  "exclusion":"No automatic returning interface. Crowded, neutral-deficient and unsupplied sparse geometries remain open.",
  "dependencies":["K-D268-ADAPTIVE-PARITY-SKELETON","K-D270-INDEPENDENT-SHELLS","K-D271-DENSE-QUOTA-SUPPLY"],"compatibility":[],
  "primary":["research/D272_SUPPORT_SEPARATED_ALLOCATION.md::## 1. Exact block insertion and support budget","research/D272_SUPPORT_SEPARATED_ALLOCATION.md::## 3. Physical selection for every parity pattern in the count domain"],
  "disposition":["research/FINDINGS.md::## D272 support-separated sparse supply and named selection"],
  "navigation":["handoffs/CODEX-20261130-d272-support-separated.md"],"supersedes":[]
}
```

## D272 compatible isolated endpoint subdomains

**Director-accepted at exact scope.** For the specified g6 exchange source H5 can be sparse up to Q with support 57+Q under the anchored moment. Canonical widths 4–7 admit sparse H_a up to Q with support 34+7(Q−1) under their exact parity conditions. Real D267 packets compose under lawful physical assignments with independent operands and indexed replacements. [Director acceptance](../evidence/validation/D273_SHARED_ROW_PARITY/D272_ACCEPTANCE.md).

```lcl-capability
{
  "schema":1,"id":"K-D272-COMPATIBLE-SPARSE-ENDPOINTS","investigations":["D272"],"kind":"extension-supplier","status":"accepted",
  "title":"Compatible sparse high endpoint in an anchored core and canonical cap",
  "aliases":["sparse H5","sparse cap endpoint","conditioned D267 return","designated replacements"],
  "mechanism":"Remove endpoint bridge load on the sparse high and use a supported triangle followed by residual parity correction.",
  "input":"Exact selected source and cap roles, independent packet operands, anchored moment and canonical cap parities.",
  "topology":"g6 source mark (x,z)=(2,0) and canonical cap widths a=4 through 7.",
  "domain":"H5 sparse in source with support 57+Q, H_a sparse in cap with support 34+7(Q−1).",
  "ports":"Both S2 anchors and inherited named replacements, actual packet ports and literal reversal.",
  "resources":"Independent exact raw and reflected palettes and both designated identities.",
  "output":"Independently supplied components with exact conditional D267 reconstruction.",
  "exclusion":"Other sparse core/cap rosters, odd fresh-total canonical caps and universal compatible selection remain open.",
  "dependencies":["K-D267-ADAPTIVE-EVEN-RETURN","K-D271-DENSE-COMPATIBLE-SELECTOR","K-D272-SEPARATED-SPARSE-SUPPLY"],"compatibility":[],
  "primary":["research/D272_SUPPORT_SEPARATED_ALLOCATION.md::## 4. Compatible applications"],
  "disposition":["research/FINDINGS.md::## D272 compatible isolated endpoint subdomains"],
  "navigation":["handoffs/CODEX-20261130-d272-support-separated.md"],"supersedes":[]
}
```

## D273 exact odd-width shared-row transfer

**Director-accepted at exact scope.** In a lawful parity-admitted D268 exchange placement of odd width, shared rows split into two complete bipartite parity components. An abstract correction exists. A simultaneous usable set has distinct sum and difference projections. Any collision-free degree-parity set reduces to a forest and admits positive odd quotas by orienting away from roots. Actual transfer requires independently supplied complete donor rows at all prescribed outgoing pins, and restores the exact original names and reversal. Neutral L3 shell growth preserves those pins. [Proof](D273_SIMULTANEOUS_SHARED_ROW_PARITY.md) · [Acceptance](../evidence/validation/D274_JOINT_ROW_PARITY/D273_ACCEPTANCE.md).

```lcl-capability
{
  "schema":1,"id":"K-D273-SHARED-ROW-PARITY-TRANSFER","investigations":["D273"],"kind":"conditional-consumer","status":"accepted",
  "title":"Simultaneous shared-row parity transfer from a marked odd donor",
  "aliases":["shared terminal row","difference diagonal","sum diagonal","parity forest","positive odd donor","pinned transfer"],
  "mechanism":"Distinct exact low/high row coincidences implement a capacitated directed parity correction while preserving both raw palettes.",
  "input":"Lawful parity-admitted odd-width D268 exchange placement, collision-free oriented parity correction, and independent odd donor with all outgoing row pins.",
  "topology":"Registered four-section originals with h at least ten, actual flanks and same-side whole pairs.",
  "domain":"Odd F, registered exchange placement. Selector and marked-donor obligations are explicit.",
  "ports":"Every pinned row is bound to its actual original recipient terminal before labels.",
  "resources":"Both complete raw permutations and exact selected sum/difference coordinates.",
  "output":"Original ordinary graceful labeling and literal reversal. Neutral L3 growth retains all pins.",
  "exclusion":"No ordinary-to-pinned implication, universal collision-free selector, even-width result or D267 return follows.",
  "dependencies":["K-D268-ADAPTIVE-PARITY-SKELETON","K-D270-INDEPENDENT-SHELLS"],"compatibility":[],
  "primary":["research/D273_SIMULTANEOUS_SHARED_ROW_PARITY.md::## 3. Pinned donor theorem, actual original and lift"],
  "disposition":["research/FINDINGS.md::## D273 exact odd-width shared-row transfer"],
  "navigation":["handoffs/CODEX-20261130-d273-shared-row-parity.md"],"supersedes":[]
}
```

## D273 independent A and B pinned donor rays

**Director-accepted at exact scope.** Exact hand-derived 21- and 25-row donors supply the frozen A and B originals with their prescribed two and four arrows, respectively. With other quotas unchanged, the literal neutral lift raises the actual left interior index 4 by any nonnegative even amount and yields both ordinary named rays with the same transfer identities. The minimum A target is already ordinary by D268. [Literal tables](D273_SIMULTANEOUS_SHARED_ROW_PARITY.md#4-frozen-cases-and-literal-supply) · [Acceptance](../evidence/validation/D274_JOINT_ROW_PARITY/D273_ACCEPTANCE.md).

```lcl-capability
{
  "schema":1,"id":"K-D273-PINNED-A-B-RAYS","investigations":["D273"],"kind":"standalone-supplier","status":"accepted",
  "title":"Independent marked odd donor supply for the D273 A and B rays",
  "aliases":["fixed A B pins","L3 neutral growth","two even flanks","crowded sparse mixed donor"],
  "mechanism":"Literal simultaneous pinned donor permutations followed by an arbitrary number of neutral outer pairs.",
  "input":"The exact A or B named profile with arbitrary nonnegative even increments only at the actual left interior index 4.",
  "topology":"h ten, left eight right nine, exchange x two and y eight.",
  "domain":"Two independent infinite magnitude rays. Only their bases were executed in fixed verification.",
  "ports":"Two outgoing pins for A and four for B, with exact original receiver identities and both actual flanks.",
  "resources":"Full named label bijections, both raw palettes, jointly preserved original and folded differences.",
  "output":"Ordinary original and reversal, with exact independent simultaneous marked donors.",
  "exclusion":"No arbitrary multiquota donor claim, mandatory pairing or returning kernel promise.",
  "dependencies":["K-D273-SHARED-ROW-PARITY-TRANSFER"],"compatibility":[],
  "primary":["research/D273_SIMULTANEOUS_SHARED_ROW_PARITY.md::## 4. Frozen cases and literal supply"],
  "disposition":["research/FINDINGS.md::## D273 independent A and B pinned donor rays"],
  "navigation":["handoffs/CODEX-20261130-d273-shared-row-parity.md"],"supersedes":[]
}
```

## D271 compatible dense exchange core and cap

**Director-accepted at exact scope.** Across the four exchange source rosters, demands at least 57 and the exact source moment suffice, with both actual index-zero anchors. A canonical cap at widths 4–7 with fresh demands at least 34 is supplied exactly when the even fresh total and two stated cap parities hold. The finite actual-side selector with independent D267 return operands gives exact conditional compatible reconstruction.

```lcl-capability
{
  "schema":1,"id":"K-D271-DENSE-COMPATIBLE-SELECTOR","investigations":["D271"],"kind":"extension-supplier","status":"accepted",
  "title":"Dense anchored source and cap parity selector",
  "aliases":["canonical cap parity","S2","dense compatible reconstruction","actual restoration names"],
  "mechanism":"Parity basis in the exact source and cap bridges, independent diagonal seed and literal D267 carry.",
  "input":"Lawful actual role assignment, moment-admitted source quotas at least 57, canonical even-total cap quotas at least 34 satisfying both additional parities, and independently supplied packet operands.",
  "topology":"Four reduced exchange topologies at heights 10–13, and admitted restored originals and reversals.",
  "domain":"Canonical dense core/cap choice with exact parity tests and physical side capacities.",
  "ports":"Both actual index-zero designations, inherited cap replacements and both exterior hosts.",
  "resources":"Exact dual tagged vacancies and exact ordinary carry tuples on the actual log.",
  "output":"Complete ordinary original and reversal with compatible named D267 reconstruction when the selector succeeds.",
  "exclusion":"No ordinary exclusion from odd cap total, small-source exceptional bands or a failed placement. Sparse coverage remains separate.",
  "dependencies":["K-D267-ADAPTIVE-EVEN-RETURN","K-D268-EXCHANGE-RETURN-PORTS","K-D270-INDEPENDENT-SHELLS","K-D271-DENSE-QUOTA-SUPPLY"],"compatibility":[],
  "primary":["research/D271_PARITY_COMPLETE_LOCAL_SHELLS.md::## 4. Compatible dense sources and caps"],
  "disposition":["research/FINDINGS.md::## D271 compatible dense exchange core and cap"],
  "navigation":["handoffs/CODEX-20261130-d271-parity-shells.md"],"supersedes":[]
}
```

## D274 odd-width joint parity correction and shell budgets

**Director-accepted at exact scope.** At a parity-admitted D268 exchange placement with odd F, at most four opposite-type shared arrows suffice at the abstract count level. Active midpoint pairs handle the remaining even-demand roles with positive odd donor counts. Exact simultaneous pin packing and marked donor completion are separate conditions. A sufficiently budgeted returning bridge manufactures midpoint pins at cost 2(t+1) per donor block of gap t. [Primary proof](D274_JOINT_ROW_PARITY.md) · [Director acceptance](../evidence/validation/D275_MIXED_PACKETS/D274_ACCEPTANCE.md) · [Separate reviews](../evidence/validation/D274_JOINT_ROW_PARITY/REVIEWS_AND_ACCOUNTING.md)

```lcl-capability
{
  "schema":1,"id":"K-D274-JOINT-PARITY-CORRECTION","investigations":["D274"],"kind":"conditional-consumer","status":"accepted",
  "title":"Odd-width midpoint exchanges and bounded shared-row correction",
  "aliases":["same-type swap","constant singleton budget","simultaneous donor","midpoint pin manufacture"],
  "mechanism":"Pair even-demand endpoints at active same-type midpoints, orient a small shared forest, and transpose the reserved donor outputs. Returning shell loop runs can furnish individual gap pins.",
  "input":"Parity-admitted odd F, a lawful exchange placement, disjoint exact pins and an independently supplied donor, or the stated seed and componentwise bridge budgets.",
  "topology":"Registered D268 exchange geometry at h at least 10.",
  "domain":"Abstract odd-count correction and exact ordinary reconstruction whenever simultaneous supply holds.",
  "ports":"Actual same-type midpoint and recipient roles; at most four opposite-type singleton arrows in the abstract selector.",
  "resources":"Both raw palettes, complete remaining per-host counts and actual recipient terminal names.",
  "output":"Exact named original and reversal from a complete witness; conditional outer-shell manufacture of midpoint pins.",
  "exclusion":"Abstract counts do not resolve joint collisions or sparse donor supply. No D267-compatible claim or ordinary exclusion.",
  "dependencies":["K-D273-SHARED-ROW-PARITY-TRANSFER","K-D270-INDEPENDENT-SHELLS","K-D271-DENSE-QUOTA-SUPPLY"],"compatibility":[],
  "primary":["research/D274_JOINT_ROW_PARITY.md::## 2. Abstract correction with at most four shared rows","research/D274_JOINT_ROW_PARITY.md::## 3. Simultaneous resources and exact named transfer","research/D274_JOINT_ROW_PARITY.md::## 4. Constructive shell route above an exact cost vector"],
  "disposition":["research/FINDINGS.md::## D274 odd-width joint parity correction and shell budgets"],
  "navigation":["handoffs/CODEX-20261130-d274-joint-row-parity.md"],"supersedes":[]
}
```

## D274 shell-B and C literal donors and ordinary rays

**Director-accepted at exact scope.** Hand-supplied 27- and 31-row donors pass exact named reconstruction. C uses five midpoint blocks and one shared row on the previously obstructed singleton-only placement. Neutral L3 growth and lawful full pair relocation at h=10 give two exact ordinary rays. Six protected checker calls passed and the separate archive audit checked all actual, folded and donor differences. Zero science. [Literal proof](D274_JOINT_ROW_PARITY.md#5-literal-fixed-operands-and-scope) · [Evidence](../evidence/validation/D274_JOINT_ROW_PARITY/REVIEWS_AND_ACCOUNTING.md)

```lcl-capability
{
  "schema":1,"id":"K-D274-LITERAL-JOINT-DONOR-RAYS","investigations":["D274"],"kind":"standalone-supplier","status":"accepted",
  "title":"Shell-B and C joint donors with neutral L3 magnitude lift",
  "aliases":["shell-B","C all-low discriminator","31-row joint donor","ordinary h=10 rays"],
  "mechanism":"One exact neutral shell on retained D273 B, and one new literal simultaneous donor for C. Translate all old rows under further neutral L3 outer shells.",
  "input":"Either exact role vector of D274 §5, with any independent even increment at actual L3.",
  "topology":"h=10, x=2, y=8, every lawful whole-pair side relocation of the exact role quotas and literal reversal.",
  "domain":"Two exact ordinary positive mixed-quota rays and their lawful physical role placements.",
  "ports":"Compulsory L2,L8 flanks, left H2,L6, right H8,L11,L12; six movable whole pairs.",
  "resources":"Two complete ranked palettes; 17 exact named terminal edits across the two fixed cases.",
  "output":"Independently supplied ordinary graceful labelings at every quota and placement in these rays.",
  "exclusion":"No arbitrary magnitude extension at another role, arbitrary parity classification, or returning-packet claim.",
  "dependencies":["K-D274-JOINT-PARITY-CORRECTION","K-D273-PINNED-A-B-RAYS"],"compatibility":[],
  "primary":["research/D274_JOINT_ROW_PARITY.md::## 5. Literal fixed operands and scope"],
  "disposition":["research/FINDINGS.md::## D274 shell-B and C literal donors and ordinary rays"],
  "navigation":["handoffs/CODEX-20261130-d274-joint-row-parity.md"],"supersedes":[]
}
```

## D275 canonical dense mixed return

**Director-accepted at exact scope.** The corrected post-anchor palette has even total, high parity and signed moment. Two low rotations and three high triangles span its binary kernel. Exact marked bridges and per-role costs give independent returning supply at all canonical-admitted quotas at least six. The fixed dense original verifies the one-seed route, while the six-bound also uses two independently supplied sparse seeds.

```lcl-capability
{
  "schema":1,"id":"K-D275-DENSE-MIXED-RETURN","investigations":["D275"],"kind":"extension-supplier","status":"accepted",
  "title":"Independent dense mixed-parity width-four return",
  "aliases":["canonical S2 packet","six-bound","parity basis","two inherited replacements"],
  "mechanism":"Exact repaired seed and opposite-type frontier bridge, binary parity blocks and independent even loops.",
  "input":"Four actual pairs placed at offsets 1–4, canonical-admitted positive quotas at least six or an exact componentwise budget, and incoming S2 width F at least nine.",
  "topology":"Width-four returning packet in the D267 exchange geometry.",
  "domain":"Every canonical admitted vector within the proved thresholds, with independently arbitrary magnitudes.",
  "ports":"Incoming L3,L4 index-zero identities return at L7,L8; new L3,L4 designations remain fresh.",
  "resources":"Two exact tagged post-anchor vacancy alphabets and returning shift states.",
  "output":"Complete mixed-parity packet and both exact S2 anchors.",
  "exclusion":"No uniform claim below stated budget, universal physical grouping or unrestricted lobster supply.",
  "dependencies":["K-D267-ADAPTIVE-EVEN-RETURN","K-D271-DENSE-QUOTA-SUPPLY"],"compatibility":[],
  "primary":["research/D275_MIXED_RETURNING_PACKETS.md::## 1. Exact post-anchor vacancies and parity","research/D275_MIXED_RETURNING_PACKETS.md::## 2. Returning marks and dense independent supply"],
  "disposition":["research/FINDINGS.md::## D275 canonical dense mixed return"],
  "navigation":["handoffs/CODEX-20261130-d275-mixed-packets.md"],"supersedes":[]
}
```

## D275 sparse pair rays and exact first-growth slice

**Director-accepted at exact scope.** All four selected physical types have independent minimum supply and any one actual pair may vary by two independent even surpluses over the common parity baseline. The bounded slice has 120 positives, including 27 symbolic, and 114 scoped restrictions. The n=6 nonuniform surgery gives new S−1 supply from its exact quasi-prefix. Joint marked normalization is sufficient but unevaluated outside the proved results.

```lcl-capability
{
  "schema":1,"id":"K-D275-SPARSE-PAIR-RAYS","investigations":["D275"],"kind":"extension-supplier","status":"accepted",
  "title":"Sparse one-pair independent magnitude rays",
  "aliases":["four parity types","first elevation","6,630 conditional clamp keys","n6 boundary surgery"],
  "mechanism":"A witnessed genuine cut serves both roles at its offset; apply two independent even lifts and a final common increase.",
  "input":"Four actual pairs of a listed physical parity type, all but one at a common shifted parity baseline; two independently varying surpluses in the distinguished pair.",
  "topology":"Actual same-side whole pairs with lawful numerical placement in the width-four packet.",
  "domain":"All four listed pair types on the one-distinguished-pair ray, plus exact supplemental marked cones.",
  "ports":"Same incoming S2 anchors and two named replacements as the dense supplier.",
  "resources":"Archived tagged witnesses, exact true marks, original/reversal checks and common D230 increase.",
  "output":"Independent compatible mixed packet supply for the exact sparse rays.",
  "exclusion":"The science slice is not a traversal of the joint clamp registry. Arbitrary other sparse combinations stay open.",
  "dependencies":["K-D275-DENSE-MIXED-RETURN","K-D267-ADAPTIVE-EVEN-RETURN"],"compatibility":[],
  "primary":["research/D275_MIXED_RETURNING_PACKETS.md::## 3. Sparse normalization, short masks and structural rays","research/D275_MIXED_RETURNING_PACKETS.md::### One arbitrarily varying whole pair"],
  "disposition":["research/FINDINGS.md::## D275 sparse pair rays and exact first-growth slice"],
  "navigation":["handoffs/CODEX-20261130-d275-mixed-packets.md"],"supersedes":[]
}
```

## D275 exact physical parity-defect deletion

**Director-accepted at exact scope.** For odd flanks, if actual same-side groups fit capacities and contain all even interiors with independent returning supply, delete the groups and supply the actual registered odd remainder at height at least ten. Reverse the exact logs before the chosen cap. In particular E=8k+4 admits the specified OO OO EE EE mixed group where the magnitude supplier applies. Four-/six-even groups and mixed pairs extend the exact side-count condition.

```lcl-capability
{
  "schema":1,"id":"K-D275-PARITY-DEFECT-DELETION","investigations":["D275"],"kind":"reduction","status":"accepted",
  "title":"Parity-defect deletion and named odd-remainder reconstruction",
  "aliases":["MT-06","MT-07","8k+4 even branches","odd remainder","six-even packet"],
  "mechanism":"Cover every even actual name by disjoint independently supplied groups of four same-side pairs, then restore the reversed log before the cap.",
  "input":"Odd flanks, exact side counts and capacity, fully supplied packet magnitudes and a registered all-odd remainder at height at least ten.",
  "topology":"Registered four-section mixed originals with exact log and literal reversal.",
  "domain":"Any such supported even/mixed group partition, including the stated 8k+4 and six-even variants.",
  "ports":"Actual branch identities, inherited terminal-zero identities, both exterior names and all index carries.",
  "resources":"D266 independent odd supply, D267 exact transport and D275 independent mixed operands.",
  "output":"Complete graceful named original and reversal on the proved domain.",
  "exclusion":"No automatic coverage at even flanks or unsupplied grouping or magnitude patterns.",
  "dependencies":["K-D266-COMPLETE-REGISTERED-ODD-RESIDUES","K-D267-MIXED-PARITY-REDUCTION","K-D275-DENSE-MIXED-RETURN","K-D275-SPARSE-PAIR-RAYS"],"compatibility":[],
  "primary":["research/D275_MIXED_RETURNING_PACKETS.md::## 5. Physical parity-defect deletion and scope"],
  "disposition":["research/FINDINGS.md::## D275 exact physical parity-defect deletion"],
  "navigation":["handoffs/CODEX-20261130-d275-mixed-packets.md"],"supersedes":[]
}
```

## D276 complete adaptive mixed-packet magnitudes

**Director accepted.** Every actual four-pair set of types OO OO EE EE, OO EE OE OE, OE OE OE OE and EE EE OE OE has an independent compatible width-four return at arbitrary positive magnitudes, preserving its actual pairs and sides. Of 217 physical words, 213 jointly marked suppliers lift from the exact common-depressed basis. The other four have exact alternate growth constructions. All 6,630 ordered registrations have scoped dispositions, with zero incomplete or physically excluded types.

```lcl-capability
{
  "schema":1,"id":"K-D276-FOUR-TYPE-ALL-MAGNITUDES","investigations":["D276"],"kind":"extension-supplier","status":"accepted",
  "title":"Complete adaptive physical mixed-packet magnitude supply",
  "aliases":["217 physical patterns","joint marks","common depression","two-host alternate reservoir","one packet four same-side pairs"],
  "mechanism":"Exact parity clamp and physical placement, independent loop lifts on joint cuts, or exact alternate growth for the four wholly absent marked patterns.",
  "input":"Incoming S2 width F at least nine and four prescribed same-side pairs in one of the four selected physical parity types with positive quotas.",
  "topology":"Adaptive width-four returning packet preserving each whole pair and its actual side.",
  "domain":"All positive magnitudes for these four physical types.",
  "ports":"Both inherited index-zero L7/L8 replacements and both new S2 anchor identities.",
  "resources":"Verified joint cut and row-cover witnesses, exact short unmarked returns, independent and common growth.",
  "output":"Complete independently supplied named compatible return at the actual magnitudes.",
  "exclusion":"No fixed-ordered-placement completeness, universal two-even group, even-flank or arbitrary mixed-kernel supply.",
  "dependencies":["K-D275-DENSE-MIXED-RETURN","K-D275-SPARSE-PAIR-RAYS","K-D267-ADAPTIVE-EVEN-RETURN"],"compatibility":[],
  "primary":["research/D276_ADAPTIVE_MIXED_PACKET_MAGNITUDES.md::## 1. Exact physical normalization and magnitude lift","research/D276_ADAPTIVE_MIXED_PACKET_MAGNITUDES.md::## 4. Exact alternate supply for the four excluded physical words","research/D276_ADAPTIVE_MIXED_PACKET_MAGNITUDES.md::## 6. Complete physical coverage and exact ordered dispositions"],
  "disposition":["research/FINDINGS.md::## D276 complete adaptive mixed-packet magnitudes"],
  "navigation":["evidence/validation/D277_PARITY_FLEXIBLE_EXTERIOR/D276_ACCEPTANCE.md","handoffs/CODEX-20261130-d276-adaptive-mixed-packets.md"],"supersedes":[]
}
```

## D276 exact grouping criterion and physical reconstruction

**Director accepted.** The five available packet count vectors characterize exact grouping at the selected EE/OE/OO totals. With actual side capacities, odd flanks and a registered all-odd remainder of height at least ten, it gives named parity-defect deletion and reverse restoration without magnitude restrictions on the four mixed group types.

```lcl-capability
{
  "schema":1,"id":"K-D276-PACKET-COUNT-GROUPING","investigations":["D276"],"kind":"reduction","status":"accepted",
  "title":"Exact grouping of selected pairs into supplied defect packets",
  "aliases":["MT-06 and MT-07","packet count equations","all-odd remainder","mod-8 defect counts"],
  "mechanism":"Select actual even and odd names under side-local pair counts, solve five exact count vectors, and reverse the selected named return log.",
  "input":"Actual pairs satisfying side capacities and all even-name coverage, grouping under the available menu, odd flanks and independently supplied odd remainder at height at least ten.",
  "topology":"Registered positive four-section mixed originals and their literal reversals.",
  "domain":"All magnitudes of the four specified mixed packet types and adaptive D267 all-even groups in an admissible partition.",
  "ports":"Every original name, exact inherited and fresh index-zero designations, selected cap and actual exterior incidences.",
  "resources":"D266 odd remainder, D267 joins and D276 independent mixed operands.",
  "output":"Exact original graceful reconstruction and literal reversal.",
  "exclusion":"No arbitrary two-even packet or unsupported actual grouping, even flank, nonregistered shape or arbitrary mixed kernel.",
  "dependencies":["K-D276-FOUR-TYPE-ALL-MAGNITUDES","K-D266-COMPLETE-REGISTERED-ODD-RESIDUES","K-D267-MIXED-PARITY-REDUCTION"],"compatibility":[],
  "primary":["research/D276_ADAPTIVE_MIXED_PACKET_MAGNITUDES.md::## 7. Physical grouping and exact named deletion"],
  "disposition":["research/FINDINGS.md::## D276 exact grouping criterion and physical reconstruction"],
  "navigation":["evidence/validation/D277_PARITY_FLEXIBLE_EXTERIOR/D276_ACCEPTANCE.md","handoffs/CODEX-20261130-d276-adaptive-mixed-packets.md"],"supersedes":[]
}
```

## D277 parity-flexible compatible odd-interior remainder

**Director accepted.** At every registered h≥10 all positive odd interior quotas and positive odd left flank are supplied with arbitrary positive right exterior. Exact skew and closed-middle parity completion retain actual anchors, both palettes, every named restoration and literal reversal. All ten registered g5 bases are symbolic positives. No scientific release.

```lcl-capability
{
  "schema": 1,
  "investigations": [
    "D277"
  ],
  "status": "accepted",
  "compatibility": [],
  "disposition": [
    "research/FINDINGS.md::## D277 parity-flexible compatible odd-interior remainder"
  ],
  "navigation": [
    "evidence/validation/D278_TERMINAL_DEFECT_ABSORPTION/D277_ACCEPTANCE.md",
    "handoffs/CODEX-20261130-d277-parity-flexible-exterior.md"
  ],
  "supersedes": [],
  "id": "K-D277-PARITY-FLEXIBLE-ODD-REMAINDER",
  "kind": "extension-supplier",
  "title": "Compatible odd-interior kernels with arbitrary right exterior",
  "aliases": [
    "parity-free raw skew",
    "even right exterior",
    "common-seven even base",
    "333 terminal gap",
    "even closed g6 midpoint"
  ],
  "mechanism": "Raw gap and combined shared gap, projected midpoint permutations, exceptional paths and cycles, adaptive D266 core and cap selection.",
  "input": "Registered positive four-section original with odd interior quotas, odd left flank and arbitrary positive right flank.",
  "topology": "All registered heights h≥10, even-left odd-right split, and literal reversal.",
  "domain": "All four reduced residues and their exact D236 named restoration logs.",
  "ports": "Both inherited S2 names, shifted singleton and flank roles, both terminal-zero replacement indices.",
  "resources": "Both full raw palettes and parity-independent tagged vacancies.",
  "output": "Independent compatible source and exact ordinary labeling of the supplied actual original.",
  "exclusion": "Even left flank on the even-count side, unsupplied mixed kernels, and arbitrary lobster geometry remain separate.",
  "dependencies": [
    "K-D266-COMPLETE-REGISTERED-ODD-RESIDUES",
    "K-D267-MIXED-PARITY-REDUCTION"
  ],
  "primary": [
    "research/D277_PARITY_FLEXIBLE_EXTERIOR.md::## 1. Skew insertion and its exact limits",
    "research/D277_PARITY_FLEXIBLE_EXTERIOR.md::## 2. Independent g6 sources and the first three reduced heights",
    "research/D277_PARITY_FLEXIBLE_EXTERIOR.md::## 3. Independent g5 common-seven supplier",
    "research/D277_PARITY_FLEXIBLE_EXTERIOR.md::## 4. Arbitrary right-singleton continuation and all h*=13 splits",
    "research/D277_PARITY_FLEXIBLE_EXTERIOR.md::## 5. Exact all-height reconstruction"
  ]
}
```

## D277 exact side-count criterion for parity-defect deletion

**Director accepted.** D276's five-vector menu admits the exact stated count test on chosen actual side capacities. When the actual remainder is registered at height at least ten with all interiors odd, the new right-flank supplier and reverse log give exact mixed-interior reconstruction.

```lcl-capability
{
  "schema": 1,
  "investigations": [
    "D277"
  ],
  "status": "accepted",
  "compatibility": [],
  "disposition": [
    "research/FINDINGS.md::## D277 exact side-count criterion for parity-defect deletion"
  ],
  "navigation": [
    "evidence/validation/D278_TERMINAL_DEFECT_ABSORPTION/D277_ACCEPTANCE.md",
    "handoffs/CODEX-20261130-d277-parity-flexible-exterior.md"
  ],
  "supersedes": [],
  "id": "K-D277-PARITY-FLEXIBLE-DEFECT-DELETION",
  "kind": "reduction",
  "title": "Defect deletion with arbitrary positive right flank",
  "aliases": [
    "five-vector menu",
    "paired side capacity",
    "simplified defect grouping",
    "even right flank"
  ],
  "mechanism": "Choose side-local mixed pairs using parity and minimum inventory, group exact whole pairs and re-pair actual all-even sets locally.",
  "input": "Actual even branches of total E=2d, selected side pair counts and available names, odd left flank, positive right flank.",
  "topology": "Named registered four-section originals with a registered odd-interior remainder.",
  "domain": "Exact five-vector menu, 2g≤d≤4g, side capacity bounds, and summed local mixed capacity at least two when d is odd.",
  "ports": "The same actual pairs and terminal indices in the selected reverse log.",
  "resources": "D267 all-even, D276 four mixed suppliers, D277 independent remainder.",
  "output": "Compatible restoration and ordinary original/reversal gracefulness on the declared selected grouping.",
  "exclusion": "No unrestricted even-left, odd-total defect, universal two-even or arbitrary mixed-kernel claim.",
  "dependencies": [
    "K-D276-PACKET-COUNT-GROUPING",
    "K-D277-PARITY-FLEXIBLE-ODD-REMAINDER"
  ],
  "primary": [
    "research/D277_PARITY_FLEXIBLE_EXTERIOR.md::## 6. Exact simplified defect grouping"
  ]
}
```

## D278 exact sparse unit-high and two-even cap suppliers

**Director accepted.** The indexed pre-anchor terminal cap has exact canonical unit-high criterion 2q(L1)+q(L2)−q(L4)≤6 when L1,L3 are positive odd and L2,L4 positive even. Standard six-unit even-flank supply is exact at Q=2; alternate six-unit supply is exact at p≤Q+4. The quantified standard odd-flank route selects two even interior magnitudes into distinct free pairs under the stated odd companion premises.

```lcl-capability
{
  "schema": 1,
  "investigations": [
    "D278"
  ],
  "status": "accepted",
  "compatibility": [],
  "disposition": [
    "research/FINDINGS.md::## D278 exact sparse unit-high and two-even cap suppliers"
  ],
  "navigation": [
    "evidence/validation/D279_TWO_AXIS_SKEW/D278_ACCEPTANCE.md",
    "handoffs/CODEX-20261130-d278-terminal-defect-absorption.md"
  ],
  "supersedes": [],
  "id": "K-D278-UNIT-HIGH-TWO-EVEN-CAPS",
  "kind": "extension-supplier",
  "title": "Exact sparse two-even caps without outgoing pins",
  "aliases": [
    "clipped lower moment",
    "alternate even flank",
    "standard two free even lows",
    "same-side parity defects"
  ],
  "mechanism": "Exact reflected permutations, clipped lower-cut moment, neutral and joint projected shells.",
  "input": "Indexed old source F≥9 at a compatible exchange marking, actual positive fresh quotas, and two inherited replacements.",
  "topology": "Width-four final cap with a distinguished actual left flank pair.",
  "domain": "Exact displayed unit-high numerical rosters, the standard six-unit neutral cone, and stated common-background and placement extensions.",
  "ports": "Both old index-zero identities and actual cap roles, with no outgoing pin.",
  "resources": "Exact two tagged vacancy alphabets and their projected outer complements.",
  "output": "Independently supplied final cap at all positive permitted magnitudes.",
  "exclusion": "Separate incoming-core supply and ordinary positivity outside the stated architectures.",
  "dependencies": [
    "K-D277-PARITY-FLEXIBLE-ODD-REMAINDER"
  ],
  "primary": [
    "research/D278_PARITY_ADAPTIVE_TERMINAL_CAP.md::## 1. Exact two-tag resource transport",
    "research/D278_PARITY_ADAPTIVE_TERMINAL_CAP.md::## 2. A sharp sparse obstruction and quantified suppliers"
  ]
}
```

## D278 lifted physical-arm registry and selected defect deletion

**Director accepted.** The bounded normalized physical registry supplies 140/153 standard and 93/95 alternate words with exact whole-word magnitude lifts. For an actual selected cap and independently supplied core, the side-count predicate and accepted D267/D276/D277 logs yield ordinary original and reversal after absorbing one or two last even interior names.

```lcl-capability
{
  "schema": 1,
  "investigations": [
    "D278"
  ],
  "status": "accepted",
  "compatibility": [],
  "disposition": [
    "research/FINDINGS.md::## D278 lifted physical-arm registry and selected defect deletion"
  ],
  "navigation": [
    "evidence/validation/D279_TWO_AXIS_SKEW/D278_ACCEPTANCE.md",
    "handoffs/CODEX-20261130-d278-terminal-defect-absorption.md"
  ],
  "supersedes": [],
  "id": "K-D278-TWO-EVEN-CAP-PHYSICAL-CROSSWALK",
  "kind": "reduction",
  "title": "Lifted two-even cap registry and compatible physical placement",
  "aliases": [
    "233 supplied physical arms",
    "153 standard keys",
    "95 alternate keys",
    "last parity defects"
  ],
  "mechanism": "Distinguished actual flank-pair normalization, joint exact cut growth or quantified alternate lift, then reverse selected log and terminal cap.",
  "input": "Actual side counts and names, a supported two-even cap placement and independently supplied incoming core.",
  "topology": "Registered exchange four-section originals whose actual reserved inventory admits the named supplier.",
  "domain": "140 standard and 93 alternate normalized words plus exact independent sparse cones.",
  "ports": "Chosen whole same-side pairs, actual reserves and two inherited index-zero replacements.",
  "resources": "D244/D243 cap marks and shells, D267/D276 packets, D277/D268 exact source interfaces.",
  "output": "Full exact ordinary original and literal reversal on the stated conditionally selected family.",
  "exclusion": "Thirteen standard and two alternate whole-word normalization gaps, other incoming cores, odd-total caps and arbitrary parity/geometry remain separate.",
  "dependencies": [
    "K-D278-UNIT-HIGH-TWO-EVEN-CAPS",
    "K-D276-PACKET-COUNT-GROUPING",
    "K-D277-PARITY-FLEXIBLE-DEFECT-DELETION"
  ],
  "primary": [
    "research/D278_PARITY_ADAPTIVE_TERMINAL_CAP.md::## 3. Exact cap normalization and finite scope",
    "research/D278_PARITY_ADAPTIVE_TERMINAL_CAP.md::## 4. Actual named selection, reconstruction and limits",
    "research/D278_PARITY_ADAPTIVE_TERMINAL_CAP.md::## 5. Bounded positive closure and remaining scope"
  ]
}
```

## D279 parity-changing skew and indexed transport

**Director accepted.** Exact low/high insertions, canonical transport of the skew, and per-parent budgets yield conditional unbounded original supply and odd-total compatible return extensions. The matched named D278 bypass has \(Q=6\), arbitrary positive left flank and unit other demands. D278's marked residuals remain unchanged. The registered source gates supplied 37 exact cuts. [Proof](D279_PARITY_CHANGING_SKEW.md).

```lcl-capability
{
  "schema": 1,
  "investigations": ["D279"],
  "status": "accepted",
  "compatibility": [],
  "disposition": ["research/FINDINGS.md::## D279 parity-changing skew and indexed transport", "evidence/validation/D280_SIGNED_ROUNDING/D279_ACCEPTANCE.md"],
  "navigation": ["handoffs/CODEX-20261130-d279-two-axis-skew.md", "evidence/validation/D279_TWO_AXIS_SKEW/ARCHIVE_AUDIT.json"],
  "supersedes": [],
  "id": "K-D279-TWO-AXIS-SKEW-TRANSPORT",
  "kind": "continuation",
  "title": "Parity-changing skew transport and per-parent reservoir steering",
  "aliases": ["two-axis reservoir", "odd-total fresh return", "genuine raw skew"],
  "mechanism": "Translate two alphabet suffixes, fill their gaps by an identity or reflection, and carry the skew through a supplied canonical even stage.",
  "input": "Independent genuine source skew, actual same-side roles, supplied return or cap, exact per-parent nonnegative growth budgets.",
  "topology": "Registered exchange four-section geometry, all admitted heights and splits under the actual selector.",
  "domain": "Quantified reservoir cones, exact insertion words and odd-fresh-total extensions.",
  "ports": "Exact actual terminal indices, inherited replacements and when returning both new S2 designations.",
  "resources": "Two complete raw permutations, genuine cut, canonical vacancy endpoints and actual fresh index range.",
  "output": "Exact original and reversal or compatible enlarged S2 return.",
  "exclusion": "Unavailable source or reservoir, unsupported noncanonical interfaces, arbitrary mixed kernels and broader spine geometry.",
  "dependencies": [],
  "primary": ["research/D279_PARITY_CHANGING_SKEW.md::## Genuine skew and two-axis insertion", "research/D279_PARITY_CHANGING_SKEW.md::## Canonical transport and odd-fresh supply", "research/D279_PARITY_CHANGING_SKEW.md::## Unbounded physical domains"]
}
```

## D280 signed-rounding carry and sparse defect reconstruction

**Director accepted.** Exact bounded carry and two-palette completion, a one-row returning surgery under a weight-zero mover condition, odd-fresh unbounded growth cones, and wider direct-leaf caps preserve actual parents and terminal indices. All-zero and sole-positive profiles have independent ordinary suppliers. Of 176 keys, 100 fail analytical admission, two have literal supply, 42 have audited scientific certificates and 32 are jointly exhausted. [Proof](D280_SIGNED_ROUNDING_TRANSPORT.md) · [Independent audit](../evidence/validation/D280_SIGNED_ROUNDING/ARCHIVE_AUDIT.json).
```lcl-capability
{
  "schema":1,
  "investigations":["D280"],
  "status":"accepted",
  "compatibility":[],
  "disposition":["research/FINDINGS.md::## D280 signed-rounding carry and sparse defect reconstruction","evidence/validation/D281_SIBLING_INFLATION/D280_ACCEPTANCE.md"],
  "navigation":["handoffs/CODEX-20261130-d280-signed-rounding.md","evidence/validation/D280_SIGNED_ROUNDING/ARCHIVE_AUDIT.json"],
  "supersedes":[],
  "id":"K-D280-SIGNED-CARRY-DEFECT-SUPPLY",
  "kind":"extension-supplier",
  "title":"Bounded signed carry, exact sparse return and direct-leaf cap",
  "aliases":["signed rounding","zero-quota direct leaf","weight-zero mover","odd-total signed return"],
  "mechanism":"Correct inherited endpoint pairs and independently fill both exact complement palettes at the true branch quotas.",
  "input":"Anchored source, bounded corrections, independently supplied residual rows and actual physical assignments.",
  "topology":"Registered exchange geometry, width-four returns and eligible width-four to seven cap rosters.",
  "domain":"Exact carry predicate, literal arbitrary-width input cone, odd-fresh skew growth and explicit wider direct-leaf caps.",
  "ports":"Two indexed inherited replacements, actual terminal parent names and exact outgoing pins when required.",
  "resources":"Exact raw permutations and vacancies, correction bounds, and true skews where growth is invoked.",
  "output":"Compatible signed packet or exact original and reversal with eligible supplied caps.",
  "exclusion":"Unused source configurations or movers, unavailable completion or renewal, broader zero profiles and arbitrary spine words.",
  "dependencies":["K-D279-TWO-AXIS-SKEW-TRANSPORT"],
  "primary":["research/D280_SIGNED_ROUNDING_TRANSPORT.md::## 1. Exact carry and completion","research/D280_SIGNED_ROUNDING_TRANSPORT.md::## 3. Literal surgery, wider caps and unbounded magnitude","research/D280_SIGNED_ROUNDING_TRANSPORT.md::## 4. Physical assignment and direct leaves"]
}
```

## D281 sibling-kernel inflation and compatible connectors

**Director accepted.** Exact rank-preserving growth is the nonnegative integer kernel of strict label-span minus strict pendant-difference rank. Effective finite generators project onto actual sibling quotas. Caterpillar sweeps have simultaneous zero columns. R241 adds the exact connector balance, with explicit coupled D078 witnesses. The full registered study closed 324 antichains and 1,776 masks under the declared pure-group scope. [Proof](D281_SIBLING_KERNEL_INFLATION.md) · [Audit](../evidence/validation/D281_SIBLING_INFLATION/ARCHIVE_AUDIT.json).

```lcl-capability
{
  "schema":1,
  "investigations":["D281"],
  "status":"accepted",
  "compatibility":[],
  "disposition":["research/FINDINGS.md::## D281 sibling-kernel inflation and compatible connectors","evidence/validation/D282_WEIGHTED_BLOCKS/D281_ACCEPTANCE.md"],
  "navigation":["handoffs/CODEX-20261130-d281-sibling-inflation.md","evidence/validation/D281_SIBLING_INFLATION/ARCHIVE_AUDIT.json"],
  "supersedes":[],
  "id":"K-D281-SIBLING-RANK-INFLATION",
  "kind":"reconstruction",
  "title":"Actual sibling compression and rank-preserving integer reconstruction",
  "aliases":["leaf block growth","sibling kernel","zero column","connector balance"],
  "mechanism":"Keep one or two actual representatives per nonempty sibling group, inflate in both ordered palettes and test the exact kernel or compatible port equations.",
  "input":"An independently supplied graceful seed with actual retained parents and named growth demands.",
  "topology":"Any tree for the criterion, caterpillar sweeps and supplied R241 paths for constructive examples.",
  "domain":"Exact rank-inflation monoid, compatible alpha blocks, paired and coupled growth, and full registered small mask antichains.",
  "ports":"Named retained leaf representatives and their actual parents, retained spine and physical R241 ports.",
  "resources":"Both complete rank palettes, actual incidence identities and a connector budget per adjacent block.",
  "output":"Exact graceful expanded named tree when the equations and actual quota identities hold.",
  "exclusion":"Universal pure singleton support fails, and arbitrary independent seed supply and decomposition stay open.",
  "dependencies":[],
  "primary":["research/D281_SIBLING_KERNEL_INFLATION.md::## 1. Exact named rank inflation","research/D281_SIBLING_KERNEL_INFLATION.md::## 2. Effective integer basis and physical compression","research/D281_SIBLING_KERNEL_INFLATION.md::## 5. R241 composition and actual port budgets"]
}
```

## D282 weighted-block reconstruction and adaptive sibling splitting

**Director accepted.** Exact label and difference tiles admit nongraceful unit compression. Coefficient-chain order and affine generators permit simultaneous independent growth from one supplied baseline. All thirteen verified colored templates supply the 75 residual D281 masks. With the 1,701 retained positive masks this supplies all magnitudes on the 324 registered parity-compressed seed families, preserving actual direct leaves, empty sections and reversal. [Proof](D282_WEIGHTED_BLOCK_RECONSTRUCTION.md) · [Independent audit](../evidence/validation/D282_WEIGHTED_BLOCKS/ARCHIVE_AUDIT.json).

```lcl-capability
{
  "schema":1,
  "investigations":["D282"],
  "status":"accepted",
  "compatibility":[],
  "disposition":["research/FINDINGS.md::## D282 weighted-block reconstruction and adaptive sibling splitting","evidence/validation/D283_AFFINE_ATTACHMENTS/D282_ACCEPTANCE.md"],
  "navigation":["handoffs/CODEX-20261130-d282-weighted-blocks.md","evidence/validation/D282_WEIGHTED_BLOCKS/ARCHIVE_AUDIT.json"],
  "supersedes":[],
  "id":"K-D282-WEIGHTED-BLOCK-RECONSTRUCTION",
  "kind":"reconstruction",
  "title":"Ordered weighted leaf blocks and independent sibling splitting",
  "aliases":["weighted block","affine magnitude chamber","sibling split","coefficient chain"],
  "mechanism":"Tile vertex and edge-difference ranges exactly with weighted slots and preserve those equalities through nonnegative integral directions.",
  "input":"A retained tree with actual named sibling slots and a supplied weighted layout or finite chamber certificate.",
  "topology":"General tree criterion and constructive supply on the 324 parity-compressed registered lobster profiles.",
  "domain":"Exact weighted layouts with bounded splits, pure independent growth in each supplied chamber, and the complete registered union.",
  "ports":"Actual retained parents and ordered sibling names.",
  "resources":"Both complete interval palettes, compatible edge order, and actual slot widths and direction vectors.",
  "output":"Exact named graceful original under the proved direction and incidence conditions.",
  "exclusion":"Universal one-slot supply fails even with varying ranks and edge orders. Arbitrary structural supply and compatible decomposition remain open.",
  "dependencies":["K-D281-SIBLING-RANK-INFLATION"],
  "primary":["research/D282_WEIGHTED_BLOCK_RECONSTRUCTION.md::## 1. Exact weighted label and difference blocks","research/D282_WEIGHTED_BLOCK_RECONSTRUCTION.md::## 2. Affine directions and a deterministic order selector","research/D282_WEIGHTED_BLOCK_RECONSTRUCTION.md::## 4. Physical selector and all 324 registered magnitude families"]
}
```

## D283 affine structural attachment and compatible rooted supply

**Director accepted.** Relative-order structural attachment holds exactly when every old span accounts for the preceding new edge widths and every new edge satisfies full affine tiling. This gives exact gap constraints, lawful zero-slot retraction and independent new structure via extreme and selected nonextreme suppliers. A deficit recurrence gives coupled unbounded spine extension. In the registered fixed menu, 115 representatives supply 396 named magnitude chambers. The other 44 representatives are jointly exhausted at their stated interface. [Proof](D283_AFFINE_STRUCTURE_ATTACHMENT.md) · [Dispositions](../evidence/validation/D283_AFFINE_ATTACHMENTS/release-001/science-001/DISPOSITIONS.json).

```lcl-capability
{
  "schema":1,
  "investigations":["D283"],
  "status":"accepted",
  "compatibility":[],
  "disposition":["research/FINDINGS.md::## D283 affine structural attachment and compatible rooted supply","evidence/validation/D284_DORMANT_BANKS/D283_ACCEPTANCE.md"],
  "navigation":["handoffs/CODEX-20261201-d283-affine-attachments.md","evidence/validation/D283_AFFINE_ATTACHMENTS/ARCHIVE_AUDIT.json"],
  "supersedes":[],
  "id":"K-D283-AFFINE-ROOTED-ATTACHMENT",
  "kind":"reconstruction",
  "title":"Affine rooted attachment preserving independently expandable old programs",
  "aliases":["affine structural extension","old gap signatures","zero slot retraction","spine deficit renewal"],
  "mechanism":"Balance fresh widths across the retained edge spans and edge prefixes, then tile and test each new edge in the same joint orders.",
  "input":"An independently supplied weighted program with an actual named host and selected rooted extension.",
  "topology":"General tree attachment criterion, and quantified lobster suppliers for the stated spine and host geometries.",
  "domain":"Independent extreme steps, direct-leaf and empty-section renewal, fixed-deficit and two-cut nonextreme supply, and the exact registered chambers.",
  "ports":"Actual spine endpoints, extreme structural hosts, or prescribed affine cut/deficit identities.",
  "resources":"Both interval palettes, actual old incidences, independent coefficient vectors and compatible new edge order.",
  "output":"Exact expanded named tree and the specifically established returned interface.",
  "exclusion":"General renewable independent arbitrary-host attachment remains open. Restricted exhaustions are confined to the frozen old programs and admitted layout menu.",
  "dependencies":["K-D282-WEIGHTED-BLOCK-RECONSTRUCTION"],
  "primary":["research/D283_AFFINE_STRUCTURE_ATTACHMENT.md::## 1. Exact relative-order attachment criterion","research/D283_AFFINE_STRUCTURE_ATTACHMENT.md::## 2. Zero-slot retraction and actual names","research/D283_AFFINE_STRUCTURE_ATTACHMENT.md::## 3. Extreme hosts and compatible spine renewal","research/D283_AFFINE_STRUCTURE_ATTACHMENT.md::## 4. Nonextreme rooted suppliers"]
}
```

## D284 joint dormant-bank compatibility and adaptive core supply

**Director accepted.** Exact local bank cuts and coherent pair projections characterize joint independent growth on an actual graceful core. Path and nested-star constructions supply arbitrary-size instances, and bare-star intermediate-rank conflict excludes universal parity-zero residual selection. All 44 D283 residual chambers have supplied P variants, transferring to 150 actual named chambers. The registered D283/D284 union is complete across 546 named magnitude chambers. [Proof](D284_DORMANT_BANK_COMPATIBILITY.md) · [Dispositions](../evidence/validation/D284_DORMANT_BANKS/release-002/science-001/DISPOSITIONS.json).

```lcl-capability
{
  "schema":1,
  "investigations":["D284"],
  "status":"accepted",
  "compatibility":[],
  "disposition":["research/FINDINGS.md::## D284 joint dormant-bank compatibility and adaptive core supply","evidence/validation/D285_STRUCTURAL_PACKETS/D284_ACCEPTANCE.md"],
  "navigation":["handoffs/CODEX-20261201-d284-dormant-banks.md","evidence/validation/D284_DORMANT_BANKS/ARCHIVE_REVIEW.json"],
  "supersedes":[],
  "id":"K-D284-JOINT-DORMANT-BANKS",
  "kind":"reconstruction",
  "title":"Joint dormant-bank compatibility on independently graceful cores",
  "aliases":["dormant leaf slots","compatible pairs","nested star banks","adaptive core"],
  "mechanism":"Check single or equal-pair cut coefficients, merge coherent two-bank projections and restore exact actual named sibling groups.",
  "input":"An independently supplied graceful core and actual retained parent and deleted-sibling data.",
  "topology":"General finite cores for the selector, and constructive paths and nested-star families.",
  "domain":"Arbitrary independent bank magnitudes in each compatible placement and all 546 named chambers in the registered D283/D284 union.",
  "ports":"Actual retained bank parents and old label and difference gaps.",
  "resources":"Both exact palettes, local cut and old threshold coefficients, jointly acyclic within-gap comparisons, and actual names.",
  "output":"Graceful actual expansion with exact independent growth at each admitted actual parent.",
  "exclusion":"Bare stars with all arms active cannot always use zero-residual single/equal-pair banks. Universal core supply and decomposition remain open.",
  "dependencies":["K-D283-AFFINE-ROOTED-ATTACHMENT","K-D282-WEIGHTED-BLOCK-RECONSTRUCTION"],
  "primary":["research/D284_DORMANT_BANK_COMPATIBILITY.md::## 1. Local cuts, own growth and difference gaps","research/D284_DORMANT_BANK_COMPATIBILITY.md::## 2. Exact global gluing","research/D284_DORMANT_BANK_COMPATIBILITY.md::## 3. Variable-size constructive supply and its limits","research/D284_DORMANT_BANK_COMPATIBILITY.md::## 4. Actual residuals and reconstruction"]
}
```

## D285 repeatable structural packets and finite compatibility certificates

**Director accepted.** Coherent local and pair affine equations plus acyclic common-gap comparisons suffice for any finite compatible packet list. Three copies certify arbitrary homogeneous repetition, and ordered pair/triple dictionaries admit exact heterogeneous words. Nine constructive odd-pair types repeat at three nonsingleton actual path hosts with independent terminal magnitudes. The registry records 13 analytical exclusions, 14 joint restricted exhaustions and zero incomplete cases. All 27 copy-count records and 216 actual labelings were independently audited. [Proof](D285_STRUCTURAL_PACKET_REPEATABILITY.md) · [Dispositions](../evidence/validation/D285_STRUCTURAL_PACKETS/release-003/science-001/DISPOSITIONS.json) · [Acceptance](../evidence/validation/D286_RANK_PROGRAMS/D285_ACCEPTANCE.md).

```lcl-capability
{
  "schema":1,
  "investigations":["D285"],
  "status":"accepted",
  "compatibility":[],
  "disposition":["research/FINDINGS.md::## D285 repeatable structural packets and finite compatibility certificates","evidence/validation/D286_RANK_PROGRAMS/D285_ACCEPTANCE.md","evidence/validation/D285_STRUCTURAL_PACKETS/release-003/science-001/DISPOSITIONS.json"],
  "navigation":["handoffs/CODEX-20261201-d285-structural-packets.md","evidence/validation/D285_STRUCTURAL_PACKETS/REVIEWS_AND_ACCOUNTING.md"],
  "supersedes":[],
  "id":"K-D285-REPEATABLE-STRUCTURAL-PACKETS",
  "kind":"reconstruction",
  "title":"Repeatable structural packets with finite compatibility certificates",
  "aliases":["three-copy certificate","packet deletion","compatible dictionary","odd-pair repetition"],
  "mechanism":"Add the exact affine foreign-edge contributions and extend the coherent shared-gap comparisons on an actual core.",
  "input":"Independently supplied core orders and named local, ordered pair and consistent triple programs.",
  "topology":"Finite rooted fresh components each attached once to the core. Odd-pair constructive supply at three admitted nonsingleton path contexts.",
  "domain":"Arbitrary finite admitted words of a supplied dictionary, and arbitrary repeat counts and independent odd magnitudes in the nine constructive types.",
  "ports":"Actual named attachment hosts and their core vertex and difference gaps.",
  "resources":"Both palettes, exact packet projection identities, affine slope balances and acyclic comparisons.",
  "output":"Graceful actual graph with independently instantiated leaf magnitudes and exact whole-packet projections.",
  "exclusion":"Homogeneous one-arm repetition is impossible on every fixed core at positive quota. Further exclusions retain the exact registered core/split/template menu. General dictionary supply remains open.",
  "dependencies":["K-D284-JOINT-DORMANT-BANKS","K-D283-AFFINE-ROOTED-ATTACHMENT"],
  "primary":["research/D285_STRUCTURAL_PACKET_REPEATABILITY.md::## 1. Whole-packet compatibility","research/D285_STRUCTURAL_PACKET_REPEATABILITY.md::## 2. Three-copy certificate and typed dictionaries","research/D285_STRUCTURAL_PACKET_REPEATABILITY.md::## 3. A repeatable two-odd-arm program"]
}
```

## D286 nonhereditary rank programs and exact arithmetic spectrum certificates

**Director accepted.** Two marked copies and exact segment sums yield finitely many two-row integer collision predicates for arbitrary finite words and independent magnitudes. The explicit signed-minor bound decides every branch. Actual supplied cases include singleton-core fixed-common-quota pairs, nonsingleton odd pairs with independent growth and heterogeneous direct-leaf dictionaries. Fixed-word edge orders are magnitude-invariant under universality but can vary when the word changes. The three registered singleton-core independent parity chambers close analytically at a fixed homogeneous program. No scientific release. [Proof](D286_NONHEREDITARY_RANK_PROGRAMS.md) · [Fixed audit](../evidence/validation/D286_RANK_PROGRAMS/REVIEWS_AND_ACCOUNTING.md) · [Acceptance](../evidence/validation/D287_WHOLE_SPINE/D286_ACCEPTANCE.md).

```lcl-capability
{
  "schema":1,
  "investigations":["D286"],
  "status":"accepted",
  "compatibility":[],
  "disposition":["research/FINDINGS.md::## D286 nonhereditary rank programs and exact arithmetic spectrum certificates","evidence/validation/D286_RANK_PROGRAMS/DISPOSITIONS.json","evidence/validation/D287_WHOLE_SPINE/D286_ACCEPTANCE.md"],
  "navigation":["handoffs/CODEX-20261201-d286-rank-programs.md","evidence/validation/D286_RANK_PROGRAMS/REVIEWS_AND_ACCOUNTING.md"],
  "supersedes":[],
  "id":"K-D286-NONHEREDITARY-RANK-PROGRAMS",
  "kind":"reconstruction",
  "title":"Exact arithmetic certificates for nonhereditary rank programs",
  "aliases":["marked-copy collision","segment sums","signed-minor bound","nonhereditary difference order"],
  "mechanism":"Test disjoint actual affine difference intervals by enumerating at most two marked copies and integral segment counts and magnitude sums.",
  "input":"An independently supplied actual core and a finite rank-program dictionary with positive affine leaf slots.",
  "topology":"Fixed singleton-width core order, fresh rooted components with exact one-core attachment and no interpacket edges.",
  "domain":"All finite words and independent nonnegative integer parameters of a verified supplied class program.",
  "ports":"Actual named core attachment vertices and their signed gap-local class lists.",
  "resources":"Exact vertex and difference palettes, actual named incidences and all integer collision branches.",
  "output":"An exact certificate or realizable collision, and named reconstruction for every admitted finite word in certified programs.",
  "exclusion":"The singleton-core homogeneous EE, EO and OO independent chambers fail one fixed program. Adaptive programs and general core and decomposition supply remain open.",
  "dependencies":["K-D285-REPEATABLE-STRUCTURAL-PACKETS","K-D282-WEIGHTED-BLOCK-RECONSTRUCTION"],
  "primary":["research/D286_NONHEREDITARY_RANK_PROGRAMS.md::## 1. Actual rank programs and spectrum equivalence","research/D286_NONHEREDITARY_RANK_PROGRAMS.md::## 2. Finite marked-copy arithmetic","research/D286_NONHEREDITARY_RANK_PROGRAMS.md::## 3. Pure integer decision and checked shortcuts"]
}
```

## D287 whole-spine rank grammars and structural coverage

**Director accepted.** At most four marked positions reduce possible collisions in annotated regular spine languages to exact integer systems with Euler segment balances. A signed-minor bound gives a terminating purely integral decision. Physical projection and automaton inclusion certify structural coverage with exact independent magnitudes. Alternate B and retained A compose in the nonempty language with at most one B, which must be initial. The matching exact grammar residual consists of A/B words with a noninitial B. The registered literal-order all-word predicate is analytically excluded, with a stronger exclusion for any fixed number of classes retaining the literal B order. [Proof](D287_WHOLE_SPINE_RANK_GRAMMARS.md) · [Dispositions](../evidence/validation/D287_WHOLE_SPINE/DISPOSITIONS.json) · [Acceptance](../evidence/validation/D288_PAIRED_REDUCTION/D287_ACCEPTANCE.md).

```lcl-capability
{
  "schema":1,
  "investigations":["D287"],
  "status":"accepted",
  "compatibility":[],
  "disposition":["research/FINDINGS.md::## D287 whole-spine rank grammars and structural coverage","evidence/validation/D287_WHOLE_SPINE/DISPOSITIONS.json","evidence/validation/D288_PAIRED_REDUCTION/D287_ACCEPTANCE.md"],
  "navigation":["handoffs/CODEX-20261201-d287-whole-spine.md","evidence/validation/D287_WHOLE_SPINE/REVIEWS_AND_ACCOUNTING.md"],
  "supersedes":[],
  "id":"K-D287-WHOLE-SPINE-RANK-GRAMMARS",
  "kind":"reconstruction",
  "title":"Finite arithmetic and coverage tests for whole-spine rank grammars",
  "aliases":["physical word automaton","Euler segment balance","structural coverage","marked spine connector"],
  "mechanism":"Enumerate guarded edge endpoints and Euler transition supports for finite collision certification, then test inclusion in the exact physical projection.",
  "input":"A supplied annotated regular language, signed ordered vertex classes and exact parameter maps for actual affine leaf slots.",
  "topology":"Actual finite spine words with branch centers, direct leaves, empty sections and named connectors.",
  "domain":"All accepted words and independent magnitudes of a certified supplied grammar; direct sweeps, retained one-center and packet routes, and optional initial B followed by arbitrary A.",
  "ports":"Exact actual consecutive spine vertices and most-recent-spine attachments, with retained magnitude and incidence bindings.",
  "resources":"Both exact palettes, typed automaton arcs, occupied weakly connected flows, protected independent magnitudes and physical-word coverage.",
  "output":"Terminating named graceful reconstruction for admitted words, or a realizable collision or missing structural word at the declared interface.",
  "exclusion":"The fixed literal B order cannot repeat under signed classes at all independent magnitudes. This leaves adaptive programs, general A/B supply and universal decomposition open.",
  "dependencies":["K-D286-NONHEREDITARY-RANK-PROGRAMS","K-D285-REPEATABLE-STRUCTURAL-PACKETS"],
  "primary":["research/D287_WHOLE_SPINE_RANK_GRAMMARS.md::## 2. Marked positions and exact regular segment arithmetic","research/D287_WHOLE_SPINE_RANK_GRAMMARS.md::## 4. Structural projection, coverage and reconstruction","research/D287_WHOLE_SPINE_RANK_GRAMMARS.md::## 5. Constructive variable-spine instances"]
}
```

## D288 paired structural reduction and free mates

**Director accepted at exact scope.** Actual even-order pair admission is equivalent to perfect matching of the even-terminal structural forest. Odd order admits a separate actual singleton with an auxiliary maximum-index pin. A supplied graceful auxiliary lifts exactly through joint free-index and actual host quotas. The two-host-per-pool allocator uses balanced components and finite host-count convolution. A strict named free-mate witness, odd dilation, genuine-only sweep and exact hub-star cycle selector give independent supplied domains. The one-extra quotient stars with size divisible by three refute universal paired-caterpillar supply. The proposed seven scientific cases remain unvisited. [Proof](D288_PAIRED_STRUCTURAL_REDUCTION.md) · [Dispositions](../evidence/validation/D288_PAIRED_REDUCTION/DISPOSITIONS.json) · [Acceptance](../evidence/validation/D289_RECURSIVE_PAIRING/D288_ACCEPTANCE.md).

```lcl-capability
{
  "schema":1,
  "investigations":["D288"],
  "status":"accepted",
  "compatibility":[],
  "disposition":["research/FINDINGS.md::## D288 paired structural reduction and free mates","evidence/validation/D288_PAIRED_REDUCTION/DISPOSITIONS.json","evidence/validation/D289_RECURSIVE_PAIRING/D288_ACCEPTANCE.md"],
  "navigation":["handoffs/CODEX-20261201-d288-paired-reduction.md","evidence/validation/D288_PAIRED_REDUCTION/REVIEWS_AND_ACCOUNTING.md"],
  "supersedes":[],
  "id":"K-D288-PAIRED-FREE-MATE-RECONSTRUCTION",
  "kind":"reconstruction",
  "title":"Actual paired quotient and joint free-mate reconstruction",
  "aliases":["complementary pairs","contree","joint odd inventory","sibling mate permutation","odd dilation","quotient star"],
  "mechanism":"Extract genuine matches and sibling pairs, supply a graceful actual quotient, and allocate opposite-parity mates jointly against the folded odd spectrum.",
  "input":"Actual witnessing spine, admitted physical pairing and supplied graceful auxiliary, with a pinned actual singleton maximum when used.",
  "topology":"Finite lobster spines with genuine centers, actual direct leaves, empty sections and sibling multiplicities.",
  "domain":"Exact conditional even or pinned-singleton lift, exact two-host-per-pool allocator, supplied unit-terminal sweep, odd dilation and hub-only auxiliary star selector.",
  "ports":"Actual genuine backbone parity, supplied auxiliary indices and optional actual singleton pin.",
  "resources":"Both parity pools, all actual host counts, actual leaf identities and a joint missing odd-difference palette.",
  "output":"Exact named graceful reconstruction and physical reversal, or scoped failure of the declared paired interface.",
  "exclusion":"One-extra quotient stars with size divisible by three exclude the universal paired-caterpillar supplier. The strict profile excludes fixed mates within its declared pairing.",
  "dependencies":["D237","K-D287-WHOLE-SPINE-RANK-GRAMMARS"],
  "primary":["research/D288_PAIRED_STRUCTURAL_REDUCTION.md::## 1. Structural admission and actual quotient","research/D288_PAIRED_STRUCTURAL_REDUCTION.md::## 2. Exact free-mate lifting","research/D288_PAIRED_STRUCTURAL_REDUCTION.md::## 5. Unbounded supplied domains and exact obstruction"]
}
```

## D289 universal recursive reduction and split indices

**Director accepted at exact scope.** Every actual lobster has a legal recursive log with smaller lobster quotient. Independent parity index alphabets give an exact conditional lift, with finite actual odd-pendant allocation and same-parity component realignment. An exact common-quotient obstruction on the declared `[[2p,2q,0]]` log survives full eligible release, while split supply works for same-parity half-quotas. Unit-arm/direct hub stars, even-direct spine sweeps, moving-extreme words and dilation have independently supplied unbounded domains. All three scientific predicates are supplied by fixed hand operands. [Proof](D289_RECURSIVE_PAIRING_SPLIT_INDEX.md) · [Dispositions](../evidence/validation/D289_RECURSIVE_PAIRING/DISPOSITIONS.json) · [Acceptance](../evidence/validation/D290_ADAPTIVE_PHASE/D289_ACCEPTANCE.md).

```lcl-capability
{
  "schema":1,
  "investigations":["D289"],
  "status":"accepted",
  "compatibility":[],
  "disposition":["research/FINDINGS.md::## D289 universal recursive reduction and split indices","evidence/validation/D289_RECURSIVE_PAIRING/DISPOSITIONS.json","evidence/validation/D290_ADAPTIVE_PHASE/D289_ACCEPTANCE.md"],
  "navigation":["handoffs/CODEX-20261201-d289-recursive-pairing.md","evidence/validation/D289_RECURSIVE_PAIRING/REVIEWS_AND_ACCOUNTING.md"],
  "supersedes":[],
  "id":"K-D289-RECURSIVE-SPLIT-INDEX-RECONSTRUCTION",
  "kind":"reconstruction",
  "title":"Actual recursive lobster quotient and independent parity-lane reconstruction",
  "aliases":["recursive pair contraction","split indices","terminal peel log","odd pendant release","internal siblings","moving extreme"],
  "mechanism":"Peel actual terminal pair operations, contract the pair log and restore both physical parity lanes with independent indices, actual parent and lock constraints.",
  "input":"Actual witnessing spine and exact recursive log, with a phase choice and independently supplied compatible numerical inventories.",
  "topology":"All finite actual lobsters structurally, including original internal-vertex siblings, direct leaves and empty sections.",
  "domain":"Exact even and pinned odd split lift, exact pendant release and component placement, and independent quantified hub, spine and extreme suppliers.",
  "ports":"Actual recorded hosts, physical index lanes, retained genuine locks and optional singleton pin.",
  "resources":"Both complete index alphabets, even-half weights, joint missing odd outputs and original indexed incidences.",
  "output":"Legal smaller-lobster reduction universally, and named graceful reconstruction when the numerical criterion is supplied.",
  "exclusion":"The prescribed internal-sibling two-arm log can fail every common graceful quotient even after eligible pendant release. Split supply is established for its same-parity half-quotas.",
  "dependencies":["K-D288-PAIRED-FREE-MATE-RECONSTRUCTION","D237"],
  "primary":["research/D289_RECURSIVE_PAIRING_SPLIT_INDEX.md::## 1. Universal actual contraction","research/D289_RECURSIVE_PAIRING_SPLIT_INDEX.md::## 2. Physical phases and independent index lanes","research/D289_RECURSIVE_PAIRING_SPLIT_INDEX.md::## 4. Independent supplies and renewal limits"]
}
```

## D290 adaptive recursive phase compatibility

**Director accepted at exact scope.** The exact local phase criterion and product count give all even-root actual recursive phases without a prescribed log or numerical magnitude pin. Forced even-side edges and odd-cut components give exact per-component phase and edge inventories. The ordinary spine sweep independently gives compatible numerical supply on all actual caterpillars with arbitrary direct-leaf counts, and root zero permits arbitrarily many new directs. All 186 lobsters in the bounded order-7–10 graph registry supplied. [Proof](D290_ADAPTIVE_RECURSIVE_PHASE.md) · [Dispositions](../evidence/validation/D290_ADAPTIVE_PHASE/DISPOSITIONS.json) · [Acceptance](../evidence/validation/D291_LANE_GAPS/D290_ACCEPTANCE.md).

```lcl-capability
{
  "schema":1,
  "investigations":["D290"],
  "status":"accepted",
  "compatibility":[],
  "disposition":["research/FINDINGS.md::## D290 adaptive recursive phase compatibility","evidence/validation/D290_ADAPTIVE_PHASE/DISPOSITIONS.json","evidence/validation/D291_LANE_GAPS/D290_ACCEPTANCE.md"],
  "navigation":["handoffs/CODEX-20261201-d290-adaptive-phase.md","evidence/validation/D290_ADAPTIVE_PHASE/REVIEWS_AND_ACCOUNTING.md"],
  "supersedes":[],
  "id":"K-D290-ADAPTIVE-RECURSIVE-PHASE-COMPATIBILITY",
  "kind":"reconstruction",
  "title":"Exact adaptive rooted phase selector and compatible caterpillar supply",
  "aliases":["phase admission","even child side","odd cut component","phase count","root zero renewal","caterpillar sweep"],
  "mechanism":"Factor local recursive phases by rooted subtree parity and connect exact occupied index resources to the two ordinary difference spectra.",
  "input":"Actual rooted tree and phases for log recognition, or an actual caterpillar spine for independent numerical construction.",
  "topology":"Finite actual rooted trees structurally, and arbitrary actual caterpillar spines with direct leaf quotas numerically.",
  "domain":"Exact adaptive phase recognition, count and rooted reconstruction; unbounded caterpillar and zero-root growth; complete finite lobster registry at orders 7–10.",
  "ports":"Actual eligible even root, actual terminal pair hosts, forced-same cuts and odd-cut component entrances.",
  "resources":"Both actual physical phase lanes, local named child choices, all same-phase and opposite-phase weights, and original indexed incidences.",
  "output":"Legal actual recursive log for the declared phase, or explicit compatible graceful labeling in independently supplied domains.",
  "exclusion":"The P6 forced even cut can prohibit a particular known graceful labeling. Universal independently compatible labeling for general lobsters remains open.",
  "dependencies":["K-D289-RECURSIVE-SPLIT-INDEX-RECONSTRUCTION","K-D288-PAIRED-FREE-MATE-RECONSTRUCTION"],
  "primary":["research/D290_ADAPTIVE_RECURSIVE_PHASE.md::## 1. Exact local phase theorem","research/D290_ADAPTIVE_RECURSIVE_PHASE.md::## 2. Forced components and numerical constraints","research/D290_ADAPTIVE_RECURSIVE_PHASE.md::## 3. Independent all-caterpillar supplier and renewal"]
}
```

## D291 adaptive parity-lane gap reconstruction

**Director accepted at exact scope.** Exact lane-gap insertion preserves the order of surviving even edges and has an unreflected odd-rank shift/swap normal form. Actual sibling excess is exact. All retained caterpillar and genuine-only constructive sweeps have gap ancestry. Signed zero-host path renewal works in either order, supplying arbitrary unit-arm hubs. All 27 residuals have exact histories; the 159 independent crosswalk bypasses complete D290's bounded 186 originals. [Proof](D291_ADAPTIVE_PARITY_LANE_GAPS.md) · [Dispositions](../evidence/validation/D291_LANE_GAPS/DISPOSITIONS.json) · [Acceptance](../evidence/validation/D292_WIDTH_RENEWAL/D291_ACCEPTANCE.md).

```lcl-capability
{
  "schema":1,
  "investigations":["D291"],
  "status":"accepted",
  "compatibility":[],
  "disposition":["research/FINDINGS.md::## D291 adaptive parity-lane gap reconstruction","evidence/validation/D291_LANE_GAPS/DISPOSITIONS.json","evidence/validation/D292_WIDTH_RENEWAL/D291_ACCEPTANCE.md"],
  "navigation":["handoffs/CODEX-20261201-d291-lane-gaps.md","evidence/validation/D291_LANE_GAPS/REVIEWS_AND_ACCOUNTING.md"],
  "supersedes":[],
  "id":"K-D291-ADAPTIVE-PARITY-LANE-GAPS",
  "kind":"reconstruction",
  "title":"Exact parity-lane gap renewal and complete actual pair histories",
  "aliases":["gap ancestry","odd-rank swaps","even edge order","signed root zero renewal","sibling excess"],
  "mechanism":"Apply independent reflections and one fresh gap in each phase lane, then allocate the exact even and odd vacancies to the actual restored pair.",
  "input":"Actual legal terminal pair and compatible graceful predecessor for a step, or a supplied constructive sweep or signed port for complete ancestry.",
  "topology":"Actual rooted terminal pair histories, including internal siblings and nondeepest retractions; quantified caterpillars, genuine-only quotients and unit-arm hubs.",
  "domain":"Exact step criterion and renewal theorems, complete bounded D290 registry via 159 bypasses and 27 residual histories.",
  "ports":"Actual root identity and even phase, permitted pair host, lane gaps and orientations, and signed zero or specified extreme ports.",
  "resources":"Both phase label inventories, actual edge incidences, ordered surviving even weights and joint odd-weight vacancies.",
  "output":"A named graceful enlarged graph when the exact vacancies match; complete ancestry on the explicitly supplied classes.",
  "exclusion":"A particular compatible labeling can fail every first gap retraction. General complete ancestry for all original lobsters remains open.",
  "dependencies":["K-D290-ADAPTIVE-RECURSIVE-PHASE-COMPATIBILITY","K-D289-RECURSIVE-SPLIT-INDEX-RECONSTRUCTION"],
  "primary":["research/D291_ADAPTIVE_PARITY_LANE_GAPS.md::## 1. Exact gap transition","research/D291_ADAPTIVE_PARITY_LANE_GAPS.md::## 2. Independent bypasses at unbounded order","research/D291_ADAPTIVE_PARITY_LANE_GAPS.md::## 4. Exact completed disposition and continuation gap"]
}
```

## D292 arbitrary-width parity-lane renewal

**Independently reviewed, pending Director disposition.** Single-host renewal under a fixed gap pair is exactly width-one success plus outward signed odd conditions. At multiple actual hosts, the one-axis checks, outward foreign coefficients and exact affine prefix rows in both spectra characterize simultaneous independent renewal. Stable actual names give complete D291 history extension at every increment. Parity-minimal compression preserves the nonleaf core and witnessing-spine eligibility. Retained caterpillar sweeps supply independent growth at all actual nonleaf spine hosts. Two unbounded noncaterpillar kernel families exclude universal fixed all-parent supply. The four registered symbolic exclusions all have independently supplied ordinary labels and complete D291 histories. The other 37 registered predicates are unvisited. [Proof](D292_ARBITRARY_WIDTH_RENEWAL.md) · [Dispositions](../evidence/validation/D292_WIDTH_RENEWAL/DISPOSITIONS.json) · [Reviews](../evidence/validation/D292_WIDTH_RENEWAL/REVIEWS_AND_ACCOUNTING.md).

```lcl-capability
{
  "schema":1,
  "investigations":["D292"],
  "status":"pending",
  "compatibility":[],
  "disposition":["research/FINDINGS.md::## D292 arbitrary-width parity-lane renewal","evidence/validation/D292_WIDTH_RENEWAL/DISPOSITIONS.json","evidence/validation/D293_COMPACT_SPECTRUM/D292_ACCEPTANCE.md"],
  "navigation":["handoffs/CODEX-20261201-d292-width-renewal.md","evidence/validation/D292_WIDTH_RENEWAL/REVIEWS_AND_ACCOUNTING.md"],
  "supersedes":[],
  "id":"K-D292-ARBITRARY-WIDTH-LANE-RENEWAL",
  "kind":"reconstruction",
  "title":"Exact arbitrary-width and simultaneous parity-lane block renewal",
  "aliases":["parity-minimal kernel","outward odd signed slope","all-parent leaf renewal","two-lane affine spectrum"],
  "mechanism":"Keep two actual phase lane orders and certify independent width blocks by outward signs and exact spectrum prefix equations.",
  "input":"Actual named graceful seed and its complete pair history, actual marked hosts and a fixed block program.",
  "topology":"Sibling-leaf restoration at fixed named parents. Caterpillar sweeps supply their nonleaf spine hosts.",
  "domain":"Exact conditional all-width criteria and nonleaf-core reduction, with two unbounded all-seed obstruction families to universal fixed all-parent supply.",
  "ports":"Actual retained root and parent identities, two lane gaps per marked parent, and exact within-gap order.",
  "resources":"Both phase palettes, same-phase half-weights, opposite-phase odd ranks, and stable leaf identities.",
  "output":"Exact graceful expansion for all nonnegative independent widths, with complete D291 history extension for each coordinate order.",
  "exclusion":"Even corona stars and odd subdivided stars exclude the declared universal fixed all-parent program. Four registered proofs and 37 unvisited predicates. Adaptive reconstruction remains open.",
  "dependencies":["K-D291-ADAPTIVE-PARITY-LANE-GAPS"],
  "primary":["research/D292_ARBITRARY_WIDTH_RENEWAL.md::## 1. Single-host theorem","research/D292_ARBITRARY_WIDTH_RENEWAL.md::## 2. Exact simultaneous all-width certificate","research/D292_ARBITRARY_WIDTH_RENEWAL.md::## 4. Two all-seed obstruction families"]
}
```

## D293 compact exact-spectrum reconstruction

**Director accepted at exact scope.** An independent nonleaf-caterpillar sweep and grouped original pendant weights give every actual lobster an injective potential assignment with exact edge spectrum and span at most (m+s). One- or two-cut component isometries give an exact reversible transition at the fixed cap. Every compact double star is repaired in one two-cut move, and any successful repair of its compact source must reassign an edge magnitude. A path-sum condition gives a more general fixed-magnitude obstruction. One qualified release yielded eight literal histories, one incomplete case at its event ceiling, and six unvisited cases. Universal bounded reachability remains open. [Proof](D293_COMPACT_EXACT_SPECTRUM.md) · [Exact dispositions](../evidence/validation/D293_COMPACT_SPECTRUM/science-release-001/science-001/RAW_DISPOSITIONS.json).

```lcl-capability
{
  "schema":1,
  "investigations":["D293"],
  "status":"accepted",
  "compatibility":[],
  "disposition":["research/FINDINGS.md::## D293 compact exact-spectrum reconstruction","evidence/validation/D293_COMPACT_SPECTRUM/science-release-001/science-001/RAW_DISPOSITIONS.json","evidence/validation/D294_CORE_SPECTRUM/D293_ACCEPTANCE.md"],
  "navigation":["handoffs/CODEX-20261201-d293-compact-spectrum.md","evidence/validation/D293_COMPACT_SPECTRUM/REVIEWS_AND_ACCOUNTING.md"],
  "supersedes":[],
  "id":"K-D293-COMPACT-EXACT-SPECTRUM",
  "kind":"reconstruction",
  "title":"Compact exact-spectrum initialization and reversible component-isometry repair",
  "aliases":["exact spectrum potentials","compact nonleaf core","bounded two-cut repair","edge-magnitude reassignment"],
  "mechanism":"Independently label the actual nonleaf caterpillar and allocate consecutive high pendant weight groups, then apply component isometries and cut-weight allocation at a fixed span cap.",
  "input":"The actual original lobster and an independently supplied graceful labeling of its actual nonleaf caterpillar, or the singleton or edge base.",
  "topology":"Arbitrary actual lobster original for initialization; any actual tree supports the component move algebra. Full successful compact repair is supplied for stars and double stars and eight frozen predicates.",
  "domain":"Exact span m+s bound, fixed-core and scoped fixed-magnitude obstructions, and reversible repair with one or two actual cuts.",
  "ports":"Actual original leaf parents, cut endpoints and their retained graph components.",
  "resources":"Original integer potential palette, all original edge magnitudes, cut-weight permutation and local isometries.",
  "output":"An independently constructible compact exact-spectrum state, and an ordinary graceful original whenever an exact legal repair history reaches span m.",
  "exclusion":"The contiguous low-spectrum core cannot be kept with multiple actual leaf parents. Compact double stars cannot finish under magnitude-preserving moves. Universal bounded reachability remains open.",
  "dependencies":["K-D290-ADAPTIVE-RECURSIVE-PHASE-COMPATIBILITY"],
  "primary":["research/D293_COMPACT_EXACT_SPECTRUM.md::## 1. Compact initialization and the unavoidable core change","research/D293_COMPACT_EXACT_SPECTRUM.md::## 2. Exact component moves, endpoint predicate and quotient","research/D293_COMPACT_EXACT_SPECTRUM.md::## 3. Quantified repair on arbitrary double stars"]
}
```

## D294 core-spectrum exchange and forced-sign components

**Director accepted at exact scope.** Exact component balance characterizes assignment of the given bank and low-exchange tokens to unused labels. The strong forced-sign, parity and residue tests have an unbounded fixed-placement coarse-balance counterexample. Arbitrary double stars and all unit coronas of caterpillar cores have independent supply. Extreme last-bank hosts permit unbounded growth at the supplied site. Uniform larger quotas give graceful endpoints excluded for every bank order, and unit star coronas give exact direct-only endpoints. The six-target release verified one source-compatible exchange, one incomplete dense case and four unvisited cases. General adaptive mixed-quota supply remains open. [Proof](D294_CORE_SPECTRUM_EXCHANGE.md) · [Dispositions](../evidence/validation/D294_CORE_SPECTRUM/science-release-001/science-001/RAW_DISPOSITIONS.json).

```lcl-capability
{
  "schema":1,
  "investigations":["D294"],
  "status":"accepted",
  "compatibility":[],
  "disposition":["research/FINDINGS.md::## D294 core-spectrum exchange and forced-sign components","evidence/validation/D294_CORE_SPECTRUM/science-release-001/science-001/RAW_DISPOSITIONS.json","evidence/validation/D295_RESIDUE_LAYERS/D294_ACCEPTANCE.md"],
  "navigation":["handoffs/CODEX-20261201-d294-core-spectrum.md","evidence/validation/D294_CORE_SPECTRUM/REVIEWS_AND_ACCOUNTING.md"],
  "supersedes":[],
  "id":"K-D294-CORE-SPECTRUM-EXCHANGE",
  "kind":"reconstruction",
  "title":"Direct core-spectrum exchange with exact reflected-label component allocation",
  "aliases":["forced sign","reflected-label components","adaptive high banks","core spectrum exchange"],
  "mechanism":"Form ordered consecutive high banks, exchange each core-owned high entry for a missing low weight, and assign actual pendant tokens by exact reflected-label components.",
  "input":"The actual original and nonleaf core, an injective final core placement with distinct edge magnitudes, actual positive-parent bank order and low partition.",
  "topology":"Arbitrary actual lobster for the conditional allocation theorem. Arbitrary double stars and unit coronas of arbitrary caterpillar cores for independent supply.",
  "domain":"Exact allocation on all residual labels. Source-order and direct bypass distinctions, extreme last-bank leaf growth, and one audited registered endpoint.",
  "ports":"Actual named positive-quota core hosts, their final labels, the bank order and a supplied extreme last-bank host for growth.",
  "resources":"Unused actual labels, fixed high bank ownership, complementary low exchanges, reflected token options and component balances.",
  "output":"An ordinary graceful named original whenever each full token component balances, with source compatibility independently classified.",
  "exclusion":"Coarse parity/residue balance does not decide allocation. Some supplied endpoints fit no bank order or no graceful source order. General original-level selection remains unresolved.",
  "dependencies":["K-D293-COMPACT-EXACT-SPECTRUM"],
  "primary":["research/D294_CORE_SPECTRUM_EXCHANGE.md::## 1. Exact exchange and physical reconstruction","research/D294_CORE_SPECTRUM_EXCHANGE.md::## 2. Forced signs and exact limits of coarse inventories","research/D294_CORE_SPECTRUM_EXCHANGE.md::## 3. Quantified suppliers"]
}
```

## D295 residue-layer inflation and pooled quota circulation

**Director accepted at exact scope.** Scaled independently graceful actual bases have exact colored paired-row and self-row allocations and a forced zero-host tail. Integer regular bipartite decomposition gives an exact finite profile description at fixed base and designated ranks. Explicit cycles yield independent reservoir supply for all-even nonzero quotas on arbitrary support and stated mixed quotas on the full set. Arbitrary double stars and uniform coronas are supplied. Four-multiple path cores with endpoint quotas Q−1,1 exclude all proper core-only strides for every Q≥s, despite independent ordinary supply. Six fixed lifts passed qualification and all six scientific predicates remain unvisited. [Proof](D295_RESIDUE_LAYER_INFLATION.md) · [Dispositions](../evidence/validation/D295_RESIDUE_LAYERS/DISPOSITIONS.json).

```lcl-capability
{
  "schema":1,
  "investigations":["D295"],
  "status":"accepted",
  "compatibility":[],
  "disposition":["research/FINDINGS.md::## D295 residue-layer inflation and pooled quota circulation","evidence/validation/D295_RESIDUE_LAYERS/DISPOSITIONS.json","evidence/validation/D296_AFFINE_STRIPS/D295_ACCEPTANCE.md"],
  "navigation":["handoffs/CODEX-20261201-d295-residue-layers.md","evidence/validation/D295_RESIDUE_LAYERS/REVIEWS_AND_ACCOUNTING.md"],
  "supersedes":[],
  "id":"K-D295-RESIDUE-LAYER-INFLATION",
  "kind":"reconstruction",
  "title":"Residue-layer inflation on supplied graceful bases",
  "aliases":["pooled circulation","colored layer profiles","forced zero tail","residue-layer magnitude reduction"],
  "mechanism":"Scale a supplied graceful base and allocate paired residue rows, an optional central row and a forced tail using exact integer color quotas.",
  "input":"An independently supplied named graceful actual base including the nonleaf core, a proper integer stride, actual designated hosts and extras quotas.",
  "topology":"Actual original lobster bases with their retained names and original incidences. Independent core-only suppliers for arbitrary double stars and uniform pendant quotas on every core vertex.",
  "domain":"Exact finite quota profiles, parity-dependent cycle extraction and explicit independent even and mixed reservoir domains.",
  "ports":"Actual host base ranks, the zero host for any high tail, and optional central-row selection.",
  "resources":"Complete label and difference residue cells, actual colored arcs and aggregate exact integer quotas.",
  "output":"An exact original graceful endpoint whenever independently supplied layer profiles and tail meet all actual quotas.",
  "exclusion":"Weighted parity can fail exact supply. Four-multiple path cores with quotas Q−1,1 exclude every proper core-only progression for all Q≥s. General wider-base and alternate supply remain open.",
  "dependencies":["K-D294-CORE-SPECTRUM-EXCHANGE","K-D293-COMPACT-EXACT-SPECTRUM"],
  "primary":["research/D295_RESIDUE_LAYER_INFLATION.md::## 1. Exact independently supplied base lift","research/D295_RESIDUE_LAYER_INFLATION.md::## 2. Pooled circulation and a finite quota description","research/D295_RESIDUE_LAYER_INFLATION.md::## 4. Core-only exact domains and an all-choice obstruction"]
}
```

## D296 nonuniform affine reconstruction and finite-width quota languages

**Director accepted at exact scope.** Integer-affine placements admit exact stable signed fold tables and finite typed reservation frontiers. Their weighted paths give effective semilinear quota and scale sets. Rational slopes require a common-denominator scale parameter for the stated bandwidth. The independent nonuniform path enlarges D295’s proper-progression reach, and the shifted midpoint reservoir and maximum-host constructions give exact magnitude domains, including two symbolic repeatable directions without new zero-host leaves. Both registered shifted templates are excluded symbolically because two residual weights force label 2. Fixed qualification and literal audits passed with zero scientific starts. [Proof](D296_NONUNIFORM_AFFINE_STRIPS.md) · [Dispositions](../evidence/validation/D296_AFFINE_STRIPS/DISPOSITIONS.json) · [Acceptance](../evidence/validation/D297_CONSISTENT_BASES/D296_ACCEPTANCE.md).

```lcl-capability
{
  "schema":1,
  "investigations":["D296"],
  "status":"accepted",
  "compatibility":[],
  "disposition":["research/FINDINGS.md::## D296 nonuniform affine reconstruction and finite-width quota languages","evidence/validation/D296_AFFINE_STRIPS/DISPOSITIONS.json","evidence/validation/D297_CONSISTENT_BASES/D296_ACCEPTANCE.md"],
  "navigation":["handoffs/CODEX-20261201-d296-affine-strips.md","evidence/validation/D296_AFFINE_STRIPS/REVIEWS_AND_ACCOUNTING.md"],
  "supersedes":[],
  "id":"K-D296-NONUNIFORM-AFFINE-STRIPS",
  "kind":"reconstruction",
  "title":"Exact folded-strip languages for independently supplied affine placements",
  "aliases":["signed affine carries","finite-width quota language","semilinear template quotas","maximum-host pump"],
  "mechanism":"Process both residual palettes by folded residue with typed future slot reservations, and sum actual host counts and length along exact accepting paths.",
  "input":"Actual retained subtree, admissible integer-affine placements, designated original hosts and exact new names and quotas.",
  "topology":"Arbitrary supplied actual nonleaf cores and retained names for the conditional theorem. Exact nonuniform path, shifted midpoint reservoir and maximum-host suppliers.",
  "domain":"Effective fixed-template quota and scale decisions. Both even and odd fold boundaries, stable interior and a separately literal finite exceptional range.",
  "ports":"Actual independently supplied root-zero or maximum host in the stated constructive domains, or a common homogeneous frontier for repeatable insertion.",
  "resources":"Both actual folded palettes, exact signed coordinates, individual reserved cells, host colors and measured length.",
  "output":"Exact named graceful reconstruction when the fixed-template language contains the required quotas, with independently insertable growth directions at supplied shared states.",
  "exclusion":"The registered shifted A and B placements force two residual weights onto label 2. Universal template selection for arbitrary cores and mixed quotas remains open.",
  "dependencies":["K-D295-RESIDUE-LAYER-INFLATION","K-D294-CORE-SPECTRUM-EXCHANGE"],
  "primary":["research/D296_NONUNIFORM_AFFINE_STRIPS.md::## 2. Folded strip and exact boundaries","research/D296_NONUNIFORM_AFFINE_STRIPS.md::## 3. Frontier and semilinearity","research/D296_NONUNIFORM_AFFINE_STRIPS.md::## 4. Independently supplied departures from common progression"]
}
```

## D297 root-consistent parity bases and mixed-quota reconstruction

**Director accepted at exact scope.** Superdock’s qualitative existence theorem supplies consistency at any actual designated vertex. Exact tight-row determinants yield an independent bound `L≤floor(sqrt(5^b))≤5^s` on the parity base. At any selected positive-quota host, scale when necessary, restore even nonroot remainders with equal-palette reflected pairs at their own hosts, then consume the remaining common inventory at zero. The stated uniform and ordered sharper thresholds supply exact mixed quotas on every core with enough leaves at the selected root. A root-end caterpillar sweep and every star core supply compact bases at `L=b` under the respective premises. All five registered bases reached `L=b` and the actual reconstructed originals and reversals passed independent audit. The universal compact bound and nondominant complement remain open. [Proof](D297_ROOT_CONSISTENT_PARITY_BASES.md) · [Dispositions](../evidence/validation/D297_CONSISTENT_BASES/science-release-001/science-001/DISPOSITIONS.json) · [Acceptance](../evidence/validation/D298_TWO_EXTREME_PACKING/D297_ACCEPTANCE.md).

```lcl-capability
{
  "schema":1,
  "id":"K-D297-ROOT-CONSISTENT-PARITY-BASES",
  "investigations":["D297"],
  "kind":"reconstruction",
  "status":"accepted",
  "title":"Quantified root-consistent parity base and mixed-quota reconstruction",
  "aliases":["equal positive palette","consistent labeling","determinant bound","dominant quota"],
  "mechanism":"Independently supply a consistent parity base, bound the maximum by tight-row determinants, and restore actual even remainders with reflected pairs before the zero-host append.",
  "input":"Actual nonleaf caterpillar core, actual positive-quota root, named retained odd pendants, and a sufficient root quota.",
  "topology":"Arbitrary actual lobster cores and independent pendant multiplicities under the stated reservoir threshold.",
  "domain":"Uniform and ordered sufficient quota bounds, exact E=0 append, compact sweeps and star cores, and five named optimal compact base witnesses.",
  "ports":"Any selected actual positive-quota host at zero and each actual nonroot leaf parent for its own pairs.",
  "resources":"An identical set of occupied positive labels and used positive differences, with disjoint actual pairs and zero-host residual inventory.",
  "output":"Full named ordinary original and exact termination, with L bounded by floor(sqrt(5^b)) and a uniform sufficient root reserve.",
  "exclusion":"Universal L≤b+s remains open. The sufficient reserve bound gives no negative for an original outside it.",
  "dependencies":["K-D293-COMPACT-EXACT-SPECTRUM","K-D296-NONUNIFORM-AFFINE-STRIPS"],
  "compatibility":[],
  "primary":["research/D297_ROOT_CONSISTENT_PARITY_BASES.md::## 2. Exact determinant fallback","research/D297_ROOT_CONSISTENT_PARITY_BASES.md::## 3. Exact mixed-quota completion and sharper order","research/D297_ROOT_CONSISTENT_PARITY_BASES.md::## 5. Registered compact-consistency results"],
  "disposition":["research/FINDINGS.md::## D297 root-consistent parity bases and mixed-quota reconstruction","evidence/validation/D297_CONSISTENT_BASES/science-release-001/science-001/DISPOSITIONS.json","evidence/validation/D298_TWO_EXTREME_PACKING/D297_ACCEPTANCE.md"],
  "navigation":["handoffs/CODEX-20261201-d297-consistent-bases.md","evidence/validation/D297_CONSISTENT_BASES/REVIEWS_AND_ACCOUNTING.md"],
  "supersedes":[]
}
```

## D298 two-extreme consistent bases and colored distance packing

**Director accepted at exact scope.** On any actual parity base with eligible adjacent hosts, branch scaling and exact determinants supply the chosen root at zero and its actual neighbor at the maximum L, with `L≤floor(sqrt(5^b))`. Equal-palette packets restore actual nonreservoir pairs through either reservoir. Exact tail, complement and quota tests, and shortest-mode or selected-mode matching reserves, supply the stated all-core capacity domain without one majority-quota host. All 3,617 short-distance profiles at the five registered lengths have literal certificates. Smaller counts at those lengths and the stated divisible-distance rescalings are also supplied. The unrestricted mixed-distance theorem and general compact bound remain open. [Proof](D298_TWO_EXTREME_CONSISTENT_PACKING.md) · [Dispositions](../evidence/validation/D298_TWO_EXTREME_PACKING/science-release-001/science-001/DISPOSITIONS.json) · [Acceptance](../evidence/validation/D299_MARKED_SUM_PAIRS/D298_ACCEPTANCE.md).

```lcl-capability
{
  "schema":1,
  "id":"K-D298-TWO-EXTREME-CONSISTENT-PACKING",
  "investigations":["D298"],
  "kind":"reconstruction",
  "status":"accepted",
  "title":"Two-extreme consistent bases and exact shared-reservoir reconstruction",
  "aliases":["adjacent reservoirs","complement-pair packets","colored distance matching","paired-column capacity"],
  "mechanism":"Order actual independent consistent branches to prescribe both extremes, then allocate disjoint ROOT and MAX packets using exact distance-path reserves.",
  "input":"Actual nonleaf core, selected adjacent positive-quota hosts, prescribed retained odd names, and an admitted scale and quotas.",
  "topology":"Arbitrary actual lobster cores at eligible adjacent hosts under proved quota capacity.",
  "domain":"Universal determinant-bounded base supply at an eligible ordered edge, exact packet completion, uniform sufficient bound, sharper ordered and repeated reserve tests, and bounded and divisible-distance supplies.",
  "ports":"Actual root zero and adjacent maximum; each nonreservoir host restores its own actual leaf pairs.",
  "resources":"Equal occupied positive palettes, forced root tail, complement pairs, disjoint colored index pairs, and exact remaining host quotas.",
  "output":"Complete actual named graceful labels with both palettes and terminating restoration.",
  "exclusion":"A fixed first-choice rule can fail. The unrestricted full one-column packing bound and D297 compactness remain open, along with general originals outside the supplied quotas and ports.",
  "dependencies":["K-D297-ROOT-CONSISTENT-PARITY-BASES"],
  "compatibility":[],
  "primary":["research/D298_TWO_EXTREME_CONSISTENT_PACKING.md::## 1. Independent adjacent-extreme supply","research/D298_TWO_EXTREME_CONSISTENT_PACKING.md::## 2. Exact shared reservoirs","research/D298_TWO_EXTREME_CONSISTENT_PACKING.md::## 3. Quantified packing and quota supply","research/D298_TWO_EXTREME_CONSISTENT_PACKING.md::## 5. Named controls and exact bounded result"],
  "disposition":["research/FINDINGS.md::## D298 two-extreme consistent bases and colored distance packing","evidence/validation/D298_TWO_EXTREME_PACKING/science-release-001/science-001/DISPOSITIONS.json","evidence/validation/D299_MARKED_SUM_PAIRS/D298_ACCEPTANCE.md"],
  "navigation":["handoffs/CODEX-20261201-d298-two-extreme-packing.md","evidence/validation/D298_TWO_EXTREME_PACKING/REVIEWS_AND_ACCOUNTING.md"],
  "supersedes":[]
}
```

## D299 marked consistent height and distributed sum pairs

**Director accepted at exact scope.** On any actual parity base place the selected root at zero and the chosen other host at height at least `2^(−(h−1))L`, with a branching-sensitive threshold and explicit determinant cap. Integral partial two-row allocation with exact color demands reconstructs actual nonroot pairs and the root residual. The exact two-rank and saturated single-layer cases refine assignment capacity. A sharp above-half obstruction concerns consistent bases. All five registered compact half-height cases attained L=b and admit exact full original and reverse reconstruction. Universal half-height and its compact form remain open. [Proof](D299_MARKED_CONSISTENT_SUM_PAIRS.md) · [Dispositions](../evidence/validation/D299_MARKED_SUM_PAIRS/science-release-001/science-001/DISPOSITIONS.json).

```lcl-capability
{
  "schema":1,
  "id":"K-D299-MARKED-CONSISTENT-SUM-PAIRS",
  "investigations":["D299"],
  "kind":"reconstruction",
  "status":"accepted",
  "title":"Nonadjacent consistent height and exact distributed sum-pair allocation",
  "aliases":["marked height","dyadic path bound","anti-diagonal quotas","pooled partial matching"],
  "mechanism":"Construct a marked consistent branch with dyadic control, preserve the height by exact determinants, and allocate colored pairs on distinct indexed rows.",
  "input":"Actual parity base on a nonleaf core, selected distinct positive-quota hosts, exact actual even remainders and an admitted scale.",
  "topology":"Arbitrary actual lobster cores with distinct marks at the stated numerical capacities.",
  "domain":"Distance-sensitive and unary-sensitive independent base bounds, integral layer equivalence, exact two-rank and saturation supply, sufficient ordered and dispersed quotas, and five optimal compact positives.",
  "ports":"Actual root zero, any marked nonroot host, and each actual nonroot pair parent.",
  "resources":"Equal occupied positive spectra, separate left and right residue rows, exact color counts and unused root palette.",
  "output":"Exact named graceful original and terminating reconstruction over the supplied quota union.",
  "exclusion":"Strictly above half can fail at a three-vertex marked path. Prefix capacity alone is insufficient. Universal half-height and its compact form remain open.",
  "dependencies":["K-D297-ROOT-CONSISTENT-PARITY-BASES","K-D298-TWO-EXTREME-CONSISTENT-PACKING"],
  "compatibility":[],
  "primary":["research/D299_MARKED_CONSISTENT_SUM_PAIRS.md::## 1. Independent marked height","research/D299_MARKED_CONSISTENT_SUM_PAIRS.md::## 3. Exact distributed sum-pair allocation","research/D299_MARKED_CONSISTENT_SUM_PAIRS.md::## 4. Capacity bounds and obstructions","research/D299_MARKED_CONSISTENT_SUM_PAIRS.md::## 6. Exact compact registry and residual"],
  "disposition":["research/FINDINGS.md::## D299 marked consistent height and distributed sum pairs","evidence/validation/D299_MARKED_SUM_PAIRS/science-release-001/science-001/DISPOSITIONS.json","evidence/validation/D300_RESERVED_LAYER/D299_ACCEPTANCE.md"],
  "navigation":["handoffs/CODEX-20261201-d299-marked-sum-pairs.md","evidence/validation/D299_MARKED_SUM_PAIRS/REVIEWS_AND_ACCOUNTING.md"],
  "supersedes":[]
}
```

## D300 exact all-color supply with one reserved allocation layer

**Director accepted at exact scope.** An exact rational colored two-row allocation with integer endpoint bound P rounds to integral exact color counts at P+1. The exact fixed-base optimum satisfies ⌈ρ⌉≤I≤⌈ρ⌉+1. At actual m≥2L(P+2), the layers restore the original named quotas and spectra. The uniform operand takes P=⌈Σ k_u/a_u⌉. Fixed A, C120 and retained-odd O have verified originals/reversals. B and C80 have proved fixed one-layer exclusions, and C gives sharpness for zero-loss rounding. D300 used fixed qualification only. [Director acceptance](../evidence/validation/D301_RESIDUAL_PATHS/D300_ACCEPTANCE.md) · [Proof](D300_RESERVED_LAYER.md) · [Audit](../evidence/validation/D300_RESERVED_LAYER/ARCHIVE_AUDIT.json) · [Handoff](../handoffs/CODEX-20261201-d300-reserved-layer.md).

```lcl-capability
{
  "schema":1,
  "id":"K-D300-ALL-COLOR-RESERVED-LAYER",
  "investigations":["D300"],
  "kind":"reconstruction",
  "status":"accepted",
  "title":"All-color fractional sum-pair allocation with one reserved layer",
  "aliases":["degree relaxation","integral color quotas","fractional endpoint capacity","reserved layer"],
  "mechanism":"Upper-only iterative relaxation keeps exact colors, adds at most one to each individual endpoint budget, and decomposes the integral multiplicities into named reconstruction layers.",
  "input":"Independent actual root-consistent parity base, exact even nonroot remainders, rational legal-cell operand and actual original size.",
  "topology":"Arbitrary original lobster structure at the stated base and fractional-capacity premises.",
  "domain":"Fractional feasibility at capacity P and original m at least 2L(P+2), or unscaled zero-remainder append at L at most m.",
  "ports":"Actual positive-quota root zero and each actual nonroot leaf parent, with no prescribed marked height.",
  "resources":"Exact partition-matroid color totals, distinct left and right endpoint capacities and the remaining root palette.",
  "output":"Integral exact colored pairs on at most P+1 layers and a graceful reconstruction of the same actual original.",
  "exclusion":"The Li–Liu–Yao six-color fixed one-layer example makes the additive layer cost sharp. A failed capacity condition does not exclude ordinary gracefulness or other bases.",
  "dependencies":["K-D297-ROOT-CONSISTENT-PARITY-BASES","K-D299-MARKED-CONSISTENT-SUM-PAIRS"],
  "compatibility":[],
  "primary":["research/D300_RESERVED_LAYER.md::## 1. Rounding with exact color totals","research/D300_RESERVED_LAYER.md::## 2. Named reconstruction at the actual original size","research/D300_RESERVED_LAYER.md::## 3. Independent fractional operand and precise complement","research/D300_RESERVED_LAYER.md::## 4. Fixed controls and scope"],
  "disposition":["research/FINDINGS.md::## D300 exact all-color supply with one reserved allocation layer","evidence/validation/D300_RESERVED_LAYER/ARCHIVE_AUDIT.json","evidence/validation/D301_RESIDUAL_PATHS/D300_ACCEPTANCE.md"],
  "navigation":["handoffs/CODEX-20261201-d300-reserved-layer.md","evidence/validation/D300_RESERVED_LAYER/ACCOUNTING.md"],
  "supersedes":[]
}
```

## D301 quota-adaptive core placement and residual resource paths

**Director accepted at exact symbolic scope. Computational outcomes remain PROVISIONAL.** At a supplied actual core placement, an exact residual bijection decomposes into at most s directed resource paths and exact host-colored cycles. The positive-K capacity bounds separate the registered cohort from the canonical D299/D300 gates. The independently supplied P3 family excludes every fixed endpoint band at large magnitudes. Novel ordinary coverage is not claimed. All six Discovery evaluations returned four provisional placements; all six holdouts returned no witness on the single frozen selector. The separate symbolic Development argument excludes that selector on actual core A throughout independent α,β≥2. Other placements and ordinary suppliers remain open or retained at their exact scope. [Proof](D301_QUOTA_ADAPTIVE_RESIDUAL_PATHS.md) · [Development](../evidence/validation/D301_RESIDUAL_PATHS/DEVELOPMENT.md) · [Audit](../evidence/validation/D301_RESIDUAL_PATHS/AUDIT_RESULTS.json).

```lcl-capability
{
  "schema":1,
  "id":"K-D301-RESIDUAL-RESOURCE-PATHS",
  "investigations":["D301"],
  "kind":"reconstruction",
  "status":"accepted",
  "title":"Named residual resource paths and limits of quota block ends",
  "aliases":["directed palette paths","exact core positions","quota-adaptive placement","forced high tail"],
  "mechanism":"A supplied core fixes label and difference vacancies. An exact host-colored allocation decomposes into paths between their symmetric difference and cycles on the overlap.",
  "input":"Actual named nonleaf core and original quotas at the actual size, with a supplied injective placement containing a core zero and distinct original core differences.",
  "topology":"Arbitrary actual nonleaf caterpillar cores and named pendants for the conditional consumer.",
  "domain":"Fixed-core allocation equivalence, forced high-tail screen, and exact P3 fixed-band and core A selector obstructions. Discovery outputs are provisional.",
  "ports":"Actual zero core vertex may have zero quota; each arc retains its actual physical host.",
  "resources":"Both unused palettes and exact per-host quotas, paths from S minus A to A minus S, and cycles on their overlap.",
  "output":"Named exact original reconstruction for any supplied feasible allocation and exact limitations on two placement hypotheses.",
  "exclusion":"P3 unequal quotas refute fixed-width bands. Core A with independent alpha,beta at least two excludes the declared canonical sweep block-end selector only.",
  "dependencies":["K-D300-ALL-COLOR-RESERVED-LAYER"],
  "compatibility":[],
  "primary":["research/D301_QUOTA_ADAPTIVE_RESIDUAL_PATHS.md::## Capacity obstruction and starting formulation","research/D301_QUOTA_ADAPTIVE_RESIDUAL_PATHS.md::## Fixed endpoint-band obstruction on an independently supplied original","evidence/validation/D301_RESIDUAL_PATHS/DEVELOPMENT.md"],
  "disposition":["research/FINDINGS.md::## D301 quota-adaptive core placement and residual resource paths","evidence/validation/D301_RESIDUAL_PATHS/AUDIT_RESULTS.json","evidence/validation/D302_TRANSFER_RENEWAL/D301_ACCEPTANCE.md"],
  "navigation":["handoffs/CODEX-20261201-d301-residual-paths.md","evidence/validation/D301_RESIDUAL_PATHS/CLOSEOUT.md"],
  "supersedes":[]
}
```

## D302 independent caterpillar sources and restricted transfer renewal

**Director accepted at exact symbolic scope and provisional custody.** Any actual lobster core supplies a graceful auxiliary caterpillar by concentrating its original pendant count at the first vertex of a declared core spine. The relaxed compact exact-spectrum state admits named pendant transfers and one/two-cut isometries through repeated coordinates. The fixed P4 route demonstrates R-enabled renewal. The two provisional A histories use T only from the reverse sweep S. For actual core A and positive quotas `(2,0,0,1,α,β)` with odd sum α+β, the reviewed construction and parity converse give reachability from S by T only exactly when α is odd. Nine registered goals remain INCOMPLETE for the bounded T/R predicate. [Director acceptance](../evidence/validation/D303_CORE_SPECTRUM_EXCHANGE/D302_ACCEPTANCE.md) · [Proof](../evidence/validation/D302_TRANSFER_RENEWAL/SELECTION_AND_PROOFS.md) · [Development](../evidence/validation/D302_TRANSFER_RENEWAL/DEVELOPMENT.md) · [Independent audit](../evidence/validation/D302_TRANSFER_RENEWAL/AUDIT_RESULTS.json).

```lcl-capability
{
  "schema":1,
  "id":"K-D302-CATERPILLAR-TRANSFER-RENEWAL",
  "investigations":["D302"],
  "kind":"reconstruction",
  "status":"accepted",
  "title":"Independent caterpillar seeds and exact-state transfer renewal",
  "aliases":["compact colliding coordinates","reverse caterpillar sweep","odd-total core A","even-host parity"],
  "mechanism":"Sweep an actual auxiliary caterpillar, transfer named token occurrences or renew coordinates through signed cut isometries, and require an ordinary endpoint on the actual named original.",
  "input":"Actual nonleaf caterpillar core, declared witnessing spine, retained core names and independently frozen original pendant names and quotas.",
  "topology":"Arbitrary actual lobster cores for source and conditional move theorems, named P4 and core A for quantified successful routes.",
  "domain":"Independent L and S, exact T and R preservation, P4 collision bridge, and canonical S T-only for positive core-A alpha,beta of odd sum with alpha odd. Discovery histories remain provisional.",
  "ports":"Fix every core name. Token quotient is equivariant only for token permutations, and the endpoint maps each token to a name at its actual host.",
  "resources":"Exact edge magnitudes in a compact span, retained token occurrence multiplicities and separate endpoint injectivity.",
  "output":"Independent auxiliary seeds, conditional exact original reconstruction and a parity-classified unbounded transfer slice.",
  "exclusion":"L has no first T move. Fixed S cannot reach odd-total A quotas with even alpha by T only. Nine goals remain incomplete for the registered T/R search.",
  "dependencies":[],
  "compatibility":[],
  "primary":["evidence/validation/D302_TRANSFER_RENEWAL/SELECTION_AND_PROOFS.md","evidence/validation/D302_TRANSFER_RENEWAL/DEVELOPMENT.md"],
  "disposition":["research/FINDINGS.md::## D302 independent caterpillar sources and restricted transfer renewal","evidence/validation/D302_TRANSFER_RENEWAL/AUDIT_RESULTS.json","evidence/validation/D303_CORE_SPECTRUM_EXCHANGE/D302_ACCEPTANCE.md"],
  "navigation":["handoffs/CODEX-20261202-d302-transfer-renewal.md","evidence/validation/D302_TRANSFER_RENEWAL/CLOSEOUT.md"],
  "supersedes":[]
}
```

## D303 parity-guided core-spectrum exchange and simultaneous reconstruction

**Director accepted at exact symbolic scope and provisional custody.** The original degree parity reorganizes as an exact sum of magnitudes of physically marked cuts plus a root term. Under its actual premises an odd marked sum admits an abstract parity repair on at most two core edges. Anchored component integration and simultaneous colored quotas give a conditional original-size consumer. A23, B23, C30, D and E retain provisional endpoints. The quantified core-A exchange swaps `m−2,m−1` on actual S cuts and completes exactly for even α on the positive odd-total domain with β≥3. β=1, even totals and general geometry/quotas are outside the theorem. [Director acceptance](../evidence/validation/D304_FOLDED_COLUMN_GROWTH/D303_ACCEPTANCE.md) · [Cut proofs](../evidence/validation/D303_CORE_SPECTRUM_EXCHANGE/SELECTION_AND_PROOFS.md) · [Quantified proof](../evidence/validation/D303_CORE_SPECTRUM_EXCHANGE/DEVELOPMENT.md) · [Audit](../evidence/validation/D303_CORE_SPECTRUM_EXCHANGE/AUDIT_RESULTS.json).

```lcl-capability
{
  "schema":1,
  "id":"K-D303-PARITY-CORE-SPECTRUM-EXCHANGE",
  "investigations":["D303"],
  "kind":"reconstruction",
  "status":"accepted",
  "title":"Parity-guided named core exchange and exact host quotas",
  "aliases":["marked cut parity","anchored two-cut spectrum swap","core A even alpha","simultaneous colored reconstruction"],
  "mechanism":"Integrate signed replacement edge weights between anchored actual core components and fill both residual palettes by a host-colored bijection.",
  "input":"Actual nonleaf caterpillar core, original host quotas, independently swept L/S placements and actual chosen one or two cuts.",
  "topology":"Arbitrary actual lobster cores for the parity identity and conditional consumer; named core A for the quantified constructive exchange.",
  "domain":"Exact cut parity and abstract distinct spectral repair; restricted anchored geometry and exact simultaneous reconstruction. Core A, positive alpha,beta with odd sum and beta at least three, supplies the exchanged fixed placement exactly for even alpha. Five finite certificates remain provisional.",
  "ports":"Retain the fixed core names and the seed zero component; each residual arc preserves its literal actual host and leaf name.",
  "resources":"Distinct original-size labels and weights, chosen marked edge weights, and exact separate host quotas.",
  "output":"A parity identity and spectral correction, a conditional original consumer and a quantified independent actual core-A two-cut supply.",
  "exclusion":"At odd m the same assigned magnitudes cannot change marked parity by signs alone. Unchanged S with even alpha and odd total has no actual completion; exchanged S with odd alpha on the stated domain cannot complete. No general cut-menu or ordinary exclusion.",
  "dependencies":["K-D302-CATERPILLAR-TRANSFER-RENEWAL","K-D301-RESIDUAL-RESOURCE-PATHS"],
  "compatibility":[],
  "primary":["evidence/validation/D303_CORE_SPECTRUM_EXCHANGE/SELECTION_AND_PROOFS.md","evidence/validation/D303_CORE_SPECTRUM_EXCHANGE/DEVELOPMENT.md"],
  "disposition":["research/FINDINGS.md::## D303 parity-guided core-spectrum exchange and simultaneous reconstruction","evidence/validation/D303_CORE_SPECTRUM_EXCHANGE/AUDIT_RESULTS.json","evidence/validation/D304_FOLDED_COLUMN_GROWTH/D303_ACCEPTANCE.md"],
  "navigation":["handoffs/CODEX-20261202-d303-core-spectrum-exchange.md","evidence/validation/D303_CORE_SPECTRUM_EXCHANGE/CLOSEOUT.md"],
  "supersedes":[]
}
```

## D304 folded-column insertion and independent multi-quota growth

**Director accepted the exact symbolic scope and provisional custody.** The independently checked construction starts with an actual named exact completion on fixed mixed endpoint bands and an exact pure anchor seam. Insertion and direct or buffered recoloring supply independent even growth above an explicit fixed overhead vector in one parity/support class. Both outer seams survive guarded insertion. Universal fixed-band seam supply fails on the even endpoint-only P3 class, which retains ordinary gracefulness by D301. B/D/E/H supplied four provisional base/seam certificates. None supplies arbitrary initial bases or changes accepted ordinary coverage. [Proof](../evidence/validation/D304_FOLDED_COLUMN_GROWTH/SELECTION_AND_PROOFS.md) · [Renewal](../evidence/validation/D304_FOLDED_COLUMN_GROWTH/SEAM_RENEWAL.md) · [Closeout](../evidence/validation/D304_FOLDED_COLUMN_GROWTH/CLOSEOUT.md) · [D304 acceptance](../evidence/validation/D305_CONSISTENT_BAND_SUPPLY/D304_ACCEPTANCE.md).

```lcl-capability
{
  "schema":1,
  "id":"K-D304-FOLDED-COLUMN-GROWTH",
  "investigations":["D304"],
  "kind":"reconstruction",
  "status":"accepted",
  "title":"Pure folded-column seam and independent even quota growth",
  "aliases":["pure anchor crossing mask","two-lane column insertion","buffered same-type recoloring","fixed parity and support growth orthant"],
  "mechanism":"Splice the exact pure anchor crossing pattern. Use direct opposite-host pairs or a buffer to recolor both label lanes without changing the two difference targets.",
  "input":"Independently supplied exact named completion, fixed integral endpoint offsets in 0..B, m at least 16B, actual retained low zero, both active types and a pure interior anchor seam.",
  "topology":"Fixed actual nonleaf caterpillar core with pendant additions at existing active original hosts.",
  "domain":"Independent nonnegative pair increments above the stated fixed overhead, retaining support and parity. Guarded growth preserves both outer seams. B/D/E/H base predicates are provisional.",
  "ports":"Actual core, host and old leaf names, exact signed folded source and difference slots, anchor and opposite active buffer.",
  "resources":"Separate old and added label and difference palettes; exact crossing-mask type and positions; finite blocks with fixed overhead at the anchor and buffer.",
  "output":"Named enlarged originals at their actual size and two usable seams, conditional on the input base and exact seam.",
  "exclusion":"The actual P3 with positive even endpoint quotas and middle zero cannot admit the fixed-band mixed-type pure-seam premises. D301 independently supplies the obstructing ordinary originals. Independent arbitrary bases, sparse quotas and changing offset scales remain open.",
  "dependencies":["K-D296-NONUNIFORM-AFFINE-STRIPS","K-D301-RESIDUAL-RESOURCE-PATHS"],
  "compatibility":[],
  "primary":["evidence/validation/D304_FOLDED_COLUMN_GROWTH/SELECTION_AND_PROOFS.md","evidence/validation/D304_FOLDED_COLUMN_GROWTH/SEAM_RENEWAL.md"],
  "disposition":["research/FINDINGS.md::## D304 folded-column insertion and independent multi-quota growth","evidence/validation/D304_FOLDED_COLUMN_GROWTH/AUDIT_RESULTS.json","evidence/validation/D305_CONSISTENT_BAND_SUPPLY/D304_ACCEPTANCE.md"],
  "navigation":["handoffs/CODEX-20261202-d304-folded-column-growth.md","evidence/validation/D304_FOLDED_COLUMN_GROWTH/CLOSEOUT.md"],
  "supersedes":[]
}
```

## D305 independent consistent-band initialization and structural support

**Director accepted the exact mathematical scope and provisional custody.** Named paired children give a mixed-band consistent base and an exact zero-anchor seam wherever an active root has an eligible actual child. The explicit dense threshold F(s) therefore suffices for arbitrary independent full-positive quotas on an arbitrary actual core, with separate support/parity thresholds under the same eligibility rule. The forced high tail also implies adjacency of actual zero and maximum-core vertices, including cases with H<m. All four noneligible science supports J/K/L/M supplied provisional affine bases; their scale transfer is conditional on the actual supplied formal palettes. [Proofs](../evidence/validation/D305_CONSISTENT_BAND_SUPPLY/PROOFS.md) · [Audit](../evidence/validation/D305_CONSISTENT_BAND_SUPPLY/AUDIT_RESULTS.json) · [Closeout](../evidence/validation/D305_CONSISTENT_BAND_SUPPLY/CLOSEOUT.md) · [D305 acceptance](../evidence/validation/D306_SPARSE_PRESERVING_GROWTH/D305_ACCEPTANCE.md).

```lcl-capability
{
  "schema":1,
  "id":"K-D305-INDEPENDENT-CONSISTENT-BAND-SUPPLY",
  "investigations":["D305"],
  "kind":"standalone-supplier",
  "status":"accepted",
  "title":"Independent consistent bands and zero-anchor seams on eligible supports",
  "aliases":["finite rational dyadic grid","structural high child eligibility","dense all-positive threshold","separate affine palettes","maximum-core adjacency"],
  "mechanism":"Choose actual high children recursively and pair actual children for equal label and weight resources. Complete exact unused palettes at zero and apply accepted D304.",
  "input":"Actual nonleaf core, support and quota parity, an actual active root with an eligible child, and literal target quotas at or above the constructed vector.",
  "topology":"Any actual nontrivial lobster core satisfying the eligible-root support rule. Full-positive support always satisfies it.",
  "domain":"Independent even growth above explicit support/parity thresholds. Uniform F(s) for full-positive supports. Four noneligible affine certificates are provisional.",
  "ports":"Actual active zero root, physical high child selections, actual retained and remaining pendant names, exact pure zero seam and opposite active buffer.",
  "resources":"Distinct formal positive palettes, bounded rational grid, two separated endpoint bands, delayed integral midpoints, and equal leftover palettes at zero.",
  "output":"An independently supplied base/seam and exact original reconstruction above threshold. A separate necessary maximum-core adjacency test and exact affine consumer.",
  "exclusion":"The recursive rule does not apply when every active host is a core leaf and all inactive internal degrees are even. This is a restriction of the selector. General noneligible and sparse support supply remain open.",
  "dependencies":["K-D297-ROOT-CONSISTENT-PARITY-BASES","K-D304-FOLDED-COLUMN-GROWTH","K-D301-RESIDUAL-RESOURCE-PATHS"],
  "compatibility":[],
  "primary":["evidence/validation/D305_CONSISTENT_BAND_SUPPLY/PROOFS.md","evidence/validation/D305_CONSISTENT_BAND_SUPPLY/SCALE_LIFT.md"],
  "disposition":["research/FINDINGS.md::## D305 independent consistent-band initialization and structural support","evidence/validation/D305_CONSISTENT_BAND_SUPPLY/AUDIT_RESULTS.json","evidence/validation/D306_SPARSE_PRESERVING_GROWTH/D305_ACCEPTANCE.md"],
  "navigation":["handoffs/CODEX-20261202-d305-consistent-band-supply.md","evidence/validation/D305_CONSISTENT_BAND_SUPPLY/CLOSEOUT.md"],
  "supersedes":[]
}
```


## D306 selected-host growth and effective full-positive magnitude reduction

**Director accepted the exact mathematical scope and provisional custody.** D304 insertion restricted to selected hosts keeps every other quota and old name. A two-state marked physical-child criterion supplies a consistent mixed-band base and first pure seam wherever it holds. Every full-positive core satisfies it for any grow set of size at least two. The separate retained-tree determinant supplier handles a singleton growing set. Thus any possible nongraceful full-positive original with s core edges has all quotas below the explicit computable L_(s+1). Core size, the finite per-size residuals and arbitrary zero-quota faces remain open. N1–N4 have independently audited PROVISIONAL affine bases, used only as conditional operands on their exact fixed faces. The exact proved D306 suppliers are accepted. The provisional bases do not supply a general noneligible selector. [D306 acceptance](../evidence/validation/D307_STRUCTURAL_AFFINE_REALIZABILITY/D306_ACCEPTANCE.md) · [Proofs](../evidence/validation/D306_SPARSE_PRESERVING_GROWTH/PROOFS.md) · [Closeout](../evidence/validation/D306_SPARSE_PRESERVING_GROWTH/CLOSEOUT.md).

```lcl-capability
{
  "schema":1,
  "id":"K-D306-SELECTED-GROWTH-MAGNITUDE-REDUCTION",
  "investigations":["D306"],
  "kind":"standalone-supplier",
  "status":"accepted",
  "title":"Selected-host growth and effective full-positive magnitude reduction",
  "aliases":["marked high child dynamic program","fixed actual quota","finite magnitude residual","pure zero seam"],
  "mechanism":"Construct marked physical child witnesses and independent consistent bands, then insert only selected-host D304 blocks. Freeze small coordinates with an explicit monotone threshold.",
  "input":"An actual nonleaf caterpillar core, exact quotas off the grow set, and prescribed positive grow parities. A nontrivial selected-host construction requires the exact marked criterion.",
  "topology":"Arbitrary actual lobster core with full-positive support, or a fixed support face satisfying marked pairing. A singleton grow set uses the separate retained-tree determinant supplier.",
  "domain":"Explicit grow orthants with literal fixed quotas and a computable finite per-core-size magnitude residual for full-positive support.",
  "ports":"Actual zero root, growing opposite buffer, physical retained and remaining leaf names, exact zero-anchor pure seam.",
  "resources":"Separate exact positive palettes; finite dyadic rational grids, delayed actual pendant midpoints and disjoint folded-column blocks.",
  "output":"Named independent supplier on the admitted faces and a finite magnitude reduction on each full-positive core size. Four provisional complement inputs.",
  "exclusion":"No universal supply, bound on core size or classification of the finite residual. Noneligible zero faces and other offset regimes remain. D304 fixed-band P3 obstruction retained.",
  "dependencies":["K-D297-ROOT-CONSISTENT-PARITY-BASES","K-D304-FOLDED-COLUMN-GROWTH","K-D305-INDEPENDENT-CONSISTENT-BAND-SUPPLY"],
  "compatibility":[],
  "primary":["evidence/validation/D306_SPARSE_PRESERVING_GROWTH/PROOFS.md"],
  "disposition":["research/FINDINGS.md::## D306 selected-host growth and effective full-positive magnitude reduction","evidence/validation/D306_SPARSE_PRESERVING_GROWTH/CLOSEOUT.md","evidence/validation/D306_SPARSE_PRESERVING_GROWTH/AUDIT_RESULTS.json","evidence/validation/D307_STRUCTURAL_AFFINE_REALIZABILITY/D306_ACCEPTANCE.md"],
  "navigation":["evidence/validation/D306_SPARSE_PRESERVING_GROWTH/DECISION.md","handoffs/CODEX-20261202-d306-sparse-preserving-growth.md"],
  "supersedes":[]
}
```

## D307 structural barrier reduction and width-independent affine realizability

**Director accepted at exact scope.** On an actual caterpillar core, D306 marked eligibility for two or more growers is exactly the existence of two growers in one component after deleting inactive even-degree vertices analytically. The magnitude reduction covers barrier-free supports and otherwise bounds the number of potentially large coordinates per component. Prescribed retained trees admit a pure-zero-seam base with a marked high grow host exactly when a finite signed affine system has positive low coordinates and no unavoidable same-class collision. A determinant bound supplies finite width whenever such a base exists. The P3 endpoint-only obstruction holds at both positive parities and retains its independent ordinary bypass. X1–X4 remain PROVISIONAL exact formal and literal inputs, with conditional growth at their particular fixed quotas. [Proofs](../evidence/validation/D307_STRUCTURAL_AFFINE_REALIZABILITY/PROOFS.md) · [Closeout](../evidence/validation/D307_STRUCTURAL_AFFINE_REALIZABILITY/CLOSEOUT.md).

```lcl-capability
{
  "schema":1,
  "id":"K-D307-BARRIER-AFFINE-SEAM",
  "investigations":["D307"],
  "kind":"standalone-supplier",
  "status":"accepted",
  "title":"Marked structural barriers and width-independent affine seam decision",
  "aliases":["pure zero anchor","barrier-separated quota reduction","signed affine kernel","Fourier-Motzkin"],
  "mechanism":"Find actual grow hosts connected without inactive even-degree vertices; separately decide specified retained counts using finite signed slope ownership and exact rational feasibility.",
  "input":"Actual nonleaf caterpillar core, growing support and parities, exact fixed quotas; for affine realizability an actual root and every retained nonroot leaf name and count.",
  "topology":"Arbitrary actual caterpillar cores of lobsters; exact barrier components are analytical and preserve the original graph.",
  "domain":"Exact D306 local marked grammar, barrier-free fixed-size magnitude reduction and pure-zero-seam feasibility on one specified retained tree and grow set.",
  "ports":"Actual zero root, actual marked high grow host, distinct signed actual edge-to-vertex ownership and exact seam.",
  "resources":"Two exact positive palettes, rational nullspace and strict low cone, collision-free class offsets, determinant finite width, literal root fill and selected folded growth.",
  "output":"Finite magnitude residual or separated face, plus an exact finite affine decision at supplied retained counts and conditional same-face growth.",
  "exclusion":"P3 endpoint-only support cannot have a high marked endpoint at either parity in this band architecture. No arbitrary retained-count selection, core-size bound or certified computational negative. X1 through X4 stay provisional.",
  "dependencies":["K-D306-SELECTED-GROWTH-MAGNITUDE-REDUCTION","K-D304-FOLDED-COLUMN-GROWTH","K-D301-RESIDUAL-RESOURCE-PATHS"],
  "compatibility":[],
  "primary":["evidence/validation/D307_STRUCTURAL_AFFINE_REALIZABILITY/PROOFS.md"],
  "disposition":["research/FINDINGS.md::## D307 structural barrier reduction and width-independent affine realizability","evidence/validation/D307_STRUCTURAL_AFFINE_REALIZABILITY/CLOSEOUT.md","evidence/validation/D307_STRUCTURAL_AFFINE_REALIZABILITY/AUDIT_RESULTS.json","evidence/validation/D308_NONLOCAL_SUBTREE_BRIDGES/D307_ACCEPTANCE.md"],
  "navigation":["evidence/validation/D307_STRUCTURAL_AFFINE_REALIZABILITY/DECISION.md","handoffs/CODEX-20261202-d307-structural-affine-realizability.md"],
  "supersedes":[]
}
```

## D308 nonlocal consistent-subtree bridges and common-center reduction

**Director-accepted at the exact symbolic scope.** An independent missing-maximum middle subtree and three exact edge differences supply a marked high host across separated actual paths of length at least three, using the same D306 quota bound and preserving all fixed quotas and physical names. The existing magnitude recurrence now leaves a finite residual or a common inactive even-degree center shared by all remaining growing hosts. A possible nongraceful original with at least two large coordinates has those hosts in this common-center configuration. Y1 remains provisional literal, Y2/Y3 provisional formal-only, and Y4 INCOMPLETE at the shared elimination-row cap. Arbitrary common-center supply, the finite residual, unbounded core size and the remaining ordinary complement are open. [Proofs](../evidence/validation/D308_NONLOCAL_SUBTREE_BRIDGES/PROOFS.md) · [Closeout](../evidence/validation/D308_NONLOCAL_SUBTREE_BRIDGES/CLOSEOUT.md).

```lcl-capability
{
  "schema":1,
  "id":"K-D308-NONLOCAL-SUBTREE-BRIDGE",
  "investigations":["D308"],
  "kind":"standalone-supplier",
  "status":"accepted",
  "title":"Nonlocal consistent-subtree bridge and common-center reduction",
  "aliases":["missing maximum subtree","physical three-edge bridge","common inactive center","distance-three separated growers"],
  "mechanism":"Construct the actual middle subtree with independently equal positive inventories minus its maximum. Insert three exact bridge weights to close both palettes and recover a marked high growth port.",
  "input":"Actual nonleaf caterpillar core, fixed quotas and growing parities, with two actual selected hosts at distance at least three.",
  "topology":"Arbitrary actual caterpillar cores including zero barriers and fixed off-path subtrees.",
  "domain":"Independent selected growth at sufficient quotas under the unchanged D306 magnitude bound; finite residual or all remaining growing hosts share an inactive even-degree center.",
  "ports":"Actual zero root, original barrier and middle subtree ports, physical high terminal and retained special leaf.",
  "resources":"One missing positive maximum, distinct low dyadic classes, high offsets, exact signed affine ownership, pure zero seam and guarded folded growth.",
  "output":"Exact named independent ordinary supplier on the stated threshold domain and a quantified common-center necessary condition for a possible nongraceful original with two or more large quotas.",
  "exclusion":"The reduction gives no arbitrary common-center supply, residual decision or bound on structural size. Y1–Y3 provisional, Y4 INCOMPLETE under a shared resource cap.",
  "dependencies":["K-D297-ROOT-CONSISTENT-PARITY-BASES","K-D304-FOLDED-COLUMN-GROWTH","K-D306-SELECTED-GROWTH-MAGNITUDE-REDUCTION","K-D307-BARRIER-AFFINE-SEAM"],
  "compatibility":[],
  "primary":["evidence/validation/D308_NONLOCAL_SUBTREE_BRIDGES/PROOFS.md"],
  "disposition":["research/FINDINGS.md::## D308 nonlocal consistent-subtree bridges and common-center reduction","evidence/validation/D308_NONLOCAL_SUBTREE_BRIDGES/CLOSEOUT.md","evidence/validation/D308_NONLOCAL_SUBTREE_BRIDGES/AUDIT_RESULTS.json","evidence/validation/D309_COMMON_CENTER_EXCHANGE/D308_ACCEPTANCE.md"],
  "navigation":["evidence/validation/D308_NONLOCAL_SUBTREE_BRIDGES/DECISION.md","handoffs/CODEX-20261202-d308-nonlocal-subtree-bridges.md"],
  "supersedes":[]
}
```

## D309 common-center exchanges and all-support finite magnitude reduction

**Director-accepted at exact symbolic scope.** Exact named common-center exchanges supply independently selected growth on every such face other than the accepted P3 architectural exclusion, which has the independent ordinary D290 sweep. The degree-four double-barrier and degree-two odd-child extensions close the gaps in the initial seeds without increasing retained quotas or the uniform D306 bound. Combined with D306–D308, every original with fixed core size s and any quota ≥L_(s+1) has ordinary supply, for every support. The finite-at-each-s residual, unbounded core size and the ordinary complement of the accepted supplier union remain. D309 also derives a separate by-hand witness for Y4-y-base and its frozen reversal and exact selected growth interface at width 27. D308 Y4 remains historically INCOMPLETE. [Proofs](../evidence/validation/D309_COMMON_CENTER_EXCHANGE/PROOFS.md) · [Literal Y4](../evidence/validation/D309_COMMON_CENTER_EXCHANGE/Y4_SYMBOLIC.md).

```lcl-capability
{
  "schema":1,
  "id":"K-D309-COMMON-CENTER-MAGNITUDE",
  "investigations":["D309"],
  "kind":"standalone-supplier",
  "status":"accepted",
  "title":"Common-center exchanges and all-support finite magnitude reduction",
  "aliases":["four-neighbor exchange","degree-two center exchange","common center fixed quota","all-support magnitude reduction"],
  "mechanism":"Exact named seed ownership and paired-child completion produce pure zero seams for selected growth; a D290 ordinary bypass handles the P3 seam exception.",
  "input":"Actual nonleaf caterpillar core, exact fixed quotas off the grow set, and positive growing parities.",
  "topology":"Arbitrary actual caterpillar core with growers at neighbors of one inactive even-degree center; combined reduction across all cores at each fixed size.",
  "domain":"Common-center selected growth above unchanged A(s,P), or ordinary P3 bypass; combined ordinary supply when some actual quota reaches L_(s+1).",
  "ports":"Actual zero grow root, opposite high grow buffer, named reserved core or pendant children.",
  "resources":"Exact positive seed palettes, dyadic classes, signed affine ownership, pure zero seam and selected guarded growth.",
  "output":"Exact named ordinary labelings on the stated domain and an effective finite magnitude residual for every support at fixed s.",
  "exclusion":"D307 P3 architectural exclusion persists; no finite magnitude residual decision or bound on core size. The separate Y4 literal proof leaves its historical Discovery INCOMPLETE.",
  "dependencies":["K-D304-FOLDED-COLUMN-GROWTH","K-D305-INDEPENDENT-CONSISTENT-BAND-SUPPLY","K-D306-SELECTED-GROWTH-MAGNITUDE-REDUCTION","K-D307-BARRIER-AFFINE-SEAM","K-D308-NONLOCAL-SUBTREE-BRIDGE"],
  "compatibility":[],
  "primary":["evidence/validation/D309_COMMON_CENTER_EXCHANGE/PROOFS.md","evidence/validation/D309_COMMON_CENTER_EXCHANGE/Y4_SYMBOLIC.md"],
  "disposition":["research/FINDINGS.md::## D309 common-center exchanges and all-support finite magnitude reduction","evidence/validation/D309_COMMON_CENTER_EXCHANGE/CLOSEOUT.md","evidence/validation/D310_CORE_EDGE_SPLIT/D309_ACCEPTANCE.md"],
  "navigation":["evidence/validation/D309_COMMON_CENTER_EXCHANGE/DECISION.md","handoffs/CODEX-20261202-d309-common-center-exchange.md"],
  "supersedes":[]
}
```

## D310 universal actual core-edge contraction and adaptive split

**Director-accepted at exact symbolic scope.** Every actual core edge contracts to a named lobster with exactly one fewer core edge. An exact adaptive rank gap and two-host released palette characterize the declared split, with an independent compatible terminal-path selector on the ordinary caterpillar domain. In the provisional batch, 36 edges retain both successes and complete local failures; 19 also retain full-only contrasts. Seven originals exhibit this label sensitivity on every edge. Two C4-2 streams are INCOMPLETE before any quotient. Arbitrary branching-core compatibility, the residual-domain H_R and H_E questions, and universal ordinary coverage remain open. [Proofs](../evidence/validation/D310_CORE_EDGE_SPLIT/PROOFS.md) · [Interpretation](../evidence/validation/D310_CORE_EDGE_SPLIT/INTERPRETATION.md) · [Audit](../evidence/validation/D310_CORE_EDGE_SPLIT/AUDIT_SUMMARY.json).

```lcl-capability
{
  "schema":1,
  "id":"K-D310-CORE-EDGE-ADAPTIVE-SPLIT",
  "investigations":["D310"],
  "kind":"conditional-consumer",
  "status":"accepted",
  "title":"Universal actual core-edge contraction and adaptive split",
  "aliases":["strict core-size reduction","rank-gapped split","released two-host palette","compatible quotient"],
  "mechanism":"Contract one actual nonleaf-core edge and restore its named endpoints by a rank insertion, ordered host-pair choice and exact two-host allocation.",
  "input":"Named original lobster and actual core edge, plus independently supplied graceful quotient labeling.",
  "topology":"Every actual lobster with a nonempty nonleaf-core edge set. Terminal path cores have an independent compatible sweep.",
  "domain":"Universal structural contraction. Exact finite reconstruction within the selected gap and released-label model.",
  "ports":"Two actual original nonleaf hosts, their exact incidences and pendant pools, and one actual merged quotient vertex.",
  "resources":"Rank gap, unaffected difference intervals, actual fixed edges and both unused label and difference palettes.",
  "output":"Strictly smaller actual core and a literal exact lift when the independently supplied quotient labeling passes the consumer.",
  "exclusion":"Compatible quotient selection remains open for arbitrary branching cores. The bounded audit is provisional, with two C4-2 caps and unvisited suffixes.",
  "dependencies":[],
  "compatibility":[],
  "primary":["evidence/validation/D310_CORE_EDGE_SPLIT/PROOFS.md","evidence/validation/D310_CORE_EDGE_SPLIT/INTERPRETATION.md","references/upstream/mdl/N226_R226_two_host_completion.md"],
  "disposition":["research/FINDINGS.md::## D310 universal actual core-edge contraction and adaptive split","evidence/validation/D310_CORE_EDGE_SPLIT/CLOSEOUT.md","evidence/validation/D311_GLOBAL_RELEASE_RECONSTRUCTION/D310_ACCEPTANCE.md"],
  "navigation":["evidence/validation/D310_CORE_EDGE_SPLIT/DECISION.md","handoffs/CODEX-20261202-d310-core-edge-split.md"],
  "supersedes":[]
}
```

## D311 global projected release and bounded endpoint repair

**Director-accepted at exact symbolic and recovery scope.** Global release consumes only the unchanged quotient core projection, with exact residual colors, gap screens and parity. Endpoints supply a partial matching with defect at most q_u+q_v+k+3. Exact colored augmenting paths and cycles give the displacement law. Terminal relays and a root-zero reservoir give scoped independent supply and capacity-based renewal. On the 72 fixed provisional operands, 21 of 36 local failures were rescued, 15 still failed joint allocation, and 12 of 57 global positives require interior gaps. Arbitrary branch compatibility and ordinary residual coverage remain open. [Proof](../evidence/validation/D311_GLOBAL_RELEASE_RECONSTRUCTION/PROOFS.md) · [Interpretation](../evidence/validation/D311_GLOBAL_RELEASE_RECONSTRUCTION/INTERPRETATION.md).

```lcl-capability
{
  "schema":1,
  "id":"K-D311-GLOBAL-RELEASE-ENDPOINT",
  "investigations":["D311"],
  "kind":"conditional-consumer",
  "status":"accepted",
  "title":"Global projected release and bounded endpoint repair",
  "aliases":["global core projection","pendant release","bounded augmenting paths","root-zero terminal reservoir"],
  "mechanism":"Preserve only transported unchanged actual core coordinates and recover exact pendant counts by a colored perfect matching.",
  "input":"Literal original lobster, selected actual contraction and an independently supplied quotient core projection.",
  "topology":"All actual core-edge contractions, with separate terminal-port sufficient domains.",
  "domain":"Exact global conditional split, endpoint deficiency and displacement, explicit reflected and root-zero terminal supplies under capacity.",
  "ports":"Actual split endpoints, unchanged actual core hosts and their original pendant pools.",
  "resources":"Both exact unused alphabets, colored edges and endpoint old partial matching.",
  "output":"Named original and reversal at each passing state, with exact optimization under complete paired accounting.",
  "exclusion":"Deficiency does not bound path lengths or required cycles. Arbitrary branching compatibility is open. All 72 completed computational predicates are provisional.",
  "dependencies":["K-D310-CORE-EDGE-ADAPTIVE-SPLIT","K-D309-COMMON-CENTER-MAGNITUDE"],
  "compatibility":[],
  "primary":["evidence/validation/D311_GLOBAL_RELEASE_RECONSTRUCTION/PROOFS.md","evidence/validation/D311_GLOBAL_RELEASE_RECONSTRUCTION/INTERPRETATION.md"],
  "disposition":["research/FINDINGS.md::## D311 global projected release and bounded endpoint repair","evidence/validation/D311_GLOBAL_RELEASE_RECONSTRUCTION/CLOSEOUT.md","evidence/validation/D312_PHASE_BALANCED_MATCHING/D311_ACCEPTANCE.md"],
  "navigation":["evidence/validation/D311_GLOBAL_RELEASE_RECONSTRUCTION/DECISION.md","handoffs/CODEX-20261202-d311-global-release.md"],
  "supersedes":[]
}
```


## D312 phase balance and exact nonlocal reconstruction

**Director-accepted at exact symbolic scope.** Every finite tree of order at least two admits a nonleaf-saturating matching with even unmatched-leaf counts in both phases at even order and phase-zero odd count at odd order. A finite-state selector recovers named edges in linear time from fixed child lists. For lobsters the genuine matched backbone is a caterpillar. The half-order quotient is a smaller lobster, with an exact caterpillar attachment capacity criterion separate from the singleton label pin. Nonlocal free mates and two-lane allocation give exact conditional consumers. The unit-arm hub construction has these interfaces exactly in residues 1 and 2 modulo 3. Its excluded residue is independently ordinarily graceful. The scheduled sixteen Discovery cases remain unvisited. [Proof](../evidence/validation/D312_PHASE_BALANCED_MATCHING/PROOFS.md) · [Independent review](../evidence/validation/D312_PHASE_BALANCED_MATCHING/INDEPENDENT_REVIEW.md).

```lcl-capability
{
  "schema":1,
  "id":"K-D312-PHASE-BALANCED-TWO-LANE",
  "investigations":["D312"],
  "kind":"conditional-consumer",
  "status":"accepted",
  "title":"Universal phase balance and exact nonlocal two-lane reconstruction",
  "aliases":["core saturation","matched caterpillar backbone","nonlocal free-mate","joint parity lanes"],
  "mechanism":"Select actual matched edges with a parity-mask recurrence, then use a graceful quotient or an injective projected group placement with exact host-color lane resources.",
  "input":"Actual named lobster, genuine matching and compatible quotient or projected indices where numerical reconstruction is applied.",
  "topology":"Universal nonleaf saturation on trees of order at least two and caterpillar matched backbone on lobsters.",
  "domain":"Independent structural supply and conditional exact reconstruction. Compatible numeric hub residues are 1 and 2 modulo 3 on the exact unit-arm family.",
  "ports":"Actual matched endpoints, corresponding groups and unmatched actual leaf hosts.",
  "resources":"Separate label lanes and even half-weight and odd rank inventories, with exact host counts and odd singleton pin.",
  "output":"Actual smaller lobster; a named original and reversal when the exact selected interface is supplied.",
  "exclusion":"The quotient need not be a caterpillar. The hub residue zero has no solution under any balanced matching and projected placement but is ordinarily graceful. Compatible selection on the ordinary complement is open.",
  "dependencies":[],
  "compatibility":[],
  "primary":["evidence/validation/D312_PHASE_BALANCED_MATCHING/PROOFS.md","evidence/validation/D312_PHASE_BALANCED_MATCHING/INTERPRETATION.md"],
  "disposition":["research/FINDINGS.md::## D312 phase balance and exact nonlocal reconstruction","evidence/validation/D312_PHASE_BALANCED_MATCHING/CLOSEOUT.md","evidence/validation/D313_DUAL_LANE_EMBEDDINGS/D312_ACCEPTANCE.md"],
  "navigation":["evidence/validation/D312_PHASE_BALANCED_MATCHING/DECISION.md","handoffs/CODEX-20261202-d312-phase-balanced-matching.md"],
  "supersedes":[]
}
```


## D313 dual-lane embedding and coupled gap compatibility

**Director-accepted at exact symbolic scope.** Separate increasing embeddings of independently graceful matched-backbone ranks give an exact named joint-allocation interface, with disjoint folded odd intervals, exact even crossing tests, even one-hole and odd extreme-port criteria. Unequal gaps bypass the D312 unit-arm hub obstruction at every residue. Arbitrary single-host surplus at an independently available rank-zero port expresses retained renewal. The three-arm family excludes all balanced matchings, all allowed D290 sweeps and all independent increasing embeddings. Arbitrary graceful common ranks remain open. The twelve scheduled predicates and both methods are unvisited. [Proof](../evidence/validation/D313_DUAL_LANE_EMBEDDINGS/PROOFS.md) · [Independent review](../evidence/validation/D313_DUAL_LANE_EMBEDDINGS/INDEPENDENT_REVIEW.md).

```lcl-capability
{
  "schema":1,
  "id":"K-D313-DUAL-LANE-COUPLED-GAPS",
  "investigations":["D313"],
  "kind":"conditional-consumer",
  "status":"accepted",
  "title":"Dual-lane embedding and coupled gap compatibility",
  "aliases":["independent even and odd injections","one-hole criterion","common backbone ranks","folded odd intervals"],
  "mechanism":"Embed a single independent graceful matched-backbone rank order in separate parity lanes, check joint fixed spectra, then allocate exact residual lane tokens to named surplus hosts.",
  "input":"Actual phase-balanced genuine matching, graceful rank order of the contracted caterpillar, and two increasing parity-lane injections.",
  "topology":"All actual matched lobster backbones for the consumer; supplied zero-port and unit-arm domains for constructions.",
  "domain":"Exact conditional allocation in either parity; exact one-hole formulas, D312 hub bypass at every residue and zero-host arbitrary surplus.",
  "ports":"Actual phase endpoints, their matched groups and each unmatched leaf's actual host.",
  "resources":"Independent even/odd index holes and exact even half-weight and folded odd rank inventories.",
  "output":"Named original and reversal whenever joint allocation passes.",
  "exclusion":"An infinite ordinarily graceful three-arm family excludes all balanced matchings and D290 sweep ranks with arbitrary independent gaps. Other graceful ranks and compatible renewal outside exact proved inputs remain open.",
  "dependencies":["K-D312-PHASE-BALANCED-TWO-LANE"],
  "compatibility":[],
  "primary":["evidence/validation/D313_DUAL_LANE_EMBEDDINGS/PROOFS.md","evidence/validation/D313_DUAL_LANE_EMBEDDINGS/INTERPRETATION.md"],
  "disposition":["research/FINDINGS.md::## D313 dual-lane embedding and coupled gap compatibility","evidence/validation/D313_DUAL_LANE_EMBEDDINGS/CLOSEOUT.md","evidence/validation/D314_MIRRORED_ODD_COMPONENTS/D313_ACCEPTANCE.md"],
  "navigation":["evidence/validation/D313_DUAL_LANE_EMBEDDINGS/DECISION.md","handoffs/CODEX-20261202-d313-dual-lane-embeddings.md"],
  "supersedes":[]
}
```


## D314 mirrored odd-spectrum supply and exact even consumers

**Director-accepted at exact symbolic scope.** On every finite original tree, actual matched double-star components and mirrored isolated slots give the full odd spectrum and exact vertex alphabet independently of even geometry. Given proposed distinct even connector ownership the signed inverse on the actual tree and exact isolated-leaf allocation characterize the declared lift. Odd-safe exchanges connect gap-capacity states without changing individual odd weights. Perfect-matching, zero-port and scoped two-host one-group suppliers are exact. The admitted ten case Menu A outputs all passed independent literal and reversal audits and belong to B. Eight first witnesses use distributed isolated demands. All results are PROVISIONAL, with separate B traversals unvisited and even supply on arbitrary originals open. [Proof](../evidence/validation/D314_MIRRORED_ODD_COMPONENTS/PROOFS.md) · [Exact band and witnessed scope](../evidence/validation/D314_MIRRORED_ODD_COMPONENTS/INTERPRETATION.md).

```lcl-capability
{
  "schema":1,
  "id":"K-D314-MIRRORED-ODD-SPECTRUM",
  "investigations":["D314"],
  "kind":"conditional-consumer",
  "status":"accepted",
  "title":"Mirrored complete odd spectrum and inverse even reconstruction",
  "aliases":["matched double stars","opposite spectrum","mirrored isolate gaps","signed inverse connector ownership"],
  "mechanism":"Tile physical lanes by matching components and mirrored isolate slots to get all odd weights, then recover proposed even connector weights by signed tree integration and exact residual named allocation.",
  "input":"Actual named tree and its independently supplied genuine phase-balanced matching; compatible even connector ownership and isolate assignment where a full lift is claimed.",
  "topology":"All finite trees for independent odd supply; caterpillar matched-backbone orders when using the declared sweep menu.",
  "domain":"Universal odd inventory and alphabet, exact conditional even inverses and allocation, fixed-capacity odd-safe exchanges, scoped zero and two-host ports, and ten provisional witnesses.",
  "ports":"Actual genuine endpoints, nonmatched connectors and original isolated leaf demands.",
  "resources":"Both literal label lanes, folded complementary odd sums, even connector half-weights and exact residual isolate slots.",
  "output":"Complete exact odd spectrum on every original tree and exact original/reversal whenever the even interface is independently compatible.",
  "exclusion":"No arbitrary even availability, graceful-state connectivity, ordinary residual closure or whole-menu claim for B. All named Discovery witnesses remain provisional.",
  "dependencies":["K-D312-PHASE-BALANCED-TWO-LANE"],
  "compatibility":[],
  "primary":["evidence/validation/D314_MIRRORED_ODD_COMPONENTS/PROOFS.md","evidence/validation/D314_MIRRORED_ODD_COMPONENTS/INTERPRETATION.md"],
  "disposition":["research/FINDINGS.md::## D314 mirrored odd-spectrum supply and exact even consumers","evidence/validation/D314_MIRRORED_ODD_COMPONENTS/CLOSEOUT.md","evidence/validation/D315_INDEPENDENT_ODD_GEOMETRY/D314_ACCEPTANCE.md"],
  "navigation":["evidence/validation/D314_MIRRORED_ODD_COMPONENTS/DECISION.md","handoffs/CODEX-20261202-d314-mirrored-odd-components.md"],
  "supersedes":[]
}
```


## D315 independent odd-component packing and signed even reconstruction

**Director-accepted at exact symbolic scope.** Independently reflect the D314 odd sum intervals and pack the resulting two lanes in distinct orders, preserving every odd weight. Signed actual connector differences integrate to relative block coordinates with an exact integer anchor interval and translation-independent overlap. The remaining named isolate assignment is exact and conditional. Odd maximum connectors, strict reflected-star reconstruction, perfect-boundary limitations and a central-seam geometry move have exact scopes. In the admitted eight-case diagnostic C has three provisional positives and five audited registered nonfindings. T has four provisional positives and four trial INCOMPLETE. G1/G7 rescue completed C-negative frames and G2 is a named complement of C. Arbitrary even supply stays open. [Proof](../evidence/validation/D315_INDEPENDENT_ODD_GEOMETRY/PROOFS.md) · [Interpretation](../evidence/validation/D315_INDEPENDENT_ODD_GEOMETRY/INTERPRETATION.md).

```lcl-capability
{
  "schema":1,
  "id":"K-D315-INDEPENDENT-ODD-GEOMETRY",
  "investigations":["D315"],
  "kind":"conditional-consumer",
  "status":"accepted",
  "title":"Separate odd-component packing and signed connector inverse",
  "aliases":["independent lane orders","reflected sum intervals","integer anchor interval","strict C to T geometry"],
  "mechanism":"Reflect selected odd intervals independently, pack literal double-star blocks in each lane, then integrate proposed signed actual connector differences and allocate exact remaining named slot resources.",
  "input":"Named phase-balanced genuine matching, actual surplus roles, independent mirrored sum intervals and compatible even connector/host data for a complete lift.",
  "topology":"All finite tree matched double-star odd components; selected lobster backbone sweeps for the bounded comparison.",
  "domain":"Exact geometry and inverse, signed reconstruction, genuine odd maximum connector, scoped reflected-star lift and eight provisional comparisons.",
  "ports":"Actual genuine endpoints, nonmatched connectors and separate original isolate host counts.",
  "resources":"Literal even and odd index blocks, complementary odd intervals, anchor range and signed even half-weight ownership.",
  "output":"Independent odd spectrum and a named graceful original/reversal under joint even feasibility.",
  "exclusion":"No arbitrary even availability, certified computation, or ordinary residual closure. Four T trial caps remain incomplete.",
  "dependencies":["K-D312-PHASE-BALANCED-TWO-LANE","K-D314-MIRRORED-ODD-SPECTRUM"],
  "compatibility":[],
  "primary":["evidence/validation/D315_INDEPENDENT_ODD_GEOMETRY/PROOFS.md","evidence/validation/D315_INDEPENDENT_ODD_GEOMETRY/INTERPRETATION.md"],
  "disposition":["research/FINDINGS.md::## D315 independent odd-component packing and signed even reconstruction","evidence/validation/D315_INDEPENDENT_ODD_GEOMETRY/CLOSEOUT.md","evidence/validation/D316_ODD_MOMENT_RIGIDITY/D315_ACCEPTANCE.md"],
  "navigation":["evidence/validation/D315_INDEPENDENT_ODD_GEOMETRY/DECISION.md","handoffs/CODEX-20261202-d315-independent-odd-geometry.md"],
  "supersedes":[]
}
```


## D316 odd moment and exact residual unit pairing

**Director-accepted at exact symbolic scope.** Exact full odd weight ownership imposes a degree-corrected squared displacement on any bijective parity alphabet. On fixed exceptional blocks and hole sets, the target moment supplies sharp sorted/reverse bounds, exact slack and an inversion constraint. Unique named folded-rank ownership reconstructs every declared unit placement, with connector and isolate compatibility separately required. The folded-order inverse supplies any desired named folded tile order. General joint supply remains open. H2/H4 are provisional audited zero-slack witnesses. [Proof](../evidence/validation/D316_ODD_MOMENT_RIGIDITY/PROOFS.md) · [Exact scope](../evidence/validation/D316_ODD_MOMENT_RIGIDITY/INTERPRETATION.md).

```lcl-capability
{
  "schema":1,
  "id":"K-D316-ODD-MOMENT-PAIRING",
  "investigations":["D316"],
  "kind":"conditional-consumer",
  "status":"accepted",
  "title":"Odd-spectrum moment rigidity and named residual unit pairing",
  "aliases":["degree-corrected odd moment","folded tile ownership","zero unit slack","inversion bound"],
  "mechanism":"Use the exact odd spectrum to fix the squared displacement after choosing actual exceptional geometry and isolated slots. Pair both residual lanes at the required moment and named folded odd ranks, then check exact even resources.",
  "input":"Full physical parity lanes and exact odd inventory for the identity; actual fixed non-unit geometry, isolate sets and named folded ranks for the residual consumer.",
  "topology":"Any finite graph in the exact parity-alphabet identity; declared D315 tree block packings for named reconstruction.",
  "domain":"Exact odd moment, sorted/reverse extrema, modular slack, inversion bound, folded tile ordering and exact pairing in a supplied frame.",
  "ports":"Every actual matched endpoint and genuine connector, plus each named isolate's prescribed physical host.",
  "resources":"Squared moment, both literal residual lane index sets, named folded rank map and exact even spectrum.",
  "output":"Exact odd geometry on a supplied compatible frame, and a named original and reversal after exact even verification.",
  "exclusion":"Selected odd-star frames can require unbounded slack. No general joint selection, ordinary coverage, computational exclusion follows.",
  "dependencies":["K-D312-PHASE-BALANCED-TWO-LANE","K-D314-MIRRORED-ODD-SPECTRUM","K-D315-INDEPENDENT-ODD-GEOMETRY"],
  "compatibility":[],
  "primary":["evidence/validation/D316_ODD_MOMENT_RIGIDITY/PROOFS.md","evidence/validation/D316_ODD_MOMENT_RIGIDITY/INTERPRETATION.md"],
  "disposition":["research/FINDINGS.md::## D316 odd moment and exact residual unit pairing","evidence/validation/D316_ODD_MOMENT_RIGIDITY/CLOSEOUT.md","evidence/validation/D317_EVEN_FOREST_SUPPLY/D316_ACCEPTANCE.md"],
  "navigation":["evidence/validation/D316_ODD_MOMENT_RIGIDITY/DECISION.md","handoffs/CODEX-20261202-d316-odd-moment-rigidity.md"],
  "supersedes":[]
}
```


## D317 even forest shells and exact odd quotient reconstruction

**Director-accepted at exact symbolic scope.** A balanced partition into independently alpha-labelable monochromatic components has an exact alternating-shell even initializer under the proved count conditions. A named rooted DP detects the caterpillar structural inputs and all component-count restrictions. Given the even geometry, signed-sum tree integration, literal occupancy and the pinned maximum-even port characterize the exact odd quotient lift. In the two-terminal-arm family the structural eligibility threshold is nine arms. Above it every balanced K-cross coloring forces a non-alpha hub component even before alternation. All four D317 originals are UNVISITED / NOT RELEASED. [Proof](../evidence/validation/D317_EVEN_FOREST_SUPPLY/PROOFS.md) · [Separate reviews](../evidence/validation/D317_EVEN_FOREST_SUPPLY/INDEPENDENT_REVIEW.md).

```lcl-capability
{
  "schema":1,
  "id":"K-D317-EVEN-FOREST-ODD-QUOTIENT",
  "investigations":["D317"],
  "kind":"conditional-consumer",
  "status":"accepted",
  "title":"Alternating even forest shell and exact odd quotient integration",
  "aliases":["monochromatic alpha components","single-window even shell","folded cross ranks","maximum-even quotient root"],
  "mechanism":"Build exact even half-weights from alternating alpha-labeled windows, then reconstruct odd weights by component reflection and signed-sum tree integration on literal cross edges.",
  "input":"Balanced parity partition with exact cross count and independently alpha-labeled components satisfying the shell count rule, or separately supplied even-spectrum geometry for the quotient consumer.",
  "topology":"Named finite trees under the exact component, count and geometry assumptions; sharp structural obstruction on the two-terminal-arm lobsters.",
  "domain":"Conditional even initializer, exact named caterpillar structural selector, and exact odd quotient reconstruction up to independent component reflections and translations.",
  "ports":"Actual cross-edge endpoints, fixed maximum-even component, and every literal monochromatic isolate.",
  "resources":"Two complete parity lanes, even half-weights, literal occupied sets, exact anchor interval and folded odd rank ownership.",
  "output":"Complete even spectrum under the shell premises and named original labeling when the odd quotient admits a lift.",
  "exclusion":"For ten or more two-terminal arms every balanced K-cross split has a non-alpha hub component. General non-alpha even supply and joint full reconstruction remain open.",
  "dependencies":["K-D312-PHASE-BALANCED-TWO-LANE","K-D314-MIRRORED-ODD-SPECTRUM","K-D315-INDEPENDENT-ODD-GEOMETRY"],
  "compatibility":[],
  "primary":["evidence/validation/D317_EVEN_FOREST_SUPPLY/PROOFS.md","evidence/validation/D317_EVEN_FOREST_SUPPLY/INDEPENDENT_REVIEW.md"],
  "disposition":["research/FINDINGS.md::## D317 even forest shells and exact odd quotient reconstruction","evidence/validation/D317_EVEN_FOREST_SUPPLY/CLOSEOUT.md","evidence/validation/D318_CYCLIC_QUOTIENT_GEOMETRY/D317_ACCEPTANCE.md"],
  "navigation":["evidence/validation/D317_EVEN_FOREST_SUPPLY/DECISION.md","handoffs/CODEX-20261202-d317-even-forest-supply.md"],
  "supersedes":[]
}
```


## D318 ordinary quotient and complementary cyclic geometry

**Director-accepted at exact symbolic scope.** An independently graceful named D312 quotient supplies base even ownership. Circular component actions preserve the complete even inventory exactly through paired complementary retentions or exchanges and literal lane occupancy. A modular tree inverse plus actual odd-sum checks gives the conditional consumer. Bipartite incidence trees characterize forest overlays, with an alternating-path lobster supplier and an exact arbitrary-phase limitation. Connected short-lane cyclic even supply is equivalent to a graceful zero-port on the actual short component. A quantified family excludes every source on a fixed map while supplying an alternate map. Six I and four R endpoints stay provisional, including two strict same-frame rescues. [Proof](../evidence/validation/D318_CYCLIC_QUOTIENT_GEOMETRY/PROOFS.md) · [Exact source limits](../evidence/validation/D318_CYCLIC_QUOTIENT_GEOMETRY/SOURCE_LIMITS.md) · [Outcome](../evidence/validation/D318_CYCLIC_QUOTIENT_GEOMETRY/INTERPRETATION.md).

```lcl-capability
{
  "schema":1,
  "id":"K-D318-CYCLIC-HALF-ORDER-QUOTIENT",
  "investigations":["D318"],
  "kind":"conditional-consumer",
  "status":"accepted",
  "title":"Ordinary half-order quotient and complementary cyclic reconstruction",
  "aliases":["complementary even exchanges","short-lane zero port","balanced forest overlay","modular odd inverse"],
  "mechanism":"Project actual same-phase edges bijectively to a smaller named quotient. Use simultaneous paired half-weight exchanges under component dihedral actions, then test exact odd ranks on actual cross-edge ports.",
  "input":"Independently chosen physical D312 map and graceful smaller quotient, with compatible component shifts/reflections.",
  "topology":"Named D312 pairs and same-phase representative attachments on actual lobsters; forest overlay theorem for balanced forests.",
  "domain":"Exact base even inventory, conditional circular and literal compatibility, odd modular inverse with literal check, connected short-lane equivalence and scoped source examples.",
  "ports":"Actual same-phase components, paired named quotient fibers, singleton omission and literal cross-edge endpoints.",
  "resources":"Parity lane indices, complementary even pair flags, short-lane omitted residue, folded odd ranks and modular anchor.",
  "output":"Exact original labels within the declared reconstruction model when both literal spectra and lane occupancy pass.",
  "exclusion":"Some actual balanced forests have no lobster overlay and a fixed D312 map can fail for every ordinary quotient source. General map selection remains open.",
  "dependencies":["K-D312-PHASE-BALANCED-TWO-LANE","K-D315-INDEPENDENT-ODD-GEOMETRY","K-D316-ODD-MOMENT-PAIRING","K-D317-EVEN-FOREST-ODD-QUOTIENT"],
  "compatibility":[],
  "primary":["evidence/validation/D318_CYCLIC_QUOTIENT_GEOMETRY/PROOFS.md","evidence/validation/D318_CYCLIC_QUOTIENT_GEOMETRY/SOURCE_LIMITS.md"],
  "disposition":["research/FINDINGS.md::## D318 ordinary quotient and complementary cyclic geometry","evidence/validation/D318_CYCLIC_QUOTIENT_GEOMETRY/CLOSEOUT.md","evidence/validation/D319_EDGE_SIGN_INTEGRATION/D318_ACCEPTANCE.md"],
  "navigation":["evidence/validation/D318_CYCLIC_QUOTIENT_GEOMETRY/DECISION.md","handoffs/CODEX-20261202-d318-cyclic-quotient-geometry.md"],
  "supersedes":[]
}
```

## D319 edge-local signed integration on fixed circular classes

**Director-accepted at exact symbolic scope.** On an actual projected tree, independent relative signs on nonself edges and one anchor per same-phase component give precisely the placements in the supplied circular classes. Independent branch reflections realize the sign choices. Mixed signs characterize the strict extension over component-wide circular maps. Paired complementary exchanges, literal occupancies and the folded cross-edge inventory give the exact conditional consumer, with an alternating modular inverse and literal sum checks. Two new provisional witnesses preserve every named class and require mixed signs. The result does not supply independently compatible maps, classes or both spectra on arbitrary originals. [Proofs](../evidence/validation/D319_EDGE_SIGN_INTEGRATION/PROOFS.md) · [Exact limits](../evidence/validation/D319_EDGE_SIGN_INTEGRATION/SOURCE_LIMITS.md) · [Outcome](../evidence/validation/D319_EDGE_SIGN_INTEGRATION/INTERPRETATION.md). [D319 acceptance](../evidence/validation/D320_DIRECT_CIRCULAR_CLASSES/D319_ACCEPTANCE.md).

```lcl-capability
{
  "schema":1,
  "id":"K-D319-EDGE-SIGN-INTEGRATION",
  "investigations":["D319"],
  "kind":"conditional-consumer",
  "status":"accepted",
  "title":"Complete edge-local signed integration for fixed circular classes",
  "aliases":["independent edge signs","subtree cut reflections","strict non-dihedral geometry"],
  "mechanism":"Integrate actual signed circular edge increments on each same-phase tree, enforce coordinated complementary exchanges and literal lane occupancy, then test the full cross-edge folded rank inventory.",
  "input":"Supplied named phase map, graceful quotient defining circular classes, actual signed geometry and compatible odd ownership.",
  "topology":"Actual named same-phase trees and actual contracted cross-edge tree.",
  "domain":"Exact completeness within supplied circular edge classes. Arbitrary fixed-phase ownership is a broader diagnostic.",
  "ports":"Actual edge endpoints, component roots, cross-edge incidence and odd-order short lane.",
  "resources":"Independent nonself signs, component anchors, complementary half-weight owners, parity lane index sets and folded odd ranks.",
  "output":"A named graceful original when both literal spectra and phase occupancies pass. Two named positives remain provisional.",
  "exclusion":"A short-lane complementary maximum can exclude every signed placement on a fixed source. An independently compatible map and source selector remains open.",
  "dependencies":["K-D318-CYCLIC-HALF-ORDER-QUOTIENT","K-D316-ODD-MOMENT-PAIRING"],
  "compatibility":[],
  "primary":["evidence/validation/D319_EDGE_SIGN_INTEGRATION/PROOFS.md","evidence/validation/D319_EDGE_SIGN_INTEGRATION/SOURCE_LIMITS.md"],
  "disposition":["research/FINDINGS.md::## D319 edge-local signed integration on fixed circular classes","evidence/validation/D319_EDGE_SIGN_INTEGRATION/CLOSEOUT.md","evidence/validation/D320_DIRECT_CIRCULAR_CLASSES/D319_ACCEPTANCE.md"],
  "navigation":["evidence/validation/D319_EDGE_SIGN_INTEGRATION/DECISION.md","handoffs/CODEX-20261202-d319-edge-sign-integration.md"],
  "supersedes":[]
}
```

## D320 direct prescribed circular classes and linear binary residual completion

**Director-accepted at exact symbolic scope.** On any actual tree, root its nonleaf core and enumerate residue anchors and independent actual edge signs at prescribed circular classes. Conditional on an admissible core geometry, each named pendant has at most two candidates. Linear-size at-most-one groups enforce both literal label and literal difference uniqueness; SCC exactly decides and extracts a model in linear word operations per placement. Fixed controls distinguish literal ownership rigidity, circular compatibility and class-trade rescue at exact scope. The admitted H1/H5/H6 base and single-trade menus yielded six provisional primary-only nonfindings. Compatible arbitrary independent class selection remains open. [Proofs](../evidence/validation/D320_DIRECT_CIRCULAR_CLASSES/PROOFS.md) · [Scope](../evidence/validation/D320_DIRECT_CIRCULAR_CLASSES/SOURCE_LIMITS.md) · [Closeout](../evidence/validation/D320_DIRECT_CIRCULAR_CLASSES/CLOSEOUT.md).

```lcl-capability
{
  "schema":1,
  "id":"K-D320-DIRECT-CIRCULAR-BINARY",
  "investigations":["D320"],
  "kind":"conditional-consumer",
  "status":"accepted",
  "title":"Direct circular-class integration and exact two-choice residual completion",
  "aliases":["core circular classes","binary pendant allocation","two-resource 2-SAT"],
  "mechanism":"Integrate actual signed core residues at given classes and decide remaining named leaves by disjoint label and literal weight choices.",
  "input":"Actual named tree and prescribed class for every actual edge, with exact multiplicities.",
  "topology":"Actual connected nonleaf core and its named pendant pools.",
  "domain":"Exact feasibility within prescribed circular classes on every actual tree, including elementary boundaries.",
  "ports":"Actual core root and each leaf's original host.",
  "resources":"Core labels and literal differences; per-leaf circular alternatives; unused label and weight groups.",
  "output":"A complete ordinary labeling within the prescribed map if a feasible core placement and binary model exist.",
  "exclusion":"D293 exact-spectrum initialization may supply incompatible circular ownership. Universal class selection remains open.",
  "dependencies":["K-D319-EDGE-SIGN-INTEGRATION"],
  "compatibility":[],
  "primary":["evidence/validation/D320_DIRECT_CIRCULAR_CLASSES/PROOFS.md","evidence/validation/D320_DIRECT_CIRCULAR_CLASSES/SOURCE_LIMITS.md"],
  "disposition":["research/FINDINGS.md::## D320 direct prescribed circular classes and linear binary residual completion","evidence/validation/D320_DIRECT_CIRCULAR_CLASSES/CLOSEOUT.md","evidence/validation/D321_SAME_ORDER_CORE_DESCENT/D320_ACCEPTANCE.md"],
  "navigation":["evidence/validation/D320_DIRECT_CIRCULAR_CLASSES/DECISION.md","handoffs/CODEX-20261202-d320-direct-circular-classes.md"],
  "supersedes":[]
}
```

## D321 strict same-order core descent and conditional projection restoration

**Director-accepted at exact symbolic scope.** Moving a terminal core host's pendants to its sole core neighbor preserves exact order and strictly reduces the actual nonleaf core. Per supplied projection the global consumer and degree-weighted parity screen hold on the exact named target. The local fixed-outside consumer has an iff reflection criterion. Control C refutes unrestricted robustness at all its terminals while admitting a distinct adaptive local lift. It is already ordinarily supplied through D290. All fourteen conditional predicates remain UNVISITED / NOT RELEASED. [Proof](../evidence/validation/D321_SAME_ORDER_CORE_DESCENT/PROOFS.md) · [Independent review](../evidence/validation/D321_SAME_ORDER_CORE_DESCENT/INDEPENDENT_REVIEW.md) · [Closeout](../evidence/validation/D321_SAME_ORDER_CORE_DESCENT/CLOSEOUT.md).

```lcl-capability
{
  "schema": 1,
  "id": "K-D321-SAME-ORDER-CORE-DESCENT",
  "investigations": [
    "D321"
  ],
  "kind": "reconstruction",
  "status": "accepted",
  "title": "Strict same-order core descent and exact projection restoration",
  "aliases": [
    "flatten terminal core vertex",
    "same-order core induction",
    "surviving-core projection",
    "local reflection transfer"
  ],
  "mechanism": "Move the actual terminal core host's leaves to its sole core neighbor, then restore the terminal through exact host-colored residual allocation or an invariant donor subset.",
  "input": "Actual named original lobster and an independent graceful flattened source, or a supplied surviving-core projection with exact source feasibility.",
  "topology": "One actual terminal of the nonleaf caterpillar core, its adjacent core donor and the entire actual pendant inventory.",
  "domain": "Strict structural descent on all nontrivial lobster cores. Exact reconstruction at supplied coordinates, plus an iff local criterion when outside labels are frozen.",
  "ports": "Actual chosen terminal and donor, surviving-core labels and original named pendant pools.",
  "resources": "Complete original label and difference sets, with exact actual host quotas and retained core incidences.",
  "output": "Smaller core at identical order, and exact literal original reconstruction when compatible coordinates are supplied.",
  "exclusion": "Unrestricted robustness fails at every terminal on an already ordinarily supplied nine-vertex control. Compatible selection on the true ordinary residual stays open.",
  "dependencies": [],
  "compatibility": [
    {
      "mode": "analogy",
      "target": "K-D310-CORE-EDGE-ADAPTIVE-SPLIT",
      "basis": "An alternative strict core reduction using a different alphabet size and rank transport."
    },
    {
      "mode": "analogy",
      "target": "K-D311-GLOBAL-RELEASE-ENDPOINT",
      "basis": "Global host-colored residual allocation and degree-weighted parity with a different source and coordinate transport."
    }
  ],
  "primary": [
    "evidence/validation/D321_SAME_ORDER_CORE_DESCENT/PROOFS.md",
    "evidence/validation/D321_SAME_ORDER_CORE_DESCENT/HAND_CHECKS.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D321 strict same-order core descent and conditional projection restoration",
    "evidence/validation/D321_SAME_ORDER_CORE_DESCENT/CLOSEOUT.md",
    "evidence/validation/D321_SAME_ORDER_CORE_DESCENT/INDEPENDENT_REVIEW.md",
    "evidence/validation/D322_ADAPTIVE_PROMOTION_SUPPORT/D321_ACCEPTANCE.md"
  ],
  "navigation": [
    "evidence/validation/D321_SAME_ORDER_CORE_DESCENT/DECISION.md",
    "handoffs/CODEX-20261202-d321-same-order-core-descent.md"
  ],
  "supersedes": []
}
```

## D322 one-defect promotion and exact quota support

**Director-accepted at exact symbolic scope.** Deleting one label and one difference from an actual flattened matching leaves exactly zero or one deficiency. Exact restoration is characterized by its alternating color correction and decided by full quota supports on supplied surviving-core coordinates. A symbolic individual-pin hole is filled by both unions at its actual caterpillar, and a separate family refutes universal same-source pin sufficiency. J1/J2/J3 completed provisionally, with 28 non-target separations and 732 target-compatible profiles also in the same-pin union. General interpolation and independently compatible projections on the residual remain open. [Proof](../evidence/validation/D322_ADAPTIVE_PROMOTION_SUPPORT/PROOFS.md) · [Interpretation](../evidence/validation/D322_ADAPTIVE_PROMOTION_SUPPORT/INTERPRETATION.md) · [Closeout](../evidence/validation/D322_ADAPTIVE_PROMOTION_SUPPORT/CLOSEOUT.md).

```lcl-capability
{
  "schema": 1,
  "id": "K-D322-PROMOTION-QUOTA-SUPPORT",
  "investigations": [
    "D322"
  ],
  "kind": "reconstruction",
  "status": "accepted",
  "title": "One-defect terminal promotion and exact quota support",
  "aliases": [
    "adaptive terminal promotion",
    "one-defect matching",
    "quota interpolation",
    "same-source pin"
  ],
  "mechanism": "Remove one label and one literal weight from a graceful flattened matching, then use exact alternating color corrections or memoized quota support on all admissible promotion pins.",
  "input": "Named actual original and surviving-core coordinates independently feasible on its flattened source.",
  "topology": "An actual terminal of a nonleaf core, its actual donor and fixed other-host demands.",
  "domain": "Exact supplied-projection support on arbitrary named reductions, with exact obstructions to individual-pin interpolation and a universal same-pin requirement.",
  "ports": "Actual donor coordinate, actual promoted terminal label, both unused inventories and original movable leaf pool.",
  "resources": "Equal residual label and difference palettes with exact named other-host quotas and shared donor/terminal demand.",
  "output": "Exact attainable counts for each pin and full named witnesses from stored memo decisions.",
  "exclusion": "Independent compatible source projection supply and general union interpolation on the ordinary residual remain open. The one admitted tranche is provisional.",
  "dependencies": [
    "K-D321-SAME-ORDER-CORE-DESCENT"
  ],
  "compatibility": [
    {
      "mode": "analogy",
      "target": "K-D311-GLOBAL-RELEASE-ENDPOINT",
      "basis": "Alternating color-count correction under different source geometry and palettes."
    }
  ],
  "primary": [
    "evidence/validation/D322_ADAPTIVE_PROMOTION_SUPPORT/PROOFS.md",
    "evidence/validation/D322_ADAPTIVE_PROMOTION_SUPPORT/SEPARATIONS.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D322 one-defect promotion and exact quota support",
    "evidence/validation/D322_ADAPTIVE_PROMOTION_SUPPORT/CLOSEOUT.md",
    "evidence/validation/D322_ADAPTIVE_PROMOTION_SUPPORT/INDEPENDENT_REVIEW.md",
    "evidence/validation/D323_LEAF_AUGMENTATION_SIGNATURES/D322_ACCEPTANCE.md"
  ],
  "navigation": [
    "evidence/validation/D322_ADAPTIVE_PROMOTION_SUPPORT/DECISION.md",
    "handoffs/CODEX-20261202-d322-adaptive-promotion.md"
  ],
  "supersedes": []
}
```

## D323 global leaf-augmentation signatures and unit descent

**Director-accepted at exact symbolic scope.** At one actual augmented root the global unused-label preimage criterion gives a complete finite signature menu for each fixed retained named tree. Unit decrement at a supplied placement has exact zero-one equations. There is an effective fixed-retained-tree tail with independent zero-mask renewal, as well as scoped clipping and caterpillar supply. General compatible reverse reconstruction remains open. All twelve admitted levels completed and remain provisional. Every one of the 554 observed shared signatures has a checked unit witness, with 972 checked signature representatives. [Proofs](../evidence/validation/D323_LEAF_AUGMENTATION_SIGNATURES/PROOFS.md) · [Interpretation](../evidence/validation/D323_LEAF_AUGMENTATION_SIGNATURES/INTERPRETATION.md) · [Closeout](../evidence/validation/D323_LEAF_AUGMENTATION_SIGNATURES/CLOSEOUT.md).

```lcl-capability
{
  "schema": 1,
  "id": "K-D323-LEAF-AUGMENTATION-SIGNATURES",
  "investigations": ["D323"],
  "title": "Global leaf-augmentation signatures and reverse reconstruction",
  "aliases": ["one-host augmentation", "unit decrement", "reverse leaf reconstruction"],
  "kind": "reconstruction",
  "status": "accepted",
  "mechanism": "Pair occupancy and named retained weight ownership yield exact signature constraints and zero-one decrement equations.",
  "input": "Actual named tree, designated augmented root, literal leaf pool and order; supplied coordinates for the exact unit-step consumer.",
  "topology": "Fixed retained rooted tree with distinct leaves attached only to its actual root.",
  "domain": "Exact signature characterization for all fixed retained rooted trees. Independent effective tail and explicitly proved sufficient unit-step domains.",
  "ports": "Actual root, all retained names and incidences, named high-coordinate weight owners, original root leaf pool.",
  "resources": "Full original vertex alphabet and both exact edge inventories across adjacent augmentation widths.",
  "output": "Exact named signature and realization, and any unit decrement that satisfies the declared interface.",
  "exclusion": "Compatible downward selection at all levels remains open. Diagnostic membership absences are primary-only provisional.",
  "dependencies": [],
  "compatibility": [],
  "primary": [
    "evidence/validation/D323_LEAF_AUGMENTATION_SIGNATURES/PROOFS.md",
    "evidence/validation/D323_LEAF_AUGMENTATION_SIGNATURES/SOURCE_LIMITS.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D323 global leaf-augmentation signatures and unit descent",
    "evidence/validation/D323_LEAF_AUGMENTATION_SIGNATURES/CLOSEOUT.md",
    "evidence/validation/D323_LEAF_AUGMENTATION_SIGNATURES/INDEPENDENT_REVIEW.md",
    "evidence/validation/D324_SIGNED_GAP_RECONSTRUCTION/D323_ACCEPTANCE.md"
  ],
  "navigation": [
    "evidence/validation/D323_LEAF_AUGMENTATION_SIGNATURES/DECISION.md",
    "handoffs/CODEX-20261202-d323-leaf-augmentation.md"
  ],
  "supersedes": []
}
```

## D324 signed-gap reconstruction and minimum-width scope

**Director-accepted at exact symbolic scope.** The exact D323 gap equations have coefficients in \(-1,0,1\). Between consecutive feasible widths of a shared named signature, every supplied placement has a signed move of bounded norm independent of width. A named cofinite signature has no binary unit descent. The exact minimum-width column cases and a structural extreme-host transfer supply compatibility on already established ordinary domains, including D309's sufficient magnitude domain. Universal selection and the ordinary residual remain open. [Proof and obstruction](../evidence/validation/D324_SIGNED_GAP_RECONSTRUCTION/PROOFS.md) · [Selector](../evidence/validation/D324_SIGNED_GAP_RECONSTRUCTION/SELECTOR.md) · [Review](../evidence/validation/D324_SIGNED_GAP_RECONSTRUCTION/INDEPENDENT_REVIEW.md).

```lcl-capability
{
  "schema": 1,
  "id": "K-D324-SIGNED-GAP-RECONSTRUCTION",
  "investigations": [
    "D324"
  ],
  "kind": "reconstruction",
  "status": "accepted",
  "title": "Width-independent signed-gap reconstruction for shared signatures",
  "aliases": [
    "signed gap move",
    "cofinite binary obstruction",
    "minimum-width shared signature"
  ],
  "mechanism": "Write D323 signatures as nonnegative unit gap coordinates. Apply D281's bounded kernel atom to signed differences with a height-one coordinate.",
  "input": "Named retained rooted tree, admissible D323 signature and a supplied source placement. Adjacent feasibility is required by the existence proof. The minimum-width selector needs independently available geometry.",
  "topology": "Actual original tree with named leaves added only at the actual marked root.",
  "domain": "Exact conditional reconstruction between successive feasible widths of the same signature. Independent adjacent minimum-width supply on stated previously supplied extreme-host domains.",
  "ports": "Actual augmented root and designated original leaf, retained high order, exact low coordinates and actual edge owners.",
  "resources": "Exact low-pair occupancy, middle ownership, upper offsets, nonnegative gaps and complete named root complement.",
  "output": "Finite width-independent signed reconstruction from any feasible supplied placement of a shared signature. Exact adjacent-column selector, with an independently supplied subdomain.",
  "exclusion": "Shared feasibility need not supply a binary decrement. Universal independent signature selection and full compatible downward existence remain open.",
  "dependencies": [
    "K-D323-LEAF-AUGMENTATION-SIGNATURES",
    "K-D281-SIBLING-RANK-INFLATION",
    "K-D297-ROOT-CONSISTENT-PARITY-BASES",
    "K-D309-COMMON-CENTER-MAGNITUDE"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D324_SIGNED_GAP_RECONSTRUCTION/PROOFS.md",
    "evidence/validation/D324_SIGNED_GAP_RECONSTRUCTION/SELECTOR.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D324 signed-gap reconstruction and minimum-width scope",
    "evidence/validation/D324_SIGNED_GAP_RECONSTRUCTION/INDEPENDENT_REVIEW.md",
    "evidence/validation/D324_SIGNED_GAP_RECONSTRUCTION/CLOSEOUT.md",
    "evidence/validation/D325_SEPARATOR_OWNERSHIP_TRANSPORT/D324_ACCEPTANCE.md"
  ],
  "navigation": [
    "evidence/validation/D324_SIGNED_GAP_RECONSTRUCTION/DECISION.md",
    "handoffs/CODEX-20261203-d324-signed-gaps.md"
  ],
  "supersedes": []
}
```

## D325 separator ownership and compact supply

**Director-accepted at exact symbolic scope.** Nested descendant cuts retaining their local maximum owner force a quadratic label bound. Exact nonbacktracking separator routing represents the supplied ownership permutation. D297 independently generates width one at unrestricted label width, and fixing ownership in its determinant system preserves that width. Compactness and global distinctness remain joint. All six adaptive predicates have provisional positives on each registered original. Two host-specific G1 F1 primary-only nonfindings remain provisional. The accepted ordinary union does not expand. [Proof](../evidence/validation/D325_SEPARATOR_OWNERSHIP_TRANSPORT/PROOFS.md) · [Interpretation](../evidence/validation/D325_SEPARATOR_OWNERSHIP_TRANSPORT/INTERPRETATION.md) · [Independent review](../evidence/validation/D325_SEPARATOR_OWNERSHIP_TRANSPORT/INDEPENDENT_REVIEW.md).

```lcl-capability
{
  "schema": 1,
  "id": "K-D325-SEPARATOR-OWNERSHIP",
  "investigations": ["D325"],
  "kind": "formulation",
  "status": "accepted",
  "title": "Separator ownership routing and compactness bounds",
  "aliases": ["closed-cut bound", "maximum ownership export", "bounded separator permutation"],
  "mechanism": "Route each actual child-indexed edge owner on its physical tree path and telescope nested cuts that retain their maximum.",
  "input": "Actual rooted named tree, with equal positive coordinate and edge palettes for the ownership bound, or a supplied permissible routing for numerical integration.",
  "topology": "Arbitrary actual rooted trees. The displacement obstruction concerns actual pendant hosts of paths.",
  "domain": "Exact owner permutations fixing actual root neighbors and bounded directional cut crossings. The determinant fallback supplies large-width labels independently.",
  "ports": "Actual physical parent edges, paired directional strands, retained root and named owner vertices.",
  "resources": "Positive exact owner and difference palettes. Compact use still needs the actual original alphabet and global distinctness.",
  "output": "Exact routing, a necessary maximum-export bound and independent width-one supply at unrestricted coordinate width.",
  "exclusion": "Neither bounded cuts nor the independent D297 starts supply arbitrary compact geometry. No expansion of ordinary coverage.",
  "dependencies": ["K-D297-ROOT-CONSISTENT-PARITY-BASES", "K-D324-SIGNED-GAP-RECONSTRUCTION"],
  "compatibility": [],
  "primary": ["evidence/validation/D325_SEPARATOR_OWNERSHIP_TRANSPORT/PROOFS.md"],
  "disposition": ["research/FINDINGS.md::## D325 separator ownership and compact supply", "evidence/validation/D325_SEPARATOR_OWNERSHIP_TRANSPORT/INDEPENDENT_REVIEW.md", "evidence/validation/D325_SEPARATOR_OWNERSHIP_TRANSPORT/CLOSEOUT.md", "evidence/validation/D326_RESOURCE_CHAIN_SUPPLY/D325_ACCEPTANCE.md"],
  "navigation": ["evidence/validation/D325_SEPARATOR_OWNERSHIP_TRANSPORT/DECISION.md", "handoffs/CODEX-20261203-d325-separator-ownership.md"],
  "supersedes": []
}
```

## D326 resource chains and reserve-relative separator supply

**Director-accepted at exact symbolic scope.** Short branches split into exact complementary cycles, midpoint loops and open arithmetic resource paths, with exact branch-cut exchange counts. Separator capacity yields an exponential bound for disjoint spans at fixed width, allowing holes and adaptive roots. The joint endpoint equation plus the named label partition characterizes exact reconstruction. An independently consistent continuation and a sufficient actual direct-leaf reserve yield a complete construction for arbitrary short-branch terminal quotas. The selected compact selector remains open throughout the ordinary residual. [Proof](../evidence/validation/D326_RESOURCE_CHAIN_SUPPLY/PROOFS.md) · [Controls](../evidence/validation/D326_RESOURCE_CHAIN_SUPPLY/CONTROLS.md) · [Independent scope](../evidence/validation/D326_RESOURCE_CHAIN_SUPPLY/INDEPENDENT_REVIEW.md).

```lcl-capability
{
  "schema": 1,
  "id": "K-D326-RESOURCE-CHAIN-SUPPLY",
  "investigations": ["D326"],
  "kind": "extension-supplier",
  "status": "accepted",
  "title": "Exact short-branch resource chains and direct-reserve supply",
  "aliases": ["separator capacity", "arithmetic resource chains", "separated spans"],
  "mechanism": "Partition short-branch resources into closed complementary cycles or open paths, enforce exact endpoint balance, and independently pack reflected terminal intervals under the stated reserve.",
  "input": "Actual rooted original and a separately root-consistent continuation. For the independent construction the actual direct reserve must meet its explicit threshold.",
  "topology": "Actual rooted named trees split into one retained continuation and arbitrary many short branches at zero, as at a lobster's witnessing spine endpoint.",
  "domain": "Exact local/joint resource characterization and independent reserve-relative construction with arbitrary short-branch terminal quotas and independently consistent continuation.",
  "ports": "Actual root and continuation incidence, actual short centers and terminal hosts, actual direct leaves and their common complement.",
  "resources": "Disjoint literal vertex-label partition and exact positive differences. Global discrepancy uses actual arithmetic endpoints.",
  "output": "Named complete root-zero labeling under the stated reserve, and a lower bound for bounded-width disjoint-span architectures.",
  "exclusion": "Universal compact supply remains open. Disjoint spans fail on an ordinarily supplied family even with adaptive roots. No accepted expansion of ordinary coverage.",
  "dependencies": ["K-D325-SEPARATOR-OWNERSHIP", "K-D297-ROOT-CONSISTENT-PARITY-BASES"],
  "compatibility": [],
  "primary": ["evidence/validation/D326_RESOURCE_CHAIN_SUPPLY/PROOFS.md"],
  "disposition": ["research/FINDINGS.md::## D326 resource chains and reserve-relative separator supply", "evidence/validation/D326_RESOURCE_CHAIN_SUPPLY/INDEPENDENT_REVIEW.md", "evidence/validation/D326_RESOURCE_CHAIN_SUPPLY/CLOSEOUT.md", "evidence/validation/D327_ADAPTIVE_RANK_WEAVING/D326_ACCEPTANCE.md"],
  "navigation": ["evidence/validation/D326_RESOURCE_CHAIN_SUPPLY/DECISION.md", "handoffs/CODEX-20261203-d326-resource-chains.md"],
  "supersedes": []
}
```

## D327 adaptive rank-weave arithmetic and independent traversal references

**Director-accepted at exact symbolic scope.** The distinct-weight variation bound rules out the fixed dihedral halving-order architecture on long paths. Exact rank weaves, a bounded rational reference generator and interval membership give a literal adaptive consumer; short branches admit B and at most two long continuations remain. One completed provisional tranche gives positive E/F/B/C/W adaptive unions on four named originals, six E-only specified roots with primary-only W nonfindings and six mixed-only supplied placements with pure alternatives on their roots. The joint arbitrary selector and exact ordinary residual remain open. [Proof](../evidence/validation/D327_ADAPTIVE_RANK_WEAVING/PROOFS.md) · [Interpretation](../evidence/validation/D327_ADAPTIVE_RANK_WEAVING/INTERPRETATION.md) · [Independent review](../evidence/validation/D327_ADAPTIVE_RANK_WEAVING/INDEPENDENT_REVIEW.md).

```lcl-capability
{
  "schema": 1,
  "id": "K-D327-ADAPTIVE-RANK-WEAVE",
  "investigations": ["D327"],
  "kind": "formulation",
  "status": "accepted",
  "title": "Adaptive literal rank weaves and independent branch reference orders",
  "aliases": ["total variation bound", "interval extreme-removal DP", "branch weave"],
  "mechanism": "Shuffle actual locally ordered names, compute literal edge shift from foreign labels, and match branch traversal tokens by deleting interval endpoints.",
  "input": "Actual named root-zero placement for membership, or independently selected local reference orders and compatible branch pools for constructive use.",
  "topology": "Actual rooted trees; arbitrary short branches allow postorder. A rooted lobster has at most two longer parts.",
  "domain": "Exact rank arithmetic and extreme-removal recognition in all identified premises, and a fixed-dihedral path obstruction.",
  "ports": "Actual root, literal parent edges, exact original names and actual same-parent siblings only.",
  "resources": "Partition of original positive label alphabet and complete original edge spectrum, with interval-coded actual pool choices.",
  "output": "Exact named residue-free weave and criterion for supplied membership, without independently selecting general compact pools.",
  "exclusion": "No universal adaptive menu theorem, no ordinary negative, and no accepted ordinary coverage expansion.",
  "dependencies": ["K-D325-SEPARATOR-OWNERSHIP", "K-D326-RESOURCE-CHAIN-SUPPLY", "K-D297-ROOT-CONSISTENT-PARITY-BASES"],
  "compatibility": [],
  "primary": ["evidence/validation/D327_ADAPTIVE_RANK_WEAVING/PROOFS.md"],
  "disposition": ["research/FINDINGS.md::## D327 adaptive rank-weave arithmetic and independent traversal references", "evidence/validation/D327_ADAPTIVE_RANK_WEAVING/INDEPENDENT_REVIEW.md", "evidence/validation/D327_ADAPTIVE_RANK_WEAVING/CLOSEOUT.md", "evidence/validation/D328_RANK_MOMENT_SELECTION/D327_ACCEPTANCE.md"],
  "navigation": ["evidence/validation/D327_ADAPTIVE_RANK_WEAVING/DECISION.md", "handoffs/CODEX-20261203-d327-adaptive-rank-weaving.md"],
  "supersedes": []
}
```

## D328 rank moments and closed unit-arm supply

**Director-accepted at exact symbolic scope.** [D328 Director acceptance](../evidence/validation/D329_MIXED_QUOTA_RESOURCE_CYCLES/D328_ACCEPTANCE.md). Independent local orders give an exact expected difference moment and deterministic bracketing, with bounded swap error, a congruence and exact interpolation in the constant-step case. Named controls distinguish the congruence, exact moment and literal spectrum, and the homogeneous compact-order bouquet has the stated sharp moment obstruction. On a fitting independently balanced prefix, the residual doubling graph gives an exact closed unit-arm supplier with a sharper direct reserve in the pure unit case. Compact continuation and compatible open allocation remain unsupplied. [Proofs](../evidence/validation/D328_RANK_MOMENT_SELECTION/PROOFS.md) · [Exact supply domain](../evidence/validation/D328_RANK_MOMENT_SELECTION/SUPPLY.md) · [Review](../evidence/validation/D328_RANK_MOMENT_SELECTION/INDEPENDENT_REVIEW.md).

```lcl-capability
{
  "schema": 1,
  "id": "K-D328-RANK-MOMENT-SELECTION",
  "investigations": [
    "D328"
  ],
  "kind": "extension-supplier",
  "status": "accepted",
  "title": "Derandomized rank moments and exact closed unit-arm completion",
  "aliases": [
    "cross-branch shuffle",
    "difference moment",
    "doubling-pair capacity",
    "closed unit arms"
  ],
  "mechanism": "Use conditional expectations and adjacent shuffles for the scalar moment. Match residual positive labels on doubling paths for exact closed unit-arm completion.",
  "input": "Independently supplied local orders for the moment result. For the full-spectrum extension, an independently balanced named partial tree fitting the original alphabet, with only unit arms and direct leaves remaining.",
  "topology": "Finite rooted trees for moment identities. Actual lobster branches and fixed balanced prefixes for the stated structural construction.",
  "domain": "Exact integer moment bracketing with compact graceful local branches, interpolation under the precise constant-step premise, and exact closed completion under the residual capacity test.",
  "ports": "Actual root and retained continuation, actual named central vertices and their physical terminal or direct leaves.",
  "resources": "Full positive label and weight inventories. A closed unit arm consumes the identical pair x, 2x in both inventories.",
  "output": "Exact moment constraints and a full ordinary witness when residual doubling capacity fills the actual unit arms and directs.",
  "exclusion": "Gcd alone and the scalar moment are insufficient in general. Compact prefix availability and open-path selection are unsupplied. No new accepted ordinary coverage.",
  "dependencies": [
    "K-D327-ADAPTIVE-RANK-WEAVE",
    "K-D326-RESOURCE-CHAIN-SUPPLY",
    "K-D297-ROOT-CONSISTENT-PARITY-BASES"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D328_RANK_MOMENT_SELECTION/PROOFS.md",
    "evidence/validation/D328_RANK_MOMENT_SELECTION/SUPPLY.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D328 rank moments and closed unit-arm supply",
    "evidence/validation/D328_RANK_MOMENT_SELECTION/INDEPENDENT_REVIEW.md",
    "evidence/validation/D328_RANK_MOMENT_SELECTION/CLOSEOUT.md",
    "evidence/validation/D329_MIXED_QUOTA_RESOURCE_CYCLES/D328_ACCEPTANCE.md"
  ],
  "navigation": [
    "evidence/validation/D328_RANK_MOMENT_SELECTION/DECISION.md",
    "handoffs/CODEX-20261203-d328-rank-moment-selection.md"
  ],
  "supersedes": []
}
```

## D329 scalar capacity, resource cycles and mixed-quota renewal

**Director-accepted at exact symbolic scope.** [D329 Director acceptance](../evidence/validation/D330_CROSS_SECTION_RESOURCE_TRANSPORT/D329_ACCEPTANCE.md). Exact scalar capacity and a colored terminal permutation govern a fixed balanced prefix. Small quotas force complete banks at zero capacity. Independently supplied equality and asymmetric mixed rows, including a balanced-surplus integer-cycle selector, give both palettes on their exact reserve domains. All registered predicates were resolved symbolically, with a necessary five-cycle on the actual noncompact X4 prefix at zero direct reserve and exclusion of X5 at its fixed prefix. No Discovery was released. [Proofs](../evidence/validation/D329_MIXED_QUOTA_RESOURCE_CYCLES/PROOFS.md) · [Case scopes](../evidence/validation/D329_MIXED_QUOTA_RESOURCE_CYCLES/REGISTRATION.md) · [Separate reviews](../evidence/validation/D329_MIXED_QUOTA_RESOURCE_CYCLES/INDEPENDENT_REVIEW.md).

```lcl-capability
{
  "schema": 1,
  "id": "K-D329-MIXED-QUOTA-RESOURCE-CYCLES",
  "investigations": [
    "D329"
  ],
  "kind": "extension-supplier",
  "status": "accepted",
  "title": "Mixed-quota colored resource cycles and compact prefix renewal",
  "aliases": [
    "scalar residual capacity",
    "forced banks",
    "terminal resource permutation",
    "integer cycle surplus",
    "mirrored mixed rows"
  ],
  "mechanism": "Maximize literal scalar by sorted endpoint coefficients. Supply exact terminal weights by colored permutations, mirrored and displaced rows, or matched integer-cycle singleton offsets.",
  "input": "Actual root-zero balanced retained prefix with both positive palettes fitting the original alphabet, plus the exact original short branch quotas and actual direct leaves.",
  "topology": "Rooted retained tree with actual short branches and direct leaves at its root. Compact continuation renews only at supplied actual ports.",
  "domain": "Exact scalar capacity and colored resource equivalence; independently constructed common quota and specified mixed quota banks under their exact balance, center and direct-reserve conditions.",
  "ports": "Fixed physical root and original incidences. Same-root renewal or complementation to an actual designated maximum center with suitable quota.",
  "resources": "Exact residual alphabet in both palettes, terminal cycle arcs, actual distinct center and direct coordinates, and literal reflected or permuted row allocations.",
  "output": "Exact condition for a supplied colored permutation, scoped forced banks, independent full-spectrum supplier on its stated capacity domains and explicit fixed-prefix restrictions.",
  "exclusion": "Scalar capacity alone is insufficient. Arbitrary quota compatibility, general compact prefix and continuation supply remain open. No accepted ordinary expansion.",
  "dependencies": [
    "K-D328-RANK-MOMENT-SELECTION",
    "K-D326-RESOURCE-CHAIN-SUPPLY",
    "K-D297-ROOT-CONSISTENT-PARITY-BASES"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D329_MIXED_QUOTA_RESOURCE_CYCLES/PROOFS.md",
    "evidence/validation/D329_MIXED_QUOTA_RESOURCE_CYCLES/REGISTRATION.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D329 scalar capacity, resource cycles and mixed-quota renewal",
    "evidence/validation/D329_MIXED_QUOTA_RESOURCE_CYCLES/INDEPENDENT_REVIEW.md",
    "evidence/validation/D329_MIXED_QUOTA_RESOURCE_CYCLES/CLOSEOUT.md",
    "evidence/validation/D330_CROSS_SECTION_RESOURCE_TRANSPORT/D329_ACCEPTANCE.md"
  ],
  "navigation": [
    "evidence/validation/D329_MIXED_QUOTA_RESOURCE_CYCLES/DECISION.md",
    "handoffs/CODEX-20261203-d329-mixed-quota-resource-cycles.md"
  ],
  "supersedes": []
}
```

## D330 simultaneous spine collapse and cross-section transport

**Director-accepted at exact symbolic scope.** [D330 Director acceptance](../evidence/validation/D331_DESCENDING_SPECTRUM_REPAIR/D330_ACCEPTANCE.md). The universal original-size caterpillar collapse, exact bank filtration and migration bound support independent restoration by supplied colored section pairs. Heterogeneous quotas, different center counts, and genuinely nonadjacent fitting noncompact pools have explicit constructions. All eight fixed source spines of the four registered originals fail even after global off-spine release, giving all 24 symbolic dispositions without Discovery. A broad extreme-weight obstruction isolates the fixed sweep limitation. [Proofs](../evidence/validation/D330_CROSS_SECTION_RESOURCE_TRANSPORT/PROOFS.md) · [Case scopes](../evidence/validation/D330_CROSS_SECTION_RESOURCE_TRANSPORT/REGISTRATION.md) · [Reviews](../evidence/validation/D330_CROSS_SECTION_RESOURCE_TRANSPORT/INDEPENDENT_REVIEW.md).

```lcl-capability
{
  "schema": 1,
  "id": "K-D330-CROSS-SECTION-RESOURCE-TRANSPORT",
  "investigations": [
    "D330"
  ],
  "kind": "extension-supplier",
  "status": "accepted",
  "title": "Simultaneous named collapse and exact cross-section resource transport",
  "aliases": [
    "alternating sweep",
    "section bank filtration",
    "terminal migration",
    "opposite-polarity matching",
    "fixed-spine obstruction"
  ],
  "mechanism": "Sweep the same-order named caterpillar, then independently restore disjoint local or paired sections with colored sum-matchings on exact label and difference banks.",
  "input": "An actual witnessing spine, independently supplied collapsed sweep and actual local or pair operands covering the required sections under their exact bank and quota conditions.",
  "topology": "Arbitrary lobster for universal named collapse. Any finite spine covered by independently compatible pairs and singleton sections for restoration.",
  "domain": "Exact bank filtration and migration bound; complete opposite-bank matching conditions; independent adjacent heterogeneous and nonadjacent offset suppliers on their exact supports.",
  "ports": "Original spine vertices and actual centers, terminal incidences and direct leaves, with exact inverse log.",
  "resources": "Disjoint consecutive collapsed label/difference banks, literal terminal migrations and exact original cycles or colored allocations.",
  "output": "An independent graceful original on proved paired domains, and scoped fixed-sweep obstructions even when all off-spine labels are released.",
  "exclusion": "No universal independent spine or arbitrary quota compatibility selector. Fixed-sweep failures do not exclude ordinary gracefulness.",
  "dependencies": [
    "K-D329-MIXED-QUOTA-RESOURCE-CYCLES",
    "K-D326-RESOURCE-CHAIN-SUPPLY",
    "K-D321-SAME-ORDER-CORE-DESCENT"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D330_CROSS_SECTION_RESOURCE_TRANSPORT/PROOFS.md",
    "evidence/validation/D330_CROSS_SECTION_RESOURCE_TRANSPORT/REGISTRATION.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D330 simultaneous spine collapse and cross-section transport",
    "evidence/validation/D330_CROSS_SECTION_RESOURCE_TRANSPORT/INDEPENDENT_REVIEW.md",
    "evidence/validation/D330_CROSS_SECTION_RESOURCE_TRANSPORT/CLOSEOUT.md",
    "evidence/validation/D331_DESCENDING_SPECTRUM_REPAIR/D330_ACCEPTANCE.md"
  ],
  "navigation": [
    "evidence/validation/D330_CROSS_SECTION_RESOURCE_TRANSPORT/DECISION.md",
    "handoffs/CODEX-20261203-d330-cross-section-resource-transport.md"
  ],
  "supersedes": []
}
```

## D331 compact descending spectra and adaptive seed obstruction

**Director-accepted at exact symbolic scope.** [D331 Director acceptance](../evidence/validation/D332_DESCENDING_SPECTRUM_INSERTION/D331_ACCEPTANCE.md). Alternating ancestor schedules give independent compact exact spectra, and reverse layers give within-layer injectivity. Exact subtree translations characterize collision changes and the lower-exit criterion governs plateaus. The prescribed deterministic reverse-layer seed fails nonincreasing repair at every root of the named three-unit-arm lobster despite an alternating graceful witness. Odd hub seeds also give an unbounded strict-sink family. U5 hub is excluded and U5 center A/N are supplied symbolically. All landscape traversal remains unvisited. [Proofs](../evidence/validation/D331_DESCENDING_SPECTRUM_REPAIR/PROOFS.md) · [Limits](../evidence/validation/D331_DESCENDING_SPECTRUM_REPAIR/LIMITATION.md) · [Reviews](../evidence/validation/D331_DESCENDING_SPECTRUM_REPAIR/INDEPENDENT_REVIEW.md).

```lcl-capability
{
  "schema": 1,
  "id": "K-D331-DESCENDING-SPECTRUM-REPAIR",
  "investigations": [
    "D331"
  ],
  "kind": "formulation",
  "status": "accepted",
  "title": "Compact alternating descendant spectra and collision plateau limits",
  "aliases": [
    "reverse-layer initialization",
    "ancestor schedule",
    "collision plateau",
    "all-root seed obstruction",
    "connected edge prefix"
  ],
  "mechanism": "Integrate descending actual edge magnitudes with alternating rooted signs and analyze exact multiplicity changes under adjacent incomparable subtree translations.",
  "input": "An actual named rooted tree and a valid ancestor order, with independently generated reverse-layer seeds when that rule is under test.",
  "topology": "Every finite tree for compact spectrum and exact exchange arithmetic. Named rooted lobsters and unit-arm families for the stated obstructions and suppliers.",
  "domain": "Exact compact initialization, within-layer injectivity, lower-exit plateau criterion, inherited all-downward short-branch extensions, and strict and all-root deterministic seed limits.",
  "ports": "Actual chosen root, original edges indexed by nonroot vertices, and the actual maximum edge for complement/reroot transport.",
  "resources": "Full actual difference alphabet, compact vertex alphabet, named collision multiplicities and exact descendant shifts.",
  "output": "A compact exact-spectrum state and rigorous repair conditions. The specified seed can fail at every root despite alternating graceful availability.",
  "exclusion": "No universal A exclusion, arbitrary-seed obstruction, connected-prefix solution or accepted ordinary coverage expansion.",
  "dependencies": [
    "K-D330-CROSS-SECTION-RESOURCE-TRANSPORT",
    "K-D329-MIXED-QUOTA-RESOURCE-CYCLES",
    "K-D328-RANK-MOMENT-SELECTION"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D331_DESCENDING_SPECTRUM_REPAIR/PROOFS.md",
    "evidence/validation/D331_DESCENDING_SPECTRUM_REPAIR/LIMITATION.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D331 compact descending spectra and adaptive seed obstruction",
    "evidence/validation/D331_DESCENDING_SPECTRUM_REPAIR/INDEPENDENT_REVIEW.md",
    "evidence/validation/D331_DESCENDING_SPECTRUM_REPAIR/CLOSEOUT.md",
    "evidence/validation/D332_DESCENDING_SPECTRUM_INSERTION/D331_ACCEPTANCE.md"
  ],
  "navigation": [
    "evidence/validation/D331_DESCENDING_SPECTRUM_REPAIR/DECISION.md",
    "handoffs/CODEX-20261203-d331-descending-spectrum-repair.md"
  ],
  "supersedes": []
}
```

## D332 descending-spectrum insertion and adaptive growth obstruction

**Director-accepted at exact symbolic scope.** [D332 Director acceptance](../evidence/validation/D333_POLYNOMIAL_LOBSTER_SEEDS/D332_ACCEPTANCE.md). Single-cut unit feasibility is equivalent to independently growing every amount at that cut, and exact ordered-pair coefficients govern simultaneous independent growth. At a literal representative the seam equals D281's zero column, and a first valid empty-host insertion creates such a representative. The actual caterpillar sweep and direct-root renewal give independent suppliers on stated domains. Every support-minimal subdivided bouquet with at least three arms obstructs adaptive G. S1 has symbolic A/H everywhere registered and no G. S2/S3 and conditional Discovery remain unvisited. [Proofs](../evidence/validation/D332_DESCENDING_SPECTRUM_INSERTION/PROOFS.md) · [Limits](../evidence/validation/D332_DESCENDING_SPECTRUM_INSERTION/LIMITATION.md) · [Reviews](../evidence/validation/D332_DESCENDING_SPECTRUM_INSERTION/INDEPENDENT_REVIEW.md).

```lcl-capability
{
  "schema": 1,
  "id": "K-D332-DESCENDING-SPECTRUM-INSERTION",
  "investigations": [
    "D332"
  ],
  "kind": "extension-supplier",
  "status": "accepted",
  "title": "Descending-spectrum seams for simultaneous exact pendant growth",
  "aliases": [
    "single cut",
    "virtual zero column",
    "simultaneous rank growth",
    "support-minimal base",
    "bouquet full-support obstruction"
  ],
  "mechanism": "Shift each old label by its exact rooted prefix sum, match single or coupled intended gap starts, and preserve both full palettes at actual hosts.",
  "input": "An actual named alternating graceful base and individually supplied valid cut/host pairs with their shared compatibility conditions.",
  "topology": "Finite rooted trees for the exact insertion and root renewal, with caterpillar path suppliers and all-root subdivided bouquet limitations.",
  "domain": "Exact unit and all-increment equivalence, independently compatible fixed slots, genuine empty hosts on the stated paths and direct-root extensions.",
  "ports": "Actual zero root, original ancestor order, named hosts and distinct numerical thresholds backed by their literal prefix edges.",
  "resources": "Biased rooted path shifts, all vertex gaps and exact edge-weight blocks with named reconstruction.",
  "output": "Independent arbitrary growth at all admitted ports, and explicit full-support obstructions allowing every alternating base and root in the stated family.",
  "exclusion": "No complete independent selector for arbitrary core/support, no general restriction on A or H, and no accepted ordinary coverage expansion.",
  "dependencies": [
    "K-D331-DESCENDING-SPECTRUM-REPAIR",
    "K-D330-CROSS-SECTION-RESOURCE-TRANSPORT",
    "K-D329-MIXED-QUOTA-RESOURCE-CYCLES"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D332_DESCENDING_SPECTRUM_INSERTION/PROOFS.md",
    "evidence/validation/D332_DESCENDING_SPECTRUM_INSERTION/LIMITATION.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D332 descending-spectrum insertion and adaptive growth obstruction",
    "evidence/validation/D332_DESCENDING_SPECTRUM_INSERTION/INDEPENDENT_REVIEW.md",
    "evidence/validation/D332_DESCENDING_SPECTRUM_INSERTION/CLOSEOUT.md",
    "evidence/validation/D333_POLYNOMIAL_LOBSTER_SEEDS/D332_ACCEPTANCE.md"
  ],
  "navigation": [
    "evidence/validation/D332_DESCENDING_SPECTRUM_INSERTION/DECISION.md",
    "handoffs/CODEX-20261203-d332-descending-spectrum-insertion.md"
  ],
  "supersedes": []
}
```

## D333 polynomial consistent seeds and quantitative named completion

**Director-accepted at exact symbolic scope.** [D333 Director acceptance](../evidence/validation/D334_POLYNOMIAL_REDUCTION_CERTIFICATION/D333_ACCEPTANCE.md). Every actual rooted lobster has an independently selectable exact integer consistent labeling with cubic maximum and linear maximum/minimum ratio. The actual named parity base completes under the single-reservoir inequality, with a separate unscaled E=0 case. The uniform O(n⁵) all-support implication explicitly requires the external two-site theorem. The graph semantics, trigger and selected mathematical dependencies were independently reconstructed, and reported Lean verification remains external. Q1–Q4 numerical predicates are UNVISITED / NOT RELEASED at the major-theorem exit. [Proof](../evidence/validation/D333_POLYNOMIAL_LOBSTER_SEEDS/PROOFS.md) · [External audit](../evidence/validation/D333_POLYNOMIAL_LOBSTER_SEEDS/EXTERNAL_AUDIT.md) · [Reviews](../evidence/validation/D333_POLYNOMIAL_LOBSTER_SEEDS/INDEPENDENT_REVIEW.md).

```lcl-capability
{
  "schema": 1,
  "id": "K-D333-POLYNOMIAL-LOBSTER-SEEDS",
  "investigations": [
    "D333"
  ],
  "kind": "extension-supplier",
  "status": "accepted",
  "title": "Polynomial exact consistent seeds and named reservoir completion",
  "aliases": [
    "dyadic exclusions",
    "triple packets",
    "leaf threshold",
    "polynomial magnitude reduction"
  ],
  "mechanism": "Construct exact root-zero equal palettes by dyadically separated sibling pairs, actual spine triples and final half-steps, then fill actual parity quotas by exact complementary pairs and root fill.",
  "input": "An actual rooted lobster and a witnessing spine for the seed. Actual core, quotas and sufficient final capacity for original completion.",
  "topology": "Every actual rooted lobster for seed consistency. Every actual lobster satisfying the named single-reservoir capacity for original completion.",
  "domain": "Cubic maximum and linear ratio, exact unconditional single-reservoir assembly. Uniform degree-five all-support consequence uses the separately identified external two-site premise.",
  "ports": "An actual chosen root, true spine and approach, positive parity hosts, and exact original leaf names.",
  "resources": "Equal positive vertex and actual edge palettes, a bounded ratio and exact complementary pair reserve.",
  "output": "Independent seed and scoped ordinary solution. Ratio-three and fixed consecutive-packet obstructions.",
  "exclusion": "General compact supply, external marked modular construction, bounded-magnitude residual and arbitrary core size remain unresolved. No established strict expansion of the accepted ordinary union.",
  "dependencies": [
    "K-D297-ROOT-CONSISTENT-PARITY-BASES",
    "K-D309-COMMON-CENTER-MAGNITUDE"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D333_POLYNOMIAL_LOBSTER_SEEDS/PROOFS.md",
    "evidence/validation/D333_POLYNOMIAL_LOBSTER_SEEDS/EXTERNAL_AUDIT.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D333 polynomial consistent seeds and quantitative named completion",
    "evidence/validation/D333_POLYNOMIAL_LOBSTER_SEEDS/INDEPENDENT_REVIEW.md",
    "evidence/validation/D333_POLYNOMIAL_LOBSTER_SEEDS/CLOSEOUT.md",
    "evidence/validation/D334_POLYNOMIAL_REDUCTION_CERTIFICATION/D333_ACCEPTANCE.md"
  ],
  "navigation": [
    "evidence/validation/D333_POLYNOMIAL_LOBSTER_SEEDS/DECISION.md",
    "evidence/validation/D333_POLYNOMIAL_LOBSTER_SEEDS/COMPARISON.md",
    "handoffs/CODEX-20261203-d333-polynomial-lobster-seeds.md"
  ],
  "supersedes": []
}
```

## D334 sharper consistent seeds and polynomial magnitude reduction

**Director-accepted at exact symbolic scope.** [D334 acceptance](../evidence/validation/D335_CERTIFICATION_RECOVERY/D334_ACCEPTANCE.md). At every actual lobster root the independent exact seed has maximum O(S² log S) and unchanged linear ratio. Named single-reservoir completion uses its sufficient capacity, retaining the separate unscaled E=0 case. At D334 closeout the exact external Certification dependency remained unreleased and the support-sensitive uniform O(n⁵) tail was conditional. Q1–Q4 remain UNVISITED / NOT RELEASED. [Later D335 acceptance](../evidence/validation/D336_TAIL_DEFECT_TRANSPORT/D335_ACCEPTANCE.md) · [Proofs](../evidence/validation/D334_POLYNOMIAL_REDUCTION_CERTIFICATION/PROOFS.md) · [Source audit](../evidence/validation/D334_POLYNOMIAL_REDUCTION_CERTIFICATION/SOURCE_AUDIT.md) · [Closeout](../evidence/validation/D334_POLYNOMIAL_REDUCTION_CERTIFICATION/CLOSEOUT.md).

```lcl-capability
{
  "schema": 1,
  "id": "K-D334-POLYNOMIAL-MAGNITUDE-REDUCTION",
  "investigations": [
    "D334"
  ],
  "kind": "extension-supplier",
  "status": "accepted",
  "title": "Sharper exact seeds and polynomial magnitude reduction",
  "aliases": [
    "integer logarithm seed",
    "closed packet",
    "two-site no-discount theorem",
    "degree-five edge cutoff"
  ],
  "mechanism": "Construct exact rooted seed by bounded dyadic exclusions, use actual complementary leaf pairs and apply the exact two-site graph theorem to the complementary sufficient-supply case.",
  "input": "An actual rooted lobster and the witnessing structure, or its actual core and precise named quotas for original assembly.",
  "topology": "Every actual finite rooted lobster for the bound. Actual originals meeting the stated magnitude conditions for completion.",
  "domain": "O(S² log S) seed, O(S) ratio and exact named single-reservoir completion. At D334 closeout the exact external Certification dependency remained unreleased and the support-sensitive uniform O(n⁵) tail was conditional.",
  "ports": "Actual chosen root, original parity hosts, both actual sites and leaf host fibers.",
  "resources": "Equal actual label and difference sets, exact integer exponent choice and sufficient magnitude capacity.",
  "output": "Sharper independent seed and single-reservoir theorem. At D334 closeout the exact external Certification dependency remained unreleased and the support-sensitive uniform O(n⁵) tail was conditional.",
  "exclusion": "No structural size bound, closure of the bounded-magnitude complement or final ordinary resolution. Q1–Q4 remain unvisited.",
  "dependencies": [
    "K-D333-POLYNOMIAL-LOBSTER-SEEDS",
    "K-D297-ROOT-CONSISTENT-PARITY-BASES",
    "K-D309-COMMON-CENTER-MAGNITUDE"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D334_POLYNOMIAL_REDUCTION_CERTIFICATION/PROOFS.md",
    "evidence/validation/D334_POLYNOMIAL_REDUCTION_CERTIFICATION/SOURCE_AUDIT.md",
    "evidence/validation/D334_POLYNOMIAL_REDUCTION_CERTIFICATION/D334Audit.lean"
  ],
  "disposition": [
    "research/FINDINGS.md::## D334 sharper consistent seeds and polynomial magnitude reduction",
    "evidence/validation/D334_POLYNOMIAL_REDUCTION_CERTIFICATION/INDEPENDENT_REVIEW.md",
    "evidence/validation/D334_POLYNOMIAL_REDUCTION_CERTIFICATION/CLOSEOUT.md",
    "evidence/validation/D335_CERTIFICATION_RECOVERY/D334_ACCEPTANCE.md"
  ],
  "navigation": [
    "evidence/validation/D334_POLYNOMIAL_REDUCTION_CERTIFICATION/DECISION.md",
    "handoffs/CODEX-20261203-d334-polynomial-reduction-certification.md"
  ],
  "supersedes": []
}
```

## D335 exact two-site Certification and polynomial magnitude reduction

**Director-accepted at exact formal and mathematical scope.** [Acceptance](../evidence/validation/D336_TAIL_DEFECT_TRANSPORT/D335_ACCEPTANCE.md). The single authorized B1 audit of the exact no-discount two-site theorem matched the full type and direct allowed axiom set, with zero returns and a drained native Job. The accepted support-sensitive magnitude cutoff is uniformly O(n⁵), with the separate unscaled E = 0 case. D309 remains unconditional and bounded-magnitude originals across unbounded core size remain open. Q1–Q4 are UNVISITED / NOT RELEASED. [Audit](../evidence/validation/D335_CERTIFICATION_RECOVERY/D335_CERTIFICATION.md) · [Independent review](../evidence/validation/D335_CERTIFICATION_RECOVERY/INDEPENDENT_REVIEW.md) · [Proof](../evidence/validation/D335_CERTIFICATION_RECOVERY/PROOFS.md).

```lcl-capability
{
  "schema": 1,
  "id": "K-D335-EXACT-TWO-SITE-CERTIFICATION",
  "investigations": [
    "D335"
  ],
  "kind": "extension-supplier",
  "status": "accepted",
  "title": "Exact two-site Certification and support-sensitive polynomial magnitude reduction",
  "aliases": [
    "polynomial leaf extension",
    "certified two-site audit",
    "degree-five magnitude reduction"
  ],
  "mechanism": "Use the exact no-discount theorem for two large sites and the independently supplied D334 reservoir theorem for the parity-bounded complementary case.",
  "input": "Actual finite nonleaf core with precise natural pendant quotas and named leaf fibers.",
  "topology": "Arbitrary actual finite lobster cores and quota supports across the sufficient magnitude domain.",
  "domain": "Exact Lean dependency and uniform O(n⁵) sufficient total-size cutoff accepted by the Director. Separate unconditional D334 reservoir scope remains.",
  "ports": "Actual distinct large sites or an actual maximum reservoir host, plus literal named leaf fibers and zero quotas.",
  "resources": "Exact two complete inventories and even trigger reduced capacity with untouched original names.",
  "output": "Exact graph-level theorem type and allowed axiom closure, and Director-accepted named support-sensitive magnitude reduction.",
  "exclusion": "Arbitrary core size, bounded-magnitude originals and universal compatible numerical reconstruction remain open.",
  "dependencies": [
    "K-D334-POLYNOMIAL-MAGNITUDE-REDUCTION",
    "K-D309-COMMON-CENTER-MAGNITUDE"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D335_CERTIFICATION_RECOVERY/PROOFS.md",
    "evidence/validation/D335_CERTIFICATION_RECOVERY/D335Audit.lean",
    "evidence/validation/D335_CERTIFICATION_RECOVERY/D335_CERTIFICATION.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D335 exact two-site Certification and polynomial magnitude reduction",
    "evidence/validation/D335_CERTIFICATION_RECOVERY/INDEPENDENT_REVIEW.md",
    "evidence/validation/D335_CERTIFICATION_RECOVERY/CLOSEOUT.md",
    "evidence/validation/D336_TAIL_DEFECT_TRANSPORT/D335_ACCEPTANCE.md"
  ],
  "navigation": [
    "evidence/validation/D335_CERTIFICATION_RECOVERY/DECISION.md",
    "handoffs/CODEX-20261203-d335-certification-recovery.md"
  ],
  "supersedes": []
}
```

## D336 independent tail-defect initialization and exact discrepancy flux

**Director-accepted at exact symbolic scope.** [Acceptance](../evidence/validation/D337_CORE_FIBER_REPAIR/D336_ACCEPTANCE.md). Every actual lobster has an independently supplied original-alphabet seed with consecutive missing edge-weight tail of length at most the core edge count, with the upper bound sharp. Exact cumulative discrepancy and signed transposition flux give a conditional plateau-termination theorem, a selectable fixed-core leaf component and constructive double-star repair. One admitted discriminator reported 19 provisional positive lane dispositions supported by 10 actual paths, with 3 INCOMPLETE and 10 UNVISITED. [Exact proofs](../evidence/validation/D336_TAIL_DEFECT_TRANSPORT/PROOFS.md) · [Discovery scope](../evidence/validation/D336_TAIL_DEFECT_TRANSPORT/OUTCOME.md) · [Closeout](../evidence/validation/D336_TAIL_DEFECT_TRANSPORT/CLOSEOUT.md).

```lcl-capability
{
  "schema": 1,
  "id": "K-D336-TAIL-DEFECT-TRANSPORT",
  "investigations": [
    "D336"
  ],
  "kind": "conditional-consumer",
  "status": "accepted",
  "title": "Universal original-alphabet tail initializer and exact spectrum transport",
  "aliases": [
    "tail defect",
    "cumulative discrepancy",
    "spectrum flux",
    "monotone repair plateau"
  ],
  "mechanism": "Independently sweep the actual caterpillar core, rank-compress the exact-spectrum potentials and use exact threshold updates for vertex-label transpositions.",
  "input": "Any actual finite lobster, with independently derived core and actual named positive pendant quotas.",
  "topology": "All actual finite lobsters for initialization. All actual double stars for the proved constructive repair and exact local initial-exit conditions as stated.",
  "domain": "Director-accepted symbolic scope. A compact seed with missing tail length at most the core edge count and exact signed numerical transport.",
  "ports": "Actual named vertices, actual unordered pairs and incident edges, with both edge and label inventories retained.",
  "resources": "Full original label bijection, cumulative finite edge discrepancy, tail count and exact signed flux.",
  "output": "Independent original-alphabet tail seed and conditional plateau termination, with scoped monotone repair. Bounded paths and sink observations remain provisional.",
  "exclusion": "No successor-plateau selector across arbitrary cores, no new ordinary closure, no certified absence from capped lanes.",
  "dependencies": [
    "K-D293-COMPACT-EXACT-SPECTRUM"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D336_TAIL_DEFECT_TRANSPORT/PROOFS.md",
    "evidence/validation/D336_TAIL_DEFECT_TRANSPORT/SOURCE_COMPARISON.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D336 independent tail-defect initialization and exact discrepancy flux",
    "evidence/validation/D336_TAIL_DEFECT_TRANSPORT/INDEPENDENT_REVIEW.md",
    "evidence/validation/D336_TAIL_DEFECT_TRANSPORT/CLOSEOUT.md",
    "evidence/validation/D337_CORE_FIBER_REPAIR/D336_ACCEPTANCE.md"
  ],
  "navigation": [
    "evidence/validation/D336_TAIL_DEFECT_TRANSPORT/DECISION.md",
    "handoffs/CODEX-20261203-d336-tail-defect-transport.md"
  ],
  "supersedes": []
}
```

## D337 core-fiber optimization and independent first macro descent

**Director-accepted at exact symbolic scope.** [Acceptance](../evidence/validation/D338_DUAL_PRICED_RENEWAL/D337_ACCEPTANCE.md). Exact named fiber minimization, scalar, threshold and parity bounds, and literal macro realization. Exact canonical block promotion supplies one independently selected strict M step on every nonstar lobster in a suitable orientation. Eight direct M witnesses attained zero in two macros and all eight H slots inherit with zero extra H traversal. Universal successor selection remains open. [Proofs](../evidence/validation/D337_CORE_FIBER_REPAIR/PROOFS.md) · [Provisional outcomes](../evidence/validation/D337_CORE_FIBER_REPAIR/OUTCOME.md).

```lcl-capability
{
  "schema": 1,
  "id": "K-D337-CORE-FIBER-REPAIR",
  "investigations": [
    "D337"
  ],
  "kind": "conditional-consumer",
  "status": "accepted",
  "title": "Exact core-fiber minimization and universal first macro descent",
  "aliases": [
    "core fiber",
    "M psi monotone",
    "H core sublevel",
    "block promotion"
  ],
  "mechanism": "Minimize cumulative discrepancy over entire actual leaf fibers. Promote an extremal core coordinate by a quota block, or use the signed zero-quota formula.",
  "input": "Any actual finite lobster and literal named core coordinates, with independently supplied D336 canonical placement for the first-step theorem.",
  "topology": "General actual lobster core for fiber representation and an independently selectable first step. No bank or sign subclass required.",
  "domain": "Director-accepted at exact symbolic scope. All eight observed M paths and their H inheritances remain provisional.",
  "ports": "Actual core vertices, actual host-owned pendant fibers, unchanged literal reversals and transposition-realizable endpoints.",
  "resources": "Free label alphabet, complete quota ownership, actual weight histogram, parity and exact sublevel ceiling.",
  "output": "Exact fiber minima in the declared solved cases and a strict first step from an independent canonical orientation, with retained finite witnesses for the registered discovery roster.",
  "exclusion": "No universal successor selector, independent H search, ordinary coverage expansion or certified absence.",
  "dependencies": [
    "K-D336-TAIL-DEFECT-TRANSPORT"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D337_CORE_FIBER_REPAIR/PROOFS.md",
    "evidence/validation/D337_CORE_FIBER_REPAIR/SOURCE_COMPARISON.md"
  ],
  "disposition": [
    "evidence/validation/D338_DUAL_PRICED_RENEWAL/D337_ACCEPTANCE.md",
    "research/FINDINGS.md::## D337 core-fiber optimization and independent first macro descent",
    "evidence/validation/D337_CORE_FIBER_REPAIR/INDEPENDENT_REVIEW.md",
    "evidence/validation/D337_CORE_FIBER_REPAIR/CLOSEOUT.md"
  ],
  "navigation": [
    "evidence/validation/D337_CORE_FIBER_REPAIR/DECISION.md",
    "handoffs/CODEX-20261203-d337-core-fiber-repair.md"
  ],
  "supersedes": []
}
```

## D338 signed prices and scoped renewal limits

**Director-accepted at exact symbolic scope.** [Acceptance](../evidence/validation/D339_DISCRETE_SPECTRAL_AUGMENTATION/D338_ACCEPTANCE.md). Exact signed-price optimization reaches the convexified discrepancy bound. A named P8 shows the even literal gap, a common orthant gives an exact sufficient domain, and path coronas require linearly many replacements from the canonical start. One admitted tranche yields two checked zero directions, three menu misses and three tested strict-neighborhood stalls, all PROVISIONAL. [Proofs](../evidence/validation/D338_DUAL_PRICED_RENEWAL/PROOFS.md) · [Results](../evidence/validation/D338_DUAL_PRICED_RENEWAL/OUTCOME.md).

```lcl-capability
{
  "schema": 1,
  "id": "K-D338-DUAL-PRICED-FIBER",
  "investigations": [
    "D338"
  ],
  "kind": "conditional-consumer",
  "status": "accepted",
  "title": "Signed threshold prices and literal renewal diagnostics",
  "aliases": [
    "signed price lower bound",
    "core fiber prices",
    "convex discrepancy",
    "canonical corona length"
  ],
  "mechanism": "Optimize an exact linear quota assignment, combine price lower bounds and common parity, and independently compare literal fibers.",
  "input": "Actual named original and an injected core placement with its exact free label and host inventories.",
  "topology": "Arbitrary actual nonleaf core for threshold price and signed gap; path corona for the scoped necessary canonical replacement length.",
  "domain": "Director-accepted exact symbolic scope; eight provisional numerical dispositions.",
  "ports": "Named core and real pendant ownership, legitimate single core macro, literal original and reversal.",
  "resources": "Complete free label inventory, exact quota counts, cumulative weight discrepancies, signed price vectors and literal energy.",
  "output": "Convex lower certificate, sufficient common-orthant exact optimum, scoped literal gap and witness-selection diagnostics.",
  "exclusion": "No universally tight price certificate, guaranteed renewable selection, new ordinary coverage, independent H or certification.",
  "dependencies": [
    "K-D337-CORE-FIBER-REPAIR",
    "K-D336-TAIL-DEFECT-TRANSPORT"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D338_DUAL_PRICED_RENEWAL/PROOFS.md",
    "evidence/validation/D338_DUAL_PRICED_RENEWAL/OUTCOME.md"
  ],
  "disposition": [
    "evidence/validation/D339_DISCRETE_SPECTRAL_AUGMENTATION/D338_ACCEPTANCE.md",
    "research/FINDINGS.md::## D338 signed prices and scoped renewal limits",
    "evidence/validation/D338_DUAL_PRICED_RENEWAL/INDEPENDENT_REVIEW.md",
    "evidence/validation/D338_DUAL_PRICED_RENEWAL/CLOSEOUT.md"
  ],
  "navigation": [
    "evidence/validation/D338_DUAL_PRICED_RENEWAL/DECISION.md",
    "handoffs/CODEX-20261203-d338-dual-priced-renewal.md"
  ],
  "supersedes": []
}
```

## D339 exact partial-spectrum augmentation

**Director-accepted at exact symbolic scope.** [Acceptance](../evidence/validation/D340_PAIRED_REFLECTION_SWITCHING/D339_ACCEPTANCE.md). Exact support deficiency, canonical unit-quota and reserve suppliers, distinct Φ and κ minimizers, and named partial transport and compound exchanges. One admitted tranche recorded six zero endpoints, two no-selected-exit dispositions, and one positive one-round terminal, all PROVISIONAL. [Proofs](../evidence/validation/D339_DISCRETE_SPECTRAL_AUGMENTATION/PROOFS.md) · [Outcomes](../evidence/validation/D339_DISCRETE_SPECTRAL_AUGMENTATION/OUTCOME.md).

```lcl-capability
{
  "schema": 1,
  "id": "K-D339-DISCRETE-SPECTRAL-AUGMENTATION",
  "investigations": [
    "D339"
  ],
  "kind": "conditional-consumer",
  "status": "accepted",
  "title": "Exact variable deficiency and colored partial-spectrum transport",
  "aliases": [
    "minimum support deficiency",
    "partial matching transport",
    "canonical deficiency one",
    "colored augmentation"
  ],
  "mechanism": "Select one realized pendant row per noncore weight, preserve actually compatible triples through core changes, and flip jointly admissible colored components.",
  "input": "Actual named original, injected actual core and quota inventories. Scoped canonical suppliers use an independently graceful ordinary core.",
  "topology": "General actual lobster cores for representation and transport, unit-quota cores and stated heterogeneous reservoir for constructive canonical supply.",
  "domain": "Director-accepted exact symbolic scope. Nine provisional Discovery outcomes.",
  "ports": "Named core macro, unchanged physical hosts, free labels, missing differences and literal original/reversal.",
  "resources": "Exact actual core weight support, quota-admissible colored partial rows, disjoint component endpoints and signed color loads.",
  "output": "Exact minimum support deficiency, conditional literal reconstruction and scoped independent canonical partial matchings.",
  "exclusion": "No complete universal renewal, closed plateau conclusion, ordinary coverage expansion or numerical promotion.",
  "dependencies": [
    "K-D337-CORE-FIBER-REPAIR",
    "K-D336-TAIL-DEFECT-TRANSPORT"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D339_DISCRETE_SPECTRAL_AUGMENTATION/PROOFS.md",
    "evidence/validation/D339_DISCRETE_SPECTRAL_AUGMENTATION/OUTCOME.md"
  ],
  "disposition": [
    "evidence/validation/D340_PAIRED_REFLECTION_SWITCHING/D339_ACCEPTANCE.md",
    "research/FINDINGS.md::## D339 exact partial-spectrum augmentation",
    "evidence/validation/D339_DISCRETE_SPECTRAL_AUGMENTATION/INDEPENDENT_REVIEW.md",
    "evidence/validation/D339_DISCRETE_SPECTRAL_AUGMENTATION/CLOSEOUT.md"
  ],
  "navigation": [
    "evidence/validation/D339_DISCRETE_SPECTRAL_AUGMENTATION/DECISION.md",
    "handoffs/CODEX-20261203-d339-discrete-spectral-augmentation.md"
  ],
  "supersedes": []
}
```

## D340 paired reflection and exact cut-space completion

**Director-accepted at exact symbolic scope.** [Acceptance](../evidence/validation/D341_LINEAR_MIGRATION_CODES/D340_ACCEPTANCE.md). Exact fixed-axis support and zero characterization through physical path equations on unicyclic orientation spaces. Scoped independent double-star and two-axis D339 reservoir completion, with infinite single-axis obstruction including unbounded core order. Discovery UNVISITED / NOT RELEASED under the explicit symbolic exit. [Proofs](../evidence/validation/D340_PAIRED_REFLECTION_SWITCHING/PROOFS.md) · [Closeout](../evidence/validation/D340_PAIRED_REFLECTION_SWITCHING/CLOSEOUT.md).

```lcl-capability
{
  "schema": 1,
  "id": "K-D340-PAIRED-REFLECTION-CUT-SPACE",
  "investigations": [
    "D340"
  ],
  "kind": "conditional-consumer",
  "status": "accepted",
  "title": "Exact paired-reflection spectral completion at a supplied axis",
  "aliases": [
    "axis option multigraph",
    "reflection cut-space",
    "unicyclic spectrum",
    "deficiency-one paired reflection"
  ],
  "mechanism": "Orient exact option edges with distinct head weights, intersect each unicyclic component's affine cycle choices with genuine tree path parity constraints, and reconstruct swapped label pairs.",
  "input": "Actual finite named tree, supplied original-alphabet bijection and an integer axis. Constructive scope adds stated independent initial geometries.",
  "topology": "Any actual tree for the fixed-axis consumer; named double stars and actual D339 reservoir family for independently selected sequences.",
  "domain": "Director-accepted exact symbolic scope. Discovery unvisited and not released.",
  "ports": "Unchanged actual original incidences and disjoint physical complementary label pairs.",
  "resources": "Exact edge-option multigraph, loop restrictions, actual switch bits, path matrix and affine cycle basis.",
  "output": "Polynomial fixed-axis zero decisions, scoped double-star and two-axis suppliers, and exact infinite one-axis obstructions.",
  "exclusion": "No universal independently compatible orbit renewal, new ordinary coverage or numerical result.",
  "dependencies": [
    "K-D339-DISCRETE-SPECTRAL-AUGMENTATION",
    "K-D336-TAIL-DEFECT-TRANSPORT"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D340_PAIRED_REFLECTION_SWITCHING/PROOFS.md",
    "evidence/validation/D340_PAIRED_REFLECTION_SWITCHING/SYMBOLIC_CONTROLS.md"
  ],
  "disposition": [
    "evidence/validation/D341_LINEAR_MIGRATION_CODES/D340_ACCEPTANCE.md",
    "research/FINDINGS.md::## D340 paired reflection and exact cut-space completion",
    "evidence/validation/D340_PAIRED_REFLECTION_SWITCHING/MATH_REVIEW.md",
    "evidence/validation/D340_PAIRED_REFLECTION_SWITCHING/CLOSEOUT.md"
  ],
  "navigation": [
    "evidence/validation/D340_PAIRED_REFLECTION_SWITCHING/DECISION.md",
    "handoffs/CODEX-20261203-d340-paired-reflection-switching.md"
  ],
  "supersedes": []
}
```

## D341 linear terminal migration codes

**Director-accepted at exact symbolic scope.** [Acceptance](../evidence/validation/D342_PHASE_RELEASED_QUOTIENT/D341_ACCEPTANCE.md). Exact binary mask equation and quota support, independent compatible donor-band selectors, a scoped fixed-source obstruction and arbitrary-axis component criteria. One 26-frame discriminator with all numerical outcomes PROVISIONAL. Universal terminal-core restoration remains open. [Proofs](../evidence/validation/D341_LINEAR_MIGRATION_CODES/PROOFS.md) · [Results](../evidence/validation/D341_LINEAR_MIGRATION_CODES/OUTCOME.md).

```lcl-capability
{
  "schema": 1,
  "id": "K-D341-LINEAR-MIGRATION-CODES",
  "investigations": [
    "D341"
  ],
  "kind": "conditional-consumer",
  "status": "accepted",
  "title": "Exact host-sum migration code and independent scoped terminal restoration",
  "aliases": [
    "host-sum migration",
    "left-nullspace mask",
    "quota class interval",
    "terminal-core restoration"
  ],
  "mechanism": "Reverse corresponding migrated option edges without changing physical switch bits at a host-sum axis; intersect using physical path equations.",
  "input": "Actual named graceful flattened source, actual donor and recipient, and prescribed eligible pendants.",
  "topology": "Arbitrary actual tree for the conditional code; compatible swept caterpillars and stated outside symmetry for independently supplied selectors.",
  "domain": "Director-accepted exact symbolic scope, with one provisional registered tranche.",
  "ports": "Actual host pair, genuine named migration log and independently checked literal target and reversal.",
  "resources": "Exact option cycles, physical path matrix, left-nullspace syndrome, prescribed quota and genuine sibling automorphism.",
  "output": "Fixed-mask completion and exact quota support, independent compatible donor-band supply, arbitrary-axis relaxed deletion screen.",
  "exclusion": "No universal source selector, polynomial general exact-weight search, ordinary coverage expansion or numerical promotion.",
  "dependencies": [
    "K-D340-PAIRED-REFLECTION-CUT-SPACE",
    "K-D339-DISCRETE-SPECTRAL-AUGMENTATION"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D341_LINEAR_MIGRATION_CODES/PROOFS.md",
    "evidence/validation/D341_LINEAR_MIGRATION_CODES/OUTCOME.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D341 linear terminal migration codes",
    "evidence/validation/D341_LINEAR_MIGRATION_CODES/INDEPENDENT_REVIEW.md",
    "evidence/validation/D341_LINEAR_MIGRATION_CODES/CLOSEOUT.md"
  ],
  "navigation": [
    "evidence/validation/D341_LINEAR_MIGRATION_CODES/DECISION.md",
    "handoffs/CODEX-20261203-d341-linear-migration-codes.md"
  ],
  "supersedes": []
}
```

## D342 phase-released common-rank reconstruction

**Director-accepted at exact symbolic scope.** [Acceptance](../evidence/validation/D343_AUXILIARY_MATCHING_COMPRESSION/D342_ACCEPTANCE.md). An actual half-order lobster quotient exists without phase balance. For supplied ranks the active groups and fundamental-cycle equations give exact reconstruction. Distinct mate weights admit the reduced binary cycle solve, and omission matching covers the relaxed colliding case. Independent one-pair and distributed star-backbone constructions have explicit host and rank conditions. The universal common-rank route remains obstructed. Discovery is UNVISITED / NOT RELEASED. [Proofs](../evidence/validation/D342_PHASE_RELEASED_QUOTIENT/PROOFS.md) · [Review](../evidence/validation/D342_PHASE_RELEASED_QUOTIENT/MATH_REVIEW.md).

```lcl-capability
{
  "schema": 1,
  "id": "K-D342-PHASE-RELEASED-QUOTIENT",
  "investigations": [
    "D342"
  ],
  "kind": "conditional-consumer",
  "status": "accepted",
  "title": "Phase-released common-rank quotient and exact mate-path solve",
  "aliases": [
    "half-order reconstruction",
    "active spectral groups",
    "common-rank orbit",
    "omission matching"
  ],
  "mechanism": "Choose one even edge per group, exhaust missing odd ranks and integrate primary parities subject to the mate paths.",
  "input": "Actual saturating genuine matching, named surplus pairs and representatives, graceful quotient ranks and the actual odd singleton pin when applicable.",
  "topology": "Structural quotient for every actual lobster; exact lift at supplied ranks and independent star-backbone subdomains.",
  "domain": "Director-accepted exact symbolic scope, Discovery unvisited.",
  "ports": "Actual matched endpoints, connector endpoints, representative/mate hosts and fixed singleton anchor.",
  "resources": "One even owner per active group, exact missing odd ranks, actual physical parity bits and both original inventories.",
  "output": "Named fixed-frame completion or scoped obstruction, with independent distributed supply under explicit hypotheses.",
  "exclusion": "Universal common-rank route fails on the all-choice hub residue; general compatible rank and odd-pin selection remain open.",
  "dependencies": [
    "K-D340-PAIRED-REFLECTION-CUT-SPACE"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D342_PHASE_RELEASED_QUOTIENT/PROOFS.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D342 phase-released common-rank reconstruction",
    "evidence/validation/D342_PHASE_RELEASED_QUOTIENT/MATH_REVIEW.md",
    "evidence/validation/D342_PHASE_RELEASED_QUOTIENT/CLOSEOUT.md"
  ],
  "navigation": [
    "evidence/validation/D342_PHASE_RELEASED_QUOTIENT/DECISION.md",
    "handoffs/CODEX-20261204-d342-phase-released-quotient.md"
  ],
  "supersedes": []
}
```

## D343 exact auxiliary matching compression

**Director-accepted at exact symbolic scope.** [Acceptance](../evidence/validation/D344_NESTED_CORE_GAP_ALLOCATION/D343_ACCEPTANCE.md). D343 proves a strictly smaller named quotient, the exact auxiliary lift and deletion criterion, automatic genuine rank preservation, a displacement bound and scoped independent star selectors. An infinite three-deletion family has a successful adjacent rank exchange at its supplied frame. The all-choice hub obstruction meets the symbolic exit. Discovery is UNVISITED / NOT RELEASED. [Proofs](../evidence/validation/D343_AUXILIARY_MATCHING_COMPRESSION/PROOFS.md) · [Review](../evidence/validation/D343_AUXILIARY_MATCHING_COMPRESSION/MATH_REVIEW.md).

```lcl-capability
{
  "schema": 1,
  "id": "K-D343-AUXILIARY-MATCHING-COMPRESSION",
  "investigations": [
    "D343"
  ],
  "kind": "conditional-consumer",
  "status": "accepted",
  "title": "Auxiliary perfect-matching lift with exact rank compression",
  "aliases": [
    "auxiliary mate",
    "nested matching intervals",
    "difference rank reassignment",
    "folded deletion profiles"
  ],
  "mechanism": "Give each unmatched leaf an auxiliary mate, lift smaller ranks, delete temporary names and compare compressed difference multisets.",
  "input": "Actual named nonleaf-saturating matching and graceful ranks of the strictly smaller quotient.",
  "topology": "Universal named lobster quotient, fixed-frame lift and separately proved hub supplier and obstruction domains.",
  "domain": "Director-accepted exact symbolic scope. Discovery not released.",
  "ports": "Named actual matching endpoints, each original unmatched leaf and its own auxiliary mate, and original connector endpoints.",
  "resources": "Complete auxiliary lift, exact deletion label/weight sets, nested genuine intervals and actual nonmatching cut profiles.",
  "output": "Exact original-spectrum consumer with displacement bound and scoped independently supplied rank selectors.",
  "exclusion": "An infinite hub class fails all choices. No universal compatible selection, ordinary expansion or numerical result.",
  "dependencies": [
    "K-D342-PHASE-RELEASED-QUOTIENT"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D343_AUXILIARY_MATCHING_COMPRESSION/PROOFS.md",
    "evidence/validation/D343_AUXILIARY_MATCHING_COMPRESSION/OBSTRUCTION.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D343 exact auxiliary matching compression",
    "evidence/validation/D343_AUXILIARY_MATCHING_COMPRESSION/MATH_REVIEW.md",
    "evidence/validation/D343_AUXILIARY_MATCHING_COMPRESSION/CLOSEOUT.md"
  ],
  "navigation": [
    "evidence/validation/D343_AUXILIARY_MATCHING_COMPRESSION/DECISION.md",
    "handoffs/CODEX-20261204-d343-auxiliary-matching-compression.md"
  ],
  "supersedes": []
}
```

## D344 nested-core gap geometry and interval allocation

Director-accepted at exact symbolic scope. [Acceptance](../evidence/validation/D345_SIGNED_DISPLACEMENT_CYCLES/D344_ACCEPTANCE.md). Exact nested rank geometry gives actual core differences and a forced exterior host. The zero-offset anchor forest gives exact quota peeling with independent path-core Z and scoped heterogeneous star-core B supply. All six bounded comparisons have provisional B certificates. The ordinary supplier union is unchanged. [Proofs](../evidence/validation/D344_NESTED_CORE_GAP_ALLOCATION/PROOFS.md) · [Results](../evidence/validation/D344_NESTED_CORE_GAP_ALLOCATION/RESULTS.md).

```lcl-capability
{
  "schema": 1,
  "id": "K-D344-NESTED-CORE-GAP-ALLOCATION",
  "investigations": [
    "D344"
  ],
  "kind": "conditional-consumer",
  "status": "accepted",
  "title": "Nested actual core ranks and zero-offset allocation forest",
  "aliases": [
    "nested core gap",
    "zero-offset anchors",
    "interval resource allocation",
    "forest peeling"
  ],
  "mechanism": "Stretch a nested rank sweep on the actual nonleaf core and peel the optional-anchor forest at the exact pendant quotas.",
  "input": "An actual named lobster, a nested core rank order, and increasing original-alphabet core coordinates.",
  "topology": "Actual caterpillar core with hereditary named leaf hosts, with elementary boundaries treated directly.",
  "domain": "Exact fixed geometries, independent path-core Z and scoped heterogeneous star-core B. Director-accepted exact symbolic scope with all six numerical outcomes provisional.",
  "ports": "Actual pendant hosts, ordered internal gap anchors, and the opposite extreme exterior host.",
  "resources": "Unused label intervals and missing difference bands, with reflected pairs, midpoints, and exact quota receipts.",
  "output": "Exact nested gap and forest results, literal constructive cases and an unrestricted fixed-geometry allocation formulation.",
  "exclusion": "Z excludes stated positive-outer star cores. Universal independent compatible geometry, new ordinary coverage and general renewal remain open.",
  "dependencies": [],
  "compatibility": [],
  "primary": [
    "evidence/validation/D344_NESTED_CORE_GAP_ALLOCATION/PROOFS.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D344 nested-core gap geometry and interval allocation",
    "evidence/validation/D345_SIGNED_DISPLACEMENT_CYCLES/D344_ACCEPTANCE.md",
    "evidence/validation/D344_NESTED_CORE_GAP_ALLOCATION/MATH_REVIEW.md",
    "evidence/validation/D344_NESTED_CORE_GAP_ALLOCATION/CLOSEOUT.md"
  ],
  "navigation": [
    "evidence/validation/D344_NESTED_CORE_GAP_ALLOCATION/DECISION.md",
    "handoffs/CODEX-20261204-d344-nested-core-gap-allocation.md"
  ],
  "supersedes": []
}
```

## D345 signed displacement cycles and adaptive quota supply

Director-accepted at exact symbolic scope. [Acceptance](../evidence/validation/D346_MARKED_CORE_LENGTH_COVERAGE/D345_ACCEPTANCE.md). Canonical exact quotas reduce to colored cycles, with affine words, exact unequal-shift capacity and an integral geometry choice for each prescribed same-band translation menu. Independent constructions and fixed-frame K/B separations retain their stated scopes. All six controlled outcomes are PROVISIONAL. [Proofs](../evidence/validation/D345_SIGNED_DISPLACEMENT_CYCLES/PROOFS.md) · [Results](../evidence/validation/D345_SIGNED_DISPLACEMENT_CYCLES/RESULTS.md).

```lcl-capability
{
  "schema": 1,
  "id": "K-D345-SIGNED-DISPLACEMENT-CYCLES",
  "investigations": [
    "D345"
  ],
  "kind": "conditional-consumer",
  "status": "accepted",
  "title": "Exact signed cycle packets and joint gap geometry",
  "aliases": [
    "unequal shifts",
    "primitive two-step rotation",
    "colored resource permutation",
    "difference constraints",
    "signed minimum packets"
  ],
  "mechanism": "Identify unused labels and differences by guaranteed-anchor loops, place colored signed cycles, and solve joint gap constraints for a fixed pure-translation menu.",
  "input": "Actual named lobster, nested core rank order, proposed packet colors and literal shifts with stated reserves.",
  "topology": "Arbitrary actual nested core for fixed-menu geometry, with independently supplied path and star domains.",
  "domain": "Director-accepted symbolic scope. All six numerical comparisons retain provisional status.",
  "ports": "Actual pendant hosts, guaranteed band anchors, forced exterior host, named shifts and reflected returns.",
  "resources": "Exact unused label/difference permutations, integer-affine cycle coordinates and physical quota debits and receipts.",
  "output": "Exact signed word and unequal-shift allocation, scoped independent suppliers, and integral fixed-menu geometry.",
  "exclusion": "B and K are incomparable at fixed frames. A universally compatible menu or wider ordinary coverage remains open.",
  "dependencies": [
    "K-D344-NESTED-CORE-GAP-ALLOCATION"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D345_SIGNED_DISPLACEMENT_CYCLES/PROOFS.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D345 signed displacement cycles and adaptive quota supply",
    "evidence/validation/D346_MARKED_CORE_LENGTH_COVERAGE/D345_ACCEPTANCE.md",
    "evidence/validation/D345_SIGNED_DISPLACEMENT_CYCLES/MATH_REVIEW.md",
    "evidence/validation/D345_SIGNED_DISPLACEMENT_CYCLES/CLOSEOUT.md"
  ],
  "navigation": [
    "evidence/validation/D345_SIGNED_DISPLACEMENT_CYCLES/DECISION.md",
    "handoffs/CODEX-20261204-d345-signed-displacement-cycles.md"
  ],
  "supersedes": []
}
```

## D346 marked-core structural compression and semilinear lengths

Director-accepted at exact symbolic scope. [Acceptance](../evidence/validation/D347_SIGNED_DOUBLING_ELIMINATION/D346_ACCEPTANCE.md). Exact named marked structure, sweeps and spectrum tokens give effective Presburger B/N length sets and complements at fixed Q, a decision procedure and computable restricted obstruction bounds. The complete six-skeleton classification has independent unbounded subdomains and an exact limited S1 obstruction. No numerical stage was released. [Proofs](../evidence/validation/D346_MARKED_CORE_LENGTH_COVERAGE/PROOFS.md) · [Small quotas](../evidence/validation/D346_MARKED_CORE_LENGTH_COVERAGE/SMALL_QUOTAS.md).

```lcl-capability
{
  "schema": 1,
  "id": "K-D346-MARKED-CORE-LENGTH-COVERAGE",
  "investigations": [
    "D346"
  ],
  "kind": "exact-extractor",
  "status": "accepted",
  "title": "Effective nested length sets at fixed pendant count",
  "aliases": [
    "marked core",
    "semilinear lengths",
    "pendant tokens",
    "Presburger length sets",
    "structural corridor"
  ],
  "mechanism": "Suppress unmarked degree-two corridors, retain finitely many symbolic sweep events, and express all missing label and weight slots as bounded pendant tokens.",
  "input": "Actual named lobster, or marked tree with exact marked quotas and positive corridor-length variables.",
  "topology": "All structurally admitted lobster cores at any fixed total original pendant count.",
  "domain": "Director-accepted exact B/N representation and effective restricted decision procedure. Discovery unreleased.",
  "ports": "Actual marked hosts, inward core-leaf neighbors, rank endpoints and physical zero-quota corridor names.",
  "resources": "Core rank gaps, old difference order, exact internal hole labels, missing differences and forced exterior receipts.",
  "output": "Effective semilinear length sets and complements, fixed-count decision and obstruction-size bound, and complete named reconstruction.",
  "exclusion": "Nested geometry is a restriction. No full admitted-domain Q≤4 coverage, arbitrary Q supply, ordinary negative or ordinary expansion is asserted.",
  "dependencies": [
    "K-D344-NESTED-CORE-GAP-ALLOCATION"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D346_MARKED_CORE_LENGTH_COVERAGE/PROOFS.md",
    "evidence/validation/D346_MARKED_CORE_LENGTH_COVERAGE/SMALL_QUOTAS.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D346 marked-core structural compression and semilinear lengths",
    "evidence/validation/D347_SIGNED_DOUBLING_ELIMINATION/D346_ACCEPTANCE.md",
    "evidence/validation/D346_MARKED_CORE_LENGTH_COVERAGE/MATH_REVIEW.md",
    "evidence/validation/D346_MARKED_CORE_LENGTH_COVERAGE/CLOSEOUT.md"
  ],
  "navigation": [
    "evidence/validation/D346_MARKED_CORE_LENGTH_COVERAGE/DECISION.md",
    "handoffs/CODEX-20261204-d346-marked-core-length-coverage.md"
  ],
  "supersedes": []
}
```

## D347 signed-doubling elimination and exact S1 separation

Director-accepted at exact symbolic scope. [Separate acceptance](../evidence/validation/D348_CHRONOLOGICAL_GAP_COMPRESSION/D347_ACCEPTANCE.md). At fixed Q every complete D346 allocation branch has unique signed-doubling cycle positions where its exact congruences and linear guards hold. This gives explicit common periods on each integral affine ray, exact named reconstruction, parameter-only arithmetic branch counts and a computable integral obstruction bound. On S1 with both long lengths positive multiples of 30 and short length one, independent zero-exterior N always works and adaptive B holds exactly at ratio two. The S2–S4 transfers have the exact stated scopes. Complete admitted-domain selection, arbitrary-Q supply and ordinary coverage expansion remain open. Discovery remains UNVISITED / NOT RELEASED. [Proof](../evidence/validation/D347_SIGNED_DOUBLING_ELIMINATION/PROOFS.md) · [Application](../evidence/validation/D347_SIGNED_DOUBLING_ELIMINATION/APPLICATION.md) · [Review](../evidence/validation/D347_SIGNED_DOUBLING_ELIMINATION/MATH_REVIEW.md).

```lcl-capability
{
  "schema": 1,
  "id": "K-D347-SIGNED-DOUBLING-ELIMINATION",
  "investigations": ["D347"],
  "title": "D347 signed-doubling elimination and exact S1 separation",
  "kind": "exact-extractor",
  "status": "accepted",
  "aliases": ["signed doubling", "congruence cells", "S1 ratio two", "fixed pendant count"],
  "mechanism": "Solve signed-doubling cycles for internal gaps on complete fixed-Q sweep/token branches and retain exact congruence and linear guard cells.",
  "input": "Actual marked skeleton with fixed named quotas and integral length parameters.",
  "topology": "All admitted lobster cores at fixed pendant count, with separate S1 and transported small-quota supply domains.",
  "domain": "Director-accepted exact symbolic scope. Discovery unreleased.",
  "ports": "Actual named hosts, physical sweep events, gap positions and missing-weight tokens.",
  "resources": "Signed-doubling coefficients, exact cycle denominators, congruence classes and actual label/difference inventories.",
  "output": "Exact fixed-Q B/N decision and named reconstruction, ray periods, integer obstruction bounds and an all-placement S1 separation.",
  "exclusion": "General length-domain and arbitrary-Q coverage remain open. Restricted B absence is not ordinary nongracefulness.",
  "dependencies": [
    "K-D346-MARKED-CORE-LENGTH-COVERAGE"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D347_SIGNED_DOUBLING_ELIMINATION/PROOFS.md",
    "evidence/validation/D347_SIGNED_DOUBLING_ELIMINATION/APPLICATION.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D347 signed-doubling elimination and exact S1 separation",
    "evidence/validation/D348_CHRONOLOGICAL_GAP_COMPRESSION/D347_ACCEPTANCE.md",
    "evidence/validation/D347_SIGNED_DOUBLING_ELIMINATION/MATH_REVIEW.md",
    "evidence/validation/D347_SIGNED_DOUBLING_ELIMINATION/CLOSEOUT.md"
  ],
  "navigation": [
    "evidence/validation/D347_SIGNED_DOUBLING_ELIMINATION/DECISION.md",
    "handoffs/CODEX-20261204-d347-signed-doubling-elimination.md"
  ],
  "supersedes": []
}
```

## D348 chronological gap elimination and repeatable two-port supply

Director-accepted at exact symbolic scope. [Separate acceptance](../evidence/validation/D349_MULTIPORT_BOUNDARY_DECOMPOSITION/D348_ACCEPTANCE.md). Physical removal chronology determines gap and difference token order, host comparisons and all signs. One variable per distinct physical gap yields functional-graph elimination with every unused row checked, and an exact 2^{O(Q log(Q+1))} branch bound. An independent two-port exchange on corridors of length at least seven congruent to one modulo six preserves any compatible internal suffix and composes at arbitrary module count, with equal local widths independently variable across modules. All six issued fallback rays have exact symbolic N supply. Complete whole-domain selection and arbitrary Q coverage remain open. Discovery is UNVISITED / NOT RELEASED. [Proofs](../evidence/validation/D348_CHRONOLOGICAL_GAP_COMPRESSION/PROOFS.md) · [Coverage](../evidence/validation/D348_CHRONOLOGICAL_GAP_COMPRESSION/COVERAGE.md) · [Review](../evidence/validation/D348_CHRONOLOGICAL_GAP_COMPRESSION/MATH_REVIEW.md).

```lcl-capability
{
  "schema": 1,
  "id": "K-D348-CHRONOLOGICAL-GAP-COMPRESSION",
  "investigations": [
    "D348"
  ],
  "kind": "exact-extractor",
  "status": "accepted",
  "title": "Chronological nested gap selection and renewable paired receipts",
  "aliases": [
    "distinct gap elimination",
    "removal chronology",
    "paired cross-band module",
    "fallback ray coverage"
  ],
  "mechanism": "Derive all token comparisons from the physical sweep, solve one equation per distinct gap, and compose an independently chosen two-band exchange on eligible corridors.",
  "input": "Actual fixed-quota marked skeleton for exact selection. For repeatable supply, a named eligible bare corridor, equal positive port quotas and compatible downstream internal packing.",
  "topology": "All admitted fixed-Q cores for selection, with unbounded chains of eligible caterpillar-core modules for constructive supply.",
  "domain": "Director-accepted exact symbolic scope. Six rays supplied by direct proof. Discovery unreleased.",
  "ports": "Actual marked departures, isolated off-path leaf events, final survivor, designated paired core leaf hosts and retained suffix.",
  "resources": "Chronological gap widths, integer-affine ranks at fixed parity, distinct-gap denominators, exchanged source/difference bands and suffix inventories.",
  "output": "Exact fixed-Q nested feasibility and named inverse, plus an independent repeatable equal-width exchange on eligible corridors and six complete symbolic ray coverages.",
  "exclusion": "No full admitted-domain or arbitrary-Q existence, general unequal pair quotas, or strict expansion of the accepted ordinary supplier union is established.",
  "dependencies": [
    "K-D347-SIGNED-DOUBLING-ELIMINATION"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D348_CHRONOLOGICAL_GAP_COMPRESSION/PROOFS.md",
    "evidence/validation/D348_CHRONOLOGICAL_GAP_COMPRESSION/COVERAGE.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D348 chronological gap elimination and repeatable two-port supply",
    "evidence/validation/D349_MULTIPORT_BOUNDARY_DECOMPOSITION/D348_ACCEPTANCE.md",
    "evidence/validation/D348_CHRONOLOGICAL_GAP_COMPRESSION/MATH_REVIEW.md",
    "evidence/validation/D348_CHRONOLOGICAL_GAP_COMPRESSION/CLOSEOUT.md"
  ],
  "navigation": [
    "evidence/validation/D348_CHRONOLOGICAL_GAP_COMPRESSION/DECISION.md",
    "handoffs/CODEX-20261204-d348-chronological-gap-compression.md"
  ],
  "supersedes": []
}
```

## D349 heterogeneous multi-port renewal and exact boundary decomposition

Director-accepted at exact symbolic scope. [Separate acceptance](../evidence/validation/D350_GLOBAL_INTEGER_THRESHOLD_COVERAGE/D349_ACCEPTANCE.md). Exact closed-cut triples and named shared-endpoint extraction give the precise crossing-seam bottleneck. The genuine proper-cut threshold K≥M−2 is sharp for M≥5. Known graceful star-core families have unbounded optimal adaptive port width over every N placement. Star coronas require linear individual pending receipts at an early proper cut. Odd corridors independently supply both unbounded port arities at length nine under exact moment balances and equal totals. Even corridors have exact fixed-length all-low-gap quota support by residue matching and reversible period surgery. No strict ordinary coverage expansion. Discovery UNVISITED / NOT RELEASED. [Boundaries](../evidence/validation/D349_MULTIPORT_BOUNDARY_DECOMPOSITION/BOUNDARIES.md) · [Odd ports](../evidence/validation/D349_MULTIPORT_BOUNDARY_DECOMPOSITION/PORTS.md) · [Even selector](../evidence/validation/D349_MULTIPORT_BOUNDARY_DECOMPOSITION/EVEN.md).

```lcl-capability
{
  "schema": 1,
  "id": "K-D349-MULTIPORT-BOUNDARY-DECOMPOSITION",
  "investigations": [
    "D349"
  ],
  "kind": "extension-supplier",
  "status": "accepted",
  "title": "Heterogeneous corridor renewal and exact adaptive seam width",
  "aliases": [
    "closed cut",
    "period surgery",
    "multiple low gaps",
    "length-nine ports",
    "star frontier"
  ],
  "mechanism": "Use exact source/target/host event triples for closed cuts, signed translations for multi-port renewal, and reversible residue matching for even corridors.",
  "input": "Actual named core sweep, exact port quotas and independently packed suffix at a compatible shared vertex.",
  "topology": "Actual lobster cores with the stated odd or even corridors, and separate all-placement star-core obstructions.",
  "domain": "Director-accepted exact symbolic scope. Discovery unreleased.",
  "ports": "Actual designated off-path core leaves, common active endpoint and named retained suffix.",
  "resources": "Both stretched palettes, actual port receipts, event triples, signed shifts and width packets.",
  "output": "Exact closed cuts and bottleneck width, heterogeneous odd-corridor suppliers, all-low-gap fixed-even-length quota support, and unbounded adaptive width/raw carry on the named star families.",
  "exclusion": "No universal N, arbitrary quota/corridor supplier, compressed frontier exclusion, restriction to the exact ordinary residual or strict ordinary supplier expansion is established.",
  "dependencies": [
    "K-D348-CHRONOLOGICAL-GAP-COMPRESSION"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D349_MULTIPORT_BOUNDARY_DECOMPOSITION/BOUNDARIES.md",
    "evidence/validation/D349_MULTIPORT_BOUNDARY_DECOMPOSITION/PORTS.md",
    "evidence/validation/D349_MULTIPORT_BOUNDARY_DECOMPOSITION/EVEN.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D349 heterogeneous multi-port renewal and exact boundary decomposition",
    "evidence/validation/D350_GLOBAL_INTEGER_THRESHOLD_COVERAGE/D349_ACCEPTANCE.md",
    "evidence/validation/D349_MULTIPORT_BOUNDARY_DECOMPOSITION/MATH_REVIEW.md",
    "evidence/validation/D349_MULTIPORT_BOUNDARY_DECOMPOSITION/CLOSEOUT.md"
  ],
  "navigation": [
    "evidence/validation/D349_MULTIPORT_BOUNDARY_DECOMPOSITION/DECISION.md",
    "handoffs/CODEX-20261204-d349-multiport-boundary-decomposition.md"
  ],
  "supersedes": []
}
```

## D350 exact integer-threshold projection and global nested coverage

D350 independently derives exact one-variable projection by integer thresholds and effective congruence periods, including complete witness back-substitution, and binds the 21 admission sectors of the six small-Q nonpath skeletons. Eleven provisional sufficient N regions from the one bounded campaign and affected rerun have independent guard and literal readback. Both visited domains remain unresolved. No global coverage, restricted architectural negative or ordinary supplier expansion follows. [Proofs](../evidence/validation/D350_GLOBAL_INTEGER_THRESHOLD_COVERAGE/PROOFS.md) Â· [Results](../evidence/validation/D350_GLOBAL_INTEGER_THRESHOLD_COVERAGE/OUTCOME.md) Â· [Review](../evidence/validation/D350_GLOBAL_INTEGER_THRESHOLD_COVERAGE/INDEPENDENT_REVIEW.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D350-INTEGER-THRESHOLD-COVERAGE",
  "title": "Exact integer-threshold elimination and nested coverage synthesis",
  "kind": "exact-extractor",
  "status": "accepted",
  "investigations": [
    "D350"
  ],
  "aliases": [
    "integer-threshold elimination",
    "Cooper interval projection",
    "global nested coverage",
    "exact sector projection"
  ],
  "mechanism": "Project nonnegative integer affine inequalities and constant-modulus atoms via exact threshold and residue representatives, and independently bind witnessed chronological regions.",
  "input": "A fixed marked skeleton and actual quotas, an exact admission sector, and immutable ordered sufficient regions.",
  "topology": "Complete fixed-Q structural length universes in principle. D350 Discovery registers the 21 sectors of S1â€“S6.",
  "domain": "Director-accepted exact symbolic projection, witness reconstruction and structural sectors. Discovery regions are provisional.",
  "ports": "Actual hosts and original incidences reconstructed by the exact D348 branch interface.",
  "resources": "Nonnegative normalized lengths, exact affine thresholds, effective gcd/lcm congruences, named label and difference inventories.",
  "output": "Witness-reconstructing arithmetic decisions for complete projections, exact sufficient branch regions and their still unresolved admitted complements.",
  "exclusion": "Eleven provisional regions across S1 and S2. No complete nested domain, N obstruction, arbitrary-Q closure or ordinary supplier expansion. S3â€“S6 unvisited.",
  "dependencies": [
    "K-D348-CHRONOLOGICAL-GAP-COMPRESSION",
    "K-D349-MULTIPORT-BOUNDARY-DECOMPOSITION"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D350_GLOBAL_INTEGER_THRESHOLD_COVERAGE/PROOFS.md",
    "evidence/validation/D350_GLOBAL_INTEGER_THRESHOLD_COVERAGE/FINAL_SUFFICIENT_UNIONS.json"
  ],
  "disposition": [
    "research/FINDINGS.md::## D350 exact integer-threshold projection and global nested coverage",
    "evidence/validation/D350_GLOBAL_INTEGER_THRESHOLD_COVERAGE/INDEPENDENT_REVIEW.md",
    "evidence/validation/D350_GLOBAL_INTEGER_THRESHOLD_COVERAGE/CLOSEOUT.md"
  ],
  "navigation": [
    "evidence/validation/D350_GLOBAL_INTEGER_THRESHOLD_COVERAGE/DECISION.md",
    "handoffs/CODEX-20261204-d350-global-integer-threshold-coverage.md"
  ],
  "supersedes": []
}
```

Director acceptance is separate. All eleven regions remain PROVISIONAL, four capped prefixes remain INCOMPLETE, and S3-S6 remain unvisited. [Acceptance](../evidence/validation/D351_COMPACT_INTEGER_FEASIBILITY/D350_ACCEPTANCE.md)

## D351 compact Boolean-integer feasibility and global compatibility

Independent review verifies the guarded integer equality encoding, signed Euclidean quotient conversion and uniform height-one witness bound. The complete comparative tranche retains 42 provisional uncovered vectors over 25 exact executed representatives and 21 provisional named N witnesses. Exact comparison is relative to the actual initial/final sufficient unions and sector bindings. Universal N and the ordinary residual remain open. [Proofs](../evidence/validation/D351_COMPACT_INTEGER_FEASIBILITY/PROOFS.md) · [Outcomes](../evidence/validation/D351_COMPACT_INTEGER_FEASIBILITY/OUTCOME.md) · [Independent review](../evidence/validation/D351_COMPACT_INTEGER_FEASIBILITY/INDEPENDENT_REVIEW.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D351-BOOLEAN-INTEGER-FEASIBILITY",
  "title": "Guarded integer equality feasibility and compact threshold witnesses",
  "kind": "exact-extractor",
  "status": "accepted",
  "investigations": [
    "D351"
  ],
  "aliases": [
    "Boolean affine congruence",
    "integral kernel witness bound",
    "exact streamed feasibility",
    "compact uncovered sector witnesses"
  ],
  "mechanism": "Convert Boolean atom truth to exact nonnegative integer equality blocks and bound height-one integral witnesses. Stream exact guarded threshold representatives with last-axis CRT.",
  "input": "Arbitrary finite Boolean affine and fixed-modulus integer formulas, or the exact D350 paired sector predicates.",
  "topology": "Finite structural length universes at fixed pendant complexity; D351 registers S1-S6.",
  "domain": "Director-accepted symbolic encoding and bound. The completed Discovery outcomes remain provisional.",
  "ports": "Literal named D348 paths, ordered marks and host shifts.",
  "resources": "Nonnegative length coordinates, signed quotient pairs, slacks, exact divisibility and both original inventories.",
  "output": "Exact integer feasibility representation and constructive bound, plus 42 provisional mapped vectors and 21 named N witnesses.",
  "exclusion": "No whole-domain N supply, all-placement N obstruction, ordinary coverage expansion or computational promotion.",
  "dependencies": [
    "K-D350-INTEGER-THRESHOLD-COVERAGE",
    "K-D348-CHRONOLOGICAL-GAP-COMPRESSION"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D351_COMPACT_INTEGER_FEASIBILITY/PROOFS.md",
    "evidence/validation/D351_COMPACT_INTEGER_FEASIBILITY/feas351.py"
  ],
  "disposition": [
    "research/FINDINGS.md::## D351 compact Boolean-integer feasibility and global compatibility",
    "evidence/validation/D351_COMPACT_INTEGER_FEASIBILITY/INDEPENDENT_REVIEW.md",
    "evidence/validation/D351_COMPACT_INTEGER_FEASIBILITY/CLOSEOUT.md"
  ],
  "navigation": [
    "evidence/validation/D351_COMPACT_INTEGER_FEASIBILITY/DECISION.md",
    "handoffs/CODEX-20261204-d351-compact-integer-feasibility.md"
  ],
  "supersedes": []
}
```

Director acceptance is separate. All numerical outcomes retain PROVISIONAL status. [Acceptance](../evidence/validation/D352_PARENT_SQUARE_RANK_LIFT/D351_ACCEPTANCE.md)

## D352 parent-square reduction and adaptive rank reconstruction

A rooted parent-square map independently supplies a named same-order caterpillar with an exact signed inverse and complete rank shuffle. Separate mathematical challenge proves that every actual lobster of diameter at least ten fails the whole two-lane menu, including independently graceful originals. One-lane lifting and the ordinary complement remain open. The exact roster is UNVISITED / NOT RELEASED. A roster-isomorphic P4 preparation traversal is quarantined. [Proofs](../evidence/validation/D352_PARENT_SQUARE_RANK_LIFT/PROOFS.md) · [Obstruction](../evidence/validation/D352_PARENT_SQUARE_RANK_LIFT/EXTREMES.md) · [Reviewed closeout](../evidence/validation/D352_PARENT_SQUARE_RANK_LIFT/CLOSEOUT.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D352-PARENT-SQUARE-RANK-LIFT",
  "title": "Named parent-square reduction and two-lane rank reconstruction",
  "kind": "conditional-consumer",
  "status": "accepted",
  "investigations": [
    "D352"
  ],
  "aliases": [
    "grandparent caterpillar",
    "parent-square caterpillar",
    "parity rank lift",
    "maximum-difference lane obstruction"
  ],
  "mechanism": "Reconnect actual names to their rooted grandparents, sweep the resulting caterpillar and weave two original depth-parity lanes subject to source block precedence.",
  "input": "An actual named finite lobster and any ordered distance-two witnessing path.",
  "topology": "Same-order auxiliary named caterpillar. Original incidence log retained.",
  "domain": "Universal structural map and exact relative-order interface. Scoped independent L2 suppliers.",
  "ports": "Original parent edges and original parity lanes, with both sweep directions and both numeric polarities.",
  "resources": "Literal vertex alphabet and original edge spectrum, exact source blocks and signed differences.",
  "output": "Exact named source, signed inverse and complete shuffle; reviewed L2 obstruction for all lobsters of diameter at least ten.",
  "exclusion": "No universal L2, classification of universal L1, ordinary coverage expansion or computational promotion.",
  "dependencies": [],
  "compatibility": [],
  "primary": [
    "evidence/validation/D352_PARENT_SQUARE_RANK_LIFT/PROOFS.md",
    "evidence/validation/D352_PARENT_SQUARE_RANK_LIFT/EXTREMES.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D352 parent-square reduction and adaptive rank reconstruction",
    "evidence/validation/D352_PARENT_SQUARE_RANK_LIFT/MATH_REVIEW.md",
    "evidence/validation/D352_PARENT_SQUARE_RANK_LIFT/CLOSEOUT.md"
  ],
  "navigation": [
    "evidence/validation/D352_PARENT_SQUARE_RANK_LIFT/DECISION.md",
    "handoffs/CODEX-20261204-d352-parent-square-rank-lift.md"
  ],
  "supersedes": []
}
```

Separate Director acceptance binds the exact symbolic scope and rejects the quarantined preparation outputs as scientific evidence. [Acceptance](../evidence/validation/D353_LARGEST_SPECTRUM_CONTRACTION/D352_ACCEPTANCE.md)

## D353 largest-spectrum contraction and circular-source reconstruction

The mandatory named top-three shell gives a lossless original-size reconstruction test and a smaller actual lobster quotient. Exact interval capacity independently supplies the largest three weights. Cut events characterize every valid circular source orientation at fixed ranks. Caterpillars and the stated subdivided stars supply independent R₀. The eight admitted controls yielded provisional R and R₀ positives with U unvisited. General compatible lower supply and the exact ordinary complement remain open. [Proofs](../evidence/validation/D353_LARGEST_SPECTRUM_CONTRACTION/PROOFS.md) · [Limits](../evidence/validation/D353_LARGEST_SPECTRUM_CONTRACTION/LIMITS.md) · [Reviewed closeout](../evidence/validation/D353_LARGEST_SPECTRUM_CONTRACTION/CLOSEOUT.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D353-LARGEST-SPECTRUM-CONTRACTION",
  "title": "Named largest-spectrum contraction and circular-cut reconstruction",
  "kind": "conditional-consumer",
  "status": "accepted",
  "investigations": [
    "D353"
  ],
  "aliases": [
    "top three edge weights",
    "largest-spectrum alpha shell",
    "circular-cut selector",
    "extreme quotient root"
  ],
  "mechanism": "Contract the mandatory actual top-three subtree. Restore increasing ranks by exact shell boundary maps and test a common circular cut by edge-class XORs.",
  "input": "An actual named tree with a chosen top-three shell and a candidate smaller-quotient rank bijection, or a supplied alpha shell for partial supply.",
  "topology": "Named connected three-edge contraction preserves lobster structure and actual inverse attachment hosts.",
  "domain": "Exact unrestricted shell reduction, conditional circular source, independent partial top-three supply and scoped exact R0 suppliers.",
  "ports": "Both normalized root extremes and every global cut, actual shell boundary endpoints, actual rank-one C correction.",
  "resources": "Complete original and quotient vertex inventories, all original edges, protected upper alphabet, complementary classes and cut events.",
  "output": "Lossless original reconstruction test and all admissible quotient cuts at fixed ranks. All eight registered endpoints provisional.",
  "exclusion": "General compatible R supply and ordinary coverage remain open. No promotion of the finite comparison.",
  "dependencies": [],
  "compatibility": [],
  "primary": [
    "evidence/validation/D353_LARGEST_SPECTRUM_CONTRACTION/PROOFS.md",
    "evidence/validation/D353_LARGEST_SPECTRUM_CONTRACTION/LIMITS.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D353 largest-spectrum contraction and circular-source reconstruction",
    "evidence/validation/D353_LARGEST_SPECTRUM_CONTRACTION/MATH_REVIEW.md",
    "evidence/validation/D353_LARGEST_SPECTRUM_CONTRACTION/CLOSEOUT.md"
  ],
  "navigation": [
    "evidence/validation/D353_LARGEST_SPECTRUM_CONTRACTION/SOURCES.md",
    "evidence/validation/D353_LARGEST_SPECTRUM_CONTRACTION/DECISION.md",
    "handoffs/CODEX-20261204-d353-largest-spectrum-contraction.md"
  ],
  "supersedes": []
}
```

Separate Director acceptance covers the exact symbolic scope only. Preserve all D353 provisional occurrences and the separate accounting reconciliation. [Acceptance](../evidence/validation/D354_SAFE_SHELL_PAIR_RECONSTRUCTION/D353_ACCEPTANCE.md)

## D354 universal safe shell and complementary-pair reconstruction

An actual safe A or B shell independently exists on every tree with at least five edges. Its named quotient remains a lobster for lobster originals. Identity restoration, signed component reflection and paired physical compatibility are exact for a supplied circular source. Fixed-source strict separations, fixed-log all-source exclusions and scoped independent suppliers leave universal adaptive compatibility open. All six first-source C/P positives and all other comparison dispositions remain PROVISIONAL, and adaptive P and U are UNVISITED. [Proofs](../evidence/validation/D354_SAFE_SHELL_PAIR_RECONSTRUCTION/PROOFS.md) · [Limits](../evidence/validation/D354_SAFE_SHELL_PAIR_RECONSTRUCTION/LIMITS.md) · [Closeout](../evidence/validation/D354_SAFE_SHELL_PAIR_RECONSTRUCTION/CLOSEOUT.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D354-SAFE-SHELL-PAIR-RECONSTRUCTION",
  "title": "Named safe-shell contraction and exact fixed-source paired reconstruction",
  "kind": "conditional-consumer",
  "status": "accepted",
  "investigations": [
    "D354"
  ],
  "aliases": [
    "safe A/B shell",
    "whole-component reflection",
    "complementary rank pairs",
    "paired quotient reconstruction"
  ],
  "mechanism": "Contract the safe largest-three subtree. Solve signed component orientation or a paired option graph with physical GF(2) constraints and restore each named attachment.",
  "input": "An actual named tree, a safe A or B shell and an independently supplied circular quotient rank bijection.",
  "topology": "A named safe shell exists for every actual tree with at least five edges and its contraction preserves lobster structure.",
  "domain": "Universal independent structural entry, exact fixed-source identity/component/pair restoration and exact fixed-log boundary criteria.",
  "ports": "Two actual lower and upper shell ports, actual root and outside rank owners, fixed midpoint and actual inverse attachment log.",
  "resources": "Complete original label and edge-difference alphabets, complementary classes and the residual option multigraph.",
  "output": "Exact polynomial fixed-source decision and named witness when feasible. All six finite C/P positives are provisional.",
  "exclusion": "Universal adaptive shell and independent source selection remain open. Fixed-log obstructions leave ordinary coverage unchanged.",
  "dependencies": [],
  "compatibility": [],
  "primary": [
    "evidence/validation/D354_SAFE_SHELL_PAIR_RECONSTRUCTION/PROOFS.md",
    "evidence/validation/D354_SAFE_SHELL_PAIR_RECONSTRUCTION/LIMITS.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D354 universal safe shell and complementary-pair reconstruction",
    "evidence/validation/D354_SAFE_SHELL_PAIR_RECONSTRUCTION/MATH_REVIEW.md",
    "evidence/validation/D354_SAFE_SHELL_PAIR_RECONSTRUCTION/CLOSEOUT.md",
    "evidence/validation/D355_ADAPTIVE_RANK_GAP_INDUCTION/D354_ACCEPTANCE.md"
  ],
  "navigation": [
    "evidence/validation/D354_SAFE_SHELL_PAIR_RECONSTRUCTION/SOURCES.md",
    "evidence/validation/D354_SAFE_SHELL_PAIR_RECONSTRUCTION/DECISION.md",
    "handoffs/CODEX-20261204-d354-safe-shell-pair-reconstruction.md"
  ],
  "supersedes": []
}
```

Director acceptance applies to the exact D354 symbolic scope. All comparison dispositions retain their issued evidence level. [Separate acceptance](../evidence/validation/D355_ADAPTIVE_RANK_GAP_INDUCTION/D354_ACCEPTANCE.md)

## D355 rank-gap deletion and adaptive induction

Complete connected one/two-name deletion preserves lobster structure. Ordered rank insertion has exact one-cut suffix and two-cut adjacent-inversion criteria with a polynomial indexed fixed-source test. An independent symbolic all-log P8 obstruction refutes universal arbitrary-source success while every log there has an adaptive example. The six Discovery originals completed 77 log decisions with 77 adaptive positives, 74 mixed and three all-liftable logs. Every numerical disposition remains PROVISIONAL, and U was unvisited. General adaptive compatibility and ordinary coverage remain open. [Proofs](../evidence/validation/D355_ADAPTIVE_RANK_GAP_INDUCTION/PROOFS.md) · [Mathematical obstruction](../evidence/validation/D355_ADAPTIVE_RANK_GAP_INDUCTION/ROBUST_OBSTRUCTION.md) · [Reviewed closeout](../evidence/validation/D355_ADAPTIVE_RANK_GAP_INDUCTION/CLOSEOUT.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D355-ADAPTIVE-RANK-GAP-INDUCTION",
  "title": "Connected named deletion and exact one- or two-hole rank-gap reconstruction",
  "kind": "conditional-consumer",
  "status": "accepted",
  "investigations": [
    "D355"
  ],
  "aliases": [
    "rank gap insertion",
    "twenty displacement token",
    "one or two vertex deletion",
    "robust graceful sources"
  ],
  "mechanism": "Classify retained-weight offsets under one or two sorted label cuts and update indexed multiplicities to test every ordered physical hole assignment.",
  "input": "An actual named tree and one of its connected one/two-name deletion logs with an independently graceful retained labeling.",
  "topology": "Each finite tree in scope admits a connected deletion. All logs are single leaves, pairs of leaves or terminal leaf/degree-two chains. Connected induced retention preserves lobster structure.",
  "domain": "Exact fixed-source scope for all named one/two-hole rank-preserving embeddings. All-log P8 robustness obstruction and scoped independently supplied adaptive positives.",
  "ports": "Each actual retained host and each actual restored physical edge, including split hosts, terminal chains and either order of the inserted names.",
  "resources": "Complete original labels and differences, indexed old edge weights, one/two missing labels and weights.",
  "output": "Decide one-source compatibility and reconstruct a compact lift. Two cuts permit adjacent 20 inversions. All 77 Discovery log positives remain PROVISIONAL.",
  "exclusion": "Universal arbitrary-source success is refuted. Universal existential adaptive selection and ordinary residual coverage remain open.",
  "dependencies": [],
  "compatibility": [],
  "primary": [
    "evidence/validation/D355_ADAPTIVE_RANK_GAP_INDUCTION/PROOFS.md",
    "evidence/validation/D355_ADAPTIVE_RANK_GAP_INDUCTION/ROBUST_OBSTRUCTION.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D355 rank-gap deletion and adaptive induction",
    "evidence/validation/D355_ADAPTIVE_RANK_GAP_INDUCTION/MATH_REVIEW.md",
    "evidence/validation/D355_ADAPTIVE_RANK_GAP_INDUCTION/CLOSEOUT.md"
  ],
  "navigation": [
    "evidence/validation/D355_ADAPTIVE_RANK_GAP_INDUCTION/SOURCES.md",
    "evidence/validation/D355_ADAPTIVE_RANK_GAP_INDUCTION/DECISION.md",
    "handoffs/CODEX-20261205-d355-adaptive-rank-gap-induction.md"
  ],
  "supersedes": []
}
```

Separate Director acceptance covers only the exact D355 symbolic scope and provisional evidence custody. [Acceptance](../evidence/validation/D356_RAINBOW_BASIS_RENEWAL/D355_ACCEPTANCE.md)

## D356 rainbow-basis overlap and arbitrary-start transposition obstruction

Exact rainbow-base overlap gives a polynomial fixed-source consumer with independent auxiliary supply, constructive suffix extension and color-indexed exchanges between supplied bases. An independently ordinary-supplied double-star family has η=κ=1 with no graceful labeling within any prescribed fixed number of actual transpositions. This refutes the arbitrary-start two-step policy. Restricted initialized renewal and ordinary existence remain open. All D356 Discovery is UNVISITED / NOT RELEASED. [Proofs](../evidence/validation/D356_RAINBOW_BASIS_RENEWAL/PROOFS.md) · [Trap family](../evidence/validation/D356_RAINBOW_BASIS_RENEWAL/TRAPS.md) · [Reviewed closeout](../evidence/validation/D356_RAINBOW_BASIS_RENEWAL/CLOSEOUT.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D356-RAINBOW-BASIS-RENEWAL",
  "title": "Exact rainbow common-base overlap and bounded arbitrary-start renewal obstruction",
  "kind": "conditional-consumer",
  "status": "accepted",
  "investigations": [
    "D356"
  ],
  "aliases": [
    "rainbow spanning tree",
    "weighted matroid intersection",
    "structural potential eta",
    "bounded transposition trap",
    "Rado extension"
  ],
  "mechanism": "Score exact maximum target overlap by weighted graphic/partition common bases. Extend prescribed largest-color suffixes and use reduced-incidence principal minors to connect supplied bases. Explicit double stars obstruct every fixed arbitrary-start transposition horizon at potential one.",
  "input": "Any supplied bijection of an actual original and the independent numerical complete-graph color classes. Forest extension optionally takes a supplied exact rainbow forest.",
  "topology": "Target topology stays unchanged. The separate auxiliary ranges over feasible numerical rainbow spanning trees. The obstruction uses named ordinary-supplied double stars.",
  "domain": "All orders for auxiliary supply and fixed-f optimization, all suffix rainbow forests for greedy extension, and the proved residue double-star family for the state obstruction.",
  "ports": "Actual numeric edge endpoints and color ownership, physical target names, label transpositions and original/reversal transport.",
  "resources": "Complete vertex and difference alphabets, overlapping edge identity, both matroid ranks and actual component incidence.",
  "output": "Exact polynomial fixed-source eta, constructive suffix extension and supplied-base exchange, exact arbitrary-state bounded-horizon counterexample.",
  "exclusion": "No universal compatible initialized progression or ordinary coverage expansion. All six D356 scientific predicates remain unvisited.",
  "dependencies": [],
  "compatibility": [],
  "primary": [
    "evidence/validation/D356_RAINBOW_BASIS_RENEWAL/PROOFS.md",
    "evidence/validation/D356_RAINBOW_BASIS_RENEWAL/TRAPS.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D356 rainbow-basis overlap and arbitrary-start transposition obstruction",
    "evidence/validation/D356_RAINBOW_BASIS_RENEWAL/MATH_REVIEW.md",
    "evidence/validation/D356_RAINBOW_BASIS_RENEWAL/CLOSEOUT.md"
  ],
  "navigation": [
    "evidence/validation/D356_RAINBOW_BASIS_RENEWAL/SOURCES.md",
    "evidence/validation/D356_RAINBOW_BASIS_RENEWAL/DECISION.md",
    "handoffs/CODEX-20261205-d356-rainbow-basis-renewal.md"
  ],
  "supersedes": []
}
```

Separate Director acceptance covers the exact D356 symbolic scope and its unvisited Discovery boundary. [Acceptance](../evidence/validation/D357_ALGEBRAIC_QUOTA_NONVANISHING/D356_ACCEPTANCE.md)

## D357 algebraic quota fibers and independent odd supplies

The exact quota determinant gives parity of residual named-host allocations, with actual extraction from an odd coefficient. Integer positivity gives exact completion, and component factors preserve the shared host quotas by convolution. Independently placed unique fibers are proved for caterpillars and the stated star-core quota domains. Every registered original had an odd fiber in the completed provisional comparison, and 68 even-positive fibers exhibit cancellation. Universal adaptive placement and the exact ordinary residual remain open. [Proofs](../evidence/validation/D357_ALGEBRAIC_QUOTA_NONVANISHING/PROOFS.md) · [Outcomes](../evidence/validation/D357_ALGEBRAIC_QUOTA_NONVANISHING/OUTCOME.md) · [Closeout](../evidence/validation/D357_ALGEBRAIC_QUOTA_NONVANISHING/CLOSEOUT.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D357-ALGEBRAIC-QUOTA-NONVANISHING",
  "title": "Exact quota parity on named cores and scoped unique-fiber selection",
  "kind": "conditional-consumer",
  "status": "accepted",
  "investigations": [
    "D357"
  ],
  "aliases": [
    "quota determinant",
    "odd fiber",
    "leaf-pool allocations",
    "alternating-cycle quota polynomial",
    "second-moment uniqueness"
  ],
  "mechanism": "Colored matching terms match exact actual leaf pools. Modulo two the determinant equals the permanent coefficient, with named extraction by preserving odd residuals. Extremal second moments establish uniqueness for constructed antitone pools.",
  "input": "A supplied injective actual core placement with distinct core weights and exact named pendant quotas. Independent constructions select the placement on their stated domains.",
  "topology": "Each actual named lobster core and its pendant pools. Independently selected odd domains include caterpillars and the proved uniform and cycle-compatible star cores.",
  "domain": "All supplied admissible core placements for the exact consumer. Independent supply on the proved topology and quota domains. The eight-original comparison is PROVISIONAL.",
  "ports": "Actual host variables and named incidences; preserve parallel host choices and literal reversal transport.",
  "resources": "Leftover labels, leftover differences, physical quotas, and the signed quota displacements of alternating cycles.",
  "output": "Exact integer pool-count identity, parity and constructive odd extraction, and scoped independent unique fibers.",
  "exclusion": "Universal adaptive odd-fiber selection remains open. Fixed-core even-positive cancellation cannot exclude ordinary gracefulness. No ordinary supplier expansion is established.",
  "dependencies": [],
  "compatibility": [],
  "primary": [
    "evidence/validation/D357_ALGEBRAIC_QUOTA_NONVANISHING/PROOFS.md",
    "evidence/validation/D357_ALGEBRAIC_QUOTA_NONVANISHING/SOURCES.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D357 algebraic quota fibers and independent odd supplies",
    "evidence/validation/D357_ALGEBRAIC_QUOTA_NONVANISHING/MATH_REVIEW.md",
    "evidence/validation/D357_ALGEBRAIC_QUOTA_NONVANISHING/CLOSEOUT.md",
    "evidence/validation/D358_ALGEBRAIC_CERTIFICATE_SELECTION/D357_ACCEPTANCE.md"
  ],
  "navigation": [
    "evidence/validation/D357_ALGEBRAIC_QUOTA_NONVANISHING/DECISION.md",
    "evidence/validation/D357_ALGEBRAIC_QUOTA_NONVANISHING/OUTCOME.md",
    "handoffs/CODEX-20261205-d357-algebraic-quota-nonvanishing.md"
  ],
  "supersedes": []
}
```

## D358 forced-extremal core certificates and endpoint continuation

D358 proves exact count-preserving forced triples and typed quota-connected components. Literal extremal verification yields a unique pool and odd coefficient. Independent selection is proved within the specified caterpillar, star-core and actual endpoint-extension domains. The completed eight-original provisional comparison gives eight first FE positives and one earlier unique odd non-FE placement. Arbitrary compatible selection remains open. [Proofs](../evidence/validation/D358_ALGEBRAIC_CERTIFICATE_SELECTION/PROOFS.md) · [Outcome](../evidence/validation/D358_ALGEBRAIC_CERTIFICATE_SELECTION/OUTCOME.md) · [Closeout](../evidence/validation/D358_ALGEBRAIC_CERTIFICATE_SELECTION/CLOSEOUT.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D358-FORCED-EXTREMAL-QUOTA-CERTIFICATE",
  "title": "Exact forced-extremal quota certificates and scoped physical continuation",
  "kind": "conditional-consumer",
  "status": "accepted",
  "investigations": [
    "D358"
  ],
  "aliases": [
    "FE quota certificate",
    "forced quota triple",
    "extremal second moment",
    "quota-connected component",
    "physical endpoint continuation"
  ],
  "mechanism": "Peel literal forced triples, factor by typed host-label-difference incidence and certify extremal unique host pools by literal spectra. Exact physical endpoint extensions preserve FE at the supplied rank-zero geometry.",
  "input": "Actual admissible named core placement and exact host quotas. The independent scopes construct the original placement and optionally append actual nonnegative endpoint quotas.",
  "topology": "Any actual lobster core for the consumer. Independently supplied caterpillars and stated star cores, and endpoint continuations of FE originals with a rank-zero endpoint on a witnessing spine.",
  "domain": "Supplied admissible placement generally; symbolic supply only on stated geometry and endpoint domains. The eight-original comparison is provisional and ends at first FE.",
  "ports": "Actual core hosts and named pendant pools, actual gap and edge indices, rank-zero endpoint and transported reversal.",
  "resources": "Distinct residual labels, differences, exact quotas, actual parallel colors, forced reductions and extremal squared-difference identity.",
  "output": "FE success yields unique literal pool reconstruction and odd quota coefficient. Scoped independent supply and exact fixed-frame limitations.",
  "exclusion": "A fixed unique odd placement can fail FE. Universal adaptive selection, A4 and broader ordinary coverage remain open.",
  "dependencies": [
    "K-D357-ALGEBRAIC-QUOTA-NONVANISHING"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D358_ALGEBRAIC_CERTIFICATE_SELECTION/PROOFS.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D358 forced-extremal core certificates and endpoint continuation",
    "evidence/validation/D359_PARITY_PRESERVING_CORE_PROMOTION/D358_ACCEPTANCE.md",
    "evidence/validation/D358_ALGEBRAIC_CERTIFICATE_SELECTION/MATH_REVIEW.md",
    "evidence/validation/D358_ALGEBRAIC_CERTIFICATE_SELECTION/CLOSEOUT.md"
  ],
  "navigation": [
    "evidence/validation/D358_ALGEBRAIC_CERTIFICATE_SELECTION/DECISION.md",
    "evidence/validation/D358_ALGEBRAIC_CERTIFICATE_SELECTION/OUTCOME.md",
    "handoffs/CODEX-20261205-d358-algebraic-certificate-selection.md"
  ],
  "supersedes": []
}
```


## D359 named terminal-core parity promotion

At supplied surviving-core coordinates, actual promotion splits target coefficient and pool counts by literal promoted-host minors. The exact local part uses D321 reflection and the independently required nonlocal part. D359 provides joint odd supply on path-core and uniform star-core cases, and conditional common-endpoint continuation. A4 remains open on the fixed D358 residual. [Proofs](../evidence/validation/D359_PARITY_PRESERVING_CORE_PROMOTION/PROOFS.md) [Independent challenge](../evidence/validation/D359_PARITY_PRESERVING_CORE_PROMOTION/MATH_REVIEW.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D359-TERMINAL-CORE-PARITY-PROMOTION",
  "title": "Exact terminal-core promotion and independent joint odd selection at scoped cores",
  "kind": "conditional-consumer",
  "status": "accepted",
  "investigations": [
    "D359"
  ],
  "aliases": [
    "terminal-core parity",
    "local minor",
    "nonlocal parity",
    "paired endpoint continuation",
    "isolated donor block"
  ],
  "mechanism": "Expand the actual target coefficient by the promoted host pool, test local literal donor merges and use quota-connected component parity. Independent path-core or uniform star-core constructions can supply both operands jointly.",
  "input": "Actual named original and terminal log, admissible surviving-core coordinates and eligible pivot. Scoped independent selection supplies these jointly on the stated core families.",
  "topology": "Any actual lobster core for the consumer, with terminal removal and actual retained donor. Scoped supply on path cores and uniform star cores with a supported common endpoint interface.",
  "domain": "Exact characteristic-two and integer counts on any supplied admissible source coordinates and pivot. Joint odd selection on the proved core families and conditional physical continuations only.",
  "ports": "Actual donor u, promoted terminal v, actual moved named incidences and literal original/reversal pairs.",
  "resources": "Source/target label and weight complements, actual host quotas, reflection pairs, midpoint and nonlocal target fibers.",
  "output": "Exact target fiber partition, actual named extraction, isolated-component parity and scoped joint independent odd selection.",
  "exclusion": "Odd source does not imply promotion robustness. A4 remains open, independent selector over the exact residual needed.",
  "dependencies": [
    "K-D357-ALGEBRAIC-QUOTA-NONVANISHING",
    "K-D358-FORCED-EXTREMAL-QUOTA-CERTIFICATE"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D359_PARITY_PRESERVING_CORE_PROMOTION/PROOFS.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D359 named terminal-core parity promotion",
    "evidence/validation/D360_QUOTA_AWARE_RANK_GAP_SELECTION/D359_ACCEPTANCE.md",
    "evidence/validation/D359_PARITY_PRESERVING_CORE_PROMOTION/MATH_REVIEW.md",
    "evidence/validation/D359_PARITY_PRESERVING_CORE_PROMOTION/CLOSEOUT.md"
  ],
  "navigation": [
    "evidence/validation/D359_PARITY_PRESERVING_CORE_PROMOTION/DECISION.md",
    "evidence/validation/D359_PARITY_PRESERVING_CORE_PROMOTION/OUTCOME.md"
  ],
  "supersedes": []
}
```


## D360 quota-aware rank-gap selection

Literal reverse-gap weights tile the open interiors in doubling-permuted width order. The exact remaining core-weight criterion gives independent G2 supply on arbitrary heterogeneous path cores and a one-equality unbounded branched family. At a normalized supplied rank placement, G3 is an exact finite integer-affine family at fixed core order. Its successful extrema yield unique odd fibers. General independent extremal selection remains open. [Proofs](../evidence/validation/D360_QUOTA_AWARE_RANK_GAP_SELECTION/PROOFS.md) [Independent mathematics](../evidence/validation/D360_QUOTA_AWARE_RANK_GAP_SELECTION/MATH_REVIEW.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D360-QUOTA-AWARE-RANK-GAP-SELECTION",
  "title": "Exact quota-aware reverse gaps and extremal core supply",
  "kind": "conditional-consumer",
  "status": "accepted",
  "investigations": [
    "D360"
  ],
  "aliases": [
    "quota-aware rank gap",
    "reverse-gap width orbit",
    "extremal gap selector",
    "G1",
    "G2",
    "G3"
  ],
  "mechanism": "Positive widths are exact physical quota plus one. The doubling permutation reorders reverse-gap weight intervals. General extremal assignments intersect cumulative physical gaps with actual host-quota blocks.",
  "input": "An actual named nonleaf caterpillar core, actual quotas, and a supplied rank order or zero-normalized coordinates. The proved suppliers independently choose rank order on their exact domains.",
  "topology": "Any actual lobster core for the exact consumers. All path cores and one-equality branched cores for the scoped independent reverse-gap supplier.",
  "domain": "Exact G1/G2 equivalences, G3 fixed core order integer-affine systems, and stated independent sufficient domains only.",
  "ports": "Actual hosts, raw-rank endpoints, named gap interior, physical weight intervals and literal reversal.",
  "resources": "Core rank and stretched-coordinate identities, complete actual label and difference alphabets, positive orbit widths and all physical quota slots.",
  "output": "Exact candidate feasibility and unique odd reconstruction for successful extremal assignments. Independent reverse-gap supply on proved scopes.",
  "exclusion": "Generic distinct subset sums exclude all reverse-gap orders on a branched core. General G3 and adaptive A4.2 remain open.",
  "dependencies": [
    "K-D357-ALGEBRAIC-QUOTA-NONVANISHING",
    "K-D358-FORCED-EXTREMAL-QUOTA-CERTIFICATE"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D360_QUOTA_AWARE_RANK_GAP_SELECTION/PROOFS.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D360 quota-aware rank-gap selection",
    "evidence/validation/D361_AFFINE_BOUNDARY_MATCHING_SELECTION/D360_ACCEPTANCE.md",
    "evidence/validation/D360_QUOTA_AWARE_RANK_GAP_SELECTION/MATH_REVIEW.md",
    "evidence/validation/D360_QUOTA_AWARE_RANK_GAP_SELECTION/CLOSEOUT.md"
  ],
  "navigation": [
    "evidence/validation/D360_QUOTA_AWARE_RANK_GAP_SELECTION/DECISION.md",
    "evidence/validation/D360_QUOTA_AWARE_RANK_GAP_SELECTION/OUTCOME.md"
  ],
  "supersedes": []
}
```


## D361 affine boundary matching and physical growth

Exterior debit and max-core adjacency give exact necessary screens. Signed folding and endpoint multiplicities give exact literal G3 verification. Guarded integer movement and simultaneous cut-suffix insertion yield independently variable quotas at a supplied common base satisfying the stated hypotheses. The structure-wide independent base and slot selector remains open. The D362 crosswalk recovers D281's ordinary all-base prohibition for the retained-representative specialization beyond aligned G2. [Crosswalk](../evidence/validation/D362_LAYERED_AFFINE_QUOTA_SELECTION/CROSSWALK.md) [Proofs](../evidence/validation/D361_AFFINE_BOUNDARY_MATCHING_SELECTION/PROOFS.md) [Independent math](../evidence/validation/D361_AFFINE_BOUNDARY_MATCHING_SELECTION/MATH_REVIEW.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D361-AFFINE-BOUNDARY-MATCHING",
  "title": "Exact boundary matching and quota growth at supplied physical slots",
  "kind": "conditional-consumer",
  "status": "accepted",
  "investigations": [
    "D361"
  ],
  "aliases": [
    "affine boundary matching",
    "exterior debit",
    "signed folding",
    "quota orthant",
    "retained-slot growth"
  ],
  "mechanism": "Exteriors force actual receipts. Exact endpoint multiplicities check folded ordinal gap/quota blocks. Compatible guarded directions or physical cut-suffix slots propagate a supplied base.",
  "input": "Actual named induced core and host quotas, normalized core placement or independently supplied base and scoped movement certificate.",
  "topology": "Any actual lobster core for exact feasibility. Path-core reverse gaps independently provide quota axes; the broader physical theorem needs a common independently supplied base with compatible slots.",
  "domain": "Exact fixed-order affine cells and physical retained-slot growth hypotheses. No uniform arbitrary-core selector established.",
  "ports": "Actual core extremes, label slits, literal edge cuts, actual host pools, insertion slots and reversal names.",
  "resources": "Physical labels, differences, exact host quota, integer starts/ends, top spectrum crossing suffix and cell inequalities.",
  "output": "Named G3 witness and unique odd fiber under verified exact premises, or scope-correct guarded failure.",
  "exclusion": "Aligned G2 cannot grow all positive coordinates from any base on the stated branched supports. General G3 and A4 remain open.",
  "dependencies": [
    "K-D360-QUOTA-AWARE-RANK-GAP-SELECTION",
    "K-D357-ALGEBRAIC-QUOTA-NONVANISHING"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D361_AFFINE_BOUNDARY_MATCHING_SELECTION/PROOFS.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D361 affine boundary matching and physical growth",
    "evidence/validation/D362_LAYERED_AFFINE_QUOTA_SELECTION/D361_ACCEPTANCE.md",
    "evidence/validation/D361_AFFINE_BOUNDARY_MATCHING_SELECTION/MATH_REVIEW.md",
    "evidence/validation/D361_AFFINE_BOUNDARY_MATCHING_SELECTION/CLOSEOUT.md"
  ],
  "navigation": [
    "evidence/validation/D361_AFFINE_BOUNDARY_MATCHING_SELECTION/DECISION.md",
    "evidence/validation/D361_AFFINE_BOUNDARY_MATCHING_SELECTION/OUTCOME.md"
  ],
  "supersedes": []
}
```


## D362 latent layered quota selection and minimum-base obstruction

Ordered quotas telescope into independent named prefix layers. Zero-base cells embed any ordered gap/host pattern into a finite path. D282 weighted intervals extend through latent boundaries and the exact common vector order certifies the entire chamber. D360 supplies this for every path-core chamber. The literal three-arm proof and alternative coefficient argument exclude every named chamber from one minimum base, including split/latent exterior possibilities. General G3 and odd selection remain open. [Proof](../evidence/validation/D362_LAYERED_AFFINE_QUOTA_SELECTION/PROOFS.md) [Crosswalk](../evidence/validation/D362_LAYERED_AFFINE_QUOTA_SELECTION/CROSSWALK.md) [Independent review](../evidence/validation/D362_LAYERED_AFFINE_QUOTA_SELECTION/MATH_REVIEW.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D362-LATENT-LAYERED-QUOTA-SELECTION",
  "title": "Latent split-run quota layers and the three-arm minimum-base obstruction",
  "kind": "conditional-consumer",
  "status": "accepted",
  "investigations": [
    "D362"
  ],
  "aliases": [
    "latent split blocks",
    "nested quota layers",
    "common affine weight order",
    "minimum-support quota growth"
  ],
  "mechanism": "Represent ordered quotas by nested prefix units, allow zero-base gap/host cells, and check exact weight-start vectors in a shared order.",
  "input": "Actual named nonleaf core and fixed support, quota-order chamber, physical gap/host path, minimum base and named prefix direction choices.",
  "topology": "Any actual lobster core for the guarded certificate. Actual path cores have independent D360 supply. The minimum three-arm subdivided star refutes the universal layered architecture even with separately ordered necessary unit layers.",
  "domain": "Fixed physical core rank and extremal host orientation. All six named minimum three-arm quota-order chambers are excluded. General G3 selection and A4 remain open.",
  "ports": "Actual core vertices, physical gaps, ordered host pools, zero-base latent cells and the possible forced exterior at the zero host.",
  "resources": "Width coefficients, scalar start order, exact affine prefix vectors, physical label and difference inventories, literal receipt ownership.",
  "output": "Exact named G3 and odd-fiber certificate when the affine premises hold; symbolic exclusion at the minimum three-arm architecture scope.",
  "exclusion": "Universal minimum-base layered supply fails. Other independently selected bases, divided coverage and general odd fibers remain open.",
  "dependencies": [
    "K-D357-ALGEBRAIC-QUOTA-NONVANISHING",
    "K-D360-QUOTA-AWARE-RANK-GAP-SELECTION",
    "K-D361-AFFINE-BOUNDARY-MATCHING"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D362_LAYERED_AFFINE_QUOTA_SELECTION/PROOFS.md",
    "evidence/validation/D362_LAYERED_AFFINE_QUOTA_SELECTION/CROSSWALK.md",
    "evidence/validation/D362_LAYERED_AFFINE_QUOTA_SELECTION/MATH_CHALLENGE.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D362 latent layered quota selection and minimum-base obstruction",
    "evidence/validation/D363_REFLECTION_INVOLUTION_NONVANISHING/D362_ACCEPTANCE.md",
    "evidence/validation/D362_LAYERED_AFFINE_QUOTA_SELECTION/MATH_REVIEW.md",
    "evidence/validation/D362_LAYERED_AFFINE_QUOTA_SELECTION/CLOSEOUT.md"
  ],
  "navigation": [
    "evidence/validation/D362_LAYERED_AFFINE_QUOTA_SELECTION/DECISION.md",
    "evidence/validation/D362_LAYERED_AFFINE_QUOTA_SELECTION/OUTCOME.md"
  ],
  "supersedes": []
}
```


## D363 reflection-involution algebra and grade-zero obstruction

The literal residual matrix separates symmetric reflection from strictly decreasing positive-host subtraction. Pure long cycles cancel at fixed grade and actual quotas. Odd graded coefficients give exact named extraction, including an independent strict separation from ungraded parity. Uniform subdivided stars with the stated divisibility obstruction exclude every normalized grade-zero placement, and the elementary slack bound cannot uniformly certify few defects. Known ordinary and odd supply survives on that family. [D363 proof](../evidence/validation/D363_REFLECTION_INVOLUTION_NONVANISHING/PROOFS.md) [Independent review](../evidence/validation/D363_REFLECTION_INVOLUTION_NONVANISHING/MATH_REVIEW.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D363-REFLECTION-INVOLUTION-NONVANISHING",
  "title": "Reflection cycle cancellation and all-placement grade-zero obstruction",
  "kind": "conditional-consumer",
  "status": "accepted",
  "investigations": [
    "D363"
  ],
  "aliases": [
    "subtractive defect",
    "reflection involution",
    "graded quota coefficient",
    "grade-zero obstruction",
    "signed budget"
  ],
  "mechanism": "Separate symmetric reflection and decreasing positive-host subtraction, cancel pure long cycles at fixed actual grade, and extract named receipts from an odd coefficient.",
  "input": "Actual nonleaf core, named host quotas, normalized affine coordinates and exact residual labels and weights after any physical exterior debit.",
  "topology": "Any actual lobster core for the fixed-placement identities. The independent all-placement grade-zero obstruction concerns uniform subdivided stars on its exact quota domain.",
  "domain": "Unrestricted actual host order, balanced or rectangular reflection minor. Arm-zero true-grade bounds are scoped to their normalization. General positive-grade selection and A4 on fixed R₀ remain open.",
  "ports": "Actual zero host, positive hosts, midpoint loops, required path endpoints and all physical original incidences.",
  "resources": "Complete label and difference alphabets, actual color quotas, subtraction grades and exact signed budgets.",
  "output": "Exact graded parity and named completion at a supplied odd degree, or the scoped architectural obstruction.",
  "exclusion": "Universal grade-zero selection fails. The elementary slack upper estimate cannot uniformly certify small grade. Neither conclusion excludes general graded or ordinary supply.",
  "dependencies": [
    "K-D357-ALGEBRAIC-QUOTA-NONVANISHING",
    "K-D358-FORCED-EXTREMAL-QUOTA-CERTIFICATE",
    "K-D361-AFFINE-BOUNDARY-MATCHING"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D363_REFLECTION_INVOLUTION_NONVANISHING/PROOFS.md",
    "evidence/validation/D363_REFLECTION_INVOLUTION_NONVANISHING/MATH_CHALLENGE.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D363 reflection-involution algebra and grade-zero obstruction",
    "evidence/validation/D364_DIVIDED_POWER_SPINE_NONVANISHING/D363_ACCEPTANCE.md",
    "evidence/validation/D363_REFLECTION_INVOLUTION_NONVANISHING/MATH_REVIEW.md",
    "evidence/validation/D363_REFLECTION_INVOLUTION_NONVANISHING/CLOSEOUT.md"
  ],
  "navigation": [
    "evidence/validation/D363_REFLECTION_INVOLUTION_NONVANISHING/DECISION.md",
    "evidence/validation/D363_REFLECTION_INVOLUTION_NONVANISHING/OUTCOME.md"
  ],
  "supersedes": []
}
```

## D364 divided-power spine projection and all-pin cancellation

D364 gives exact grouped divided-power selection, spine-graded projection and named extraction at supplied nonzero coefficients. On the stated infinite independently supplied two-arm family all pins cancel despite an odd actual core. Four complete diagnostics remain PROVISIONAL and show grading rescue, within-fiber cancellation and cross-core cancellation. D364 is separately Director-accepted at exact symbolic scope. [Acceptance](../evidence/validation/D365_DISCOVERY_DERIVED_TRIAD_REPAIR/D364_ACCEPTANCE.md). [Proofs](../evidence/validation/D364_DIVIDED_POWER_SPINE_NONVANISHING/PROOFS.md) [Review](../evidence/validation/D364_DIVIDED_POWER_SPINE_NONVANISHING/MATH_REVIEW.md) [Outcomes](../evidence/validation/D364_DIVIDED_POWER_SPINE_NONVANISHING/OUTCOME.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D364-DIVIDED-POWER-SPINE-NONVANISHING",
  "title": "Divided-power branch projection and all-pin graded cancellation",
  "kind": "conditional-consumer",
  "status": "accepted",
  "investigations": [
    "D364"
  ],
  "aliases": [
    "divided powers",
    "spine-projected parity",
    "all-pin graded cancellation"
  ],
  "mechanism": "Group commuting square-zero factors by actual same-parent equal-quota centers and condition an odd coefficient on the remaining physical core coordinates.",
  "input": "Named original lobster, actual inner core path and an injective spine pin with its exact differences.",
  "topology": "General actual caterpillar cores for the conditional identity. The all-pin obstruction concerns the specified two-arm path-core family.",
  "domain": "Exact two-inventory grouped branch selection and extraction at a supplied odd ungraded or graded coefficient. Universal supply on the fixed D358 residual remains open.",
  "ports": "Pinned path coordinates, actual same-parent branch groups and physical pendant hosts.",
  "resources": "Exact labels, differences, grouped quotas, subtraction grades and optional additive support prices.",
  "output": "Exact canonical integer and graded coefficients with named reconstruction at a supported odd coefficient.",
  "exclusion": "All pins cancel on the stated already supplied infinite family even with an odd core. Strict additive support prices need not exist for a uniquely feasible abstract product.",
  "dependencies": [
    "K-D357-ALGEBRAIC-QUOTA-NONVANISHING",
    "K-D363-REFLECTION-INVOLUTION-NONVANISHING"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D364_DIVIDED_POWER_SPINE_NONVANISHING/PROOFS.md",
    "evidence/validation/D364_DIVIDED_POWER_SPINE_NONVANISHING/MATH_REVIEW.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D364 divided-power spine projection and all-pin cancellation",
    "evidence/validation/D365_DISCOVERY_DERIVED_TRIAD_REPAIR/D364_ACCEPTANCE.md",
    "evidence/validation/D364_DIVIDED_POWER_SPINE_NONVANISHING/CLOSEOUT.md"
  ],
  "navigation": [
    "evidence/validation/D364_DIVIDED_POWER_SPINE_NONVANISHING/DECISION.md",
    "evidence/validation/D364_DIVIDED_POWER_SPINE_NONVANISHING/OUTCOME.md"
  ],
  "supersedes": []
}
```

## D365 physical triad transfers and independently balanced entries

D365's reviewed symbolic synthesis gives exact physical same-sign rotations, a two-word factor with outside data fixed, physical elementary split/merge and second-integrated discrepancy. A matched actual bank criterion gives independent balanced entry across arbitrary numbers of supplied pairs, with an exact selectable first triad on the stated domain. The frozen-bank bridge invariant and the elementary trap limit renewal at distinct scopes. D365 is separately Director-accepted at exact symbolic scope. [Acceptance](../evidence/validation/D366_BALANCED_ENTRY_COORDINATED_REPAIR/D365_ACCEPTANCE.md). The underlying D364 Discovery evidence remains PROVISIONAL. [Proofs](../evidence/validation/D365_DISCOVERY_DERIVED_TRIAD_REPAIR/PROOFS.md) [Independent entry](../evidence/validation/D365_DISCOVERY_DERIVED_TRIAD_REPAIR/SUPPLY.md) [Review](../evidence/validation/D365_DISCOVERY_DERIVED_TRIAD_REPAIR/MATH_REVIEW.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D365-TRIAD-BALANCED-ENTRY",
  "title": "Named triad exchange and independently balanced spine-bank entry",
  "kind": "conditional-consumer",
  "status": "accepted",
  "investigations": [
    "D365"
  ],
  "aliases": [
    "three-host exchange",
    "elementary split and merge",
    "second-integrated discrepancy",
    "balanced bank entry",
    "frozen bridge defect"
  ],
  "mechanism": "Rotate three actual pendant labels or redistribute two equal-total weights. Use an independent flattened sweep and match weighted center moments for balanced entry.",
  "input": "Actual original alphabet and physical host incidences. The independent bank supplier uses a witnessing spine with matched demands and actual direct capacity.",
  "topology": "Any actual named tree for the discrepancy and literal-move identities. The supplier has the stated paired lobster spine domain.",
  "domain": "Exact common-sign local factor, physical split/merge, balanced potential, scoped independently balanced entry and first improving triad.",
  "ports": "Named pendant slots, fixed or exchanged actual spine banks, and the weight at the bank boundary.",
  "resources": "Original label and edge weight inventories, actual quotas, exact first moment and second-integrated discrepancy.",
  "output": "An exact move test or an independently supplied balanced original-alphabet entry at the proved scope.",
  "exclusion": "Elementary descent can fail even numerically. The positive bridge discrepancy survives all moves within the stated frozen-bank interface. General renewal and A4 remain open.",
  "dependencies": [
    "K-D330-CROSS-SECTION-RESOURCE-TRANSPORT",
    "K-D336-TAIL-DEFECT-TRANSPORT",
    "K-D364-DIVIDED-POWER-SPINE-NONVANISHING"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D365_DISCOVERY_DERIVED_TRIAD_REPAIR/PROOFS.md",
    "evidence/validation/D365_DISCOVERY_DERIVED_TRIAD_REPAIR/SUPPLY.md",
    "evidence/validation/D365_DISCOVERY_DERIVED_TRIAD_REPAIR/SYNTHESIS.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D365 physical triad transfers and independently balanced entries",
    "evidence/validation/D366_BALANCED_ENTRY_COORDINATED_REPAIR/D365_ACCEPTANCE.md",
    "evidence/validation/D365_DISCOVERY_DERIVED_TRIAD_REPAIR/MATH_REVIEW.md",
    "evidence/validation/D365_DISCOVERY_DERIVED_TRIAD_REPAIR/CLOSEOUT.md"
  ],
  "navigation": [
    "evidence/validation/D365_DISCOVERY_DERIVED_TRIAD_REPAIR/SOURCES.md",
    "evidence/validation/D365_DISCOVERY_DERIVED_TRIAD_REPAIR/DECISION.md"
  ],
  "supersedes": []
}
```

## D366 separated balance and coordinated cross-bank comparison

D366 gives exact separated degree extrema and residue, exact summed disjoint adjacent-rank total changes and actual affected-edge ramp accounting. The bounded eight-original comparison found exact starting totals and sixteen checked-zero occurrences at PROVISIONAL scope. In M4 a cross-bank leaf cycle lowered the two fixed bridge entries at a higher P, followed by actual C-B zero. The U3 bounded nonfinding preserves the renewal gap. D366 is separately Director-accepted at exact symbolic scope with its Discovery results PROVISIONAL. [Acceptance](../evidence/validation/D367_BALANCE_RESERVOIRS_CARRIER_TRANSPORT/D366_ACCEPTANCE.md). [Proofs](../evidence/validation/D366_BALANCED_ENTRY_COORDINATED_REPAIR/PROOFS.md) [Mechanisms](../evidence/validation/D366_BALANCED_ENTRY_COORDINATED_REPAIR/SYNTHESIS.md) [Independent audit](../evidence/validation/D366_BALANCED_ENTRY_COORDINATED_REPAIR/AUDIT_REVIEW.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D366-BALANCED-ENTRY-COORDINATED-REPAIR",
  "title": "Separated balance bracket, exact move accounting and cross-bank contrast",
  "kind": "formulation",
  "status": "accepted",
  "investigations": [
    "D366"
  ],
  "aliases": [
    "degree residue",
    "fixed bridge cuts",
    "bridge-first score",
    "adjacent-rank total",
    "balanced-entry beam"
  ],
  "mechanism": "Use actual bipartition degree slots for independent balance extrema and exact affected-edge ramp updates for literal moves.",
  "input": "Named finite original, actual degree and incidence data, and optional fixed numerical bridge cuts.",
  "topology": "Any nontrivial actual tree for the separated bracket and residue identities. Discovery observations are restricted to the eight frozen diagnostic lobsters.",
  "domain": "Exact bracket and residue, disjoint adjacent-rank total and affected-edge ramp relations, and a bounded provisional comparison.",
  "ports": "Actual leaf, branch and spine incidences with fixed cuts from a supplied matched-bank start.",
  "resources": "Complete original label alphabet, exact total, original weight histogram, integrated discrepancy and fixed-cut score.",
  "output": "Exact arithmetic tests and bounded provisional repair contrasts on the frozen scope.",
  "exclusion": "The separated subdivided claw cannot attain its total within either separated orientation. Bounded lanes and their actual checked zeros do not supply universal entry or renewal.",
  "dependencies": [
    "K-D330-CROSS-SECTION-RESOURCE-TRANSPORT",
    "K-D336-TAIL-DEFECT-TRANSPORT",
    "K-D365-TRIAD-BALANCED-ENTRY"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D366_BALANCED_ENTRY_COORDINATED_REPAIR/PROOFS.md",
    "evidence/validation/D366_BALANCED_ENTRY_COORDINATED_REPAIR/SYNTHESIS.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D366 separated balance and coordinated cross-bank comparison",
    "evidence/validation/D367_BALANCE_RESERVOIRS_CARRIER_TRANSPORT/D366_ACCEPTANCE.md",
    "evidence/validation/D366_BALANCED_ENTRY_COORDINATED_REPAIR/MATH_REVIEW.md",
    "evidence/validation/D366_BALANCED_ENTRY_COORDINATED_REPAIR/CLOSEOUT.md"
  ],
  "navigation": [
    "evidence/validation/D366_BALANCED_ENTRY_COORDINATED_REPAIR/OUTCOME.md",
    "evidence/validation/D366_BALANCED_ENTRY_COORDINATED_REPAIR/DECISION.md"
  ],
  "supersedes": []
}
```


## D367 balance reservoirs and separable carrier transport

D367 supplies universal parity-correct near-balance and exact balance under explicit actual reserve capacity and parity conditions. Signed tents decompose on separated support; a fixed balanced caterpillar family shows that a descending packet of disjoint physical swaps can have no nonincreasing component order. The derived M4 prefix connects the same named endpoints as the retained two-cycle prefix. D367 is separately Director-accepted at exact symbolic scope. All eight D366 computational results remain PROVISIONAL. [Acceptance](../evidence/validation/D368_DISTRIBUTED_GAPS_CORRECTION_PACKETS/D367_ACCEPTANCE.md). [Proofs](../evidence/validation/D367_BALANCE_RESERVOIRS_CARRIER_TRANSPORT/PROOFS.md) [Supply](../evidence/validation/D367_BALANCE_RESERVOIRS_CARRIER_TRANSPORT/SUPPLY.md) [Closeout](../evidence/validation/D367_BALANCE_RESERVOIRS_CARRIER_TRANSPORT/CLOSEOUT.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D367-BALANCE-RESERVOIRS-CARRIER-TRANSPORT",
  "title": "Parity-correct near-balance, actual balance reservoirs and separable carrier transport",
  "kind": "formulation",
  "status": "accepted",
  "investigations": [
    "D367"
  ],
  "aliases": [
    "parity-correct near-balance",
    "consecutive reservoir",
    "marked degree parity",
    "signed Monge tent",
    "overlap obstruction"
  ],
  "mechanism": "Independently bracket the original total by degree sorting, correct parity on actual adjacent ranks, or insert literal reserve slots into a retained scaffold. Track physical swaps through the second-integrated discrepancy.",
  "input": "An actual tree and actual reserve slots for the scoped exact-total suppliers. A supplied literal labeling and disjoint physical leaf positions for composition.",
  "topology": "Any finite tree for parity-correct near-balance. The splice and distributed reserve hypotheses apply to the same actual retained scaffold.",
  "domain": "Director-accepted exact symbolic results. D366 observations remain provisional.",
  "ports": "Disjoint named pendant positions and fixed actual hosts, with real labels used once.",
  "resources": "Original label alphabet, total, discrepancy and actual capacities.",
  "output": "Parity-correct near-balance, exact-total constructions on explicit reserve domains and exact physical composition rules.",
  "exclusion": "Separated numerical support does not establish carrier availability. A balanced descending overlap packet can have no nonincreasing component ordering. Universal compatible initialization and renewal remain open.",
  "dependencies": [
    "K-D365-TRIAD-BALANCED-ENTRY",
    "K-D366-BALANCED-ENTRY-COORDINATED-REPAIR"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D367_BALANCE_RESERVOIRS_CARRIER_TRANSPORT/PROOFS.md",
    "evidence/validation/D367_BALANCE_RESERVOIRS_CARRIER_TRANSPORT/SUPPLY.md",
    "evidence/validation/D367_BALANCE_RESERVOIRS_CARRIER_TRANSPORT/SYNTHESIS.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D367 balance reservoirs and separable carrier transport",
    "evidence/validation/D367_BALANCE_RESERVOIRS_CARRIER_TRANSPORT/MATH_REVIEW.md",
    "evidence/validation/D367_BALANCE_RESERVOIRS_CARRIER_TRANSPORT/CLOSEOUT.md"
  ],
  "navigation": [
    "evidence/validation/D367_BALANCE_RESERVOIRS_CARRIER_TRANSPORT/DECISION.md",
    "evidence/validation/D367_BALANCE_RESERVOIRS_CARRIER_TRANSPORT/RETAINED_SELECTION.json"
  ],
  "supersedes": []
}
```


## D368 distributed gaps and compatible correction packets

The source-bound D368 one-gap and capacity-DP rules exactly test scalar totals. The gap-transfer parity and shared-edge signed overlap laws exactly evaluate supplied frames and coupled moves. The seven-original comparison and all 50 checked-zero occurrences are PROVISIONAL. Matching scalar or full histogram data did not determine the retained actual U3 continuation menus. D368 is separately Director-accepted at exact symbolic scope. [Acceptance](../evidence/validation/D369_GAP_PARITY_FIBER_CONNECTIVITY/D368_ACCEPTANCE.md). [Proofs](../evidence/validation/D368_DISTRIBUTED_GAPS_CORRECTION_PACKETS/PROOFS.md) [Synthesis](../evidence/validation/D368_DISTRIBUTED_GAPS_CORRECTION_PACKETS/SYNTHESIS.md) [Outcome](../evidence/validation/D368_DISTRIBUTED_GAPS_CORRECTION_PACKETS/OUTCOME.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D368-DISTRIBUTED-GAPS-CORRECTION-PACKETS",
  "title": "Distributed exact-total gaps and named correction packet coupling",
  "kind": "formulation",
  "status": "accepted",
  "investigations": [
    "D368"
  ],
  "aliases": [
    "scalar capacity bitset",
    "rank-gap parity",
    "shared incidence overlap",
    "balanced correction packet",
    "renewable carrier"
  ],
  "mechanism": "Allocate actual label gaps under host capacities, then evaluate physical disjoint transpositions by actual affected-edge union and signed overlap.",
  "input": "Literal finite named tree, core ranks and actual original quotas; literal balanced placement for correction.",
  "topology": "Actual named originals retained; symbolic scalar and coupling tests apply at stated hypotheses.",
  "domain": "Exact conditional symbolic results with independently reviewed provisional seven-original comparison.",
  "ports": "Actual pendant hosts and named moved vertex pairs, including shared physical incidences.",
  "resources": "Original label and difference inventories, fixed actual capacities, exact total, integrated discrepancy.",
  "output": "Scalar reachability and named witnesses on supplied gap frames, exact pair balance and ramp factorization, retained comparison.",
  "exclusion": "Provisional U3 C57 nonfinding is strict-move and state specific. Universal compatible supply, closed renewal and A4 remain open.",
  "dependencies": [
    "K-D367-BALANCE-RESERVOIRS-CARRIER-TRANSPORT",
    "K-D366-BALANCED-ENTRY-COORDINATED-REPAIR"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D368_DISTRIBUTED_GAPS_CORRECTION_PACKETS/PROOFS.md",
    "evidence/validation/D368_DISTRIBUTED_GAPS_CORRECTION_PACKETS/SYNTHESIS.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D368 distributed gaps and compatible correction packets",
    "evidence/validation/D368_DISTRIBUTED_GAPS_CORRECTION_PACKETS/SYNTHESIS_REVIEW.md",
    "evidence/validation/D368_DISTRIBUTED_GAPS_CORRECTION_PACKETS/CLOSEOUT.md"
  ],
  "navigation": [
    "evidence/validation/D368_DISTRIBUTED_GAPS_CORRECTION_PACKETS/DECISION.md",
    "evidence/validation/D368_DISTRIBUTED_GAPS_CORRECTION_PACKETS/OUTCOME.md",
    "evidence/validation/D368_DISTRIBUTED_GAPS_CORRECTION_PACKETS/AUDIT_REVIEW.md"
  ],
  "supersedes": []
}
```


## D369 gap parity and named balanced-fiber connectivity

For all-even actual nonleaf degrees at s≡1,2 mod 4 every one-gap placement has wrong total parity. An adjacent-unit choice repairs parity on any supplied scaffold and gives exact total under proved hypotheses. A fixed named one-gap balanced fiber is connected by actual paired adjacent swaps and within-side permutations. The canonical subset can exclude every graceful pool even at a positive odd coefficient. These are Director-accepted exact symbolic results. [Separate acceptance](../evidence/validation/D370_EXCEPTIONAL_LABEL_NONVANISHING/D369_ACCEPTANCE.md). All D368 numerical observations retain their provisional scope. [Proofs](../evidence/validation/D369_GAP_PARITY_FIBER_CONNECTIVITY/PROOFS.md) [Independent supply and separations](../evidence/validation/D369_GAP_PARITY_FIBER_CONNECTIVITY/SUPPLY.md) [Closeout](../evidence/validation/D369_GAP_PARITY_FIBER_CONNECTIVITY/CLOSEOUT.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D369-GAP-PARITY-FIBER-CONNECTIVITY",
  "title": "Gap parity, adjacent-unit selection and named balanced-fiber connectivity",
  "kind": "formulation",
  "status": "accepted",
  "investigations": [
    "D369"
  ],
  "aliases": [
    "one-gap parity obstruction",
    "adjacent-unit two-gap selector",
    "balanced-fiber connectivity",
    "lower-subset smoothing",
    "canonical spectral obstruction"
  ],
  "mechanism": "Use actual even original degrees to track gap parity and shifted conditional progressions, then connect exact-total label pools through actual paired adjacent swaps.",
  "input": "Literal actual core, host quotas and gap scaffold or an independently chosen core on a stated supply domain.",
  "topology": "Actual finite lobsters, with exact scoped independent suppliers and symbolic caterpillar control families.",
  "domain": "Independent symbolic review completed; separate Director disposition pending.",
  "ports": "Actual lower/upper pendant owners, exceptional host, named slots and actual core incidences.",
  "resources": "Original label alphabet, total weight, quota color and actual full spectrum.",
  "output": "Exact structural obstruction, parity and total selectors, quantitative balanced-fiber paths, scoped named spectrum and fixed-frame separations.",
  "exclusion": "Balance and canonical subset connectivity do not imply spectral feasibility or oddness. A4 remains open on fixed R0.",
  "dependencies": [
    "K-D368-DISTRIBUTED-GAPS-CORRECTION-PACKETS",
    "K-D367-BALANCE-RESERVOIRS-CARRIER-TRANSPORT"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D369_GAP_PARITY_FIBER_CONNECTIVITY/PROOFS.md",
    "evidence/validation/D369_GAP_PARITY_FIBER_CONNECTIVITY/SUPPLY.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D369 gap parity and named balanced-fiber connectivity",
    "evidence/validation/D369_GAP_PARITY_FIBER_CONNECTIVITY/MATH_REVIEW.md",
    "evidence/validation/D369_GAP_PARITY_FIBER_CONNECTIVITY/CLOSEOUT.md"
  ],
  "navigation": [
    "evidence/validation/D369_GAP_PARITY_FIBER_CONNECTIVITY/SYNTHESIS.md",
    "evidence/validation/D369_GAP_PARITY_FIBER_CONNECTIVITY/DECISION.md"
  ],
  "supersedes": []
}
```


## D370 exceptional-label spectral nonvanishing

D370 gives exact scalar progression unions with a singleton gap, named exceptional-host coefficient conditioning, exact parity load and debit, and an odd-distance parity law for all-even nonleaf cores in the obstructed orders. In the six-original fixed comparison, 41 frames are odd, 30 positive-even and 64 zero at PROVISIONAL scope. All four E originals have odd positives in both singleton lanes. Necessary screen success is not sufficient. D370 is separately Director-accepted at exact symbolic scope. [Acceptance](../evidence/validation/D371_JOINT_MOMENT_BINARY_SPECTRA/D370_ACCEPTANCE.md). [Primary mathematics](../evidence/validation/D370_EXCEPTIONAL_LABEL_NONVANISHING/PROOFS.md) [Synthesis](../evidence/validation/D370_EXCEPTIONAL_LABEL_NONVANISHING/SYNTHESIS.md) [Closeout](../evidence/validation/D370_EXCEPTIONAL_LABEL_NONVANISHING/CLOSEOUT.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D370-EXCEPTIONAL-LABEL-NONVANISHING",
  "title": "Exceptional-label scalar and spectral conditioning",
  "kind": "formulation",
  "status": "accepted",
  "investigations": [
    "D370"
  ],
  "aliases": [
    "exceptional label",
    "conditioned parity debit",
    "odd cut distance",
    "named host-pool coefficient",
    "singleton gap"
  ],
  "mechanism": "Move a single reserve label between actual cuts and condition its assigned host in exact scalar progressions and physical host-pool counts.",
  "input": "Actual named original with independently obtained core scaffold and real quotas.",
  "topology": "Named actual core/gap frames with exact supplied-frame hypotheses.",
  "domain": "Independently reviewed arithmetic and bounded six-original PROVISIONAL comparison.",
  "ports": "Actual exceptional label, named physical host and residual colored slots.",
  "resources": "Original labels, required differences, actual quotas and coefficient parity.",
  "output": "Exact scalar union and parity debit, counted provisional fixed panels and exact scoped obstructions.",
  "exclusion": "Global screens may pass with zero actual allocation, and positive counts may be even. No independent universal selection or A4 closure follows.",
  "dependencies": [
    "K-D369-GAP-PARITY-FIBER-CONNECTIVITY",
    "K-D368-DISTRIBUTED-GAPS-CORRECTION-PACKETS"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D370_EXCEPTIONAL_LABEL_NONVANISHING/PROOFS.md",
    "evidence/validation/D370_EXCEPTIONAL_LABEL_NONVANISHING/SYNTHESIS.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D370 exceptional-label spectral nonvanishing",
    "evidence/validation/D370_EXCEPTIONAL_LABEL_NONVANISHING/MATH_REVIEW.md",
    "evidence/validation/D370_EXCEPTIONAL_LABEL_NONVANISHING/CLOSEOUT.md"
  ],
  "navigation": [
    "evidence/validation/D370_EXCEPTIONAL_LABEL_NONVANISHING/OUTCOME.md",
    "evidence/validation/D370_EXCEPTIONAL_LABEL_NONVANISHING/DECISION.md",
    "evidence/validation/D370_EXCEPTIONAL_LABEL_NONVANISHING/AUDIT_REVIEW.md"
  ],
  "supersedes": []
}
```


## D371 joint-moment pinning and binary spectral factorization

D371 independently reviewed exact joint moments, conditional extrema, binary row support with shared quotas, holey two-host factorization, antitone largest-first forcing and a scoped moving alpha port. A4 remains open. Nine specified D370 frames were read at their original PROVISIONAL scope. D371 is separately Director-accepted at exact symbolic scope. [Acceptance](../evidence/validation/D372_QUOTA_SUPPORTED_GEOMETRY/D371_ACCEPTANCE.md). [Primary proofs](../evidence/validation/D371_JOINT_MOMENT_BINARY_SPECTRA/PROOFS.md) [Independent supply](../evidence/validation/D371_JOINT_MOMENT_BINARY_SPECTRA/SUPPLY.md) [Closeout](../evidence/validation/D371_JOINT_MOMENT_BINARY_SPECTRA/CLOSEOUT.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D371-JOINT-MOMENT-BINARY-SPECTRA",
  "title": "Joint-moment pinning and binary spectral factorization",
  "kind": "formulation",
  "status": "accepted",
  "investigations": [
    "D371"
  ],
  "aliases": [
    "joint moments",
    "binary support",
    "antitone forcing",
    "spectral cycle factors",
    "moving alpha port"
  ],
  "mechanism": "Couple physical side sums and host-coordinate moments, then count difference-graph component choices with exact shared quotas.",
  "input": "Admissible named actual core frame with literal residual resources.",
  "topology": "Conditioned exterior hosts for moment formulas, binary row support for graph factors, scoped independent antitone suppliers.",
  "domain": "Exact reviewed conditional rules and independent suppliers only at their proved inputs.",
  "ports": "Actual labels, distinct differences, literal host endpoints and movement port.",
  "resources": "Named remaining quotas, actual eligible triples and exact integer pool count.",
  "output": "Exact moment tests, literal factorization and quota extraction, antitone forcing and scoped odd-fiber supply.",
  "exclusion": "The architecture does not independently select universal compatible geometry throughout R₀.",
  "dependencies": [
    "K-D370-EXCEPTIONAL-LABEL-NONVANISHING",
    "K-D369-GAP-PARITY-FIBER-CONNECTIVITY"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D371_JOINT_MOMENT_BINARY_SPECTRA/PROOFS.md",
    "evidence/validation/D371_JOINT_MOMENT_BINARY_SPECTRA/SUPPLY.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D371 joint-moment pinning and binary spectral factorization",
    "evidence/validation/D371_JOINT_MOMENT_BINARY_SPECTRA/MATH_REVIEW.md",
    "evidence/validation/D371_JOINT_MOMENT_BINARY_SPECTRA/CLOSEOUT.md"
  ],
  "navigation": [
    "evidence/validation/D371_JOINT_MOMENT_BINARY_SPECTRA/SYNTHESIS.md",
    "evidence/validation/D371_JOINT_MOMENT_BINARY_SPECTRA/DECISION.md",
    "evidence/validation/D371_JOINT_MOMENT_BINARY_SPECTRA/CUSTODY_REVIEW.md"
  ],
  "supersedes": []
}
```


## D372 independent geometry and quota-supported reduction

D372 completed one bounded Discovery panel and separate reviews. Candidate symbolic results are count-preserving literal quota saturation and projected alternating SCC support, actual adjacent-gap transfers, and shared-host residual factorization. The 50 selected full counts and ten matched pairs remain PROVISIONAL. A4 stays open at the original fixed D358 residual. D372 is separately Director-accepted at exact symbolic scope. [Acceptance](../evidence/validation/D373_REFLECTED_CUT_EXPANSION/D372_ACCEPTANCE.md). [Proofs](../evidence/validation/D372_QUOTA_SUPPORTED_GEOMETRY/PROOFS.md) [Synthesis](../evidence/validation/D372_QUOTA_SUPPORTED_GEOMETRY/SYNTHESIS.md) [Closeout](../evidence/validation/D372_QUOTA_SUPPORTED_GEOMETRY/CLOSEOUT.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D372-QUOTA-SUPPORTED-GEOMETRY",
  "title": "Independent geometry and quota-supported spectral reduction",
  "kind": "formulation",
  "status": "accepted",
  "investigations": [
    "D372"
  ],
  "aliases": [
    "quota saturation",
    "SCC matching support",
    "adjacent unit gap transfer",
    "shared switch vectors",
    "independent gap frames"
  ],
  "mechanism": "Preserve actual allocations through literal debits, host saturation and projected matching support, then compare independent adjacent geometry before exact counts.",
  "input": "Original-bound geometric frame, actual indexed residual labels and difference inventory, and named host quotas.",
  "topology": "Six diagnostic actual lobster originals in Discovery; symbolic reduction applies to finite supplied physical triple inputs.",
  "domain": "Independently reviewed physical triple and matching-support lemmas and provisional registered panels.",
  "ports": "Actual host coordinates, literal pendant incidences, independent core ranks and gap vectors.",
  "resources": "Original labels, differences, physical host quotas, and shared cycle receipt polynomials.",
  "output": "Exact conditional reductions, support classifications and original-bound retained witnesses.",
  "exclusion": "No complete independent geometry rule, certification, A4 closure or ordinary-domain expansion.",
  "dependencies": [
    "K-D371-JOINT-MOMENT-BINARY-SPECTRA",
    "K-D370-EXCEPTIONAL-LABEL-NONVANISHING"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D372_QUOTA_SUPPORTED_GEOMETRY/PROOFS.md",
    "evidence/validation/D372_QUOTA_SUPPORTED_GEOMETRY/SYNTHESIS.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D372 independent geometry and quota-supported reduction",
    "evidence/validation/D372_QUOTA_SUPPORTED_GEOMETRY/SYNTHESIS_REVIEW.md",
    "evidence/validation/D372_QUOTA_SUPPORTED_GEOMETRY/CLOSEOUT.md"
  ],
  "navigation": [
    "evidence/validation/D372_QUOTA_SUPPORTED_GEOMETRY/DECISION.md",
    "evidence/validation/D372_QUOTA_SUPPORTED_GEOMETRY/AUDIT_REVIEW.md",
    "evidence/validation/D372_QUOTA_SUPPORTED_GEOMETRY/REGISTRATION.md"
  ],
  "supersedes": []
}
```


## D373 reflection folding and independent cut expansion

D373 gives exact four-host binomial and general reflected fixed-word parity, a sharp six-edge D290 guarantee for the stated penultimate cut, and scoped independently supplied full-core odd allocations with three junctions and unbounded heterogeneous anchor quotas. The wider adaptive composition gives ordinary witnesses. No strict ordinary-union expansion or A4 closure is claimed. The four selected D372 records retain their PROVISIONAL counts. D373 is separately Director-accepted at exact symbolic scope. [Acceptance](../evidence/validation/D374_MONOTONE_BLOCK_SELECTION/D373_ACCEPTANCE.md). [Proofs](../evidence/validation/D373_REFLECTED_CUT_EXPANSION/PROOFS.md) [Supply](../evidence/validation/D373_REFLECTED_CUT_EXPANSION/SUPPLY.md) [Closeout](../evidence/validation/D373_REFLECTED_CUT_EXPANSION/CLOSEOUT.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D373-REFLECTED-CUT-EXPANSION",
  "title": "Reflected parity and independent cut expansion",
  "kind": "formulation",
  "status": "accepted",
  "investigations": [
    "D373"
  ],
  "aliases": [
    "four-host block",
    "reflection folded coefficient",
    "independent D290 cut",
    "heterogeneous auxiliary widths",
    "three-junction odd fibers"
  ],
  "mechanism": "Fold physical resource and host reflections to factor parity, and construct independent D290 band inventories with exact forced debits.",
  "input": "Actual named caterpillar base or a reflected literal residual with compatible physical quotas.",
  "topology": "Exact independent branched family with three junctions, general conditional literal quotient, and bounded single-quartet structural scope.",
  "domain": "Independently reviewed symbolic four-host, reflected quotient, ordinary augmentation and full-core supplier under stated guards.",
  "ports": "Actual reflected host identities, exact cut thresholds, enlarged labels and actual auxiliary anchors.",
  "resources": "Named old edge spectrum, free labels, difference bands, physical quotas and shared load coefficients.",
  "output": "Exact binomial or fixed-word parity and independently supplied full-core odd frames on the proved family.",
  "exclusion": "Fixed-base earlier-width interference, and seven-core-leaf obstruction for the mixed single-quartet route. A4 remains open.",
  "dependencies": [
    "K-D372-QUOTA-SUPPORTED-GEOMETRY",
    "K-D371-JOINT-MOMENT-BINARY-SPECTRA"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D373_REFLECTED_CUT_EXPANSION/PROOFS.md",
    "evidence/validation/D373_REFLECTED_CUT_EXPANSION/SUPPLY.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D373 reflection folding and independent cut expansion",
    "evidence/validation/D373_REFLECTED_CUT_EXPANSION/MATH_REVIEW.md",
    "evidence/validation/D373_REFLECTED_CUT_EXPANSION/CLOSEOUT.md"
  ],
  "navigation": [
    "evidence/validation/D373_REFLECTED_CUT_EXPANSION/RETAINED_SYNTHESIS.md",
    "evidence/validation/D373_REFLECTED_CUT_EXPANSION/DECISION.md",
    "evidence/validation/D373_REFLECTED_CUT_EXPANSION/CUSTODY_REVIEW.md"
  ],
  "supersedes": []
}
```


## D374 arbitrary-quota monotone blocks and inverse selection

D374 independently reviewed exact same-side monotone block formulas and unit full-core supply on an explicit family with unbounded heterogeneous physical junctions. Exact given-original affine and cumulative selection is supported at its stated input scope. Unit subdivided stars refute the specified nested whole-band architecture, with an exact same-frame odd cross-band bypass. A4 remains open. D374 is separately Director-accepted at exact symbolic scope. [Acceptance](../evidence/validation/D375_CROSS_BAND_CIRCULATION/D374_ACCEPTANCE.md). [Proofs](../evidence/validation/D374_MONOTONE_BLOCK_SELECTION/PROOFS.md) [Inverse selection](../evidence/validation/D374_MONOTONE_BLOCK_SELECTION/INVERSE.md) [Closeout](../evidence/validation/D374_MONOTONE_BLOCK_SELECTION/CLOSEOUT.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D374-MONOTONE-BLOCK-SELECTION",
  "title": "Arbitrary-quota monotone blocks and inverse structural selection",
  "kind": "formulation",
  "status": "accepted",
  "investigations": [
    "D374"
  ],
  "aliases": [
    "same-side monotone block",
    "cumulative auxiliary selector",
    "arbitrary core junctions",
    "nested whole-band obstruction",
    "shared quota isolation"
  ],
  "mechanism": "Use exact monotone host coordinates with forced physical receipts and ordered inverse quota allocation on independently swept bases.",
  "input": "Given actual named original and its nonleaf core, or an exact consecutive physical block with actual quotas.",
  "topology": "Full-core heterogeneous supplier with unbounded junction count; given-original cumulative selector under precise anchor guards; subdivided-star architecture obstruction.",
  "domain": "Independently reviewed symbolic results at exact conditional or constructive scopes.",
  "ports": "Actual named base leaves, physical receiving hosts, nested cut thresholds and saturated auxiliary slots.",
  "resources": "Actual original labels, weights, whole bands, actual named quotas and joint host coefficient.",
  "output": "Exact unit block and full-core cases, explicit inverse elimination and cumulative cut selection, and literal cross-band bypass.",
  "exclusion": "Specified nested whole-band mixture fails on unit subdivided stars. No universal selection or A4 closure.",
  "dependencies": [
    "K-D373-REFLECTED-CUT-EXPANSION",
    "K-D372-QUOTA-SUPPORTED-GEOMETRY"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D374_MONOTONE_BLOCK_SELECTION/PROOFS.md",
    "evidence/validation/D374_MONOTONE_BLOCK_SELECTION/SUPPLY.md",
    "evidence/validation/D374_MONOTONE_BLOCK_SELECTION/INVERSE.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D374 arbitrary-quota monotone blocks and inverse selection",
    "evidence/validation/D374_MONOTONE_BLOCK_SELECTION/MATH_REVIEW.md",
    "evidence/validation/D374_MONOTONE_BLOCK_SELECTION/CLOSEOUT.md"
  ],
  "navigation": [
    "evidence/validation/D374_MONOTONE_BLOCK_SELECTION/SEPARATION.md",
    "evidence/validation/D374_MONOTONE_BLOCK_SELECTION/DECISION.md",
    "evidence/validation/D374_MONOTONE_BLOCK_SELECTION/CUSTODY_REVIEW.md"
  ],
  "supersedes": []
}
```


## D375 cross-band circulation and independent geometry

D375 proves unbounded cycles on the fixed D374 unit-star frames, exact crossing-graded quota coefficients and balanced band circulation on supplied nested geometry. Six bounded original jobs sealed and all numerical outcomes remain PROVISIONAL. Shared host loads distinguish matched frames with the same geometry and own-band projection. Independent selection remains open throughout original R₀. D375 is separately Director-accepted at exact symbolic scope. [Separate acceptance](../evidence/validation/D376_QUOTA_TRANSFER_CUT_SELECTION/D375_ACCEPTANCE.md). [Proofs](../evidence/validation/D375_CROSS_BAND_CIRCULATION/PROOFS.md) · [Synthesis](../evidence/validation/D375_CROSS_BAND_CIRCULATION/SYNTHESIS.md) · [Closeout](../evidence/validation/D375_CROSS_BAND_CIRCULATION/CLOSEOUT.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D375-CROSS-BAND-CIRCULATION",
  "title": "Cross-band circulation and crossing-graded quota coefficients",
  "kind": "formulation",
  "status": "accepted",
  "investigations": [
    "D375"
  ],
  "aliases": [
    "signed doubling on fixed star frames",
    "crossing-graded quota polynomial",
    "own-band projection",
    "actual used-band circulation"
  ],
  "mechanism": "Count exact physical quota words by crossing grade and derive circulation from offset-matched label and difference slots.",
  "input": "An actual named original, independent base ranks, bounded cut widths, and literal residual resources and quota debits.",
  "topology": "Exact fixed-frame unit-star cycle theorem and general nested supplied-frame coefficient; given-original geometry remains open.",
  "domain": "Independently reviewed symbolic Development and a bounded six-original provisional comparison pending Director C01/S04.",
  "ports": "Actual core hosts, literal eligible triples and declared numerical band slots.",
  "resources": "Exact named quotas, original labels, differences and crossing-layer grades.",
  "output": "Graded integer count, characteristic-two coefficient, and band circulation with exact fixed-frame cycle arithmetic.",
  "exclusion": "Own-band projection, SCC size, and slot-cycle length alone give no universal selector; no residual supplier or certified exhaustion.",
  "dependencies": [
    "K-D374-MONOTONE-BLOCK-SELECTION",
    "K-D372-QUOTA-SUPPORTED-GEOMETRY"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D375_CROSS_BAND_CIRCULATION/PROOFS.md",
    "evidence/validation/D375_CROSS_BAND_CIRCULATION/SYNTHESIS.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D375 cross-band circulation and independent geometry",
    "evidence/validation/D375_CROSS_BAND_CIRCULATION/MATH_REVIEW.md",
    "evidence/validation/D376_QUOTA_TRANSFER_CUT_SELECTION/D375_ACCEPTANCE.md",
    "evidence/validation/D375_CROSS_BAND_CIRCULATION/CLOSEOUT.md"
  ],
  "navigation": [
    "evidence/validation/D375_CROSS_BAND_CIRCULATION/DECISION.md",
    "evidence/validation/D375_CROSS_BAND_CIRCULATION/AUDIT_REVIEW.md"
  ],
  "supersedes": []
}
```


## D376 quota-transfer circuits and cut-minor selection

D376 proves shared-host cut-minor and quota truncation identities, the exact fixed B1/B2 polynomial contrast and a guaranteed-anchor-only paired-cut obstruction. Independent uniform-frame quota paths select compatible given originals under exact prefix guards. A single adjacent unit transfer gives full oddness under its stated hypotheses. A4 remains open and all D375 numerical data remain PROVISIONAL. D376 is separately Director-accepted at exact symbolic scope. [Separate acceptance](../evidence/validation/D377_MODULAR_QUOTA_SELECTION/D376_ACCEPTANCE.md). [Proofs](../evidence/validation/D376_QUOTA_TRANSFER_CUT_SELECTION/PROOFS.md) · [Synthesis](../evidence/validation/D376_QUOTA_TRANSFER_CUT_SELECTION/SYNTHESIS.md) · [Supply](../evidence/validation/D376_QUOTA_TRANSFER_CUT_SELECTION/SUPPLY.md) · [Closeout](../evidence/validation/D376_QUOTA_TRANSFER_CUT_SELECTION/CLOSEOUT.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D376-QUOTA-TRANSFER-CUT-SELECTION",
  "title": "Quota-aware cut minors and physical quota-transfer selection",
  "kind": "formulation",
  "status": "accepted",
  "investigations": [
    "D376"
  ],
  "aliases": [
    "balanced cut minors",
    "quota-truncated minor expansion",
    "compensating host receipts",
    "guaranteed-anchor obstruction",
    "uniform-frame quota prefix paths"
  ],
  "mechanism": "Factor literal colored words by balanced cut sets, and select restricted target quotas through physical equal-distance receipt paths.",
  "input": "A given named original with its actual core and independently swept endpoint-debit base; exact residual quotas and resources.",
  "topology": "General supplied-frame cut identity, an actual guaranteed-anchor menu obstruction, and a restricted independently recognized uniform-rank receipt domain.",
  "domain": "Independently reviewed symbolic Development pending Director C01/S04; no new Discovery.",
  "ports": "Actual physical host identities, cut-anchor sides, and a literal donor-to-recipient rank path.",
  "resources": "Original labels, differences, named quotas, exact cut grades and shared host variables.",
  "output": "Exact graded minors, fixed-frame quota contrast, restricted ordinary supplier and guarded full oddness.",
  "exclusion": "Guaranteed-anchor-only reflected band pairs strand a positive-quota core leaf; no universal selector, A4 closure or promotion.",
  "dependencies": [
    "K-D375-CROSS-BAND-CIRCULATION",
    "K-D374-MONOTONE-BLOCK-SELECTION"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D376_QUOTA_TRANSFER_CUT_SELECTION/PROOFS.md",
    "evidence/validation/D376_QUOTA_TRANSFER_CUT_SELECTION/SYNTHESIS.md",
    "evidence/validation/D376_QUOTA_TRANSFER_CUT_SELECTION/SUPPLY.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D376 quota-transfer circuits and cut-minor selection",
    "evidence/validation/D376_QUOTA_TRANSFER_CUT_SELECTION/MATH_REVIEW.md",
    "evidence/validation/D377_MODULAR_QUOTA_SELECTION/D376_ACCEPTANCE.md",
    "evidence/validation/D376_QUOTA_TRANSFER_CUT_SELECTION/CLOSEOUT.md"
  ],
  "navigation": [
    "evidence/validation/D376_QUOTA_TRANSFER_CUT_SELECTION/DECISION.md",
    "evidence/validation/D376_QUOTA_TRANSFER_CUT_SELECTION/CUSTODY_REVIEW.md"
  ],
  "supersedes": []
}
```


## D377 modular factorization and adaptive receipt selection

D377 proves the exact paired/self residue polynomial, characteristic-two quota reduction and uniform-stride divisibility obstruction with forced exterior receipts. The one independently audited comparison sealed ten cases, counted 138 panel frames and retained widened W positives. All numerical results remain PROVISIONAL. A4 remains open throughout the original fixed D358 residual. D377 is separately Director-accepted at its exact symbolic scope. [Acceptance](../evidence/validation/D378_NONUNIFORM_FINITE_DEFECT_TRANSPORT/D377_ACCEPTANCE.md). [Proofs](../evidence/validation/D377_MODULAR_QUOTA_SELECTION/PROOFS.md) · [Synthesis](../evidence/validation/D377_MODULAR_QUOTA_SELECTION/SYNTHESIS.md) · [Closeout](../evidence/validation/D377_MODULAR_QUOTA_SELECTION/CLOSEOUT.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D377-MODULAR-QUOTA-SELECTION",
  "title": "Modular quota factorization and adaptive receipt selection",
  "kind": "formulation",
  "status": "accepted",
  "investigations": [
    "D377"
  ],
  "aliases": [
    "paired residue determinant",
    "modular quota Frobenius",
    "widened paired-receipt lane",
    "uniform stride obstruction",
    "non-guaranteed auxiliary receipts"
  ],
  "mechanism": "Factor actual quota-word polynomials by unsigned residue pair, and compare matched independent nested/non-nested representations under literal receipt restrictions.",
  "input": "A given actual original and its independently placed nonleaf core, with actual full quotas and paired or nonuniform literal inventories.",
  "topology": "Uniform-stride parity reduction over arbitrary core ranks with exact quota divisibility and scoped ordinary lifting; bounded independent geometry/receipt comparison.",
  "domain": "Independently reviewed symbolic Development and a ten-original provisional comparison pending Director C01 and full S04.",
  "ports": "Actual core hosts, guaranteed anchors, band reflection receivers and named auxiliary receipts.",
  "resources": "Full label and difference alphabets, shared physical quota variables, band grades and exact predebit quotas.",
  "output": "Exact modular parity and scoped reconstruction, plus bounded W/O/G, unmatched comparator and reference frames.",
  "exclusion": "Uniform obstruction is architecture-specific. Full independent odd supply and A4 remain open; numerical work is PROVISIONAL.",
  "dependencies": [
    "K-D376-QUOTA-TRANSFER-CUT-SELECTION",
    "K-D375-CROSS-BAND-CIRCULATION"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D377_MODULAR_QUOTA_SELECTION/PROOFS.md",
    "evidence/validation/D377_MODULAR_QUOTA_SELECTION/SYNTHESIS.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D377 modular factorization and adaptive receipt selection",
    "evidence/validation/D377_MODULAR_QUOTA_SELECTION/MATH_REVIEW.md",
    "evidence/validation/D378_NONUNIFORM_FINITE_DEFECT_TRANSPORT/D377_ACCEPTANCE.md",
    "evidence/validation/D377_MODULAR_QUOTA_SELECTION/CLOSEOUT.md"
  ],
  "navigation": [
    "evidence/validation/D377_MODULAR_QUOTA_SELECTION/DECISION.md",
    "evidence/validation/D377_MODULAR_QUOTA_SELECTION/AUDIT_REVIEW.md"
  ],
  "supersedes": []
}
```


## D378 nonuniform spectral-cut transport and finite defects

**Director ACCEPTED** at the exact symbolic scope stated in the [separate D378 disposition](../evidence/validation/D379_SYMMETRIC_COMPRESSION_ORDINARY_BYPASS/D378_ACCEPTANCE.md). Historical PROVISIONAL evidence retains its classification.

D378 proves guarded interior and mirrored exact spectral-cut transport, a shared-quota finite binomial expansion with eventual parity period, and a sharper ordinary positivity representative. Fully independent given-original supply applies to the stated two-variable B template. Exact C moment/spectral elimination and arbitrary-hole slack localization identify a further selection interface. These are separately reviewed symbolic claims pending Director C01/S04. Earlier computations remain PROVISIONAL. [Proofs](../evidence/validation/D378_NONUNIFORM_FINITE_DEFECT_TRANSPORT/PROOFS.md) · [Synthesis](../evidence/validation/D378_NONUNIFORM_FINITE_DEFECT_TRANSPORT/SYNTHESIS.md) · [Supply](../evidence/validation/D378_NONUNIFORM_FINITE_DEFECT_TRANSPORT/SUPPLY.md) · [Closeout](../evidence/validation/D378_NONUNIFORM_FINITE_DEFECT_TRANSPORT/CLOSEOUT.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D378-NONUNIFORM-FINITE-DEFECT-TRANSPORT",
  "title": "Nonuniform spectral-cut transport and finite-defect magnitude reduction",
  "kind": "formulation",
  "status": "pending",
  "investigations": [
    "D378"
  ],
  "aliases": [
    "interior spectral-cut expansion",
    "finite-defect parity period",
    "bounded balanced load",
    "sparse moment slack",
    "independent two-host growth"
  ],
  "mechanism": "Split exact resource bands with shared physical quotas, count bounded displaced slots by normalized colored cycles, and use sparse moment slack on fixed-sign supplies.",
  "input": "A given actual original and independently normalized named endpoint-debit frame, actual crossed spectral suffix, and guarded receiver and quotas.",
  "topology": "General framed interior/mirror expansion, independently recognized two-variable B template, and exact moment localization on retained holes.",
  "domain": "Separately reviewed symbolic Development pending Director C01/S04; no new computation.",
  "ports": "Actual named receiver, crossed core incidences, designated zero receipt, fixed physical host coordinates and sparse moment signs.",
  "resources": "Full label/difference inventories, actual quota exponents, finite non-U receipts and polynomial placement counts.",
  "output": "Count-preserving special growth, binomial finite reduction and parity period, with a sharper ordinary bound.",
  "exclusion": "General given-original geometry and full odd supply across R₀ remain open; predecessor numerical classifications stay PROVISIONAL.",
  "dependencies": [
    "K-D377-MODULAR-QUOTA-SELECTION",
    "K-D376-QUOTA-TRANSFER-CUT-SELECTION"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D378_NONUNIFORM_FINITE_DEFECT_TRANSPORT/PROOFS.md",
    "evidence/validation/D378_NONUNIFORM_FINITE_DEFECT_TRANSPORT/SYNTHESIS.md",
    "evidence/validation/D378_NONUNIFORM_FINITE_DEFECT_TRANSPORT/SUPPLY.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D378 nonuniform spectral-cut transport and finite defects",
    "evidence/validation/D378_NONUNIFORM_FINITE_DEFECT_TRANSPORT/MATH_REVIEW.md",
    "evidence/validation/D378_NONUNIFORM_FINITE_DEFECT_TRANSPORT/CLOSEOUT.md"
  ],
  "navigation": [
    "evidence/validation/D378_NONUNIFORM_FINITE_DEFECT_TRANSPORT/DECISION.md",
    "evidence/validation/D378_NONUNIFORM_FINITE_DEFECT_TRANSPORT/CUSTODY_REVIEW.md"
  ],
  "supersedes": []
}
```

## D379 symmetric compression and ordinary positivity

**Director ACCEPTED** at the [separately published symbolic scope](../evidence/validation/D380_TWO_RECEIVER_REFLECTED_TRANSFER/D379_ACCEPTANCE.md). All numerical classifications remain PROVISIONAL.

Independently reviewed symbolic Development gives period-two positivity at L≥8(m+1)(K+2) for the stated supplied cut frame and single receiving host, even without terminal-suffix or separated-band conditions. Literal named reconstruction, both orientations, and a fixed-frame period-two sharpness example are established. The single eight-original comparison reported 868 target counts and checked 82 positive target witnesses. All numerical outcomes are PROVISIONAL, with Director C01/S04 pending. [Proof](../evidence/validation/D379_SYMMETRIC_COMPRESSION_ORDINARY_BYPASS/PROOFS.md) · [Synthesis](../evidence/validation/D379_SYMMETRIC_COMPRESSION_ORDINARY_BYPASS/SYNTHESIS.md) · [Independent retained audit](../evidence/validation/D379_SYMMETRIC_COMPRESSION_ORDINARY_BYPASS/AUDIT_REVIEW.md)

## D380 opposite-side two-receiver positivity and reflected transfer

**Director ACCEPTED** at the [separately published symbolic scope](../evidence/validation/D381_QUOTA_FIRST_ARITHMETIC_TRACK_GEOMETRY/D380_ACCEPTANCE.md). Earlier numerical classifications remain PROVISIONAL.

Independent symbolic reviews pass the two-coordinate ordinary positivity reduction with H=8(m+1)(K+2) on a supplied cut frame, exact one-host reflected transfer and conservative disjoint multi-host pair packing. The given-original B template admits transferred interior quotas in the stated exact domain plus independent p4 endpoint growth. The two designated D frames have symbolic source exclusions and constructive target branches. D380 ran zero science. All predecessor Discovery counts stay PROVISIONAL. Director C01 and full D378–D380 S04 are pending. [Proof](../evidence/validation/D380_TWO_RECEIVER_REFLECTED_TRANSFER/PROOFS.md) · [Supplier](../evidence/validation/D380_TWO_RECEIVER_REFLECTED_TRANSFER/SUPPLY.md) · [Compact synthesis](../evidence/validation/D380_TWO_RECEIVER_REFLECTED_TRANSFER/SYNTHESIS.md)

## D381 quota-first arithmetic tracks and inverse geometry

**Director ACCEPTED** at the [separately published symbolic scope](../evidence/validation/D382_FULL_SPECTRUM_ROOTED_PARENT_BLOCKS/D381_ACCEPTANCE.md). All D381 numerical classifications remain PROVISIONAL.

Separate mathematical review verifies the actual quota-flow criterion for prescribed rank pairings, exact signed hole-cell compression and effective fixed-schema Presburger inverse reconstruction. D360 gives bounded-track path-core supply on its existing accepted domain. Six admitted Discovery originals retained eight checked track witnesses and five matched unrestricted witnesses at jointly track-negative frames. All computational evidence is PROVISIONAL. [Primary proofs](../evidence/validation/D381_QUOTA_FIRST_ARITHMETIC_TRACK_GEOMETRY/PROOFS.md) · [Exact mechanisms](../evidence/validation/D381_QUOTA_FIRST_ARITHMETIC_TRACK_GEOMETRY/SYNTHESIS.md) · [Independent audit](../evidence/validation/D381_QUOTA_FIRST_ARITHMETIC_TRACK_GEOMETRY/AUDIT_REVIEW.md)

## D382 full-spectrum parent blocks and independent recursive selection

Independently reviewed symbolic Development establishes the exact full-spectrum rooted parent-block equivalence and named reconstruction, quota-prefix and fixed-stride Presburger compatibility, the 4k²J+k−1 conversion from feasible D381 tracks, and an independent recursive reflected-promotion supplier with at most 2k−1 consecutive signed blocks on its exact child-order capacity domain. The residue obstruction is scoped to a single consecutive parent block. The Director ACCEPTED the [exact symbolic scope](../evidence/validation/D383_COORDINATED_SPECTRAL_DEFECT_CANCELLATION/D382_ACCEPTANCE.md). D381 Discovery remains PROVISIONAL. [Proofs](../evidence/validation/D382_FULL_SPECTRUM_ROOTED_PARENT_BLOCKS/PROOFS.md) · [Selector](../evidence/validation/D382_FULL_SPECTRUM_ROOTED_PARENT_BLOCKS/SELECTOR.md) · [Retained synthesis](../evidence/validation/D382_FULL_SPECTRUM_ROOTED_PARENT_BLOCKS/SYNTHESIS.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D382-ROOTED-PARENT-BLOCKS",
  "title": "Full-spectrum rooted parent blocks and recursive quota selection",
  "kind": "formulation",
  "status": "accepted",
  "investigations": [
    "D382"
  ],
  "aliases": [
    "rooted child counts",
    "parent-block prefix geometry",
    "recursive reflection reservoirs",
    "terminal core promotion",
    "original-only quota deadlines"
  ],
  "mechanism": "Partition both complete alphabets into signed physical-parent blocks. Independently allocate consecutive distance pools and reflected terminal promotions under exact quota deadlines.",
  "input": "Actual named nonleaf caterpillar core, its actual pendant quotas and core edges. Generic block and track conversion also uses a supplied feasible schema.",
  "topology": "Any actual caterpillar-core shape on the exact recursive capacity domain; endpoint-rooted path cores recover their accepted quota coverage.",
  "domain": "Director-accepted at the exact separate symbolic scope.",
  "ports": "Physical parent, actual child and pendant names, core root and signed child-label pools.",
  "resources": "Full child-label and edge-difference alphabets [1,m] and actual physical child counts.",
  "output": "Named ordinary completion in at most 2k−1 consecutive signed blocks on the guarded domain, plus exact inverse compatibility and bounded arithmetic-track conversion.",
  "exclusion": "No oddness or residual-wide supply. Uniform quotas on nonpath cores defeat the recursive mechanism; a separate all-root residue obstruction applies only to single consecutive blocks.",
  "dependencies": [],
  "compatibility": [],
  "primary": [
    "evidence/validation/D382_FULL_SPECTRUM_ROOTED_PARENT_BLOCKS/PROOFS.md",
    "evidence/validation/D382_FULL_SPECTRUM_ROOTED_PARENT_BLOCKS/SELECTOR.md",
    "evidence/validation/D382_FULL_SPECTRUM_ROOTED_PARENT_BLOCKS/SYNTHESIS.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D382 full-spectrum parent blocks and independent recursive selection",
    "evidence/validation/D382_FULL_SPECTRUM_ROOTED_PARENT_BLOCKS/MATH_REVIEW.md",
    "evidence/validation/D382_FULL_SPECTRUM_ROOTED_PARENT_BLOCKS/CLOSEOUT.md"
  ],
  "navigation": [
    "evidence/validation/D382_FULL_SPECTRUM_ROOTED_PARENT_BLOCKS/DECISION.md",
    "evidence/validation/D382_FULL_SPECTRUM_ROOTED_PARENT_BLOCKS/CUSTODY_REVIEW.md"
  ],
  "supersedes": []
}
```

## D383 coordinated spectral-defect cancellation

**Director ACCEPTED** at the [exact separate symbolic scope](../evidence/validation/D384_SPARSE_DEFECT_COORDINATED_RELABELING/D383_ACCEPTANCE.md). All D383 Discovery remains PROVISIONAL.

D383 independently reviewed the exact additive spectrum at every actual ancestor-closed cut, sibling subtree spectrum equivalence, minimum bottleneck DAG width, support/precedence bounds, and a renewable paired reservoir construction on given equal-size child pools. Specified normalized ordinary words need arbitrarily large batches. A single six-original independently audited comparison remains PROVISIONAL. No historical Discovery is promoted. [Proofs](../evidence/validation/D383_COORDINATED_SPECTRAL_DEFECT_CANCELLATION/PROOFS.md) · [Mechanisms](../evidence/validation/D383_COORDINATED_SPECTRAL_DEFECT_CANCELLATION/SYNTHESIS.md) · [Terminal scope](../evidence/validation/D383_COORDINATED_SPECTRAL_DEFECT_CANCELLATION/CLOSEOUT.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D383-COORDINATED-SPECTRAL-CANCELLATION",
  "title": "Coordinated spectral-defect cancellation and literal activation cuts",
  "kind": "formulation",
  "status": "accepted",
  "investigations": [
    "D383"
  ],
  "aliases": [
    "additive promotion defects",
    "ancestor-closed zero cuts",
    "paired quota promotion",
    "bottleneck batch width",
    "subtree spectral conservation"
  ],
  "mechanism": "Rooted literal collapsed snapshots, signed spectral defects, zero-cut paths and scoped independently supplied coordinated reservoirs.",
  "input": "Actual named lobster, core root and fixed normalized labels; the independent pair construction uses given descendant counts and exact reservoir guards.",
  "topology": "Arbitrary actual rooted core for snapshot identities; exact paired domain on matched-size rooted arms; bounded comparison on six actual matched originals.",
  "domain": "Director-accepted symbolic Development with separately audited PROVISIONAL Discovery.",
  "ports": "Actual nearest active ancestor, actual core-parent edges, descendant names and physical quota receipts.",
  "resources": "Full [0,m] labels, [1,m] differences and their signed difference-coordinate multiplicities.",
  "output": "Exact route and fixed-word width criteria, independent guarded paired supplier, and bounded comparison of retained candidate schedules.",
  "exclusion": "A bounded width is not intrinsic to ordinary gracefulness. No universal independent geometry or A4 resolution.",
  "dependencies": [],
  "compatibility": [],
  "primary": [
    "evidence/validation/D383_COORDINATED_SPECTRAL_DEFECT_CANCELLATION/PROOFS.md",
    "evidence/validation/D383_COORDINATED_SPECTRAL_DEFECT_CANCELLATION/CONTROLS.md",
    "evidence/validation/D383_COORDINATED_SPECTRAL_DEFECT_CANCELLATION/SYNTHESIS.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D383 coordinated spectral-defect cancellation",
    "evidence/validation/D383_COORDINATED_SPECTRAL_DEFECT_CANCELLATION/MATH_REVIEW.md",
    "evidence/validation/D383_COORDINATED_SPECTRAL_DEFECT_CANCELLATION/CLOSEOUT.md"
  ],
  "navigation": [
    "evidence/validation/D383_COORDINATED_SPECTRAL_DEFECT_CANCELLATION/DECISION.md",
    "evidence/validation/D383_COORDINATED_SPECTRAL_DEFECT_CANCELLATION/AUDIT_REVIEW.md"
  ],
  "supersedes": []
}
```

## D384 universal sparse-defect initialization and coordinated relabeling

**Director ACCEPTED** at the [exact symbolic scope](../evidence/validation/D385_FRONTIER_STATE_ONE_HOLE/D384_ACCEPTANCE.md).

Independently reviewed symbolic Development supplies every actual finite lobster with original labels [0,m] and at most b missing differences, sharp for the prescribed seed, and provides exact core-aware one-section repairs, a two-section splice and global nested-reflection choices at their stated guards. D384 is pending independent Director C01/S04. No scientific execution or evidence promotion. [Seed](../evidence/validation/D384_SPARSE_DEFECT_COORDINATED_RELABELING/SEED.md) · [Repair](../evidence/validation/D384_SPARSE_DEFECT_COORDINATED_RELABELING/REPAIR.md) · [Synthesis](../evidence/validation/D384_SPARSE_DEFECT_COORDINATED_RELABELING/SYNTHESIS.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D384-SPARSE-DEFECT-RELABELING",
  "title": "Original-alphabet sparse-defect initialization and coordinated relabeling",
  "kind": "formulation",
  "status": "accepted",
  "investigations": [
    "D384"
  ],
  "aliases": [
    "off-spine defect bound",
    "exact unit continuation capacity",
    "two-section relabel splice",
    "nested reflection selection",
    "core-edge repetition"
  ],
  "mechanism": "Assign actual descendant intervals independently, keep exact signed spectral-defect counts, and repair compatible original or option-graph domains.",
  "input": "Given actual finite lobster, actual witnessing core spine and physical quotas; declared guard for specific repair.",
  "topology": "Universal finite actual lobster initialization and exact scoped one-/two-section or reflection-selector repairs.",
  "domain": "Director-accepted at exact symbolic scope; no D384 science.",
  "ports": "Actual physical spine/branch hosts and pendants, original named boundary edges and relative intervals.",
  "resources": "Exact original alphabet [0,m], literal difference multiplicities and actual continuation/reservoir label sets.",
  "output": "Sharp seed bound δ≤b and exact independent scoped corrections, including core-coordinate changes.",
  "exclusion": "No universal correction, new parity result or strict coverage expansion. Exact limitations of the initial scheme and optional reflection menus.",
  "dependencies": [],
  "compatibility": [],
  "primary": [
    "evidence/validation/D384_SPARSE_DEFECT_COORDINATED_RELABELING/SEED.md",
    "evidence/validation/D384_SPARSE_DEFECT_COORDINATED_RELABELING/PROOFS.md",
    "evidence/validation/D384_SPARSE_DEFECT_COORDINATED_RELABELING/REPAIR.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D384 universal sparse-defect initialization and coordinated relabeling",
    "evidence/validation/D384_SPARSE_DEFECT_COORDINATED_RELABELING/MATH_REVIEW.md",
    "evidence/validation/D384_SPARSE_DEFECT_COORDINATED_RELABELING/CLOSEOUT.md"
  ],
  "navigation": [
    "evidence/validation/D384_SPARSE_DEFECT_COORDINATED_RELABELING/DECISION.md",
    "evidence/validation/D384_SPARSE_DEFECT_COORDINATED_RELABELING/SYNTHESIS.md",
    "evidence/validation/D384_SPARSE_DEFECT_COORDINATED_RELABELING/CUSTODY_REVIEW.md"
  ],
  "supersedes": []
}
```

## D385 exact frontier-state composition and one-hole continuation

**Status:** Director-accepted at the separately published exact symbolic scope, with one fully executed PROVISIONAL Discovery. [Separate acceptance](../evidence/validation/D386_STRUCTURAL_FRONTIER_COMPRESSION/D385_ACCEPTANCE.md)

D385 derives exact topological frontier composition and named two-palette reconstruction, with independent guarded hole creation, propagation and discharge. Eight originals sealed and all 16 directional witnesses passed independent retained-only audit. Four directions first succeeded in H2 after both U lanes exhausted. A4 remains open on original D358 R₀. [Proofs](../evidence/validation/D385_FRONTIER_STATE_ONE_HOLE/PROOFS.md) · [Exact selector domains](../evidence/validation/D385_FRONTIER_STATE_ONE_HOLE/SELECTOR.md) · [Synthesis](../evidence/validation/D385_FRONTIER_STATE_ONE_HOLE/SYNTHESIS.md) · [Independent audit](../evidence/validation/D385_FRONTIER_STATE_ONE_HOLE/AUDIT_REVIEW.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D385-EXACT-FRONTIER-ONE-HOLE",
  "title": "Exact directed frontier composition and guarded one-hole continuation",
  "kind": "formulation",
  "status": "accepted",
  "investigations": [
    "D385"
  ],
  "aliases": [
    "U/H frontier",
    "one-hole bridge",
    "named frontier dynamic programming",
    "paired palette ownership"
  ],
  "mechanism": "Partition both exact resources at actual spine windows, compose normalized suffix obligations, and reconstruct literal physical receipts and hole ownership.",
  "input": "Given named original lobster, actual witnessing direction and exact incoming/outgoing palettes.",
  "topology": "Actual spine with named core branches and pendants; independent selectors require their respective guards.",
  "domain": "Director-accepted at exact symbolic scope; one audited bounded Discovery with numerical results PROVISIONAL.",
  "ports": "Actual directed frontier, physical hosts and true boundary edge.",
  "resources": "Separate exact label and difference palettes and one-hole inheritance, with fixed higher slack symbolic only.",
  "output": "Exact composability, named reconstruction, independent guarded launch, propagation and discharge.",
  "exclusion": "No universal reachability, independent numerical exhaustion or new accepted coverage.",
  "dependencies": [],
  "compatibility": [],
  "primary": [
    "evidence/validation/D385_FRONTIER_STATE_ONE_HOLE/PROOFS.md",
    "evidence/validation/D385_FRONTIER_STATE_ONE_HOLE/SELECTOR.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D385 exact frontier-state composition and one-hole continuation",
    "evidence/validation/D385_FRONTIER_STATE_ONE_HOLE/MATH_REVIEW.md",
    "evidence/validation/D385_FRONTIER_STATE_ONE_HOLE/CLOSEOUT.md"
  ],
  "navigation": [
    "evidence/validation/D385_FRONTIER_STATE_ONE_HOLE/DECISION.md",
    "evidence/validation/D385_FRONTIER_STATE_ONE_HOLE/SYNTHESIS.md",
    "evidence/validation/D385_FRONTIER_STATE_ONE_HOLE/AUDIT_REVIEW.md"
  ],
  "supersedes": []
}
```

## D386 structural frontier compression and independent hole selection

**Status:** Director-accepted at its separate exact symbolic scope. Scientific execution zero. [D386 acceptance](../evidence/validation/D387_STRUCTURAL_EXCEPTION_BUDGETS/D386_ACCEPTANCE.md)

Exact long unit transitions compress to two-port alpha certificates at q≥max(1,k−1), with sharpness below this guard. The exact paired-palette high forest uses bounded offset sums with at most one exceptional low edge. Independent symbolic launch/return/replacement and a matched heterogeneous two-bank selector supply scoped routes. The arbitrary independent-selection duty on original D358 R₀ remains open. [Exact proofs](../evidence/validation/D386_STRUCTURAL_FRONTIER_COMPRESSION/PROOFS.md) · [Selector](../evidence/validation/D386_STRUCTURAL_FRONTIER_COMPRESSION/SELECTOR.md) · [Review](../evidence/validation/D386_STRUCTURAL_FRONTIER_COMPRESSION/MATH_REVIEW.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D386-STRUCTURAL-FRONTIER-COMPRESSION",
  "title": "Structural frontier compression and independent hole selection",
  "kind": "formulation",
  "status": "accepted",
  "investigations": [
    "D386"
  ],
  "aliases": [
    "boundary-port alpha compression",
    "long unit frontier threshold",
    "one-hole replacement",
    "matched multi-branch banks"
  ],
  "mechanism": "Compress long-window high differences to exact endpoint offset sums, then use actual two-port conditions or an exceptional low-weight edge.",
  "input": "An actual named directed frontier window, true outgoing boundary leaf, paired palettes and compatible physical suppliers.",
  "topology": "Arbitrary actual windows in the exact compression regime; scoped structural launch, discharge, replacement, and matched paired branches.",
  "domain": "Director-accepted at its separate exact symbolic scope. Scientific execution zero.",
  "ports": "Incoming root zero, actual continuing root and its physical parent, shared low/high numerical cut endpoints.",
  "resources": "Two literal inventories, exact offset sums, inherited or newly owned holes, and one possible low exceptional edge.",
  "output": "Sharp long U equivalence, exact bounded-band U/H consumer, independent guarded supply and structural obstructions.",
  "exclusion": "No universal continuation, general one-hole adequacy, accepted ordinary-domain expansion, parity claim or numerical promotion.",
  "dependencies": [],
  "compatibility": [],
  "primary": [
    "evidence/validation/D386_STRUCTURAL_FRONTIER_COMPRESSION/PROOFS.md",
    "evidence/validation/D386_STRUCTURAL_FRONTIER_COMPRESSION/SELECTOR.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D386 structural frontier compression and independent hole selection",
    "evidence/validation/D386_STRUCTURAL_FRONTIER_COMPRESSION/MATH_REVIEW.md",
    "evidence/validation/D386_STRUCTURAL_FRONTIER_COMPRESSION/CLOSEOUT.md"
  ],
  "navigation": [
    "evidence/validation/D386_STRUCTURAL_FRONTIER_COMPRESSION/DECISION.md",
    "evidence/validation/D386_STRUCTURAL_FRONTIER_COMPRESSION/SYNTHESIS.md"
  ],
  "supersedes": []
}
```

## D387 structural exception budgets and endpoint transport

**Status:** Director-accepted at separate exact symbolic scope. All Discovery stays PROVISIONAL. [D387 acceptance](../evidence/validation/D388_SUFFIX_PROFILES_DUAL_PALETTE_PULLBACK/D387_ACCEPTANCE.md)

D387 proves arbitrary-slack high-forest compression and an exact central deletion budget. Named endpoint templates transport on the exact collision guards, with independently supplied even-bank bypasses and exact terminal star or supplied path reconstruction. The bounded evidence and its mechanistic limits are in the single synthesis. The original D358 R₀ and A4 remain open. [Theorems](../evidence/validation/D387_STRUCTURAL_EXCEPTION_BUDGETS/PROOFS.md) · [Independent selectors](../evidence/validation/D387_STRUCTURAL_EXCEPTION_BUDGETS/SELECTOR.md) · [Synthesis](../evidence/validation/D387_STRUCTURAL_EXCEPTION_BUDGETS/SYNTHESIS.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D387-STRUCTURAL-EXCEPTION-BUDGETS",
  "title": "Structural exception budgets and exact endpoint template transport",
  "kind": "formulation",
  "status": "accepted",
  "investigations": [
    "D387"
  ],
  "aliases": [
    "all-central hole budget",
    "arbitrary slack forest",
    "endpoint hole transport",
    "independent zigzag insertion"
  ],
  "mechanism": "Separate high weights into a forest of offset sums, derive absolute deletion budgets for central holes and transport named endpoint compatibility by affine offsets.",
  "input": "Actual named rooted frontier, exact incoming and outgoing palettes, actual hole and exceptional-edge supports.",
  "topology": "Arbitrary qualifying windows, with scoped constructive one- and two-section suppliers.",
  "domain": "Director-accepted at exact symbolic scope. Registered Discovery outcomes PROVISIONAL.",
  "ports": "Actual incoming root, outgoing boundary leaf and original exceptional incidences.",
  "resources": "Exact full-alphabet partitions, physical central and endpoint holes, inherited owners and distinct exceptional weights.",
  "output": "General high-forest model, all-central reduction, exact magnitude transport and scoped independent suppliers.",
  "exclusion": "Universal independent reachability, intrinsic fixed-slack necessity, arbitrary path labeling classification or coefficient parity.",
  "dependencies": [],
  "compatibility": [],
  "primary": [
    "evidence/validation/D387_STRUCTURAL_EXCEPTION_BUDGETS/PROOFS.md",
    "evidence/validation/D387_STRUCTURAL_EXCEPTION_BUDGETS/SELECTOR.md",
    "evidence/validation/D387_STRUCTURAL_EXCEPTION_BUDGETS/ENDPOINT_SUPPLIER.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D387 structural exception budgets and endpoint transport",
    "evidence/validation/D387_STRUCTURAL_EXCEPTION_BUDGETS/MATH_REVIEW.md",
    "evidence/validation/D387_STRUCTURAL_EXCEPTION_BUDGETS/CLOSEOUT.md"
  ],
  "navigation": [
    "evidence/validation/D387_STRUCTURAL_EXCEPTION_BUDGETS/DECISION.md",
    "evidence/validation/D387_STRUCTURAL_EXCEPTION_BUDGETS/SYNTHESIS.md",
    "evidence/validation/D387_STRUCTURAL_EXCEPTION_BUDGETS/AUDIT_REVIEW.md"
  ],
  "supersedes": []
}
```

## D388 independent suffix profiles and dual-palette pullback

**Status:** Director-accepted at separate exact symbolic scope. Scientific execution zero. D387 numerical evidence remains PROVISIONAL. [Separate D388 acceptance](../evidence/validation/D389_GLOBAL_CLEAN_CUT_ADAPTIVE_INDUCTION/D388_ACCEPTANCE.md)

The forced-extremal theorem proves exact rooted-path sensitivity in the A template. An independent fixed-root nested supplier has a bijective gap-threshold inverse; compact core profiles admit flexible high gaps and a literal named prepend/inverse. Unbranched predecessor pullback has an exact reflection test and independently selectable chain and cycle scopes. A4 remains open on original D358 R₀. [Proof](../evidence/validation/D388_SUFFIX_PROFILES_DUAL_PALETTE_PULLBACK/PROOFS.md) · [Profile constructions](../evidence/validation/D388_SUFFIX_PROFILES_DUAL_PALETTE_PULLBACK/SUFFIX_PROFILES.md) · [Selector](../evidence/validation/D388_SUFFIX_PROFILES_DUAL_PALETTE_PULLBACK/SELECTOR.md) · [Review](../evidence/validation/D388_SUFFIX_PROFILES_DUAL_PALETTE_PULLBACK/MATH_REVIEW.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D388-INDEPENDENT-SUFFIX-PROFILES",
  "title": "Independent suffix profiles and exact dual-palette pullback",
  "kind": "formulation",
  "status": "accepted",
  "investigations": [
    "D388"
  ],
  "aliases": [
    "forced extremal rooted path",
    "inverse nested cut thresholds",
    "compact-core paired gaps",
    "unbranched cut-chain pullback"
  ],
  "mechanism": "Independently generate named suffix palettes from nested cut or compact host data, then pull back exact labels and differences to actual physical windows.",
  "input": "A given rooted suffix and actual predecessor window with independent palette and labeling premises.",
  "topology": "Named rooted paths, eligible D290 caterpillar endpoints, compact-core lobster suffixes, and scoped unbranched predecessors.",
  "domain": "Director-accepted at exact symbolic scope. D388 scientific execution zero.",
  "ports": "Actual rooted suffix, signed boundary pivot, true actual host incidences, owner names and root eligibility.",
  "resources": "Separate exact occupied labels and difference sets, missing-hole profiles, threshold multisets and literal exceptional receipts.",
  "output": "Forced-path exclusion, independent profile inverse, exact reflection selector and structural capacity conditions.",
  "exclusion": "Universal compatible selection, arbitrary pinned-root feasibility, whole R₀ coverage, or coefficient parity.",
  "dependencies": [],
  "compatibility": [],
  "primary": [
    "evidence/validation/D388_SUFFIX_PROFILES_DUAL_PALETTE_PULLBACK/PROOFS.md",
    "evidence/validation/D388_SUFFIX_PROFILES_DUAL_PALETTE_PULLBACK/SUFFIX_PROFILES.md",
    "evidence/validation/D388_SUFFIX_PROFILES_DUAL_PALETTE_PULLBACK/SELECTOR.md",
    "evidence/validation/D388_SUFFIX_PROFILES_DUAL_PALETTE_PULLBACK/NESTED_PULLBACK_EXTENSION.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D388 independent suffix profiles and dual-palette pullback",
    "evidence/validation/D388_SUFFIX_PROFILES_DUAL_PALETTE_PULLBACK/MATH_REVIEW.md",
    "evidence/validation/D388_SUFFIX_PROFILES_DUAL_PALETTE_PULLBACK/CLOSEOUT.md"
  ],
  "navigation": [
    "evidence/validation/D388_SUFFIX_PROFILES_DUAL_PALETTE_PULLBACK/DECISION.md",
    "evidence/validation/D388_SUFFIX_PROFILES_DUAL_PALETTE_PULLBACK/SYNTHESIS.md"
  ],
  "supersedes": []
}
```

## D389 global clean cuts and adaptive structural induction

**Status:** Director-accepted at exact symbolic scope. The six-job Discovery comparison remains PROVISIONAL. [Separate acceptance](../evidence/validation/D390_GLOBAL_READINESS_ADAPTIVE_RESTORATION/D389_ACCEPTANCE.md)

The exact global clean-cut and attachment-pin theorem reduces one-leaf reconstruction to two physical bank inventories and a low-edge forest. Independent D290 kernels and literal prefix allocation yield a scoped supplier with a converse. A7 remains open on the original D358 R₀. [Proofs](../evidence/validation/D389_GLOBAL_CLEAN_CUT_ADAPTIVE_INDUCTION/PROOFS.md) · [Selectors](../evidence/validation/D389_GLOBAL_CLEAN_CUT_ADAPTIVE_INDUCTION/SELECTOR.md) · [Synthesis](../evidence/validation/D389_GLOBAL_CLEAN_CUT_ADAPTIVE_INDUCTION/SYNTHESIS.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D389-GLOBAL-CLEAN-CUT",
  "title": "Global clean-cut and pruned alpha-kernel named leaf restoration",
  "kind": "formulation",
  "status": "accepted",
  "investigations": [
    "D389"
  ],
  "aliases": [
    "clean-cut leaf addition",
    "global low-edge forest",
    "prefix pruning",
    "two-bank attachment pin"
  ],
  "mechanism": "Balance the actual within-bank low differences and cross-bank high sums, or build a clean source by restoring named pendants onto an independently supplied alpha kernel.",
  "input": "Actual named smaller tree, actual attachment host, both complete alphabets, plus either an exact bank allocation or an independently supplied alpha kernel and feasible named prefix allocation.",
  "topology": "Actual one-leaf Q to T reconstruction with scoped pruned-kernel supplier.",
  "domain": "Director-accepted at exact symbolic scope. The bounded Discovery stays PROVISIONAL.",
  "ports": "Named retained attachment host at facing offset equal to the number of actual noncrossing edges.",
  "resources": "Exact within-bank differences, crossing sums, actual leaf quota ownership, retained labels and missing rank gap.",
  "output": "Exact named insertion and a guarded independently supplied clean-cut source.",
  "exclusion": "Universal adaptive compatibility, arbitrary-source robustness, two-name campaign, residual or ordinary-union expansion from Discovery.",
  "dependencies": [],
  "compatibility": [],
  "primary": [
    "evidence/validation/D389_GLOBAL_CLEAN_CUT_ADAPTIVE_INDUCTION/PROOFS.md",
    "evidence/validation/D389_GLOBAL_CLEAN_CUT_ADAPTIVE_INDUCTION/SELECTOR.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D389 global clean cuts and adaptive structural induction",
    "evidence/validation/D389_GLOBAL_CLEAN_CUT_ADAPTIVE_INDUCTION/MATH_REVIEW.md",
    "evidence/validation/D389_GLOBAL_CLEAN_CUT_ADAPTIVE_INDUCTION/CLOSEOUT.md"
  ],
  "navigation": [
    "evidence/validation/D389_GLOBAL_CLEAN_CUT_ADAPTIVE_INDUCTION/DECISION.md",
    "evidence/validation/D389_GLOBAL_CLEAN_CUT_ADAPTIVE_INDUCTION/SYNTHESIS.md",
    "evidence/validation/D389_GLOBAL_CLEAN_CUT_ADAPTIVE_INDUCTION/AUDIT_REVIEW.md"
  ],
  "supersedes": []
}
```

## D390 global readiness transport and adaptive simultaneous restoration

**Status:** Director-accepted at exact symbolic scope. Zero scientific execution. [Separate acceptance](../evidence/validation/D391_JOINT_EULERIAN_QUOTA_ADAPTIVE_KERNEL/D390_ACCEPTANCE.md)

D390 proves structure-dependent readiness budgets, exact named leaf renewal and inverse, and coincident-gap residue-chain compatibility. An independently supplied marked kernel with real terminal arm reserves admits exact multihost selection by a named trail. A7 remains open on original fixed D358 R₀. [Proofs](../evidence/validation/D390_GLOBAL_READINESS_ADAPTIVE_RESTORATION/PROOFS.md) · [Selector](../evidence/validation/D390_GLOBAL_READINESS_ADAPTIVE_RESTORATION/SELECTOR.md) · [Synthesis](../evidence/validation/D390_GLOBAL_READINESS_ADAPTIVE_RESTORATION/SYNTHESIS.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D390-GLOBAL-READINESS-TRANSPORT",
  "title": "Global readiness transfer and terminal-arm residue renewal",
  "kind": "formulation",
  "status": "accepted",
  "investigations": [
    "D390"
  ],
  "aliases": [
    "ready host renewal",
    "coincident gaps",
    "even low-prefix",
    "terminal-arm Euler selector"
  ],
  "mechanism": "Use exact bank offsets and residue chains to restore named leaves and interpret renewable terminal-arm choices as traversals of real quota edges on the integer line.",
  "input": "Actual named smaller source with a qualifying clean or residue-chain cut and actual attached names. Multihost supply starts from an independently supplied qualifying kernel.",
  "topology": "Clean-cut single leaf and two-name restoration; terminal arms at actual kernel vertices in the stated independent selection domain.",
  "domain": "Director-accepted at exact symbolic scope. Historical Discovery remains PROVISIONAL.",
  "ports": "Actual bank-facing host offsets with whole-source alphabet and incidence ownership.",
  "resources": "Both exact bank inventories, full original difference spectrum and real terminal/direct quota names.",
  "output": "Guarded forward and inverse readiness, exact same-cut two-name lift and independently selected last terminal arm on qualifying kernels.",
  "exclusion": "No universal source availability, certified exhaustion, fixed-budget readiness at every prescribed host or numerical promotion.",
  "dependencies": [],
  "compatibility": [],
  "primary": [
    "evidence/validation/D390_GLOBAL_READINESS_ADAPTIVE_RESTORATION/PROOFS.md",
    "evidence/validation/D390_GLOBAL_READINESS_ADAPTIVE_RESTORATION/SELECTOR.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D390 global readiness transport and adaptive simultaneous restoration",
    "evidence/validation/D390_GLOBAL_READINESS_ADAPTIVE_RESTORATION/MATH_REVIEW.md",
    "evidence/validation/D390_GLOBAL_READINESS_ADAPTIVE_RESTORATION/CLOSEOUT.md"
  ],
  "navigation": [
    "evidence/validation/D390_GLOBAL_READINESS_ADAPTIVE_RESTORATION/DECISION.md",
    "evidence/validation/D390_GLOBAL_READINESS_ADAPTIVE_RESTORATION/SYNTHESIS.md"
  ],
  "supersedes": []
}
```

## D391 joint Eulerian quota and adaptive kernels

**Status:** Director-accepted at exact symbolic scope. All bounded comparison outcomes remain PROVISIONAL. [Separate acceptance](../evidence/validation/D392_ADAPTIVE_DELETION_CYCLIC_RANK/D391_ACCEPTANCE.md)

D391 proves two-residue renewal, ordered physical phase edges and exact fixed-kernel quota trail consumption, and gives guarded independent doubled-matching supply and exact projected obstructions. The actual kernel, ordered arms and born quota state are coupled. [Proofs](../evidence/validation/D391_JOINT_EULERIAN_QUOTA_ADAPTIVE_KERNEL/PROOFS.md) · [Selectors](../evidence/validation/D391_JOINT_EULERIAN_QUOTA_ADAPTIVE_KERNEL/SELECTOR.md) · [Synthesis](../evidence/validation/D391_JOINT_EULERIAN_QUOTA_ADAPTIVE_KERNEL/SYNTHESIS.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D391-JOINT-EULERIAN-QUOTA",
  "title": "Two-residue renewal and physical quota phase trails",
  "kind": "formulation",
  "status": "accepted",
  "investigations": [
    "D391"
  ],
  "aliases": [
    "quota Eulerian phase graph",
    "kernel and terminal arm order",
    "projected parity",
    "paired leaf renewal"
  ],
  "mechanism": "Track odd/even low thresholds and preserve actual ordered host pairing edges, then choose connected Eulerian support and reconstruct named arms and leaves.",
  "input": "Independently supplied marked kernel, actual named terminal arms, both exact bank inventories and literal physical residual leaf demands.",
  "topology": "Named terminal pair and paired-leaf growth on a supplied eligible kernel, plus exact adaptive comparison scopes.",
  "domain": "Director-accepted at exact symbolic scope. Bounded D391 Discovery remains PROVISIONAL.",
  "ports": "Actual original host facing offsets, birth phases and distinct physical leaves.",
  "resources": "Both parity-chain spectra, physical quota counts, phase connectivity and parity, actual parent edges.",
  "output": "Exact supplied-state reconstruction and guarded independent selection or fixed-kernel exclusions.",
  "exclusion": "Universal independent supply, residual membership, certified numerical exhaustion or automatic successor.",
  "dependencies": [],
  "compatibility": [],
  "primary": [
    "evidence/validation/D391_JOINT_EULERIAN_QUOTA_ADAPTIVE_KERNEL/PROOFS.md",
    "evidence/validation/D391_JOINT_EULERIAN_QUOTA_ADAPTIVE_KERNEL/SELECTOR.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D391 joint Eulerian quota and adaptive kernels",
    "evidence/validation/D391_JOINT_EULERIAN_QUOTA_ADAPTIVE_KERNEL/MATH_REVIEW.md",
    "evidence/validation/D391_JOINT_EULERIAN_QUOTA_ADAPTIVE_KERNEL/CLOSEOUT.md"
  ],
  "navigation": [
    "evidence/validation/D391_JOINT_EULERIAN_QUOTA_ADAPTIVE_KERNEL/DECISION.md",
    "evidence/validation/D391_JOINT_EULERIAN_QUOTA_ADAPTIVE_KERNEL/SYNTHESIS.md"
  ],
  "supersedes": []
}
```

## D392 adaptive deletion classes and cyclic rank reconstruction

**Status:** Director-accepted at exact symbolic scope. The bounded comparison and independent retained audit remain PROVISIONAL. [Separate acceptance](../evidence/validation/D393_AFFINE_SOURCE_SWITCHING/D392_ACCEPTANCE.md) [Closeout](../evidence/validation/D392_ADAPTIVE_DELETION_CYCLIC_RANK/CLOSEOUT.md)

D392 gives exact complementary-class balance, common-origin selection, named R/C reconstruction and a strict fixed-source separation, plus correlated class supply via maximum-edge support. [Proofs](../evidence/validation/D392_ADAPTIVE_DELETION_CYCLIC_RANK/PROOFS.md) · [Selector](../evidence/validation/D392_ADAPTIVE_DELETION_CYCLIC_RANK/SELECTOR.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D392-CYCLIC-DELETION-CLASSES",
  "title": "Circular rank reconstruction and correlated deletion classes",
  "kind": "formulation",
  "status": "accepted",
  "investigations": [
    "D392"
  ],
  "aliases": [
    "complementary class balance",
    "origin XOR",
    "graceful deletion compression",
    "maximum-edge hitting"
  ],
  "mechanism": "Test exact unordered difference classes and common numerical origins on an actual circular insertion; correlate actual leaf deletions by rooted isomorphism.",
  "input": "An actual named original with its retained leaf-deleted class and a graceful representative source.",
  "topology": "One actual leaf insertion with named rooted transports; independent maximum-support conditions apply only on their exact domains.",
  "domain": "Director-accepted at exact symbolic scope. Discovery remains PROVISIONAL.",
  "ports": "Actual deleted leaf and retained parent, circular cut, and old or new origin.",
  "resources": "Both complete vertex and edge inventories, complementary classes, literal maximum-edge support.",
  "output": "Exact E0/L/E1/R/C relations, strict fixed-source R/C example, and guarded sufficient class selection.",
  "exclusion": "Universal source robustness, arbitrary compatible source supply, ordinary nongracefulness, fixed-residual membership and promoted numerical reliance.",
  "dependencies": [],
  "compatibility": [],
  "primary": [
    "evidence/validation/D392_ADAPTIVE_DELETION_CYCLIC_RANK/PROOFS.md",
    "evidence/validation/D392_ADAPTIVE_DELETION_CYCLIC_RANK/SELECTOR.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D392 adaptive deletion classes and cyclic rank reconstruction",
    "evidence/validation/D392_ADAPTIVE_DELETION_CYCLIC_RANK/MATH_REVIEW.md",
    "evidence/validation/D392_ADAPTIVE_DELETION_CYCLIC_RANK/CLOSEOUT.md"
  ],
  "navigation": [
    "evidence/validation/D392_ADAPTIVE_DELETION_CYCLIC_RANK/DECISION.md",
    "evidence/validation/D392_ADAPTIVE_DELETION_CYCLIC_RANK/SYNTHESIS.md"
  ],
  "supersedes": []
}
```

## D393 affine source switching and joint restoration

**Status:** Director-accepted at exact symbolic scope. The comparison and independent audit remain PROVISIONAL. [Separate acceptance](../evidence/validation/D394_CORE_FIBER_ADAPTIVE_RECONSTRUCTION/D393_ACCEPTANCE.md) [Closeout](../evidence/validation/D393_AFFINE_SOURCE_SWITCHING/CLOSEOUT.md)

Physical option cycles and shared affine crossing equations give exact fixed-source restoration selection, including coincident two-name restoration symbolically. The P8 control proves strict scope beyond C on its given source. A midpoint-block selector and complement-closure obstruction clarify the remaining independent starting-source duty. [Proofs](../evidence/validation/D393_AFFINE_SOURCE_SWITCHING/PROOFS.md) · [Synthesis](../evidence/validation/D393_AFFINE_SOURCE_SWITCHING/SYNTHESIS.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D393-AFFINE-SOURCE-READINESS",
  "title": "Physical affine source switching and joint readiness",
  "kind": "formulation",
  "status": "accepted",
  "investigations": [
    "D393"
  ],
  "aliases": [
    "graceful source switching",
    "midpoint component reflection",
    "joint affine cut equations",
    "complement closed orbit"
  ],
  "mechanism": "Use directed weight-option cycles and the physical paired-bit cut space, then impose exact crossing flags and actual host pins.",
  "input": "An actual supplied graceful smaller source, its named rooted deletion transport, and a numerical reflection axis/cut.",
  "topology": "Actual one-leaf restoration, symbolic same-cut two-name restoration, and exact structural literal-weight-preserving midpoint blocks.",
  "domain": "Director-accepted at exact symbolic scope. One bounded comparison remains PROVISIONAL.",
  "ports": "Actual reflected owners, numerical midpoint if present, cut-facing retained host and literal removed names.",
  "resources": "Both alphabets, same host bit constraints, exact physical weights, ordered low prefixes.",
  "output": "Exact fixed-source affine readiness, strict fixed-source rescue beyond circular insertion, and conditional class selection.",
  "exclusion": "Universal favorable source availability, unrestricted arbitrary-axis selection and D355 distinct-cut coverage from this tool.",
  "dependencies": [],
  "compatibility": [],
  "primary": [
    "evidence/validation/D393_AFFINE_SOURCE_SWITCHING/PROOFS.md",
    "evidence/validation/D393_AFFINE_SOURCE_SWITCHING/SELECTOR.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D393 affine source switching and joint restoration",
    "evidence/validation/D393_AFFINE_SOURCE_SWITCHING/MATH_REVIEW.md",
    "evidence/validation/D393_AFFINE_SOURCE_SWITCHING/CLOSEOUT.md"
  ],
  "navigation": [
    "evidence/validation/D393_AFFINE_SOURCE_SWITCHING/DECISION.md",
    "evidence/validation/D393_AFFINE_SOURCE_SWITCHING/SYNTHESIS.md"
  ],
  "supersedes": []
}
```

## D394 marked-core source fibers and adaptive restoration

**Status:** Director-accepted at exact symbolic scope. The comparison and independent audit remain PROVISIONAL. [Separate acceptance](../evidence/validation/D395_VACANCY_TRANSPORT_ALLOCATION_REPAIR/D394_ACCEPTANCE.md) [Closeout](../evidence/validation/D394_CORE_FIBER_ADAPTIVE_RECONSTRUCTION/CLOSEOUT.md)

The marked-core quota fiber combines exact named D355 restoration words with D357 physical allocation. Forced top-label tails, exact projection guards and fixed-pair quota transport identify meaningful scoped supply and remaining independent geometry. [Proofs](../evidence/validation/D394_CORE_FIBER_ADAPTIVE_RECONSTRUCTION/PROOFS.md) · [Mechanisms](../evidence/validation/D394_CORE_FIBER_ADAPTIVE_RECONSTRUCTION/SYNTHESIS.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D394-MARKED-CORE-JOINT-FIBER",
  "title": "Joint marked-core source fibers and physical rank-gap restoration",
  "kind": "formulation",
  "status": "accepted",
  "investigations": [
    "D394"
  ],
  "aliases": [
    "core-fiber selection",
    "guarded physical quota allocation",
    "adaptive actual deletion",
    "marked numerical projection"
  ],
  "mechanism": "Use actual restored weights to derive a D355 crossing word and solve the exact physical D357 source quota fiber with that word.",
  "input": "An actual named smaller skeleton with independently supplied marks and actual boundary hosts.",
  "topology": "One true leaf or two true leaves/terminal arm, inherited physical core marks and named original graph.",
  "domain": "Director-accepted at exact symbolic scope. One bounded comparison remains PROVISIONAL.",
  "ports": "Actual physical boundary hosts, deleted names, projected unused rank and restored gap order.",
  "resources": "Both source and target inventories, physical parallel colors, actual quotas and exact weight-indexed crossing words.",
  "output": "Exact guarded feasible source and named restoration, alternate source positivity and sufficient fixed-cell recoloring.",
  "exclusion": "Universally compatible core and actual deletion selection, certified exhaustion, inferred odd fiber, and automatic successor.",
  "dependencies": [],
  "compatibility": [],
  "primary": [
    "evidence/validation/D394_CORE_FIBER_ADAPTIVE_RECONSTRUCTION/PROOFS.md",
    "evidence/validation/D394_CORE_FIBER_ADAPTIVE_RECONSTRUCTION/SELECTOR.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D394 marked-core source fibers and adaptive restoration",
    "evidence/validation/D394_CORE_FIBER_ADAPTIVE_RECONSTRUCTION/MATH_REVIEW.md",
    "evidence/validation/D394_CORE_FIBER_ADAPTIVE_RECONSTRUCTION/CLOSEOUT.md"
  ],
  "navigation": [
    "evidence/validation/D394_CORE_FIBER_ADAPTIVE_RECONSTRUCTION/DECISION.md",
    "evidence/validation/D394_CORE_FIBER_ADAPTIVE_RECONSTRUCTION/SYNTHESIS.md"
  ],
  "supersedes": []
}
```

## D395 source-derived vacancy transport and physical quota repair

**Status:** Director-accepted at exact symbolic scope. All computational outcomes remain PROVISIONAL. [Separate acceptance](../evidence/validation/LCL_V5_INTEGRATION/D395_ACCEPTANCE.md). D395 derives exact named two-gap factorization, marked vacancy geometry, parity and collision screens, partial physical matching deficits and alternating quota repair. Conditional internal-gap reflection paths can repair without literal host readiness. [Proofs](../evidence/validation/D395_VACANCY_TRANSPORT_ALLOCATION_REPAIR/PROOFS.md) · [Selector](../evidence/validation/D395_VACANCY_TRANSPORT_ALLOCATION_REPAIR/SELECTOR.md) · [Synthesis](../evidence/validation/D395_VACANCY_TRANSPORT_ALLOCATION_REPAIR/SYNTHESIS.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D395-VACANCY-TRANSPORT-ALLOCATION-REPAIR",
  "title": "Source-derived vacancy transport and physical quota repair",
  "kind": "formulation",
  "status": "accepted",
  "investigations": [
    "D395"
  ],
  "aliases": [
    "vacancy shell",
    "original-sized partial allocation",
    "physical alternating repair",
    "guarded one-gap predecessor"
  ],
  "mechanism": "Transport actual marked gaps and construct a partial physical matching, then solve exact ordinary repair by signed quota-balanced alternating components.",
  "input": "Actual original and an independently graceful one-leaf deletion with every original core label marked.",
  "topology": "Original core order fixed, physical actual pendant quotas and original edges retained.",
  "domain": "Director-accepted exact symbolic results. The six-original bounded comparison remains PROVISIONAL.",
  "ports": "Original core marks, vacancy indices, actual deletion host and exposed label and weight resources.",
  "resources": "Complete label and difference alphabets, parallel colors, shared actual host quotas.",
  "output": "Exact orthogonal geometry and original-sized repair criteria, with an independently supplied internal-gap reflection-path domain.",
  "exclusion": "Universal fixed-radius or adaptive source supply, independently certified computational exhaustion and oddness are outside the result.",
  "dependencies": [
    "K-D394-MARKED-CORE-JOINT-FIBER"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D395_VACANCY_TRANSPORT_ALLOCATION_REPAIR/PROOFS.md",
    "evidence/validation/D395_VACANCY_TRANSPORT_ALLOCATION_REPAIR/SELECTOR.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D395 source-derived vacancy transport and physical quota repair",
    "evidence/validation/D395_VACANCY_TRANSPORT_ALLOCATION_REPAIR/MATH_REVIEW.md",
    "evidence/validation/LCL_V5_INTEGRATION/D395_ACCEPTANCE.md",
    "evidence/validation/D395_VACANCY_TRANSPORT_ALLOCATION_REPAIR/CLOSEOUT.md"
  ],
  "navigation": [
    "evidence/validation/D395_VACANCY_TRANSPORT_ALLOCATION_REPAIR/DECISION.md",
    "evidence/validation/D395_VACANCY_TRANSPORT_ALLOCATION_REPAIR/SYNTHESIS.md"
  ],
  "supersedes": []
}
```

## D396 guarded receipt cycles and matched restoration

**Status:** Director-accepted at exact symbolic scope. [Separate acceptance](../evidence/validation/D397_SPARSE_DEFECT_RECONSTRUCTION/D396_ACCEPTANCE.md). Exact guarded disjoint colored cycles with aggregate quotas, fixed-word Hall and a fixed coincident first-payment criterion. The one bounded V5 campaign remains PROVISIONAL. [Proofs](../evidence/validation/D396_GUARDED_RECEIPT_CYCLES/PROOFS.md) · [Synthesis](../evidence/validation/D396_GUARDED_RECEIPT_CYCLES/SYNTHESIS.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D396-GUARDED-RECEIPT-CYCLES",
  "title": "Guarded physical receipt cycles and fixed-word host selection",
  "kind": "formulation",
  "status": "accepted",
  "investigations": [
    "D396"
  ],
  "aliases": [
    "guarded receipt cycles",
    "anchored fixed pairing",
    "same-cut factorability"
  ],
  "mechanism": "Contract the independently supplied complete pairing and use disjoint guarded replacements with total signed physical quota balance.",
  "input": "Caller-retained actual graph, actual deletion, independently supplied graceful smaller source and exact marks, cuts and assignment.",
  "topology": "Actual one/two-name deletion and named full reconstruction, with physical guard resources.",
  "domain": "Supplied anchored operands and exact permitted crossing words. Director-accepted exact symbolic scope.",
  "ports": "Actual boundary hosts, retained core, directed contracted slots, and literal hole assignment.",
  "resources": "Both exact inventories and actual color quotas.",
  "output": "Exact conditional cycle and fixed-word Hall criteria plus exact clean coincident first-payment criterion on its fixed two-leaf scope.",
  "exclusion": "Independent geometry throughout R0, universal selection and certified computational exhaustion remain open.",
  "dependencies": [
    "K-D395-VACANCY-TRANSPORT-ALLOCATION-REPAIR"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D396_GUARDED_RECEIPT_CYCLES/PROOFS.md",
    "evidence/validation/D396_GUARDED_RECEIPT_CYCLES/SELECTOR.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D396 guarded receipt cycles and matched restoration",
    "evidence/validation/D397_SPARSE_DEFECT_RECONSTRUCTION/D396_ACCEPTANCE.md",
    "evidence/validation/D396_GUARDED_RECEIPT_CYCLES/MATH_REVIEW.md",
    "evidence/validation/D396_GUARDED_RECEIPT_CYCLES/CLOSEOUT.md"
  ],
  "navigation": [
    "evidence/validation/D396_GUARDED_RECEIPT_CYCLES/DECISION.md",
    "evidence/validation/D396_GUARDED_RECEIPT_CYCLES/SYNTHESIS.md"
  ],
  "supersedes": []
}
```

## D397 exact sparse-defect rank reconstruction

**Status:** Director-accepted at exact symbolic scope. [Separate acceptance](../evidence/validation/D398_SHARED_CUT_SELECTION/D397_ACCEPTANCE.md). Exact threshold conservation, physical one-gap intersection, single-branch supply and fixed-start interval obstructions. The one audited frozen comparison stays PROVISIONAL. [Proofs](../evidence/validation/D397_SPARSE_DEFECT_RECONSTRUCTION/PROOFS.md) · [Synthesis](../evidence/validation/D397_SPARSE_DEFECT_RECONSTRUCTION/SYNTHESIS.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D397-SPARSE-DEFECT-RECONSTRUCTION",
  "title": "Independent sparse-defect rank reconstruction",
  "kind": "formulation",
  "status": "accepted",
  "investigations": [
    "D397"
  ],
  "aliases": [
    "defective smaller source",
    "prefix conservation",
    "D384 rank insertion"
  ],
  "mechanism": "Conserve cumulative weight counts under one/two actual rank gaps and exact restored incidences.",
  "input": "Actual induced Q under D355, independent named label bijection even when defective, physical cuts and removed name assignment.",
  "topology": "One actual leaf, two actual leaves, or terminal arm. D384 supplies named lobster starts.",
  "domain": "Independently reviewed conditional criteria and an exact scoped one-branch supplier are Director-accepted. Bounded Discovery remains PROVISIONAL.",
  "ports": "Actual attachment hosts and physical hole assignments.",
  "resources": "Complete name/label alphabet, old edge multiplicities, cumulative shift and actual restored receipts.",
  "output": "Exact conditional ordinary reconstruction and independently supplied guarded single-branch domain.",
  "exclusion": "Universal compatible selection, broader ordinary coverage, and residual membership remain open.",
  "dependencies": [
    "K-D396-GUARDED-RECEIPT-CYCLES"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D397_SPARSE_DEFECT_RECONSTRUCTION/PROOFS.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D397 exact sparse-defect rank reconstruction",
    "evidence/validation/D398_SHARED_CUT_SELECTION/D397_ACCEPTANCE.md",
    "evidence/validation/D397_SPARSE_DEFECT_RECONSTRUCTION/MATH_REVIEW.md",
    "evidence/validation/D397_SPARSE_DEFECT_RECONSTRUCTION/CLOSEOUT.md"
  ],
  "navigation": [
    "evidence/validation/D397_SPARSE_DEFECT_RECONSTRUCTION/DECISION.md",
    "evidence/validation/D397_SPARSE_DEFECT_RECONSTRUCTION/SYNTHESIS.md"
  ],
  "supersedes": []
}
```

## D398 shared-cut structural selection

**Status:** Director-accepted at exact symbolic scope. [Separate acceptance](../evidence/validation/D399_A7_MULTI_ANGLE_DISCOVERY/D398_ACCEPTANCE.md). Exact cumulative conservation, adaptive bank separation obstruction and independently selectable scoped relays. The one six-original comparison remains PROVISIONAL. [Proofs](../evidence/validation/D398_SHARED_CUT_SELECTION/PROOFS.md) · [Synthesis](../evidence/validation/D398_SHARED_CUT_SELECTION/SYNTHESIS.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D398-SHARED-CUT-SELECTION",
  "title": "Disjoint separation shells and independent shared-cut relays",
  "kind": "formulation",
  "status": "accepted",
  "investigations": [
    "D398"
  ],
  "aliases": [
    "cut packing",
    "adaptive bank obstruction",
    "shared cut relay"
  ],
  "mechanism": "Pack disjoint equal-weight separation supports and construct local high receipts around a contiguous child reservoir.",
  "input": "Actual named retained tree, directed witnessing spine, independent labels or actual quotas in a reviewed relay domain.",
  "topology": "Contiguous nested lobster section blocks with endpoint child roots; named actual connected deletions.",
  "domain": "Independently reviewed arbitrary finite-k conservation and scoped relays and exclusions. Director-accepted at exact symbolic scope. Bounded Discovery remains PROVISIONAL.",
  "ports": "Physical attachment endpoints, actual branch centers and pendant banks, inherited child block.",
  "resources": "Complete ranks, weight prefixes, signed cut increments and joint high-weight inventory.",
  "output": "Exact bank-preserving cut obstructions and independently selectable buffered/modular relay families, with exact conditional named cut compatibility.",
  "exclusion": "General compatible selection through arbitrary spine and quotas, numerical exhaustion, accepted ordinary coverage expansion, and R₀ membership remain open.",
  "dependencies": [
    "K-D397-SPARSE-DEFECT-RECONSTRUCTION"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D398_SHARED_CUT_SELECTION/PROOFS.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D398 shared-cut structural selection",
    "evidence/validation/D399_A7_MULTI_ANGLE_DISCOVERY/D398_ACCEPTANCE.md",
    "evidence/validation/D398_SHARED_CUT_SELECTION/MATH_REVIEW.md",
    "evidence/validation/D398_SHARED_CUT_SELECTION/CLOSEOUT.md"
  ],
  "navigation": [
    "evidence/validation/D398_SHARED_CUT_SELECTION/DECISION.md",
    "evidence/validation/D398_SHARED_CUT_SELECTION/SYNTHESIS.md"
  ],
  "supersedes": []
}
```

## D399 multi-angle provisional A7 evidence

**Status:** PROVISIONAL bounded Discovery. The Director separately accepted the completed Discovery and audited custody at exact scope. [Disposition](../evidence/validation/D400_EVO2_A7_COMPATIBILITY/D399_ACCEPTANCE.md). The same 48 originals support three investigations of smaller-source reconstruction, independent initialization and ordinary repair, and joint numerical/physical allocation. Verified literal positives and adverse contrasts expose separate duties of source availability, cut coverage, neutral receipt transport and conditioned quota compatibility. [Lead catalog](../evidence/validation/D399_A7_MULTI_ANGLE_DISCOVERY/LEAD_CATALOG.md) · [Closeout and evidence](../evidence/validation/D399_A7_MULTI_ANGLE_DISCOVERY/CLOSEOUT.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D399-A7-COMPATIBILITY-LEADS",
  "title": "Adaptive source, repair and quota-allocation leads for A7",
  "kind": "formulation",
  "status": "pending",
  "investigations": [
    "D399"
  ],
  "aliases": [
    "compatible source selection",
    "terminal arm first-payment",
    "neutral spectral repair",
    "matched fixed/free"
  ],
  "mechanism": "Compare independently supplied source-and-cut geometry, retained repair trajectories and exact matching operands across the same named topology roster.",
  "input": "Frozen actual original and one/two-name logs; independent smaller-tree sources, original starts or literal allocation contexts as applicable.",
  "topology": "48 named generated lobsters through order 96, in topology-only development and holdout cohorts.",
  "domain": "Three finite V5 serial CPU investigations and retained-only verification. All numerical evidence is PROVISIONAL.",
  "ports": "Actual deletion hosts, ordered holes, marked physical hosts and literal joint contexts.",
  "resources": "Complete named ranks and actual edge differences, physical quotas and actual stage exposure.",
  "output": "Retained verified positives, exact literal adverse contrasts, and a mechanistic lead catalog.",
  "exclusion": "No universal supply, certified exhaustion, ordinary coverage extension, residual membership or successor authority.",
  "dependencies": [
    "K-D396-GUARDED-RECEIPT-CYCLES",
    "K-D398-SHARED-CUT-SELECTION"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D399_A7_MULTI_ANGLE_DISCOVERY/LEAD_CATALOG.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D399 multi-angle provisional A7 evidence",
    "evidence/validation/D399_A7_MULTI_ANGLE_DISCOVERY/CLOSEOUT.md",
    "evidence/validation/D400_EVO2_A7_COMPATIBILITY/D399_ACCEPTANCE.md"
  ],
  "navigation": [
    "evidence/validation/D399_A7_MULTI_ANGLE_DISCOVERY/ACCOUNT.md",
    "evidence/validation/D399_A7_MULTI_ANGLE_DISCOVERY/DECISION.md"
  ],
  "supersedes": []
}
```

## D401 A7 reconnaissance, provisional

D401 completed one finite three-perspective campaign under baseline r14. The Director accepts the completed Discovery and independent evidence custody at its exact scope. All Discovery remains PROVISIONAL. [Separate acceptance](../evidence/validation/D402_SIGNED_RANK_RECONSTRUCTION/D401_ACCEPTANCE.md). Its principal leads are a host-owned contiguous pendant bank with both an upper and an interior placement, simultaneous reverse deletions with adverse first steps, and opposite inherited/independent repair successes on same-order edited graphs. A7 remains open on fixed D358 R₀. [Lead catalog](../evidence/validation/D401_A7_EXPLORATORY_RECONNAISSANCE/LEAD_CATALOG.md) · [Closeout](../evidence/validation/D401_A7_EXPLORATORY_RECONNAISSANCE/CLOSEOUT.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D401-A7-RECONNAISSANCE-LEADS",
  "title": "Pendant rank bands, reverse defects and relocation repair",
  "kind": "formulation",
  "status": "pending",
  "investigations": [
    "D401"
  ],
  "aliases": [
    "pendant rank band",
    "attachment atlas",
    "target-derived reverse compression",
    "commuting relocation",
    "nonfactorable reverse reductions"
  ],
  "mechanism": "Compare literal rank-gap contraction, exact cut and physical host readiness, and signed weight changes under commuting same-order edits.",
  "input": "Frozen named originals, independent graceful B sources, actual one/two-name removals and attachment menus, and named physical relocation squares.",
  "topology": "406 named graph roles in three coordinated Discovery branches, through order 128.",
  "domain": "Finite CPU/Radeon reconnaissance with exact independent CPU verification of retained positives. All results PROVISIONAL.",
  "ports": "Actual named retained parents, moved roots, former donors and receivers, ordered hole assignments and independently generated source maps.",
  "resources": "Literal source/target ranks, retained difference inventories, cut palettes, signed defect vectors and charged V5 moves.",
  "output": "Provisional mechanisms and matched literal examples for independent source selection, actual-host restoration and ordinary repair.",
  "exclusion": "No universal closure, arbitrary-source robustness, residual membership, certified exhaustion or new research authority.",
  "dependencies": [
    "K-D399-A7-COMPATIBILITY-LEADS",
    "K-D398-SHARED-CUT-SELECTION"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D401_A7_EXPLORATORY_RECONNAISSANCE/LEAD_CATALOG.md",
    "evidence/validation/D401_A7_EXPLORATORY_RECONNAISSANCE/SELECTED_RECEIPTS.json"
  ],
  "disposition": [
    "research/FINDINGS.md::## D401 A7 reconnaissance, provisional",
    "evidence/validation/D401_A7_EXPLORATORY_RECONNAISSANCE/CLOSEOUT.md"
  ],
  "navigation": [
    "evidence/validation/D401_A7_EXPLORATORY_RECONNAISSANCE/DECISION.md",
    "evidence/validation/D401_A7_EXPLORATORY_RECONNAISSANCE/SYNTHESIS.md",
    "evidence/validation/D401_A7_EXPLORATORY_RECONNAISSANCE/ACCOUNTING.md"
  ],
  "supersedes": []
}
```

## A7-CPS retained mathematical evidence

The Director accepts the ingestion, statistical reconciliation, implementation and finite custody, with the lead catalog PROVISIONAL. The Owner authorized research use at the verified scope. [Acceptance and provisional parity note](../evidence/validation/A7_CPS_RETAINED_EVIDENCE/DIRECTOR_ACCEPTANCE.md). The original `ENGINEERING_FIXTURE_ONLY` metadata remains as provenance. The indexed corpus has 11,795 checked finite witness occurrences, with exact reconstruction derivations, observed defects and scoped adverse controls. Source supply, prior chain output, joint target search and target-derived GPU reverses retain different genealogy. [Verification and counts](../evidence/validation/A7_CPS_RETAINED_EVIDENCE/VERIFICATION.md) · [Searchable lead catalog](../evidence/validation/A7_CPS_RETAINED_EVIDENCE/LEADS.md) · [Local index](../evidence/validation/A7_CPS_RETAINED_EVIDENCE/INDEX_GUIDE.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-A7-CPS-RETAINED-EVIDENCE",
  "investigations": [
    "A7-CPS"
  ],
  "kind": "formulation",
  "status": "pending",
  "title": "A7-CPS retained rank-insertion and spectral defect evidence",
  "aliases": [
    "A7-CPS",
    "nonextremal host",
    "separated-hole lifts",
    "multi-host reconstruction",
    "renewable chain",
    "one missing one repeat",
    "refinement controls"
  ],
  "mechanism": "Search exact retained rank-gap steps and signed spectrum defects with named graphs, physical hosts and source-lineage roles.",
  "input": "Pinned A7-CPS archive, detached summary and separate Director audit on named originals and actual induced smaller graphs.",
  "topology": "128 distinct named originals, with indexed profile, spine, branch multiplicity and pendant quotas.",
  "domain": "Retained verification of 11,795 positive occurrences, 18,014 chain steps and exact diagnostic and GPU records. Finite original-bound evidence.",
  "ports": "Actual deleted names, retained host and rank, ordered hole and cut slots, original edge weights and induced graph maps.",
  "resources": "Old and embedded ranks, sorted crossing indicators, both difference inventories, exact repeated-edge ownership and distinct source provenance.",
  "output": "Local SQLite lookup, explicit-lift and distinct-interface counts, exact near-solution dossiers and named candidate proof leads.",
  "exclusion": "No current scientific allocation, independent exhaustion, universal supply, ordinary coverage expansion or residual membership.",
  "dependencies": [
    "K-D401-A7-RECONNAISSANCE-LEADS",
    "K-D399-A7-COMPATIBILITY-LEADS",
    "K-D398-SHARED-CUT-SELECTION"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/A7_CPS_RETAINED_EVIDENCE/LEADS.md",
    "evidence/validation/A7_CPS_RETAINED_EVIDENCE/SELECTED_EXAMPLES.json"
  ],
  "disposition": [
    "research/FINDINGS.md::## A7-CPS retained mathematical evidence",
    "evidence/validation/A7_CPS_RETAINED_EVIDENCE/DIRECTOR_ACCEPTANCE.md",
    "evidence/validation/A7_CPS_RETAINED_EVIDENCE/VERIFICATION.md"
  ],
  "navigation": [
    "evidence/validation/A7_CPS_RETAINED_EVIDENCE/INDEX_GUIDE.md",
    "evidence/validation/A7_CPS_RETAINED_EVIDENCE/UNRESOLVED.md",
    "evidence/validation/A7_CPS_RETAINED_EVIDENCE/CUSTODY.json"
  ],
  "supersedes": []
}
```

## D402 signed rank reconstruction and canonical predecessors

Director-accepted at exact symbolic scope. [Separate acceptance](../evidence/validation/D403_RETAINED_SIGNED_RESCUE/D402_ACCEPTANCE.md). A single pendant deletion's cumulative weight discrepancy is its D281 inflation column. Pure ordered multi-leaf compression and signed block widths use exactly the surviving rows, with both palettes and actual original names restored. For the two-addition one-donor case the projected columns characterize all three literal graceful predecessor compressions. A common representative reduces to pure factorable restoration. Actual pinned source ranks and a guarded physical quota matching characterize the remaining smaller-source fiber. [Proofs](../evidence/validation/D402_SIGNED_RANK_RECONSTRUCTION/PROOFS.md) · [Independent challenge](../evidence/validation/D402_SIGNED_RANK_RECONSTRUCTION/MATH_REVIEW.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D402-SIGNED-RANK-RECONSTRUCTION",
  "investigations": [
    "D402"
  ],
  "kind": "conditional-consumer",
  "status": "accepted",
  "title": "Signed pendant blocks and canonical predecessors",
  "aliases": [
    "cumulative compression defects",
    "donor and recipient columns",
    "signed marked source fiber"
  ],
  "mechanism": "Strict rank-span shifts and surviving weight-block prefixes, with guarded colored matching before complete source assignment.",
  "input": "Independently graceful Q with actual pendant markers, or independently supplied marked source coordinates and exact compatible quota support.",
  "topology": "Retained actual parents, optional zero-width representatives and positive sibling groups. A one-donor two-addition log must preserve connected actual lobster topology.",
  "domain": "Ordinary gracefulness at fixed vertex-block and surviving edge-block order. A separate exact two-leaf compression relaxation allows isolated inversions.",
  "ports": "Actual retained physical sibling hosts and optional independently selectable auxiliary pendant.",
  "resources": "Complete rank and difference inventories, disjoint actual pendant names and exact physical quotas.",
  "output": "Exact conditional named reconstruction and three literal predecessor tests.",
  "exclusion": "No universal independent marked source selection, new coverage, unrestricted compression order or arbitrary-source robustness.",
  "dependencies": [
    "K-D281-SIBLING-RANK-INFLATION",
    "K-D282-WEIGHTED-BLOCK-RECONSTRUCTION",
    "K-D284-JOINT-DORMANT-BANKS",
    "K-D355-ADAPTIVE-RANK-GAP-INDUCTION",
    "K-D394-MARKED-CORE-JOINT-FIBER"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D402_SIGNED_RANK_RECONSTRUCTION/PROOFS.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D402 signed rank reconstruction and canonical predecessors",
    "evidence/validation/D402_SIGNED_RANK_RECONSTRUCTION/MATH_REVIEW.md",
    "evidence/validation/D403_RETAINED_SIGNED_RESCUE/D402_ACCEPTANCE.md"
  ],
  "navigation": [
    "evidence/validation/D402_SIGNED_RANK_RECONSTRUCTION/DECISION.md",
    "evidence/validation/D402_SIGNED_RANK_RECONSTRUCTION/CLOSEOUT.md"
  ],
  "supersedes": []
}
```

## D403 retained signed comparison and host-owned rank runs

All D403 Discovery is PROVISIONAL. The bounded comparison found no matched same-map signed rescue among eligible reported pure nonfindings. All recorded passes use a same-parent rank run for the donor and its sibling representative. The exact run theorem makes signed success equivalent to adjacent pure readiness on that identical source within this subdomain. A separately reviewed double-star formula proves same-map rescue on a family with a different graceful predecessor. The Director accepts the independently reviewed symbolic scope and finite Discovery custody. [Separate acceptance](../evidence/validation/D404_MATCHING_DEFICIENCY_DESCENT/D403_ACCEPTANCE.md). [Synthesis](../evidence/validation/D403_RETAINED_SIGNED_RESCUE/SYNTHESIS.md) · [Independent audit](../evidence/validation/D403_RETAINED_SIGNED_RESCUE/AUDIT.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D403-SIGNED-RANK-RUN",
  "investigations": [
    "D403"
  ],
  "kind": "conditional-consumer",
  "status": "accepted",
  "title": "Host-owned rank runs and signed compatibility",
  "aliases": [
    "same-map pure reduction",
    "signed rescue through a new predecessor"
  ],
  "mechanism": "Equality of donor and recipient columns on a contiguous interval owned by the same actual pendant host.",
  "input": "Independently graceful named source, actual unit restoration log and a donor/representative pair in one host-owned rank run.",
  "topology": "Actual sibling run at any retained host, with a distinct actual representative at the restoration host.",
  "domain": "Exact same-map equivalence within the run hypothesis. The symbolic double-star rescue is an independent example outside that hypothesis.",
  "ports": "Preserve donor parent, retained sibling representative and the actual incoming host.",
  "resources": "Strict rank intervals, actual pendant weights and both complete graceful alphabets.",
  "output": "Exact pure adjacent readiness criterion and reduction of the corresponding signed guard.",
  "exclusion": "No universal compatible source selection, additional ordinary coverage, certified computational exhaustion or residual membership.",
  "dependencies": [
    "K-D402-SIGNED-RANK-RECONSTRUCTION",
    "K-D355-ADAPTIVE-RANK-GAP-INDUCTION"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D403_RETAINED_SIGNED_RESCUE/SYNTHESIS.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D403 retained signed comparison and host-owned rank runs",
    "evidence/validation/D403_RETAINED_SIGNED_RESCUE/MATH_REVIEW.md",
    "evidence/validation/D404_MATCHING_DEFICIENCY_DESCENT/D403_ACCEPTANCE.md"
  ],
  "navigation": [
    "evidence/validation/D403_RETAINED_SIGNED_RESCUE/DECISION.md",
    "evidence/validation/D403_RETAINED_SIGNED_RESCUE/CLOSEOUT.md"
  ],
  "supersedes": []
}
```

## D404 named matching-deficiency descent and reverse scope

Director-accepted at exact symbolic and finite custody scope. [Separate acceptance](../evidence/validation/D405_SIMULTANEOUS_DEFICIENCY_RECONSTRUCTION/D404_ACCEPTANCE.md). A maximum matching decomposes by actual positive pendant hosts and zero-quota core paths. Each prescribed named descent reduces deficiency by one and inherits actual matching ancestry, ending at an independently graceful perfect base. Exact fixed-order subdivision and full local release have strong-source obstructions. One distinct named path log supplies a constructive local rescue. All finite D404 outcomes remain PROVISIONAL and no ordinary domain expands. [Proofs](../evidence/validation/D404_MATCHING_DEFICIENCY_DESCENT/PROOFS.md) · [Synthesis](../evidence/validation/D404_MATCHING_DEFICIENCY_DESCENT/SYNTHESIS.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D404-MATCHING-DEFICIENCY-DESCENT",
  "investigations": [
    "D404"
  ],
  "kind": "conditional-consumer",
  "status": "accepted",
  "title": "Matching-deficiency descent and independent perfect endpoint",
  "aliases": [
    "zero-quota runs",
    "physical suppression",
    "paired-base reverse geometry"
  ],
  "mechanism": "Exact pendant surplus and odd zero path deficit with named one-step reduction and contree matching lift.",
  "input": "Actual finite lobster with named core and physical pendant quotas. Reverse menus additionally require a compatible independent graceful smaller map.",
  "topology": "Surplus leaf deletion, off-spine terminal suppression and internal degree-two suppression at a registered odd zero-run position.",
  "domain": "Universal structural nonsingleton descent and exact conditional fixed-order or D310 reverse tests.",
  "ports": "Actual surviving merger host, recorded connector and original names, with exact local release.",
  "resources": "Matching deficiency, physical pairs, label and difference palettes and exact selected inverse geometry.",
  "output": "Perfect matching terminal graph with independently graceful map, structural matching inheritance and scoped reconstruction bounds and obstructions.",
  "exclusion": "No universal inverse selection, fixed log robustness, residual membership, numerical promotion or ordinary coverage expansion.",
  "dependencies": [
    "K-D310-CORE-EDGE-ADAPTIVE-SPLIT",
    "K-D312-PHASE-BALANCED-TWO-LANE",
    "K-D343-AUXILIARY-MATCHING-COMPRESSION",
    "K-D355-ADAPTIVE-RANK-GAP-INDUCTION"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D404_MATCHING_DEFICIENCY_DESCENT/PROOFS.md",
    "evidence/validation/D404_MATCHING_DEFICIENCY_DESCENT/SYNTHESIS.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D404 named matching-deficiency descent and reverse scope",
    "evidence/validation/D404_MATCHING_DEFICIENCY_DESCENT/MATH_REVIEW.md",
    "evidence/validation/D405_SIMULTANEOUS_DEFICIENCY_RECONSTRUCTION/D404_ACCEPTANCE.md"
  ],
  "navigation": [
    "evidence/validation/D404_MATCHING_DEFICIENCY_DESCENT/CLOSEOUT.md",
    "evidence/validation/D404_MATCHING_DEFICIENCY_DESCENT/DECISION.md"
  ],
  "supersedes": []
}
```

## D405 simultaneous named reconstruction and exact scope

Director-accepted at its exact symbolic and finite custody scope. [Separate acceptance](../evidence/validation/D406_INDEPENDENT_SOURCE_SLOT_ALLOCATION/D405_ACCEPTANCE.md). Different odd runs support disjoint suppressed names and exact simultaneous physical reconstruction. Exact cumulative and total accounting, parity/detour restrictions and a joint palette criterion allow nongraceful intermediates. The public two-terminal crossed-payment witness has no factor through its eligible retained logs and maps while preserving old weight order. All numerical outcomes are PROVISIONAL. [Proofs](../evidence/validation/D405_SIMULTANEOUS_DEFICIENCY_RECONSTRUCTION/PROOFS.md) · [Synthesis](../evidence/validation/D405_SIMULTANEOUS_DEFICIENCY_RECONSTRUCTION/SYNTHESIS.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D405-SIMULTANEOUS-DEFICIENCY-RECONSTRUCTION",
  "investigations": [
    "D405"
  ],
  "kind": "conditional-consumer",
  "status": "accepted",
  "title": "Simultaneous named deficiency batches and physical joint palettes",
  "aliases": [
    "subdivision gap conservation",
    "restored middle quota",
    "crossed clean-cut payments"
  ],
  "mechanism": "Independent physical suppression supports, exact rank-hole embedding and cumulative accounting, then dependent subdivision receipts and colored pendant quotas.",
  "input": "Actual named deficiency window with independently graceful smaller source, actual suppression and pendant logs, and chosen order-preserving rank gaps.",
  "topology": "Internal subdivision, terminal subdivision or physical source rename, and restored former surplus leaves at actual parents.",
  "domain": "Exact conditional arbitrary finite batch allocation, scoped parity, extent, interval and clean-cut restrictions; finite retained windows only for Discovery.",
  "ports": "Actual bypass endpoints, marked terminal centers, source-token renamings and quota hosts.",
  "resources": "Actual vertex ranks, missing differences, old owner crossings, paired subdivision payments, physical host quotas.",
  "output": "Exact preserved original topology with both complete spectra when a compatible joint allocation exists.",
  "exclusion": "No universal existence, numerical promotion, restriction of ordinary proof architectures or ordinary coverage expansion.",
  "dependencies": [
    "K-D404-MATCHING-DEFICIENCY-DESCENT",
    "K-D310-CORE-EDGE-ADAPTIVE-SPLIT",
    "K-D355-ADAPTIVE-RANK-GAP-INDUCTION"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D405_SIMULTANEOUS_DEFICIENCY_RECONSTRUCTION/PROOFS.md",
    "evidence/validation/D405_SIMULTANEOUS_DEFICIENCY_RECONSTRUCTION/SYNTHESIS.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D405 simultaneous named reconstruction and exact scope",
    "evidence/validation/D405_SIMULTANEOUS_DEFICIENCY_RECONSTRUCTION/MATH_REVIEW.md",
    "evidence/validation/D406_INDEPENDENT_SOURCE_SLOT_ALLOCATION/D405_ACCEPTANCE.md"
  ],
  "navigation": [
    "evidence/validation/D405_SIMULTANEOUS_DEFICIENCY_RECONSTRUCTION/CLOSEOUT.md",
    "evidence/validation/D405_SIMULTANEOUS_DEFICIENCY_RECONSTRUCTION/DECISION.md"
  ],
  "supersedes": []
}
```

## D406 independent source geometry and exact slot allocation

Director-accepted at exact symbolic and finite custody scope. [Separate acceptance](../evidence/validation/D407_MATCHING_SPECTRAL_RIGIDITY/D406_ACCEPTANCE.md). Actual strong-contree sweep families are independent, with joint allocation governed by exact physical group and difference covers. A same-phase exchange can change only the restored payment, and five historical fixed-source blocks lift under alternate canonical sweeps. The finite outcomes remain PROVISIONAL. [Proofs](../evidence/validation/D406_INDEPENDENT_SOURCE_SLOT_ALLOCATION/PROOFS.md) · [Synthesis](../evidence/validation/D406_INDEPENDENT_SOURCE_SLOT_ALLOCATION/SYNTHESIS.md) · [Literature correction](../evidence/validation/D406_INDEPENDENT_SOURCE_SLOT_ALLOCATION/LITERATURE.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D406-INDEPENDENT-SOURCE-SLOT-ALLOCATION",
  "investigations": [
    "D406"
  ],
  "kind": "conditional-consumer",
  "status": "accepted",
  "title": "Independent contree slots and exact joint reconstruction",
  "aliases": [
    "same-phase slot exchange",
    "marked-group slot selection",
    "strong source family"
  ],
  "mechanism": "Contree sweep slots and rank-free matching orientation supply graceful sources. Actual fixed and per-group edge rows consume the target spectrum jointly.",
  "input": "Actual perfect-matching lobster, oriented contree path covering nonleaves, named D405 compatible physical inverse, supplied cuts and hole assignment.",
  "topology": "Genuine matched pairs, actual nonmatching connectors, literal or renamed subdivisions, and actual pendant hosts including placed middles.",
  "domain": "Exact conditional fixed-geometry slot allocation for finite batches. Strong sweep families independently available under the perfect-matching premise.",
  "ports": "Actual path hosts, independent matched source groups, terminal name images and restored physical incidences.",
  "resources": "Each group slot and each physical final difference exactly once, with weighted owner coupling or a prescribed-payment matching subcase.",
  "output": "Compatible strong source and exact named original where a cover exists, with fixed-geometry marked-group parameter bound.",
  "exclusion": "No universal compatible supply, canonical necessity, numeric promotion or accepted ordinary coverage expansion.",
  "dependencies": [
    "K-D405-SIMULTANEOUS-DEFICIENCY-RECONSTRUCTION",
    "K-D404-MATCHING-DEFICIENCY-DESCENT",
    "K-D355-ADAPTIVE-RANK-GAP-INDUCTION"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D406_INDEPENDENT_SOURCE_SLOT_ALLOCATION/PROOFS.md",
    "evidence/validation/D406_INDEPENDENT_SOURCE_SLOT_ALLOCATION/SYNTHESIS.md",
    "evidence/validation/D406_INDEPENDENT_SOURCE_SLOT_ALLOCATION/LITERATURE.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D406 independent source geometry and exact slot allocation",
    "evidence/validation/D406_INDEPENDENT_SOURCE_SLOT_ALLOCATION/MATH_REVIEW.md",
    "evidence/validation/D407_MATCHING_SPECTRAL_RIGIDITY/D406_ACCEPTANCE.md"
  ],
  "navigation": [
    "evidence/validation/D406_INDEPENDENT_SOURCE_SLOT_ALLOCATION/CLOSEOUT.md",
    "evidence/validation/D406_INDEPENDENT_SOURCE_SLOT_ALLOCATION/DECISION.md"
  ],
  "supersedes": []
}
```

## D407 matching spectral rigidity and independent source release

The Director accepts the independently reviewed symbolic results and finite evidence custody at exact scope. [Separate acceptance](../evidence/validation/D408_JOINT_SPECTRAL_SELECTION/D407_ACCEPTANCE.md). The exact square and first moments characterize strong perfect-matching maps and impose a sharp minimum nonzero displacement of six with explicit ownership exchange. All graceful contree maps lift to the full strong source family. Actual three-group releases have exact changed-owner conditions with scoped independent arm and path constructions. The completed finite comparison has 321 independently checked source occurrences and six independently checked target positives in two comparison contexts. Both source lanes recover the same C00 comparison reference log. All Discovery remains PROVISIONAL. [Proofs](../evidence/validation/D407_MATCHING_SPECTRAL_RIGIDITY/PROOFS.md) · [Synthesis](../evidence/validation/D407_MATCHING_SPECTRAL_RIGIDITY/SYNTHESIS.md) · [Audit](../evidence/validation/D407_MATCHING_SPECTRAL_RIGIDITY/AUDIT.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D407-MATCHING-SPECTRAL-RIGIDITY",
  "investigations": [
    "D407"
  ],
  "kind": "conditional-consumer",
  "status": "accepted",
  "title": "Matching spectral rigidity and independent source release",
  "aliases": [
    "strong source characterization",
    "alternating complement cycles",
    "matching displacement",
    "three-group release"
  ],
  "mechanism": "Complete-alphabet moments characterize the strong family; alternating cycles and exact changed-owner palettes control physical release.",
  "input": "A genuine perfect matching and an actual vertex bijection for the moment identities; an independent graceful strong source and complete released label inventories for a local switch.",
  "topology": "Actual matched pairs, contree connectors, fixed hosts and changed physical owners.",
  "domain": "Exact strong source characterization, sharp nonstrong displacement restriction and scoped independent arm and path constructions.",
  "ports": "Physical pair endpoint phase, zero-host arms, and named changed and boundary connectors.",
  "resources": "Exact vertex ranks, complementary pair indices, genuine matching weights, affected connector weights and any shared-edge corrections.",
  "output": "Exact spectral restrictions, independent sources at the constructive premises and a precise local release criterion.",
  "exclusion": "General compatible selection, target restoration necessity and accepted ordinary supplier expansion remain unresolved. Discovery is provisional.",
  "dependencies": [
    "K-D406-INDEPENDENT-SOURCE-SLOT-ALLOCATION",
    "K-D405-SIMULTANEOUS-DEFICIENCY-RECONSTRUCTION",
    "K-D404-MATCHING-DEFICIENCY-DESCENT"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D407_MATCHING_SPECTRAL_RIGIDITY/PROOFS.md",
    "evidence/validation/D407_MATCHING_SPECTRAL_RIGIDITY/SYNTHESIS.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D407 matching spectral rigidity and independent source release",
    "evidence/validation/D407_MATCHING_SPECTRAL_RIGIDITY/MATH_REVIEW.md",
    "evidence/validation/D408_JOINT_SPECTRAL_SELECTION/D407_ACCEPTANCE.md"
  ],
  "navigation": [
    "evidence/validation/D407_MATCHING_SPECTRAL_RIGIDITY/CLOSEOUT.md",
    "evidence/validation/D407_MATCHING_SPECTRAL_RIGIDITY/DECISION.md"
  ],
  "supersedes": []
}
```

## D408 joint spectral selection and defective ordinary reconstruction

The Director accepts the independently reviewed symbolic results and exact finite custody. [Separate acceptance](../evidence/validation/D409_DEFECT_TOLERANT_AUXILIARY_QUOTIENT/D408_ACCEPTANCE.md). The reviewed work supplies the nested mandatory matching palette, exact marked-owner bound, numerical band and exact joint physical allocation, and the scoped anchored exterior defective quotient construction. A complete restricted geometry may force positive old repetition excess under the final surviving connector palette. The finite comparison yielded four G and seven D positives in four historical contexts, with two D-positive complete restricted G nonfindings and nine capped jobs. All Discovery remains PROVISIONAL at this finite scope. [Proofs](../evidence/validation/D408_JOINT_SPECTRAL_SELECTION/PROOFS.md) · [Synthesis](../evidence/validation/D408_JOINT_SPECTRAL_SELECTION/SYNTHESIS.md) · [Audit](../evidence/validation/D408_JOINT_SPECTRAL_SELECTION/AUDIT.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D408-JOINT-SPECTRAL-SELECTION",
  "investigations": [
    "D408"
  ],
  "kind": "conditional-consumer",
  "status": "accepted",
  "title": "Joint complementary spectral selection and defective exterior supply",
  "aliases": [
    "mandatory matched palette",
    "connector transport band",
    "forced old repetitions",
    "anchored exterior subdivision"
  ],
  "mechanism": "Nested complementary intervals fix the radial palette; marked physical owners and bounded connector transport isolate actual residual permissions.",
  "input": "An actual perfect-matching tree and named D405 transport. Exterior supplier takes the specified quotient leaf and an independently graceful remaining quotient anchored at its actual host.",
  "topology": "Genuine matched pairs, actual same-phase connectors, literal subdivision owners, terminal names and physical restored hosts.",
  "domain": "Exact complementary G/D allocation, numerical band and defect screens, and independent one-exterior-subdivision supply at anchored leaf-quotient premises.",
  "ports": "Marked restored, erased and retained physical owners with actual rank order.",
  "resources": "Rank slots, mandatory radial weights, physical new legs and the exact connector inventory.",
  "output": "Exact ordinary target witness at supplied jointly feasible geometry or independently supplied exterior premises, with reported finite contrasts at registered roles.",
  "exclusion": "General compatible independent selection and unrestricted ordinary coverage remain open. Discovery PROVISIONAL.",
  "dependencies": [
    "K-D407-MATCHING-SPECTRAL-RIGIDITY",
    "K-D406-INDEPENDENT-SOURCE-SLOT-ALLOCATION",
    "K-D405-SIMULTANEOUS-DEFICIENCY-RECONSTRUCTION"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D408_JOINT_SPECTRAL_SELECTION/PROOFS.md",
    "evidence/validation/D408_JOINT_SPECTRAL_SELECTION/SYNTHESIS.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D408 joint spectral selection and defective ordinary reconstruction",
    "evidence/validation/D408_JOINT_SPECTRAL_SELECTION/MATH_REVIEW.md",
    "evidence/validation/D409_DEFECT_TOLERANT_AUXILIARY_QUOTIENT/D408_ACCEPTANCE.md"
  ],
  "navigation": [
    "evidence/validation/D408_JOINT_SPECTRAL_SELECTION/DECISION.md",
    "evidence/validation/D408_JOINT_SPECTRAL_SELECTION/CLOSEOUT.md"
  ],
  "supersedes": []
}
```

## D409 defect-tolerant matched compression and independent grafts

The Director accepts the independently reviewed symbolic results and exact finite custody. [Separate acceptance](../evidence/validation/D410_INDEPENDENT_PARITY_BANK_RELEASE/D409_ACCEPTANCE.md). The reviewed work supplies the exact arbitrary-quotient compression palette, two-hole defect restrictions, the fixed-slot P6 separation, the two matching classes of the D343 obstruction and the rooted inverse-doubling quota cycles. The finite G/D comparison produced 22 G and 27 D checked certificates across eight named originals with 15 INCOMPLETE jobs, one completed restricted D nonfinding and one mathematically inapplicable D slot. All Discovery stays PROVISIONAL at this finite scope. [Proofs](../evidence/validation/D409_DEFECT_TOLERANT_AUXILIARY_QUOTIENT/PROOFS.md) · [Synthesis](../evidence/validation/D409_DEFECT_TOLERANT_AUXILIARY_QUOTIENT/SYNTHESIS.md) · [Audit](../evidence/validation/D409_DEFECT_TOLERANT_AUXILIARY_QUOTIENT/AUDIT.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D409-DEFECT-TOLERANT-AUXILIARY-QUOTIENT",
  "investigations": [
    "D409"
  ],
  "kind": "conditional-consumer",
  "status": "accepted",
  "title": "Defect-tolerant named auxiliary quotient compression and independent grafts",
  "aliases": [
    "auxiliary compression palette",
    "inverse doubling quota cycles",
    "defective auxiliary quotient",
    "two-deletion crossing windows"
  ],
  "mechanism": "Nested genuine intervals pay the compressed odd complement independently. Actual compressed connectors must exactly fill the remaining even-rank bins.",
  "input": "Actual named lobster, a nonleaf-saturating matching, temporary mates at unmatched leaves and an actual quotient rank map. The graft supplier starts from an independent successful seed with a genuine zero witness port.",
  "topology": "Genuine matching groups, actual same-phase connectors, physical unmatched-leaf hosts and rooted two-host grafts.",
  "domain": "Exact fixed-matching compression criterion with arbitrary quotient ranks; scoped infinite star obstruction and renewable independently supplied grafts.",
  "ports": "Physical retained zero port, both host phases and actual temporary-owner intervals.",
  "resources": "Actual quotient ranks, phase slots, temporary endpoint labels, deleted radial weights and required compressed connector bins.",
  "output": "Exact named original when both inventories close; independent selectable unequal auxiliary quotas in the proved graft family.",
  "exclusion": "Universal compatible selection and ordinary coverage expansion remain unresolved. The finite comparison is provisional.",
  "dependencies": [
    "K-D408-JOINT-SPECTRAL-SELECTION",
    "K-D407-MATCHING-SPECTRAL-RIGIDITY",
    "K-D404-MATCHING-DEFICIENCY-DESCENT"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D409_DEFECT_TOLERANT_AUXILIARY_QUOTIENT/PROOFS.md",
    "evidence/validation/D409_DEFECT_TOLERANT_AUXILIARY_QUOTIENT/SYNTHESIS.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D409 defect-tolerant matched compression and independent grafts",
    "evidence/validation/D409_DEFECT_TOLERANT_AUXILIARY_QUOTIENT/MATH_REVIEW.md",
    "evidence/validation/D410_INDEPENDENT_PARITY_BANK_RELEASE/D409_ACCEPTANCE.md"
  ],
  "navigation": [
    "evidence/validation/D409_DEFECT_TOLERANT_AUXILIARY_QUOTIENT/DECISION.md",
    "evidence/validation/D409_DEFECT_TOLERANT_AUXILIARY_QUOTIENT/CLOSEOUT.md"
  ],
  "supersedes": []
}
```

## D410 independent parity-bank release

Independently reviewed symbolic Development supplies the common-host cyclic bypass, exact phase-word characterization, general matching moments, compatibility of the exterior graft with a noncomplementary eligible seed and exact one-bank resource allocation. The finite comparison produced six nonidentity occurrences, including three checked positives outside completed matched structured menus, and six identity controls. All Discovery is PROVISIONAL. The Director accepts the exact symbolic and finite custody scopes. [Acceptance](../evidence/validation/D411_ORIGINAL_SIZED_GAP_SELECTION/D410_ACCEPTANCE.md) · [Proofs](../evidence/validation/D410_INDEPENDENT_PARITY_BANK_RELEASE/PROOFS.md) · [Synthesis](../evidence/validation/D410_INDEPENDENT_PARITY_BANK_RELEASE/SYNTHESIS.md) · [Closeout](../evidence/validation/D410_INDEPENDENT_PARITY_BANK_RELEASE/CLOSEOUT.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D410-INDEPENDENT-PARITY-BANK-RELEASE",
  "investigations": [
    "D410"
  ],
  "kind": "conditional-consumer",
  "status": "accepted",
  "title": "Independent parity-bank release, cyclic supply and compatible exterior grafts",
  "aliases": [
    "parity bank permutation",
    "cyclic bank bypass",
    "temporary phase word",
    "retained parity connector allocation"
  ],
  "mechanism": "Fix physical phases and one rank bank, then consume both the exact surviving free slots and actual remaining edge differences after temporary compression.",
  "input": "Actual nonleaf-saturating matching, temporary mates, a fixed rank bank or independently supplied graft seed and eligible physical port.",
  "topology": "Genuine matching groups, unmatched pendant names, physical same-phase connectors, and independently supplied common-host or rooted graft cases.",
  "domain": "Exact named conditional bank allocation; special independent cyclic common-host and eligible noncomplementary graft constructions.",
  "ports": "Genuine surviving zero port, actual temporary mate phase, fixed bank and endpoint roles.",
  "resources": "Exact surviving rank slots, temporarily omitted positions, actual edge owners, and difference spectrum.",
  "output": "Named graceful original on checked success; independent renewal on the proved graft interface.",
  "exclusion": "Separate Hall conditions and the sampled fixed banks do not supply universal compatible choice. All finite Discovery remains provisional.",
  "dependencies": [
    "K-D409-DEFECT-TOLERANT-AUXILIARY-QUOTIENT",
    "K-D407-MATCHING-SPECTRAL-RIGIDITY"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D410_INDEPENDENT_PARITY_BANK_RELEASE/PROOFS.md",
    "evidence/validation/D410_INDEPENDENT_PARITY_BANK_RELEASE/SYNTHESIS.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D410 independent parity-bank release",
    "evidence/validation/D410_INDEPENDENT_PARITY_BANK_RELEASE/MATH_REVIEW.md",
    "evidence/validation/D411_ORIGINAL_SIZED_GAP_SELECTION/D410_ACCEPTANCE.md",
    "evidence/validation/D410_INDEPENDENT_PARITY_BANK_RELEASE/CLOSEOUT.md"
  ],
  "navigation": [
    "evidence/validation/D410_INDEPENDENT_PARITY_BANK_RELEASE/DECISION.md",
    "evidence/validation/D410_INDEPENDENT_PARITY_BANK_RELEASE/ADMISSION.md"
  ],
  "supersedes": []
}
```

## D411 original-sized component gaps and named reconstruction

Reviewed symbolic Development supplies exact phase-gap and capacity recovery, integral interval geometry, an independently anchored smaller-bank fixed-weight construction, and exact ordered component and free-bank reconstruction. The bounded comparison retained five checked positives, including two G positives outside complete matched C scopes. Three G lanes inherited a C positive, six jobs are INCOMPLETE and one role completed a restricted C/G nonfinding. Discovery remains PROVISIONAL. The Director accepts the exact symbolic and finite custody scope. [Acceptance](../evidence/validation/D412_GENUINE_BASE_INTERIOR_GAPS/D411_ACCEPTANCE.md) [Proofs](../evidence/validation/D411_ORIGINAL_SIZED_GAP_SELECTION/PROOFS.md) · [Synthesis](../evidence/validation/D411_ORIGINAL_SIZED_GAP_SELECTION/SYNTHESIS.md) · [Closeout](../evidence/validation/D411_ORIGINAL_SIZED_GAP_SELECTION/CLOSEOUT.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D411-ORIGINAL-SIZED-GAP-SELECTION",
  "investigations": [
    "D411"
  ],
  "kind": "conditional-consumer",
  "status": "accepted",
  "title": "Anchored original-sized bank geometry and exact component reconstruction",
  "aliases": [
    "phase-gap support",
    "fixed-bank interval integrality",
    "component translations",
    "actual maximum-edge owner"
  ],
  "mechanism": "Independently choose fixed bank weights and relative components, restore integral coordinate gaps, then allocate actual remaining slots and differences under an oriented original extremal edge.",
  "input": "Actual nonleaf-saturating matching, physical bank, named order, independently prescribed fixed-edge weights and optional anchor bounds.",
  "topology": "Matched caterpillar genuine backbone, actual same-phase fixed components, actual free connector forest and prescribed real extremal edge.",
  "domain": "Universal independent anchored partial smaller-bank geometry on the stated matching class; exact C/G consumer and observed finite contrasts.",
  "ports": "Oriented maximum owner, exterior split, all actual named matched endpoints.",
  "resources": "Exact free coordinate slots, temporary raw positions by actual phase, fixed weights and remaining original spectrum.",
  "output": "Named original graceful certificate on joint success; anchored phase-feasible fixed-bank initialization independently of a full target solution.",
  "exclusion": "Universal coupled free-bank compatibility and ordinary coverage expansion remain unresolved. Discovery is PROVISIONAL.",
  "dependencies": [
    "K-D410-INDEPENDENT-PARITY-BANK-RELEASE",
    "K-D409-DEFECT-TOLERANT-AUXILIARY-QUOTIENT",
    "K-D407-MATCHING-SPECTRAL-RIGIDITY"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D411_ORIGINAL_SIZED_GAP_SELECTION/PROOFS.md",
    "evidence/validation/D411_ORIGINAL_SIZED_GAP_SELECTION/SYNTHESIS.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D411 original-sized component gaps and named reconstruction",
    "evidence/validation/D411_ORIGINAL_SIZED_GAP_SELECTION/MATH_REVIEW.md",
    "evidence/validation/D412_GENUINE_BASE_INTERIOR_GAPS/D411_ACCEPTANCE.md",
    "evidence/validation/D411_ORIGINAL_SIZED_GAP_SELECTION/CLOSEOUT.md"
  ],
  "navigation": [
    "evidence/validation/D411_ORIGINAL_SIZED_GAP_SELECTION/DECISION.md",
    "evidence/validation/D411_ORIGINAL_SIZED_GAP_SELECTION/ADMISSION.md"
  ],
  "supersedes": []
}
```

## D412 genuine-base reconstruction and interior coefficients

Reviewed symbolic Development supplies actual anchored matched bases, arbitrary simultaneous rank gaps, exact exterior-tail factorization and a scoped independent central interior construction. The comparison completed 46 fixed-order jobs, yielding 23 positive orders across seven exact roles, 251 positive geometries, 281 host-pool terms, and checked old-weight inversion, even-positive and independently defective-supply mechanisms. Discovery remains PROVISIONAL. The Director accepts exact symbolic and finite custody scope. [Acceptance](../evidence/validation/D413_MAXIMUM_MATCHING_DONOR_SELECTION/D412_ACCEPTANCE.md). [Proofs](../evidence/validation/D412_GENUINE_BASE_INTERIOR_GAPS/PROOFS.md) · [Synthesis](../evidence/validation/D412_GENUINE_BASE_INTERIOR_GAPS/SYNTHESIS.md) · [Closeout](../evidence/validation/D412_GENUINE_BASE_INTERIOR_GAPS/CLOSEOUT.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D412-GENUINE-BASE-INTERIOR-GAPS",
  "investigations": [
    "D412"
  ],
  "kind": "conditional-consumer",
  "status": "accepted",
  "title": "Anchored genuine bases, exact exterior factor and interior quota coefficients",
  "aliases": [
    "ordered genuine-base extension",
    "exterior-tail factor",
    "interior gap nonvanishing",
    "positive even host-pool coefficient"
  ],
  "mechanism": "Independently select an actual perfect-matched base order and count ordered host-pool reconstruction through exact gap inventories, tail peeling and joint difference consumption.",
  "input": "Actual nonleaf-saturating matching, actual unmatched leaf hosts, and independently supplied complete order of the retained named base.",
  "topology": "Genuine matched caterpillar contree, actual terminal matched pair or general physical pendant quotas.",
  "domain": "Exact fixed-order count factor on any actual admitted base. Independent central interior supply on path contrees with the stated terminal-pair quota scope.",
  "ports": "Actual adjacent base extrema, oriented genuine zero/mate anchor, and actual restored leaf hosts.",
  "resources": "Gap vector, literal retained payments, residual rank and weight inventories, physical host quotas.",
  "output": "Exact scoped compatible host-pool coefficient and verified named representatives on a positive geometry.",
  "exclusion": "Universal joint coefficient positivity on fixed D358 R₀ remains open. Finite Discovery is PROVISIONAL.",
  "dependencies": [
    "K-D411-ORIGINAL-SIZED-GAP-SELECTION",
    "K-D407-MATCHING-SPECTRAL-RIGIDITY"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D412_GENUINE_BASE_INTERIOR_GAPS/PROOFS.md",
    "evidence/validation/D412_GENUINE_BASE_INTERIOR_GAPS/SYNTHESIS.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D412 genuine-base reconstruction and interior coefficients",
    "evidence/validation/D412_GENUINE_BASE_INTERIOR_GAPS/MATH_REVIEW.md",
    "evidence/validation/D413_MAXIMUM_MATCHING_DONOR_SELECTION/D412_ACCEPTANCE.md",
    "evidence/validation/D412_GENUINE_BASE_INTERIOR_GAPS/CLOSEOUT.md"
  ],
  "navigation": [
    "evidence/validation/D412_GENUINE_BASE_INTERIOR_GAPS/DECISION.md",
    "evidence/validation/D412_GENUINE_BASE_INTERIOR_GAPS/ADMISSION.md"
  ],
  "supersedes": []
}
```

## D413 maximum donor matching and quota-adaptive gap supply

Reviewed symbolic Development supplies exact maximum saturated donor matchings, independent quota/slot objectives, a single-central-gap obstruction and a scoped distributed clean-cut construction. The bounded comparison completed 47 new orders and reused two exact D412 fibers. Forty-one orders are positive with 341 positive geometries and 370 host-pool terms. All Discovery remains PROVISIONAL. The Director accepts exact symbolic and finite custody scope. [Acceptance](../evidence/validation/D414_NESTED_MATCHED_STAR_BLOCKS/D413_ACCEPTANCE.md) · [Proofs](../evidence/validation/D413_MAXIMUM_MATCHING_DONOR_SELECTION/PROOFS.md) · [Synthesis](../evidence/validation/D413_MAXIMUM_MATCHING_DONOR_SELECTION/SYNTHESIS.md) · [Closeout](../evidence/validation/D413_MAXIMUM_MATCHING_DONOR_SELECTION/CLOSEOUT.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D413-MAXIMUM-MATCHING-DONOR-SELECTION",
  "investigations": [
    "D413"
  ],
  "kind": "conditional-consumer",
  "status": "accepted",
  "title": "Maximum nonleaf-saturating donor selection and distributed clean gap restoration",
  "aliases": [
    "maximum matching donor",
    "odd zero-run donor",
    "quota-ranked contree slots",
    "central gap obstruction",
    "distributed clean cuts"
  ],
  "mechanism": "Match odd zero runs to adjacent positive donors, fix actual residual quotas, independently arrange genuine contree slots and use available clean cuts or exact joint gap allocation.",
  "input": "Actual named lobster with actual nonleaf core and pendant quotas; distributed criterion also requires the stated fully crossing strong base and host-side clean thresholds.",
  "topology": "Named odd zero-quota path components and their available positive donors, with genuine matched-base contree and physical host incidences.",
  "domain": "Exact maximum saturated matching characterization and quota optimum for actual lobsters (with elementary cases); fixed-sweep offset optimum and scoped sufficient distributed-gap reconstruction.",
  "ports": "Each odd zero run exposes an actual odd-positioned vertex, with opposite-side clean cuts and actual active pendant hosts in the distributed theorem.",
  "resources": "Actual donor matching, host quotas, genuine rank slots, retained spectrum and gap-dependent host pools.",
  "output": "Independent donor, quota and slot supply with exact scoped sufficient distributed reconstruction; finite coefficient contrasts.",
  "exclusion": "Joint positive reconstruction across the fixed original D358 residual remains open. All computational results are PROVISIONAL and the symbolic scope is Director-accepted.",
  "dependencies": [
    "K-D412-GENUINE-BASE-INTERIOR-GAPS",
    "K-D411-ORIGINAL-SIZED-GAP-SELECTION",
    "K-D407-MATCHING-SPECTRAL-RIGIDITY"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D413_MAXIMUM_MATCHING_DONOR_SELECTION/PROOFS.md",
    "evidence/validation/D413_MAXIMUM_MATCHING_DONOR_SELECTION/SYNTHESIS.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D413 maximum donor matching and quota-adaptive gap supply",
    "evidence/validation/D413_MAXIMUM_MATCHING_DONOR_SELECTION/MATH_REVIEW.md",
    "evidence/validation/D414_NESTED_MATCHED_STAR_BLOCKS/D413_ACCEPTANCE.md",
    "evidence/validation/D413_MAXIMUM_MATCHING_DONOR_SELECTION/CLOSEOUT.md"
  ],
  "navigation": [
    "evidence/validation/D413_MAXIMUM_MATCHING_DONOR_SELECTION/DECISION.md",
    "evidence/validation/D413_MAXIMUM_MATCHING_DONOR_SELECTION/ADMISSION.md"
  ],
  "supersedes": []
}
```

## D414 independent nested matched-star spectra and weighted quotient supply

Reviewed symbolic Development allocates internal matched-star spectra independently and derives exact weighted connector, quota-cone, path and correlated-quota results. One bounded comparison completed all 81 jobs with 397 compatible frames, 349 defective-compression positive frames and 35 full-support strong frames. All Discovery remains PROVISIONAL. [Proofs](../evidence/validation/D414_NESTED_MATCHED_STAR_BLOCKS/PROOFS.md) · [Synthesis](../evidence/validation/D414_NESTED_MATCHED_STAR_BLOCKS/SYNTHESIS.md) · [Closeout](../evidence/validation/D414_NESTED_MATCHED_STAR_BLOCKS/CLOSEOUT.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D414-NESTED-MATCHED-STAR-BLOCKS",
  "investigations": [
    "D414"
  ],
  "kind": "conditional-consumer",
  "status": "accepted",
  "title": "Independent nested matched-star spectra and exact weighted connector allocation",
  "aliases": [
    "matched-star block",
    "weighted quotient",
    "quota cone",
    "defective zero compression",
    "mate-position interval"
  ],
  "mechanism": "Partition the original into actual matched stars, tile the complete internal palette by nested intervals and assign actual connector owners to the remaining weighted separators.",
  "input": "Actual named lobster and nonleaf-saturating matching with at most one active host per genuine pair; a supplied physical group frame and optionally a separator bijection.",
  "topology": "Genuine matched stars and actual connector endpoints on the quotient caterpillar.",
  "domain": "Universal independent internal spectra in the maximum saturated architecture, exact weighted completion at a supplied frame, and scoped constructive path and quota families.",
  "ports": "Actual genuine mates, unique active host per pair and literal connector owners.",
  "resources": "Four endpoint block bounds per group, mate positions bounded by physical quota and the exact remaining separator weights.",
  "output": "Exact fixed assignment quota domain, integer reconstruction and mate-position count, with unit-to-quota supply on strong natural frames.",
  "exclusion": "Arbitrary compatible weighted frame selection and fixed original residual coverage remain open. Computational Discovery remains PROVISIONAL. The exact symbolic scope is Director-accepted.",
  "dependencies": [
    "K-D413-MAXIMUM-MATCHING-DONOR-SELECTION",
    "K-D412-GENUINE-BASE-INTERIOR-GAPS",
    "K-D407-MATCHING-SPECTRAL-RIGIDITY"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D414_NESTED_MATCHED_STAR_BLOCKS/PROOFS.md",
    "evidence/validation/D414_NESTED_MATCHED_STAR_BLOCKS/SYNTHESIS.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D414 independent nested matched-star spectra and weighted quotient supply",
    "evidence/validation/D414_NESTED_MATCHED_STAR_BLOCKS/MATH_REVIEW.md",
    "evidence/validation/D415_GENERAL_JOINT_COMPATIBILITY/D414_ACCEPTANCE.md",
    "evidence/validation/D414_NESTED_MATCHED_STAR_BLOCKS/CLOSEOUT.md"
  ],
  "navigation": [
    "evidence/validation/D414_NESTED_MATCHED_STAR_BLOCKS/DECISION.md",
    "evidence/validation/D414_NESTED_MATCHED_STAR_BLOCKS/ADMISSION.md"
  ],
  "supersedes": []
}
```

## D415 exact physical quota chambers and structural compatibility

D415 proves fixed-frame chamber and exact finite union scope, connected matching retention, topology-only fixed-support matching normalization and a scoped exterior star lift. The comparison completed 397 jobs and 398 assignments, with 115 covering their actual chamber and 14 covering role-local actual unions. Discovery remains PROVISIONAL. [Proofs](../evidence/validation/D415_GENERAL_JOINT_COMPATIBILITY/PROOFS.md) · [Synthesis](../evidence/validation/D415_GENERAL_JOINT_COMPATIBILITY/SYNTHESIS.md) · [Closeout](../evidence/validation/D415_GENERAL_JOINT_COMPATIBILITY/CLOSEOUT.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D415-QUOTA-CHAMBER-COMPATIBILITY",
  "investigations": [
    "D415"
  ],
  "kind": "conditional-consumer",
  "status": "accepted",
  "title": "Exact integer quota chamber certificates and exterior port reconstruction",
  "aliases": [
    "weak order quota chamber",
    "signed affine quota domain",
    "anchored two-dimensional chamber union",
    "exterior star lift",
    "matching normalization"
  ],
  "mechanism": "Represent weak-order quotas by nonnegative integer prefix increments, reduce fixed assignments to exact affine inequalities and compare physically transported chamber-domain unions.",
  "input": "Actual annotated lobster quotient and fixed frame or exact specified common physical-family menu. The exterior lift needs a smaller graceful original and actual port distance.",
  "topology": "Actual named genuine stars with maximum saturated matching, physical connecting leaves and retained quotient structures.",
  "domain": "Exact frame chamber criterion, finite complement, one-dimensional/anchored two-dimensional union checks, connected quotient pruning and scoped exterior ordinary reconstruction.",
  "ports": "Actual retained connector port, new star host or genuine mate, true prescribed smaller target.",
  "resources": "Integer quota/rank inventory, signed pins, separator ownership, chamber baselines and recession directions.",
  "output": "Exact restricted coverage certificates or separating vectors, and named original reconstruction under the stated exterior bound.",
  "exclusion": "Universal C-J, W-J and A7-J remain unresolved on fixed D358 R₀. Discovery remains PROVISIONAL and D415 symbolic results are Director-accepted at exact scope.",
  "dependencies": [
    "K-D414-NESTED-MATCHED-STAR-BLOCKS",
    "K-D413-MAXIMUM-MATCHING-DONOR-SELECTION"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D415_GENERAL_JOINT_COMPATIBILITY/PROOFS.md",
    "evidence/validation/D415_GENERAL_JOINT_COMPATIBILITY/SYNTHESIS.md",
    "research/MASTER_PROOF_WORKING.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D415 exact physical quota chambers and structural compatibility",
    "evidence/validation/D415_GENERAL_JOINT_COMPATIBILITY/MATH_REVIEW.md",
    "evidence/validation/D416_STRUCTURAL_COMPATIBILITY_OBSTRUCTION/D415_ACCEPTANCE.md",
    "evidence/validation/D415_GENERAL_JOINT_COMPATIBILITY/CLOSEOUT.md"
  ],
  "navigation": [
    "evidence/validation/D415_GENERAL_JOINT_COMPATIBILITY/DECISION.md",
    "evidence/validation/D415_GENERAL_JOINT_COMPATIBILITY/ADMISSION.md"
  ],
  "supersedes": []
}
```

## D416 host-only nested obstruction and named ordinary bypass

D416 proves the path criterion for full-dimensional host-only nested quota supply, separates nonpath radix quotas from every such frame, and supplies them ordinarily at previously accepted scopes. Partial supports and actual mate incidences admit precise independent criteria. Director-accepted at exact scope. [Acceptance](../evidence/validation/D417_WEIGHTED_GEOMETRY/D416_ACCEPTANCE.md). [Proofs](../evidence/validation/D416_STRUCTURAL_COMPATIBILITY_OBSTRUCTION/PROOFS.md) · [Synthesis](../evidence/validation/D416_STRUCTURAL_COMPATIBILITY_OBSTRUCTION/SYNTHESIS.md) · [Review](../evidence/validation/D416_STRUCTURAL_COMPATIBILITY_OBSTRUCTION/MATH_REVIEW.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D416-STRUCTURAL-COMPATIBILITY-OBSTRUCTION",
  "investigations": [
    "D416"
  ],
  "kind": "conditional-consumer",
  "status": "accepted",
  "title": "Nested host-only quota obstruction and independent ordinary routes",
  "aliases": [
    "host-only path criterion",
    "radix quota exclusion",
    "quota priority signs",
    "actual mate pins",
    "named exterior bypass"
  ],
  "mechanism": "Compare actual connector and separator coefficients on declared support, then use independent ordinary suppliers for the explicit excluded family.",
  "input": "Actual named caterpillar core with pendant quotas at every host, or separately a fixed actual D414 maximum matched-star annotation and declared support.",
  "topology": "Host-only quotient connectors for the path criterion. General actual connector incidences for the unary pin and priority regime.",
  "domain": "All independently varying positive surpluses in the host-only frame, partial supported identity tests, general fixed annotated separated regions, and ordinary supply at the stated radix quotas.",
  "ports": "Literal star centers and genuine mates. Named one-leaf restoration uses a separately supplied zero at the surviving actual host.",
  "resources": "Physical star spectra, separator owner equations, quota inequalities, exact named pendant reservoirs.",
  "output": "Exact host-only path criterion, nonpath radix exclusions, supported-region selectors, and scoped independent original reconstruction.",
  "exclusion": "No strict ordinary domain expansion or universal resolution on fixed D358 R₀. A moving-mate quotient can be nonpath and supply a full-dimensional region. Director-accepted at exact scope.",
  "dependencies": [
    "K-D415-QUOTA-CHAMBER-COMPATIBILITY",
    "K-D414-NESTED-MATCHED-STAR-BLOCKS"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D416_STRUCTURAL_COMPATIBILITY_OBSTRUCTION/PROOFS.md",
    "evidence/validation/D416_STRUCTURAL_COMPATIBILITY_OBSTRUCTION/SYNTHESIS.md",
    "research/MASTER_PROOF_WORKING.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D416 host-only nested obstruction and named ordinary bypass",
    "evidence/validation/D416_STRUCTURAL_COMPATIBILITY_OBSTRUCTION/MATH_REVIEW.md",
    "evidence/validation/D417_WEIGHTED_GEOMETRY/D416_ACCEPTANCE.md",
    "evidence/validation/D416_STRUCTURAL_COMPATIBILITY_OBSTRUCTION/CLOSEOUT.md"
  ],
  "navigation": [
    "evidence/validation/D416_STRUCTURAL_COMPATIBILITY_OBSTRUCTION/DECISION.md",
    "handoffs/CODEX-20261207-d416-structural-compatibility.md"
  ],
  "supersedes": []
}
```

## D417 weighted shells and nonnested original supply

D417 gives the exact weighted reflected reconstruction criterion, independent balanced-core two-quota selection, the marked-star ratio and changed-geometry suppliers and scoped actual named lifts. The single finite comparison distinguishes released ownership, changed physical geometry and compatible source ports. All Discovery remains PROVISIONAL, with 45 roles retaining capped branches. [Proofs](../evidence/validation/D417_WEIGHTED_GEOMETRY/PROOFS.md) · [Synthesis](../evidence/validation/D417_WEIGHTED_GEOMETRY/SYNTHESIS.md) · [Closeout](../evidence/validation/D417_WEIGHTED_GEOMETRY/CLOSEOUT.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D417-WEIGHTED-CORE-GEOMETRY",
  "investigations": [
    "D417"
  ],
  "kind": "extension-supplier",
  "status": "accepted",
  "title": "Weighted reflected shells and scoped nonnested quota supply",
  "aliases": [
    "weighted alternating-path spectrum",
    "one variable boundary",
    "nonextremal physical port",
    "star ratio test",
    "adjacent width move"
  ],
  "mechanism": "Weighted core intervals and explicit literal pendants, exact colored host fibers and independent nonnested allocations under stated structural conditions.",
  "input": "An actual marked caterpillar core, independent graceful core ranks and actual physical quotas. The explicit balanced-core and star routes independently select their specified orders.",
  "topology": "Named lobster or one-leaf smaller source through its actual connected marked core. The ratio and adaptive suppliers use an actual three-arm marked star.",
  "domain": "Exact reflected shell and interval tests, balanced bipartition two-quota supplier, exact fixed marks and adaptive star family, and scoped physical lift ports.",
  "ports": "Actual boundary host of a selected variable or exterior block, and actual zero or center host on the scoped star.",
  "resources": "Vertex rank intervals, actual core-edge payments, physical colored labels and weights, parity and named D355 cut.",
  "output": "Exact scoped ordinary maps or named lifted targets, plus retained matters for wider source supply.",
  "exclusion": "D417 is Director-accepted at exact symbolic and audited custody scope. Discovery stays PROVISIONAL. No universal joint compatibility or strict accepted ordinary coverage expansion.",
  "dependencies": [
    "K-D416-STRUCTURAL-COMPATIBILITY-OBSTRUCTION"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D417_WEIGHTED_GEOMETRY/PROOFS.md",
    "evidence/validation/D417_WEIGHTED_GEOMETRY/SYNTHESIS.md",
    "research/MASTER_PROOF_WORKING.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D417 weighted shells and nonnested original supply",
    "evidence/validation/D417_WEIGHTED_GEOMETRY/MATH_REVIEW.md",
    "evidence/validation/D418_TAIL_JOINT_PORT/D417_ACCEPTANCE.md",
    "evidence/validation/D417_WEIGHTED_GEOMETRY/CLOSEOUT.md"
  ],
  "navigation": [
    "evidence/validation/D417_WEIGHTED_GEOMETRY/DECISION.md",
    "evidence/validation/D417_WEIGHTED_GEOMETRY/ADMISSION.md",
    "handoffs/CODEX-20261207-d417-weighted-geometry.md"
  ],
  "supersedes": []
}
```

## D418 tail-normalized named paired supply and exact joint ports

D418 proves the leaf-only normalized tail, exact borrowed-pair restrictions, independently supplied simultaneous-only named families and the fixed dual-spectrum port fiber. The reviewed synthesis separates strict inversions, mixed middle payments and quota-balanced repairs. Only I ran, with all 265 jobs sealed. Discovery is PROVISIONAL. [Proofs](../evidence/validation/D418_TAIL_JOINT_PORT/PROOFS.md) · [Synthesis](../evidence/validation/D418_TAIL_JOINT_PORT/SYNTHESIS.md) · [Closeout](../evidence/validation/D418_TAIL_JOINT_PORT/CLOSEOUT.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D418-TAIL-NORMALIZED-PAIRED-SUPPLY",
  "investigations": [
    "D418"
  ],
  "kind": "extension-supplier",
  "status": "accepted",
  "title": "Tail-normalized named paired supply and exact joint ports",
  "aliases": [
    "borrowed exterior leaf",
    "tail-one prepend",
    "simultaneous-only restoration",
    "dual-spectrum port fiber",
    "middle-zone factorization"
  ],
  "mechanism": "Normalize forced old tail, retain actual port ownership, select both source and stretched palettes jointly. Independent explicit families give simultaneous-only examples.",
  "input": "Independently graceful actual smaller map or independent connected marked geometry with exact named source quotas and cuts.",
  "topology": "Named lobster or its actual marked connected smaller source with pendant and separately handled terminal-arm logs.",
  "domain": "Tail normalization, borrowed-leaf restrictions, fixed guard fibers, independently supplied arbitrary-inversion family and actual scope of the finite D418 comparison.",
  "ports": "Actual marked zero and named retained hosts, connected inner name in an arm.",
  "resources": "Old vertex and two edge spectra, actual quotas, exact transformed cut incidences and parity.",
  "output": "Scoped named reconstruction or exact supplied-cell feasibility. Provisional retained matched contrasts.",
  "exclusion": "Director-accepted at exact symbolic scope. Discovery remains PROVISIONAL. No general independent supply or strict accepted ordinary domain expansion across fixed D358 R₀.",
  "dependencies": [
    "K-D417-WEIGHTED-CORE-GEOMETRY"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D418_TAIL_JOINT_PORT/PROOFS.md",
    "evidence/validation/D418_TAIL_JOINT_PORT/SYNTHESIS.md",
    "research/MASTER_PROOF_WORKING.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D418 tail-normalized named paired supply and exact joint ports",
    "evidence/validation/D418_TAIL_JOINT_PORT/MATH_REVIEW.md",
    "evidence/validation/A7_CPS_R05_RETAINED_EVIDENCE/D418_ACCEPTANCE.md",
    "evidence/validation/D418_TAIL_JOINT_PORT/CLOSEOUT.md"
  ],
  "navigation": [
    "evidence/validation/D418_TAIL_JOINT_PORT/DECISION.md",
    "evidence/validation/D418_TAIL_JOINT_PORT/ADMISSION.md",
    "handoffs/CODEX-20261207-d418-tail-normalized-ports.md"
  ],
  "supersedes": []
}
```

## A7-CPS R05 weighted-layout construction and named growth

Independently verified R05 certificate data give exact weighted-slot partitions on 20 named core/support domains. Nineteen domains have verified minimal baselines and independently growable unit slots. Job 12 has a complementary three-layout selector. In its third layout the separately proved formula covers all positive odd \(x\) and all positive \(y,z\), including \(z=1\). The scoped unit and pair inverses preserve the actual source names and physical hosts. The Director accepts this exact independently reviewed construction and custody scope. Producer provenance is PROVISIONAL. [R05 acceptance](../evidence/validation/A7_CPS_R05_RETAINED_EVIDENCE/R05_ACCEPTANCE.md). [Proofs](../evidence/validation/A7_CPS_R05_RETAINED_EVIDENCE/PROOFS.md) · [Exact scope](../evidence/validation/A7_CPS_R05_RETAINED_EVIDENCE/DOMAINS.json) · [Independent review](../evidence/validation/A7_CPS_R05_RETAINED_EVIDENCE/MATH_REVIEW.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-A7-CPS-R05-WEIGHTED-LAYOUT-SUPPLY",
  "investigations": [
    "A7-CPS-R05"
  ],
  "kind": "extension-supplier",
  "status": "accepted",
  "title": "Independent weighted layouts and complementary quota supply",
  "aliases": [
    "weighted-slot partition",
    "unit-slot growth",
    "parity-cell supply",
    "complementary layouts",
    "named sibling restoration"
  ],
  "mechanism": "Exact cumulative intervening-width equations bind both palettes. Homogeneous slot directions and complementary physical layouts supply the registered quota orthants.",
  "input": "Actual named marked tree, fixed slot and edge-block order, structural singleton widths, and admissible integral pendant widths.",
  "topology": "Seven exact named cores and twenty actual core/support domains. A separately proved Job 12 marked support boundary retains the physical names.",
  "domain": "Nineteen zero-unit-column orthants and one complementary three-layout orthant. Scoped order-preserving one- and two-sibling inverses from the independently generated smaller source.",
  "ports": "Actual host and end of its pendant slot. Growth may use coincident cuts or split its new sibling labels across slots.",
  "resources": "Every label and difference, actual physical host widths and support, integral base and direction equations, exact old-to-new rank transport.",
  "output": "Independent complete constructions on registered orthants and scope-bound named restoration, including a Job 12 simultaneous-only pair.",
  "exclusion": "Director-accepted at exact reviewed symbolic and audited scope. Producer evidence remains PROVISIONAL. General selection, full campaign verification and strict ordinary expansion are unestablished.",
  "dependencies": [],
  "compatibility": [],
  "primary": [
    "evidence/validation/A7_CPS_R05_RETAINED_EVIDENCE/PROOFS.md",
    "evidence/validation/A7_CPS_R05_RETAINED_EVIDENCE/DOMAINS.json"
  ],
  "disposition": [
    "research/FINDINGS.md::## A7-CPS R05 weighted-layout construction and named growth",
    "evidence/validation/A7_CPS_R05_RETAINED_EVIDENCE/MATH_REVIEW.md",
    "evidence/validation/A7_CPS_R05_RETAINED_EVIDENCE/R05_ACCEPTANCE.md",
    "evidence/validation/A7_CPS_R05_RETAINED_EVIDENCE/CLOSEOUT.md"
  ],
  "navigation": [
    "evidence/validation/A7_CPS_R05_RETAINED_EVIDENCE/OVERLAP.md",
    "research/D207_SUPPLIER_INVENTORY.md",
    "handoffs/CODEX-20261207-r05-retained-math.md"
  ],
  "supersedes": []
}
```

## D419 active-support growth circulation and exact two-bank geometry

D419 establishes the exact R05 Job 12 activation cost \(|A-B|\), clean functional growth circulations with unbounded primitive lengths at a fixed partner port, exact gluing by two-order precedence, same-side visibility and facing-inner pair conditions, the arbitrary-multiplicity bare-star exclusion, and finite residue coverage. The 1,052-source comparison is PROVISIONAL. All 680 locally complete map/lane lists have a named pair obstruction under the stated retained geometry. The Director accepts the exact reviewed symbolic and audited scope. [D419 acceptance](../evidence/validation/D419_GROWTH_CIRCULATION/D419_ACCEPTANCE.md). [Proofs](../evidence/validation/D419_GROWTH_CIRCULATION/PROOFS.md) · [Synthesis](../evidence/validation/D419_GROWTH_CIRCULATION/SYNTHESIS.md) · [Retained scope](../evidence/validation/D419_GROWTH_CIRCULATION/RESULTS.json)

```lcl-capability
{
  "schema": 1,
  "id": "K-D419-ACTIVE-SUPPORT-GROWTH-CIRCULATION",
  "investigations": [
    "D419"
  ],
  "kind": "extension-supplier",
  "status": "accepted",
  "title": "Active-support growth circulations and paired precedence",
  "aliases": [
    "clean cycle banks",
    "nonclean run balance",
    "facing-inner parity",
    "support activation",
    "residue cylinders"
  ],
  "mechanism": "Active width strata, exact local growth kernels and clean circulations, paired affine row projections and dual precedence. Same-side visibility and facing-inner interleaving simplify exact compatibility.",
  "input": "Independently supplied actual named graceful source, physical growth hosts, old label and difference gap orders and optional retained residuals.",
  "topology": "Actual support of arbitrary tree or lobster operands, with a scoped constructive long-cycle caterpillar family and concrete R05 support activation.",
  "domain": "Weighted layout activation on an exact face, certified pure growth on matching finite orders, pinned-port arbitrarily long cycles, exact restricted bare-star obstruction and finite residue coverage.",
  "ports": "Actual retained physical host and literal old label-gap slots. Preserve coincident tokens and exact target incidence.",
  "resources": "Both palettes, independent bank parameters, exact crossing and prefix counts, shared precedence and residue compatibility.",
  "output": "Scoped named growth, exact compatibility tests or supplied-menu structural obstructions.",
  "exclusion": "D419 is Director-accepted at its exact independently challenged symbolic and audited scope. Discovery remains PROVISIONAL; the matched comparison retained no joint positive and does not expand ordinary domains.",
  "dependencies": [
    "K-A7-CPS-R05-WEIGHTED-LAYOUT-SUPPLY"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D419_GROWTH_CIRCULATION/PROOFS.md",
    "evidence/validation/D419_GROWTH_CIRCULATION/SYNTHESIS.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D419 active-support growth circulation and exact two-bank geometry",
    "evidence/validation/D419_GROWTH_CIRCULATION/MATH_REVIEW.md",
    "evidence/validation/D419_GROWTH_CIRCULATION/SYNTHESIS_REVIEW.md",
    "evidence/validation/D419_GROWTH_CIRCULATION/D419_ACCEPTANCE.md",
    "evidence/validation/D419_GROWTH_CIRCULATION/CLOSEOUT.md"
  ],
  "navigation": [
    "evidence/validation/D419_GROWTH_CIRCULATION/DECISION.md",
    "evidence/validation/D419_GROWTH_CIRCULATION/RESULTS.json",
    "evidence/validation/D419_GROWTH_CIRCULATION/AUDIT.md",
    "handoffs/CODEX-20261207-d419-growth-circulations.md"
  ],
  "supersedes": []
}
```

## D420 joint quota growth and aggregate spectral selection

D420 derives exact single-point affine certification, quota-colored aggregate span/threshold selection, physical host coefficient tests, correlation components for at most three slots and scoped one/two-gap constructions. The retained comparison distinguishes unit-only reconstruction, a correlated ray and exact independent host scaling within one frame. It completed 430 source maps and 3,425 targets, with 6,907 F-only, 2,691 R-not-P and 12 P assignments, all PROVISIONAL. The Director accepts the exact independently reviewed symbolic and audited custody scope. [Separate D420 acceptance](../evidence/validation/D421_INVERSE_SPECTRAL_SOURCE_SELECTION/D420_ACCEPTANCE.md). [Proofs](../evidence/validation/D420_JOINT_QUOTA_GROWTH/PROOFS.md) · [Synthesis](../evidence/validation/D420_JOINT_QUOTA_GROWTH/SYNTHESIS.md) · [Exact scope](../evidence/validation/D420_JOINT_QUOTA_GROWTH/RESULTS.json)

```lcl-capability
{
  "schema": 1,
  "id": "K-D420-JOINT-QUOTA-SPECTRAL-GROWTH",
  "investigations": [
    "D420"
  ],
  "kind": "extension-supplier",
  "status": "accepted",
  "title": "Joint quota-directed growth and aggregate spectral selection",
  "aliases": [
    "single-point affine ray",
    "aggregate gap matching",
    "span indices",
    "correlated growth",
    "host parameter equality",
    "one-gap palindrome"
  ],
  "mechanism": "Derive aggregate spectral thresholds from old cuts, match literal slots and span indices with exact physical quotas, then separate correlated ray rows from independent host coefficients.",
  "input": "Independently supplied named graceful source, actual hosts and quota vector, and an admissible rank gap tuple or fixed physical slot order.",
  "topology": "Leaf-only growth of an actual named tree, with scoped independently supplied star operands and supported one/two-gap physical templates.",
  "domain": "Exact affine rays, per-host scaling on the supplied frame, one-gap palindromes, specified two-gap doubled-host ports and named rank-compression tests.",
  "ports": "Actual old parent and ordered numerical gap, including coincident slots and either exterior.",
  "resources": "Original vertex and difference palettes, old crossings, unique span indices, physical quotas and host coefficient balance.",
  "output": "Exact scoped named unit or affine restore, or a conditional exclusion at the supplied frame.",
  "exclusion": "Director acceptance covers the independently reviewed symbolic and audited custody scope. All Discovery remains PROVISIONAL. Fixed D358 coverage and universal supplier duty are unchanged.",
  "dependencies": [
    "K-D419-ACTIVE-SUPPORT-GROWTH-CIRCULATION",
    "K-A7-CPS-R05-WEIGHTED-LAYOUT-SUPPLY"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D420_JOINT_QUOTA_GROWTH/PROOFS.md",
    "evidence/validation/D420_JOINT_QUOTA_GROWTH/SYNTHESIS.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D420 joint quota growth and aggregate spectral selection",
    "evidence/validation/D420_JOINT_QUOTA_GROWTH/MATH_REVIEW.md",
    "evidence/validation/D420_JOINT_QUOTA_GROWTH/SYNTHESIS_REVIEW.md",
    "evidence/validation/D421_INVERSE_SPECTRAL_SOURCE_SELECTION/D420_ACCEPTANCE.md"
  ],
  "navigation": [
    "evidence/validation/D420_JOINT_QUOTA_GROWTH/DECISION.md",
    "evidence/validation/D420_JOINT_QUOTA_GROWTH/RESULTS.json",
    "evidence/validation/D420_JOINT_QUOTA_GROWTH/AUDIT.md",
    "handoffs/CODEX-20261207-d420-joint-quota-growth.md"
  ],
  "supersedes": []
}
```

## D421 inverse spectral and physical level selection

D421 integrates assigned old difference shifts on actual tree paths and recovers all gap multiplicities from a rank-monotone potential. Typed forest parity gives the exact structural height criterion, and arbitrary edge-type counts are structurally attainable. Middle-level mass, extreme ownership and shared endpoints restrict numerical realizability. For topology-selected caterpillar sweeps, a supplied compatible restored spectrum admits exact independently selected marked sibling ranks through invariant nested intervals. The Director partially accepts these exact scopes and rejects height uniqueness and fixed unordered extreme masses. [Separate disposition](../evidence/validation/D422_EXTREME_COMPONENT_SOURCE_SELECTION/D421_ACCEPTANCE.md). [Proofs](../evidence/validation/D421_INVERSE_SPECTRAL_SOURCE_SELECTION/PROOFS.md) · [Independent challenge](../evidence/validation/D421_INVERSE_SPECTRAL_SOURCE_SELECTION/MATH_REVIEW.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D421-INVERSE-SPECTRAL-LEVEL-SELECTION",
  "investigations": [
    "D421"
  ],
  "kind": "exact-extractor",
  "status": "accepted",
  "title": "Inverse spectral and physical level selection for one or two restored names",
  "aliases": [
    "inverse rank potential",
    "three-level edge types",
    "old edge owner incidence",
    "marked sibling slots"
  ],
  "mechanism": "Integrate desired old difference shifts on the actual tree, screen typed level mass and joint old owners, and select marked ranks within nested caterpillar sweep pools.",
  "input": "Actual D355 deletion, specified restored spectrum, and either an independently graceful source or an actual oriented caterpillar sweep family.",
  "topology": "Named retained tree with an actual leaf, leaf pair or terminal-arm restoration.",
  "domain": "Exact fixed-map inverse transport, structural height realizability, proved ordered-architecture obstructions, and independent marked port selection within the prescribed caterpillar sweep and spectrum.",
  "ports": "Specified actual old hosts, the named restored vertices, and exact slot and payment ownership.",
  "resources": "Both complete label and edge-difference inventories, cut multiplicities, typed level mass and shared physical edge endpoints.",
  "output": "All inverse gap placements for feasible assignments and exact conditional named restoration, or independently selected ranked ports within the scoped sweep family.",
  "exclusion": "Director acceptance excludes extreme-height uniqueness and fixed unordered extreme masses, corrected in D422. General compatible source selection on fixed D358 R₀ remains open. No Discovery or ordinary-domain expansion.",
  "dependencies": [
    "K-D420-JOINT-QUOTA-SPECTRAL-GROWTH"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D421_INVERSE_SPECTRAL_SOURCE_SELECTION/PROOFS.md",
    "evidence/validation/D421_INVERSE_SPECTRAL_SOURCE_SELECTION/SYNTHESIS.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D421 inverse spectral and physical level selection",
    "evidence/validation/D421_INVERSE_SPECTRAL_SOURCE_SELECTION/MATH_REVIEW.md",
    "evidence/validation/D422_EXTREME_COMPONENT_SOURCE_SELECTION/D421_ACCEPTANCE.md"
  ],
  "navigation": [
    "evidence/validation/D421_INVERSE_SPECTRAL_SOURCE_SELECTION/DECISION.md",
    "evidence/validation/D421_INVERSE_SPECTRAL_SOURCE_SELECTION/SOURCES.md",
    "handoffs/CODEX-20261207-d421-inverse-spectral-selection.md"
  ],
  "supersedes": []
}
```

## D422 corrected extreme-component orientation

The middle membership is fixed by the incident side of each type-1 component when type 2 is nonempty. Every actual component of the extreme type-2 forest independently orients its two sides and contributes its two-term weighted population factor. Exact name pins and top-two old-owner constraints narrow selectable geometry before graceful realization. A mixed type-1 component blocks independent distinct-host scaling in any realized two-slot leaf ray and gives literal simultaneous-only restoration at its proved scope. D422 checked 12 mixed positives among three bounded matched cells, all PROVISIONAL. The Director accepts the reviewed symbolic scope. Universal independent numerical selection remains open. [Separate acceptance](../evidence/validation/D423_SHELL_QUOTIENT_BINARY_RECONSTRUCTION/D422_ACCEPTANCE.md). [Proofs](../evidence/validation/D422_EXTREME_COMPONENT_SOURCE_SELECTION/PROOFS.md) · [Reviewed synthesis](../evidence/validation/D422_EXTREME_COMPONENT_SOURCE_SELECTION/SYNTHESIS_REVIEW.md) · [Scope](../evidence/validation/D422_EXTREME_COMPONENT_SOURCE_SELECTION/DECISION.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D422-EXTREME-COMPONENT-ORIENTATION",
  "investigations": [
    "D422"
  ],
  "kind": "exact-extractor",
  "status": "accepted",
  "title": "Independent extreme components for typed source geometry",
  "aliases": [
    "pinned level population polynomial",
    "three-level tree correction",
    "joint physical top-two anchor",
    "mixed extreme paired port"
  ],
  "mechanism": "Type-0 contraction, bipartition of type-1 components, independent orientation of the type-2 extreme forest, exact weighted population DP and joint physical rank-band pins.",
  "input": "Actual typed retained tree, positive fiber populations and selected original deletion with proposed restored spectrum.",
  "topology": "Actual named tree with type-0 fibers and type-1 components, with named leaf/arm restoration ports.",
  "domain": "Exact structural height realization and pinned mass selection, shared-endpoint and marked-band projection, and scoped fixed-ray renewal.",
  "ports": "Actual marked hosts, simultaneous pair holes and joined physical owners of largest two old weights.",
  "resources": "Exact level-mass coefficients, rank-band domains, old maximum-owner wedge and both target palettes.",
  "output": "Complete structural component orientations and exact feasibility of the stated population/anchor projection before graceful realization.",
  "exclusion": "Director accepted the exact reviewed symbolic scope. Finite Discovery is PROVISIONAL. No universal independent numerical realization or ordinary-domain expansion.",
  "dependencies": [
    "K-D421-INVERSE-SPECTRAL-LEVEL-SELECTION",
    "K-D420-JOINT-QUOTA-SPECTRAL-GROWTH"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D422_EXTREME_COMPONENT_SOURCE_SELECTION/PROOFS.md",
    "evidence/validation/D422_EXTREME_COMPONENT_SOURCE_SELECTION/SYNTHESIS.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D422 corrected extreme-component orientation",
    "evidence/validation/D422_EXTREME_COMPONENT_SOURCE_SELECTION/MATH_REVIEW.md",
    "evidence/validation/D422_EXTREME_COMPONENT_SOURCE_SELECTION/SYNTHESIS_REVIEW.md",
    "evidence/validation/D423_SHELL_QUOTIENT_BINARY_RECONSTRUCTION/D422_ACCEPTANCE.md"
  ],
  "navigation": [
    "evidence/validation/D422_EXTREME_COMPONENT_SOURCE_SELECTION/DECISION.md",
    "evidence/validation/D422_EXTREME_COMPONENT_SOURCE_SELECTION/RESULTS.json",
    "evidence/validation/D422_EXTREME_COMPONENT_SOURCE_SELECTION/AUDIT.md"
  ],
  "supersedes": []
}
```

## D423 independent shell quotient and joint binary reconstruction

An independently labeled alpha shell and rigid actual quotient components give exact source and stretched original 2-SAT under fixed cuts. A successful quotient root in the compact exterior alphabet must be extreme, while actual maximum-owner sites can be shifted. General caterpillar quotients admit at most two named source maps per compatible frame, and the registered canonical D290 sweep supplies at most one. Exact shifted-port continuation and singleton permutation rules independently supply scoped inputs. The seven matched lift frames and two direct frame positives remain PROVISIONAL. [Proofs](../evidence/validation/D423_SHELL_QUOTIENT_BINARY_RECONSTRUCTION/PROOFS.md) · [Reviewed synthesis](../evidence/validation/D423_SHELL_QUOTIENT_BINARY_RECONSTRUCTION/SYNTHESIS_REVIEW.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D423-SHELL-QUOTIENT-BINARY-RECONSTRUCTION",
  "investigations": [
    "D423"
  ],
  "kind": "exact-extractor",
  "status": "accepted",
  "title": "Independently supplied shell quotient and simultaneous binary reconstruction",
  "aliases": [
    "alpha shell expansion",
    "shifted physical port",
    "component isometry",
    "joint incidence two-SAT"
  ],
  "mechanism": "Expand a graceful alpha shell, translate or reflect each independently graceful quotient component at its physical attachment, and enforce source and stretched target palettes by unary/binary clauses.",
  "input": "Actual connected retained tree and optional legal original deletion, alpha shell, independent graceful quotient and prescribed physical cuts/name order.",
  "topology": "Named trees with connected shell and singly attached exterior components.",
  "domain": "Exact fixed-frame 2-SAT, shifted/facing port selectors, and one-map theorem for the registered independent D290 quotient sweep family.",
  "ports": "The unique actual shell attachment edge of each component plus actual D355 restored incidences.",
  "resources": "Complete source and target palettes, exact original edge owners and cut choices.",
  "output": "Named graceful source and prescribed original restoration if satisfiable, plus exact fixed-frame rejection.",
  "exclusion": "No universal adaptive frame supply or ordinary-domain expansion. All finite results PROVISIONAL. Director accepted at exact reviewed symbolic scope.",
  "dependencies": [
    "K-D422-EXTREME-COMPONENT-ORIENTATION",
    "K-D421-INVERSE-SPECTRAL-LEVEL-SELECTION"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D423_SHELL_QUOTIENT_BINARY_RECONSTRUCTION/PROOFS.md",
    "evidence/validation/D423_SHELL_QUOTIENT_BINARY_RECONSTRUCTION/SYNTHESIS.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D423 independent shell quotient and joint binary reconstruction",
    "evidence/validation/D423_SHELL_QUOTIENT_BINARY_RECONSTRUCTION/MATH_REVIEW.md",
    "evidence/validation/D423_SHELL_QUOTIENT_BINARY_RECONSTRUCTION/SYNTHESIS_REVIEW.md",
    "evidence/validation/D423_SHELL_QUOTIENT_BINARY_RECONSTRUCTION/CLOSEOUT.md",
    "evidence/validation/D424_QUOTIENT_RANK_CYCLE_ALLOCATION/D423_ACCEPTANCE.md"
  ],
  "navigation": [
    "evidence/validation/D423_SHELL_QUOTIENT_BINARY_RECONSTRUCTION/DECISION.md",
    "evidence/validation/D423_SHELL_QUOTIENT_BINARY_RECONSTRUCTION/RESULTS.json",
    "evidence/validation/D423_SHELL_QUOTIENT_BINARY_RECONSTRUCTION/WITNESS_INDEX.json"
  ],
  "supersedes": []
}
```

## D424 independently released singleton quotient ranks

Independent gracefulness of the quotient survives permutation of its exact singleton rank pool at root zero. The actual physical host imposes a translated or reflected residual position. This yields scoped independent cycle selectors and a whole-frame exact joint reconstruction with marked actual names and the target palette. Twenty matched lift positives and 13 direct positives remain PROVISIONAL. Two J maps outside their I banks have corresponding I positives. The Director accepts the exact reviewed symbolic scope. [Separate acceptance](../evidence/validation/D425_ADAPTIVE_FULL_CORE_SHELL_SELECTION/D424_ACCEPTANCE.md). [Proofs](../evidence/validation/D424_QUOTIENT_RANK_CYCLE_ALLOCATION/PROOFS.md) · [Synthesis](../evidence/validation/D424_QUOTIENT_RANK_CYCLE_ALLOCATION/SYNTHESIS.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D424-QUOTIENT-RANK-CYCLE-ALLOCATION",
  "investigations": [
    "D424"
  ],
  "kind": "exact-extractor",
  "status": "accepted",
  "title": "Released root-zero quotient rank and joint physical reconstruction",
  "aliases": [
    "singleton rank release",
    "physical quota permutation",
    "affine port cycles",
    "joint target mask"
  ],
  "mechanism": "Permute the independently graceful root-zero singleton rank pool over actual ports, and allocate it against the exact named source and stretched target palettes.",
  "input": "An actual expanded alpha shell, an independently graceful root-first quotient with a fixed forward component, physical singleton owners, and optional named D355 restoration.",
  "topology": "Named trees with a root-zero D290 quotient and at most one nonsingleton continuation.",
  "domain": "Exact fixed-frame rank release and reconstruction. Independent top-continuation interval and one-lower cycles, plus the exact two-lower run split and collision condition.",
  "ports": "Actual shifted shell connectors and boundary restored incidences, including marked old singleton names.",
  "resources": "Released quotient ranks, physical class quotas, residual positions and exact target differences.",
  "output": "An exact named graceful source and compatible target within the chosen physical frame, or exact scoped rejection if completed.",
  "exclusion": "Universal adaptive frame supply and ordinary-domain expansion are open. All D424 Discovery remains PROVISIONAL and the Director accepts the exact reviewed symbolic scope.",
  "dependencies": [
    "K-D423-SHELL-QUOTIENT-BINARY-RECONSTRUCTION",
    "K-D421-INVERSE-SPECTRAL-LEVEL-SELECTION"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D424_QUOTIENT_RANK_CYCLE_ALLOCATION/PROOFS.md",
    "evidence/validation/D424_QUOTIENT_RANK_CYCLE_ALLOCATION/SYNTHESIS.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D424 independently released singleton quotient ranks",
    "evidence/validation/D424_QUOTIENT_RANK_CYCLE_ALLOCATION/MATH_REVIEW.md",
    "evidence/validation/D424_QUOTIENT_RANK_CYCLE_ALLOCATION/SYNTHESIS_REVIEW.md",
    "evidence/validation/D424_QUOTIENT_RANK_CYCLE_ALLOCATION/CLOSEOUT.md",
    "evidence/validation/D425_ADAPTIVE_FULL_CORE_SHELL_SELECTION/D424_ACCEPTANCE.md"
  ],
  "navigation": [
    "evidence/validation/D424_QUOTIENT_RANK_CYCLE_ALLOCATION/DECISION.md",
    "evidence/validation/D424_QUOTIENT_RANK_CYCLE_ALLOCATION/RESULTS.json",
    "evidence/validation/D424_QUOTIENT_RANK_CYCLE_ALLOCATION/WITNESS_INDEX.json"
  ],
  "supersedes": []
}
```

## D425 independently selectable full-core shells and physical quota ranks

D425 establishes a universal structural caterpillar shell family with actual optional leaves, parity-optimal sibling exchanges and exact one-rare-side source selection at a fixed shell and spine. The synthesis proves forced affine prefixes, signed residue restrictions, an exact repeated-shift count selector on a common low host, exact opposed two-host sibling geometry, an unbounded explicit directed spine comparison and scoped facing-pair renewal. The Director accepts the exact reviewed symbolic scope. All finite evidence stays PROVISIONAL. [Separate acceptance](../evidence/validation/D426_DUAL_SPECTRAL_INTEGRATION/D425_ACCEPTANCE.md). [Proofs](../evidence/validation/D425_ADAPTIVE_FULL_CORE_SHELL_SELECTION/PROOFS.md) · [Reviewed synthesis](../evidence/validation/D425_ADAPTIVE_FULL_CORE_SHELL_SELECTION/SYNTHESIS_REVIEW.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D425-ADAPTIVE-FULL-CORE-SHELL-SELECTION",
  "investigations": [
    "D425"
  ],
  "kind": "exact-extractor",
  "status": "accepted",
  "title": "Independent full-core shells, quota-adaptive rank selectors and named restoration",
  "aliases": [
    "adaptive lobster shell",
    "sibling rank parity extremum",
    "rare-side displacement",
    "two-host reflection",
    "forced affine prefix",
    "facing pair renewal"
  ],
  "mechanism": "Select actual core/spine shell with optional pendants, independently sweep alpha ranks, move actual siblings to quota-directed slots, and realize the star quotient by exact physical port allocation.",
  "input": "Actual named lobster, independent shell spine and eligible actual leaves, physical quotas and optional legal one/two-name reconstruction.",
  "topology": "A caterpillar actual nonleaf core, with any selected actual pendants at its witnessing spine.",
  "domain": "Universal structural shell family. Exact conditional one-rare-side and opposed two-host numerical supply, same-shift residue class, alternate-spine ordinary family, and scoped facing pair renewal.",
  "ports": "Actual shell/cut facing hosts, released actual exterior named classes and marked restored edge incidences.",
  "resources": "Named physical sibling slots, signed offsets, quotas, released root-star ranks and both original palettes.",
  "output": "Exact source and restored original at supplied feasible geometry, plus scoped independent selectors and ordinary bypasses.",
  "exclusion": "No established universal adaptive frame availability or strict ordinary-domain expansion. All finite evidence PROVISIONAL, exact symbolic scope Director-accepted.",
  "dependencies": [
    "K-D424-QUOTIENT-RANK-CYCLE-ALLOCATION",
    "K-D423-SHELL-QUOTIENT-BINARY-RECONSTRUCTION"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D425_ADAPTIVE_FULL_CORE_SHELL_SELECTION/PROOFS.md",
    "evidence/validation/D425_ADAPTIVE_FULL_CORE_SHELL_SELECTION/SYNTHESIS.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D425 independently selectable full-core shells and physical quota ranks",
    "evidence/validation/D425_ADAPTIVE_FULL_CORE_SHELL_SELECTION/MATH_REVIEW.md",
    "evidence/validation/D425_ADAPTIVE_FULL_CORE_SHELL_SELECTION/SYNTHESIS_REVIEW.md",
    "evidence/validation/D425_ADAPTIVE_FULL_CORE_SHELL_SELECTION/CLOSEOUT.md",
    "evidence/validation/D426_DUAL_SPECTRAL_INTEGRATION/D425_ACCEPTANCE.md"
  ],
  "navigation": [
    "evidence/validation/D425_ADAPTIVE_FULL_CORE_SHELL_SELECTION/DECISION.md",
    "evidence/validation/D425_ADAPTIVE_FULL_CORE_SHELL_SELECTION/RESULTS.json",
    "evidence/validation/D425_ADAPTIVE_FULL_CORE_SHELL_SELECTION/WITNESS_INDEX.json"
  ],
  "supersedes": []
}
```

## D426 independently supplied spectral cuts and signed reconstruction

Increasing old weight assignment and actual named signed edge integration give an exact reconstruction interface permitting old vertex order changes. Full nested sweeps have identical literal R and W0 solution sets. Distinct unbounded families give strict W0-over-R and W1-over-both separations. Anchored heavy forests, disjoint signed components and exact vacancy runs supply reusable scoped selectors. The Director accepts the exact reviewed symbolic and corrected audited scopes. All numerical Discovery remains PROVISIONAL. The 3,543 repeated rank-check outcomes retain their charges and are excluded as new evidence. [Primary proofs](../evidence/validation/D426_DUAL_SPECTRAL_INTEGRATION/PROOFS.md) · [Reviewed synthesis](../evidence/validation/D426_DUAL_SPECTRAL_INTEGRATION/SYNTHESIS_REVIEW.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D426-DUAL-SPECTRAL-INTEGRATION",
  "investigations": [
    "D426"
  ],
  "kind": "exact-extractor",
  "status": "accepted",
  "title": "Independent spectral cuts and actual signed edge integration",
  "aliases": [
    "spectral gap restoration",
    "fixed old signs",
    "pendant direction release",
    "signed subtree vacancy",
    "nonmonotone old vertex ranks"
  ],
  "mechanism": "Assign an increasing image of the old spectrum and integrate exact new and old named edge magnitudes with fixed or released old directions.",
  "input": "An actual legal connected one/two-name deletion, independently graceful retained tree, spectral cuts and named restored weight owners.",
  "topology": "Actual retained and original named trees, with independently selectable special D290, heavy-edge backbone, leaf or disjoint component structures.",
  "domain": "Exact rank/spectral correspondence, nested-sweep equivalence, independently supplied unbounded strict separations and scoped signed-component and vacancy selection.",
  "ports": "Actual restored incidences, pendant and terminal arm owners, and actual rooted boundary edges for direction release.",
  "resources": "Complete old/new weight spectrum, maximum anchor, integer potentials, parity classes and exact named holes.",
  "output": "Original graceful map if exactly supplied; fixed-frame nonfindings and symbolic architecture obstructions at explicit scopes.",
  "exclusion": "Universal compatibility on fixed D358 R₀ is open. Discovery stays PROVISIONAL. Repeated prior rank cells are excluded as new evidence.",
  "dependencies": [
    "K-D425-ADAPTIVE-FULL-CORE-SHELL-SELECTION",
    "K-D421-INVERSE-SPECTRAL-LEVEL-SELECTION"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D426_DUAL_SPECTRAL_INTEGRATION/PROOFS.md",
    "evidence/validation/D426_DUAL_SPECTRAL_INTEGRATION/SYNTHESIS.md"
  ],
  "disposition": [
    "research/FINDINGS.md::## D426 independently supplied spectral cuts and signed reconstruction",
    "evidence/validation/D426_DUAL_SPECTRAL_INTEGRATION/MATH_REVIEW.md",
    "evidence/validation/D426_DUAL_SPECTRAL_INTEGRATION/SYNTHESIS_REVIEW.md",
    "evidence/validation/D426_DUAL_SPECTRAL_INTEGRATION/CLOSEOUT.md",
    "evidence/validation/D427_SPECTRAL_CORE_CONTRACTION/D426_ACCEPTANCE.md"
  ],
  "navigation": [
    "evidence/validation/D426_DUAL_SPECTRAL_INTEGRATION/DECISION.md",
    "evidence/validation/D426_DUAL_SPECTRAL_INTEGRATION/RESULTS.json",
    "evidence/validation/D426_DUAL_SPECTRAL_INTEGRATION/WITNESS_INDEX.json"
  ],
  "supersedes": []
}
```


## D427 independent spectral core contraction and physical split

Physical contraction gives an exact smaller quotient and conditional spectral split. Root-zero terminal, reflected quota and coordinated caterpillar constructions give independent supply at their stated scopes. Director review is pending. [Primary proofs](../evidence/validation/D427_SPECTRAL_CORE_CONTRACTION/PROOFS.md) · [Reviewed synthesis](../evidence/validation/D427_SPECTRAL_CORE_CONTRACTION/SYNTHESIS_REVIEW.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D427-SPECTRAL-CORE-CONTRACTION",
  "investigations": [
    "D427"
  ],
  "kind": "exact-extractor",
  "status": "accepted",
  "title": "Independent quotient geometry and actual spectral core split",
  "aliases": [
    "core contraction",
    "paired pendant allocation",
    "root-zero terminal reserve removal",
    "reflected extreme port",
    "compatible caterpillar core split"
  ],
  "mechanism": "Insert a missing weight, integrate permitted signed component potentials, and allocate residual label and weight pairs to physical named pendant pools.",
  "input": "An actual nonleaf core edge, literal contraction log and independently supplied source-extensible partial backbone. Scoped independent suppliers select additional operands.",
  "topology": "Actual lobster core contractions with literal u/v boundary ownership and heterogeneous pendant pools; all caterpillar core edges under coordinated independent sweeps.",
  "domain": "Exact old-weight-order and uniform component-sign interface; arbitrary terminal quotas at a compact zero-root backbone; exact reflected-port quota selection.",
  "ports": "Original split endpoints and actual old boundary and pendant owners, including empty pools.",
  "resources": "Old and new label and weight palettes, relative coordinates, max-owner translation, physical quotas and reflection pairs.",
  "output": "Exact named quotient and original witnesses at the stated compatibility scope.",
  "exclusion": "General independent adaptive split supply across fixed R₀ remains open. Numerical Discovery is PROVISIONAL. Induced-deletion A7-J is unchanged.",
  "dependencies": [
    "K-D426-DUAL-SPECTRAL-INTEGRATION"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D427_SPECTRAL_CORE_CONTRACTION/PROOFS.md",
    "evidence/validation/D427_SPECTRAL_CORE_CONTRACTION/SYMBOLIC_SYNTHESIS.md"
  ],
  "disposition": [
    "evidence/validation/D427_SPECTRAL_CORE_CONTRACTION/MATH_REVIEW.md",
    "evidence/validation/D427_SPECTRAL_CORE_CONTRACTION/SYNTHESIS_REVIEW.md",
    "evidence/validation/D427_SPECTRAL_CORE_CONTRACTION/CLOSEOUT.md",
    "evidence/validation/D428_NQLS_COLORED_KERNEL_STRUCTURAL_CLOSURE/D427_ACCEPTANCE.md"
  ],
  "navigation": [
    "evidence/validation/D427_SPECTRAL_CORE_CONTRACTION/DECISION.md",
    "evidence/validation/D427_SPECTRAL_CORE_CONTRACTION/RESULTS.json",
    "evidence/validation/D427_SPECTRAL_CORE_CONTRACTION/WITNESS_INDEX.json"
  ],
  "supersedes": []
}
```


## D428 NQLS colored quota layers and scoped structural renewal

The exact unit-point normal form unifies arbitrary allowed affine leaf slots with actual nonnegative colored directions. The joint selector, physical pullback and exact parent/child checks distinguish mathematical supply and conditional realization. The branch deficit rule certifies structural renewal in a precise unbounded chamber class. The Director accepted the exact reviewed symbolic and audited scopes. Discovery remains PROVISIONAL. [Director acceptance](../evidence/validation/D429_NQLS_BASE_FIRST_LAYER_SYNTHESIS/D428_ACCEPTANCE.md) [Primary proofs](../evidence/validation/D428_NQLS_COLORED_KERNEL_STRUCTURAL_CLOSURE/PROOFS.md) · [Reviewed synthesis](../evidence/validation/D428_NQLS_COLORED_KERNEL_STRUCTURAL_CLOSURE/SYNTHESIS_REVIEW.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D428-NQLS-COLORED-KERNEL",
  "investigations": [
    "D428"
  ],
  "kind": "exact-extractor",
  "status": "accepted",
  "title": "Named nested quota-layer unit-point kernel and structural renewal",
  "aliases": [
    "nested quota layer synthesis",
    "NQLS",
    "colored kernel",
    "complementary anchored sheets",
    "composite branch deficit"
  ],
  "mechanism": "Refine fixed affine leaf blocks to unit tokens, certify disjoint actual quota directions, and compose exact structural orders at supplied interfaces.",
  "input": "An actual marked caterpillar skeleton, physical parity/support/payroll and independently supplied graceful auxiliary unit geometry.",
  "topology": "Actual marked structural names, including demoted hosts and literal leaf ownership. Scoped path and composite branch-section renewal.",
  "domain": "Exact fixed-order normalized affine leaf-block architecture, with anchored sheet and reflected deficit conditions where applicable.",
  "ports": "Actual physical pendant token owners and actual new structural host/boundary incidence.",
  "resources": "Both palette orders, complete signed kernel columns, disjoint color subsets and multivariate insertion widths.",
  "output": "Exact named symbolic chamber or sheet certificates, and supplied parent/child structural interface witnesses.",
  "exclusion": "Arbitrary-core independent compatible coverage remains open. A7/J and direct ordinary bypass remain alternatives. Discovery PROVISIONAL.",
  "dependencies": [
    "K-D362-LATENT-LAYERED-QUOTA-SELECTION"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D428_NQLS_COLORED_KERNEL_STRUCTURAL_CLOSURE/PROOFS.md",
    "evidence/validation/D428_NQLS_COLORED_KERNEL_STRUCTURAL_CLOSURE/SYMBOLIC_SYNTHESIS.md"
  ],
  "disposition": [
    "evidence/validation/D428_NQLS_COLORED_KERNEL_STRUCTURAL_CLOSURE/MATH_REVIEW.md",
    "evidence/validation/D428_NQLS_COLORED_KERNEL_STRUCTURAL_CLOSURE/SYNTHESIS_REVIEW.md",
    "evidence/validation/D428_NQLS_COLORED_KERNEL_STRUCTURAL_CLOSURE/CLOSEOUT.md",
    "evidence/validation/D429_NQLS_BASE_FIRST_LAYER_SYNTHESIS/D428_ACCEPTANCE.md"
  ],
  "navigation": [
    "evidence/validation/D428_NQLS_COLORED_KERNEL_STRUCTURAL_CLOSURE/DECISION.md",
    "evidence/validation/D428_NQLS_COLORED_KERNEL_STRUCTURAL_CLOSURE/RESULTS.json",
    "evidence/validation/D428_NQLS_COLORED_KERNEL_STRUCTURAL_CLOSURE/WITNESS_INDEX.json"
  ],
  "supersedes": []
}
```


## D429 independent smaller baselines and multi-host layers

A nonnegative affine unit-token layout projects to an independently graceful named baseline. Exact old-row gap signatures, each new token’s span and formal start, and acyclic vertex and edge precedence select compatible programs in this architecture. Shared-gap mixed-pair stars and direct-sum alpha grafts give scoped independent supply and renewal. The Director accepts the exact reviewed symbolic and audited retained-evidence scopes. [Separate acceptance](../evidence/validation/D430_NQLS_AFFINE_FACE_RENEWAL/D429_ACCEPTANCE.md) Finite matched results remain PROVISIONAL. [Primary proofs](../evidence/validation/D429_NQLS_BASE_FIRST_LAYER_SYNTHESIS/PROOFS.md) · [Structural supply](../evidence/validation/D429_NQLS_BASE_FIRST_LAYER_SYNTHESIS/SYMBOLIC_SYNTHESIS.md) · [Synthesis review](../evidence/validation/D429_NQLS_BASE_FIRST_LAYER_SYNTHESIS/SYNTHESIS_REVIEW.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D429-NQLS-BASE-FIRST-LAYERS",
  "investigations": [
    "D429"
  ],
  "kind": "exact-extractor",
  "status": "accepted",
  "title": "Exact base-first colored layer compatibility and scoped renewal",
  "aliases": [
    "base-first NQLS",
    "dormant-gap signatures",
    "multi-host layers",
    "alpha graft"
  ],
  "mechanism": "Project an affine unit-token layout to its exact named zero baseline, then certify independent local directions and both global orders.",
  "input": "An actual marked caterpillar skeleton, support, parity and quota order, sheet bounds, and an independently graceful literal baseline.",
  "topology": "Actual physical hosts and marked names, including demoted vertices. Exact mixed-pair stars and compatible alpha grafts under their stated branch and port conditions.",
  "domain": "Fixed affine unit-token architecture with exact physical layer payroll and supplied baseline. Scoped independent multi-pair stars and alpha-graft renewal.",
  "ports": "Actual token owners and fixed structural extreme and facing graft ports.",
  "resources": "Old signed kernels, local span and spectral starts, global vertex and difference orders, both complete literal inventories.",
  "output": "Exact named whole-sheet certificates for selected orders, and scoped structural composition.",
  "exclusion": "Universal independent baseline selection, complementary coverage and structural closure remain open. All new Discovery PROVISIONAL.",
  "dependencies": [
    "K-D428-NQLS-COLORED-KERNEL"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D429_NQLS_BASE_FIRST_LAYER_SYNTHESIS/PROOFS.md",
    "evidence/validation/D429_NQLS_BASE_FIRST_LAYER_SYNTHESIS/SYMBOLIC_SYNTHESIS.md",
    "evidence/validation/D429_NQLS_BASE_FIRST_LAYER_SYNTHESIS/SYNTHESIS.md"
  ],
  "disposition": [
    "evidence/validation/D429_NQLS_BASE_FIRST_LAYER_SYNTHESIS/MATH_REVIEW.md",
    "evidence/validation/D429_NQLS_BASE_FIRST_LAYER_SYNTHESIS/SYMBOLIC_SYNTHESIS_REVIEW.md",
    "evidence/validation/D429_NQLS_BASE_FIRST_LAYER_SYNTHESIS/SYNTHESIS_REVIEW.md",
    "evidence/validation/D429_NQLS_BASE_FIRST_LAYER_SYNTHESIS/CLOSEOUT.md",
    "evidence/validation/D430_NQLS_AFFINE_FACE_RENEWAL/D429_ACCEPTANCE.md"
  ],
  "navigation": [
    "evidence/validation/D429_NQLS_BASE_FIRST_LAYER_SYNTHESIS/DECISION.md",
    "evidence/validation/D429_NQLS_BASE_FIRST_LAYER_SYNTHESIS/RESULTS.json",
    "evidence/validation/D429_NQLS_BASE_FIRST_LAYER_SYNTHESIS/WITNESS_INDEX.json"
  ],
  "supersedes": []
}
```


## D430 exact affine face renewal and named host promotion

Full retained coefficient prefixes determine legal placements. Exact signed row balance and the new-span permutation reconstruct the entire affine extension on its fixed face. Literal singleton isolation preserves every actual edge and enables structural promotion. A persistent facing alpha leaf supplies scoped legal spine renewal. Clean compensated chains admit exact row-endpoint transport subject to preserved vector eligibility and span order. The finite comparison separates independent, coordinated and complementary growth. The Director accepts the exact independently reviewed symbolic and audited retained-evidence scopes. Discovery remains PROVISIONAL. [Separate acceptance](../evidence/validation/D431_NQLS_SIMULTANEOUS_BRANCH_ACTIVATION/D430_ACCEPTANCE.md) [Primary proofs](../evidence/validation/D430_NQLS_AFFINE_FACE_RENEWAL/PROOFS.md) · [Synthesis review](../evidence/validation/D430_NQLS_AFFINE_FACE_RENEWAL/SYNTHESIS_REVIEW.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D430-NQLS-AFFINE-FACE-RENEWAL",
  "investigations": [
    "D430"
  ],
  "kind": "exact-extractor",
  "status": "accepted",
  "title": "Exact affine face extension and named structural host promotion",
  "aliases": [
    "affine face renewal",
    "structural host promotion",
    "coefficient-vector prefixes",
    "mixed-step chambers",
    "facing-leaf renewal"
  ],
  "mechanism": "Select vector-eligible actual dormant slots, balance every retained row and extract the exact new-span order. Isolate and promote one literal constant leaf at a legal host.",
  "input": "An independently supplied affine parent with exact retained orders, actual named quota sheets and a legal marked promotion or adjacent excess exchange.",
  "topology": "Actual marked caterpillar skeleton and named singleton or guarded sibling isolation. Persistent facing alpha ports allow legal spine renewals.",
  "domain": "Fixed-face extension with integral actual multiplicities, mixed-step and anchored common-face domains, and scoped independent facing-leaf iteration.",
  "ports": "Actual constant pendant promoted at its original edge, and actual persistent facing or extreme structural attachment.",
  "resources": "Full coefficient vectors, label gaps, spectral gaps, signed physical row sums, exact new span permutation and both palettes.",
  "output": "Exact named affine layer certificates and scoped structural renewal or qualified fixed-face failure.",
  "exclusion": "Arbitrary independent parent and compatible renewal selection, covering quota unions and universal structural closure remain open. All new Discovery PROVISIONAL.",
  "dependencies": [
    "K-D429-NQLS-BASE-FIRST-LAYERS"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D430_NQLS_AFFINE_FACE_RENEWAL/PROOFS.md",
    "evidence/validation/D430_NQLS_AFFINE_FACE_RENEWAL/SYNTHESIS.md"
  ],
  "disposition": [
    "evidence/validation/D430_NQLS_AFFINE_FACE_RENEWAL/MATH_REVIEW.md",
    "evidence/validation/D430_NQLS_AFFINE_FACE_RENEWAL/SYNTHESIS_REVIEW.md",
    "evidence/validation/D430_NQLS_AFFINE_FACE_RENEWAL/AUDIT.md",
    "evidence/validation/D430_NQLS_AFFINE_FACE_RENEWAL/CLOSEOUT.md",
    "evidence/validation/D431_NQLS_SIMULTANEOUS_BRANCH_ACTIVATION/D430_ACCEPTANCE.md"
  ],
  "navigation": [
    "evidence/validation/D430_NQLS_AFFINE_FACE_RENEWAL/DECISION.md",
    "evidence/validation/D430_NQLS_AFFINE_FACE_RENEWAL/FROZEN.json",
    "evidence/validation/D430_NQLS_AFFINE_FACE_RENEWAL/RESULTS.json",
    "evidence/validation/D430_NQLS_AFFINE_FACE_RENEWAL/PRIOR_CARRY_INDEX.json",
    "evidence/validation/D430_NQLS_AFFINE_FACE_RENEWAL/WITNESS_INDEX.json"
  ],
  "supersedes": []
}
```


## D431 named simultaneous scaffold activation

Deleting only actual off-spine core leaves’ terminal names gives an independently graceful caterpillar scaffold with every reserved physical mark retained. Simultaneous reclassification preserves the original face inventories. In the expanded mixed-step order the common zero-promotion face has a precise suffix projection. Each fixed occupation has exact colored position/span matching and a physical permanent coefficient. The common-gap restriction, compensating stock and scoped renewable modules give specific structural interfaces. The Director accepts D431 at its exact reviewed symbolic and audited retained scope. [Separate acceptance](../evidence/validation/D432_NQLS_AFFINE_PLATEAU_TRANSPORT/D431_ACCEPTANCE.md) All Discovery remains PROVISIONAL. [Primary proof](../evidence/validation/D431_NQLS_SIMULTANEOUS_BRANCH_ACTIVATION/PROOFS.md) · [Reviewed synthesis](../evidence/validation/D431_NQLS_SIMULTANEOUS_BRANCH_ACTIVATION/SYNTHESIS_REVIEW.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D431-NQLS-SIMULTANEOUS-SCAFFOLD",
  "investigations": [
    "D431"
  ],
  "kind": "exact-extractor",
  "status": "accepted",
  "title": "Named scaffold reduction and simultaneous colored branch activation",
  "aliases": [
    "simultaneous branch activation",
    "scaffold compensation",
    "colored position span matching",
    "zero-promotion face",
    "guarded chamber unions"
  ],
  "mechanism": "Independently supply an actual path scaffold, simultaneously retain its selected branch marks and consume each new color by exact signed stock and physical position/span matching.",
  "input": "An actual marked caterpillar scaffold, independent affine parent, all reserved actual names, and a physical mixed-step quota order or separately guarded sheet.",
  "topology": "Actual witnessing spine containing all nonleaf core vertices. Off-spine core leaves are retained as literal named scaffold pendants at their original donor.",
  "domain": "Exact supplied-affine-face activation, scoped common-gap restrictions, and independently available branched modules under stated quota and port hypotheses.",
  "ports": "Reserved actual core-leaf names and their physical spine hosts, plus compatible facing or structural extreme ports for renewal.",
  "resources": "Both affine block orders, full vector prefixes, literal host counts, colored position/span matching, exact mixed-step projection and own-span coefficients.",
  "output": "Original-named compatible affine certificates, exact scoped obstructions and independent structural modules at their hypotheses.",
  "exclusion": "Universal compatible scaffold and layer selection and complete complementary coverage remain open. New Discovery PROVISIONAL.",
  "dependencies": [
    "K-D430-NQLS-AFFINE-FACE-RENEWAL"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D431_NQLS_SIMULTANEOUS_BRANCH_ACTIVATION/PROOFS.md",
    "evidence/validation/D431_NQLS_SIMULTANEOUS_BRANCH_ACTIVATION/SYNTHESIS.md"
  ],
  "disposition": [
    "evidence/validation/D431_NQLS_SIMULTANEOUS_BRANCH_ACTIVATION/MATH_REVIEW.md",
    "evidence/validation/D431_NQLS_SIMULTANEOUS_BRANCH_ACTIVATION/SYNTHESIS_REVIEW.md",
    "evidence/validation/D431_NQLS_SIMULTANEOUS_BRANCH_ACTIVATION/AUDIT.md",
    "evidence/validation/D431_NQLS_SIMULTANEOUS_BRANCH_ACTIVATION/CLOSEOUT.md",
    "evidence/validation/D432_NQLS_AFFINE_PLATEAU_TRANSPORT/D431_ACCEPTANCE.md"
  ],
  "navigation": [
    "evidence/validation/D431_NQLS_SIMULTANEOUS_BRANCH_ACTIVATION/DECISION.md",
    "evidence/validation/D431_NQLS_SIMULTANEOUS_BRANCH_ACTIVATION/FROZEN.json",
    "evidence/validation/D431_NQLS_SIMULTANEOUS_BRANCH_ACTIVATION/RESULTS.json",
    "evidence/validation/D431_NQLS_SIMULTANEOUS_BRANCH_ACTIVATION/MATCHED_BATCH.json",
    "evidence/validation/D431_NQLS_SIMULTANEOUS_BRANCH_ACTIVATION/ANCHOR_COVERAGE.json",
    "evidence/validation/D431_NQLS_SIMULTANEOUS_BRANCH_ACTIVATION/WITNESS_INDEX.json"
  ],
  "supersedes": []
}
```


## D432 affine plateau transport and named renewal

Exact constant surgery and slope-plateau tiling preserve actual affine inventories on a supplied parent. A matched two-cut suffix renews empty sections. Interior constant reordering can exchange two adjacent payments and supply a new branch. Base-one activation separates pure and mixed growth on an exact face. The Director accepts D432 at exact reviewed symbolic and audited scope. [Separate acceptance](../evidence/validation/D433_NQLS_COMPENSATED_SHELL_SUPPLY/D432_ACCEPTANCE.md) Discovery remains PROVISIONAL. [Proofs](../evidence/validation/D432_NQLS_AFFINE_PLATEAU_TRANSPORT/PROOFS.md) · [Synthesis review](../evidence/validation/D432_NQLS_AFFINE_PLATEAU_TRANSPORT/SYNTHESIS_REVIEW.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D432-NQLS-AFFINE-PLATEAU-TRANSPORT",
  "investigations": [
    "D432"
  ],
  "kind": "exact-extractor",
  "status": "accepted",
  "title": "Exact affine plateau transport and structural renewal",
  "aliases": [
    "constant structural surgery",
    "affine slope plateau",
    "two-cut subdivision",
    "adjacent payment exchange"
  ],
  "mechanism": "Keep variable slope prefixes, assign actual new edges to eligible spectral plateaus and exactly tile constant intervals.",
  "input": "A supplied named affine layout and a literal structural edit with retained variable owners.",
  "topology": "Marked caterpillar cores with empty subdivisions, branch attachments or endpoint extensions.",
  "domain": "Fixed-layout transport, paired-cut and extreme-port recurrence, and guarded physical activation.",
  "ports": "Actual paired cuts, persistent physical extreme or adjacent ranks with a common payment owner.",
  "resources": "Both affine palettes, exact coefficient vectors, physical ownership and quota guards.",
  "output": "Original-named structural transport, renewable scoped suppliers and exact architecture restrictions.",
  "exclusion": "Universal independent selection, complete complementary cover and fixed residual closure remain open. Discovery PROVISIONAL.",
  "dependencies": [
    "K-D431-NQLS-SIMULTANEOUS-SCAFFOLD"
  ],
  "compatibility": [],
  "supersedes": [],
  "primary": [
    "evidence/validation/D432_NQLS_AFFINE_PLATEAU_TRANSPORT/PROOFS.md",
    "evidence/validation/D432_NQLS_AFFINE_PLATEAU_TRANSPORT/SYNTHESIS.md"
  ],
  "disposition": [
    "evidence/validation/D432_NQLS_AFFINE_PLATEAU_TRANSPORT/MATH_REVIEW.md",
    "evidence/validation/D432_NQLS_AFFINE_PLATEAU_TRANSPORT/SYNTHESIS_REVIEW.md",
    "evidence/validation/D432_NQLS_AFFINE_PLATEAU_TRANSPORT/AUDIT.md",
    "evidence/validation/D432_NQLS_AFFINE_PLATEAU_TRANSPORT/CLOSEOUT.md",
    "evidence/validation/D433_NQLS_COMPENSATED_SHELL_SUPPLY/D432_ACCEPTANCE.md"
  ],
  "navigation": [
    "evidence/validation/D432_NQLS_AFFINE_PLATEAU_TRANSPORT/DECISION.md",
    "evidence/validation/D432_NQLS_AFFINE_PLATEAU_TRANSPORT/RESULTS.json",
    "evidence/validation/D432_NQLS_AFFINE_PLATEAU_TRANSPORT/CONTRASTS.json",
    "evidence/validation/D432_NQLS_AFFINE_PLATEAU_TRANSPORT/WITNESS_INDEX.json"
  ]
}
```


## D433 compensated shell supply and actual structural grafting

Clean after-both crossing factors an actual tree into facing-alpha outer and extreme inner palettes. Strict compensation allows defective raw outer spectra under exact cut ownership, moment, residue chain and full vector conditions. Heterogeneous reflected stock, a modular compact reserve and offset same-bank composition give independent guarded supply. The Director accepts D433 at exact reviewed symbolic and audited scope. [Separate acceptance](../evidence/validation/D434_NQLS_ADAPTIVE_QUOTA_PERMUTATION_SUPPLY/D433_ACCEPTANCE.md) All Discovery remains PROVISIONAL. [Proofs](../evidence/validation/D433_NQLS_COMPENSATED_SHELL_SUPPLY/PROOFS.md) · [Reviewed synthesis](../evidence/validation/D433_NQLS_COMPENSATED_SHELL_SUPPLY/SYNTHESIS_REVIEW.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D433-NQLS-COMPENSATED-SHELL-SUPPLY",
  "investigations": [
    "D433"
  ],
  "kind": "exact-extractor",
  "status": "accepted",
  "title": "Independent compensated interval shells and structural grafts",
  "aliases": [
    "clean-port factorization",
    "compensated shell",
    "residue defect chains",
    "modular bouquet",
    "corrected bank order"
  ],
  "mechanism": "Insert an independent inner maximum port at the actual donor cut and require complete corrected outer differences.",
  "input": "A literal independently selected outer rank bijection, actual donor and independently supplied extreme inner attachment.",
  "topology": "Actual tree edges and named cut sides, with guarded bouquet and arbitrary-length caterpillar spine suppliers.",
  "domain": "Exact clean factorization and compensated row identities, independent heterogeneous and modular reserve terms and guarded spine composition.",
  "ports": "Facing-alpha clean host or actual compensated donor, and literal maximum inner port.",
  "resources": "Complete named label and difference palettes, full corrected row arithmetic and actual reserves or modular constraints.",
  "output": "Original faithful graft and exact scoped supplier or architecture restriction.",
  "exclusion": "Universal compatible shell supply and residual closure remain open. Discovery PROVISIONAL.",
  "dependencies": [
    "K-D432-NQLS-AFFINE-PLATEAU-TRANSPORT"
  ],
  "compatibility": [],
  "supersedes": [],
  "primary": [
    "evidence/validation/D433_NQLS_COMPENSATED_SHELL_SUPPLY/PROOFS.md",
    "evidence/validation/D433_NQLS_COMPENSATED_SHELL_SUPPLY/SYNTHESIS.md"
  ],
  "disposition": [
    "evidence/validation/D433_NQLS_COMPENSATED_SHELL_SUPPLY/MATH_REVIEW.md",
    "evidence/validation/D433_NQLS_COMPENSATED_SHELL_SUPPLY/SYNTHESIS_REVIEW.md",
    "evidence/validation/D433_NQLS_COMPENSATED_SHELL_SUPPLY/AUDIT.md",
    "evidence/validation/D433_NQLS_COMPENSATED_SHELL_SUPPLY/CLOSEOUT.md",
    "evidence/validation/D434_NQLS_ADAPTIVE_QUOTA_PERMUTATION_SUPPLY/D433_ACCEPTANCE.md"
  ],
  "navigation": [
    "evidence/validation/D433_NQLS_COMPENSATED_SHELL_SUPPLY/DECISION.md",
    "evidence/validation/D433_NQLS_COMPENSATED_SHELL_SUPPLY/RESULTS.json",
    "evidence/validation/D433_NQLS_COMPENSATED_SHELL_SUPPLY/CONTRASTS.json",
    "evidence/validation/D433_NQLS_COMPENSATED_SHELL_SUPPLY/WITNESS_INDEX.json"
  ]
}
```


## D434 adaptive quota permutations and cross-section supply

Compact above-terminal bouquets are exact displacement-multiplicity permutations. The two-quota scale lattice, signed modules, mixed-sign adaptive family and literal cross-bank consumer give guarded independent or joint constructions. Local width and global migration bounds distinguish the architectures. The Director accepts D434 at exact reviewed symbolic and audited scope. All Discovery remains PROVISIONAL. [Proofs](../evidence/validation/D434_NQLS_ADAPTIVE_QUOTA_PERMUTATION_SUPPLY/PROOFS.md) · [Reviewed synthesis](../evidence/validation/D434_NQLS_ADAPTIVE_QUOTA_PERMUTATION_SUPPLY/SYNTHESIS_REVIEW.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D434-NQLS-ADAPTIVE-QUOTA-PERMUTATION",
  "investigations": [
    "D434"
  ],
  "kind": "exact-extractor",
  "status": "accepted",
  "title": "Exact displacement quota supply and cross-section allocation",
  "aliases": [
    "compact displacement permutation",
    "primitive quota rotation",
    "adaptive bank palette",
    "cross-section physical quota"
  ],
  "mechanism": "Choose actual center and terminal palettes, exact displacement stocks and a colored joint label/weight allocation on independent sweep banks.",
  "input": "An independently specified actual graft and literal same-order collapsed caterpillar sweep.",
  "topology": "Actual bouquet root or final named spine donor, with retained centers, directs, empty sections and terminal ownership.",
  "domain": "Exact compact two-quota and signed stock conditions, guarded adaptive suppliers, and exact independent or coordinated bank completion.",
  "ports": "Physical donor cut, actual extreme inner root and explicit receiving centers for all terminal migrations.",
  "resources": "Both exact palettes, signed displacements, effective bank orders, and literal direct and terminal quotas.",
  "output": "Original-named graceful graft or exact scoped restrictions and checked allocation masks.",
  "exclusion": "Universal compatible geometry, arbitrary quota coverage and structural closure remain open. Discovery PROVISIONAL.",
  "dependencies": [
    "K-D433-NQLS-COMPENSATED-SHELL-SUPPLY"
  ],
  "compatibility": [],
  "supersedes": [],
  "primary": [
    "evidence/validation/D434_NQLS_ADAPTIVE_QUOTA_PERMUTATION_SUPPLY/PROOFS.md",
    "evidence/validation/D434_NQLS_ADAPTIVE_QUOTA_PERMUTATION_SUPPLY/SYNTHESIS.md"
  ],
  "disposition": [
    "evidence/validation/D434_NQLS_ADAPTIVE_QUOTA_PERMUTATION_SUPPLY/MATH_REVIEW.md",
    "evidence/validation/D434_NQLS_ADAPTIVE_QUOTA_PERMUTATION_SUPPLY/SYNTHESIS_REVIEW.md",
    "evidence/validation/D434_NQLS_ADAPTIVE_QUOTA_PERMUTATION_SUPPLY/AUDIT.md",
    "evidence/validation/D434_NQLS_ADAPTIVE_QUOTA_PERMUTATION_SUPPLY/CLOSEOUT.md",
    "evidence/validation/D435_NQLS_INDEPENDENT_SOURCE_STOCK_TRANSPORT/D434_ACCEPTANCE.md"
  ],
  "navigation": [
    "evidence/validation/D434_NQLS_ADAPTIVE_QUOTA_PERMUTATION_SUPPLY/DECISION.md",
    "evidence/validation/D434_NQLS_ADAPTIVE_QUOTA_PERMUTATION_SUPPLY/RESULTS.json",
    "evidence/validation/D434_NQLS_ADAPTIVE_QUOTA_PERMUTATION_SUPPLY/CONTRASTS.json",
    "evidence/validation/D434_NQLS_ADAPTIVE_QUOTA_PERMUTATION_SUPPLY/WITNESS_INDEX.json"
  ]
}
```

## D435 independent source stock and structural transport

Exact auxiliary ownership release preserves actual final incidence. Signed triple, adjacent and shared-center modules give independently selected clean constructions within their reserve and quota guards. A zero-direct construction uses an actual center-bearing middle. The Director accepts D435 at exact reviewed symbolic and audited retained-evidence scope. Discovery stays PROVISIONAL. [Separate acceptance](../evidence/validation/D436_NQLS_MOVABLE_GAP_STRUCTURAL_BYPASS/D435_ACCEPTANCE.md). [Proofs](../evidence/validation/D435_NQLS_INDEPENDENT_SOURCE_STOCK_TRANSPORT/PROOFS.md) · [Independent mathematical review](../evidence/validation/D435_NQLS_INDEPENDENT_SOURCE_STOCK_TRANSPORT/MATH_REVIEW.md) · [Reviewed synthesis](../evidence/validation/D435_NQLS_INDEPENDENT_SOURCE_STOCK_TRANSPORT/SYNTHESIS_REVIEW.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D435-NQLS-INDEPENDENT-SOURCE-STOCK",
  "investigations": [
    "D435"
  ],
  "kind": "exact-extractor",
  "status": "accepted",
  "title": "Independent auxiliary terminal stocks and structural transport",
  "aliases": [
    "auxiliary source stock",
    "redistributed stock",
    "signed displacement triple",
    "shared center transport"
  ],
  "mechanism": "Recompute an independent sweep on redistributed actual terminals, then use exact physical color allocation or independent signed permutation modules.",
  "input": "Named actual shell and marked spine, actual donor and independently graceful maximum-port inner component.",
  "topology": "Actual spine, centers, directs and physical terminal quotas, with selected auxiliary source stocks on actual sites.",
  "domain": "Exact relaxed-stock consumer, guarded clean isolated and overlapping module domains, sharp adjacent reserve, and scoped center-bearing middle routes.",
  "ports": "Final actual donor, literal facing cut and fixed source banks with actual destination centers.",
  "resources": "Auxiliary label and corrected-payment stocks, physical quota tranches, signed displacements and prefix capacity.",
  "output": "Complete named graft or exact architectural scope restriction on a supplied stock.",
  "exclusion": "Universal compatible source selection and covering structural decomposition are open. Discovery PROVISIONAL.",
  "dependencies": [
    "K-D434-NQLS-ADAPTIVE-QUOTA-PERMUTATION"
  ],
  "compatibility": [],
  "supersedes": [],
  "primary": [
    "evidence/validation/D435_NQLS_INDEPENDENT_SOURCE_STOCK_TRANSPORT/PROOFS.md",
    "evidence/validation/D435_NQLS_INDEPENDENT_SOURCE_STOCK_TRANSPORT/SYNTHESIS.md"
  ],
  "disposition": [
    "evidence/validation/D435_NQLS_INDEPENDENT_SOURCE_STOCK_TRANSPORT/MATH_REVIEW.md",
    "evidence/validation/D435_NQLS_INDEPENDENT_SOURCE_STOCK_TRANSPORT/SYNTHESIS_REVIEW.md",
    "evidence/validation/D435_NQLS_INDEPENDENT_SOURCE_STOCK_TRANSPORT/AUDIT.md",
    "evidence/validation/D435_NQLS_INDEPENDENT_SOURCE_STOCK_TRANSPORT/CLOSEOUT.md",
    "evidence/validation/D436_NQLS_MOVABLE_GAP_STRUCTURAL_BYPASS/D435_ACCEPTANCE.md"
  ],
  "navigation": [
    "evidence/validation/D435_NQLS_INDEPENDENT_SOURCE_STOCK_TRANSPORT/DECISION.md",
    "evidence/validation/D435_NQLS_INDEPENDENT_SOURCE_STOCK_TRANSPORT/RESULTS.json",
    "evidence/validation/D435_NQLS_INDEPENDENT_SOURCE_STOCK_TRANSPORT/CONTRASTS.json",
    "evidence/validation/D435_NQLS_INDEPENDENT_SOURCE_STOCK_TRANSPORT/WITNESS_INDEX.json"
  ]
}
```

## D436 movable-gap candidates

Exact reviewed movable-gap reconstruction, fixed-shell crossing selection, independent star ports, guarded endpoint renewal and a strict early-gap supplier at pinned geometry are Director-accepted at exact reviewed symbolic and retained-audit scopes. All 18 retained finite positives stay PROVISIONAL. [Separate acceptance](../evidence/validation/D437_INTERVAL_PERMUTATION_SYNTHESIS/D436_ACCEPTANCE.md) [Primary proofs](../evidence/validation/D436_NQLS_MOVABLE_GAP_STRUCTURAL_BYPASS/PROOFS.md) · [Synthesis](../evidence/validation/D436_NQLS_MOVABLE_GAP_STRUCTURAL_BYPASS/SYNTHESIS.md) · [Independent review](../evidence/validation/D436_NQLS_MOVABLE_GAP_STRUCTURAL_BYPASS/SYNTHESIS_REVIEW.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D436-MOVABLE-GAP",
  "investigations": [
    "D436"
  ],
  "kind": "exact-extractor",
  "status": "accepted",
  "title": "Named movable-gap reconstruction and star port return",
  "aliases": [
    "corrected spectrum cut selector",
    "independent leaf port",
    "early gap"
  ],
  "mechanism": "Raw residue recurrence, actual crossing counts and named colored residual allocation",
  "input": "Named bridge, independent outer rank map and star or other graceful inner, port rank",
  "topology": "Actual lobster bridge components and guarded endpoint modules",
  "domain": "Conditional ordinary reconstruction and independent early-cut pinned family",
  "ports": "Actual bridge ends, every leaf-star rank, returned facing endpoint under alpha guards",
  "resources": "Full corrected outer and inner palettes, physical center quotas and residual labels",
  "output": "Complete original bijection and guarded repeatable endpoint return",
  "exclusion": "No universal independent frame selection, arbitrary branch return or coverage expansion",
  "dependencies": [],
  "compatibility": [],
  "supersedes": [],
  "primary": [
    "evidence/validation/D436_NQLS_MOVABLE_GAP_STRUCTURAL_BYPASS/PROOFS.md",
    "evidence/validation/D436_NQLS_MOVABLE_GAP_STRUCTURAL_BYPASS/SYNTHESIS.md"
  ],
  "navigation": [
    "evidence/validation/D436_NQLS_MOVABLE_GAP_STRUCTURAL_BYPASS/DECISION.md"
  ],
  "disposition": [
    "evidence/validation/D437_INTERVAL_PERMUTATION_SYNTHESIS/D436_ACCEPTANCE.md"
  ]
}
```

## D437 symbolic interval-permutation supplier

At the earlier-gap pins, actual terminal and payment intervals are forced to separate. The upper interval has exact cycle and quota criteria. Independent lower modules give heterogeneous unscaled sufficient domains and, on fixed-final-quota rays satisfying the moment and upper test, a constructive common magnification with the independently supplied larger inner. Director-accepted at exact reviewed symbolic scope. [Separate acceptance](../evidence/validation/D437_INTERVAL_PERMUTATION_SYNTHESIS/D437_ACCEPTANCE.md). [Proof](../evidence/validation/D437_INTERVAL_PERMUTATION_SYNTHESIS/PROOFS.md) · [Independent challenge](../evidence/validation/D437_INTERVAL_PERMUTATION_SYNTHESIS/REVIEW.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D437-EARLY-INTERVAL-SUPPLY",
  "investigations": [
    "D437"
  ],
  "kind": "exact-extractor",
  "status": "accepted",
  "title": "Forced displacement intervals and guarded early-gap permutation supply",
  "aliases": [
    "upper interval cycles",
    "balanced displacement blocks",
    "common magnification"
  ],
  "mechanism": "Named separated palettes, one-sided cycles, interval permutations and signed moment transport",
  "input": "Independently supplied inner rank-zero port and earlier-gap two-section quota geometry",
  "topology": "Two actual spine hosts with k first centers, one final center and no direct leaves",
  "domain": "Exact pinned consumption, unscaled boundary domains and conditional common-magnification supply",
  "ports": "Actual second spine host and actual rank-zero inner port",
  "resources": "Two forced literal terminal/payment intervals and exact physical color quotas",
  "output": "Complete original reconstruction with both numerical inventories",
  "exclusion": "No universal unscaled selection, arbitrary branched spine closure or residual membership",
  "dependencies": [
    "K-D436-MOVABLE-GAP"
  ],
  "compatibility": [],
  "supersedes": [],
  "primary": [
    "evidence/validation/D437_INTERVAL_PERMUTATION_SYNTHESIS/PROOFS.md"
  ],
  "disposition": [
    "evidence/validation/D437_INTERVAL_PERMUTATION_SYNTHESIS/D437_ACCEPTANCE.md"
  ],
  "navigation": [
    "evidence/validation/D437_INTERVAL_PERMUTATION_SYNTHESIS/DECISION.md"
  ]
}
```

## D438 modular criterion and independent suppliers

Director-accepted at exact reviewed symbolic scope. An injective reduction of an exact signed owner map is compact-consistent exactly when a sole occupied complementary class member retains its payment and two occupied members reverse together or neither reverses. The signed D333 schedule has an exact lifting congruence modulo 64N (or its actual common denominator times N). Odd moduli always lift local candidates; at even moduli a local candidate can fail the integral lift. Within D333 a passing candidate has no formal reversals and is itself an integral realization.

Prospective reservation of each free head's actual half chain gives an independent O(S²) integer seed for arbitrary rooted lobsters. This is a compact ordinary supplier when the original size accommodates its maximum and the deleted root leaves fill the unused palette. Distinct actual cross-arm owners independently realize nontrivial exchanges at both modulus parities, including arbitrary quotas on 4k common-root centers under the stated reserve. The latter construction covers an already supplied ordinary domain. [Proofs](../evidence/validation/D438_ADAPTIVE_MODULAR_COMPRESSION/PROOFS.md) · [Independent challenge](../evidence/validation/D438_ADAPTIVE_MODULAR_COMPRESSION/REVIEW.md)

```lcl-capability
{
  "schema": 1, "id": "K-D438-MODULAR-COMPATIBILITY", "investigations": ["D438"],
  "kind": "conditional-consumer", "status": "accepted",
  "title": "Complementary residue accounting and signed integer lifting",
  "aliases": ["modular compression", "even modulus torsion"],
  "mechanism": "Complement-class occupancy and integer numerator congruences",
  "input": "Independent exact signed owner rows and injective residues at an actual zero root",
  "topology": "Named rooted tree after deleting only actual root leaves",
  "domain": "Exact compatibility and lifting within their signed owner scopes",
  "ports": "Actual nonleaf zero root and its removed leaves",
  "resources": "Occupied complementary pairs and both unused positive palettes",
  "output": "Exact compact reconstruction when the complementary criterion holds",
  "exclusion": "No independent universal compatible residue selection",
  "dependencies": [], "compatibility": [], "supersedes": [],
  "primary": ["evidence/validation/D438_ADAPTIVE_MODULAR_COMPRESSION/PROOFS.md"],
  "disposition": ["evidence/validation/D438_ADAPTIVE_MODULAR_COMPRESSION/D438_ACCEPTANCE.md"],
  "navigation": ["evidence/validation/D438_ADAPTIVE_MODULAR_COMPRESSION/OVERLAP.md"]
}
```

```lcl-capability
{
  "schema": 1, "id": "K-D438-QUADRATIC-SEED", "investigations": ["D438"],
  "kind": "standalone-supplier", "status": "accepted",
  "title": "Quadratic rooted integer seed by half-chain reservation",
  "aliases": ["quadratic height", "prospective half reserve"],
  "mechanism": "Avoid literal collisions of reserved affine coordinates in D333 schedules",
  "input": "Arbitrary named rooted lobster and a physical D333 schedule",
  "topology": "Any named lobster and specified actual root",
  "domain": "Independent consistent integer palettes, with ordinary completion conditional on capacity",
  "ports": "Zero root and actual half chains",
  "resources": "Two equal positive palettes and at most 21 newly reserved values per free choice",
  "output": "Quadratic maximum with the existing linear ratio bound",
  "exclusion": "No general original-scale bound or strict accepted ordinary expansion",
  "dependencies": [], "compatibility": [], "supersedes": [],
  "primary": ["evidence/validation/D438_ADAPTIVE_MODULAR_COMPRESSION/PROOFS.md"],
  "disposition": ["evidence/validation/D438_ADAPTIVE_MODULAR_COMPRESSION/D438_ACCEPTANCE.md"],
  "navigation": ["evidence/validation/D438_ADAPTIVE_MODULAR_COMPRESSION/DECISION.md"]
}
```

```lcl-capability
{
  "schema": 1, "id": "K-D438-CROSS-ARM-EXCHANGE", "investigations": ["D438"],
  "kind": "standalone-supplier", "status": "accepted",
  "title": "Independent cross-arm complementary exchanges",
  "aliases": ["signed owner cycle", "heterogeneous quota exchange"],
  "mechanism": "Four-arm signed owner cycles with disjoint rank bands, exact halves and reflected pairs",
  "input": "Common zero root with four-center groups and actual direct-leaf reserve",
  "topology": "4k actual branches at one root with arbitrary positive terminal quotas",
  "domain": "Unit arms at N at least 50k and heterogeneous arms at the specified reserve",
  "ports": "One named root, actual centers and their literal terminal slots",
  "resources": "Integer owner cycle, compact complementary pair and unused root ranks",
  "output": "Independent oversized and compact palettes with a genuine exchange per group",
  "exclusion": "Requires cross-packet owners and the reserve, already supplied ordinary domain",
  "dependencies": [], "compatibility": [], "supersedes": [],
  "primary": ["evidence/validation/D438_ADAPTIVE_MODULAR_COMPRESSION/PROOFS.md"],
  "disposition": ["evidence/validation/D438_ADAPTIVE_MODULAR_COMPRESSION/D438_ACCEPTANCE.md"],
  "navigation": ["evidence/validation/D438_ADAPTIVE_MODULAR_COMPRESSION/OVERLAP.md"]
}
```

## D439 low-ratio hierarchical supply and fixed-kernel separation

Director-accepted at exact reviewed symbolic scope. The literal dyadic path and ordered heterogeneous branching groups have exact hierarchical inventory, attaining O(S log S) height with logarithmic ratio and exact original scale at the different parameter A=1. The ascent forest proves capacity and sharp dyadic endpoint ratio infimum. Exact kernel separation, last-variable avoidance and termwise additive expansion give scoped lifting conditions. Compatible fixed kernels can force exponential height. Root-union and even off-spine stock independently extend the guarded topology classes. Universal operands and strict ordinary coverage expansion remain open.

One audited PROVISIONAL comparison recorded 145 first lifts, 117 completed local menus without coarse assignment and 18 event limits. On B the literal reallocation of two same-level owners removes a forced equality and yields an additive compact parity-base seed at the same levels. The 15 full certificates cover three named originals in the roster. [Proofs](../evidence/validation/D439_HIERARCHICAL_OWNERSHIP/PROOFS.md) · [Review](../evidence/validation/D439_HIERARCHICAL_OWNERSHIP/MATH_REVIEW.md) · [Synthesis](../evidence/validation/D439_HIERARCHICAL_OWNERSHIP/SYNTHESIS.md)

```lcl-capability
{
  "schema":1, "id":"K-D439-HIERARCHICAL-SUPPLY", "investigations":["D439"],
  "kind":"standalone-supplier", "status":"accepted",
  "title":"Low-ratio hierarchical seed supply",
  "aliases":["degree blocks","ascent forest","logarithmic ratio"],
  "mechanism":"Consecutive cross-level payments, guarded union and literal even enrichment",
  "input":"Actual ordered degree groups or independently supplied compatible root components",
  "topology":"Dyadic paths and guarded variable-degree branching lobsters",
  "domain":"Exact guarded integer seed domains and the separately specified original-scale cases",
  "ports":"Actual zero root, hierarchy levels and physical spine neighbors",
  "resources":"Named signed owner map and complete equal palettes",
  "output":"Independent polynomial height and logarithmic ratio on the supplied domains",
  "exclusion":"No universal compatible levels or ordinary residual expansion",
  "dependencies":[], "compatibility":[], "supersedes":[],
  "primary":["evidence/validation/D439_HIERARCHICAL_OWNERSHIP/PROOFS.md"],
  "disposition":["evidence/validation/D439_HIERARCHICAL_OWNERSHIP/D439_ACCEPTANCE.md"],
  "navigation":["evidence/validation/D439_HIERARCHICAL_OWNERSHIP/DECISION.md"]
}
```

## D440 exact owner exchange and guarded small-integer supply

Reviewed symbolic candidates pending Director disposition. Exact row-span exchange decides which collisions survive a same-class transposition. Repairing the owners' own forced tie grows the kernel monotonically when that swap removes its remaining row. Reduced pivots and componentwise exceptional bounds give bounded integer bases, with exact cycle witnesses under the incidence hypothesis. Height-two self-owner starts have an exact quota-sensitive transposition distance to separation even when linear-height fine labels exist. The B and K guarded quota constructions supply actual originals by selecting different integer coordinates at the same owner geometry.

The sole PROVISIONAL comparison found 18 full certificates across ten actual named originals. The K sibling rank exchange preserves both positive inventories and releases the physical pair by changing which sibling receives which rank. Universal small-integer selection and strict ordinary expansion remain unproved. [Proofs](../evidence/validation/D440_ADAPTIVE_OWNER_LATTICES/PROOFS.md) · [Synthesis](../evidence/validation/D440_ADAPTIVE_OWNER_LATTICES/SYNTHESIS.md) · [Review](../evidence/validation/D440_ADAPTIVE_OWNER_LATTICES/MATH_REVIEW.md)

```lcl-capability
{
  "schema":1, "id":"K-D440-OWNER-LATTICE", "investigations":["D440"],
  "kind":"conditional-consumer", "status":"pending",
  "title":"Exact owner exchanges and small integer lattice lift",
  "aliases":["monotone tie repair","signed incidence","sibling quota release"],
  "mechanism":"Row spans, local minor bounds, directed cycles and physical rank symmetry",
  "input":"Actual coarse levels and literal compatible signed owner rows",
  "topology":"Named rooted trees with guarded structural suppliers on specific lobster families",
  "domain":"Exact conditional separation and independent guarded small-height or quota results",
  "ports":"Actual zero root, owner slots and physical retained quota hosts",
  "resources":"Signed owner basis, matching reflected pairs and both positive palettes",
  "output":"Exact integer lift or named reconstruction under stated capacity",
  "exclusion":"No universal topology/ownership selector or strict new ordinary coverage",
  "dependencies":["K-D439-HIERARCHICAL-SUPPLY"], "compatibility":[], "supersedes":[],
  "primary":["evidence/validation/D440_ADAPTIVE_OWNER_LATTICES/PROOFS.md"],
  "disposition":["evidence/validation/D440_ADAPTIVE_OWNER_LATTICES/CLOSEOUT.md"],
  "navigation":["evidence/validation/D440_ADAPTIVE_OWNER_LATTICES/DECISION.md"]
}
```
