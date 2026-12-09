# Failed hypotheses and adverse controls

These are failures of specified rules or claims. None is a nongraceful-lobster certificate. The preserved primary excerpts and preceding audit contain the original reasoning and corrected dispositions.

| ID | Failed inference / evidence | Consequence for this project |
|---|---|---|
| F-SEP | Separate leaf/component feasibility need not combine. On P4 with middle labels 0 and 3, the two end jobs can each be done alone but cannot jointly use labels/differences once each. | Keep joint inventories and actual incidences. The unrestricted path has four named graceful labelings. |
| F-EQUAL | Bounded C007: fixed prefix 0–2–1 leaves labels and differences {3,4}, yet the required new one-leaf branch cannot use them consistently. | Equality `R=D` alone is not a continuation theorem. |
| F-SUPPORT | C008 and C009: locally supported large differences can demand unavailable or incompatible physical incidences. C009's prefix (1,2,4) with m=9 forces 9,8,7 through zero beyond the available degree capacity. | Difference-by-difference support is weaker than simultaneous incidence feasibility. |
| F-ALPHA | The seven-vertex subdivided claw is ordinarily graceful but lacks an alpha-labeling under the retained obstruction. | Alpha-only search cannot establish unrestricted nongracefulness or cover every lobster. A direct ordinary witness is kept in checker tests. |
| F-COUNT | Corrected H229-C: named counts `G(P6)=24` and `G(spider(2,2,1))=16` refute the proposed count monotonicity. | A false count inequality does not refute a weaker existence-preservation claim. Both counts are independently reproduced. |
| F-TOPOLOGY | R243's connector can create a graceful expanded tree with additional edges. | Check the original target; successful expansion is not a labeling of the original graph. |
| F-SUPPLY | A complete solver solution can yield a valid prefix without supplying a noncircular construction from parameters. | Keep extraction labeled `solver_derived_exploratory_prefix`; require an independent supplier proof. |
| F-PROJECTION | On P6, omitting either resource mask or the live frontier label merges prefixes with different completion counts. | Preserve the full DP key; explicit pairs and oracle counts are in `SEARCH_REVIEW.md`. |
| F-FIXED-INTERVAL | For q=r=1 and zero padding, the above-side ell=2 interface succeeds at K=1,2 but is impossible for every K>=3. | The elementary prefix bipartition proof is in `B2_INTERVAL_OBSTRUCTION.md`; the balanced supplier uses ell=3 instead. |
| F-UNEQUAL-SEED | B2-UNEQUAL-SEED-001: the eight-vertex prefix `[[1],[2],[]]` with A-side `0..3` / B-side `4..7` bijective domains and pin `h(s:2)=4` has no graceful labeling. Analytic obstruction (difference 1 forces `h(s:1)=3`; `a+2b−x=18` admits only `(a,b,x)∈{(5,7,1),(6,7,2),(7,6,1)}`; every resulting assignment duplicates difference 4 on at least two actual edges) confirmed by independent recomputation and a separate reviewer challenge; bounded DFS (65 nodes) and direct-permutation oracle (5,040/5,040 permutations, 144 domain-admissible) both exhausted with 0 solutions. | The falsified claim is exactly this alpha/physical-port template — not the unrestricted eight-vertex tree, not the unequal B2 family at any K, not a nongracefulness certificate. The conditional all-K high-side shift is retained as a conditional identity only. Full record: `B2_UNEQUAL_SEED.md`. |
| F-INTERFACE-K6 | For `q=1,r=2,z0=z1=0` and every `K>=6`, the exact eight-vertex prefix through `s:2` cannot leave unused labels `[ell,ell+K-1]`, unused differences `1..K`, and physical port `ell-1` or `ell+K`, for any `ell` or side (no alpha assumption, no root pin). Maximum difference `K+7` forces labels `0` and `K+7` into the prefix; the two used-label blocks have span at most 6; all prefix edges must cross for `K>=6`; the connected 4/4 bipartition forces `ell=4`; high-block compression by `K` gives exactly the forbidden p=4 seed (above side directly, below side after complementation by `7-g`, a proof map not a counting quotient). | The falsified claim is the all-K interval/adjacent-port interface for this family at `K>=6` — not ordinary nongracefulness of the full tree, and does not settle smaller K (the preserved `K=1,ell=1`, above-side pilot is feasible; `K=2..5` are not adjudicated here; threshold 6 sufficient, sharpness not established). Consequence: the queued pin sweep is superseded as a repair of this interface. ACCEPTED at reviewed revision `2cfb2df` (D018). The later port-5 supplier uses a distinct nonadjacent interface and does not invalidate this obstruction (D020). Full proof: `B2_INTERFACE_OBSTRUCTION.md`. |

## Current B2 fixed-interval control

For profile `[[1],[1],[],[]]` (m=7), the prescription `s:2=2`, `s:3=1` is infeasible in the exact finite model; shifting to `s:2=3`, `s:3=2` has a checked full witness. The release pilot and independent control tests preserve this contrast. `evidence/validation/VALIDATION_REPORT.md` states what completed during this build.

Thus the rule "always return the above interval starting at 1" already fails on this case. The graph's ordinary gracefulness remains witnessed. This does not exclude other shifted intervals, the below side, a noninterval interface, or a construction that relabels earlier vertices. The case was selected as a diagnostic control, not advertised as a novel theorem.

## Historical disposition rule

The C009 source filename and early header say provisional; the later retained counterexample index adopts the obstruction. Likewise use the corrected N246 count review rather than reviving the earlier H229-C claim. The archive preserves both context and correction so a fresh agent can see why the disposition changed.

For new failures, retain the exact original graph, parameters, declared restrictions, source/config identity, witness or scope of exhaustion, and the claim actually falsified. A smaller counterexample must still falsify that same claim; deleting a vertex changes the target and requires recomputing labels/domains.

### F-B4-2111-PORT-TEMPLATE

A discarded nine-vertex left-component template required alpha low-class
size 4, with `b:0:0=3` and `s:2=4` on the original first-three-section
unit graph. Any alpha edge of difference 1 at that cut must join labels
3 and 4. The two named vertices are nonadjacent, so this exact template
is impossible. The obstruction follows from the required edge difference
and uses no search. The accepted label-zero extension supplies the
`2111` seed through a different port state. [Derivation](B4_UNPADDED_2111.md)

### F-ZERO-PORT-FRESH-LABEL

For a graceful seed on n vertices, keeping old labels fixed and
assigning fresh label n to one new leaf at a host of label c>0
duplicates the old difference n-c, which lies in 1..n-1. This
rules out that fixed-label step at that host. It is an arithmetic
obstruction to the operation. [Zero-port proof](ALPHA_ZERO_PORT_LEAF_EXTENSION.md#host-restriction-and-source-comparison)

### F-MINIMUM-HIGH-WRONG-HOST

For an alpha seed on n vertices with low size p, raising old highs
by one and giving a fresh leaf label p at an old high host p+c with
c>0 gives difference c+1. That difference occurs in the shifted
old spectrum 2..n. This rules out that placement. In the composed
(q,r,1,1) seed the second center is two above the minimum high,
so the insertion belongs in the left component before R241.
A host at distance two from a supplied witness also puts the
new leaf at distance three from that same path.
[Minimum-high proof](ALPHA_MINIMUM_HIGH_LEAF_EXTENSION.md#scope-and-source-comparison)

### F-UPPER-BLOCK-WRONG-THRESHOLD

The retained relabeled nine-vertex alpha left state has p=4,
actual high exit 5, and the third center at 1, one edge from its
witness. Threshold c=8 meets the numerical bounds but selects only
s:0, whose full incident spectrum is {6,8}. It lacks the required
{7,8}. A single insertion at c=8 shifts those two differences
to 7 and 9 and creates a new difference 7 at the label-one host.
The unaffected first terminal edge already supplies 7, and
difference 6 is missing. This is a failure of that placement.
The supplied c=7 selects the full required block.
[Proof](ALPHA_UPPER_BLOCK_LEAF_INSERTION.md#independent-base-on-the-original-left-graph)

### F-B4-FOURTH-2-R241-ENTRANCE-ONE

With s:3=1 in the low class of the five-vertex original
right component, fixing s:4=3 repeats difference 2 and
fixing s:4=4 repeats difference 3. The low and high physical
classes force these cases. The retained left exit offset one
requires this entrance under the unchanged R241 connector
rule. This rules out that join with that left exit and
right component. [Proof](B4_FOURTH_2_SUPPLY.md#restricted-right-component-compatibility)

### F-QR12-MINIMUM-HIGH-PLACEMENT

The supplied 1212 state has low-class size 8 and actual host
b:1:0=10. Raising every high by one and giving the fresh leaf
label 8 makes weight 3 at host label 11, repeated in the
shifted old spectrum [2,15]. This is failure of the proposed
minimum-high placement at this particular host. The lower-block
rule instead uses the supplied full spectrum [7,14] at c=4.
[Conditional lower-block proof](ALPHA_LOWER_BLOCK_LEAF_INSERTION.md#comparisons-and-limits)

### F-QR12-BASE-UPPER-THRESHOLD-12

The initial 1212 proof draft used upper threshold 12. This
includes l:2:0:0 along with s:0 and l:0:0:0, and the complete
incident spectrum is [9,12,13,14]. The proof and certificate
use threshold 13, whose incident multiset is [12,14].
[Preserved draft and correction](../evidence/validation/B4_UNPADDED_QR12_001/attempts/base-upper-threshold-draft/README.md)

### F-B4-1122-FIXED-LOW-ADJACENT-GROWTH

For integer t>=3 the exact prefix `[[1],[1],[t],[2],[]]` with
the retained seven named low pins and physical s:4=7 cannot
supply all alpha differences. High labels remain free apart
from the exit. The spectrum forces s:0=M and the fixed
non-third-terminal differences omit M-2. A third terminal at
center label 2 would require the already used M to supply it.
[Restricted proof](B4_THIRD_ZERO_HOST_SEED.md#restricted-obstruction-with-all-seven-named-lows-fixed)

### F-B4-1122-ZERO-HOST-ADJACENT-SEED

On the exact normalized 1122 prefix the one first-witness
DFS query with full [0,6]/[7,14] alpha domains and only
b:2:0=0,s:4=7 exhausted after 17,514 nodes with count zero.
This is a computational negative for the stated physical
host and exit. The retained adjacent seed has b:2:0=2.
[Original-bound query record](../evidence/validation/B4_THIRD_ZERO_HOST_SEED_001/query_record.json)

### F-B4-1122-ZERO-HOST-NONADJACENT-K1-INTERFACE

The high-shifted zero-host seed with normalized s:4=8 leaves
R={7} and D={1} at K=1. The actual port is 9, so the sole
s:4--s:5 edge has difference 2. This rules out that singleton
interface. At K=2 the completed path labels (10,8,7) straddle
the class of the middle vertex and prevent alpha threshold
separation for that labeling. The [later direct singleton](B4_THIRD_ZERO_HOST_K1_DIRECT.md)
supplies K=1 using a different resource contract.
[Precise scope](B4_THIRD_ZERO_HOST_NONADJACENT.md#original-path-completion-and-scope)

### F-B4-Q1T2-K1-RETAINED-CORE-SINGLE-CUT

On the retained q=1 core with first center label 3, appending
a leaf at label c while raising every old label at or above c
by one would require the exact cut-crossing difference set
[c-3,12]. Each possible integer c in [4,13] fails that set on
the retained ledger. This rejects the fixed-label single-cut
template for the first addition. The relabeled core supplies
the rooted family through a different crossing spectrum.
[Analytic restriction and new ledger](B4_Q1T2_K1_ROOTED_CORE.md#exact-core-and-the-retained-comparison)

### F-B4-1R22-FIXED-1122-LOWER-BLOCK

The complete lower incidence multiset at second center b:1:0
fails on both saved 1122 diagnostic ledgers and the distinct
third zero-host ledger for every cut c=1,...,7. Only the
adjacent diagnostic at c=2 has the correct cardinality, but
its weight 9 replaces the required 10. This rejects the
specified fixed-ledger insertion templates even with the first
port allowed to move. A separately supplied max-host and zero
terminal ledger supports the positive 1R22 construction.
[Exact comparison](B4_UNPADDED_1R22_SUPPLIER.md#why-the-retained-lower-block-instances-cannot-be-imported)

### F-B4-1R22-K1-DELETED-SECOND-PREFIX-SHIFT

Deleting the second center and its original terminal from the
retained r=1 normalized 1R22 ledger and subtracting one from
each surviving label gives the specific 13-vertex alpha
prefix of the deleted-second core, with p=6, s:1=0 and s:4=7.
One high shift leaves R={6}, D={1} and s:4=8. Its only
pending edge would have weight 2. This is a failure of that
specific retained-prefix transport, rather than a root-pin
obstruction. The direct full core has its own exact ledger.
[Core proof and comparison](B4_1R22_K1_ROOTED_CORE.md#exact-core-and-construction)

### F-B4-12T2-RETAINED-1222-UPPER-BLOCK

For the specified retained 16-vertex 1222 ledger at
b:2:0=3, preserving s:4=9 under upper-block insertion
requires c=10,...,15. At c=14 the actual and required
incident counts coincide, but the full spectrum is
{8,12,13,14,15} instead of [11,15]. Other cuts fail the
count. The rejection is specific to that fixed ledger,
physical host and port-preserving transition.
[Exact comparison](B4_12T2_ZERO_HOST_SUPPLIER.md#restricted-comparison-with-the-retained-r2-ledger)

### F-B4-12T2-K1-UPPER-INCIDENCE-AS-CROSSING

On the retained 13-vertex core `[[1],[1],[],[2],[],[]]`,
all twelve old edges meet the upper side at cut 2. Only six
cross it. The six same-side upper edges keep their weights
under the shift, for example the old first terminal edge
with labels 3 and 2 and difference 1. Substituting all upper
incidences for the cut-crossing set gives [1,12] instead of
the required [7,12]. The ordinary crossing-cut insertion
uses the six actual crossings and succeeds.
[Exact calculation](B4_12T2_K1_ROOTED_CORE.md#retained-original-and-a-single-ordinary-insertion)

### F-B4-1R32-SHIFT-AT-SEED-CUT

After minimum-high insertion at the second center in
the exact (1,r,3,2) prefix, using the original cut 8 for
the final high shift moves H and the new leaves together.
Their differences [1,r-2] stay assigned, including 1 for
all r>=3, and the missing labels start at 8. This rejects
that fixed transformation as a supplier for the required
inventories. The proved shift uses the updated cut r+6.
[Exact shift calculation](B4_1R32_MINIMUM_HIGH_SUPPLIER.md#updated-high-shift-and-original-suffix)

### F-B4-1R32-K1-UPPER-INCIDENCE-AS-CROSSING

On the retained 14-vertex core `[[1],[2],[],[2],[],[]]` at
cut 3, all thirteen edges meet an upper-side vertex. The
seven crossings have differences [7,13]. The six same-side
upper edges have differences [1,6], all preserved by a
shift of that side. Using the full upper-side incidence
spectrum [1,13] fails the ordinary cut hypothesis. This
rejects the substitution on this ledger. Using the actual
crossing set gives the accepted growth.
[Exact calculation](B4_1R32_K1_ROOTED_CORE.md#retained-ordinary-core-and-complete-cut-premise)

### F-B4-1RT2-FLAT-THIRD-TERMINAL-LABELS

Continuing the original-third-terminal formula r+11+j at
fresh terminal index j=3 gives r+14, already the label at
physical s:2. The accepted supplier separates the original
third-terminal names from fresh names, whose labels start
at r+15. The collision rejects only the flat formula.
[Exact formula](B4_1RT2_TWO_HOST_COMPATIBILITY.md#named-normalized-formula)

### F-B4-1RT2-K1-INTERVAL-TRANSPORT

The normalized 1RT2 supplier retains its nonadjacent K>=2
contract. At K=1 the same shift leaves R={r+6}, D={1} and
physical s:4=r+8. Its single pending edge would have weight
two. This confirms the previously proved interface restriction
on this exact family. The new ordinary core lift uses
R={r+4}, D={6} at physical s:4=r+10 and completes the target.
[Prior interface](B4_1RT2_TWO_HOST_COMPATIBILITY.md#original-nonadjacent-suffix)
· [Direct singleton](B4_1RT2_K1_DIRECT_SINGLETON.md#direct-formula-and-exact-singleton)

### F-B4-1342-PORT-PRESERVING-UPPER-BLOCK

On the retained normalized `[[1],[3],[4],[2],[]]` alpha
labeling, require H=b:0:0=1 and unchanged physical s:4=10.
Shift all old labels at least c by h and give the prescribed
fresh first terminals c through c+h-1 at H. For c=11..18,
the signed excess difference sum per unit h is
4,2,1,1,1,1,1,-1. Hence this exact template fails for every
positive batch, including attempts that bypass the lemma's
complete incidence premise. The failure leaves other
labelings and insertion interfaces open.
[Complete ledgers and proof](B4_1342_FIXED_LEDGER_UPPER_BLOCK_OBSTRUCTION.md)

### F-B4-1342-ALL-LEDGER-PINNED-UPPER-BLOCK

The operation now fails for all normalized graceful alpha
labelings of the exact named 1342 original with [0,8] low,
[9,18] high and b:0:0=1, b:2:0=0, s:4=10. For each
c=11..18 the selected count differs from 20-c by the
degree and descending-difference proof, so no positive
batch of the exact upper-block shift and insertion can
succeed. The pinned alpha class is nonempty. This is a
transition obstruction with the stated pins and retains
the preceding fixed-ledger failure as separate evidence.
[Quantified proof](B4_1342_ALL_LEDGER_PINNED_OBSTRUCTION.md)

### F-B4-1342-RELAXED-FIRST-HOST-FIXED-EXIT

For the exact named 1342 graph with low labels [0,8], high
labels [9,18], physical b:2:0=0 and s:4=10, relaxing the
first host to any a in [2,8] did not supply the general-host
upper-block predicate [c-a,18] at any c in [11,18].
Thirty-three pairs fail proved necessary tests, and all
23 admitted pairs are exhausted by reviewed exact DFS.
The conclusion covers this exact domain and predicate.
[Scope and evidence](B4_1342_RELAXED_HOST_SEED_RESULT.md)

### F-B4-1342-U9-RELAXED-HOST-UPPER-BLOCK

On exact named 1342 with physical b:2:0=0 and s:4=9, alpha
classes [0,8] and [9,18], host a=2..8 and c=10..18, no
candidate supplies the complete spectrum [c-a,18]. The six
structurally admissible selected sets fail by actual incidence
and label constraints. The prescribed operation requires
this spectrum for every positive h, so it is rejected across
that domain. The two-pin alpha existence question without
the insertion predicate is outside the obstruction.
[Structural proof](B4_1342_U9_STRUCTURAL_OBSTRUCTION.md)

### F-B4-1342-TWO-EXITS-UPPER-BLOCK-CLOSEOUT

The new label-one proof rejects the complete selected
spectrum on named 1342 at b:2:0=0 and physical s:4=9 for
c=10..18 and every prescribed positive batch. Together with
the retained results, the exact upper-block interface is
rejected throughout host labels a=1..8 at exits 9 and 10,
subject to c strictly above the actual exit and c<=18, and
the alpha bands [0,8] and [9,18]. Prior results retain their
individual proof or reviewed computational evidence.
[Closeout and scope](B4_1342_U9_A1_ANALYTIC_CLOSEOUT.md)

### F-B4-JOINT-MAX-ROOTED-CORE-RETAINED-CUT-TRANSFERS

The retained q=2,r=1 ledger at physical b:1:0=8 and the
retained q=1,r=2 ledger at physical b:0:0=4 have no complete
crossing tail required for adding the missing named terminal
by the exact one-cut shift. All proper cuts 1..13 and both
endpoint arithmetic comparisons fail on each ledger. The
single separate joint maximum-rooted search is INCOMPLETE,
with no feasibility verdict.
[Proof and bounded outcome](B4_JOINT_MAX_ROOTED_CORE_PILOT.md)

### F-B4-JOINT-22-DIRECT-LEDGER-A

The displayed Case A choices on named `[[2],[2],[],[2],[],[]]`
with s:1=0 and physical s:2=14 give two copies of difference 2
and omit 6. The latter is already impossible in its remaining
terminal assignment because labels 4 and 10 are occupied by the
first and second centers. This rejects the stated arrangement.
The direct Case B ledger supplies the exact rooted core.
[Candidate construction and ledger](B4_JOINT_22_DIRECT_LEDGER.md)

### F-B4-JOINT-22-SECOND-HOST-FIXED-LEDGERS

At physical b:1:0=9, the accepted Case B q=r=2 ledger and
its q=3,r=2 output from first cut 11 both lack the full
ordinary crossing tail at every threshold. The ranges
are 0..15 and 0..16, including endpoint comparisons.
This rejects the exact prescribed second-host shift and
insertion for any positive batch on either fixed ledger.
Other graceful labelings and transitions remain open.
[Full spectra and proof](B4_JOINT_22_CUT_COMPAT.md)

### F-B4-JOINT-23-CASE-A-AND-SECOND-HOST

The displayed s:1=0 partial allocation on C(2,3) cannot
place pending weight 7 after assigning labels 4 and 11
to the nonadjacent left centers. Other Case A choices
remain open. The supplied Case B ledger is graceful.

At physical b:1:0=10 in that Case B ledger, every proper
cut and both endpoint comparisons fail the necessary
crossing tail. Thus the specified positive batch fails
on this fixed ledger. The result gives no obstruction
to a relabeled core or other second-host transition.
[Scoped falsifiers](B4_JOINT_23_MAX_ROOTED_CORE.md)

### F-B4-JOINT-22-CUT-13-TOP-PAIR-ZERO-RIGHT

The specific second-host plan with s:0=13, s:2=14,
c=13 and s:3=0 cannot supply the required tail on
C(2,2). Its four crossings force b:1:0=2. Choosing
s:1=1 then needs b:0:0=2, choosing s:1=2 repeats
the host label, and s:1>=3 yields a weight at most
10. Other upper selections and right-zero ledgers
remain open. An alternative with s:1=0 succeeds.
[Scoped proof](B4_JOINT_SECOND_CENTER_CUT_READY_22.md)

### F-B4-K2-D062-SINGLE-GAP-TRANSPORT

On the exact named target `[[2],[2],[2],[2],[],[],[]]`,
the D062 K=1 labeling F with q=r=t=2 gives no graceful
extension under the tested single-gap model. Embed each
old label as x + I[x>=c] for c=0..18. Assign only the 17
names through the original s:4 boundary, then place c
and the embedded old s:5 label on physical s:5 and s:6
in either order. Eleven cuts repeat a prefix difference.
At each of the eight valid prefixes the two available
orders fail to use the exact missing difference multiset.
The 38-case grid was exhausted. Other named labelings and
other suffix interfaces are outside this negative.
[Proof and full scope](B4_K2_D062_TWO_EDGE_TRANSPORT.md)

### F-B4-K2-D062-TWO-GAP-ORDER-PRESERVING

On the exact original `[[2],[2],[2],[2],[],[],[]]`, retain the
17 D062 K=1 labels in their relative order after withholding old
s:5. Map them to the increasing complement of any two holes
from [0,18], then place those holes on the original s:5 and s:6
in either order. All 342 distinct cases fail. There are 161
prefixes with repeated assigned differences and ten valid
prefixes with unusable suffix inventories. This exhausts the
specified order-preserving transport and preserves the separate
single-gap failure. Other prefix rank orders remain open.
[Proof and exact scope](B4_K2_D062_TWO_GAP_ORDER_PRESERVING.md)

### F-B4-K2-D062-S4-ADJACENT-RANK-EXCHANGES

On the exact retained original `[[2],[2],[2],[2],[],[],[]]`,
the two tested D062 prefix rank exchanges (9,10) and (10,11)
give no graceful completion under any of the 171 two-gap pairs
and two physical suffix orders per rank. The first exchange has
one valid prefix, but its two suffix weights cannot supply D={1,7}.
The second exchange necessarily repeats an assigned difference
by the exact named rank-gap argument. The 684-map negative
leaves other rank changes and independent suppliers open.
[Proof and exact scope](B4_K2_D062_S4_ADJACENT_RANK.md)

### F-B4-D068-FIRST-HOST-UPPER-BLOCK

**REJECT** prescribed first-host upper-block insertion on the
exact D066 normalized `[[2],[2],[2],[2],[]]` ledger at
b:0:0=6 with physical s:4=9 held fixed. All seven admissible
cuts c=10,…,16 fail the full incidence predicate. For any
positive batch h the edge-difference sum falls short by h
times the corresponding strictly positive selected-count deficit.
The zero batch is the identity. Other ledgers and insertion
rules remain outside this failure.
[Proof and exact scope](B4_D068_FIRST_HOST_UPPER_BLOCK.md)

### F-B4-D070-SECOND-HOST-LOWER-BLOCK

**REJECT** the prescribed lower-block insertion at physical
b:1:0 on the D070 supplied normalized `[[q],[2],[t],[2],[]]` maps.
For exact q,t>=2 and c=6,7,8, the count surplus is q−2 plus
3,5,5 respectively. Each positive batch has a positive
difference-sum surplus equal to its size times that surplus.
No other suppliers or second-host rules are excluded.
[Proof and exact scope](B4_D070_SECOND_HOST_LOWER_BLOCK.md)

### F-B4-D071-PINNED-DUAL-BLOCK

**REJECT** simultaneous upper-block supply at b:0:0 and lower-block
supply at b:1:0 on a single normalized alpha-graceful labeling of
named 2222 with b:0:0=5, b:2:0=0 and s:4=9. All port-admissible
cuts u=10..16 and d=6..8 are covered by the symbolic degree,
containment and named-incidence contradictions. This concerns
these two complete predicates under these pins.
[Proof and exact scope](B4_D071_PINNED_DUAL_BLOCK_OBSTRUCTION.md)

### F-B4-D072-UNPIN-FIRST-HOST-DUAL-BLOCK

**REJECT** simultaneous complete upper and lower incidence
premises on the exact named normalized 2222 original with
s:4=9, b:2:0=0 and any first-host label a=1..7. The structural
proof covers u=10..16 and a<d<=8. Other exits and other growth
rules remain distinct proof obligations.
[Proof and exact scope](B4_D072_UNPIN_FIRST_HOST_DUAL_BLOCK.md)

### F-B4-D073-U8-DUAL-BLOCK

**REJECT** the same-ledger complete upper and lower block premises
on the exact named normalized 2222 original at physical s:4=8,
b:2:0=0 and any a=1..7. The proof covers 9≤u≤16 and a<d≤8
by count equality and actual original incidence contradictions.
Other exits, labelings outside this orientation, and growth methods
with different premises remain distinct.
[Proof and exact scope](B4_D073_U8_DUAL_BLOCK_STRUCTURAL.md)

### F-B4-D074-U10-DUAL-BLOCK

**REJECT** same-ledger upper and lower complete block supply
on normalized named 2222 with physical s:4=10, b:2:0=0 and free
first-host a=1..7. The structural proof covers all retained cuts.

**REJECT** K=2 completion of the specified high-shift interface
at offset three above max(R). Its first pending original edge
cannot realize either unused difference, independently of seed
existence. Other labelings and interfaces have separate scope.
[Proof and exact scope](B4_D074_U10_DUAL_BLOCK_FEASIBILITY.md)

### F-B4-D075-DIRECT-2322-K1-INTERFACE

**REJECT** completing K=1 by the direct 2322 seed's high-shift interface.
It leaves R={9} and D={1} at physical s:4=11, so the only pending
edge would have weight 2. The separate K=1 construction is unaffected.
[Proof](B4_D075_DIRECT_2322_ALPHA_S4_10.md) · D076

### F-R241-PAIRED-SPINE-L1

**REJECT** the exact high-shift suffix interface for one trailing empty section. At L=1 it leaves only vertex label P and difference 1 at physical exit s:(n−1)=P+2. The sole original pending edge would use difference 2. This result concerns that interface. [Proof](R241_PAIRED_BRANCHED_SPINE.md#exact-suffix-resources-and-termination) · D078

### F-R241-TWO-CENTER-STRICT-PORT

**REJECT** universal fixed physical offsets (1,1) for positive quotas on `[[a,b],[c]]`. On original `[[1,1],[1]]` the cut of size four and pins s:0=1, s:1=5 force a repeated original difference. This same graph has graceful alternate-port states. The verified (1,0) state also cannot directly precede an entrance of offset 1 under the prescribed R241 placement. [Proof](R241_TWO_CENTER_PORT_FALSIFIER.md) · D079

### F-R241-EQUAL-ONE-PAIR-ZERO-TO-ONE

**REJECT** offsets (0,1) on the original `[[1],[1]]`, at cut P=3 with s:0=0 and s:1=4. The required weight five forces b:0:0=5, and the only two remaining first terminal values duplicate an original weight. The same original supplies (0,0). The replacement `[[a],[a+1]]` has different original quotas and supplies (0,1). [Proof](R241_ZERO_TO_ONE_BRIDGE.md) · D080

### F-R241-UNEQUAL-FIRST-PAIR-ONE-ZERO

**REJECT** the original `[[1,2],[1]]` supplier at physical offsets (1,0). With P=5, the edge-weight sum forces one of three center-label triples, each missing weight 8 or duplicating weight 4. The same original is graceful at offsets (2,0). The tied-quota replacement `[[1,b],[b]]` is a different domain and supplies (1,0). [Proof](R241_UNEQUAL_TWO_CENTER_RETURN.md) · D081

### F-R241-222-STRICT-RETURN

**REJECT** `A(11,6;1,0)` on the original `[[2,2],[2]]` at physical s:0=1 and s:1=6. The signed-degree identity and extremal edge leave two actual branches: duplicate weight 5 or absent weight 3. This rejects the specified R241 starting state only. [Proof](R241_222_STRICT_RETURN.md) · D082

### F-R241-223-STRICT-RETURN

**REJECT** `A(12,6;1,0)` on exact original `[[2,2],[3]]` at physical s:0=1 and s:1=6. Signed-degree and maximum-weight constraints force right center 4 with a right terminal labeled 9. That actual edge duplicates the physical spine's weight 5. The obstruction applies to this state and its proposed use as B for the D080 bridge. [Proof](R241_223_STRICT_RETURN.md) · D083

### F-R241-222-EXCLUDED-OFFSETS

**REJECT** the 28 individual physical alpha offset states marked E in the [D084 menu](R241_222_OFFSET_MENU.md#the-complete-menu) for the exact named `[[2,2],[2]]` original at cut six. The signed degree sum excludes odd exit offsets. The remaining excluded states fail a mandatory incidence or residual-weight condition for every numerical center possibility. D082's (1,0) exclusion retains its historical evidence without replay. The same original has witnessed states (2,0) and (3,4). D084

### F-R241-232-OFFSET-20

**REJECT** A(12,7;2,0) on exact named `[[2,3],[2]]` at prescribed s:0=2 and s:1=7. The two unequal first-center roles have distinct signed-degree coefficients. All 12 ordered choices fail parity, the low inventory, a mandatory repeated weight or missing weight 3. The same original supplies A(12,7;3,4). [Proof](R241_232_TWO_PORT.md) · D085

### F-R241-3B2-PORT44

**REJECT** the simultaneous prescribed (4,4) physical state A(b+10,b+5;4,4) on exact named `[[3,b],[2]]` for every integer b≥2. With actual s:0=4 and s:1 equal to m, the three largest weights occupy the right attachment and the two right terminal edges. Every representation of m−3 lacks its actual required incidence. This closes the prescribed module at these ports. [Proof](R241_3B2_PORT44_SYMBOLIC.md) · D088

### F-R241-42-PORT53

**REJECT** A(10,6;5,3) on exact named `[[4],[2]]`, with entrance s:0 low at label 5 and exit s:1 at label 9. The realized incidences of weights 9, 8 and 7 prohibit every weight-six incidence. The separate signed-degree argument requires 2A=13 after forcing the right center to zero. This is an exclusion of the simultaneous prescribed physical state. D078 supplies this original at (1,1). [Proof](R241_42_PORT53_RETURN.md) · D091

### F-R241-43-PORT53

**REJECT** A(11,6;5,3) on exact named `[[4],[3]]` at the physical s:0=5, s:1=9 pins with s:0 low. The signed-degree equation forces (A,z)=(8,2). An actual right-terminal edge repeats the spine's difference four, and the required labels 0 and 10 lie at nonadjacent terminals. This excludes the selected state at cut six. D078 independently supplies the exact original at (1,1). [Proof](R241_43_PORT53_RETURN.md) · D092

### F-R241-43-2-LOWER-BLOCK

**REJECT** the claim that at least one of nine permitted thresholds supplies the original `[[4,3],[2]]` via one lower-block leaf insertion at `b:0:1` from the D098 `[[4,2],[2]]` ledger or its within-class reflection. Ledger I repeats 10−c and omits 9−c at c=4 through 8. Ledger II repeats 5 and omits 4 at c=5 through 7, then repeats 4 and omits 1 at c=8. This closes exactly the nine placements from the two fixed sources and does not adjudicate either prescribed numerical port pair across other labelings. [Proof](R241_43_2_LOWER_BLOCK.md) · D099

### F-R241-43-2-FIXED-EXIT3

**REJECT** A(14,9;x,3) on exact ordered `[[4,3],[2]]` for every integer entrance x in [0,8]. The signed-degree equation and forced extreme incidences give eight scalar cases, each excluded by an original-edge or terminal-capacity contradiction. The proof is independent of the stopped audit. The official executable audit is **INCOMPLETE** because its assertion incorrectly required the recorded repeated weight to be the sole repeat. Preserve the frozen sources and receipt. [Proof](R241_43_2_FIXED_EXIT3.md) · D100

The [separate D100 audit recovery](../evidence/validation/LCL_R241_43_2_FIXED_EXIT3_AUDIT_RECOVERY_001/README.md) **PASSED** after checking the named repeated weight among all repeats. It corroborates the same fixed-exit exclusion. The original D100 official audit remains **INCOMPLETE**.

### F-R241-42-2-MAXIMUM-HOST

**REJECT** the cut-8 alpha source on exact ordered `[[4,2],[2]]` with physical b:0:1=12, for all spine labels allowed by the orientation with s:0 low. All eleven necessary scalar cases fail their actual incidence differences. This closes the prescribed maximum-host preimage for the conditional translate-and-add-zero path. Other source states and target labelings retain their own scopes. [Proof](R241_42_2_MAXIMUM_HOST.md) · D101

### F-R241-43-2-RIGHT-ZERO-HOST

**REJECT** the cut-9 alpha state on frozen ordered `[[4,3],[2]]` with physical right center `b:1:0=0` for all spine labels allowed by the orientation with `s:0` low. The spine must supply weight M=max(A,B), which contradicts the signed degree sum in both strict orders. The exclusion applies only to this original and host constraint in the prescribed orientation. [Proof](R241_43_2_RIGHT_ZERO_HOST.md) · D102

### F-R241-43-2-ZERO-ENTRANCE

**REJECT** the cut-9 alpha state on frozen ordered `[[4,3],[2]]` with `s:0=0` for all exit labels allowed by the orientation. The seven possible scalar cases fail through absent left-terminal weights or repeated weight 9 on two named attachments. The exclusion applies only to the specified cut, orientation, entrance and original. [Proof](R241_43_2_ZERO_ENTRANCE.md) · D103

### F-R241-43-2-LEFT-TERMINAL-ZERO

**REJECT** cut-nine supply with zero at any left terminal on exact frozen ordered `[[4,3],[2]]` and both ports free. All 19 remaining cases miss a difference. Combined with D102 and D103 and the complement argument, this excludes both alpha orientations on this original. Ordinary gracefulness remains a separate open obligation. [Proof](R241_43_2_LEFT_TERMINAL_ZERO.md) · D104

### F-ORDINARY-53-2-SIGNED-SEED

**REJECT** the prescribed signed seed on ordered `[[5,3],[2]]` with `s:0=0`, `s:1=14`, `b:1:0=1` and the sole negative signed difference −1 on `l:0:0:3 → b:0:0`. All three center rows force repeats of absolute edge differences. The conclusion applies to these joint constraints on this exact original. [Proof](ORDINARY_53_2_SIGNED_SEED.md) · D108

### F-ORDINARY-53-2-FREE-REVERSAL

**REJECT** the location-free magnitude-one interface on frozen ordered `[[5,3],[2]]` at `s:0=0`, `s:1=14` and `b:1:0=1`, oriented from the class of `s:0`. All four scalar rows force repeated absolute differences. The exclusion applies to the sole −1 on an actual left terminal at these pins. Ordinary gracefulness under other constraints remains undecided. [Proof](ORDINARY_53_2_FREE_REVERSAL.md) · D109

### F-ORDINARY-53-2-MAGNITUDE-TWO

**REJECT** a sole −2 at any actual left terminal on frozen ordered `[[5,3],[2]]` with `s:0=0`, `s:1=14` and `b:1:0=1`, oriented from the class of `s:0`. A right-terminal 13 forces a center and terminal to share a label. A reversed first-left terminal 13 forces repeats 9 and 11. A reversed second-left terminal 13 contradicts the signed degree bound `107<111`. Other signed patterns and ordinary gracefulness remain undecided by this proof. [Proof](ORDINARY_53_2_MAGNITUDE_TWO.md) · D110

D111 supplies an ordinary graceful certificate at the same three pins with three negative signed incidences. It lies outside each of the three excluded D108–D110 signed interfaces. [Proof](ORDINARY_53_2_DIRECT_SEED.md) · D111

D112 uses that certificate as the base of ordinary right-terminal growth at the same seed pins. The conditional growth rule has no signed-edge restriction. D104's alpha exclusion and the D108–D110 single-reversal exclusions retain their exact domains. [Proof](ORDINARY_EXTREME_SPINE_GROWTH.md) · D112

D113 extends direct ordinary seed supply to odd first-left quotas. The q=5 specialization still has three negative signed edges and lies outside the historical single-reversal hypotheses. The midpoint-flip control exhausts both residual inventories and fails the original quotas. Thus exact label and difference inventories alone do not imply feasibility of this specific host allocation. [Proof](ORDINARY_Q3_2_ODD_COMPLEMENTARY_SUPPLIER.md) · D113

D114 proves that carrying over D113's second-left label 2 to the pinned even-quota seeds violates the necessary degree-parity identity. The exclusion is for that numerical assignment. D114's reversed host order supplies the same pinned even domain, and the pair-flip control independently shows why exact resources require a separate actual quota check. [Proof](ORDINARY_Q3_2_EVEN_COMPLEMENTARY_SUPPLIER.md) · D114

D115's retained allocation-only pair flip preserves complete residual label and weight multisets and keeps the midpoint at the lower host, yet changes lower/higher quotas from (1,5) to (3,3). It fails the exact named physical quotas. This scope concerns the modified allocation on the retained original. [Evidence](../evidence/validation/LCL_ORDINARY_QA_2_ODD_ODD_COMPLEMENTARY_SUPPLIER_001/result.json) · D115

D116 separates two scoped failures. The retained cross-center swap preserves actual quotas and pins but repeats weights 3 and 7. The pair-only flip preserves both inventories but fails quotas at (6,1). Symbolically, the even–even midpoint-only move also preserves both inventories and fails quotas at (ell−1,h−1), with no extra numerical original tested. [Proof](ORDINARY_QA_2_PARITY_COMPLEMENTARY_SUPPLIER.md) · [Evidence](../evidence/validation/LCL_ORDINARY_QA_2_PARITY_COMPLEMENTARY_SUPPLIER_001/result.json) · D116

D117's within-center swap on D111 disproves that retained ordinary validity and growth compatibility identify the deterministic indexed formula. The D114 cross-center swap preserves the label bijection, quotas and pins yet repeats 3 and 7 and omits 4 and 8. Complementation preserves the spectrum while failing the prescribed pins and growth labels. These are scoped control failures on the retained originals. [Audit](../evidence/validation/LCL_ORDINARY_QAR_ALL_PARITY_SUPPLIER_001/result.json) · D117

D118 disproves that local integral feasibility of two batches implies their global compatibility. The palette overlap probe passes both local allocations at their prescribed quotas, repeats global labels 5 and 10 and weights 3 and 8, and omits labels 6 and 9 and weights 4 and 7. Separately, a Batch B pair move preserves its two palettes and violates its named quotas. The cross-center swap within Batch B preserves the pins and label alphabet while duplicating two original weights. [Audit](../evidence/validation/LCL_ORDINARY_QA2_2_DISJOINT_R226_SUPPLIER_001/result.json) · D118

D119's interleaving boundary invalidates the extra assumption that the odd progression must lie entirely below the Batch A midpoint. The construction works across that midpoint. The allocation-only probes separately show exact resources with wrong local quotas, and exact local allocations with overlapping global resources. [Audit](../evidence/validation/LCL_ORDINARY_QAC_2_EVEN_C_DISJOINT_R226_SUPPLIER_001/result.json) · D119

D120's centered reservation separates arithmetic midpoint existence from local availability. Its midpoint-only move preserves both Batch B inventories but fails its named quotas. Its overlap probe preserves both local quota slices and fails the global inventory partitions. The genuine cross-batch swap also shows that retaining original vertex labels as a multiset and keeping physical pins and quotas do not suffice for the difference bijection. [Audit](../evidence/validation/LCL_ORDINARY_QAC_2_ODD_C_DISJOINT_R226_SUPPLIER_001/result.json) · D120

D121's retained binding probes separate index bijectivity from physical quota and slot compatibility. The within-host swap passes ordinary gracefulness and both physical checks while failing deterministic pointwise agreement. The necessary degree-parity identity also excludes the three prescribed pins when all three left quotas are even. This last filter concerns the pinned problem. [Audit](../evidence/validation/LCL_ORDINARY_QAC_2_TWO_ODD_ONE_EVEN_ROLE_TRANSPORT_001/result.json) · [Proof](ORDINARY_QAC_2_TWO_ODD_ONE_EVEN_ROLE_TRANSPORT.md) · D121

D122 refutes universal completion of the fixed D118 labeled core in the ordered two-even sector. At a=3 and c≥q−2 the residual permutation's parity-class capacity rules out every completion. The scope is the specified core, numerical roles and pins. The controls separately reject midpoint moves at fixed quotas and local allocations with overlapping global inventories. [Proof](ORDINARY_QAC_2_TWO_EVEN_FIXED_CORE_CLASSIFICATION.md) · [Audit](../evidence/validation/LCL_ORDINARY_QAC_2_TWO_EVEN_FIXED_CORE_CLASSIFICATION_001/result.json) · D122

D123's reflection-pair move preserves both local inventories while violating the X/M quotas. Its overlap fixture preserves both local integral allocations and violates the global resource partitions. The modified core supplies the symmetric even family where D122's prescribed core cannot complete, establishing that the D122 obstruction depends on the fixed labeled core. [Audit](../evidence/validation/LCL_ORDINARY_U3U_2_MODIFIED_SHARED_MIDDLE_CORE_001/result.json) · [Proof](ORDINARY_U3U_2_MODIFIED_SHARED_MIDDLE_CORE.md) · D123

D124's allocation-only chain control rejects the inference that an individually eligible host/label row may be selected independently. The move preserves all labels, repeats weight 15 and misses 17, and violates both named batch quotas. Its separate palette control retains both local allocations while duplicating a global label and difference. [Audit](../evidence/validation/LCL_ORDINARY_Q3C_2_UNEQUAL_MODIFIED_SHARED_MIDDLE_CORE_001/result.json) · D124

D125 extends the all-even excess-degree obstruction to every r≥2 at the three prescribed physical pins. It also excludes using the final edge count m in the fixed right-index-0 formula at r≥3, since that repeats m−1 at the last new right terminal. The retained adverse triple (6,3,4) is outside established coverage, with D122’s obstruction confined to its original fixed labeled core. [Proof](ORDINARY_QACR_CONSOLIDATED_SEED_D112_GROWTH.md) · [Audit](../evidence/validation/LCL_ORDINARY_QACR_CONSOLIDATED_SEED_D112_GROWTH_001/result.json) · D125

D126 rejects the assumption that the upper complementary interval must meet both parities for this exact modified-core completion. The singleton {13} gives one nonempty forced component. The eligible alternative M row for label 3 repeats weight 11 and loses 13 when used in isolation. The locally feasible overlap probe also duplicates global label 5 and weight 3. D122's old fixed-core obstruction remains in force. [Proof](ORDINARY_634_2_MODIFIED_SHARED_MIDDLE_CORE.md) · [Audit](../evidence/validation/LCL_ORDINARY_634_2_MODIFIED_SHARED_MIDDLE_CORE_001/result.json) · D126

D127's retained controls reject three distinct transport errors. A repeated physical index fails before quota binding, a bijective map can still omit and request incompatible named slots, and a reversible index map can still point in the wrong direction. The inverse of (1,2,0) round-trips with its own inverse but gives the wrong forward image at every index. [Audit](../evidence/validation/LCL_ORDINARY_QAC_2_TWO_EVEN_OUTER_ODD_ROLE_TRANSPORT_001/result.json) · D127

D128 shows that putting every intact A reflection pair at X is unnecessary for the modified core. At the new boundary, reversing its whole M pair preserves both local inventories and fails the exact quotas. The overlap probe separately passes both local allocations but repeats global label 13 and weight 11. The retained graphs and historical scopes remain intact. [Proof](ORDINARY_4A4_2_MODIFIED_SHARED_MIDDLE_CORE.md) · [Audit](../evidence/validation/LCL_ORDINARY_4A4_2_MODIFIED_SHARED_MIDDLE_CORE_001/result.json) · D128

D129's two allocation controls separate local weights from exact quotas and local feasibility from global compatibility. Flipping {8,14} preserves both A inventories and changes the X/M quotas from (5,3) to (3,5). Replacing label 8 and weight 6 with label 7 and weight 5 reconstructs a feasible A with pair {7,15}, and both batches individually pass. Their combined inventories repeat label 7 and weight 5 and miss label 8 and weight 6. D122's different fixed-core obstruction retains its original scope. [Audit](../evidence/validation/LCL_ORDINARY_QAC_2_UNIFIED_MODIFIED_SHARED_MIDDLE_CORE_001/result.json) · D129

D130 excludes every completion of the specified D123 labeled core on exact `[[2,a,c],[2]]` with odd a≥c+1 and even c≥4. The necessary X label t+a−1 exceeds the largest residual label. The obstruction covers all residual reservations and is scoped to the fixed labels and roles. D122's obstruction for its different labeled core retains its own scope. D130's pair move also preserves the local spectra while failing the named quotas, and its overlap mutation retains local feasibility while repeating label 12 and difference 10 globally. [Proof](ORDINARY_2AC_2_MODIFIED_CORE_CLASSIFICATION.md) · [Audit](../evidence/validation/LCL_ORDINARY_2AC_2_MODIFIED_CORE_CLASSIFICATION_001/result.json) · D130

D131's fixed reflection and zero-centered suffix require the connector frontier label n+2+δ. At δ>r that value exceeds the new maximum, so the prescribed transition cannot proceed. The obstruction is to this placement. The physical frontier control separately rejects s:0 despite a scalar deficit that agrees at that vertex, and the numerical control rejects an incorrect deficit at the correct frontier. [Proof](ORDINARY_SPINE_DEFICIT_TRANSITION.md) · [Audit](../evidence/validation/LCL_ORDINARY_SPINE_DEFICIT_TRANSITION_001/result.json) · D131

D132 rejects an appended two-center section from a supplied deficit-zero state at n≥q+a+2 under every single affine isometry of that supplied old labeling. The two unused label intervals force the canonical placement up to complement, and neither 0 nor n equals a positive quota. The restriction is to the supplied labels and affine embedding class. D132 also separates local reflection-first admission from existence of a mode plan for a whole mixed list. A symbolic translation-only control establishes that the mode must be carried in the plan. [Proof](ORDINARY_SPINE_TWO_CENTER_AFFINE_TRANSITION.md) · [Audit](../evidence/validation/LCL_ORDINARY_SPINE_TWO_CENTER_AFFINE_TRANSITION_001/result.json) · D132

D133 excludes every single-affine offset and slope for one appended section with h≥3 independently specified positive quotas at n≥h+Q, including equality. The required terminal coordinates can be covered only by the two extreme center labels, contrary to intermediate positive quotas. The same failure holds for any old relabeling with the same two inventory properties. This is a scoped embedding obstruction. D131 and D132 keep their positive transition scopes. [Proof](ORDINARY_SPINE_ARBITRARY_CENTER_AFFINE_OBSTRUCTION.md) · [Audit](../evidence/validation/LCL_ORDINARY_SPINE_ARBITRARY_CENTER_AFFINE_OBSTRUCTION_001/result.json) · D133

D134 isolates two distinct scoped failures. A shifted crossing weight can collide with an old noncrossing weight even when translated labels remain injective. A terminal transposition across the return split can preserve the full terminal spectrum while violating the needed crossing subinventory. At the declared maximum cut on D130, the crossing spectrum fixes oriented c=1 and d=19, which would require h=35 on a 20-edge prefix. The D133 obstruction retains its scope. [Proof](ORDINARY_SPINE_PIECEWISE_CUT_SPECTRUM_TRANSITION.md) · [Audit](../evidence/validation/LCL_ORDINARY_SPINE_PIECEWISE_CUT_SPECTRUM_TRANSITION_001/result.json) · D134

D135 excludes a nonzero quota moment for D134's fixed center labels and exact terminal spectrum. Even with the global spectrum and quotas satisfied, a cycle that crosses the return split changes the crossing subinventory and defeats the required return state. Failure of the chosen width packing leaves alternative layouts and other embeddings open. [Proof](ORDINARY_SPINE_GENERAL_DISPLACEMENT_CYCLE_ALLOCATION.md) · [Audit](../evidence/validation/LCL_ORDINARY_SPINE_GENERAL_DISPLACEMENT_CYCLE_ALLOCATION_001/result.json) · D135

D136 disproves two unsafe inferences within the packet placement. Virtual mass assigned to a pair of types need not support one complete packet, so rounding z=ab−1 upward overdraws the reserved mass. A valid rotation permutation straddling the return split preserves global resources and quotas while failing the required crossing band. In the strict improvement family, rearranging D135's selected separate spans cannot repair total width overflow. Other allocations remain open on a D136 rejection. [Proof](ORDINARY_SPINE_INTERLEAVED_ROTATION_PACKET_ALLOCATION.md) · [Audit](../evidence/validation/LCL_ORDINARY_SPINE_INTERLEAVED_ROTATION_PACKET_ALLOCATION_001/result.json) · D136

D137 excludes same-polarity return within the stated two-translation class because the original connector would have weight A≤n/2. Positive A duplicates an old noncrossing weight, and A=0 gives zero and repeats the frontier label. Forcing h=2p'+1 produces excess crossing incidences at p'>p and a deficit at p'<p even with arbitrary fresh placement in the class. The scope retains both cut states, extreme frontiers, the size regime and preserved cut membership. [Proof](ORDINARY_SPINE_MIXED_MULTIPLICITY_CUT_STATE_BRIDGE.md) · [Audit](../evidence/validation/LCL_ORDINARY_SPINE_MIXED_MULTIPLICITY_CUT_STATE_BRIDGE_001/result.json) · D137

D138 exhausts alternate exterior and gap placements within the exact D137 class. A terminal at m−1 repeats the connector or a distinct attachment when the upper exterior has more than one label. The exact two-interval coordinate count is strictly below any positive gap-center demand, even at e=0. On the dominant-increment family every numerical role assignment fails the necessary moment, while the distinct symbolic positive role exchange shows why a fixed-index moment test cannot give this obstruction. [Proof](ORDINARY_SPINE_CANONICAL_PLACEMENT_RIGIDITY.md) · [Audit](../evidence/validation/LCL_ORDINARY_SPINE_CANONICAL_PLACEMENT_RIGIDITY_001/result.json) · D138

D139 identifies the limit of its stronger state at b=1. The unique new boundary label lies at a terminal of center zero and its weight is d'+1. The ordinary D134 state survives. A D134 spectrum by itself does not certify the requested leaf incidence, and the claimed exceptional shift requires degree one for the named old boundary vertex. D138 still excludes its own two-translation class on D139's three distinct quotas. [Proof](ORDINARY_SPINE_TWO_CUT_BOUNDARY_LEAF_BRIDGE.md) · [Audit](../evidence/validation/LCL_ORDINARY_SPINE_TWO_CUT_BOUNDARY_LEAF_BRIDGE_001/result.json) · D139

D140 excludes a center-1 boundary return if Q−t=K because J omits the required fixed image. This is unavoidable for z=b=1 in the exact placement, while D139 still gives its ordinary final step. Outside the exact quota criterion no unit-step allocation in the declared placement can supply the stronger return. Alternative placements and other ordinary labelings remain open. [Proof](ORDINARY_SPINE_TWO_CUT_EXACT_QUOTA_CLASSIFICATION.md) · [Audit](../evidence/validation/LCL_ORDINARY_SPINE_TWO_CUT_EXACT_QUOTA_CLASSIFICATION_001/result.json) · D140

D141 excludes larger canonical exceptional blocks for p'=1 on every D140 repeatable output and on the named D139 preparation. The top two low labels already force two actual crossings in R. On the independently supplied D134 p=1 non-leaf family, a>gamma gives an actual too-small P edge, while a≤gamma leaves P empty and forces a first-gap collision below d. This excludes canonical three-center positive-gap completion for every permitted additional cut on those inputs. Other two-cut placements and other ordinary labeling architectures remain open. [Proof](ORDINARY_SPINE_BOUNDARY_BLOCK_SPECTRAL_OBSTRUCTION.md) · [Audit](../evidence/validation/LCL_ORDINARY_SPINE_BOUNDARY_BLOCK_SPECTRAL_OBSTRUCTION_001/result.json) · D141

D142 rules out equal frontier polarity on the independently supplied D141 non-leaf family throughout the declared embedding class. Under B≤a it excludes B>1 by exterior connectivity and repeated weights, and recovers D141 at h=A=3, B=1. In the smaller-cut regime, the required weight r+s also rules out placements with no gap endpoint in its exact window when r>A+c−1. These exclusions leave other variable-exterior placements unresolved. [Proof](ORDINARY_SPINE_VARIABLE_EXTERIOR_BRIDGE.md) · [Audit](../evidence/validation/LCL_ORDINARY_SPINE_VARIABLE_EXTERIOR_BRIDGE_001/result.json) · D142

## D143 scoped two-section exclusions

In the supplied D134 p=1, n≥H=2K two-section class with an extreme return and preserved old cut membership, opposite polarity is impossible. Exact high-weight coverage forces the actual first connector vu to reach the upper exterior and forces the exterior induced forest to be connected. Its actual edge uw crosses the exterior intervals, placing w in the lower exterior. Positive-quota gap centers are impossible, since their terminals would be in the gap on the same cut side and have weights below d. The width A=1 is also excluded because the smallest gap label has no eligible actual host weight. The Director accepted these symbolic exclusions within the declared class. Other embedding classes and ordinary gracefulness remain open. [Proof](ORDINARY_SPINE_TWO_SECTION_CUT_STATE.md) · D143

## D144 physical gap allocation obstructions

In the declared D143 embedding, a gap with B=1 cannot assign its first upper source k. At A=2 the first two gap coordinates must both go to the physical host carrying zero. On the independently supplied D143 five-vertex exterior a symbolic quota family has only one such leaf while satisfying the aggregate equations and the global parity test. Thus those tests do not ensure physical feasibility. A rejection by D144's sufficient packet recipe alone leaves other allocations open. [Proof](ORDINARY_SPINE_TWO_SECTION_GAP_ALLOCATION.md) · D144

## D145 fixed-exterior quota packet rejection

Failure of both D144 boundary recipes can occur for a feasible physical quota vector on the same fixed exterior. The symbolic family (3,0,1+2r,2,1) at k=r+4 violates the required packet width under rule 2 and demands a negative M_2 under rule 1. Its explicit boundary reflection pair gives a valid matching together with the remaining named assignments. The scoped D144 forced-endpoint adverse family still fails all exact allocations. The sufficient packet theorem remains accepted. [Proof](ORDINARY_SPINE_TWO_SECTION_EXACT_GAP_CRITERION.md) · D145

## D147 independent exterior supply obstructions

Within D143, a first section with no direct leaves and a second section with one positive center and no direct leaves cannot supply the first upper gap source. Its only upper host with gap leaves has maximal upper index B. With one first center and no first direct leaves and one second center plus at most three second direct leaves, the terminal-free arm also fails. It needs either a forbidden first-upper assignment or three gap direct leaves at w when at most two are available. The named profiles (3) and (2g+4,0,0,0) refute terminal-free sufficiency in this embedding because their terminal-enabled assignments are proved. Other graceful embeddings remain outside this conclusion. [Proof](ORDINARY_SPINE_EXTERIOR_SUPPLY_REASSESSMENT.md) · D147

## D148 matched exterior terminal-free obstruction

Within D143, a terminal-free exterior cannot complete the original profiles with one first center and no first direct leaves and two second centers with at most two second direct leaves. Actual host identities and the first three forced gap sources exceed the direct quota of w. This excludes Arm T throughout the specified subfamily. The symbolic obstruction does not decide Arm E. The finite Arm E outcomes are recorded below and the scope stays within D143. [Proof](../research/matched_exterior_001/CONTRACT.md)

## D148 official matched exterior execution exclusions

All 68 priority two-center originals with one first center and no direct leaves at u and at most two direct leaves at w failed Arm E by independent exhaustion within the frozen corpus and D143 interface. Their T exclusion follows from the separate Director-accepted symbolic obstruction. This finite outcome excludes a contrast on that tested subfamily only. Five matched contrasts occur elsewhere in the same two-center corpus. The unfinished and unentered arms have no inferred outcome. [Official evidence](../evidence/runs/d148-matched-exterior-001/README.md)

## D149 terminal-free parity obstruction

For a D143 original with one odd-quota positive center and no first-section direct leaves, and only even quotas at the second-section positive centers, no terminal-free exterior works. Its actual reduced sides force A=2, with the first center at low label 1. Its odd terminal count gives an odd contribution under translation −1. Every upper center contributes an even term in the D144 summed displacement identity, and spine-host direct leaves add zero. The contradiction holds regardless of how many second-section direct leaves are exterior. For (3) and (2p,2q,0,0,0,0), the explicit terminal-enabled supplier proves D143 feasibility on the same named target. [Proof](ORDINARY_SPINE_TWO_CENTER_EVEN_QUOTA_SUPPLIER.md#2-terminal-free-obstruction)

## D150 exact terminal-free exclusion on the (1,1) half-quota pair

For the ordered original (4), (2,2,0,0,0) and the admissible D143 input and embedding, all three direct leaves of w must go in the gap in a terminal-free placement. At the forced A=2, B=3 exterior, i=3 and the first three upper gap sources must use the actual center at upper index b=2. Both center quotas equal two, so the placement is impossible. The terminal-enabled proof supplies the same named original. The independently derived terminal-free construction supplies every larger half-quota pair in the stated family. Ordinary gracefulness outside D143 remains outside this result. [Proof](ORDINARY_SPINE_TWO_TO_ONE_TERMINAL_SUPPLIER.md#4-terminal-free-d143-classification)

## D151 one-direct-leaf D143 exterior obstruction

With exactly one positive center and no direct leaves at u, any completion in the declared D143 interface needs two distinct direct-gap leaves at w. Reduced difference two pins a=A−1, and differences 3 through A force the low-index upper vertices to be actual terminals of a. For gap sources 0 and A−1 the two translates at w and a imply that a cannot serve either source in a valid allocation. Hence at most one direct leaf at w excludes both terminal-free and terminal-enabled placements, irrespective of second-center count and terminal quotas. This excludes the scheduled one-direct-leaf stratum and leaves the two-direct-leaf boundary and alternative embeddings open. [Proof](ORDINARY_SPINE_ONE_DIRECT_LEAF_EXTERIOR_OBSTRUCTION.md)

## D152 scoped terminal-enabled exclusions

Within the D152 profiles, size regime and D143 contract, r=1 is impossible with any second quotas. For r≥2 and max(p,q)≤2, only the parameter triple (4,2,2) admits a terminal-enabled completion. Width A=3 and Δ=2 is ruled out by the parity of the total Q quota and the difference of its two source-side counts. At A=5 only the balanced small-quota setting can reach the gap constraints. The checked A=5, Δ=2 boundary gives the single exception. D149's terminal-free exclusion and other embedding scopes are unchanged. [Proof](ORDINARY_SPINE_TWO_DIRECT_LEAF_BOUNDARY.md)

## D153 two-first-center odd-class obstruction

For ordered (2r+1,2t), (2p,2q,0) with independently prescribed exact r,t,p,q≥1, both original fresh graph classes have odd cardinality. The total extension size is even, and the exact D143 interface still requires each class to be even. Thus every terminal-enabled or terminal-free D143 completion is excluded in the stated size and prefix regime. D151 also gives a distinct symbolic control where both parities and the aggregate crossing counts pass, while the actual gap assignment fails. The claim stays within D143 and preserves all previous obstruction and supplier scopes. [Proof](ORDINARY_SPINE_TWO_SECTION_TOPOLOGICAL_PARITY.md)

## D154 finite universal feasibility and matched separation

**INDEPENDENTLY AUDITED / PENDING DIRECTOR REVIEW.** The frozen universal E hypothesis is falsified by targets 0001–0004, with (r,t,p)=(1,1,1) and q=1 through 4. Both traversals completed each negative under the frozen D143 assumptions on the retained prefix. The finite existential E-only hypothesis is also falsified by the full matched table of 252 YES/YES and four NO/NO outcomes. These exact finite exclusions leave other parameter values, independently supplied prefixes outside the experiment, other embeddings and ordinary gracefulness open. [Official evidence](../evidence/runs/d154-parity-two-first-center-001/README.md)

## D155 exact exceptional two-first-center obstruction

**PROVED / PENDING DIRECTOR REVIEW.** For (2,2), (2,2q+1,0), every permitted D143 exterior and gap assignment fails for exact q≥1 on the supplied D134 p=1 interface with n≥2(q+7). The two terminal-free widths force a three-source collision. The reduced classifications for exteriors with terminals fail separate gap range, collision or displacement requirements. The four accepted D154 negatives retain their finite computational basis. Other embeddings and ordinary gracefulness remain open. [D155 proof](ORDINARY_SPINE_TWO_FIRST_CENTER_PARAMETERIZED_CLASSIFICATION.md)

## D156 (1,1) first-profile obstruction in D143

**PROVED / PENDING DIRECTOR REVIEW.** With ordered profiles (1,1), (2p,2q+1,0) and exact p,q≥1, the supplied D134 p=1 state and n≥2(p+q+5), no D143 exterior and gap allocation completes either arm. D153 and D147 force terminal-free A=B=3. The mandatory lower sources fix the lower images and displacement parity fixes the upper roles. Every use of the even upper center increases the image sum over the required reflection, contradicting its positive quota. Ordinary gracefulness under other placements remains outside the claim. [D156 proof](ORDINARY_SPINE_ODD_FIRST_CENTER_PARAMETERIZED_CLASSIFICATION.md#4-complete-obstruction-at-rt0)

## D157 fixed-phase restriction under a connected crossing exterior

**PROVED / PENDING DIRECTOR REVIEW.** Fix ε∈{0,−1}. With the declared membership-preserving placement, connected crossing exterior containing all positive centers, and leaf-only gap, an S_ε to S_ε transition forces x+y=s−K and both fresh graph classes even. A fixed one-extra-weight state therefore still excludes the odd classes on the selected family within these premises. The alternating construction changes the crossing count at each step and leaves other relaxed placements outside this restriction. [Proof](ORDINARY_SPINE_ALTERNATING_EXCEPTIONAL_SPECTRUM.md)

## D158 scoped first-upper-source obstruction

**PROVED / PENDING DIRECTOR REVIEW.** In the declared connected crossing exterior and leaf gap for S₋₁→S₋₁, the first upper coordinate k cannot use a lower host and requires an eligible upper index b≤B−2. At B=3 this permits only the actual u pinned at b=1. Thus the D155 A=B=3 exterior fails to return S₋₁ on the stated profiles, where u has no direct gap leaf. The wider supplied A=3,B=4 construction has its own positive domain. Other relaxed placements remain outside the obstruction. [D158 proof](ORDINARY_SPINE_EXCEPTIONAL_PHASE_PRESERVING_BRIDGE.md#2-first-physically-upper-source)

## D159 fixed exceptional exterior with unit first half-quotas

**SCOPED OBSTRUCTION / PENDING DIRECTOR REVIEW.** On the retained D158 A=3,B=4 exterior for (2r,2t), (2p,2q+1,0), the first four lower gap sources require the host b. If r=t=1, the physical quota at b is two, which excludes all allocations on that exterior. Both polarities are covered by conjugation. Other exceptional-phase placements remain outside this obstruction. The open right completion supplies T=2,q=1. [D159 proof](ORDINARY_SPINE_EXCEPTIONAL_BOUNDARY_STATE_ALLOCATION.md) · [Evidence](../evidence/validation/LCL_ORDINARY_SPINE_EXCEPTIONAL_BOUNDARY_STATE_ALLOCATION_001/README.md)

## D160 terminal-free exterior beyond the four-leaf first host

**SCOPED OBSTRUCTION / PENDING DIRECTOR REVIEW.** On the declared fixed S₋₁ connected crossing exterior with all three first centers, two second centers, no first direct leaf and one second direct leaf, all first quotas at most three exclude every terminal-free exterior. Putting the direct leaf in the gap leaves B=3 without a physically eligible host for the first upper gap source. Putting it exterior gives A=B=4 and forces sources 0 through 3 at the first center with reduced label three, irrespective of role order. The separate width-independent low-destination induction forces four gap leaves at an actual first center for every terminal-enabled exterior in this arrangement as well. This excludes both classes on the parity-compatible (2,2,2),(2,2,0) control. The fixed paired-terminal exterior forces five Z leaves. Other placement classes remain outside the obstruction. [D160 proof](ORDINARY_SPINE_EXCEPTIONAL_FIVE_HOST_EXTERIOR_SUPPLY.md) · [Evidence](../evidence/validation/LCL_ORDINARY_SPINE_EXCEPTIONAL_FIVE_HOST_EXTERIOR_SUPPLY_001/README.md)

## D161 scoped gap-compatibility exclusions

The fixed S₋₁ placement on the unique-quota-four topology cannot complete at T₂=2, and cannot complete with exterior terminals at T₂=4. These follow from physical crossing counts and reduced terminal balance even though both raw exterior classes exist. The fixed D160 paired-terminal exterior needs at least five gap terminals at its neutral host and is incompatible throughout the frozen corpus. The sufficient D160 terminal-free words also fall outside this corpus. General terminal-free feasibility remains an exact decision question where the frozen symbolic gates leave it open. These are placement-specific qualifications, not numerical study outcomes or unrestricted nongracefulness. [D161 contract](exceptional_quota_four_001/CONTRACT.md) · [Evidence](../evidence/validation/LCL_ORDINARY_SPINE_EXCEPTIONAL_FIVE_HOST_QUOTA_FOUR_MATCHED_001_PREP/README.md)

## D161 restricted terminal-free failures despite terminal-enabled supply

For the 33 frozen E+ YES / T NO originals, terminal-free feasibility fails in the declared connected crossing exterior and leaf-only gap with exact S₋₁ return. The numerical T negatives are backed by the separate exhaustive audit and each had qualified exterior representatives. Their verified E+ companions certify feasibility with actual exterior terminals under the same placement and supplied prefix. There were 18 originals negative in both arms. Every original has raw exterior shapes in both arms under the raw scope. These are finite compatibility dispositions with no unrestricted nongracefulness conclusion. [D161 closeout](../evidence/runs/d161-exceptional-quota-four-001/README.md) · [Raw and derived identities](../evidence/runs/d161-exceptional-quota-four-001/MANIFEST.json)

## D162 exact terminal-free obstruction in the small-odd selected family

**PROVED / PENDING DIRECTOR REVIEW.** With first quotas 4,2r+1,2t+1 and second quotas 2,4 plus the real direct leaf under the D157 fixed S₋₁ placement, terminal-free placement of that leaf in the gap is excluded at B=3. With it exterior, permutation-moment parity places quota four at the unit translation and forces an odd neutral quota of at least five. Thus when both odd quotas are at most three all terminal-free exteriors fail. The E+ supplier settles feasibility with exterior terminals. Excluding terminal-free arrangements even when an odd quota is at least five would be false, by the three constructive T cases. These are exact placement-specific statements. [D162 proof](ORDINARY_SPINE_EXCEPTIONAL_ODD_FIRST_QUOTA_CLASSIFICATION.md) · [Evidence](../evidence/validation/LCL_ORDINARY_SPINE_EXCEPTIONAL_ODD_FIRST_QUOTA_CLASSIFICATION_001/README.md)

## D163 fixed exterior quota obstruction and transported four/four negatives

**PROVED / PENDING DIRECTOR REVIEW.** On the fixed A=5,B=4 E+ exterior when r=t=0 and p≥2, forced early and late Q uses exhaust its capacity. The required p−1 lower-source crossings would all need P with only p−2 eligible lower positions. This excludes that fixed exterior. The three D161 both-arm negatives at p=2,r=t=0 are accepted finite exhaustion and transfer across the admitted named copies, prefixes and polarities by exact normalization. This is evidence plus symbolic transport for p=2. It does not establish an all-exterior E+ obstruction for p≥3 or unrestricted nongracefulness. The all-terminal-free parity necessity continues to exclude max(r,t)<2 at every p. [D163 proof](ORDINARY_SPINE_EXCEPTIONAL_EVEN_SECOND_QUOTA_EXTENSION.md) · [Evidence](../evidence/validation/LCL_ORDINARY_SPINE_EXCEPTIONAL_EVEN_SECOND_QUOTA_EXTENSION_001/README.md)

## D164 — Raw exterior supply and compatible gap supply

The raw width-(6,4) paired-terminal example exists at K≥10 but its upper-index-two vertex is an actual terminal. It cannot take the forced fifth image in the frozen first-quota-at-most-four domain. This failure is specific to that exterior. Raw T at B=3 is likewise incompatible by the first physically upper source restriction in the declared arrangement. All-first-quotas-at-most-three profiles and T₂=3 are excluded from compatible completion. T₂=5 excludes compatible E+ through the width bound and terminal balance. Raw E+ absence is separately classified at K<10. Neither symbolic qualification nor rejection of a supplied exterior decides the unresolved matched hypothesis. [Proof](exceptional_four_first_001/CONTRACT.md)

## D164 — Official cap and bounded E+ exhaustion

The 1,000,000 per-candidate retained-state ceiling prevented the first official pass from completing the frozen diagnostic. At T of target-0429 (1,3,4,4),(5,6,0) the worker emitted `LIMIT: retained per-candidate state ceiling`. No disposition exists for either arm of that original. Zero separations in the completed prefix does not settle the finite separation hypothesis.

Eight completed E+ arms exhaust incompatible gaps across 66 qualified representatives apiece. Both independent traversals agree by physical stratum. Those frozen original-specific negatives have T positives and concern the declared exceptional arrangement. No negative was newly counted from raw-present exteriors merely rejected by the necessary gap gate. [Reconciled categories](../evidence/runs/d164-exceptional-four-first-001/RECONCILIATION.json)

## D165 — Fixed-exterior obstructions and their scopes

The fixed width-(6,4) exterior cannot use the quota-two first center at reduced label 3. The permutation moment has odd parity. With p=1 and k=6, identity at Q forces paired equal lower-host shifts because the two L reservations have opposite parity. The available multiset (1,3,3,5) cannot split into such pairs. For k≥7 the same-parity pair of L reservations yields an explicit completion. Endpoint bounds exclude q<3 for even p and q<4 for odd p on this exterior.

Failure of that fixed exterior alone supplies no full E+ negative. Across all declared exteriors the R<7 obstruction instead follows by positive terminal balance and the fresh graph counts. At {1,6} the full-class negative uses accepted finite exhaustion via exact prefix and named-role transport. The D164 interruption supplies no further negative. [Proof](ORDINARY_SPINE_EXCEPTIONAL_FOUR_FIRST_CENTER_PARITY_CHAIN.md)

## D166 — Endpoint capacity and parity-path barriers

On the stated fixed width-(6,4) exterior, mandatory H₄ and H_(k+5) sources require Q. At q=2 they exhaust Q and the next upper boundary source consumes the unique direct leaf at w. H_(k+3) then has no destination. This excludes q<3 for every compatible first-role selection on the fixed exterior. It yields no such ordered obstruction for alternative E+ exteriors.

Moments and sorted endpoints alone do not guarantee residual compatibility. A common source/destination hole forces both adjacent shift indicators to zero and bars a repair from crossing it. The four constructive patterns prove exact residual feasibility with all common holes retained as absent cells. [Proof](ORDINARY_SPINE_EXCEPTIONAL_FOUR_FIRST_CENTER_EIGHT_DEFECT.md)

## D167 — Residual path barriers and scoped capacity constraints

Aggregate moments, parity counts and favorable endpoint ordering after common-hole cancellation do not suffice. In the abstract even path [4,14], source holes {4,8} and destination holes {8,10} prescribe a shift at missing source 8. The exact zero boundary at that common hole obstructs the repair. This is an abstract path control.

A universal q≥3 bound is not used for residual-neutral cases. The proved right-end obstruction gives q≥2 for every admitted inventory, and q=2 forces α_Z≥6 by two more neutral assignments at the left end. This retains the exhausted-neutral D166 obstruction. Failure of the type criterion excludes only this geometry on the stated original and arrangement. [Proof](ORDINARY_SPINE_EXCEPTIONAL_RESERVATION_SEMILINEAR.md)

## D168 — Unequal row intervals and exact capacity barriers

Equal source and destination baseline intervals cannot be assumed in either folded direction. In the general geometry both directional prefix-count identities need `−ℓ` because the upper rows begin at `ℓ` and the lower rows begin at zero. Dropping this term gives an incorrect flow count even when the two counts still agree. Index moments alone omit per-residue endpoints and capacity barriers. The saved abstract common-hole obstruction transports by changing the step size to `ρ`, with no new original infeasibility claim. Auxiliary bases must retain legal zero upper counts and apply the original topology and full positivity at the requested pair. The available periods are determined by each marked type, and the saved separation-one T reservation at target-0428 has none. [Proof](ORDINARY_SPINE_EXCEPTIONAL_TWO_UPPER_HOST_RESIDUE_COMPRESSION.md)

## D169 — A fixed role obstruction cannot exclude the role menu

D163's fixed-exterior obstruction for r=t=0,p≥2 exhausts Q when it has four gap leaves. At p≥3 the successful D169 role exchange gives Q 2p leaves and assigns three P gap leaves using fixed residue repairs. The complete named original is unchanged. At p=2 the particular new construction would require the absent H_6 crossing image. The full E+ exclusion there continues to use the accepted D161 exhaustion and D163 transport. [Proof and control scopes](ORDINARY_SPINE_EXCEPTIONAL_SECOND_ROLE_EXCHANGE.md)

## D170 — No template miss among completed D164 E+ positives

The proposed matched template-miss condition is excluded on the selected 108 completed E+ positive originals. Each actual saved compatible labeling uses the specified width-(6,4) role menu. Retained-record reconciliation resolves the selected finite question before any new numerical run. The original D164 separation hypothesis remains UNDECIDED under its historical execution cap. Cases outside the selected positive records and alternate exterior geometries are outside this coverage conclusion. [D170 proof](ORDINARY_SPINE_EXCEPTIONAL_ROLE_MENU_COVERAGE.md)

## D171 — Ordered Q bottleneck and limits of P-growth transport

A fixed ordered assignment with q≤2 cannot supply either additional first inventory on the width-(6,4) menu. The right end requires two Q leaves. At exactly two, the minimum P image forces six neutral leaves, exceeding the available first maximum four. The full E+ exclusion for odd R<7 uses the terminal-balance count. A one-column P-growth step can exchange the parity pairing, so it does not assert persistence of all old residual arrows. D167's protected two-column interval insertion yields the (4,0) rate when its long-gap premise holds. No historical D164 arm disposition is changed. [D171 proof](ORDINARY_SPINE_EXCEPTIONAL_P_GROWTH.md)

## D172 — Symbolic menu exclusion for all-even first inventories

For the specified width-(6,4) exchange menu the gap translation moment forces the sum of the full quotas at numerical roles b and c₁ to be odd. The upper reflections contribute an even total modulo two since exactly R−1 gap leaves use upper parents. This excludes the complete M menu on the 180 frozen all-even originals for every physical role assignment. The obstruction concerns M. The alternative E+ feasibility and the finite separation hypothesis remain undecided. [Menu moment](exceptional_alternate_exterior_001/CONTRACT.md#3-menu-moment)

## D172 official execution — Scoped role-menu coverage counterexample

The complete M role menu fails to cover every A-admitting original in the selected finite domain. Target-0780 has independently verified A YES and full symbolic M NO on the identical original and prefix. Its wider exterior and direct-leaf placement preserve the exact D157 return. D170's complete coverage on its 108 different retained positives still holds. Target-0777 is A NO within the declared complementary arm and frozen admission. [Official evidence](../evidence/runs/d172-exceptional-alternate-exterior-001/README.md)

## D173 — Pure-P internal growth is structurally excluded

For the stated width-(6,5) geometry and lower inventory, three active residues would force the two lower endpoint sets to have one index of each residue. The two different far-row endpoints agree modulo three, forcing the upper reservation endpoint distributions to match as well. This would make total displacement divisible by three, contrary to 13. Thus no reservation type carries a (6,0) generator, and fixed q cannot support unbounded p through this geometry. The (0,6) and (4,2) realizations and the exact domain beyond the ray remain open. The saved target-0777 full A negative retains its separate independent-exhaustion basis. [Symbolic proof](ORDINARY_SPINE_EXCEPTIONAL_ALTERNATE_EXTERIOR_RESIDUE_GROWTH.md)

## D174 — Candidate parity rejection has no arm-level implication

The new five-first-center moment forces the weighted sum of full quotas at first labels and second upper indices to equal A+B modulo two. On the 186 all-even originals this excludes the one-exchange H0 width total eleven. The corresponding H1 total twelve passes the parity gate. The two raw suppliers exist independently of this gate, and all alternative selections and widths remain subject to exact qualification and gap feasibility. The restriction does not exclude a complete arm or decide the finite separation hypothesis. [Qualification](exceptional_five_first_direct_001/CONTRACT.md#3-general-candidate-parity-moment)

## D174 official execution — Scoped direct-leaf-in-gap coverage counterexample

The terminal-enabled direct-leaf-in-gap class fails to cover all originals admitting a terminal-enabled direct-leaf-exterior return in the frozen population. On D174 target-0991, both traversals found zero qualified H0 exteriors across the admitted domain, even though a raw H0 exterior exists. Independently reconstructed H1 YES on the identical original and prefix witnesses the failure of coverage. The H0 negative uses the exhaustive audit of qualified exteriors across the allowed selections, beyond the parity gate's candidate-level scope. The remaining 3,518 originals were unentered. [Execution evidence](../evidence/runs/d174-exceptional-five-first-direct-001/README.md)

## D175 — Complete H0 exclusion in the selected odd-center domain

With odd r≥3 and second total r+3, the graph count and terminal balance force A=r+2 and one selected second terminal. Image four reserves upper index two for a second center. In H0 the restoration of the displaced reduced difference forces the selected lower terminal to label one and the sole selected first terminal to a parent at label three. Thus B=4 and the residual first contribution is odd while direct and upper host terms are even. H0 is raw-exterior positive even at r=3. This scoped exclusion applies symbolically to the 93 D174 all-even R=8 originals. Their saved historical dispositions remain distinct, with 92 unentered within that subset. [D175 proof](ORDINARY_SPINE_EXCEPTIONAL_ODD_FIRST_CENTER_DIRECT_PLACEMENT.md)

## D176 — One-four boundary exclusion and limits of the H1 menu

At r=3 and exactly one four, the forced neutral at reduced slot four excludes I-b and all II geometries. I-a requires its sole H image at index four from H₅ at shift one or H₆ at shift two. The first choice leaves L₅ without an upper source. The second leaves H₅ with both its upper images occupied. This excludes both upper numerical role choices and the full H1 class on that one-four boundary within the declared D157 arrangement. Raw I-a exterior supply survives. A raw menu entry elsewhere does not decide the separate gap-allocation question. [D176 proof](ORDINARY_SPINE_EXCEPTIONAL_ODD_FIRST_CENTER_H1_MENU.md)

## D177 — Direct prepend at special deficit two

The untranslated special tails have a common H-source and L-image hole at offset −4. Simply shifting the old core right by one and prepending a paired use of deficit two puts both the translated common hole and the new pair at column −3. This invalidates that direct prepend rule for I-a and II-a. Revised explicit tail cores supply the same promotion via different reservations and preserve the required P and Q capacities. The collision pertains to this insertion rule. [D177 proof](ORDINARY_SPINE_EXCEPTIONAL_ODD_FIRST_CENTER_QUOTA_EXPANSION.md#3-special-tail-patterns-for-every-remaining-quota-multiplicity)

## D178 — Preassigned II-a separated-tail limitation

Arbitrary even magnitudes do not give universal support at fixed deficit roles in the separated II-a tail. Its one P shift is forced at the last L image, so no first-host L reservation can reach the last position of its own row. Every cutoff in that row must be passed by a positive deficit. Counting these cutoffs and the total deficit moment gives u₀≤4+u₂+2u₃+3u₄ for the full tail quotas 2+2u_d. In particular u₀≥5 with all other u_d zero fails in this preassigned architecture. The exact ordered support has a finite weighted column language. The selectable construction supplies the requested original domain. [D178 proof](ORDINARY_SPINE_EXCEPTIONAL_ARBITRARY_EVEN_FIRST_QUOTA_LIFT.md#5-fixed-order-tail-scope-and-an-exact-state-criterion)

## D179 — Below-threshold terminal-enabled H1 exclusion and growth limits

The actual fresh lower graph class has size 1+r+R=2(A+x), and terminal balance forces at least one selected second terminal, hence A≥r+2. Thus R<r+3 excludes compatible terminal-enabled H1 within the declared same-phase placement. The argument does not use neutral exhaustion. The particular reversed I-a baseline rule at r=7 needs three regular shifts while only two are available. At r=5 with exactly one four and the other first quotas two, the D178 I-a baseline starts with a shift-four anchor, so the stated one-anchor strip cannot cover the larger second targets there. These last two limits concern the displayed constructions. [D179 proof](ORDINARY_SPINE_EXCEPTIONAL_INDEPENDENT_SECOND_QUOTA_GROWTH.md)

## D180 — Folded parity restriction for II-a and I-b

In the two specified width-five II-a and I-b geometries the folded image-minus-source index sum equals r+2, which is odd. The single first selection removes a terminal at shift r−3, which is even. Separation three therefore forces p−1 odd at the selected second parent P, so its actual full quota is even. This excludes odd p in those exact geometries and their expanded gap sizes. I-a has odd first selection shift and even separation, and the explicit two-shift tail supplies odd quotas there. These are geometry-scoped conclusions. [D180 proof](ORDINARY_SPINE_EXCEPTIONAL_ODD_SECOND_QUOTA_SUPPLIER.md#2-exact-width-five-rows-and-folded-parity-moment)

## D181 — H1 graph threshold and I-a mixed parity qualification

In the declared terminal-enabled H1 arrangement a compatible exterior forces R≥r+3 by independent graph counts and terminal balance, also with the stated mixed first quotas. The fixed I-a geometry further requires the sum of the full first quotas weighted by their actual numerical lower shifts to be even. A role assignment failing that moment cannot complete I-a. Mixed packets pair odd capacities at same-parity shifts and supply the exact row bijection. The moment alone is only a necessary qualification and the graph threshold concerns the declared terminal-enabled class. [D181 proof](ORDINARY_SPINE_EXCEPTIONAL_MIXED_FIRST_QUOTA_PARITY.md#1-exact-topology-and-necessary-threshold)

## D182 — Terminal-enabled graph threshold and scoped II-a moment

For the declared H1 arrangement, R<r+3 remains infeasible even when odd first quotas may be one. This follows from the graph-color counts and terminal balance, independently of h. On the selected II-a assignments with even full displacement moment, odd full quota at P fails the index parity moment. I-a does not have this parity restriction on its selected roles. An unsuccessful role assignment does not exclude another assignment or another exterior. [D182 proof](ORDINARY_SPINE_EXCEPTIONAL_PARITY_NEUTRAL_PACKETS.md)

## D183 — Necessary threshold and same-phase graph parity for multiple second centers

For the declared terminal-enabled H1 arrangement, R<r+3 excludes completion for the multiple-second-center topology by terminal balance and the fresh lower graph-class count. Both fresh graph-class sizes must be even. In the supplied exterior the folded moment is A(ν−1) and gives the stated necessary condition on numerical roles. The Q reservoir inequality describes the positive construction and gives no general H1 obstruction. [D183 proof](ORDINARY_SPINE_EXCEPTIONAL_UNBOUNDED_MULTI_UPPER_HOST.md)

## D184 — Partial-bank residue obstruction

After restoring a bank of width 1≤T<ρ, the two free intervals of length λ have equal index-residue counts modulo ρ only when ρ divides λ. Q identities and the single separation-ρ host preserve residue classes, so these intervals cannot be matched by those two hosts at any other positive λ. The obstruction concerns this specific free-set matching. At T=ρ arbitrary λ is supplied by pure growth. [D184 proof](ORDINARY_SPINE_EXCEPTIONAL_NEUTRAL_ANCHOR_BANK_GROWTH.md)

## D185 — Matching, local capacity and per-role parity restrictions

The redistribution tile requires disjoint adjacent pairs of eligible ordinary roles and at least 2k leaves at each of the two actual hosts, with 2k an available separation. Odd tile multiplicity at an individual separation gives the wrong baseline parity for the specified target when followed by even-only bank growth. An even total M alone cannot ensure each shifted parity. These restrictions apply to this supplier. The Q=7 control lies outside D184's sufficient domain and is supplied by D185. [D185 proof](ORDINARY_SPINE_EXCEPTIONAL_BASELINE_QUOTA_REDISTRIBUTION.md)

## D186 — Local matching and parity limits of the defined supplier

At fixed imbalances a local matching using the retained upper hosts requires every H-to-L gap difference to be an available separation in {0,2,…,ν}. A difference of one or a negative difference is unavailable. Subsequent even bank growth preserves the manufactured baseline parity at each actual second host. The earlier D185 fixed parities suffice in its construction, while all-even second quotas and four odd second quotas are supplied in D186. These comparisons concern this arrangement and the fixed local model. [D186 proof](ORDINARY_SPINE_EXCEPTIONAL_CUMULATIVE_IMBALANCE_ALLOCATION.md)

## D187 — Necessary graph parities in the stated same-phase arrangement

The fresh graph-class sizes 1+r+R and ν+2+F must both be even under the declared crossing-exterior and leaf-only-gap placement. Therefore R≡r+1 and F≡ν modulo two are necessary. These conditions apply to the named same-phase arrangement. The former odd-r and even-ν restrictions can be removed in the proved supplier by the unified tail. General H1 feasibility retains its own scope. [D187 proof](ORDINARY_SPINE_EXCEPTIONAL_PARITY_UNIFIED_MULTI_HOST.md)

## D188 — Host availability and same-phase restrictions with exterior direct leaves

A direct-leaf slot supplies no residual terminal arrows. A missing upper host is unavailable in the local gap matching even if the corresponding reduced exterior slot exists. If the eligible quota list is entirely zero, its local gap sets coincide and their index moment precludes any positive-separation match. The same-phase graph classes force R≡r*+1 and F≡ω modulo two, with R≥r*+3 for terminal-enabled placements having all first direct leaves exterior. These conditions apply to the stated models. [D188 proof](ORDINARY_SPINE_EXCEPTIONAL_DIRECT_LEAF_SLOT_CONSTRUCTION.md)

## D189 — Capacity and matching failures in the whole-section model

The prescribed neutral allocation and whole-section split require a nonnegative remaining H length. For (6,1,0),(5,1,0,0), the parity and s=K geometry hold, but F=7<α_N+ω=9 and H* is −1. At fixed splits in the width-four and width-two controls, ordered gap matching requires the unavailable separation one, while explicit nonidentity permutations give legal completions. At t=0 the proved growth adds only even quota at Q, keeping shifted quotas fixed. These are model-specific conclusions. [D189 proof](ORDINARY_SPINE_EXCEPTIONAL_WHOLE_SECTION_MONOTONE_ALLOCATION.md)

## D190 — Forced neutral guard and single-second-center limit

For any gap allocation on the fixed movable exterior, the first γ numeric images force identities at the actual neutral role. If s≤γ, making the entire gap neutral leaves no place for the second residual terminals. The specified adverse control has 17 fresh edges and violates the same-phase graph parity. The additional parity-clean (3,2,0),(5,1) control fits the full size and parity but still lacks four residual neutral terminals. In the ν=1 monotone model equal gap sets require B=γ and a balanced split; z₂<2 precludes this geometry for matching. These conclusions have their fixed-exterior and monotone scopes, respectively. [D190 proof](ORDINARY_SPINE_EXCEPTIONAL_MOVABLE_TERMINAL_EXCHANGE.md)

## D191 — Broad exceptional guard and strict boundary obstruction

For the declared S₋₁ same-phase arrangement with all actual direct leaves and positive centers exterior, the first four numeric images force four residual neutral terminals regardless of selected-terminal counts. A shorter gap cannot accommodate the positive second residual demand. This excludes the 144 low main originals in that phase context. The two actual strict boundary originals with second inventory (5,1) fail the reduced edge-moment cases and exact residual capacity conditions. The original D190 17-edge parity failure remains separate. These restrictions have their proved placement scopes. [D191 proof](ORDINARY_SPINE_LOW_CAPACITY_STRICT_PHASE_MATCHED.md)

## D192 — Baseline endpoints and anchor supply in the prescribed construction

In the prescribed even-quota movable-defect lists, the low interval gives q≥2h+2 and the companion interval gives q≥2h. There are exactly p/2−1 complete Q exchange pairs in their common interval. Thus p=2 supplies none and p=4 supplies one. The proved two-sign growth uses two disjoint Q pairs. These bounds describe the stated allocation and express no infeasibility for other signed allocations or exteriors. [D192 proof](ORDINARY_SPINE_STRICT_SIGNED_INDEPENDENT_GROWTH.md)

## D193 — Fixed-exterior baseline and parity restrictions

At separation one the folded moment requires even actual Q and P quotas for every successful allocation on that particular exterior. At separation two the forced baseline chains require p≥q+2 and the exact P parity of the arm. Both equal odd h=2 low controls (3,3) and (5,5) fail those exact baseline conditions in either role order. The common Q pairs are exactly the stated initial interval; the proved unequal-growth operation uses one pair. These conclusions leave other strict exteriors and other allocations beyond the stated scopes open. [D193 proof](ORDINARY_SPINE_STRICT_RESIDUE_TWO_ANCHOR_ECONOMY.md)

## D194 — Fixed outbound obstructions and phase-threshold corrections

In the specified signed S₀→S₋₁ exterior, even upper separation is impossible for any compatible first quota by the folded moment. At the separate equal-child-count baseline with F=2h+1 and one selected terminal per side, the forced initial transpositions exhaust the first gap quota. The two remaining matching directions then each have identical source and image sets, forcing Q only and excluding any positive residual P on that exterior. D157's threshold corrects the proposed crossing starts in E reverse, E outbound and H final to 51, 60 and 77, with the original cuts and sizes retained. These are phase- and placement-specific statements. [D194 proof](ORDINARY_SPINE_BIDIRECTIONAL_PHASE_TOGGLE_SUPPLIER.md)

## D195 — Exact excluded seed and empty-block cases

At the prescribed extreme frontier with the D157 cut, an original star with zero positive centers has crossing differences [c,n], excluding both phases for c≥1. A sole positive center with zero direct leaves cannot initialize either phase, by the forced reflection and the exact terminal quota maximum. For the declared two-empty-section geometry A=B=1 and s=0, the exceptional-to-strict direction requires T=2 and violates the old-crossing threshold. These obstructions concern the stated states and geometries. The prefix-size premise remains in D143's broader forcing results, including the gap-center exclusion. [D195 proof](ORDINARY_SPINE_SIZE_INDEPENDENT_LIFT_AND_ORIGINAL_SEED.md)

## D196 — Scoped packet, phase and odd-run obstructions

A zero global signed moment alone leaves a band-packing condition. For the strict-to-strict profile (3,0,3), every balanced indexed role assignment places the quota-three hosts at opposed unit shifts and the direct leaf at the neutral slot. Its two bands have odd lengths 5 and 1 and no neutral terminal. Hence it fails the exact declared return. The matched positive (2,2,2) fills both bands. For positive terminal total the all-lower-host placement requires 1≤D−c≤a. An odd terminal-free run from a D196 one-center seed gives D−c≤−1, excluding a positive-terminal next step in that placement. The equal-size frozen odd control has P(15,10,8) and only positive shifts. Alternative placements and general gracefulness remain open. [D196 proof](ORDINARY_SPINE_GENERALIZED_ONE_SECTION_CUT_SPECTRUM.md)

## D197 — Exact odd-run continuation obstructions

The fixed old odd-prefix labeling cannot extend to strict P(30,14,16) under the declared increasing two-translation placement, for any proper split, nonnegative widths, either extreme frontier or allowed actual fresh placements. The preserved-membership case fails by exterior forest and crossing counts. The relaxed case fails by old-band compatibility, reserved endpoints and final crossing-weight moments. This also settles D196's original fixed-cut membership-preserving comparison. The eight-edge control changes membership successfully on its different exact original. Other prefix labelings, embedding classes and unrestricted gracefulness remain open. [D197 proof](ORDINARY_SPINE_ODD_RUN_CUT_REPARTITION.md)

## D198 — Scope of single-gap exclusion and output nesting

The accepted D197 negative is exact for its two-translation class. D198's three-gap witness on the same frozen input establishes that this exclusion cannot extend to arbitrary increasing embeddings. A valid monotone continuation need not preserve all-cut nesting: the completed 11-edge control has incomparable actual cut intervals of weights one and two. All-cut output nesting requires the merged chain on both old and fresh incidences. The original fixed-minimum-order w=0 branch remains unclassified by the w=30 witness. [D198 proof](ORDINARY_SPINE_NESTED_CUT_RANK_INTERLEAVING.md)

## D199 — Scoped unsafe support and fixed-template moment failure

At any unsafe cut a unit insertion repeats a pair of adjacent original weights. Coordinated unsafe insertions can preserve order, and collision-free vectors can change order. The Family C controls give both distinctions. At n=8 with receiving quotas (1,1,0,1), all three old cuts are admitted but the exact fixed-template residual moment is 1 instead of the required 4. This original remains eligible for other placements. The three-gap output has unsafe minimum cuts 3 and 4 and even size, so the identical D199 template cannot immediately reapply. [D199 proof](ORDINARY_SPINE_PARTIAL_SAFE_CUT_THREE_GAP_CHAIN.md)

## D200 — Scoped moment, residue and pair-renewal obstructions

The relocated fixed shell at N=8,K=11 misses its moment (3 versus 4). A distinct eight-edge star shell at K=13 matches the exact moment 12 but neither possible source exists for required weight 16, so the complete residue test rejects. Neither failure determines another shell or ordinary gracefulness. The small relocated positive has only two coordinates with threshold two below cut after any one terminal-free step, separated by four. Hence arbitrary relocated pair renewal fails within this example, even with at least two direct children in that intervening section. [D200 proof](ORDINARY_SPINE_GENERALIZED_SAFE_GAP_SHELL_COMPOSITION.md)

## D201 — Exact fixed-template residue-capacity obstructions

The step-four control C has N=11,A=13,K0=15 and matches the displacement moment 8. Its length-four packet fits no residue among capacities (3,2,2), giving exact failure within the declared fixed roles. In the relocated geometric boundary K0=h+4 the residuals agree and contain at most one available coordinate per residue, so no nonidentity packet can supply the required positive quota at the principal host. Neither exclusion addresses different shells or ordinary gracefulness. [D201 proof](ORDINARY_SPINE_EXPANDED_EXTERIOR_MULTI_HOST_RESIDUE_PACKETS.md)

## D202 — Equal-moment fixed-shell host-support obstruction

At N=14,K0=16 with h=10,J0=13,d=6, the all-positive adverse control matches the displacement moment at two. The actual third host has positive quota one, but its candidate differences from all residual sources are at most 13 and the palette starts at 15. This proves failure of the fixed shell regardless of detour order or method. The proof does not classify other placements or the original's ordinary gracefulness. [D202 proof](ORDINARY_SPINE_ZERO_DIRECT_LEAF_MULTI_HOST_DETOUR_PATH.md)

## D203 — Exact safe-supported all-unit continuation obstruction

For the exact incoming 32-edge D202 Control A labels and the named (1,1,1,1) continuation, safe-supported increasing old embeddings cannot give P(41,c,c+2) at either extreme. Improper old cuts fail by actual side cardinality or disjoint small terminal weights. At proper cuts w=0 fails an exact high-band incidence count, and w=41 fails oriented lower pairings and the terminal moment. These findings scope the fixed input and requested interface. They leave other embeddings, supplied inputs and output states open. [D203 proof](ORDINARY_SPINE_CONSECUTIVE_POSITIVE_SAFE_GAP_RETURN_PREPARATION.md)

## D204 — Closed branches within arbitrary increasing placements of the fixed input

Both improper-cut cases fail for the required 41-edge return relation, by side size and the same-side diameter bound. The full maximum-frontier branch fails with either numerical old rank order. In the minimum-frontier branch only h=14,C=18 or 19 survive the proved predicates. This is a scoped exclusion of the other branches and no verdict for the two remaining cuts. D203's narrower safe-supported negative remains exact. [D204 proof](ORDINARY_SPINE_CONSECUTIVE_POSITIVE_COORDINATED_GAP_RETURN_PREPARATION.md)

## D204 execution admission — No change to scientific exclusions

The required external hard CPU gate could not be established on the frozen host, so neither traversal started. The admission stop produces no witness or exhaustion and adds no mathematical exclusion to D204 or D203. [Terminal receipt](../evidence/runs/d204-consecutive-positive-coordinated-gap-return-001/TERMINAL.json)

## D204 V9 — Registered coordinated-gap existence fails

The hypothesized extreme-frontier return of the exact supplied input to the named 41-edge state fails for all registered strictly increasing embeddings. Accepted symbolic exclusions leave only frontier 0, induced cut 14 and physical cut 18 or 19. The two independent complete exhausted traversals of these residual streams exclude both rank classes. This is separate from D203's safe-support-only exclusion and the earlier admission stop. [Combined result](../evidence/validation/LCL_D204_V9_SCIENTIFIC_EXECUTION_001/ASSESSMENT.md)

## D205 — B/C maximum-frontier, improper and safe-supported exclusions

Under the exact B/C supplied 32-edge labels and the required 41-edge interface, any maximum-oriented return of an increasing old embedding fails, including reordered old ranks. Both improper branches and all safe-supported increasing embeddings fail. General coordinated-gap minimum-frontier continuation remains unresolved in the six listed cases per variant. No further branch is classified. [Scoped proof](../research/ORDINARY_SPINE_INDEPENDENT_PATH_ORDER_MENU_PREPARATION.md)

## D205 V1 â€” Neither alternative path-order input supplies the registered return

The hypothesis that B or C admits a strictly increasing embedding to the named four-arm 41-edge continuation with extreme-frontier `P(41,c,c+2)` fails within the exact registered scope. Both engines exhausted all six residual cuts per variant, including both weight-rank classes. The accepted symbolic exclusions cover the remainder of that scope. With D204's separate A result this excludes the three path-order allocations of the exact fixed shell for this continuation. Other labelings, shell geometries, embedding classes and return relations remain separate. [Reviewed execution](../evidence/validation/LCL_D205_V1_SCIENTIFIC_EXECUTION_001/ASSESSMENT.md)

## D206 scope of the earlier one-section obstruction

D204 and D205 retain their exact negative for the described three-member fixed-shell path-order menu under the registered 41-edge increasing-return relation. D206 supplies a joint two-section certificate on the exact 48-edge original for all three old labelings. This refutes a stronger inference that those earlier negatives prevent the joint extension. The attached local alpha block and the complete ordinary graceful original have different roles. D104's exact alpha-only obstruction is unaffected. [D206 proof](../research/ORDINARY_SPINE_BOUNDARY_ROOT_JOINT_BLOCK.md)

## D207 pendant-entry alpha and pure-translation limitation

The exact receiving word (4,3),(2) cannot be supplied as a pendant-entry boundary-root alpha block. Its weight-one edge would contract to an alpha labeling of the D104 original. For n≥14 a pure translation of the supplied minimum-oriented prefix consumes every old difference 1..n. Any same-side fresh block edge would repeat an old difference, so a successful translation would force the same impossible alpha block. This excludes the specified attachment under a pure old translation only. D105's isolated ordinary result and D206's separate alpha block are preserved. [Exact argument](D207_INDEPENDENT_SUPPLIER_ARCHITECTURE.md#exact-d206-interface-discriminator)

## D208 scope of the forward obstructions

The D207 pendant-entry alpha compression obstruction and the minimum-oriented pure-translation exclusion for the D104 receiver at old size at least 14 retain their exact forward-interface scopes. D208 puts the ordinary D105 receiver at the start of a reverse traversal and makes the independently supplied alpha blocks the receiving operands. Its final original has a graceful labeling with the D105 far endpoint internal and with changed order among the fixed D207 old names. The previous obstructions therefore do not imply nongracefulness of the complete original. The exact D207 monotone return question remains unresolved and deferred. [Scope and original labels](ORDINARY_SPINE_REVERSE_BLOCK_COMPOSITION.md#3-exact-16-edge-block-and-applications)

## D209 all-even unit-flank interface obstructions

For even q,a,b the actual degree-two core port has even label in every graceful central labeling. This excludes its odd adjacent-top pin. The reversed top pins fail by the actual weight-n and weight-(n−1) edges for all positive central quotas. Complementation and the exact D131 deficit inequalities rule out two D131 operations for equal unit flanks on an all-even core. A disjoint-exterior analysis separately shows that unit-flank pure translation of any graceful core necessitates adjacent-top pins in some polarity. The fixed [[1],[6,4],[2],[1]] adverse control is an interface exclusion. Ordinary existence with interleaved resources or a simultaneous construction remains open. [Proof and independent mathematical review](ORDINARY_SPINE_TWO_SIDED_ORDINARY_SUPPLIER.md)

## D210 exact odd–odd transfer obstruction

Under the fixed D210 base placement with even a, a transfer from label-3 host to label-(m−4) host preserves the weight inventory exactly when its labels form complete reflection orbits. If both q and b are odd, m is even, there is no integer midpoint and the required odd transfer b−2 cannot occur. The specified [[1],[5,4],[3],[1]] hand control requires an impossible singleton at 2z=21. It already has a separate D209 ordinary construction. D210 also supplies the all-even unit originals without weakening D209's sequential-D131 and translated-core exclusions. [Proof and independent review](ORDINARY_SPINE_SIMULTANEOUS_ORDINARY_SUPPLIER.md)

## D211 scope of independently balanced transfers and retained negatives

A split σ-pair uses an exchange of two weights across four actual hosts. In the {7,m−6} pair the individual donor-to-recipient moves change weights 5 and 2 to 2 and 5, respectively. Neither move preserves a fixed local inventory by itself. Joint invariance gives the exact simultaneous conservation here. The D209 two-step and translated-core restrictions and D210 odd–odd obstruction retain their operation-specific scopes. No ordinary impossibility is inferred for the other parity regimes. [Proof and independent review](ORDINARY_SPINE_COORDINATED_FOUR_HOST_SUPPLIER.md)

## D212 separately feasible matched gaps can conflict

On the named path with labels (0,4,1,3,2), hosts at labels 0 and 2 individually match cuts 2 and 3. Jointly the earlier threshold cut 3 is outside the span for the other host. Unit widths at both gaps give a repeated weight 2 and omit weight 3. This excludes only that joint growth placement. Exterior insertion alone is also insufficient as a complete test, since it holds independently for all safe cut lists and does not impose the host-span equalities. [Proof and hand controls](SIMULTANEOUS_SAFE_GAP_QUOTA_GROWTH.md)

## Official D212 resource limits and inference boundary

The registered bounded traversal produced no complete graceful labeling, joined certificate or implementation exhaustion before the three label-node caps. This records a limit of the executed attempt. It supplies no impossibility result for matched-gap growth, no ordinary nongracefulness inference and no failed candidate to investigate. [Official outcome evidence](../evidence/runs/d212-multi-center-quota-growth-001/SESSION_RECEIPT.json)

## D213 unbounded simultaneous all-center D212 supply is excluded

The exact all-center matched-gap architecture cannot serve the positive-quota four-section original at any central multiplicity ℓ>10, regardless of the graceful base labeling. This is a structural exclusion only for that simultaneous certificate. It does not exclude ordinary gracefulness, compatible subsets, independently renewed sequential constructions or other allocation/reconstruction architectures. It does not classify B2, B3 or B4. [Primary proof](ALL_CENTER_SAFE_GAP_STRUCTURAL_LIMIT.md)

## D214 coverage beyond the D213 certificate ceiling

The D213 necessary bound ℓ≤10 continues to exclude the simultaneous all-center D212 certificate for larger multiplicities in the declared family. D214 establishes ordinary gracefulness for arbitrary ℓ≥3 when the exterior section at `s:2` has one terminal at its one center. Its independently supplied cluster and shell use canonical shared-root amalgamation. The proof makes no positive or negative inference about B2, B3 or B4 under their registered matched-gap certificate questions. [D213 proof](ALL_CENTER_SAFE_GAP_STRUCTURAL_LIMIT.md) · [D214 proof](ROOTED_CLUSTER_EXTERIOR_SHELL_COMPOSITION.md)

## D215 continued scope of the all-center certificate obstruction

D215 gives ordinary gracefulness even at arbitrarily large central multiplicity throughout the positive-quota D213 family with ℓ≥3. The D213 bound ℓ≤10 still excludes the D212 simultaneous all-center architecture at larger multiplicities. D215 uses a separate ordinary cluster and an alpha shell. The three compatible growth hosts in the positive-quotas shell do not certify the combined original. No new exclusion is inferred at degree two or on B2, B3 or B4, and the earlier D209–D211 interface failures retain their scopes. [Proof](INDEPENDENT_NONNEGATIVE_EXTERIOR_SHELL.md)

## D216 normalized unit-flank plain transfer and separate palette failures

With the unit-flank shell and donor maximum lower label 3, the unique normalized alpha labeling in either physical donor orientation forces δ=4. If N is odd and both interior branch counts are odd, an unchanged-label receiver move cannot have an invariant center palette. The two adverse selections from the 20-edge hand control separately show failure of each palette condition when the other holds. These results apply to the prescribed operations. Both mixed-quota controls, including the selected 26-edge original, have ordinary graceful joint reconstructions. [Proof](JOINT_POOLED_CLUSTER_REFLECTION.md) · [Adverse controls](../evidence/validation/D216_JOINT_POOLED_CLUSTER_REFLECTION/HAND_CONTROLS.md#1-prescribed-20-edge-positive-and-two-adverse-selections)

## D217 distinct fixed-label reconstruction interfaces

The empty-interior five-edge positive exchanges weights 1 and 3 and violates both individual midpoint equations. The D216 graceful certificate of `[[1],[2,2,2],[2,2,3],[1]]` folds to two new attachments of weight 1, which also occurs on a retained internal edge. It loses weights 21 and 25. This excludes that one fixed label assignment as a folded source, while its original D216 certificate retains full validity. The selected D217 target has an independent marked source. [Proof](MARKED_DIAMETER_FIVE_EXTERIOR_RECONSTRUCTION.md) · [Controls](../evidence/validation/D217_MARKED_DIAMETER_FIVE_RECONSTRUCTION/HAND_CONTROLS.md)

## D218 interval-order parity boundary

For distinct outside hosts on a specified nonempty moved interval, preservation of its attachment multiset forces its endpoint sum to equal the host sum. In D218's reserved-slot order a nonfinal quota of the wrong parity or smaller than the magnitude of its endpoint-sum jump has no symmetric end retention with that quota. This is an exact restriction of the chosen transfer order and palette, with no inference of ordinary nongracefulness or failure of another labeling or reconstruction. [Proof](INDEPENDENT_RESERVED_MARK_TRANSFER_SUPPLIER.md#2-exact-transfer-lemma-and-parity-schedule)

## D219 all-quota-two boundary of equal-length trimming

The fixed D218 order with all quotas two requires a single-interval first move at jump −2 and a split before the second move's jump +1. Later the equal-length recipe at m−5 has jump +2 and a=1, which violates a≥|Δ|. Thus every declared phase choice fails in that fixed all-quota-two setting. It leaves other marked sources, host orders, terminal geometries and ordinary gracefulness undecided. [Proof](INDEPENDENT_MARKED_PHASE_TRANSITION_SUPPLIER.md#5-domain-b-with-all-quotas-independently-even)

## D220 stronger all-quota-two sequential transfer exclusion

With the D218 initialization, outside hosts, reserves and exact host order, an arbitrary moved set has to be invariant under reflection in the sum of each pair of successive host labels. At all-quota-two inputs the first seven steps are forced for every h≥5. At the eighth step the intersection excludes four labels even though the departing host may retain only two. At h=5 the eligible intersection is empty. This strengthens the D219 trimming-specific boundary to arbitrary nested subsets within the specified transfer architecture. The same six marks and slot bands admit direct joint allocation on the exact 30-edge target, so neither marks nor bands are excluded there. [Proof](DIRECT_JOINT_FIXED_MARK_ALLOCATION.md#2-arbitrary-nested-subsets-in-the-d218-transfer-order)

## D221 separated-band late allocation obstruction

For the specified two active bands of equal length n=2r+1 and cross-sum m, all hosts outside the bands, low offsets A={0,...,r−1,r+1}, high offsets B={1,...,r}, and quotas two, the anchored weight inventory forces r high-host source indices per lane. Their lane sum difference must be r(r+1)+1, exceeding r(r+1). This excludes the late allocation on those resources even without a sequential restriction. The D221 contiguous construction supplies the complete target family under different premises. D219's scoped minimum-four condition and D220's fixed-order obstruction remain intact. The separate all-odd fixed-band observation stays held. [Proof](INDEPENDENT_ALL_EVEN_MARKED_SUPPLY.md#6-obstruction-on-the-specified-two-band-repair)

## D222 old-band parity and centered-return exclusions

For all-odd quotas, E=0 and C=hm+h+1 is odd in the D218–D221 numerical slot bands with m odd. The prescribed extreme-root orientation with a valid D217 restoration requires even C, as does direct gracefulness of the original with those same root labels and slots. No allocation of terminals repairs these premises. In the new imbalance-three geometry, the specific centered two-host peel would require 2(|X|−|Y|)=1, and the immediate centered four-host peel at unit quotas produces an unavailable or duplicate high weight. These are restrictions of the exact geometry or return, with marked and ordinary positives under other premises. [Parity proof](PARITY_COMPATIBLE_ALL_ODD_SUPPLY.md#1-actual-original-and-the-parity-obstruction) · [Centered peels](PARITY_COMPATIBLE_ALL_ODD_SUPPLY.md#6-why-the-immediate-d221-contiguous-peel-does-not-generalize)

## D223 restrictions of dedicated affine interval insertion

Compatible gap cuts satisfy W−I=H_+−2H_<I, forcing the stated parity for the two numeric receiving offsets. On the D222 fixed h=5 unit certificate it excludes a cross-interior shared gap because both left interior offsets are odd. The h=8 cut (8,4) fails on the supplied low row (8,2), while (9,3) succeeds with different roles. For distinct dedicated intervals, independent widths with fixed affine offsets force equal predecessor order at an identity gap and opposite order at a reflected gap. These two types cannot coexist at distinct such gaps, though they can share a gap. Neither restriction concerns other geometries or ordinary gracefulness. [Proof](AFFINE_CYCLE_CROSS_INTERIOR_ODD_SUPPLY.md#2-shared-insertion-and-its-exact-limitations)

## D224 first-moment limit on the proposed all-high-prefix return

In the Director's specified parity-adapted marks and cuts, distinct low-prefix host deficits h+1−k must sum to 2W−2. Their least available sum is W(W−1)/2−2 for W≥3. This excludes W≥6, starting at odd h=13 and even h=14, so a same-interface h→h+2 recurrence cannot extend unboundedly. The h=9 and h=10 marks are positively supplied. The alternative exact-original construction closes the whole registered domain using a different cut and one high suffix row. [Proof](TWO_LEFT_PAIR_PARITY_ADAPTED_SUPPLIER.md#2-directors-parity-adapted-marking-and-its-exact-barrier)


## D225 limits of pair placement and unanchored high-offset growth

In D224's alternative marking, putting low 3 on the ℓ side at ℓ=2 would need a third whole pair when h≠6, and would remove the compulsory j-side pair h−3 at h=6. Putting low 3 on the j side at j=3,h≠6 would need two distinct j-side pairs 3 and h−3 when only one fits. Ordinary uniform translation of all old rows also leaves the new top index in the fresh palette, where the offset-1 high map gives −1. D225 moves the occupied low-3 top identity to this new maximum before reflecting its unused outer intervals. These are restrictions of the cited constructions. The two-left bottleneck is supplied by the new allocation. [Proof](THREE_INTERIOR_ODD_QUOTA_SUPPLIER.md#3-whole-pair-relocation-on-d224-and-the-exact-direct-coverage) · [Boundary arithmetic](../evidence/validation/D225_THREE_INTERIOR_ODD_QUOTA_SUPPLIER/HAND_CONTROLS.md#boundaries-and-recurrence-check).


## D226 bounds of the declared anchor schedule and low-only unit blocks

At unit quota a low-only invariant block in the imbalance-three geometry has zero displacement sum. The two available positive shifts contribute at most three, so three distinct negative shifts cannot appear and the block has at most five rows. This does not constrain packets involving highs or other geometries. In the named 69-edge control, reducing only L₃ from 7 to 5 leaves three top identities for the first required offset 4. Reducing only H₁ from 15 to 13 instead leaves input 4 outside H₁ after the mandated two installments and positive phase, so the required depth-five bank is missing. These are restrictions of the declared transports and role assignment. [Proof](UNBOUNDED_MULTI_HOST_ANCHOR_BANK_SUPPLY.md#6-limits-and-comparison) · [Adverse arithmetic](../evidence/validation/D226_UNBOUNDED_MULTI_HOST_ANCHOR_BANK_SUPPLY/HAND_CONTROLS.md#2-adverse-zero-width-and-recurrence-controls).


## D227 exact restrictions of centered packets

With G>0, high-only support has no row at input G−1. A selected low shift of magnitude at least G or high offset at least G has no projected row. Repeated centered growth shares the same total-width obstruction. For every h≥6 at ℓ=2, both left interiors enlarged and all other quotas unit, the sparse support is impossible for centered growth on these marks. The D225 movable adjustment supplies the same originals directly. The named 29-edge control verifies this separation. The joint binary support in Section 6 also fails the moment condition of a single duplicated packet, although a sequence of two independent packets supplies its counts. [Proof](INDEPENDENT_CAPACITY_FREE_PAIRED_PACKET_SUPPLY.md#6-focused-repair-and-an-exact-packet-only-limitation).


## D228 four-state arbitrary-word coverage

The prescribed X self-transition from (0,1) fails. More generally X fails at every departure with β=1 and at any (β,β′)=(2,2) return. This excludes XX even when the initial subset contains all four states. A single X has the stated (0,2)→(0,1) positive. The exclusion concerns this exact transport, menu and word order. It leaves other state models, alternative encodings, and ordinary or marked supply for the corresponding named profiles outside its conclusion. [Obstruction](FINITE_STATE_BINARY_MULTIPLICITY_GROWTH.md#4-exact-short-word-obstruction).


## D229 scoped terminal cap adverse

The cap X=(3,1,1,1;1,1,1,1) at S1 fails even when the two return anchors are omitted. The two lower low input coordinates have sum C≥1, while the high-upper weights require 10+C by the high sums and 10−C by the upper-low inventory. The same cap at S2 has the retained D228 43-edge positive. This is a cap/state distinction, with no other cap or ordinary-labeling exclusion. The completed D229 execution retained this symbolic negative and positively covered every registered physical type. [Execution evidence](../evidence/runs/d229-homogeneous-pair-finite-kernel-001/EXECUTION_REPORT.md). [Proof](HOMOGENEOUS_PAIR_FINITE_KERNEL_SUPPLY.md#2-homogeneous-self-transitions-and-terminal-caps).

## D230 single-pair augmentation by uniform within-packet shift

For a returning S2 packet, shifting every residual coordinate by p within its block and relocating the same two anchors fails for p=1,2 at returned input 2. At p≥3 the fresh isolated lower input p+2 forces a row at L₄ and excludes growth confined to a single pair other than offset 4. Confined growth at offset 4 cannot fill fresh upper weight p−2. At p=4 the remaining three choices with two pairs each growing by two also fail the same template by forced lower and crossing rows. This is an obstruction to that specific internal translation and fresh-only allocation; unrestricted jointly reallocating returning packets, other states, and ordinary gracefulness are outside its conclusion. [Exact argument](PARAMETERIZED_INDEPENDENT_PAIR_QUOTA_GROWTH.md#focused-unequal-augmentation-attempt-and-obstruction).

## D231 crossing at an unreserved cut coordinate

A double H₃ crossing at coordinate 8 sees opposite insertion indicators at the first pair-1 cuts, lower 10 and upper 8. A positive width on that cut breaks its required reflected zero displacement. The aligned supplier reserves identities at all such disagreement coordinates, which restores row preservation. This adverse calculation concerns the tested cut and unreserved crossing. [Exact cut argument](INDEPENDENT_COORDINATE_INSERTION_SUPPLIER.md#3-independent-cut-insertion-for-a-large-quota).

## D232 ordered single-dominant-low returning S2 exclusion

With ordered lows (1,1,A,1), highs (1,1,1,1) and any odd A≥7, the exact D230 returning S2 packet has no allocation. All four high rows must cross lower-to-upper. The reflected displacement sum forces every nonzero residual low row into the upper block. Lower weight 2 is available and cannot be filled by lower L3 identities, since input 2 is absent. This proof allows arbitrary rows within the stated ordered transport. Separate sparse-bank adverse controls show crossing capacity, identity capacity and placement failures of a sufficient rule. Other numerical placements and other ordinary graceful suppliers remain outside those exclusions. [Proof and adverse scope](INDEPENDENT_HOST_CHAIN_HETEROGENEOUS_PAIR_SUPPLY.md#5-capacity-analysis-and-one-exact-ordered-exclusion).

## D233 exact exclusions and the failed blanket low-role argument

A sole quota-three packet has width 5 and its required L4 return weight 1 is occupied by an ordinary carried row. This excludes every numerical placement within this exact returning S2 geometry. The attempted lower-moment exclusion of every sole dominant low omits the inputs consumed by the four LU rows. It is refuted by the unbounded dominant L4 construction at every n≥6 and by dominant L3 at n=6. A corrected full reflected moment excludes sole dominance at L1 and L2 for n≥6, and at L3 for n≥7. No all-low placement prune is admitted. D232's ordered negative retains its exact scope. [Proof and controls](SINGLE_RESERVOIR_UNIT_PARTNER_SUPPLY.md#2-complete-singleton-classification-and-all-low-obstruction).

## D234 disjoint reservoir exchange spacing conflict

At n=9, {{1,1},{1,1},{3,3},{3,5}} cannot be supplied by disjoint exchanges from the exact D233 sparse seed with its two reservoirs in one nonunit pair and the other pair grown by those swaps. Its initial reservoir demands are (5,7) or (7,5). The latter has no UL H3 row. The former needs identity doubles 4 and 6, forcing offset one and leaving the crossing double only at zero, where the required lower LU partner −2 is missing. The adjacent larger control admits both swaps. The exclusion is specific to these exchanges and does not decide returning S2 feasibility. [Exact obstruction](FINITE_BAND_HETEROGENEOUS_PAIR_SUPPLY.md#fixed-width-reservoir-exchanges).

## D235 disposition of the D234 proposed discriminator

The D234 obstruction for two disjoint reservoir exchanges remains valid at its exact fixed seed and width. Two different exchanges at offset two, using only LL L3 and LU H3 rows, supply the matched original and its reversal. The prior proposed diagnostic is SYMBOLICALLY RESOLVED / NEVER IMPLEMENTED / NEVER EXECUTED. The marked-base condition under D235 is sufficient. An incomplete search or a fully corroborated absence of marked seeds would leave other returning S2 constructions undecided. [Proof](FINITE_GROWTH_MARKED_HETEROGENEOUS_PAIR_COVERAGE.md) · [Crosswalk](../evidence/validation/D235_FINITE_GROWTH_MARKED_PAIR_COVERAGE/CROSSWALK.md) · [Static contract](../evidence/validation/D235_FINITE_GROWTH_MARKED_PAIR_COVERAGE/PREPARATION.md) · [Director handoff](../handoffs/CODEX-20261128-d235-growth-marked-coverage.md).

## D235 working-set qualification stop

The retained Windows Job setup with the added per-process working-set setting could not be qualified under the admitted local token. The native API returned 1314 before child creation in the inert observer. Empty Jobs with the working-set flag reproduced the error in Basic and Extended forms, while the retained limit configuration passed without that flag. This is solely an operational gate and leaves every residual placement unvisited. No mathematical marked-architecture exclusion follows. [Qualification evidence](../evidence/validation/D235_OPERATIONAL_QUALIFICATION_001/QUALIFICATION_BLOCKER.md).

## D235 V2 bounded stop

The previously registered marked diagnosis stopped at the 26,000,000 shared charge ceiling. Six aggregate types have no audited-positive observation. There was no corroborated exhaustion, contradiction, pending audit or architecture exclusion. Placement and shared limits leave an incomplete search and do not exclude marked seeds, other S2 geometry or ordinary gracefulness. The V1 native privilege blocker remains historical. The V2 committed-memory setting passed the separately approved native gate. [Actual V2 result](../evidence/runs/d235-growth-marked-pair-kernel-002/EXECUTION_REPORT.md).

## D236 precise compatible-cap limitations

The attempt to use the standard D229 S1 or S2 terminal cap for all arbitrary odd originals is false. At L1 odd Q≥5 with all seven other new quotas unit, both lower weights 0,1 exist, four highs are LU, and the LL low displacement deficit is three. Both possible host-count patterns contradict those lower weights. The 45-edge one-flank-five original has both an ordinary D222 positive and a separate one-extra carry marked positive. The both-flank-five adverse works in either physical orientation within the stated cap geometry. The exact n=6 two-UL-donor Σ₂ attempt also fails, while its unmarked allocation is positive. These are architecture limitations only. [Proof](ARBITRARY_ODD_PHYSICAL_REDUCTION_AND_COMPATIBLE_KERNEL.md).

## D237 auxiliary gracefulness without odd closure

A graceful auxiliary alone does not ensure that restoration of the four original sibling attachments preserves the odd inventory. The exact 49-edge both-five original has a fixed graceful auxiliary with the correct even palette and a wrong odd palette. Contiguous auxiliary bipartition labels fail closure in both orientations for this exact target. Other auxiliary graceful labelings and ordinary original constructions are not excluded. The pinned-zero same-order one-host orbit failure likewise applies only to that pin and four extras. [Proof](PAIRED_MATCHING_ODD_INVENTORY_CLOSURE.md).

## D238 fixed-core closure guard

Successful two-host completion alone does not certify paired closure. The retained 49-edge graceful auxiliary with wrong τ already has a valid completion of its actual 2/15 residual, since its complete named auxiliary is graceful. Check τ on the fixed flank core before using R226. The rejected fixed assignment does not exclude other cores. [Preparation and exact control](../evidence/validation/D238_EXACT_PAIRED_CLOSURE/PREPARATION.md).

The D238 paired-positive witness settles the exact both-flank-five comparison in the unrestricted D237 paired representation. The earlier nonclosing fixed core and the two auxiliary α exclusions retain their exact scopes. Neither excludes this non-α witness. [Finite D238 witness](../evidence/runs/d238-exact-paired-closure-001/PAIRED_WITNESS.md).

## D239 fixed auxiliary scope limitations

Retaining hubs (n,1) with the observed zero-parent direct/direct/direct/reflected cycle can only produce the h=10 case, as shown by an exact reflection-orbit invariant. This includes both signs of t in that cycle. The wide-core realization has an exact lower quota three at its nonzero hub. It cannot handle the narrow ℓ=2 split by swapping the two actual allocations either. These are exact failures in specific retained architectures, not exclusions of ℓ=2 generally. Three other arithmetic families do supply narrow-side examples. [Proof](D239_BOTH_FLANK_FIVE_STRUCTURAL_SUPPLY.md).

## D240 exact D239 unit-step affine hypothesis

A common order-stable integer affine hub-zero core with constant extra/parent parity, the registered fixed incidences and all three even-side attachments strictly below the nonzero hub cannot cover every \(k\ge0\). Both exact spectrum and actual closure are enforced. The initial signed slope constraints and subsequent cycles already force a collision. The historical D239 proposal is symbolically resolved and superseded with no implementation or execution. Other step sizes, residue-dependent constructions, other hubs and ordinary representations remain outside the exclusion. [Proof](D240_UNIT_STEP_AFFINE_OBSTRUCTION.md).

## D241 control against necessity of the historical standard cap or paired affine route

The exact D236 standard-cap exclusion remains valid under its original L1, state and quota premises. Its named 49-edge adverse comparison has a D241 ordinary positive through different exterior marks, with literal exchange 3↔40. The D240 restricted affine obstruction remains valid. Neither historical exclusion constrains every ordinary reconstruction. The D241 tests found no material defect in the Director's candidate within its registered domain. [Proof](D241_MOVABLE_EXTERIOR_MARKS.md) · [Named controls](../evidence/validation/D241_MOVABLE_EXTERIOR_MARKS/HAND_CONTROLS.md).

## D242 bounded local cut and admission outcomes

The first qualification stopped before bootstrap on a stale adapted manifest lookup. Its exact bytes and failed identity are preserved, and the corrected probe qualified under fresh identity. The one scientific attempt had three local primary-only cut exhaustions and two locally capped cuts, each followed by a checked positive cut for the same aggregate. They give no independently corroborated negative. There were no numerical aggregate exclusions, physical exclusions or unresolved registered types. The D236 standard-cap obstruction keeps its original scope, including exact anchor premises, and does not constrain the D242 alternative marking. [Closeout](../evidence/validation/D242_BINARY_INTERIOR_KERNEL_SUPPLY/SCIENTIFIC_CLOSEOUT.md) · [Separate reviews](../evidence/validation/D242_BINARY_INTERIOR_KERNEL_SUPPLY/SCIENTIFIC_REVIEWS.md).

## D243 exact boundary of adjacent-odd and component growth

The flank floors arising from D236's standard all-host shifts and D242's all-host augmentation are unnecessary for the D243 alternate growth interface. The exact D236 standard-cap obstruction, D239 and D240 restricted negatives, and prior data retain their original scopes. Within D243's two-alphabet menu, three interior values pairwise separated by more than two cannot all be assigned to the two component alphabets. A full union may also fail the actual-side parity or exactly-three-cap-pair test. These are scope boundaries for the menu. All four auxiliary size questions are resolved constructively and no new scientific negative was produced. [Proof](D243_EXTERIOR_NEUTRAL_AUGMENTATION.md).

## D244 exact marked scope and three capped numerical vectors

The unit cap admits no growth mark even under alternative allocations at its sole width-four splice boundary; its unmarked completion stays positive. The D236 exact L1-high singleton adverse retained its numerical restrictions, and alternative placements supply that physical type. The D244 primary traversal completed 29 independently audited positives and three effort-capped placements. The capped placements have no classified feasibility, and every associated physical type is supplied elsewhere. No physical or marked-architecture exclusion was obtained. [Proof](D244_ARBITRARY_ODD_TERMINAL_CAP.md) · [Closeout](../evidence/validation/D244_ARBITRARY_ODD_TERMINAL_CAP/SCIENTIFIC_CLOSEOUT.md).

## D245 clamp-five core growth gate

A legal uniform Σ₂ requires three LL and three UU rows at L1, so the required mark is impossible at clamped quota five. This proves exclusion of the extreme and 39 global types in the registered marked architecture because every placement forces L1=5. Ordinary compatible S2 supply at a particular demand need not satisfy that mark. The fixed H5 positive rejects the competing suggestion that Σ₋₅ requires ten H5 rows; same-tag low rows can contribute to its frontier. No scientific traversal or original-target checker was invoked. [Proof](D245_ADAPTIVE_ARBITRARY_ODD_CORE.md#4-exact-obstruction-to-the-clamped-extreme).

## D246 exact marked and raw-cut limits

For the unit-other-host L2/L5 profile, a single raw L2 skew cut violates the four-high parity. The anchored lower prefix requires a high LU row, strengthening the exact crossing budget: simultaneous uniform Σ1 and Σ₋₂ are impossible at any q,t, and uniform Σ1 is impossible at (9,1). An anchored width-six auxiliary at unit demands on just the free hosts is likewise impossible, while its unanchored operand and anchored width-twelve successor are positive. These restricted negatives coexist with full S2 supply for the selected profile by the closed midpoint construction. [Proof](D246_FREE_PAIR_AND_COMPULSORY_SINGLE.md).

## D247 limits of the initial exchange and bounded reduction

The explicit two-half reservoir guard is sufficient for its matching. The adjacent old H5 row gives a separate construction below the initial guard in the L2/L5/H5 residuals. This does not amend D246's two marked obstructions. The seven residual pairs are positive for every odd exterior by direct formulas, so the proposed fourteen-vector traversal was unnecessary and no negative or incomplete computational result is inferred. [Proof](D247_SHARED_HIGH_RESERVOIR.md#3-symbolic-closure-of-the-seven-residual-pairs).

## D248 finite menu complement and exact ray disposition

The original sufficient menu leaves 81 canonical positive-odd unit-free types. It is not a feasibility characterization. The two gate types and every other menu residual have explicit anchored t=1 rays, so the conditional ray diagnostic is superseded before preparation or execution. No search-negative, cap, or ordinary infeasibility follows. Retain the distinct earlier D246 marked obstructions. [Proof](D248_COMPLETE_UNIT_FREE_CORE.md).

## D249 exact rigid relocation limits

Width-one and width-two rigid relocation collide at the new L4 anchor. At higher widths the exceptional input forces an L4 row, and width three has no H4 row. Exact tagged arithmetic excludes the other 14 masks outside the positive table after these tests, for 55 rigid exclusions total. An all-three shell exists despite the distinct D246 width-six anchored-auxiliary obstruction. The complete one-triple supplier works outside this rigid interface. The ten keys outside the combined supply crosswalk have no feasibility classification here. [Proof](D249_INDEPENDENT_ANCHOR_RELOCATION.md) · [One-triple supplement](D249_ONE_TRIPLE_SUPPLY.md).

## D250 distinct supplier interfaces and fixed preparation refusal

The 55 historical D249 rigid exclusions retain their registered transport scope. D250 supplies the ten missing physical keys by other exact transports. Those sources require the applicable nine corners, closed prefix or raw three-band identity, and calibrated bases address the remaining dispatch. The 74-vertex fixed control was correctly rejected before labeling against the fixed 72-vertex limit. The 70-vertex replacement tests the same two-copy shift under the order guard. No scientific failure, infeasibility or exhaustion was inferred. [Reviews and refusal](../evidence/validation/D250_PAIR_PATTERN/REVIEWS.md).


## D251 boundaries of the bank construction

The guarded transport does not use a lower anchor invariant during its intermediate growth. Restoring an extreme coordinate alone would fail to establish preservation of the designated physical index; the final same-parent swaps restore both. The 7/9/5, 9/7/5 and 9/9/3 fixed guard refusals concern this sufficient bank recipe alone, not allocation infeasibility. D245's 39 marked exclusions and D249's 55 rigid exclusions retain scope even though adaptive compatible physical h=10 supply is now proved pending Director review. [Proof](D251_ADAPTIVE_MOVABLE_BANK_KERNEL.md) · [Fixed outcomes](../evidence/validation/D251_ADAPTIVE_BANKS/FIXED_001.json).


## D252 scoped widening and mark restrictions

A single width-nine auxiliary with one row at each interior has an odd high moment and cannot furnish the common change. The joint two-layer shell is independently valid. At n=5 with unit cap, no optional splice mark is possible, even though an exact unmarked cap is supplied. At n=7 with H1 five and every other fresh host unit, the desired Σ3 has no available three consecutive claimed lower slots. The corresponding physical type has an exact alternate marked placement. None of these scoped restrictions became a physical exclusion. [Proof](D252_SIZE_FIVE_TERMINAL_CAP.md).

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
  "id": "K-D252-MARK-ADVERSE",
  "kind": "obstruction",
  "title": "Exact mark restrictions for widened unit and isolated H1-five placements",
  "aliases": [
    "unit cap unmarked",
    "three consecutive lower outputs missing",
    "scoped placement failure"
  ],
  "mechanism": "Zero-moment forced negative prefix at the unit boundary and missing output run at H1=5.",
  "input": "Ordinary size-five cap at n=5 with unit demands or n=7 with only H1=5.",
  "topology": "Widened movable cap tagged resources.",
  "domain": "Optional marks only in the two exact numerical placements.",
  "ports": "Legal uniform cuts and actual tagged output slots.",
  "resources": "Lower and upper palette counts, distinct low shifts and high slot moment.",
  "output": "Unit cap admits no mark; isolated H1-five lacks its needed Σ3.",
  "exclusion": "Physical types can be supplied by different placements; neither restriction implies nongracefulness.",
  "dependencies": [
    "K-D252-WIDENED-CAP"
  ],
  "compatibility": []
}
```
## D253 restricted tagged unit mark and local resource obstructions

The size-six all-unit cap at n=6 is feasible without a uniform growth mark. No Σ state is available in the matching-low/opposite-high tagged model at its only legal boundary. The isolated H1-five numerical placement at n=8 lacks four consecutive lower outputs for Σ4. A positive Σ_s additionally requires at least 6+2s high rows. These are exact local restrictions, pending Director review. At F=11 the locally lawful cross-tag L1 equation is retained as a separation exception; the complete all-odd packet parity argument is separate. The 53 placement caps and shared ceiling establish no new exclusion. [Proof](D253_SIZE_SIX_TERMINAL_CAP.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D253-LOCAL-MARK-ADVERSE",
  "investigations": [
    "D253"
  ],
  "kind": "obstruction",
  "status": "accepted",
  "title": "Restricted size-six unit and isolated H1-five mark obstructions",
  "aliases": [
    "missing consecutive lower outputs",
    "no uniform mark",
    "six high cross balance"
  ],
  "mechanism": "Forced prefix and suffix moment, exact tagged scheduled-resource availability and even high balance.",
  "input": "Size-six restricted tagged cap at the stated numerical demands or a proposed positive uniform cut.",
  "topology": "Terminal cap whose replacements occupy L9 and L10.",
  "domain": "Exact restricted unit and isolated H1-five placements, plus a necessary high count at positive states.",
  "ports": "Actual uniform splice boundary and tagged slots.",
  "resources": "Both palettes, exact low shifts and high crossing counts.",
  "output": "No marked unit allocation, no required Σ4 at isolated H1-five, and necessary high-count bound.",
  "exclusion": "Does not exclude an unmarked cap, alternate physical placement or original gracefulness.",
  "dependencies": [
    "D252"
  ],
  "compatibility": [],
  "primary": [
    "research/D253_SIZE_SIX_TERMINAL_CAP.md::## Tagged palettes and restricted model"
  ],
  "disposition": [
    "research/FAILED_HYPOTHESES.md::## D253 restricted tagged unit mark and local resource obstructions",
    "research/DECISIONS.md::## D253 Director acceptance of partial size-six supply"
  ],
  "navigation": [],
  "supersedes": []
}
```
## D254 current cap menu cannot be bypassed by all core reselections

Consider ten actual left quota-u interiors and eleven actual right quota-v interiors with odd v≥u+4. The present bridge uses one left single and from zero to three whole left core pairs. Its cap must normalize to one of 220, 617, 1150 and 1641, all outside the supplied 1,995-key menu. Thus changing the core selection alone cannot make this particular original geometry land within the current supplied cap set. The four cap types may admit further constructions, and there is no physical infeasibility or ordinary nongracefulness claim. [Exact count and scope](../evidence/validation/D254_ARCHIVED_DONOR/SCIENTIFIC_CLOSEOUT.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D254-SELECTION-MENU-GAP",
  "investigations": [
    "D254"
  ],
  "kind": "obstruction",
  "status": "accepted",
  "title": "Exact adaptive selection gap for the supplied size-six menu",
  "aliases": [
    "ten left eleven right two magnitudes",
    "four forced residual keys"
  ],
  "mechanism": "Exact count of left cap interiors after one actual left single and at most three left core pairs.",
  "input": "Ten equal left quotas u, eleven equal right quotas v≥u+4, both odd, and the current ten-interior core/eleven-interior cap architecture.",
  "topology": "Reduced registered h*=12 four-section original.",
  "domain": "Obstruction to a coverage proof by reselection using this exact existing cap menu.",
  "ports": "Physical side names, one left single and whole same-side pairs.",
  "resources": "Exact seven-key residual and normalization.",
  "output": "Every core allocation within the current role geometry needs one of four unsupported cap keys.",
  "exclusion": "No cap-infeasibility, nongracefulness or alternate construction claim.",
  "dependencies": [
    "K-D253-ADAPTIVE-BRIDGE",
    "K-D254-DONOR-EXTENSION"
  ],
  "compatibility": [],
  "primary": [
    "evidence/validation/D254_ARCHIVED_DONOR/SCIENTIFIC_CLOSEOUT.md::## Exact residual and bypass domains"
  ],
  "disposition": [
    "research/FAILED_HYPOTHESES.md::## D254 current cap menu cannot be bypassed by all core reselections",
    "research/DECISIONS.md::## D254 Director acceptance of partial donor and bypass results"
  ],
  "navigation": [],
  "supersedes": []
}
```
## D255 rigid selective-shell maximum-coordinate obstruction

In the translated terminal shell, the greatest projected coordinate in each lane cannot be matched by a high, whose sum is strictly smaller. A support with only positive low displacements has no legal maximal input, and a support with only negative low displacements has no legal maximal output. This excludes 15 registered supports at any width of the specified shell, including each isolated whole pair, even with asymmetric tagged allocation. The isolated-pair physical shapes receive independent adaptive bypass. Numerically scheduled no-witness cases imply no further exclusions. [Proof](D255_SIDE_SELECTIVE_SUPPLY.md) · [Physical theorem](D255_ADAPTIVE_CLOSURE.md)

```lcl-capability
{
  "schema": 1,
  "id": "K-D255-SHELL-MAXIMUM",
  "investigations": [
    "D255"
  ],
  "kind": "obstruction",
  "status": "accepted",
  "title": "Exact greatest-coordinate obstruction to rigid terminal shells",
  "aliases": [
    "isolated elevated pair",
    "sign-homogeneous low shifts",
    "two-layer shell obstruction"
  ],
  "mechanism": "Neither high orientation can touch the greatest projected coordinate, leaving a maximal input or output impossible for uniform-sign lows.",
  "input": "The exact fresh equal outer blocks of the D255 selective shell, and a registered support with low shifts of one sign.",
  "topology": "Rigid two-layer outer growth at the movable eleven-interior cap.",
  "domain": "Fifteen registered numerical supports at every width in the exact stated transport.",
  "ports": "Fresh complete tagged slots and exact projected endpoints.",
  "resources": "Signed low shifts and high complement sums on each lane.",
  "output": "Exact obstruction to that specific shell support regardless of width or projection symmetry.",
  "exclusion": "No cap-type exclusion or physical infeasibility. Independent core choices and inherited marks may bypass it.",
  "dependencies": [
    "K-D255-SELECTIVE-RELATIVE-CAP"
  ],
  "compatibility": [],
  "primary": [
    "research/D255_SIDE_SELECTIVE_SUPPLY.md::### Exact maximum-coordinate restriction"
  ],
  "disposition": [
    "research/FAILED_HYPOTHESES.md::## D255 rigid selective-shell maximum-coordinate obstruction",
    "research/DECISIONS.md::## D255 Director acceptance of complete h*=12 physical supply"
  ],
  "navigation": [],
  "supersedes": []
}
```

## D256 universal marked-five cap normalization fails

In the exact size-seven cap every complete allocation has global LU−UL=7. Σ3 needs at least three UL rows, excluding the sole-left H3=5 mark with all other interiors unit. Actual unmarked quota five and the odd H3 ray follow by the independent width-ten operand. More strongly, Σ5 needs six distinct H1 rows across both cuts, hence H1≥7 at positive odd demands. Any dense marked-five case with H1=5 is impossible in this grammar, including the forced H3-unit orientation of the sole-left depressed case. This excludes a particular sufficient growth interface and gives zero physical exclusions. Both separately frozen alternatives reached their individual effort caps without producing a witness. [Proof](D256_SIZE_SEVEN_CAP.md#dense-hard-shapes-and-the-exact-clamping-obstruction) · [Terminal](../evidence/runs/d256-size-seven-cap-001/terminal.json).

```lcl-capability
{
  "schema": 1,
  "id": "K-D256-MARKED-FIVE-OBSTRUCTION",
  "investigations": ["D256"],
  "kind": "obstruction",
  "status": "refuted",
  "title": "Universal size-seven marked-five normalization",
  "aliases": ["Sigma3 parity tally", "Sigma5 crossing bound", "dense left unit", "forced H3"],
  "mechanism": "Exact tagged lane imbalance and six forced crossing endpoints at a large uniform mark.",
  "input": "Actual size-seven cap reflected resources and uniform marked-cut semantics.",
  "topology": "Four-section terminal cap with six movable pairs and one left H3 singleton.",
  "domain": "H3 at five with all other interior demands unit; dense obligations requiring Sigma5 at H1=5.",
  "ports": "The retained S2 replacements remain in the endpoint palettes.",
  "resources": "LU/UL counts and lower/upper tagged pending resources at the proposed cut.",
  "output": "Scoped impossibility of the stated marked cuts.",
  "exclusion": "The ordinary H3-five witness is supplied. No negative conclusion on actual physical originals.",
  "dependencies": ["K-D256-SIZE-SEVEN-EXCEPTION"],
  "compatibility": [],
  "primary": ["research/D256_SIZE_SEVEN_CAP.md::## Dense hard shapes and the exact clamping obstruction"],
  "disposition": ["research/FAILED_HYPOTHESES.md::## D256 universal marked-five cap normalization fails"],
  "navigation": ["evidence/runs/d256-size-seven-cap-001/terminal.json"],
  "supersedes": []
}
```

## D257 literal mixed-shell masks alone do not cover all physical splits

The new width-2 through width-8 shell supports all contain at least one mixed base/elevated pair. Consequently they cannot by themselves supply a cap with all left names at v and all right names at w>v in the ℓ=10,j=13 split. Neither side has capacity six for a uniform cap. The retained D255 complete-pair G=6 projection solves the missing extreme side counts in the adjacent theorem. Separately a one-host projected G=1 shell is impossible among the selectable paired roles: the singleton coordinate has displacement or sum zero, while the permitted low shifts are nonzero and each G−1−k is negative. The unmarked literal one-triple downstep is valid. These are scope limits of specific mechanisms, not physical exclusions. [Matching and exact bypass](D257_RELATIVE_CAP_GROWTH.md#all-splits-in-one-adjacent-odd-alphabet).

```lcl-capability
{
  "schema": 1,
  "id": "K-D257-MIXED-SUPPORT-LIMIT",
  "investigations": ["D257"],
  "kind": "obstruction",
  "status": "refuted",
  "title": "Universal side matching from the seven mixed-shell supports alone",
  "aliases": ["pure physical side", "mixed support gap", "one-host projected shell"],
  "mechanism": "All displayed mixed supports force a heterogeneous pair, which is unavailable on side-homogeneous profiles.",
  "input": "The seven specific projected G=2..8 supports and real side capacities.",
  "topology": "Size-seven terminal cap with ell=10,j=13 homogeneous opposite sides.",
  "domain": "This literal restriction only, with a separate projected width-one arithmetic bound.",
  "ports": "Actual whole pairs and independent H3.",
  "resources": "Elevated quota count per whole pair.",
  "output": "Exact restricted side-matching obstruction and the need for a pure-pair operand.",
  "exclusion": "The retained G=6 pure-pair projection bypasses this in the adjacent theorem. No physical exclusion.",
  "dependencies": ["K-D257-RELATIVE-SIZE-SEVEN"],
  "compatibility": [],
  "primary": ["research/D257_RELATIVE_CAP_GROWTH.md::## Exact physical matching"],
  "disposition": ["research/FAILED_HYPOTHESES.md::## D257 literal mixed-shell masks alone do not cover all physical splits"],
  "navigation": [],
  "supersedes": []
}
```

## D258 restricted nine-corner source failure with unit right singles and exterior

For the exact D255 nine-corner prescription on the unit-free source at F=q+10, with q≥3 odd and all right singles and exterior unit, input q+4 forces the sole L5 row at weight q+2. Then the two largest remaining inputs q+1 and q+2 cannot use L2 because the remaining weights stop at q+1. Only one H5 remains. This disproves this specific incoming-corner claim; the independent D250 calibration patch and D247 closed-prefix solution supply the needed returning cores. No ordinary or physical negative follows. [Proof](D258_RAISED_PAIR_TWO_LEVEL.md#calibrated-small-raised-pair-rays).

```lcl-capability
{
  "schema":1,
  "id":"K-D258-NINE-CORNERS-UNIT-LIMIT",
  "investigations":["D258"],
  "kind":"obstruction",
  "status":"refuted",
  "title":"Exact nine-corner source with unit right singles and exterior",
  "aliases":["nine-corner premise","unit right side","forced residual endpoints"],
  "mechanism":"The nine fixed rows leave a constrained maximum input and too few feasible hosts at the next two inputs.",
  "input":"Exact D255 source prescription and unit free/right single/right exterior demands.",
  "topology":"Returning g=6 two-palette core, q at L2.",
  "domain":"This particular set of nine prescribed rows with q≥3, t=1 and the three right singles unit.",
  "ports":"The fixed two S2 anchors and seven other prescribed corners.",
  "resources":"Remaining literal raw input and weight slots and one L5 and H5 row.",
  "output":"Exact prescription fails; independent calibrated and closed-prefix suppliers cover the necessary diagonal domain.",
  "exclusion":"No physical exclusion or failure of arbitrary returning cores.",
  "dependencies":["D255","K-D258-INDEPENDENT-RAISED-PAIR"],
  "compatibility":[],
  "primary":["research/D258_RAISED_PAIR_TWO_LEVEL.md::## Calibrated small raised-pair rays"],
  "disposition":["research/FAILED_HYPOTHESES.md::## D258 restricted nine-corner source failure with unit right singles and exterior"],
  "navigation":[],
  "supersedes":[]
}
```

## D259 exact skew-gap limitations

A pure free-host g=5 skew gap lacks any possible lowest lower output because every lower-target shift is +1 or +2. The particular even unit-reservoir A attempt would need two distinct shifts −3 at half-width four, which has only one such endpoint pair. Neither mechanism obstruction excludes the core demands: A has an exact different cut and B an independent high-hole construction. The three explicit g=5 seed families do not cover, for example, twenty-three quotas separated by at least four, because there is no equal or difference-two high pair for the stated menu. This is a selector boundary, not a physical exclusion. [Proof](D259_SMALL_RETURN_BYPASS.md).

## D260 guarded-menu limits

The high block needs the stated spare positions for its explicit offsets. The sorted H2 exchange at reserve D=4 rejects a support containing both −3 and +2, under its particular sufficient rule. The alternate hole minimum is H4+4 before any low conversions. None is a necessity statement about an arbitrary returning core. The uniform free-13 example with right singles 13 and left single one lies outside these bank guards and the retained G8 baseline route. No physical exclusion was proved. [Proof](D260_INDEPENDENT_H2_BANK.md).

## D261 exact finite-width exceptional pattern failure

The genuine width-nine unit pattern with dominant L1 has a path from M−1 to M−6 at designated L4, whose output one requires input two. This fixed pattern forces M=8; larger widths require a different pattern. The first fixed attempt preserved this exact adverse result and its evidence. No target infeasibility follows. [Failure and reviewed repair](../evidence/validation/D261_EXCEPTIONAL_BASIS/FAILED_ATTEMPT.md) · [Proof](D261_EXCEPTIONAL_COORDINATE_BASIS.md).

## D262 exceptional-ray formula limits

The t=1 formula collides at N=5,6,7. The modified t=3 formula collides at N=6,7,9,10, while N=8 is valid and N≥11 is a ray. Separate literal certificates and an alternate ray supply all seven formerly uncovered keys. These collisions concern only the displayed formula. [Proof](D262_COMMON_SEVEN_CORE.md).

## D263 exact balanced packing boundaries

An odd number of opposite ±2 requests with no ±1 requests cannot use the mixed four-shift block. An insufficient half-reserve rejects the sorted −3 suffix under the stated interface. Both are predicate controls and carry no exclusion for a returning core or named original. [Proof](D263_BALANCED_PAIR_AND_LARGE_LEFT.md).

## D264 fixed right-reservation limitation

At (18,5), a fixed choice of three right singles can leave a mixed binary right pair. If the thirteen left residual names have binary counts 6 and 7, each level then supplies only three homogeneous pairs. The homogeneous four-pair fallback requires adapting the actual names: with all five rights binary, first set aside an equal pair, then use the remaining supplied multiset as singles. This failure of a fixed placement supplies no physical exclusion. [D264 physical selection](D264_WEIGHTED_EXTERIOR_AND_SMALL_RIGHT.md#physical-use).

## D265 closed-prefix and terminal-cut restrictions

The F11 mixed seed has a valid shared skew but its outer three columns cross into the middle, so it cannot directly accept the closed-prefix lift. The e=1 supplier at u≥5 uses a different, closed common seed and a single L3 identity column. The width-six terminal 333 completion is used only after finishing the exterior; its exact rows need not renew a skew. These are scoped interface limits with positive alternate suppliers. [Proof](D265_ADJACENT_FIVE_SMALL_RIGHT.md).

## D266 restricted shared-skew negatives and selective mark guard

For unit free/right/exterior, shared H4 skews fail at q=3 and the six q≥9 values in the 190-key registry. Exact proofs use lower-lane moment and resource collisions. D262 supplies these unit-right exterior demands by another route. A selective L1 mark requires eight L1 rows and at least five high rows; unit free/right quotas cannot meet the latter condition. There are no physical exclusions. [D266 proof](D266_BOUNDED_FREE_PHYSICAL_CLOSURE.md).

## D267 exact parity-block interface limits

The rigid four-column block adding once to each fresh host cannot return at S2 or S−1. After the extreme-offset and zero-offset rows, the remaining two positions per lane cannot realize the required displacement of magnitude two. The odd-minus-one donor for AAAB also retains the n=5 D230 anchor collision. A repaired even P2 supplies AAAB directly. These are scoped route exclusions with no packet key left unresolved and no physical exclusion. [Proof](D267_EVEN_RETURNING_PACKETS.md#2-parity-blocks-and-direct-adjacent-suppliers).

```lcl-capability
{
  "schema":1,"id":"K-D267-RIGID-PARITY-BLOCK-LIMIT","investigations":["D267"],"kind":"obstruction","status":"refuted",
  "title":"Four-column unit parity block does not return at S2 or S−1",
  "aliases":["parity insertion obstruction","rigid unit increments","paired slot displacement"],
  "mechanism":"Extreme output occupancy and zero-shift forced rows leave no two-step displacement.",
  "input":"Same-state reflected insertion with four columns and exactly one row per ordinary host.",
  "topology":"Fixed returning packet splice at S2 or S−1 in the D234 uniform band.",
  "domain":"Only the rigid returning local block at those states.",
  "ports":"Each of the eight ordinary host tags, with earlier rows fixed and the old suffix translated.",
  "resources":"Two full tagged input columns per coordinate and exact shifted output intervals.",
  "output":"The stated local block is impossible; exact S0 and S1 alternatives exist.",
  "exclusion":"No exclusion for a different transport, independent packet supply or ordinary gracefulness.",
  "dependencies":["D234","K-D267-ADAPTIVE-EVEN-RETURN"],"compatibility":[],
  "primary":["research/D267_EVEN_RETURNING_PACKETS.md::## 2. Parity blocks and direct adjacent suppliers"],
  "disposition":["research/FAILED_HYPOTHESES.md::## D267 exact parity-block interface limits"],
  "navigation":[],"supersedes":[]
}
```

## D268 restricted exchange parity and global-skew failures

With the imbalance-three exchange band, the two same-side homogeneous exceptions in the proof exhaust necessary parity failure. Changing the signs of the exchange without changing the specified band/side architecture leaves both obstructions. The individually preserving imbalance-one skeleton passes parity in both cases and has a different allocation equation. The standard x=3 mark fails the prescribed odd-height even-left-flank cases, while x=2 passes parity. The independent hard-original positives are ordinary. In the two stated g=6 unit-other types with exterior L4, the exact normalized moment forbids even exterior and the all-row global skew would require an odd shift with even high count. Odd exterior is positively supplied by exceptional rays. [Proof](D268_PARITY_ADAPTIVE_RECONSTRUCTION.md).

```lcl-capability
{
  "schema":1,"id":"K-D268-EXCHANGE-PARITY-EXCEPTIONS","investigations":["D268"],"kind":"obstruction","status":"refuted",
  "title":"Two parity obstructions to the fixed exchange-band architecture",
  "aliases":["homogeneous-side exception","even flank mark failure","exchange signs"],
  "mechanism":"Even-center parity moment invariant under every allowed exterior exchange sign.",
  "input":"Extreme roots with whole complementary pairs and all three unpaired lows on the odd-size side.",
  "topology":"Registered positive four-section exchange skeleton.",
  "domain":"Exactly the two homogeneous parity-count classes of the canonical exchange menu.",
  "ports":"Both actual flanks and spine-end labels in the joint exchange.",
  "resources":"Imbalance-three contiguous terminal bands.",
  "output":"Restricted necessary-parity failure and a second skeleton passing that moment.",
  "exclusion":"No ordinary infeasibility or allocation claim for alternate bands.",
  "dependencies":["K-D268-ADAPTIVE-PARITY-SKELETON"],"compatibility":[],
  "primary":["research/D268_PARITY_ADAPTIVE_RECONSTRUCTION.md::## 2. Exact necessary parity classification"],
  "disposition":["research/FAILED_HYPOTHESES.md::## D268 restricted exchange parity and global-skew failures"],
  "navigation":[],"supersedes":[]
}
```


## D269 parity admission does not imply alternating order supply

**Director-accepted restricted refutation.** In the B exception at j=3, all high departures in a single interval have even jumps. Low offsets therefore stay odd starting from L1, and compulsory odd-demand L_(2y) at an even offset cannot appear in either phase. This applies to every permitted preservation mark and all magnitudes of the stated parity. A2 and B1 also fail the order grammar at their minima for the separate proved step constraints. D269's ordinary alternatives include the exact B2 positive, so these failures are restricted to the grammar. [Proof](D269_PARITY_ADAPTIVE_TRANSFER_ORDERS.md#4-consequential-restricted-obstruction).

```lcl-capability
{
  "schema":1,"id":"K-D269-ALTERNATING-ORDER-OBSTRUCTION","investigations":["D269"],"kind":"obstruction","status":"refuted",
  "title":"All-magnitude obstruction to a once-only alternating order",
  "aliases":["offset parity invariant","odd final singleton","B exception","order obstruction"],
  "mechanism":"All even highs preserve low-offset parity before a split; an odd compulsory even-offset low is then inaccessible.",
  "input":"Any legal preservation marking for the B exception at right count three.",
  "topology":"Once-only alternating low/high order from L1, with optional equal-interval even suffix.",
  "domain":"Every positive magnitude of the prescribed parity, at every eligible even height; additional scoped minimum cases in the proof.",
  "ports":"L_(2y) is an actual right singleton and has odd quota.",
  "resources":"Signed cross-sums and independent terminal label/difference inventories.",
  "output":"Refutes order admission as a universal consequence of skeleton parity admission.",
  "exclusion":"No ordinary nongracefulness, arbitrary allocation exclusion or returning infeasibility follows.",
  "dependencies":["K-D269-TRANSFER-ORDERS"],"compatibility":[],
  "primary":["research/D269_PARITY_ADAPTIVE_TRANSFER_ORDERS.md::## 4. Consequential restricted obstruction"],
  "disposition":["research/FAILED_HYPOTHESES.md::## D269 parity admission does not imply alternating order supply"],
  "navigation":["evidence/validation/D269_TRANSFER_ORDERS/repair-003/science-001/B2-raw.json"],"supersedes":[]
}
```

## D270 fixed-role moment and uniform transport obstructions

**Director-accepted restricted findings.** The necessary distinct-high-input moment bounds A2 at its specified L14 placement by u≤4; lawful placement ordering removes that particular moment violation. The all-unit preservation role roster likewise fails the bound, and an active extreme exchange low cannot always grow alone. Odd cap total is incompatible with the uniform old-row translation, and the direct preservation offset shift does not carry doubled marks. No ordinary exclusion follows.

```lcl-capability
{
  "schema":1,"id":"K-D270-MOMENT-TRANSPORT-OBSTRUCTIONS","investigations":["D270"],"kind":"obstruction","status":"refuted",
  "title":"Moment obstructions to fixed-role rays and uniform cap transport",
  "aliases":["A2 L14 moment","odd cap total","doubled preservation marks","extreme exchange low"],
  "mechanism":"Exact high-input first moment and rank bound; low difference and high sum force a fixed translation.",
  "input":"Actual numerical role assignment or the stated uniform translation.",
  "topology":"Fixed D268/D269 preservation or exchange bands and prescribed cap geometry.",
  "domain":"Specific role rays, all-unit preservation and odd fresh totals for uniform carry.",
  "ports":"No changes to actual quotas, placement or designated anchors within each asserted obstruction.",
  "resources":"Both input and weight palettes and the exact high sum.",
  "output":"Discriminating necessary bounds and scoped transport failures.",
  "exclusion":"The named original may use a different allocation or reconstruction.",
  "dependencies":["K-D270-REFLECTED-MAGNITUDE-BASES"],"compatibility":[],
  "primary":["research/D270_GENERAL_REFLECTED_ALLOCATION.md::## 4. Moment bounds and actual adaptive selection","research/D270_GENERAL_REFLECTED_ALLOCATION.md::## 5. Exact compatible predicates and reconstruction"],
  "disposition":["research/FAILED_HYPOTHESES.md::## D270 fixed-role moment and uniform transport obstructions"],
  "navigation":[],"supersedes":[]
}
```

## D271 local and compatible restrictions

A block with odd total, odd high parity or odd signed-displacement moment cannot be a closed normalized two-lane permutation. The full binary basis proves the converse as an aggregate across supplied marks, not at any one prescribed state. The canonical cap needs its three fresh parities; small incoming widths may admit exceptional LU lows with the separately derived parity adjustment. Odd fresh total retains its rigid-transport obstruction. A failed compatible selector leaves ordinary alternatives, including the unconditional direct dense theorem. [Exact argument](D271_PARITY_COMPLETE_LOCAL_SHELLS.md#4-compatible-dense-sources-and-caps).

## D272 limits of support-only shells and local recipes

The Director accepts the restricted obstructions and retains their ordinary-scope limits. [Disposition](../evidence/validation/D273_SHARED_ROW_PARITY/D272_ACCEPTANCE.md).

Strictly positive supporting shifts give no preimage of the first upper output in a nonempty generic closed block starting at S0. A sufficiently long run of sparse lows removes every available neutral for the corresponding bounded-width single-sparse-low swap. Deleting supporting roles can also eliminate visiting marks or reduce the binary generator span. These are scoped constraints on the declared mechanisms, with no ordinary physical exclusion. A sparse neutral flank in one preservation marking can instead be handled by independently selecting a different mark in the proved domain. [Exact conditions](D272_SUPPORT_SEPARATED_ALLOCATION.md#1-exact-block-insertion-and-support-budget).

## D273 parity does not ensure collision-free simultaneous transfers

**Director-accepted restricted obstruction.** Odd shared sums supply at most h distinct output slots. A fixed exchange placement with all h+1 active lows of quota two, and exactly one quota-two high in either component whose low count is odd, passes the odd-width moment but needs at least h+1 distinct shared outputs. This rules out every simultaneous shared-row parity correction at that fixed placement. Other marks, placements and ordinary constructions remain separate. [Proof](D273_SIMULTANEOUS_SHARED_ROW_PARITY.md#2-simultaneous-compatibility-and-selection) · [Acceptance](../evidence/validation/D274_JOINT_ROW_PARITY/D273_ACCEPTANCE.md).

## D274 separate component selectors can collide

**Director-accepted restricted obstruction.** At the C marking, parity-admitted even demands at L2,H1,L3,H2 force two colliding inputs under the prescribed endpoint-pairing and at-most-two-shared-edges-per-component rule. Choosing L2,H3,L3,H2 instead forces an output collision. Neither argument rules out longer paths, alternative placements, or ordinary gracefulness. The D273 singleton obstruction at C itself is retained with a constructive joint two-row bypass. [Proof](D274_JOINT_ROW_PARITY.md#2-abstract-correction-with-at-most-four-shared-rows)

```lcl-capability
{
  "schema":1,"id":"K-D274-COMPONENT-COLLISIONS","investigations":["D274"],"kind":"obstruction","status":"refuted",
  "title":"Cross-component collisions despite separate abstract correction",
  "aliases":["per-component singleton bound","input collision","output collision"],
  "mechanism":"Opposite-type parity leftovers force one direct shared edge per component under the local edge cap. Their raw diagonals coincide.",
  "input":"The two specified four-even-role sets at the h=10 C marking.",
  "topology":"Fixed D268 exchange placement and at most two shared edges per component.",
  "domain":"Restricted collision obstruction for the stated decomposition.",
  "ports":"Shared rows in both shifted-index parity components.",
  "resources":"One raw input or one raw output requested twice.",
  "output":"Exact obstruction to this separate-component selection rule.",
  "exclusion":"Alternative paths, placements and ordinary solutions remain available questions.",
  "dependencies":["K-D274-JOINT-PARITY-CORRECTION"],"compatibility":[],
  "primary":["research/D274_JOINT_ROW_PARITY.md::## 2. Abstract correction with at most four shared rows"],
  "disposition":["research/FAILED_HYPOTHESES.md::## D274 separate component selectors can collide"],
  "navigation":[],"supersedes":[]
}
```

## D275 short packet cut and fixed-placement restrictions

**Director-accepted restricted dispositions.** Exactly 96 of the 208 marked first-growth predicates lack a required scheduled slot at every uniform cut. Dual exact enumeration additionally exhausts 17 marked predicates and the unmarked `21212121` minimum. The physical OE OE OE OE type has other constructive placements. These are neither unrestricted ordinary negatives nor failures of every returning architecture.

```lcl-capability
{
  "schema":1,"id":"K-D275-EXACT-SHORT-RESTRICTIONS","investigations":["D275"],"kind":"obstruction","status":"refuted",
  "title":"Restricted short-cut and ordered packet failures",
  "aliases":["96 absent masks","21212121","17 marked exhausted"],
  "mechanism":"Exact scheduled-slot obstruction or independently corroborated row-cover exhaustion.",
  "input":"The exact frozen 234-key slice with fixed canonical ordered quotas and requested marks.",
  "topology":"Canonical width-four S2 packets, short-width cuts and both indexed anchors.",
  "domain":"The recorded fixed placement and mark predicates alone.",
  "ports":"Both tagged alphabets with exact inherited replacements and fresh designations.",
  "resources":"Actual short cut masks and two exhaustive search orders without state merging.",
  "output":"114 exact scoped restrictions and zero ordinary exclusions.",
  "exclusion":"Other placements of a physical type and other unmarked or compatible architectures remain separate.",
  "dependencies":["K-D275-DENSE-MIXED-RETURN"],"compatibility":[],
  "primary":["research/D275_MIXED_RETURNING_PACKETS.md::### Exact slice dispositions"],
  "disposition":["research/FAILED_HYPOTHESES.md::## D275 short packet cut and fixed-placement restrictions"],
  "navigation":["handoffs/CODEX-20261130-d275-mixed-packets.md"],"supersedes":[]
}
```

## D276 wholly absent joint-marked clamped representatives

**Director accepted the restricted obstruction.** Four of the 217 physical patterns have no canonical joint-cut placement, across exactly 64 ordered registrations. At n=8 both available equal-parity state pairs fail the exact nested-prefix criterion. The independent alternate magnitude suppliers supply all four actual patterns. The 42 ordered primary-only attempts bypassed by other positives remain uncorroborated and are not adopted negatives.

```lcl-capability
{
  "schema":1,"id":"K-D276-FOUR-STRUCTURAL-JOINT-CUT-FAILURES","investigations":["D276"],"kind":"obstruction","status":"refuted",
  "title":"Four physical words have no jointly marked clamped placement",
  "aliases":["nested prefix masks","64 ordered exclusions","n8 two offsets"],
  "mechanism":"Complete structural cut compatibility and fixed parity of the marked offsets.",
  "input":"The four specified depressed OO EE OE OE words at n=8.",
  "topology":"Canonical post-anchor palettes and prescribed joint marks.",
  "domain":"The simultaneous-mark clamp route only.",
  "ports":"Actual tagged lower and upper prefixes, required host-offset cut states.",
  "resources":"Exact short mask intervals and nested prefix containment.",
  "output":"Four physical marked-route exclusions, all separately bypassed by constructive magnitude supply.",
  "exclusion":"No physical supplier exclusion, ordinary negative or adopted primary-only negative.",
  "dependencies":["K-D275-EXACT-SHORT-RESTRICTIONS"],"compatibility":[],
  "primary":["research/D276_ADAPTIVE_MIXED_PACKET_MAGNITUDES.md::## 2. Exact simultaneous-prefix criterion and cut exclusions","research/D276_ADAPTIVE_MIXED_PACKET_MAGNITUDES.md::## 4. Exact alternate supply for the four excluded physical words"],
  "disposition":["research/FAILED_HYPOTHESES.md::## D276 wholly absent joint-marked clamped representatives"],
  "navigation":["evidence/validation/D277_PARITY_FLEXIBLE_EXTERIOR/D276_ACCEPTANCE.md","handoffs/CODEX-20261130-d276-adaptive-mixed-packets.md"],"supersedes":[]
}
```

## D277 parity-sensitive shared continuation and rigid fresh pin

**Director accepted the exact restrictions.** Odd raw skew growth preserves the row equations and both designations, while the same shared sum and skew difference cannot both hold afterward. At n=a+1, positive width-a affine carry sends old weight zero to one and blocks a new designated L4(2,1). The latter retains the n=5 width-four obstruction without restricting terminal caps.

```lcl-capability
{
  "schema": 1,
  "investigations": [
    "D277"
  ],
  "status": "refuted",
  "compatibility": [],
  "disposition": [
    "research/FAILED_HYPOTHESES.md::## D277 parity-sensitive shared continuation and rigid fresh pin"
  ],
  "navigation": [
    "evidence/validation/D278_TERMINAL_DEFECT_ABSORPTION/D277_ACCEPTANCE.md",
    "handoffs/CODEX-20261130-d277-parity-flexible-exterior.md"
  ],
  "supersedes": [],
  "id": "K-D277-SHARED-SUM-AND-RIGID-ANCHOR-RESTRICTIONS",
  "kind": "obstruction",
  "title": "Odd-gap shared equality and rigid fresh-anchor obstructions",
  "aliases": [
    "odd shared parity",
    "n=a+1",
    "old weight zero",
    "scoped affine return"
  ],
  "mechanism": "Parity of sum versus difference, and exact occupied weight one.",
  "input": "Fixed shared skew difference after odd growth, or a rigid width-a affine return with fresh L4 designation and n=a+1.",
  "topology": "Restricted sufficient returning/allocation architecture.",
  "domain": "Fixed shared continuation, and the specified rigid return with a≥4.",
  "ports": "Both designated S2 indices and the new lower-anchor weight.",
  "resources": "Actual old and new input and output palettes.",
  "output": "Exact restricted exclusion.",
  "exclusion": "No cap, alternate return or ordinary negative.",
  "dependencies": [],
  "primary": [
    "research/D277_PARITY_FLEXIBLE_EXTERIOR.md::## 1. Skew insertion and its exact limits",
    "research/D277_PARITY_FLEXIBLE_EXTERIOR.md::## 6. Exact simplified defect grouping"
  ]
}
```

## D278 clipped lower moment and exact canonical sparse complement

**Director accepted the restricted scope.** Four unit high demands imply X_LL≤1. Standard even flank with other even low Q≥4 and six other unit demands fails even without marks. Alternate even flank with six other unit demands requires p≤Q+4, attained by exact separate operands. Thus Q≥4, p≥Q+6 excludes both compared canonical cap views, including a frozen matched named graph. Fourteen other ordered marked predicates were independently exhausted at their exact scope.

```lcl-capability
{
  "schema": 1,
  "investigations": [
    "D278"
  ],
  "status": "refuted",
  "compatibility": [],
  "disposition": [
    "research/FAILED_HYPOTHESES.md::## D278 clipped lower moment and exact canonical sparse complement"
  ],
  "navigation": [
    "evidence/validation/D279_TWO_AXIS_SKEW/D278_ACCEPTANCE.md",
    "handoffs/CODEX-20261130-d278-terminal-defect-absorption.md"
  ],
  "supersedes": [],
  "id": "K-D278-CLIPPED-LOWER-MOMENT-OBSTRUCTION",
  "kind": "obstruction",
  "title": "Canonical clipped lower moment and marked residuals",
  "aliases": [
    "two-view sparse obstruction",
    "four unit highs",
    "exact restricted cap exclusions"
  ],
  "mechanism": "Sum of lower cut imbalances bounds all tagged LL drift; separate high inventory and exact dual traversal of registered joint-mark filters.",
  "input": "Canonical cap with four unit highs, or a declared fixed normalized marked predicate.",
  "topology": "Exact two-tag width-four final cap at an eligible exchange view.",
  "domain": "Specific six-unit sparse views, general moment inequality, and the retained marked ordered exclusions.",
  "ports": "Actual two inherited replacements and given cap parity roles.",
  "resources": "Strict lower prefixes and isolated lower weight; both tagged palettes for finite predicates.",
  "output": "Precise scoped canonical or marked exclusion.",
  "exclusion": "No ordinary negative, no exclusion of other markings, width classes or independently supplied interfaces.",
  "dependencies": [],
  "primary": [
    "research/D278_PARITY_ADAPTIVE_TERMINAL_CAP.md::## 2. A sharp sparse obstruction and quantified suppliers",
    "research/D278_PARITY_ADAPTIVE_TERMINAL_CAP.md::## 5. Bounded positive closure and remaining scope"
  ]
}
```

## D279 restricted source-skew failures

At the alternate unit source \(F=11,(I,W)=(4,6)\), the active L8 has no legal resource slot. The standard unit \((4,4)\) pinned cut forces a weight-zero collision between L6 and H5. Across the exact frozen source registry, 460 marked predicates fail analytic conditions and three additional standard predicates were independently exhausted. The findings concern the stated source rosters, indexed pins and exact cuts. D278's residual arms and all ordinary feasibility questions outside those interfaces retain their scopes. [Proof](D279_PARITY_CHANGING_SKEW.md) · [Complete dispositions](../evidence/validation/D279_TWO_AXIS_SKEW/release-001/science-001/coverage.json).

## D280 exact bounded carry exclusions

At standard t=1, radius zero leaves exactly two total-nine carry patterns, and neither supports a returned one-rise vector with both new pins. Radius one supplies positives in that slice. Across the four exact radius-one source rosters, 100 vectors fail necessary moment or pin tests and 32 eligible predicates were jointly exhausted. All twelve eligible total-seven rows belong to that restricted exhaustion. Wider symbolic caps can deliberately contain a real direct leaf. These are scoped failures of the marked interface. [Proof](D280_SIGNED_ROUNDING_TRANSPORT.md) · [Dispositions](../evidence/validation/D280_SIGNED_ROUNDING/release-003/science-001/coverage.json).

## D281 singleton support obstruction

Deleting all zero-column tokens in a subdivided k-arm star preserves both surviving orders. At k≥3 the compressed root-zero star has a branch of label two with no rank-compatible single insertion, so the full independent singleton-token menu is impossible. The seven-vertex named star has three incomparable singleton maxima, with all three pure pairs jointly exhausted. Ordinary and coupled growth remain compatible with these restrictions. Across the fixed study 74 masks were jointly exhausted and one analytically excluded. [Proof and exact scope](D281_SIBLING_KERNEL_INFLATION.md) · [Dispositions](../evidence/validation/D281_SIBLING_INFLATION/release-002/science-001/MASKS.json).

## D282 universal single-slot supply with changing orders

For a subdivided star with at least three arms, choose even growth superincreasing above the largest rank discrepancy. The bounded integer coefficients must all vanish, so any one-slot layout for these widths would give a graceful unit seed and all-zero independent columns. D281 excludes that seed. The obstruction survives varying vertex ranks and arbitrary edge-block order. It leaves coupled, multiblock and ordinary labelings available. D281's 74 restricted exhaustions and one analytical exclusion remain unchanged. [Proof](D282_WEIGHTED_BLOCK_RECONSTRUCTION.md#3-one-slot-obstruction-and-exact-alternatives).

The Director accepted this exact D282 one-slot obstruction. [Separate disposition](../evidence/validation/D283_AFFINE_ATTACHMENTS/D282_ACCEPTANCE.md).

## D283 fixed archived orders and renewable-port limits

With a translated contiguous old band the stipulated extreme spine return can fail for a new positive section, and a nonextreme A host cannot use that architecture for \(m\ge q\). Single-gap insertion of a connected component of order at least two forces a complete old crossing cut. These are conditional placement obstructions. The bounded dual traversal jointly exhausts 44 representative chambers at their exact frozen old programs and added slot menu, transferring to 150 actual named chambers. Two-gap constructions and changed old programs have separate positively supplied domains. [Proof](D283_AFFINE_STRUCTURE_ATTACHMENT.md) · [Exact dispositions](../evidence/validation/D283_AFFINE_ATTACHMENTS/release-001/science-001/DISPOSITIONS.json).

The Director accepted these exact D283 restrictions. The translated-band extreme return obstruction retains the extreme old host and m ≥ q+2, q ≥ 1 premises. [Separate disposition](../evidence/validation/D284_DORMANT_BANKS/D283_ACCEPTANCE.md).

## D284 pair projection conflicts and zero-residual star obstruction

Two unrelated locally valid single banks need not satisfy a foreign coefficient. Exact shared-gap compatibility and globally acyclic comparisons suffice for coherent projections. On a bare star with all arms active and at least three arms, the rank-one and intermediate-rank banks cannot coexist under either allowed bank shape. This excludes universal parity-zero residual reconstruction through this architecture. Proper selected nested banks and other retained cores have separate positive domains. The 44 D283 old-order negatives are bypassed by actual new programs, without altering their scope. [Proof](D284_DORMANT_BANK_COMPATIBILITY.md).

The Director accepted these exact D284 restrictions and the independent adaptive bypass of the bounded D283 residual. [Separate disposition](../evidence/validation/D285_STRUCTURAL_PACKETS/D284_ACCEPTANCE.md).

## D285 homogeneous repeatability and pair-only selection

**Director accepted at exact hereditary scope.** No single-center positive-quota arm repeats as one coherent homogeneous packet type on a fixed core. S/UU also fails for the singleton core and two unit arms, despite its separate ordinary supplier at every repeat count. Actual compatible all-above pairs with quotas 12, 4 and 2 force a precedence cycle. Both traversals exhaust the additional 14 registered homogeneous predicates at the stated cores, slot split and growth menu. These scopes exclude neither different reconstruction architectures nor ordinary gracefulness. [Proof](D285_STRUCTURAL_PACKET_REPEATABILITY.md) · [Dispositions](../evidence/validation/D285_STRUCTURAL_PACKETS/release-003/science-001/DISPOSITIONS.json) · [Acceptance](../evidence/validation/D286_RANK_PROGRAMS/D285_ACCEPTANCE.md).

## D286 fixed homogeneous singleton-core independent magnitudes

**Director accepted at exact scope.** With a nonextreme singleton root, maximum differences force all labels on one side of the root to be leaves of one actual center. Two identical positive packets violate that ownership. For an extreme root and two arms, an independently growing counterpart can exceed the quota of a prescribed maximum center, which the spectrum forbids. EE, EO and OO are therefore analytically excluded for one fixed positive-slot homogeneous rank program. Shared fixed quotas and ordinary gracefulness have separate suppliers. [Proof](D286_NONHEREDITARY_RANK_PROGRAMS.md#6-all-three-singleton-core-discriminators-close-symbolically) · [Dispositions](../evidence/validation/D286_RANK_PROGRAMS/DISPOSITIONS.json) · [Acceptance](../evidence/validation/D287_WHOLE_SPINE/D286_ACCEPTANCE.md).

## D287 literal B fixed-class repetition

**Director accepted at exact scope.** Equal-magnitude BB forces three disjoint cuts in the literal local B order. This excludes every at-most-three-class registered A/B program. Even more classes cannot resolve BB for all independent magnitudes with that same literal B order and fixed homogeneous class program. A separate alternate B can initialize arbitrary A tails. A noninitial B in that alternate two-band layout has a literal connector/terminal collision. These scopes leave ordinary and other adaptive supply separate. [Proof](D287_WHOLE_SPINE_RANK_GRAMMARS.md#6-exact-exclusion-of-the-literal-b-order) · [Dispositions](../evidence/validation/D287_WHOLE_SPINE/DISPOSITIONS.json) · [Acceptance](../evidence/validation/D288_PAIRED_REDUCTION/D287_ACCEPTANCE.md).

## D288 quotient-star obstruction and fixed-mate failure

**Director accepted at exact scope.** The universal paired-caterpillar supplier fails already on actual quotient stars with one sibling extra and a number of edges divisible by three. The star hub must have auxiliary index zero or the maximum, and neither matches the singleton odd-inventory condition in that residue. These originals are explicitly ordinary graceful. Independently, every graceful auxiliary of the declared `[[3,3],[]]` pairing fails fixed mates, while the supplied free permutation succeeds. The analogous opposite-pool `[[3],[3]]` pairing collapses free mates to fixed and is excluded in that exact architecture. P1–P7 have no scientific outcomes. [Proof](D288_PAIRED_STRUCTURAL_REDUCTION.md) · [Exact dispositions](../evidence/validation/D288_PAIRED_REDUCTION/DISPOSITIONS.json) · [Acceptance](../evidence/validation/D289_RECURSIVE_PAIRING/D288_ACCEPTANCE.md).

## D289 exact common-index and renewal limitations

**Director accepted at exact scope.** On the prescribed internal-sibling log for `[[2p,2q,0]]` with p,q positive, every common graceful star quotient fails even after all eligible odd original leaf releases. Split supply is established when the half-quotas have the same parity. A separate one-arm rooted family shows that even a complete fixed even-lane inventory can force failure of all odd leaf placements, with its exact half-label parity criterion. A frozen translated or complemented interval cannot add an odd-order genuine path under its stated parity condition. These are reconstruction restrictions. D288's opposite-pool exclusion and unvisited scientific profiles retain scope. [Proof](D289_RECURSIVE_PAIRING_SPLIT_INDEX.md) · [Dispositions](../evidence/validation/D289_RECURSIVE_PAIRING/DISPOSITIONS.json) · [Acceptance](../evidence/validation/D290_ADAPTIVE_PHASE/D289_ACCEPTANCE.md).

## D290 graceful labels need not realize a recursive phase

**Director accepted at exact scope.** The displayed alpha graceful P6 labeling has an opposite edge on an even/even cut, and all eligible roots reject it. The same actual original independently supplies a compatible alternating-extreme witness. The bounded registry has no original-level phase obstruction. Prior D288 and D289 restrictions and accepted dispositions keep their exact scopes. [Proof](D290_ADAPTIVE_RECURSIVE_PHASE.md) · [Raw dispositions](../evidence/validation/D290_ADAPTIVE_PHASE/science-release-001/science-001/RAW_DISPOSITIONS.json) · [Acceptance](../evidence/validation/D291_LANE_GAPS/D290_ACCEPTANCE.md).

## D291 gap failure of particular compatible labelings

**Director accepted at exact scope.** P4 with the specified gaps repeats an odd weight. The demonstrated compatible corona lift of quotient labels (1,4,0,2,3) fails every first gap retraction of that labeling. Its actual original is supplied by the constructive quotient sweep. The 27 residual original predicates all supplied, so there is no original-level exclusion. [Proof](D291_ADAPTIVE_PARITY_LANE_GAPS.md) · [Dispositions](../evidence/validation/D291_LANE_GAPS/DISPOSITIONS.json) · [Acceptance](../evidence/validation/D292_WIDTH_RENEWAL/D291_ACCEPTANCE.md).

## D292 universal fixed all-parent parity-lane renewal

**Director rejected the universal fixed architecture.** Every even corona star with a core of order at least four has an obstructed marked parent in every eligible-root compatible labeling. This unit obstruction also permits lane reflections. Every odd subdivided star with at least three arms excludes the fixed unreflected program. The order-seven case needs both inventories and has a direct odd collision. Both families have independent ordinary labels and complete gap histories. Four frozen predicates are excluded by proof, with 37 unvisited. Universal adaptive magnitude reconstruction remains open. [Proof](D292_ARBITRARY_WIDTH_RENEWAL.md#4-two-all-seed-obstruction-families) · [Dispositions](../evidence/validation/D292_WIDTH_RENEWAL/DISPOSITIONS.json). [Acceptance](../evidence/validation/D293_COMPACT_SPECTRUM/D292_ACCEPTANCE.md).

## D293 fixed low-spectrum core and fixed-magnitude repair

**Director accepted at exact scope.** A contiguous core with its full low spectrum and at least two pendant parents cannot complete gracefully while preserving that core palette and spectrum. The actual largest edge fixes the interval orientation and the pendant sums contradict it. Every compact double star also excludes any repair preserving all actual edge magnitudes, independent of the cap. The last and penultimate parent path-sum condition extends that fixed-magnitude obstruction. A legal two-cut exchange succeeds for each double star. No exact general bounded-reachability exclusion was reached in the registered release. [Proof](D293_COMPACT_EXACT_SPECTRUM.md). [Acceptance](../evidence/validation/D294_CORE_SPECTRUM/D293_ACCEPTANCE.md).

## D294 coarse selectors and fixed endpoint limitations

**Director accepted at exact scope.** The three-host caterpillar family of §2 passes presence of options and coarse parity and residue orbit totals but fails the exact components. A uniform-quota ordinary endpoint construction with q≥2 and core order≥3 has two incompatible wholly high intervals, excluding every bank order for the supplied endpoint. The unit corona of a star core also has independently supplied endpoints with valid banks but no compatible source order. These exclusions concern their stated fixed data. The dense primary negative lacks completed independent corroboration and stays INCOMPLETE. [Proof](D294_CORE_SPECTRUM_EXCHANGE.md). [Acceptance](../evidence/validation/D295_RESIDUE_LAYERS/D294_ACCEPTANCE.md).

## D295 dense core-only progression and weighted parity

**Director accepted at exact scope.** Every positive four-multiple path core with endpoint quotas Q−1,1 and Q≥s excludes every proper core-only stride, including its unique possible tail choices. Each such original is an ordinary graceful caterpillar with a retained rare-end leaf and a stride-one append construction. Wider proper bases cannot fit when Q=s. Separately an even nonzero rank with support restricted to it and zero can require even multiplicity despite satisfying weighted parity. These exact architecture limits close the conditional investigation and leave six registered cases unvisited. [Proof](D295_RESIDUE_LAYER_INFLATION.md) · [Dispositions](../evidence/validation/D295_RESIDUE_LAYERS/DISPOSITIONS.json). [Acceptance](../evidence/validation/D296_AFFINE_STRIPS/D295_ACCEPTANCE.md).

## D296 forced conflicts on registered shifted templates

**Director accepted at exact scope.** For both registered shifted placements and host sets, weights m−2 and m−d are unused and both can be assigned only to label 2. This excludes complete allocation, and thus any of the proposed pumps, at every admitted even d≥32 and literally at every integer d≥5 with the same fixed placements. No ordinary or other-template conclusion follows. The projected bandwidth bound with unchanged original modulus can also fail for nonintegral slopes. Common-denominator reparameterization restores the integral theorem. [Proof](D296_NONUNIFORM_AFFINE_STRIPS.md) · [Dispositions](../evidence/validation/D296_AFFINE_STRIPS/DISPOSITIONS.json). [Acceptance](../evidence/validation/D297_CONSISTENT_BASES/D296_ACCEPTANCE.md).

## D297 exact capacity limit for a supplied scale

If a supplied base of maximum L is to retain its chosen scaled labels in an original alphabet `[0,m]`, then `dL≤m` is necessary for that placement. The fixed adverse fixture enforces this boundary. A different base, scale or ordinary construction may succeed. All five registered compact predicates are positive, with no adopted exclusion of any compact predicate. [Proof](D297_ROOT_CONSISTENT_PARITY_BASES.md) · [Controls](../evidence/validation/D297_CONSISTENT_BASES/fixed-release-001/fixed-001/CONTROL_RESULTS.json).

## D298 prescribed port, reservoir and first-choice restrictions

On equal positive palettes zero must be adjacent to the maximum. A fixed scaled base forces its high tail at zero and the stated residual completion convention requires its actual reservoir budgets. An indexed first-fit rule using minimum available distance options fails for `12:3,4,4,6`, although the exact registered predicate is positive after changing one choice. At L=3K, K+1 requests of distance K cannot be packed because the distance graph has exactly K three-vertex paths. This fixes the repeated-distance capacity limit. The unrestricted short-distance bound at K≤floor(L/3) remains open and there is no ordinary exclusion. [Proof](D298_TWO_EXTREME_CONSISTENT_PACKING.md) · [Raw L12 evidence](../evidence/validation/D298_TWO_EXTREME_PACKING/science-release-001/science-001/L12.json).

## D299 strict marked-height and prefix-only allocation obstructions

On the actual path r–w–t with additional base leaves confined to t, the root-zero edge forces w=L and any mark strictly above half would lack its own positive weight. Half can be reached on that topology. On one sum-pair layer the ranks one and two, one request each, pass the nested prefix capacities but cannot both use their required edges. This affects the declared allocation alone. All five exact compact half-height predicates passed, with neither universal half-height question decided. [Proof](D299_MARKED_CONSISTENT_SUM_PAIRS.md) · [Fixed controls](../evidence/validation/D299_MARKED_SUM_PAIRS/fixed-release-001/fixed-001/D299_CONTROLS.json).

## D300 fixed allocation obstructions

Ranks 4 and 8 with three requests each pass all prescribed nested-prefix and subset-moment screens and fail the one-layer predicate. The independently checked Li–Liu–Yao matrix supplies rational capacity one for six colors. Four forced largest-edge cases give a complete one-layer integral exclusion. The exact fixed cell optimum is two, witnessed by the distinct C120 reconstruction plan. Neither result excludes ordinary gracefulness of its original or a different consistent base. [Proof](D300_RESERVED_LAYER.md) · [Fixed audit](../evidence/validation/D300_RESERVED_LAYER/ARCHIVE_AUDIT.json).

## D301 fixed endpoint bands and exact block-end selector limits

For the ordinary supplied P3 original with quotas (2n,0,3n), any fixed endpoint band B fails for sufficiently large n, specifically n>B²+3B+2 in the proof. The separately reviewed Development argument excludes the exact canonical sweep block-end selector on core A for all independent α,β≥2 by forced high-tail quota or missing m−2. Neither is ordinary nongracefulness. B/C returned no witness on the frozen lists and remain provisional diagnostics, with no certified computational negative. [Proof](D301_QUOTA_ADAPTIVE_RESIDUAL_PATHS.md) · [Selector proof scope](../evidence/validation/D301_RESIDUAL_PATHS/DEVELOPMENT.md).

Director accepted these exact symbolic obstructions. The separately attributed review deduction also rejects interior choices inside the same core-A quota blocks. [Director acceptance](../evidence/validation/D302_TRANSFER_RENEWAL/D301_ACCEPTANCE.md).

## D302 source-specific transfer barriers, accepted exact scope

The all-high L seed has no first T move for any actual supplied core because all token coordinates exceed every host coordinate. For the fixed S seed of core A with positive odd-total `(α,β)`, an even α violates the even-coordinate-host token parity invariant in every T-only history. The two statements are scoped to their respective seeds and T. A23 and A41 remain INCOMPLETE for the registered T/R search, as do the four B and three C goals. The restricted generator, seed-priority imbalance and binding caps support no orbit exhaustion or ordinary exclusion. [Exact proof and scope](../evidence/validation/D302_TRANSFER_RENEWAL/DEVELOPMENT.md) · [Raw dispositions](../evidence/validation/D302_TRANSFER_RENEWAL/AUDIT_RESULTS.json).

The Director accepted these scoped barriers and the provisional custody. One L expansion per case was a heuristic limitation. [Acceptance](../evidence/validation/D303_CORE_SPECTRUM_EXCHANGE/D302_ACCEPTANCE.md).

## D303 fixed-spectrum and fixed-coordinate parity barriers, accepted at exact symbolic scope

At odd m a given assignment of actual core-edge magnitudes fixes the marked sum regardless of signs and rooting. For canonical S on core A, even α with odd total precludes all exact completions at those coordinates and every realization retaining the same actual core-weight ownership. The explicit two-cut swap supplies a different placement for its β≥3 even-α slice. Swapped coordinates exclude odd α by their own parity. The P3 fixed control passes parity but fails the forced high tail, and provisional E's unchanged S passes coarse screens but fails the exact allocation. Thus parity correction alone supplies neither actual geometry nor a quota completion. No certified computational negative or ordinary exclusion was released. [Cut scope](../evidence/validation/D303_CORE_SPECTRUM_EXCHANGE/SELECTION_AND_PROOFS.md) · [Exchanged placement](../evidence/validation/D303_CORE_SPECTRUM_EXCHANGE/DEVELOPMENT.md).

The Director accepted the exact symbolic scope and provisional custody. The narrower D302 historical incomplete predicates retain their scope. [Acceptance](../evidence/validation/D304_FOLDED_COLUMN_GROWTH/D303_ACCEPTANCE.md).

## D304 fixed-band pure-seam supply fails on the even endpoint-only P3 class

Under D304's reviewed conditional growth construction, a single mixed-type fixed-band pure-seam base on the actual P3 core with positive even endpoint quotas and zero middle quota would supply all sufficiently large even quotas at both endpoints, with the same finite width B. Its orthant would include `(2n,0,3n)` for sufficiently large even n, impossible by D301 when n>B²+3B+2. Thus no such base can satisfy the stated growth premises on that parity/support class. These actual P3 originals retain their independent ordinary labels. The fixed-band claim excludes neither ordinary gracefulness nor varying-width or alternative representations. The Director accepted this exact scope. [D304 acceptance](../evidence/validation/D305_CONSISTENT_BAND_SUPPLY/D304_ACCEPTANCE.md). [Conditional proof and obstruction](../evidence/validation/D304_FOLDED_COLUMN_GROWTH/SELECTION_AND_PROOFS.md#exact-independent-growth-orthant-and-fixed-band-limit) · [Accepted D301 obstruction](D301_QUOTA_ADAPTIVE_RESIDUAL_PATHS.md#fixed-endpoint-band-obstruction-on-an-independently-supplied-original).

## D305 recursive support and maximum-core geometry limitations

When active hosts are exactly core leaves and inactive internal degrees are even, every such inactive vertex has odd child count at every active root. Its actual root child fails recursive eligibility, as in J/K/L/M. All four bounded affine starts nevertheless have provisional positive receipts. Separately, the fixed P3 placement (0,1,3), m=6 passes the older tail capacity and parity screens, yet its maximum-core label and zero are nonadjacent. The necessary maximum-core adjacency proof excludes that placement. These limits are scoped to the recursive selector and the specified geometry. The Director accepted the exact scoped theorem and provisional custody. [D305 acceptance](../evidence/validation/D306_SPARSE_PRESERVING_GROWTH/D305_ACCEPTANCE.md). [Proofs and exact controls](../evidence/validation/D305_CONSISTENT_BAND_SUPPLY/PROOFS.md) · [Closeout](../evidence/validation/D305_CONSISTENT_BAND_SUPPLY/CLOSEOUT.md).


## D306 marked local pairing limits and fixed audit correction

In all eleven registered root branches of N1–N4 the actual root's sole neighbor has zero quota and odd child count, so the local grammar requires an unavailable actual pendant midpoint before it can build a high marked subtree. The separate fixed tree also shows E without P. The restriction is to this grammar. The four nonlocal affine bases remain PROVISIONAL, and no offset menu was exhausted. A universal fixed-band face with both P3 endpoints growing and the middle fixed at zero is still excluded at the earlier even-support/parity scope, with the ordinary bypass intact. [Proofs](../evidence/validation/D306_SPARSE_PRESERVING_GROWTH/PROOFS.md) · [Exact outcomes](../evidence/validation/D306_SPARSE_PRESERVING_GROWTH/CLOSEOUT.md).

The separate 001 fixed auditor omitted the F112 buffer's 14 remaining occurrences. Repair 1 preserves the initial sealed evidence, corrects the independent expectation and freshly admits the affected fixed interface only. It changes no science contract and consumed no scientific rerun. [Exact defect and review](../evidence/validation/D306_SPARSE_PRESERVING_GROWTH/repair-01/REPAIR.md).

The Director accepted the exact D306 local-grammar limitation and fixed F112 correction. Provisional, unvisited and historical INCOMPLETE strata stay unchanged. [D306 acceptance](../evidence/validation/D307_STRUCTURAL_AFFINE_REALIZABILITY/D306_ACCEPTANCE.md).

## D307 exact local barriers and all-parity P3 band obstruction

Every grow pair in X1–X4 is separated by zero-quota even-degree core vertices. The independent proof gives exactly the barrier of the D306 local marked grammar. Its failure neither precludes pure-zero-seam supply by a nonlocal operand nor excludes ordinary gracefulness. All four bounded operands remain provisional. For P3 with both endpoint quotas positive and middle quota zero, the other endpoint is at most half the maximum alphabet if one endpoint is zero. Therefore no mixed-grow pure-zero-seam base works for that support at either endpoint parity or any allowed width. Keep the older fixed-band statement and the independent ordinary caterpillar bypass. Slope-count feasibility alone can hold while required low offsets are forced to zero. The exact scope awaits Director disposition. [Proof](../evidence/validation/D307_STRUCTURAL_AFFINE_REALIZABILITY/PROOFS.md) · [Results](../evidence/validation/D307_STRUCTURAL_AFFINE_REALIZABILITY/CLOSEOUT.md).

The Director accepted the exact D307 local barrier, count-only limitation and all-parity P3 band obstruction. The ordinary bypasses and provisional/unvisited dispositions remain. [Acceptance](../evidence/validation/D308_NONLOCAL_SUBTREE_BRIDGES/D307_ACCEPTANCE.md).

## D308 exact common-center remainder and bounded unresolved face

The three D308 suppliers fail to apply simultaneously only at remaining multi-grow faces with growers among the actual neighbors of one inactive even-degree vertex. This is a structural remainder of those suppliers. It is not a proof of failure for arbitrary common-center affine or ordinary supply. The previous all-parity P3 pure-zero-seam limitation and ordinary bypass retain their scopes. Y4 hit 5,000,000 shared elimination rows and is INCOMPLETE. Its exact in-flight signed system and all unvisited strata remain. No added-two variant reached a signed system in the batch. Y1–Y3 exact provisional operands do not establish broader feasibility or optimality. [Proof](../evidence/validation/D308_NONLOCAL_SUBTREE_BRIDGES/PROOFS.md) · [Evidence](../evidence/validation/D308_NONLOCAL_SUBTREE_BRIDGES/CLOSEOUT.md).

The Director accepted the exact common-center reduction and preserved the interrupted Y4 system and 867,924 unvisited types. [D308 acceptance](../evidence/validation/D309_COMMON_CENTER_EXCHANGE/D308_ACCEPTANCE.md).

## D309 exact exchange limits and bypasses

The first four-neighbor seed using an ordinary E witness at d cannot cover the degree-four case with two leaf growers and two inactive even-degree nonleaf neighbors. The extra reserved child and second grow-host pendant exchange supplies that case symbolically. In the original degree-two seed w1=a,w2=2a, an odd ordinary count at w2 forces a repeated a under the last-half rule. The extra-child seed replaces those low roots by distinct dyadic classes and closes the palette. Neither limitation excludes the original. D307's all-parity endpoint-only P3 mixed-band seam obstruction survives with the independent ordinary sweep. No computational negative or changed historical Y4 disposition. [D309 proof](../evidence/validation/D309_COMMON_CENTER_EXCHANGE/PROOFS.md).

Director acceptance retains the original seed limits, the P3 architecture exclusion, its ordinary bypass and the historical Y4 INCOMPLETE. [D309 acceptance](../evidence/validation/D310_CORE_EDGE_SPLIT/D309_ACCEPTANCE.md).

## D310 fixed-quotient split limits and unfinished scopes

The [disjoint P6 control](../evidence/validation/D310_CORE_EDGE_SPLIT/FIXED_MATH.md) supplies a symbolic full split failure for one actual edge and one graceful quotient, while the original has a direct ordinary caterpillar labeling. Discovery provisionally records a full failure and positive on different quotient labels at every edge of seven originals. This challenges arbitrary-label robustness at those originals. The stipulated residual-domain H_R requires actual ordinary-complement membership, and exact H_E compatible selection remains open. C4-2 e1 and e5 stopped at 48M hot events before any graceful quotient and remain INCOMPLETE. Early-stopped quotient tails and unvisited contrasts give no absence result. [Proof](../evidence/validation/D310_CORE_EDGE_SPLIT/PROOFS.md) · [Interpretation](../evidence/validation/D310_CORE_EDGE_SPLIT/INTERPRETATION.md).

The D310 acceptance covers the exact symbolic limits and preserves both resource INCOMPLETE streams and the unresolved residual-domain questions. [D310 acceptance](../evidence/validation/D311_GLOBAL_RELEASE_RECONSTRUCTION/D310_ACCEPTANCE.md).

## D311 exact fixed-input limits and provisional joint failures

The by-hand P10 controls show one supplied path quotient failing all global gaps at its actual split edge, and a different fixed input needing an interior gap. Each original is ordinarily graceful. Both local and global release are conditional architectures. Fifteen prior local-failure inputs in the frozen batch retain provisional whole-gap joint-allocation failures even with parity-valid geometry. Twelve globally liftable inputs lack an endpoint lift. Arbitrary selection and the residual-domain obligations remain open. Historical C4-2 and Y4 INCOMPLETE stay unchanged. [Symbolic limits](../evidence/validation/D311_GLOBAL_RELEASE_RECONSTRUCTION/FIXED_MATH.md) · [Provisional scope](../evidence/validation/D311_GLOBAL_RELEASE_RECONSTRUCTION/INTERPRETATION.md).

The Director accepted the operand-level symbolic limits and preserved all computational predicates and historical incompletes. [D311 acceptance](../evidence/validation/D312_PHASE_BALANCED_MATCHING/D311_ACCEPTANCE.md).


## D312 exact caterpillar-quotient and universal two-lane limits

**Director-accepted at exact symbolic scope.** On radius-two originals with an odd number r≥7 of two-terminal branches, every balanced representative placement gives a branching nonleaf quotient. In the different family with n−1 unit arms and three direct hub leaves, every balanced matching and every projected index assignment fails exact reconstruction when n≡0 modulo 3. D288's congruence extends to this broader architecture because every full two-lane assignment would reconstruct a graceful star as its even half. The failures have independent ordinary coverage. No residual-domain obstruction, scientific exhaustion or new ordinary exclusion follows. [Primary proof §§B and E](../evidence/validation/D312_PHASE_BALANCED_MATCHING/PROOFS.md) · [Unstarted menu](../evidence/validation/D312_PHASE_BALANCED_MATCHING/REGISTRATION.md).


## D313 universal independently swept backbone compatibility

**Director-accepted at exact symbolic scope.** For three arms of edge lengths 1, 2a+1 and 2b+1 with a,b positive odd and (a+b)/2≥7, no balanced matching, permitted D290 sweep or independent increasing even/odd embeddings give exact surplus reconstruction. Forced saturation and parity leave two actual end hosts of a matched path. Its two sweep types and the exact one-hole inequalities rule out every gap pair. The named originals have independent ordinary caterpillar supply. This excludes the declared D290-sweep route even after dropping equal indices and the odd pin. Arbitrary independently supplied graceful backbone orders and the ordinary residual remain open. D312's common-index restriction remains accepted; its failed residue is bypassed in the new architecture on that separate family. [Proof §G](../evidence/validation/D313_DUAL_LANE_EMBEDDINGS/PROOFS.md#g-exact-all-matching-all-sweep-obstruction).


## D314 local inverse and joint allocation limits

The mirrored odd spectrum and connectivity of its gap vectors do not establish even repair. The observed prefixes contain 49,068 rejected proposed inverse geometries and 2,112 feasible geometries without exact allocation before ten provisional first positives. No whole-menu failure or INCOMPLETE occurred. Every B traversal remains unvisited after A supplied an inclusion witness. Universal independent even supply and the ordinary residual remain open. D313's restricted sweep obstruction and every earlier historical negative or INCOMPLETE remain unchanged. [Exact scope](../evidence/validation/D314_MIRRORED_ODD_COMPONENTS/INTERPRETATION.md) · [Audited receipts](../evidence/validation/D314_MIRRORED_ODD_COMPONENTS/FINAL_AUDIT.json).


## D315 controlled geometry limits and exact incomplete scope

Even t=0 has no strict independent block packing in this model. Odd t=0 with its free even slot at K likewise has only common geometry. The Director's discordant odd-only control fails even allocation for all corners at that fixed geometry, while the separate odd reflected-star family has strict joint supply despite its selected longest-path C failure. Discovery recorded 21 audited C-negative frames within its selected controls, including two exact same-frame T rescues. Four T cases capped at 500,000 shared placement trials. The exact interrupted and later unvisited reflected frames remain unresolved. No ordinary negative, all-D314 exclusion or broad T infeasibility. [Proof](../evidence/validation/D315_INDEPENDENT_ODD_GEOMETRY/PROOFS.md) · [Exact results](../evidence/validation/D315_INDEPENDENT_ODD_GEOMETRY/FINAL_AUDIT.json).


## D316 blanket low slack in selected mirrored frames

For the stated independently supplied D315 odd-star family and selected matched longest-path frames of odd K≥7, the two zero-slack boundary holes fail. Every interior even hole requires slack 2j(K−j)≥2(K−1)>8, with an explicit strict W witness in the reviewed family. The exact restriction is on the selected frame. Different independent geometry has ordinary supply. In D316's six fresh diagnostics W gave no retained positive. Its 21 visited predicates are primary-only nonfindings, two are intentionally unvisited, and 19 L nonfindings have capped optional audits. Neither the finite comparison nor the star theorem establishes an ordinary exclusion. The Director accepted the exact star limitation and preserved provisional custody. [Acceptance](../evidence/validation/D317_EVEN_FOREST_SUPPLY/D316_ACCEPTANCE.md). [Proof](../evidence/validation/D316_ODD_MOMENT_RIGIDITY/PROOFS.md) · [Exact scope](../evidence/validation/D316_ODD_MOMENT_RIGIDITY/INTERPRETATION.md).


## D317 universal balanced alpha-forest availability

On actual lobsters consisting of A two-terminal arms at a hub, any balanced K-cross coloring puts floor(A/2) same-phase terminals on centers of the hub phase. At A≥10 the resulting hub component has at least three nonleaf neighbor centers, and the exact radius-two alpha criterion excludes all alpha operands there, independent of alternation. A≤9 is achieved by the literal phase-zero packing with at most two such centers. This is a symbolic architecture obstruction on a known ordinary family, with general non-alpha even supply open. The four registered new D317 comparisons are untouched. [Proof](../evidence/validation/D317_EVEN_FOREST_SUPPLY/PROOFS.md) · [Closeout](../evidence/validation/D317_EVEN_FOREST_SUPPLY/CLOSEOUT.md).


The Director accepts this exact D317 symbolic exclusion, and all four D317 scientific predicates remain unvisited. [Acceptance](../evidence/validation/D318_CYCLIC_QUOTIENT_GEOMETRY/D317_ACCEPTANCE.md).


## D318 arbitrary forest overlays and fixed-map all-source cyclic failure

The balanced forests of a named caterpillar can force every incidence-tree overlay to have three long pendant interiors, excluding a lobster quotient for those supplied phases. On a separate corona-plus-singleton family the exact connected short-lane condition excludes every graceful quotient source on the fixed map when the even terminal parameter is not divisible by three. An alternative actual map gives an independent full lift. The obstruction includes named extensions selecting the failed map lexicographically, and leaves existential compatible map selection open. Ten I and twelve R computational nonfindings remain primary-only on retained sources. The Director accepted the precise symbolic limits and provisional custody. [Acceptance](../evidence/validation/D319_EDGE_SIGN_INTEGRATION/D318_ACCEPTANCE.md). [Proof and scope](../evidence/validation/D318_CYCLIC_QUOTIENT_GEOMETRY/SOURCE_LIMITS.md) · [Outcome](../evidence/validation/D318_CYCLIC_QUOTIENT_GEOMETRY/INTERPRETATION.md).

## D319 exact edge-sign source limits

**Director-accepted exact symbolic limits; computational custody unchanged.** The H6/3 short lane contains both possible maximum owners, excluding its fixed circular classes even with independent edge signs. H6/2 retains its prior provisional same-map bypass. On D318's exact three-spine corona-plus-singleton failed map, a middle singleton cannot supply the unit source edge. The long sole even edge forces the maximum onto that source edge, so the known modulo-three port obstruction excludes even-only fixed-class H for the entire named family at the stated parameter. This is separate from the inherited full fixed-phase F exclusion at t=0. H5/0 is a completed primary-only strict-H nonfinding: all 3,456 visited strict even packings fail their odd inventories. No new F predicate ran. These scopes imply neither ordinary nongracefulness nor general short-lane limitations. [Proofs and limits](../evidence/validation/D319_EDGE_SIGN_INTEGRATION/SOURCE_LIMITS.md) · [Bounded outcome](../evidence/validation/D319_EDGE_SIGN_INTEGRATION/INTERPRETATION.md).

## D320 limits of fixed literal and compact circular-class sources

**Director-accepted controls at exact symbolic scope; computational custody unchanged.** Control A's D293 literal ownership cannot complete on its actual double star, while the same circular ownership admits the proved labeled original. Control B's two distinct D293 class maps both fail on its P4; the specified named trade supplies an exact alternative map and original. The three new H1/H5/H6 graph predicates have completed primary-only nonfindings in both admitted A and B menus. Scope covers only those prescribed bases and one-trade neighborhoods. No ordinary negative, general all-source exclusion or replay of D319 follows. [Proofs](../evidence/validation/D320_DIRECT_CIRCULAR_CLASSES/PROOFS.md) · [Interpretation](../evidence/validation/D320_DIRECT_CIRCULAR_CLASSES/INTERPRETATION.md).

## D321 unrestricted robust same-order selector

**Director-accepted at exact symbolic scope.** On the exact already ordinarily supplied Control C original, each of the three actual terminals has a graceful flattened source with only odd unused coordinates for an even parent and odd promoted quota. Thus every terminal has a source outside its globally liftable set. A different graceful source does restore the same original, separating unrestricted robustness from adaptive compatibility. The two selector questions on the true ordinary residual remain open. Fixed Control B also exhibits failure of local transfer with a globally compatible surviving-core projection. [Proof](../evidence/validation/D321_SAME_ORDER_CORE_DESCENT/PROOFS.md) · [Named checks](../evidence/validation/D321_SAME_ORDER_CORE_DESCENT/HAND_CHECKS.md).

## D322 exact fixed-pin interpolation and same-source-pin exclusions

**Director-accepted at exact symbolic scope.** On an actual 30-edge caterpillar with supplied coordinates, S_17={0,4}, although both unions can supply 2 via another source pin. A separate even-m caterpillar family with Q=1 has t=1 in U iff 3 or 4 divides m, and in U_0 iff 3 divides m. In Discovery two J3 orbit classes and one J1 orbit class account for 28 off-target separations by explicit arithmetic. No necessary restriction on ordinary gracefulness follows. Both general union interpolation questions remain open. [Proof](../evidence/validation/D322_ADAPTIVE_PROMOTION_SUPPORT/PROOFS.md) · [Separation arguments](../evidence/validation/D322_ADAPTIVE_PROMOTION_SUPPORT/SEPARATIONS.md).

## D323 fixed-source release, unit movement and signature monotonicity

**Director-accepted at exact symbolic scope.** For D321 Control C, every actual core edge has a graceful flattened source whose preserved outside-core coordinates prevent restoration, even if both contraction endpoints are released. The existing D290 ordinary coverage of the control remains. Fixed unit movement can fail while the same signature reappears one width lower. A specific named signature family is feasible at exactly odd widths m≥7, so individual signatures need not descend monotonically. These restrictions exclude neither general H-Z or H-S nor downward existence of the ordinary original. The twelve D323 numerical levels and their membership absences remain PROVISIONAL. [Proofs](../evidence/validation/D323_LEAF_AUGMENTATION_SIGNATURES/PROOFS.md) · [Exact scope](../evidence/validation/D323_LEAF_AUGMENTATION_SIGNATURES/INTERPRETATION.md). [Director acceptance](../evidence/validation/D324_SIGNED_GAP_RECONSTRUCTION/D323_ACCEPTANCE.md).

## D324 shared signature does not imply binary decrement

**Director-accepted symbolic obstruction at exact scope.** The exact named seven-edge retained tree of D324 has a signature feasible precisely at widths \(21+2u+9v\) for nonnegative integers \(u,v\), hence at every width from 29. Its binary decrement equations are inconsistent at every feasible source. The displayed adjacent widths 30 and 29 have an exact signed reconstruction of minimum norm 11. This excludes binary descent within the stated signature and leaves global H-Z, global H-S and ordinary gracefulness outside the negative scope. [Named proof](../evidence/validation/D324_SIGNED_GAP_RECONSTRUCTION/PROOFS.md#3-an-exact-cofinite-signature-that-never-has-a-binary-decrement). [Acceptance](../evidence/validation/D325_SEPARATOR_OWNERSHIP_TRANSPORT/D324_ACCEPTANCE.md).

## D325 bounded closed blocks do not supply compact arbitrary paths

**Director-accepted symbolic restriction at exact scope.** Fixed-length invariant consecutive owner blocks fail as a compact construction at the actual pendant hosts of sufficiently long paths. Parent-displacement one fails for all path orders at least ten. Width one does not require displacement one. The two completed G1 fixed-host F1 nonfindings are primary-only numerical outcomes. Other G1 hosts have width-one witnesses, and neither these nonfindings nor the proved displacement restriction excludes ordinary gracefulness. [Proof](../evidence/validation/D325_SEPARATOR_OWNERSHIP_TRANSPORT/PROOFS.md) · [Exact contrasts](../evidence/validation/D325_SEPARATOR_OWNERSHIP_TRANSPORT/INTERPRETATION.md). [Director acceptance](../evidence/validation/D326_RESOURCE_CHAIN_SUPPLY/D325_ACCEPTANCE.md).

## D326 fixed cut width with separated numeric spans

**Director-accepted architectural obstruction at exact scope.** For \(j\) disjoint large descendant components of cut width at most \(K\), pairwise disjoint label spans imply \(m\ge 2^{j+1}-2\), allowing holes. The thick-branch bouquet violates the resulting bound for large enough multiplicity even when the root varies. An explicit counterpart with an actual direct reservoir is compactly supplied at width at most \(K\), with overlapping spans. Local valid complement paths without exact joint numeric balance need not complete. Ordinary gracefulness and unrestricted width-\(K\) selection are outside this refutation. [Exact scope](../evidence/validation/D326_RESOURCE_CHAIN_SUPPLY/PROOFS.md#2-general-separator-capacity-and-a-disjoint-span-obstruction) · [Controls](../evidence/validation/D326_RESOURCE_CHAIN_SUPPLY/CONTROLS.md). [Director acceptance](../evidence/validation/D327_ADAPTIVE_RANK_WEAVING/D326_ACCEPTANCE.md).

## D327 fixed dihedral halving orders and root-specific menu limits

**Director-accepted symbolic restriction at exact scope.** Rotations and reflections of the independent D297 halving orders at either path branch cannot supply the exact ordinary spectrum on paths of at least twelve edges under the stated menu. The obstruction does not apply to extreme-removal sequences, arbitrary independently supplied orders or ordinary paths. Six E-only named roots have primary-only W nonfindings with one longer continuation each. The six mixed-only placement witnesses all have pure alternatives at the same roots on other placements. Neither contrast yields an ordinary exclusion. [Proof](../evidence/validation/D327_ADAPTIVE_RANK_WEAVING/PROOFS.md) · [Exact numerical scopes](../evidence/validation/D327_ADAPTIVE_RANK_WEAVING/INTERPRETATION.md). [Director acceptance](../evidence/validation/D328_RANK_MOMENT_SELECTION/D327_ACCEPTANCE.md).

## D328 limitations of moment-only and closed-unit selection

Preserving independent compact root-zero local orders on the homogeneous short-branch bouquet can forbid even the target moment. In general, target congruence modulo the cross-difference gcd can hold while the target moment is unattainable. An attainable exact moment also permits collisions in the literal spectrum. On a fixed balanced prefix an exact residual doubling-capacity deficit forces some open units. These failures concern the stated architectures and named controls. No ordinary exclusion follows. The Director accepted these exact symbolic restrictions. [D328 Director acceptance](../evidence/validation/D329_MIXED_QUOTA_RESOURCE_CYCLES/D328_ACCEPTANCE.md). [Exact proofs](../evidence/validation/D328_RANK_MOMENT_SELECTION/PROOFS.md) · [Controls](../evidence/validation/D328_RANK_MOMENT_SELECTION/CONTROLS.md) · [Capacity](../evidence/validation/D328_RANK_MOMENT_SELECTION/SUPPLY.md).

## D329 limits of scalar capacity, short cycles and compact banks

Positive exact scalar capacity permits a one-arm residual with no completion. All-high endpoint dominance can fail at quota three. The fixed X4 noncompact prefix requires length five, and the exact X5 prefix has negative scalar capacity. At three centers with mutually distinct quotas, the consecutive equality banks cannot satisfy their exact all-downward weighted balance. The Director accepted these exact symbolic restrictions. [D329 Director acceptance](../evidence/validation/D330_CROSS_SECTION_RESOURCE_TRANSPORT/D329_ACCEPTANCE.md). The ordinary original or another root or prefix is outside any exclusion. [Proofs](../evidence/validation/D329_MIXED_QUOTA_RESOURCE_CYCLES/PROOFS.md) · [Registered scope](../evidence/validation/D329_MIXED_QUOTA_RESOURCE_CYCLES/REGISTRATION.md).

## D330 fixed-bank and fixed-swept-spine limitations

For positive terminal demand when the minimum bank weight exceeds its width, native-bank restoration fails. Unit-arm spines with at least two sections illustrate this in either sweep direction even when the even paired construction supplies the original. Compact local support cannot fit the declared nonadjacent offsets of the standard sweep. All registered B2 cases are excluded at their exact fixed spine coordinates, hence so are their B0/B1 cases. An arbitrary-length extreme-label obstruction includes endpoint arms with empty next sections. Alternate spines or coordinates and ordinary suppliers remain available at their actual scopes. The scoped obstruction is Director-accepted. [D330 Director acceptance](../evidence/validation/D331_DESCENDING_SPECTRUM_REPAIR/D330_ACCEPTANCE.md). [General proofs](../evidence/validation/D330_CROSS_SECTION_RESOURCE_TRANSPORT/PROOFS.md) · [Exact cases](../evidence/validation/D330_CROSS_SECTION_RESOURCE_TRANSPORT/REGISTRATION.md).

## D331 exact limits of deterministic reverse-layer repair

At the fixed named three-unit bouquet, every root's prescribed reverse-layer seed fails to reach zero through nonincreasing adjacent exchanges, despite an alternating graceful labeling at its hub. The strict hub sink proof extends to every odd unit-arm count at least three, with infinitely many independently alternating graceful hub-positive cases. The alternative child ordering on the small named original has a descending repair. The Director retires the universal prescribed-seed nonincreasing-repair hypothesis and accepts the robust hub restriction at its proved scope. [D331 Director acceptance](../evidence/validation/D332_DESCENDING_SPECTRUM_INSERTION/D331_ACCEPTANCE.md). General adaptive seeds, other signs and ordinary existence remain open. [Reviewable limitation](../evidence/validation/D331_DESCENDING_SPECTRUM_REPAIR/LIMITATION.md).

## D332 exact adaptive full-support seam obstruction

Even with all roots and all alternating graceful base labels available, the support-minimal unit-arm bouquet with at least three arms cannot have compatible independent insertion at every actual center. At a fixed hub the broader direct-leaf architecture requires at least one fewer direct leaves than centers. Independently valid fixed cuts can be incompatible. The Director retires universal fixed-base full-support independent-seam growth at this exact scope. S1 separately supplies A and H. [D332 Director acceptance](../evidence/validation/D333_POLYNOMIAL_LOBSTER_SEEDS/D332_ACCEPTANCE.md). [Family obstruction](../evidence/validation/D332_DESCENDING_SPECTRUM_INSERTION/LIMITATION.md) · [Adverse control](../evidence/validation/D332_DESCENDING_SPECTRUM_INSERTION/CONTROLS.md).

## D333 low-ratio seed and consecutive packet limitations

**Independently reviewed symbolic restrictions, pending Director C01/S04.** A ratio at most three forces at most one edge whose endpoints are both low positive labels, and any depth-three path carries (0,3p,p,2p). Rooted height four or multiple actual depth-three vertices excludes that ratio. Also, in the stated three-edge packet architecture, a spine direction with J consecutive packets forces ratio at least 2J+1 regardless of free choices. Neither restriction excludes ordinary gracefulness, alternate consistent seeds or a universal larger constant ratio. All width-16 numerical predicates remain unvisited. [Exact scope](../evidence/validation/D333_POLYNOMIAL_LOBSTER_SEEDS/PROOFS.md#6-ratio-three-structure) · [Registration](../evidence/validation/D333_POLYNOMIAL_LOBSTER_SEEDS/REGISTRATION.md).

D333's ratio-three and consecutive triple-packet restrictions are separately Director-accepted at the precise scopes above. [Director acceptance](../evidence/validation/D334_POLYNOMIAL_REDUCTION_CERTIFICATION/D333_ACCEPTANCE.md).

## D334 positive single-boundary closed-packet restriction

A packet carrying its own complete new positive spectrum forces its maximum below the existing positive parent's label by at least its own least fresh label. A chain of J such packets forces H/p≥J+1 and the stronger stated integral width inequality from distinct fresh minima. Cross-packet ownership, multiple boundaries, root-zero fixtures and ordinary labelings generally are outside this scope. [Proof](../evidence/validation/D334_POLYNOMIAL_REDUCTION_CERTIFICATION/PROOFS.md#closed-packets-with-one-positive-boundary).

## D335 exact audit and scope boundaries

The failed D334 invocation remains historical evidence and the shared corrected invocation passed the original-layout regression and exact target audit. The narrow audit defects had no observed consequence for its authenticated project proof outputs. The O(n⁵) magnitude reduction leaves originals at bounded magnitudes with arbitrary core sizes, so it supplies no core-size bound or general compatible reconstruction. [Certification](../evidence/validation/D335_CERTIFICATION_RECOVERY/D335_CERTIFICATION.md) · [Defect sweep](../evidence/validation/D335_CERTIFICATION_RECOVERY/DEFECT_SWEEP.md) · [Proof](../evidence/validation/D335_CERTIFICATION_RECOVERY/PROOFS.md).

## D336 strict single-swap descent and observed positive plateaus

The Director accepts the exact named P4 obstruction at its stated scope. [Acceptance](../evidence/validation/D337_CORE_FIBER_REPAIR/D336_ACCEPTANCE.md). The control refutes universal strict one-transposition improvement for arbitrary bijections under both lane rules, and has an equal-potential A escape. Four reachable singleton A sinks were observed provisionally, including at seeds with verified alternate successful paths. The capped U5 A search does not exclude a different A path. The independently tried B path uses a negative cut discrepancy, establishing only that the retained path needs the more permissive lane. [Symbolic scope](../evidence/validation/D336_TAIL_DEFECT_TRANSPORT/PROOFS.md) · [Precise provisional outcomes](../evidence/validation/D336_TAIL_DEFECT_TRANSPORT/OUTCOME.md).

## D337 limitations on projected and lifted histories

Director-accepted at exact symbolic scope. [Acceptance](../evidence/validation/D338_DUAL_PRICED_RENEWAL/D337_ACCEPTANCE.md). A named P5 literal B history projects to a strict upward step in exact fiber energy. A specified P4 H path through two different zero fibers admits no literal B history projecting onto it. These exact pathwise obstructions do not settle existence of selected M or H histories on arbitrary structures. In the provisional registered outcomes every H inherited M, so the tranche supplies no evidence of independent H benefit. [Exact proofs](../evidence/validation/D337_CORE_FIBER_REPAIR/PROOFS.md) · [Provisional scope](../evidence/validation/D337_CORE_FIBER_REPAIR/OUTCOME.md).

## D338 bounds on signed-price and strict-neighbor renewal

Director-accepted at exact symbolic scope. [Acceptance](../evidence/validation/D339_DISCRETE_SPECTRAL_AUGMENTATION/D338_ACCEPTANCE.md). A literal P8 fiber has even energy two despite a zero strongest price bound, and path coronas require linearly many replacements from the canonical seed. The bounded comparison recorded three menu misses and three exact strict-neighborhood stalls at optimal source fibers, all PROVISIONAL. Five recorded zero neighbors have strictly negative minima at all five listed prices, and one permits a zero in three ties. No universal strict-neighbor or price-menu conclusion beyond the retained scopes follows. Plateau, nonmonotone and other independently selected starts remain open. [Exact proof](../evidence/validation/D338_DUAL_PRICED_RENEWAL/PROOFS.md) · [Provisional outcomes](../evidence/validation/D338_DUAL_PRICED_RENEWAL/OUTCOME.md).

## D339 scope of augmentation and support minimization

Director-accepted at exact symbolic scope. [Acceptance](../evidence/validation/D340_PAIRED_REFLECTION_SWITCHING/D339_ACCEPTANCE.md). An exact named P9 fiber has disjoint support- and discrepancy-optimal completions. An exact P4 partial state has a graceful extension requiring a compound flip relative to that matching, so the single-component rule fails there. Two provisional no-selected-exit starts retain untraversed equal alternatives, leaving closed plateau and alternate state questions open. [Symbolic scopes](../evidence/validation/D339_DISCRETE_SPECTRAL_AUGMENTATION/PROOFS.md) · [Registered outcomes](../evidence/validation/D339_DISCRETE_SPECTRAL_AUGMENTATION/OUTCOME.md).

## D340 one-axis and strict-deficiency transition limitations

Director-accepted at exact symbolic scope. [Acceptance](../evidence/validation/D341_LINEAR_MIGRATION_CODES/D340_ACCEPTANCE.md). A relaxed perfect option assignment can fail actual path parity. Infinite independently supplied deficiency-one entries obstruct every single axis, including an exact D339-reservoir class whose entire scope admits a closed-form equal-deficiency first axis and a graceful second. Neither unrestricted staged repair nor ordinary gracefulness is excluded. The scientific roster remains unvisited. [Exact proofs](../evidence/validation/D340_PAIRED_REFLECTION_SWITCHING/PROOFS.md).

## D341 fixed-source parity and restricted quota unions

Director-accepted at exact symbolic scope. [Acceptance](../evidence/validation/D342_PHASE_RELEASED_QUOTIENT/D341_ACCEPTANCE.md). The source star and an infinite independently supplied nonstar labeling obstruct stated host-sum quotas at fixed inputs. The nonstar odd obstruction holds across every recipient pin of that labeling and admits an independent alternate-sweep rescue. The registered A forward quota hole and three D prescribed-unit nonfindings remain PROVISIONAL. Neither decides ordinary coverage. [Proofs](../evidence/validation/D341_LINEAR_MIGRATION_CODES/PROOFS.md) · [Exact numerical scopes](../evidence/validation/D341_LINEAR_MIGRATION_CODES/OUTCOME.md).

## D342 common-rank obstruction under full phase release

Director-accepted at exact symbolic scope. [Acceptance](../evidence/validation/D343_AUXILIARY_MATCHING_COMPRESSION/D342_ACCEPTANCE.md). In D312's actual hub family with n−1 unit arms and three direct leaves, the residue n divisible by three remains impossible across every nonleaf-saturating matching, surplus pairing, representative and common-rank assignment. The hub-direct class preserves the odd residue, while the hub-arm class forces equal parity at the conflicting cross-host incidences. The required even spectrum would itself force graceful star ranks, so the obstruction does not depend on supplying them in advance. The retained D313 unequal-index bypass supplies the ordinary originals. [Scope and proof](../evidence/validation/D342_PHASE_RELEASED_QUOTIENT/PROOFS.md#7-consequential-all-choice-obstruction-and-scoped-selector).

## D343 all-choice auxiliary compression obstruction

Director-accepted at exact symbolic scope. [Acceptance](../evidence/validation/D344_NESTED_CORE_GAP_ALLOCATION/D343_ACCEPTANCE.md). On the D312 named hub family with n=720+5355j, D343 fails across every actual nonleaf-saturating matching and graceful quotient rank assignment, including either lift orientation and any permissible difference-rank permutation. D313's unequal-index construction independently supplies the ordinary originals. The two exact D343 independent positive families retain their scopes. [Proof](../evidence/validation/D343_AUXILIARY_MATCHING_COMPRESSION/OBSTRUCTION.md).

## D344 zero-offset and fixed-geometry run restrictions

Director-accepted at exact symbolic scope. [Acceptance](../evidence/validation/D345_SIGNED_DISPLACEMENT_CYCLES/D344_ACCEPTANCE.md). A star core with at least three outer vertices and positive quotas at all outers has no Z placement. The second outer coordinate has no available zero-offset receipt. A separate feasible fixed B path geometry can force an unbounded number of maximal same-host runs. Neither scope excludes adaptive unrestricted nested allocation. E's recorded Z nonfinding remains PROVISIONAL. [Proofs](../evidence/validation/D344_NESTED_CORE_GAP_ALLOCATION/PROOFS.md) · [Results](../evidence/validation/D344_NESTED_CORE_GAP_ALLOCATION/RESULTS.md).

## D345 fixed-frame K and B obstructions

Director-accepted at exact symbolic scope. [Acceptance](../evidence/validation/D346_MARKED_CORE_LENGTH_COVERAGE/D345_ACCEPTANCE.md). Long own-band reflected chains can force failure of K at a stipulated star placement, even though B succeeds there. Other stipulated star placements have short cross-band K completions but an actual host that cannot receive its required own-band resource, excluding B at that frame. Primitive opposite-shift cycles need not be consecutive although the prescribed greedy realization is. The independent adaptive rescue and provisional six-original comparison exclude applying the fixed-frame negative scope to those full originals. [Proofs](../evidence/validation/D345_SIGNED_DISPLACEMENT_CYCLES/PROOFS.md) · [Results](../evidence/validation/D345_SIGNED_DISPLACEMENT_CYCLES/RESULTS.md).

## D346 one-exterior geometric restriction on S1

Director-accepted at exact symbolic scope. [Acceptance](../evidence/validation/D347_SIGNED_DOUBLING_ELIMINATION/D346_ACCEPTANCE.md). When both long core arms in S1 have positive lengths divisible by 30, every nested sweep with exactly one exterior label fails N. Under this restriction rank zero must start at an actual long outer endpoint, and the remaining two-hole arithmetic has exact even-tail congruence support. Zero exterior and unrestricted ordinary gracefulness are outside the exclusion. The independently supplied width-three B program also bypasses a distinct fixed strategy of three singleton bands in S5. [Exact proof and scopes](../evidence/validation/D346_MARKED_CORE_LENGTH_COVERAGE/SMALL_QUOTAS.md).

## D347 adaptive own-band sufficiency on S1

Exact Director-accepted symbolic exclusion. [Acceptance](../evidence/validation/D348_CHRONOLOGICAL_GAP_COMPRESSION/D347_ACCEPTANCE.md). For S1 with short arm length one and both other lengths positive multiples of 30, B is impossible at every named nested placement unless their ratio is two in either direction. A reviewed wider domain allows half-lengths at least nine and divisible by three. The exact conclusion covers all admissible nested sweeps and possible exterior counts at those scopes. An independent N construction covers the entire stated multiples-of-30 domain and therefore forces cross-band allocation outside the ratio lines. This also excludes eventual coordinatewise periodicity of that B length section. No broader N exclusion or ordinary negative follows. Preserve the original D346 one-exterior limitation separately. [Proof](../evidence/validation/D347_SIGNED_DOUBLING_ELIMINATION/APPLICATION.md) · [Review](../evidence/validation/D347_SIGNED_DOUBLING_ELIMINATION/MATH_REVIEW.md).

## D349 bounded adaptive crossing width and local moment sufficiency

Director-accepted at exact symbolic scope. [Separate acceptance](../evidence/validation/D350_GLOBAL_INTEGER_THRESHOLD_COVERAGE/D349_ACCEPTANCE.md). The exact adaptive minimum max port width on subdivided k-stars is k−1, or k when the hub has one actual pendant. Every N witness of the latter family carries linearly many individual receipts across the specified early cut. The family is independently ordinary supplied, leaving a claim restricted to the ordinary residual and compressed carry open. For fixed even corridors, moment inequalities alone fail throughout the stated near-extreme domain even after allowing all low-gap widths and cross-gap moves. A two-port side in the odd two-band architecture fails the integer-mean condition for all orders and lengths. Preserve alternate geometry and exact positive domains. [Adaptive limitation](../evidence/validation/D349_MULTIPORT_BOUNDARY_DECOMPOSITION/BOUNDARIES.md) · [Even failure](../evidence/validation/D349_MULTIPORT_BOUNDARY_DECOMPOSITION/EVEN.md) · [Odd limitation](../evidence/validation/D349_MULTIPORT_BOUNDARY_DECOMPOSITION/PORTS.md).

## D350 projection caps and unresolved global coverage

Four first-sector projections reached the generated DAG-node cap. Their exact retained prefixes imply no infeasibility. The fixed S2 allocation with the IPC defect was unsealed and returned one provisional region after qualifying recovery. D350 established no all-placement N failure or ordinary negative. D347's accepted B obstruction and D349's accepted crossing-interface limitations retain their exact scopes. [D350 dispositions](../evidence/validation/D350_GLOBAL_INTEGER_THRESHOLD_COVERAGE/OUTCOME.md)

## D352 universal two-lane parent-square lifting

Endpoint-rooted P4 excludes simultaneous gracefulness under the same labels for its two exact edge lists. The adaptive L2 architecture, even after taking all witnessing paths, sweep entries, polarities and within-block orders, fails for every actual lobster of diameter at least ten. The largest difference cannot occur on an actual edge when both lane precedences are retained. The obstruction includes independently graceful paths and leaves L1, ordinary feasibility and other parent-square lift interfaces separate. [Exact proof and scope](../evidence/validation/D352_PARENT_SQUARE_RANK_LIFT/EXTREMES.md)

## D353 fixed shell circular compatibility

Exact original restoration and correct complementary-class counts can still leave every global cut impossible for the actual fixed shell and fixed ranks. This holds on the stated infinite independently graceful family. The separate two-port B log shows R versus R₀ at one fixed physical log. The sharpened diameter bound is sharp for the declared oriented-prefix architecture. Alternate adaptive shells and the ordinary residual remain open. [Exact limitations](../evidence/validation/D353_LARGEST_SPECTRUM_CONTRACTION/LIMITS.md)

## D354 fixed-source and fixed-log safe-shell limitations

Component reflection can restore an exact original whose output ranks have no graceful global quotient cut. Pair swapping can strictly exceed component reflection on a separately constructed fixed source. A fixed star-quotient log with two odd port quotas excludes every rank assignment. The one-port criterion requires a graceful root extreme, with the stated infinite positive and negative domains. These results leave adaptive safe-shell compatibility and ordinary feasibility open. [Exact limitations](../evidence/validation/D354_SAFE_SHELL_PAIR_RECONSTRUCTION/LIMITS.md)

## D355 independent arbitrary-source robustness

The eight-vertex path supplies exact graceful retained sources that block every actual single-leaf, split two-leaf and terminal-chain log, while a second compatible map exists at every log. This excludes the universal arbitrary-independent-source guarantee. Separately, the root-zero star terminal-path criterion excludes exact fixed-source ranges, and the simultaneous two-cut inversion rules out a factorization of one prescribed lift into two individually graceful ordered unit moves. Universal existential adaptive selection, alternate lifts and the ordinary residual stay open. [All-log proof](../evidence/validation/D355_ADAPTIVE_RANK_GAP_INDUCTION/ROBUST_OBSTRUCTION.md) · [Fixed-source proofs](../evidence/validation/D355_ADAPTIVE_RANK_GAP_INDUCTION/PROOFS.md)

## D356 bounded arbitrary-start structural-potential renewal

For every fixed R the exact residue double-star family starts at η=κ=1 and has no graceful labeling within R transpositions, even with intermediate increases. Radius two refutes the issued arbitrary-state rule. The underlying originals have a literal independent graceful supplier. Canonical-source or otherwise restricted reachable classes, variable horizons and the ordinary residual remain open. [Symbolic obstruction](../evidence/validation/D356_RAINBOW_BASIS_RENEWAL/TRAPS.md)

## D357 fixed-core parity cancellation

For the actual double star with quotas (2,2) and centers at 0 and 5, complementary label pairs give exactly two allocations and an even coefficient. Centers 0 and 3 give one exact pool. Odd parity can certify a feasible fixed placement, but a feasible fixed placement can have even parity. This symbolic control only excludes necessity of odd parity at a specified geometry. Universal adaptive odd supply remains open. [Proofs](../evidence/validation/D357_ALGEBRAIC_QUOTA_NONVANISHING/PROOFS.md)

## D358 fixed-core FE incompleteness

With even b≥4, m≥b+1, double-star quotas (m−2,1), and fixed centers (0,b), peel the top exterior differences. The unique residual pool puts only the midpoint at b. Both actual hosts remain in the same live component and its required moment is interior. FE stalls despite N=A=1. A separate extreme double star has N=3 and also stalls. These are fixed-placement obstructions on already supplied caterpillar originals. Adaptive FE and universal A4 selection remain open. [Exact scope](../evidence/validation/D358_ALGEBRAIC_CERTIFICATE_SELECTION/PROOFS.md#a-strict-limitation-at-a-supplied-unique-odd-core)


## D359 arbitrary odd-source promotion robustness

For each terminal of the actual D321 Control C, a named supplied flattened source has a unique pool but its even donor rank and every eligible odd pivot violate the source-feasible congruence at quota one. Thus none of the three terminals is robust under arbitrary odd-source selection on this original. The same original has an independently checked joint odd adaptive choice. This is an already ordinary-supplied example. Universal adaptive promotion and ordinary residual-specific robustness remain open. Odd local counts can also cancel against nonlocal counts at a fixed supplied pivot. [Exact adverse scopes](../evidence/validation/D359_PARITY_PRESERVING_CORE_PROMOTION/PROOFS.md#exact-adverse-source-boundary) [Independent challenge](../evidence/validation/D359_PARITY_PRESERVING_CORE_PROMOTION/MATH_REVIEW.md)


## D360 all-rank reverse-gap obstruction

For a branched actual core and widths with distinct subset sums, the G2 target complement forces every actual core edge to span the exact corresponding doubling-preimage interval. These prescribed endpoints form the zigzag path. No raw rank permutation of the branched core realizes them. Pairwise distinct quotas already exclude G1 at k at least three. Neither result excludes the larger G3 architecture or ordinary gracefulness. [Exact obstruction](../evidence/validation/D360_QUOTA_AWARE_RANK_GAP_SELECTION/PROOFS.md#independent-arbitrary-heterogeneous-path-core-g2-and-its-boundary)


## D361 aligned growth boundary

On a branched actual core with at most one zero-quota host, no feasible G2 base admits valid retained-slot insertion for every positive host. Simultaneous same-slot insertion into their original reverse gaps would force G2 at superincreasing widths, contrary to D360's exact all-rank obstruction. This excludes full aligned growth from any such base. General split-gap G3 and ordinary supply retain their independent scope. [Exact hypotheses and proof](../evidence/validation/D361_AFFINE_BOUNDARY_MATCHING_SELECTION/PROOFS.md#simultaneous-retained-slot-insertion)


## D362 all-chamber obstruction to one minimum layered base

On the three-arm minimum-support subdivided star, both extremal orientations, all named ranks, all actual quota orders and latent slots including exterior activation fail the persistent minimum-base prefix-unit menu. The literal proof even allows distinct weight orders on the necessary unit layers. The D281 ordinary all-base representative limitation is wider than D361's aligned G2 one, and D282's separated one-slot failure has its own exact guard. General G3, odd-fiber and ordinary supply stay separate. [Crosswalk](../evidence/validation/D362_LAYERED_AFFINE_QUOTA_SELECTION/CROSSWALK.md) [Exact symbolic obstruction](../evidence/validation/D362_LAYERED_AFFINE_QUOTA_SELECTION/PROOFS.md#exact-obstruction-on-the-three-arm-minimum-original)


## D363 all-placement failure of universal pure-reflection supply

For uniform subdivided stars with p≥3 and Q+2 not dividing p(p−1), every compatible normalized placement uses a positive-host subtraction even if the reflection minor is rectangular. True grade grows in the stated arm-zero regimes alone. The elementary slack allowance grows across both normalization choices on the stated large-quota domain. These independently supplied originals refute the restricted architectures; the positive-grade route and A4 remain open. [Proof and exact guards](../evidence/validation/D363_REFLECTION_INVOLUTION_NONVANISHING/PROOFS.md) [Independent challenge](../evidence/validation/D363_REFLECTION_INVOLUTION_NONVANISHING/MATH_CHALLENGE.md)

## D364 all-pin failure of unrestricted spine-aggregate nonvanishing

On the two-arm family of hub quota m−4 and center quotas one with floor(m/2) congruent to one modulo six and at least seven, every spine-graded aggregate vanishes while a specific independent actual core has polynomial t. This refutes unrestricted projection supply even after canonical same-parent quotienting and grading. The family already lies in A₀, so the fixed residual and general odd or ordinary selection remain open. Strict support-price selection is also insufficient as a general completeness criterion, as the exact synthetic unique-product control shows. The four diagnostic comparisons remain provisional. [Proof and exact hypotheses](../evidence/validation/D364_DIVIDED_POWER_SPINE_NONVANISHING/PROOFS.md) [Review](../evidence/validation/D364_DIVIDED_POWER_SPINE_NONVANISHING/MATH_REVIEW.md) [Outcomes](../evidence/validation/D364_DIVIDED_POWER_SPINE_NONVANISHING/OUTCOME.md)

## D365 limits of elementary descent and frozen-bank renewal

An independently placed caterpillar family has exact total and two positive integrated discrepancy sites, each missing a neighbor needed for a decreasing merge. No elementary split or merge can lower the potential even at the multiset level. A wider literal swap solves the same family. On the stated dual-bank initialization, any positive bridge discrepancy is invariant under all quota-compatible within-bank terminal permutations at fixed centers and carrier sets. Those are separate architectural obstructions on their exact scopes. No residual exclusion or ordinary nongracefulness follows. [Elementary proof](../evidence/validation/D365_DISCOVERY_DERIVED_TRIAD_REPAIR/PROOFS.md#4-an-independently-initialized-obstruction-to-elementary-descent) [Bank limitation](../evidence/validation/D365_DISCOVERY_DERIVED_TRIAD_REPAIR/SUPPLY.md#4-exact-frozen-bank-obstruction-and-the-next-missing-relation)

## D366 separated-balance obstruction and bounded bridge distinctions

The seven-vertex subdivided claw has only even totals in either separated orientation, while its required total is odd. The exact degree-difference coset does not guarantee all lattice values are attained. The U4 recorded nonseparated escape preserves this obstruction. The M2 and M4 bounded lanes show zero fixed-cut score with a nonzero original-spectrum defect. Those are PROVISIONAL diagnostic contrasts, not an original-level exclusion. [Symbolic obstruction](../evidence/validation/D366_BALANCED_ENTRY_COORDINATED_REPAIR/PROOFS.md) [Observed outcomes](../evidence/validation/D366_BALANCED_ENTRY_COORDINATED_REPAIR/OUTCOME.md)


## D367 ordering of overlapping physical carriers

Actual disjoint pendant swaps preserve total and commute on the stated balanced caterpillar family. Their overlapping opposite signed tents make either first swap raise P from 4 to 5, while the joint move lowers P to 2. Thus arbitrary descending physical packets need not admit component-by-component nonincreasing order. This is a symbolic packet obstruction. Other move choices, alternate initialization and ordinary gracefulness remain open at their applicable scopes. [Proof](../evidence/validation/D367_BALANCE_RESERVOIRS_CARRIER_TRANSPORT/PROOFS.md#2-composition-separation-and-interference)


## D368 provisional limitations of scalar and additive renewal screens

Retained U3 C57 is balanced, with P=3 and no strict move in the exact issued finite menu. Other same-original states at P=3 had strict follow-up. Two selected U3 successors had equal spectra with differing actual correction classes. For coupled moves, signed common edges can invalidate both separate total and separate ramp predictions, including an exact balanced endpoint missed by additive prediction. The symbolic overlap correction and the provisional movement comparisons have separate evidence scopes. No arbitrary-start or other-move exclusion is asserted. [Exact mechanism and bounded contrasts](../evidence/validation/D368_DISTRIBUTED_GAPS_CORRECTION_PACKETS/SYNTHESIS.md)


## D369 one-gap residue and canonical spectral obstructions

All core permutations and actual one-gap choices fail total parity on the proved unbounded all-even nonleaf cores with s≡1,2 mod 4. Explicit admissible frames also have connected nonempty balance fibers with zero spectral allocations. In another symbolic family the canonical subset fails at odd-positive frames, and smoothing can increase P from zero. These are exact limits of the indicated architectures and do not exclude ordinary gracefulness. [Parity proof](../evidence/validation/D369_GAP_PARITY_FIBER_CONNECTIVITY/PROOFS.md#1-one-gap-parity-on-all-actual-cores) [Fixed-frame controls](../evidence/validation/D369_GAP_PARITY_FIBER_CONNECTIVITY/SUPPLY.md#3-exact-balanced-fiber-and-spectral-separations)


## D370 singleton parity and screened spectral failures

The odd-distance law excludes every even-distance singleton transfer on the exact all-even nonleaf parity-obstructed domain. Retained screened E1 and E4 examples illustrate different failures after necessary conditions pass, including an interior residual moment with impossible actual quota ownership and a forced residual beyond the moment bound. Other sampled frames show odd conditioned contributions canceling and a single positive conditioned host with even count. All recorded outcomes remain PROVISIONAL. [Exact mechanisms and limitations](../evidence/validation/D370_EXCEPTIONAL_LABEL_NONVANISHING/SYNTHESIS.md)


## D371 fixed-frame moment and factorization limits

Interior second moment does not imply compatibility. The prescribed E1 G2:013 weight-9 branch fails the joint congruence on literal residual data. The E4 G2:027 forced branch fails its first moment even though the unconditioned scalar screen succeeds. Shared physical hosts prevent independent quota coefficient extraction across difference components without proved disjointness or forced local loads. Retained canonical-subset parity mismatches and exceptional-host cancellations remain PROVISIONAL counts. No universal obstruction to ordinary or odd labeling follows. [Derivations](../evidence/validation/D371_JOINT_MOMENT_BINARY_SPECTRA/PROOFS.md) [Nine-frame synthesis](../evidence/validation/D371_JOINT_MOMENT_BINARY_SPECTRA/SYNTHESIS.md)


## D372 provisional support and parity contrasts

In the admitted retained panels, support and quota-capacity screens could pass with a recorded zero. C3-B's binary zero switch records positive-even count, while C2-A's repeated nonzero receipt directions record odd count at the shared quota target. The declared B panel had no qualifying adjacent pair in the recorded menu. This does not exclude zero-switch frames or establish a general obstruction. [Exact scope and alternatives](../evidence/validation/D372_QUOTA_SUPPORTED_GEOMETRY/SYNTHESIS.md) [Audit limitations](../evidence/validation/D372_QUOTA_SUPPORTED_GEOMETRY/AUDIT_REVIEW.md)


## D373 reflected-band interference and core-leaf obstruction

Earlier-threshold widths change the required reflected anchor separation twice as fast as fixed old port means can move. An exact bounded-span inequality also applies to adaptive old port choices on a fixed base when later widths stay bounded. A mixed single-quartet design with D344 guaranteed one-anchor auxiliaries cannot reach a target nonleaf core with seven or more leaves. These are exact architecture scopes; growing-base adaptive ordinary supply and other spectrum routes remain available. [Limits and constructions](../evidence/validation/D373_REFLECTED_CUT_EXPANSION/SUPPLY.md)


## D374 whole-band unit-star obstruction

For actual unit subdivided stars with at least three arms, no nested frame assembled from the declared full same-side monotone, one-anchor and four-host reflected bands succeeds. The exact same inverse endpoint-debit stretch admits a unique odd full-core cross-band allocation. The obstruction concerns these full-band interfaces and does not exclude other band allocations or frames. [Inverse proof and bypass](../evidence/validation/D374_MONOTONE_BLOCK_SELECTION/INVERSE.md)


## D375 bounded cycles, quota projection and documentary recovery

The D374 endpoint-debit unit-star stretches have fixed frames whose unique allocated slot permutation has arbitrarily long cycles. This excludes a universal length ceiling on those frames. Other placements and ordinary existence remain open to other methods. Provisional matched records also separate own-band projection and available SCC size from quota feasibility and from parity. The first retained audit stopped on the set/view subtraction defect and passed after independently reviewed repair, without changing science. [Exact proof](../evidence/validation/D375_CROSS_BAND_CIRCULATION/PROOFS.md) · [Provisional contrasts](../evidence/validation/D375_CROSS_BAND_CIRCULATION/SYNTHESIS.md) · [Preserved recovery](../evidence/validation/D375_CROSS_BAND_CIRCULATION/RECOVERY.md)


## D376 guaranteed-anchor pairing and fixed-receipt scope

On the independently swept B=C+v₀, any nonempty menu of full reflected same-anchor paired cuts with guaranteed-anchor-only auxiliary receipts strands an actual positive-quota core leaf. The obstruction includes both orientations together. It does not refute more general auxiliary suppliers or circulation. The B1/B2 fixed-frame contrast also separates a specified compensating pair from a separate one-cycle realization of the same physical quota relocation. [Exact obstruction](../evidence/validation/D376_QUOTA_TRANSFER_CUT_SELECTION/SUPPLY.md) · [Receipt synthesis](../evidence/validation/D376_QUOTA_TRANSFER_CUT_SELECTION/SYNTHESIS.md)


## D377 uniform oddness and isolated-entry limitations

Full stride-(a+1) uniform geometry has even coefficient whenever an actual quota fails divisibility by the power-of-two part of a. This does not exclude positive-even ordinary allocation or nonuniform independent geometry. Widened receipt screens and projected feasibility remain necessary at their stated scopes. Preserve both isolated sibling-import support failures and actual corrected standalone paths. Neither caused scientific invalidation or rerun. [Exact proof](../evidence/validation/D377_MODULAR_QUOTA_SELECTION/PROOFS.md) · [Comparison](../evidence/validation/D377_MODULAR_QUOTA_SELECTION/SYNTHESIS.md) · [Recovery](../evidence/validation/D377_MODULAR_QUOTA_SELECTION/RECOVERY.md)


## D378 spectral-cut boundary and repeated insertion

An empty crossed suffix cannot authorize shifting the designated zero receipt. The proof uses an actual nonempty interior cut/suffix. The B growth theorem applies directly at every width from its fixed seed, while its positive offset at b3 makes the same strict-distance guard fail on the first inserted label after nonzero growth. A different valid endpoint cut gives a sequential two-host supplier at the verified scope. Small first-moment slack alone does not establish literal distance feasibility or oddness. [Exact guard and count](../evidence/validation/D378_NONUNIFORM_FINITE_DEFECT_TRANSPORT/PROOFS.md) · [Limits](../evidence/validation/D378_NONUNIFORM_FINITE_DEFECT_TRANSPORT/SUPPLY.md)

## D379 limits of source positivity and band separation

The exact two-host fixed-frame example excludes eventual period one for positivity. In the registered provisional comparison, actual old complete-frame positivity, a terminal suffix, and the use of nonreceiver colors on new rows are each unnecessary in their identified matched positive instances. Failure of a D378 guard is local to the frame and does not exclude alternate placements. This gives no parity or topology-wide exclusion. [Proof](../evidence/validation/D379_SYMMETRIC_COMPRESSION_ORDINARY_BYPASS/PROOFS.md) · [Retained mechanisms](../evidence/validation/D379_SYMMETRIC_COMPRESSION_ORDINARY_BYPASS/SYNTHESIS.md)

## D380 fixed-frame B parity and zero-upper-growth exclusions

At the exact stretched B frame, both opposite-receiver amounts odd violate the residual length-sum parity. With zero p2 growth and p3 growth L≥10 a separate literal forcing contradiction excludes the full fiber. Below the independent transfer threshold, failure of the reflected capacity alone excludes only the fixed-old transfer. The two D source-zero/target-positive proofs exclude universal source positivity at their exact paired frames, with no conclusion on all other geometries. [Exact scopes](../evidence/validation/D380_TWO_RECEIVER_REFLECTED_TRANSFER/SUPPLY.md) · [D cases](../evidence/validation/D380_TWO_RECEIVER_REFLECTED_TRANSFER/SYNTHESIS.md)

## D381 contiguous-run and fixed-menu limitations

D344's fixed adjacent-pairing construction requires one contiguous signed-unit run per pair despite its two arithmetic tracks. D375's long signed-doubling cycles have short arithmetic descriptions. Five retained fixed-frame unrestricted positives lie beyond C2 and P at their evaluated geometries. These latter instances remain PROVISIONAL and do not exclude any ordinary original or any different geometry. [Proofs and controls](../evidence/validation/D381_QUOTA_FIRST_ARITHMETIC_TRACK_GEOMETRY/PROOFS.md) · [Matched selected contrasts](../evidence/validation/D381_QUOTA_FIRST_ARITHMETIC_TRACK_GEOMETRY/SYNTHESIS.md)

## D382 independent quota architecture limitations

The ordered prefix-pivot rule fails at every root if any zero-direct host has core degree at least three, and on every nonpath core with uniform positive actual quotas. Separately, for Δ(C)≥6 and quotas qᵤ=c+1−deg_C(u), c≥Δ−1, the root position and prefix residues exclude one consecutive block per physical parent at all roots. These are proved restricted failures; split or nonunit blocks and ordinary existence remain open outside supplied domains. C399 needs a split at p1 for that exact retained map. [Exact limits](../evidence/validation/D382_FULL_SPECTRUM_ROOTED_PARENT_BLOCKS/SELECTOR.md#3-terminal-promotion-and-distinct-obstructions) · [Retained scope](../evidence/validation/D382_FULL_SPECTRUM_ROOTED_PARENT_BLOCKS/SYNTHESIS.md)

## D383 fixed-word activation width and search limits

A signed-doubling construction has unbounded minimum batch width on its specified fixed graceful words. C399 and F6081 each require width five at both normalized roots of their retained words. Neither obstruction rules out another labeling or global relabeling between stages. The bounded I, S and B3 menus retain their exact per-root exhaustion, caps and unvisited scopes; finite nonfindings remain PROVISIONAL. [Proofs](../evidence/validation/D383_COORDINATED_SPECTRAL_DEFECT_CANCELLATION/PROOFS.md) · [Results](../evidence/validation/D383_COORDINATED_SPECTRAL_DEFECT_CANCELLATION/RESULTS.json)

## D384 first seed obstruction and precise repair limits

The first nonzero section of the fixed independent seed cannot cancel through later untouched sections, and continuation-only reflections still cannot repair a defective seed. Some actual core edges have repeated differences at the seed, which a fixed-core pendant-only repair cannot change. The exact unit-remainder one-branch thresholds and generated reflection/section menus exclude only their stated operands. They do not exclude other labelings or ordinary gracefulness. [First defect](../evidence/validation/D384_SPARSE_DEFECT_COORDINATED_RELABELING/SEED.md) · [Exact guard and stated complement](../evidence/validation/D384_SPARSE_DEFECT_COORDINATED_RELABELING/REPAIR.md)

## D385 local one-hole feasibility and conditional renewal

The exact t=1 one-hole launch may leave an immediately impossible star suffix even when the same outgoing size works on a path. The maximal branch-pivot and endpoint-H rule has only the four established zero-direct cases. Its absence excludes that literal rule only. The registered lanes also retain provisionally exhausted U1/U2 and locally feasible arrivals whose H2 suffix exhausted. These finite results leave other geometry and ordinary existence open. [Bridge and exact star control](../evidence/validation/D385_FRONTIER_STATE_ONE_HOLE/PROOFS.md#director-one-hole-bridge) · [Selection scope](../evidence/validation/D385_FRONTIER_STATE_ONE_HOLE/SELECTOR.md) · [Retained contrasts](../evidence/validation/D385_FRONTIER_STATE_ONE_HOLE/SYNTHESIS.md)

## D386 exact scoped limits of frontier compression and return

The unit alpha necessity fails at q=k−2 by a named one-section construction. In the long regime any branched one-section U return fails; a two-section U return with exactly one branched section fails the signed offset moment regardless of directs. The precise H→U return with an empty first section and one second branch requires t=1 or t=q+1. Distinct holes, broader windows and different original labelings are outside these restrictions. [Proofs](../evidence/validation/D386_STRUCTURAL_FRONTIER_COMPRESSION/PROOFS.md) · [Structural exclusions](../evidence/validation/D386_STRUCTURAL_FRONTIER_COMPRESSION/SELECTOR.md)

## D387 central-hole and supplied-path limitations

An all-central transition in a qualifying window compresses to an exact two-port alpha tree after deleting actual owners. One-section and genuinely one-sided two-section arithmetic requires slack at least the total actual terminal branch pendant quota. Exact endpoint constructions bypass that budget on scoped real direct capacities. A failed zigzag insertion match excludes only that supplied path construction. Restricted execution scopes remain provisional. [Proofs](../evidence/validation/D387_STRUCTURAL_EXCEPTION_BUDGETS/PROOFS.md) · [Endpoint bypass](../evidence/validation/D387_STRUCTURAL_EXCEPTION_BUDGETS/ENDPOINT_SUPPLIER.md) · [Observed limits](../evidence/validation/D387_STRUCTURAL_EXCEPTION_BUDGETS/SYNTHESIS.md)

## D388 prescribed suffix and capacity obstructions

The A-template projected path J(q,1,{3},{2}) is impossible at its prescribed root for q>6 by a forced prefix and insufficient occupied span. At q=6 it is independently supplied. Endpoint local transport has no automatic compatible tail. A unit predecessor permits j≤k−1; the compact-core family can exceed that bound or fail the star reflection test even when it fits. These are exact scoped restrictions, with no general ordinary exclusion. [Forced-path proof](../evidence/validation/D388_SUFFIX_PROFILES_DUAL_PALETTE_PULLBACK/PROOFS.md#2-exact-magnitude-sensitive-local-template) · [Structural limits](../evidence/validation/D388_SUFFIX_PROFILES_DUAL_PALETTE_PULLBACK/SELECTOR.md#3-structural-exclusions-and-remaining-duty)

## D389 one-leaf selection restrictions

One-bank prefix restoration forces every removed leaf to have the same actual facing-zero parent. A passing two-bank quota moment does not suffice to supply every prefix difference. Global clean-cut readiness permits nonpendant low edges and allocations outside the independent K0 sweep. D355's arbitrary-source obstruction remains exact on its stated target. Keep symbolic limitations distinct from the finite PROVISIONAL search outcomes. [Proofs](../evidence/validation/D389_GLOBAL_CLEAN_CUT_ADAPTIVE_INDUCTION/PROOFS.md) · [Synthesis](../evidence/validation/D389_GLOBAL_CLEAN_CUT_ADAPTIVE_INDUCTION/SYNTHESIS.md)

## D390 readiness budget and inverse limits

No fixed low-edge budget supplies clean-cut one-name readiness at the prescribed center of every subdivided star. The stars are independently graceful, with no inference about a different actual deletion. A facing-zero leaf also needs the exact boundary weight to peel at the inherited cut. The terminal-arm selector can fail for an independently supplied kernel when its actual reserve graph is disconnected or has incompatible phase parity. Positive-t residue renewal does not admit the single-host direct-prefix batch. Each restriction has its exact architecture scope. [Proofs](../evidence/validation/D390_GLOBAL_READINESS_ADAPTIVE_RESTORATION/PROOFS.md) · [Selector](../evidence/validation/D390_GLOBAL_READINESS_ADAPTIVE_RESTORATION/SELECTOR.md)

## D391 fixed-history and quota limitations

Even host-type totals are sufficient for unconstrained pairing only. Exact support can disconnect, and projected demand parity requires at most two odd-offset runs. Under the inherited midpoint history all actual arm pairs precede the first separate-leaf pair. Failing those registered assumptions does not exclude other actual deletions, cut embeddings or direct ordinary suppliers. [Proofs](../evidence/validation/D391_JOINT_EULERIAN_QUOTA_ADAPTIVE_KERNEL/PROOFS.md) · [Structural screens](../evidence/validation/D391_JOINT_EULERIAN_QUOTA_ADAPTIVE_KERNEL/SELECTOR.md) · [Observed contrasts](../evidence/validation/D391_JOINT_EULERIAN_QUOTA_ADAPTIVE_KERNEL/SYNTHESIS.md)

## D392 root coverage and cyclic reconstruction restrictions

The exact P8 source has no circular completion at either eligible host of its single deletion class. Exact P7 circular reconstruction can also have nongraceful actual deletion compression, so target success alone does not imply D355 compatibility. Class balance alone can leave incompatible origin conditions. The provisional six-job comparison gives further adverse operands at the retained scope, with no all-source or ordinary exclusion. [Proofs](../evidence/validation/D392_ADAPTIVE_DELETION_CYCLIC_RANK/PROOFS.md) · [Selector](../evidence/validation/D392_ADAPTIVE_DELETION_CYCLIC_RANK/SELECTOR.md) · [Synthesis](../evidence/validation/D392_ADAPTIVE_DELETION_CYCLIC_RANK/SYNTHESIS.md)

## D393 fixed-source switching restrictions

An affine source space may be confined to a complement pair, where a readiness obstruction persists at every graceful-switch depth. Conversely, additional reachable sources can preserve the obstruction at the first two stages without implying longer-history closure. Exact scoped P8 rescue and the five provisional restricted P2 nonfindings preserve their distinct hypotheses. [Selector](../evidence/validation/D393_AFFINE_SOURCE_SWITCHING/SELECTOR.md) · [Synthesis](../evidence/validation/D393_AFFINE_SOURCE_SWITCHING/SYNTHESIS.md)

## D394 marked-core, parity and guard limitations

A parity-eligible fiber can fail ordinary matching, and an unguarded positive can fail every registered cut. Fixed-pair midpoint transport can fail at a guard when full re-pairing succeeds. A projected source matching cannot be inferred from distinct retained marked weights. The retained examples and their numerical scopes remain PROVISIONAL. [Proofs](../evidence/validation/D394_CORE_FIBER_ADAPTIVE_RECONSTRUCTION/PROOFS.md) · [Synthesis](../evidence/validation/D394_CORE_FIBER_ADAPTIVE_RECONSTRUCTION/SYNTHESIS.md)

## D395 inherited geometry and guarded-source restrictions

Distinct core differences and valid degree parity leave actual allocation requirements unresolved. Two completed restricted L0 menus fail ordinary allocation at every tested inherited geometry and have first positives after a one-vacancy move. At the supplied F geometry its fixed core crossing counts require restored weight 7 and every physical attachment host misses that receipt at the lone hole, although a literal ordinary repair exists. The finite comparison stays PROVISIONAL. H₀ and H₁ over original D358 R₀ remain separate from A7. [Proofs](../evidence/validation/D395_VACANCY_TRANSPORT_ALLOCATION_REPAIR/PROOFS.md) · [Mechanistic synthesis](../evidence/validation/D395_VACANCY_TRANSPORT_ALLOCATION_REPAIR/SYNTHESIS.md)

## D396 exact matched-scope limits

Anchored V5 free positives did not demonstrate necessary re-pairing. Restricted reported fixed or free exhaustion and unequal exposure imply no universal negative. In the actual checked coincident two-leaf witnesses, the smaller final receipt can gain one, leaving both isolated first payments wrong despite no 20. This is fixed-assignment first-order failure only. [Exact retained selection](../evidence/validation/D396_GUARDED_RECEIPT_CYCLES/SYNTHESIS.md)

## D397 sparse-defect profile limits

The doubled-tail and multiplicity arguments can exclude every one/two-cut insertion at a specified D384 start. The 00014 and 00020 registered streams reported no witness even with many arithmetic-pass candidates. This leaves other actual deletions, seeds and ordinary labelings open. [Scope](../evidence/validation/D397_SPARSE_DEFECT_RECONSTRUCTION/SYNTHESIS.md)

## D398 fixed banks and separation-only scoring

The actual hub family excludes every bounded-cut bank-preserving attempt on its stated adaptive deletion scope. Zero same-status section count in the changed grammar can coexist with high defect and all profile-screened placements in the reported bounded comparison. No claim about general ordinary existence follows. [Exact scope](../evidence/validation/D398_SHARED_CUT_SELECTION/PROOFS.md) · [Provisional comparison](../evidence/validation/D398_SHARED_CUT_SELECTION/SYNTHESIS.md)

## D399 limits of finite source, repair and allocation exposure

Retained cut collisions, near misses, exact isolated receipt obstructions and solver-reported finite nonfindings apply to their literal operands. In A the 2,048 lift collisions on the 12-vertex star cover only the first cut position among four of eight logs. In B a closed bounded beam can leave a defect when a separately supplied two-name source reconstructs the same original. In C unequal or incomplete fixed/free exposure cannot prove that re-pairing is required. [Lead catalog and literal scope](../evidence/validation/D399_A7_MULTI_ANGLE_DISCOVERY/LEAD_CATALOG.md)

## D402 exact restrictions on ordered cancellation and representative supply

Full column cancellation is stronger than surviving-row cancellation (retained D394 B), and ordered cancellation is unnecessary for unrestricted two-leaf compression (D355 inversion). With fewer than two spare pendants beyond one retained sibling per host, no topology-only choice forms the prescribed one-donor/two-recipient actual-representative architecture. A common representative cannot bypass factorable restoration. For a fixed successful signed witness, nonzero projected columns exclude precisely the corresponding literal predecessor compressions. These statements do not exclude other sources, deletion logs, dormant banks with separately supplied premises, or ordinary gracefulness. [Exact conditions and exclusions](../evidence/validation/D402_SIGNED_RANK_RECONSTRUCTION/PROOFS.md) · [Independent review](../evidence/validation/D402_SIGNED_RANK_RECONSTRUCTION/MATH_REVIEW.md)

The Director accepts the D402 structural pendant-slack restriction and exact ordered scope. General compatibility and ordinary coverage remain open. [D402 separate acceptance](../evidence/validation/D403_RETAINED_SIGNED_RESCUE/D402_ACCEPTANCE.md)

## D403 matched adverse scope and the rank-run restriction

Two literal common-row obstructions exclude every eligible signed triple on the five D401 contexts with reported pure nonfindings. The unrelated reviewed double-star family nevertheless has exact signed same-map rescue outside the rank-run condition. Within the same-parent host-owned run condition, every signed pass supplies pure adjacent readiness on the identical source. Other input maps, logs and ordinary gracefulness remain outside the restricted failure. [Exact mechanisms](../evidence/validation/D403_RETAINED_SIGNED_RESCUE/SYNTHESIS.md) · [Audit](../evidence/validation/D403_RETAINED_SIGNED_RESCUE/AUDIT.md)

D403 rank-run redundancy and the two exact named row obstructions are Director-accepted at their stated scopes. [D403 separate acceptance](../evidence/validation/D404_MATCHING_DEFICIENCY_DESCENT/D403_ACCEPTANCE.md)

## D404 exact structural and strong-source reverse restrictions

Matching deficiency decrease and an independent perfect base do not imply compatible inverse on a fixed map and suppression log. The strong-source matched and nonmatching filters, plus the two flank exchanges, rule out both full local choices on the named path family with the stated log and both independent full-contree sweeps. A different log has a scoped constructive rescue. Finite chain failures and the four opposite-direction controls retain their exact reported or independently derived scopes. [Proofs and boundaries](../evidence/validation/D404_MATCHING_DEFICIENCY_DESCENT/PROOFS.md) · [Retained contrasts](../evidence/validation/D404_MATCHING_DEFICIENCY_DESCENT/SYNTHESIS.md)

## D404 Director disposition

The exact fixed-map and fixed-log restrictions are accepted. Earlier finite negative and unvisited scopes retain their original evidence status. [Separate acceptance](../evidence/validation/D405_SIMULTANEOUS_DEFICIENCY_RECONSTRUCTION/D404_ACCEPTANCE.md)

## D405 exact scope of simultaneous compensation

Two literal subdivisions cannot use coincident cuts, and a positive coincident sibling batch always factors in the given source order. No historical block had a positive in the 18 entered fixed-order windows. This finite traversal leaves alternative sources and other reconstruction architectures open. [Proofs](../evidence/validation/D405_SIMULTANEOUS_DEFICIENCY_RECONSTRUCTION/PROOFS.md) · [Outcomes](../evidence/validation/D405_SIMULTANEOUS_DEFICIENCY_RECONSTRUCTION/RESULTS.json)

## D405 Director disposition

The Director accepts the exact fixed-geometry and literal factorization restrictions. Finite nonfindings retain their restricted PROVISIONAL scope. [Separate acceptance](../evidence/validation/D406_INDEPENDENT_SOURCE_SLOT_ALLOCATION/D405_ACCEPTANCE.md)

## D406 exact Hall and diameter-endpoint limitations

Group-slot Hall plus individual weight support does not imply joint selection. A seven-name lobster has no almost-perfect matching exposing any diameter endpoint, blocking the printed preprint premise. The conditional Δ+1 lift and the theorem statement keep their separate scopes. Complete new-menu nonfindings and valid capped scopes stay provisional. [Proofs](../evidence/validation/D406_INDEPENDENT_SOURCE_SLOT_ALLOCATION/PROOFS.md) · [Literature correction](../evidence/validation/D406_INDEPENDENT_SOURCE_SLOT_ALLOCATION/LITERATURE.md) · [Observed limits](../evidence/validation/D406_INDEPENDENT_SOURCE_SLOT_ALLOCATION/RESULTS.json)

## D406 Director disposition

The Director accepts the exact Hall obstruction and preprint premise correction. Finite nonfindings stay provisional and both capped contexts stay incomplete. [Separate acceptance](../evidence/validation/D407_MATCHING_SPECTRAL_RIGIDITY/D406_ACCEPTANCE.md)

## D407 finite source-class rescue restrictions

The six primary historical-block contexts supplied no positive in the admitted sampled strong non-sweep and nonstrong banks and their registered physical roles. Four strong source-only traversals hit their trial bounds and remain INCOMPLETE. Two star-contree roles yield empty non-sweep banks at their exact structural scope. Separately, one- or two-pair releases cannot give a graceful nonstrong source from a strong source. None of these restrictions excludes wider independent supply, alternate logs, rank-changing restoration or an ordinary bypass. [Exact scope and contrasts](../evidence/validation/D407_MATCHING_SPECTRAL_RIGIDITY/SYNTHESIS.md) · [Receipts](../evidence/validation/D407_MATCHING_SPECTRAL_RIGIDITY/RESULTS.json)

## D407 Director disposition of restricted nonfindings

Retain the no-rescue scope for the six primary historical contexts, the four source-only INCOMPLETE roles, and the exact one/two-pair obstruction. The Director accepts finite custody and reviewed symbolic restrictions. Numerical observations remain PROVISIONAL. [Acceptance](../evidence/validation/D408_JOINT_SPECTRAL_SELECTION/D407_ACCEPTANCE.md)

## D408 scoped graceful-source and exterior obstructions

At the public L01 successful defective frame, two old connector repetitions in excess of the distinct spectrum are forced by the residual inventory and its physically erased owners. The finite matched lane additionally reported complete restricted G nonfindings at two D-positive logs. Preserve all nine INCOMPLETE jobs. The exact exterior parity obstruction applies to all-exterior batches comprising only connector subdivisions when the inserted count is two or three modulo four, and the single exterior odd-order quotient excludes every graceful complementary source at that fixed transport. No unrestricted original failure follows. [Proofs](../evidence/validation/D408_JOINT_SPECTRAL_SELECTION/PROOFS.md) · [Synthesis](../evidence/validation/D408_JOINT_SPECTRAL_SELECTION/SYNTHESIS.md)

## D408 Director disposition of scoped restrictions

D408 accepted at exact symbolic and audited custody scope. Preserve both complete restricted G nonfindings, nine INCOMPLETE jobs, exterior parity restrictions and the L01 fixed-frame obstruction. All computational evidence stays PROVISIONAL. [Separate acceptance](../evidence/validation/D409_DEFECT_TOLERANT_AUXILIARY_QUOTIENT/D408_ACCEPTANCE.md)

## D409 exact architecture obstruction and finite negative scope

Allowing arbitrary defective auxiliary ranks leaves both matching classes of the stated D343 infinite-family obstruction in force. The exterior-span argument handles the common-host class and the mixed-host interior-center argument forces the graceful extremes. Independently, h≤1 precludes a compatible defective quotient. The remaining finite D nonfinding is confined to its issued matching and exact registered phase-slot frames. All 15 capped jobs preserve their observed positives and unvisited scope. [Proofs](../evidence/validation/D409_DEFECT_TOLERANT_AUXILIARY_QUOTIENT/PROOFS.md) · [Exact outcomes](../evidence/validation/D409_DEFECT_TOLERANT_AUXILIARY_QUOTIENT/RESULTS.json)

## D409 Director disposition of exact auxiliary restrictions

Preserve the D343 obstruction under complementary auxiliary compression, the fixed-slot P6 separation, the h≤1 restriction, and all reviewed finite nonfinding, inapplicable and INCOMPLETE scopes. D409 arithmetic Discovery stays PROVISIONAL. [Separate acceptance](../evidence/validation/D410_INDEPENDENT_PARITY_BANK_RELEASE/D409_ACCEPTANCE.md)

## D410 effective structured-menu and joint-allocation restrictions

Three registered structured menus completed without a positive while their matched free lane found a nonidentity positive outside the full effective structured family. Retain the exact roster, temporary-owner projection and fixed-bank scopes. Separate owner-payment and slot Hall supports do not imply joint compatibility even in a small free connector path. No unrestricted graph failure, certification or fixed-residual membership follows. [Proofs](../evidence/validation/D410_INDEPENDENT_PARITY_BANK_RELEASE/PROOFS.md#6-exact-one-bank-allocation-and-its-limit) · [Results](../evidence/validation/D410_INDEPENDENT_PARITY_BANK_RELEASE/RESULTS.json)

## D410 Director disposition of restrictions

Retain the exact separate-Hall obstruction, h=0 nonidentity inapplicability, all three unvisited order holds and matched structured-menu results at their finite scope. Discovery remains PROVISIONAL. [Acceptance](../evidence/validation/D411_ORIGINAL_SIZED_GAP_SELECTION/D410_ACCEPTANCE.md)

## D411 compact prescribed phase and joint geometry limitations

For the actual P5 compact small-bank schedule, weight one forces an empty required gap. For the anchored P6 geometry in the proof, independent distinct fixed weights and realizable phase admit no joint exact completion with those pins; another ordinary map exists. Preserve the complete canonical nonfindings and finite G contrasts, six cap-limited jobs, and the complete scoped C/G nonfinding, all PROVISIONAL. [Proofs](../evidence/validation/D411_ORIGINAL_SIZED_GAP_SELECTION/PROOFS.md) · [Outcomes](../evidence/validation/D411_ORIGINAL_SIZED_GAP_SELECTION/RESULTS.json)

## D411 Director disposition of restrictions

Preserve compact prescribed-weight and joint geometry obstructions, finite outside-C contrasts, the complete restricted nonfinding and six INCOMPLETE jobs. All Discovery remains PROVISIONAL. [Acceptance](../evidence/validation/D412_GENUINE_BASE_INTERIOR_GAPS/D411_ACCEPTANCE.md)

## D412 exterior and finite fixed-order restrictions

Both exterior gaps are impossible in an exact ordered extension. Peeling its one allowable tail shows nonadjacent base extremes obstruct every extension of that exact order. The registered F15 matching role completed eight zero orders, confined to its independent strong and defective schedule menu. Preserve the matched D411 target-derived nonstrong compression and its separate provenance. Even characteristic-two coefficients do not imply a zero host-pool count. [Proofs](../evidence/validation/D412_GENUINE_BASE_INTERIOR_GAPS/PROOFS.md) · [Results](../evidence/validation/D412_GENUINE_BASE_INTERIOR_GAPS/RESULTS.json)

## D412 Director disposition of ordered restrictions

Preserve exterior obstruction, parity limits and all exact finite ordered-menu results. D412 Discovery remains PROVISIONAL, with closed allocations. [Acceptance](../evidence/validation/D413_MAXIMUM_MATCHING_DONOR_SELECTION/D412_ACCEPTANCE.md)

## D413 central-gap and selection limits

A fully crossing strong base from a maximum saturated matching cannot supply three or more active singleton quotas through one central gap. Cleanliness of every cut forces a path contree in the stated strong architecture; the separate nonpath distributed witness and the high-count single noncentral control preserve wider exact possibilities. The two F18-L offset reductions decreased the complete matched coefficients, and two changed donors produced restricted zero order menus while their L counterparts were positive with equal total and active-host counts. Preserve all finite scopes as PROVISIONAL. [Proofs](../evidence/validation/D413_MAXIMUM_MATCHING_DONOR_SELECTION/PROOFS.md) · [Synthesis](../evidence/validation/D413_MAXIMUM_MATCHING_DONOR_SELECTION/SYNTHESIS.md)

## D413 Director disposition of restricted obstructions

Preserve the central and all-clean scope restrictions, finite selection countercontrasts and the summary-only admission subtotal correction. All D413 Discovery remains PROVISIONAL with closed allocations. [Acceptance](../evidence/validation/D414_NESTED_MATCHED_STAR_BLOCKS/D413_ACCEPTANCE.md)

## D414 fixed strong and unit-ray restrictions

The issued 514 strong frames give no nonnatural compatible separator assignment. An exact proof forces natural in the stated h≤3 strong architecture. Defective compression can supply a weighted target on the scoped examples, and exact correlated quotas can work with some or all unit rays failing. These architectural and finite contrasts do not establish unrestricted impossibility or a necessary proof architecture. [Proofs](../evidence/validation/D414_NESTED_MATCHED_STAR_BLOCKS/PROOFS.md) · [Results](../evidence/validation/D414_NESTED_MATCHED_STAR_BLOCKS/RESULTS.json)

## D414 Director disposition

Preserve every scoped architectural obstruction and finite adverse outcome. All D414 Discovery remains PROVISIONAL, with all allocations closed. [Acceptance](../evidence/validation/D415_GENERAL_JOINT_COMPATIBILITY/D414_ACCEPTANCE.md)

## D415 preserving-insertion and restricted chamber limits

An interior group insertion preserving old mate positions, orientations and inherited separator owners fails on an actual cut-crossing edge. A positive baseline and selected quota order leave exact affine restrictions for particular supplied frames. Individual frame failure never implies union failure. The three retained CPS462-Q separators concern only the tested positive-frame menu and do not restrict ordinary gracefulness. [Proofs](../evidence/validation/D415_GENERAL_JOINT_COMPATIBILITY/PROOFS.md) · [Exact scope](../evidence/validation/D415_GENERAL_JOINT_COMPATIBILITY/SYNTHESIS.md)

## D415 Director disposition

Preserve scoped preserving-insertion obstructions and retained-menu separators. All D415 Discovery stays PROVISIONAL and its allocations closed. [Acceptance](../evidence/validation/D416_STRUCTURAL_COMPATIBILITY_OBSTRUCTION/D415_ACCEPTANCE.md)

## D416 universal host-only nested-star supply

For a nonpath caterpillar core with positive surplus at each host, the union of all D414 host-only nested frames lies in finitely many proper affine hyperplanes. The radix quotas exclude all orders, orientations and separator assignments. This refutes that architecture as a universal supplier at its exact scope. Mixed support and actual moving-mate incidence have distinct compatibility criteria. Every explicit radix example has accepted ordinary supply. [Proofs](../evidence/validation/D416_STRUCTURAL_COMPATIBILITY_OBSTRUCTION/PROOFS.md) · [Independent challenge](../evidence/validation/D416_STRUCTURAL_COMPATIBILITY_OBSTRUCTION/MATH_REVIEW.md)

## D417 reflected and supplied-mark restrictions

Reflected palette equality on a nonpath is excluded by distinct radix widths across every rank order. Ordinary free assignment can repair reflected ownership at identical marks. At the specified three-arm star marks, the exact free test has a divisibility and cycle-parity restriction. An adaptive width move supplies some cases beyond those matched marks. Preserve the 2,256 valid capped F/G cells and 156 selected-but-unentered cells at their exact scopes. No ordinary or residual exclusion follows from the numerical findings. [Proofs](../evidence/validation/D417_WEIGHTED_GEOMETRY/PROOFS.md) · [Synthesis](../evidence/validation/D417_WEIGHTED_GEOMETRY/SYNTHESIS.md) · [Audit](../evidence/validation/D417_WEIGHTED_GEOMETRY/AUDIT.md)

## D418 fixed-map and one-first limitations

A fully checked failed one-hole source can have a simultaneous-only borrowed-pair recovery. The exact family and retained examples rule out a general fixed-map one-first factor requirement. At fixed geometry and actual guard, the first independent source can collide while another exact dual-spectrum fiber succeeds. A single first source or unselected guard cannot establish impossibility. Preserve all exact scoped nonfindings and provisional exposure. [Proofs](../evidence/validation/D418_TAIL_JOINT_PORT/PROOFS.md) · [Synthesis](../evidence/validation/D418_TAIL_JOINT_PORT/SYNTHESIS.md)

## R05 literal one-first factorization can fail without old-weight inversion

In the independently constructed Job 12 third layout, append one actual sibling at each of slots 5 and 7 at s:0, preserving old within-slot order. Growing only slot 5 repeats \(\alpha+z+2\) and growing only slot 7 repeats \(\alpha+2\), where \(\alpha=(x-1)/2\) in the smaller source. Both growths together are graceful and preserve relative old-weight order. This excludes the two literal one-first intermediate maps for this witness. It leaves other labelings, slot choices and independently selected intermediates available. The Director accepts the exact independently reviewed obstruction. [R05 acceptance](../evidence/validation/A7_CPS_R05_RETAINED_EVIDENCE/R05_ACCEPTANCE.md). [Proof and actual incidence](../evidence/validation/A7_CPS_R05_RETAINED_EVIDENCE/PROOFS.md) · [Independent challenge](../evidence/validation/A7_CPS_R05_RETAINED_EVIDENCE/MATH_REVIEW.md)

## D419 restrictions on independent dormant axes and local decomposition

At the normalized bare-star source, a pure zero-residual axis at every arm is impossible even with arbitrary finite positive token multiplicities. The rank-one and any intermediate arm violate visibility and difference precedence. On opposite-facing inner banks, odd step lengths at both hosts violate the exact complementary precedence condition. Primitive local decomposition can lose a compatible joint frame, as the repeated-slot named control shows. Zero residual, pure independent axes, prescribed source and pinned geometry are proof premises of their respective obstructions. Ordinary gracefulness and changed supports or correlated supply remain open alternatives. [Exact proofs](../evidence/validation/D419_GROWTH_CIRCULATION/PROOFS.md) · [Facing criterion](../evidence/validation/D419_GROWTH_CIRCULATION/SYNTHESIS.md) · [Independent challenge](../evidence/validation/D419_GROWTH_CIRCULATION/SYNTHESIS_REVIEW.md)

## D420 scalar balance and old ordering do not certify correlated rays

An exact score sum can coexist with repeated span indices and wrong new palettes. Monotonic aggregate old weights can also coexist with a crossed unit payment that fails at larger widths. The fixed D418 strict inversion is a separate F-only mechanism. Within a ray, a single mismatched physical coefficient forbids complete independent host scaling on that same frame; the exact equality graph for up to three slots describes its surviving scale groups in that fixed positive order. These are proof-level restrictions of the stated architecture, with separate PROVISIONAL source-specific observations. [Exact criteria and examples](../evidence/validation/D420_JOINT_QUOTA_GROWTH/PROOFS.md) · [Named contrasts](../evidence/validation/D420_JOINT_QUOTA_GROWTH/SYNTHESIS.md)

## D421 structural height and interval Hall cannot enforce shared old owners

On the arbitrarily large path with level sequence 2, a run of s zeros, 2, the old word 0^(s−1)22 is structurally feasible and matches all per-edge weight intervals. The two actual type-2 edges are disjoint, while weights b and b−1 must share an endpoint. This excludes the prescribed partition and spectrum for all ordered graceful sources. Also, a pair demanding an adjacent strict inversion cannot restore the target maximum, and two connected nonsingleton level bands cannot use disjoint low spectra. Preserve arbitrary disconnected levels, alternate partitions and ordinary routes. [Exact restrictions](../evidence/validation/D421_INVERSE_SPECTRAL_SOURCE_SELECTION/PROOFS.md#3-physical-restrictions-before-selecting-numerical-ranks)

## D421 extreme-height uniqueness rejected and corrected by D422

The typed path 2,1,1 admits two nonreflected assignments sharing its actual type-2 orientation. The typed path 2,1,1,1,1 even changes unordered extreme masses. D421's fixed middle membership and typed-tree existence remain valid. The false step was forcing all extremes of one type-1 color class to share level 0 or 2. The original proof and missed independent challenge are retained at their original checkpoint. [Director disposition](../evidence/validation/D422_EXTREME_COMPONENT_SOURCE_SELECTION/D421_ACCEPTANCE.md) · [Corrected theorem](../evidence/validation/D422_EXTREME_COMPONENT_SOURCE_SELECTION/PROOFS.md#1-corrected-typed-tree-theorem)

## D423 nonextreme quotient roots and purported canonical J-only separation

An isometric compact exterior cannot host the maximum quotient difference internally. With nonextreme root the maximum owner would be internal and every T1 sign choice fails. The exact registered D290 family has at most one named source map per frame, so a J-only outside-bank witness is impossible under full compatible scope. This does not restrict ordinary labelability, alternative source quotients, or the general binary consumer. The two audited Case 38 source-SAT frames complete both ordered lift menus with no result while other physical shells on the same logs give lifts. [Exact scopes](../evidence/validation/D423_SHELL_QUOTIENT_BINARY_RECONSTRUCTION/PROOFS.md) · [Two complete fixed-frame nonfindings](../evidence/validation/D423_SHELL_QUOTIENT_BINARY_RECONSTRUCTION/WITNESS_INDEX.json)

## D424 baseline named uniqueness does not survive independent rank release

The D423 uniqueness theorem holds on each registered fixed canonical quotient map. It cannot be extended to a physical frame with the entire root-zero singleton rank pool released. The two exact extrema differ in 25 entered groups with actual grouped sibling symmetry removed. Eleven of 31 exact source-feasible retained frames completed both reconstruction scopes without a target. A finite map outside the I bank did not establish a J-only feasibility separation. Separately, the reviewed symbolic two-lower construction shows equal run totals and physical quotas can admit one prefix order and fail another. [Exact released domain](../evidence/validation/D424_QUOTIENT_RANK_CYCLE_ALLOCATION/PROOFS.md) · [Symbolic prefix obstruction and retained contrasts](../evidence/validation/D424_QUOTIENT_RANK_CYCLE_ALLOCATION/SYNTHESIS.md)

## D425 moment and fixed directed shell limitations

Exact moment parity and range can pass for an actual full-core alpha sweep with no physical allocation. Even a feasible low-input set can duplicate output positions. A low offset can force an identity prefix larger than the entire available facing upper quota across all sibling orders on one actual directed shell. An alternative independently supplied spine can bypass that exact obstruction on the same named original. Same-shell equal-moment retained contrasts change actual host ranks and target payments. These results support scoped obstructions only. [Primary counterexamples](../evidence/validation/D425_ADAPTIVE_FULL_CORE_SHELL_SELECTION/PROOFS.md) · [Exact scopes and bypasses](../evidence/validation/D425_ADAPTIVE_FULL_CORE_SHELL_SELECTION/SYNTHESIS.md)

## D426 full-core shell, parity and rank-only limitations

The D425 full-core shell with permitted actual spine-host padding cannot supply the specified star cores even under arbitrary alpha labels. A separate established ordinary diameter-four theorem covers the scoped originals. Exact parity by itself fails at disjoint top-two actual owners. A legal signed spectral reconstruction can require genuine inversions of old ranks, and a rank lift with strict old-weight inversion can have no solution in the preserved weight-order spectrum-first domain at the same source. These are scope restrictions, distinct from ordinary nongracefulness. [Proof and ordinary overlap](../evidence/validation/D426_DUAL_SPECTRAL_INTEGRATION/PROOFS.md) · [Exact separations](../evidence/validation/D426_DUAL_SPECTRAL_INTEGRATION/SYNTHESIS.md)


## D427 limits of an unmoved zero-anchored geometry and fixed physical owners

In a compact zero-root terminal frame keeping all B ranks and old payments at the actual zero host, some spectral cut works exactly if the zero host has at least |E(B)| pendants. Moving the other split endpoint to the original maximum removes this requirement under the same independent root-zero premise. A nonextreme-root path family disproves extending the extreme-root restriction to the whole spectral split interface. Released pool ownership can also change completion at the same F/J operand. [Exact original constructions](../evidence/validation/D427_SPECTRAL_CORE_CONTRACTION/PROOFS.md) · [Structural synthesis](../evidence/validation/D427_SPECTRAL_CORE_CONTRACTION/SYMBOLIC_SYNTHESIS.md) · [Provisional matched results](../evidence/validation/D427_SPECTRAL_CORE_CONTRACTION/RESULTS.json)


## D428 exact restrictions of fixed color and structural growth

A strict colored gain requires a nonclean token in the full auxiliary unit spectrum. An individually available subset at each layer can still fail disjointness. The D283 fixed-deficit composite branch recurrence fails the full chamber when a varying support creates a completed odd run or a negative baseline deficit. Shifted copies with positive steps retain negative directions. A genuine composite certificate with positive incoming deficit can fail projection at the intermediate actual spine. Full-orthant claims cannot follow from directional or anchored success. The D362 minimum-base unit-layer G3 obstruction and historical mathematical scopes are unchanged. [Exact scoped limitations](../evidence/validation/D428_NQLS_COLORED_KERNEL_STRUCTURAL_CLOSURE/SYMBOLIC_SYNTHESIS.md) · [Finite dispositions](../evidence/validation/D428_NQLS_COLORED_KERNEL_STRUCTURAL_CLOSURE/RESULTS.json)


## D429 exact restrictions on old-row and pure-pair reasoning

Old signed row balance still requires each new token to occupy its actual span position in nondecreasing formal-start order. Pure-pair assembly is strictly weaker on the proved shared-gap mixed-pair geometry. Exact global gluing needs consistent acyclic orders, so individually valid two-layer selections need not extend together. The restricted matched finite outcomes stay PROVISIONAL. D362's exact old persistent-minimum-base G3 obstruction retains its own hypotheses. [Exact coefficient and precedence criteria](../evidence/validation/D429_NQLS_BASE_FIRST_LAYER_SYNTHESIS/PROOFS.md) · [Mixed-pair proof](../evidence/validation/D429_NQLS_BASE_FIRST_LAYER_SYNTHESIS/SYMBOLIC_SYNTHESIS.md) · [Retained restrictions](../evidence/validation/D429_NQLS_BASE_FIRST_LAYER_SYNTHESIS/SYNTHESIS.md)


## D430 exact fixed-face restrictions

A scalar equality at one parameter point and zero old signed row sum can miss incompatible retained coefficients. A shifted sheet may omit the actual tie face. A constant leaf cannot be isolated from a sibling block that vanishes at an allowed parameter vector. Local prefix feasibility alone leaves later directions unsettled. At provisional retained scope, complete one- and two-token exclusions at selected parent faces coexist with valid mixed-token extensions and different-face ordinary alternatives. These restrictions preserve D362 and all prior scopes. [Primary scope](../evidence/validation/D430_NQLS_AFFINE_FACE_RENEWAL/PROOFS.md) · [Provisional contrasts](../evidence/validation/D430_NQLS_AFFINE_FACE_RENEWAL/SYNTHESIS.md)


## D431 exact restrictions of separate and uncolored activation

A fixed scaffold may supply jointly activated actual siblings despite failing independent unit growth at one reserved host. One common vertex gap cannot activate multiple same-side hosts. For compatible opposite hosts in the restricted common-gap architecture, at least one host needs even stock in every color. Ordinary position/span matching can have no exact physical color allocation, and parity zero can hide an even positive coefficient. A host budget can also destroy integral clean circulation. These are exact scoped restrictions. Finite negative prefixes and tested layouts retain provisional evidence and give no ordinary exclusion. [Exact proofs](../evidence/validation/D431_NQLS_SIMULTANEOUS_BRANCH_ACTIVATION/PROOFS.md) · [Retained synthesis](../evidence/validation/D431_NQLS_SIMULTANEOUS_BRANCH_ACTIVATION/SYNTHESIS.md)


## D432 exact restrictions of plateau surgery

Deleting the maximum owner on an actual spine edge with two nonleaf endpoints excludes F's one- and two-singleton subdivisions at every lawful point with that owner. The matched base-one pure direction may fail while its mixed direction succeeds. These are exact restrictions of the supplied representations. [Exact proofs](../evidence/validation/D432_NQLS_AFFINE_PLATEAU_TRANSPORT/PROOFS.md) · [Provisional comparison](../evidence/validation/D432_NQLS_AFFINE_PLATEAU_TRANSPORT/SYNTHESIS.md)


## D433 exact clean-port and strict-shell restrictions

A root facing-alpha port at multiple actual positive branch centers would require every center's rank to be maximal. Three or more unit arms exclude unpinned alpha even with real direct leaves. The bare unit compensated architecture also has the proved upper insertion limit at its central donor. Exact moment and residue chains alone do not enforce physical ownership. These restrictions do not give ordinary nongracefulness. [Primary restrictions](../evidence/validation/D433_NQLS_COMPENSATED_SHELL_SUPPLY/PROOFS.md) · [Reviewed synthesis](../evidence/validation/D433_NQLS_COMPENSATED_SHELL_SUPPLY/SYNTHESIS_REVIEW.md)


## D434 exact compact and local stock restrictions

A fixed compact displacement vector cannot supply an independently varied full nested quota chamber with two distinct varied centers. Radix choices exclude the whole bounded displacement menu on the precise fixed-stock ray. The exact local width inequality and paired migration constraints restrict held independent banks. These proofs neither exclude other affine representations nor ordinary gracefulness. [Exact proofs](../evidence/validation/D434_NQLS_ADAPTIVE_QUOTA_PERMUTATION_SUPPLY/PROOFS.md) · [Reviewed synthesis](../evidence/validation/D434_NQLS_ADAPTIVE_QUOTA_PERMUTATION_SUPPLY/SYNTHESIS_REVIEW.md)

## D435 scoped isolated-stock and aggregate restrictions

Fixed-stock isolated imbalanced adjacent pairs require the stated suffix-dependent reserve and compound it along consecutive pairs. Exact aggregate side feasibility does not guarantee joint stock and incidence allocation. The held H4 top-two obstruction applies to its original fixed geometry, and the reviewed changed geometry supplies its exact grafts. These restrictions have no ordinary negative implication. [Proofs](../evidence/validation/D435_NQLS_INDEPENDENT_SOURCE_STOCK_TRANSPORT/PROOFS.md) · [Independent mathematical review](../evidence/validation/D435_NQLS_INDEPENDENT_SOURCE_STOCK_TRANSPORT/MATH_REVIEW.md) · [Reviewed synthesis](../evidence/validation/D435_NQLS_INDEPENDENT_SOURCE_STOCK_TRANSPORT/SYNTHESIS_REVIEW.md)

## D436 restrictions in a fixed outer geometry

An independently graceful outer requires every actual edge to cross the cut and its weight-one owner forces a unique possible gap. For a general defective outer, exact residue totals and the descending count recurrence do not by themselves give a cut, as shown by the named five-edge adverse tree. The frozen H2:N2 restricted nonfinding holds only within the audited provisional menu. [Proofs](../evidence/validation/D436_NQLS_MOVABLE_GAP_STRUCTURAL_BYPASS/PROOFS.md) · [Evidence](../evidence/validation/D436_NQLS_MOVABLE_GAP_STRUCTURAL_BYPASS/AUDIT.md)

## D437 moment and frozen facing limits

At the fixed earlier-gap pins, the scalar quota moment can hold with no actual upper split. The old facing cut fails for every terminal-owner assignment at those same pins. Neither excludes other geometries or ordinary gracefulness. [Exact counterexample and scope](../evidence/validation/D437_INTERVAL_PERMUTATION_SYNTHESIS/PROOFS.md#exact-unscaled-boundaries-and-obstructions)

## D438 closed packet grammar cannot realize complement exchanges

Any low or midpoint formal flip forces a coflipped high owner whose required flipped complement is smaller. This refutes the proposed D333 exchange mechanism for every admissible actual root and packet order. No-wrap feasibility is itself insufficient for universal compact supply: the distinct pivot drops exclude all nonleaf roots on ordinary graceful paths with at least 33 edges under the half/triple grammar. Cross-arm ownership escapes that particular descent. The issued numerical roster remained unentered. [Exact symbolic restriction](../evidence/validation/D438_ADAPTIVE_MODULAR_COMPRESSION/PROOFS.md#3-all-d333-schedules-exclude-complement-exchanges)

```lcl-capability
{
  "schema": 1, "id": "K-D438-PACKET-OBSTRUCTION", "investigations": ["D438"],
  "kind": "obstruction", "status": "refuted",
  "title": "Nontrivial modular exchange in the D333 packet grammar is refuted",
  "aliases": ["least flipped residue", "adaptive root path exclusion"],
  "mechanism": "Descending pair complement and distinct actual pivots",
  "input": "D333 signed packet rows and canonical injective residues",
  "topology": "Arbitrary D333 schedules, with a quantitative path subcase",
  "domain": "All formal flips excluded and paths with at least 33 edges cannot fit the packet grammar",
  "ports": "Actual root and positive packet boundaries",
  "resources": "Signed owner rows and complementary residue classes",
  "output": "Exact scoped refutation and a necessary sign-preserving capacity test",
  "exclusion": "No claim of an ordinary negative or an exclusion of other owner templates",
  "dependencies": ["K-D438-MODULAR-COMPATIBILITY"], "compatibility": [], "supersedes": [],
  "primary": ["evidence/validation/D438_ADAPTIVE_MODULAR_COMPRESSION/PROOFS.md"],
  "disposition": ["evidence/validation/D438_ADAPTIVE_MODULAR_COMPRESSION/REVIEW.md"],
  "navigation": ["evidence/validation/D438_ADAPTIVE_MODULAR_COMPRESSION/DECISION.md"]
}
```

## D439 coarse feasibility and separability do not ensure small height

On a common-root height-two lobster, literal four-leaf owner cycles force successive doubling of distinct center increments. Every same-level pair separates at cap two, yet any integral injective realization in that geometry requires exponential height. Within-host reflected owners give linear height on the same tree. The restricted even endpoint path level mode also requires a power-of-two half-length. [Exact arguments](../evidence/validation/D439_HIERARCHICAL_OWNERSHIP/PROOFS.md)

## D440 bounded exchange and determinant proxies

At a height-two self-owner start, the exact transposition distance to separation is the sum of floor(q_i/2) minus floor(e/3), where e counts even terminal quotas. Depth two cannot cover arbitrary such starts, although independent linear-height assignments exist. In the K holdout, the lowest reported minor bound on the adaptive scope did not give compact quota recovery within its tested source geometry. Another owner map with a larger bound supplied the actual original. Preserve both statements at their exact scopes. [Proofs](../evidence/validation/D440_ADAPTIVE_OWNER_LATTICES/PROOFS.md) · [Synthesis](../evidence/validation/D440_ADAPTIVE_OWNER_LATTICES/SYNTHESIS.md)
