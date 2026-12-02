# Prospective transfer and component-isometry mechanics

**Status:** non-executing mathematical challenge for the Director's prospective packet. No successor is selected or launched by this note. These are state/identity lemmas and restricted controls, not a universal reachability theorem. No search was performed.

## 1. An independent auxiliary source

Let C be the actual named caterpillar skeleton retained from a target original, with s edges and a supplied witnessing spine. Let Q be the target's total number of pendant leaves and m=s+Q. Construct an auxiliary tree on the same core and Q distinguishable pendant tokens by attaching every token to one specified endpoint v0 of that spine. This auxiliary graph is a caterpillar: its old off-spine vertices and its new tokens are all adjacent to the same spine. It is not asserted to be the original target.

A particularly explicit source is obtained by the standard alternating-end caterpillar sweep on C, starting at v0 with label zero, giving g(C)=0,...,s. Assign all Q tokens labels s+1,...,m at v0. Core differences are 1,...,s and pendant differences are s+1,...,m, so the source is graceful and independently supplied from the core and total Q. The formula does not assume a target completion. Single-vertex and other elementary skeletons can be handled directly.

The labeling recipe matters. The imported D293 `Tree.sweep` labels the input graph's extracted nonleaf core, not automatically every vertex of an arbitrary full auxiliary caterpillar. An implementation must use the explicit supplied-spine sweep on the retained C, or a correctly implemented full-caterpillar sweep, and then independently check the complete auxiliary graph.

**This low-core source has no T-only first move.** All tokens are at zero with labels greater than s. Any midpoint for transfer to another host of coordinate at most s is at most s/2. Any pair of token labels has sum at least 2s+3, larger than the donor/recipient host sum, which is at most s. Core coordinates are distinct, so equal-coordinate transfers are unavailable. No T-only search is needed to establish that fact for this particular source.

This does not say that every independently graceful labeling of the same auxiliary graph has a frozen T-only orbit. For example, on retained path p0-p1-p2-p3 with Q tokens at p0 and m=Q+3, the opposite-end full sweep has core labels (m-1,1,m,0) and token labels 2,...,m-2. For m>=5, the pair {2,m-2} transfers from p0 to p1 because its sum equals their host-label sum m. A packet must freeze its source-labeling rule, rather than treating only the graph as the source identity.

## 2. Exact intermediate state

Retain the named skeleton C and exactly Q distinct pendant tokens. A state records each token's current host in C and one integer coordinate for every vertex. The current graph is always C plus those pendant edges. Require its actual edge magnitudes to be exactly 1,...,m and its normalized coordinate span to be m. Injectivity is deliberately not required at this intermediate stage.

Temporary quotas may be any nonnegative vector summing to Q. Consequently a retained C vertex can become degree one in the auxiliary graph; C is a retained skeleton, not necessarily its current nonleaf core. This distinction is necessary for the all-tokens-at-v0 source and for transfers that empty a donor. The final target must regain its frozen original graph and actual nonleaf core.

Because weight m is present, a span bound at most m is automatically equality. Coordinate normalization then gives values in 0,...,m. There are finitely many such states for fixed C,Q: for example k^Q times (m+1)^(m+1), before imposing the exact spectrum or normalization, where k=|V(C)|. Finiteness does not establish that a target lies in the source's move component or that a capped search exhausts it.

D301's `palettes` and D293's `Tree.valid` are not the right intermediate validator, because both impose injectivity. The new relaxed predicate must be stated and separately checked. The final original-target checker remains unchanged and strictly injective.

## 3. Transfer preservation

Let a=p(u), b=p(v) be coordinates of distinct retained hosts. Transfer only actual pendant-token vertices currently attached to u, reconnecting them to v.

**Midpoint transfer.** If a!=b and a token has coordinate x=(a+b)/2, then |x-a|=|x-b|. Moving that token preserves its edge weight. Integer coordinates require the midpoint to be integral.

**Reflection-pair transfer.** If two distinct donor tokens have coordinates x,y satisfying x+y=a+b, then

\[
|x-b|=|y-a|,\qquad |y-b|=|x-a|.
\]

Moving both tokens swaps their two edge magnitudes and leaves every other weight unchanged. Positivity and distinctness of these two weights follow from the current exact-spectrum state. At equal host coordinates, a purported symmetric donor pair would have repeated old magnitudes and therefore cannot occur in a valid exact-spectrum state.

**Equal-coordinate transfer.** If a=b, any single donor token can move to v without changing its edge magnitude. This is a separate case from the midpoint formula: the midpoint x=a would have zero edge weight and is forbidden. Equal-coordinate hosts cannot be adjacent in the current tree. More strongly, two vertices with equal coordinates must have graph distance at least three: distance one gives weight zero, while distance two repeats the two edge magnitudes incident to their common neighbor.

Each move removes one or two pendant edges and reattaches those same tokens to retained vertices, so the current graph remains a tree with the same named skeleton and vertex/edge counts. Coordinates and span do not change. These statements concern auxiliary source-to-target transformations and do not pretend that the original target's incidence has been preserved during the auxiliary sequence.

## 4. Component isometries with collisions

Cut one or two actual edges of the **current** auxiliary tree. Its components form a contracted tree. Choose an isometry p'(x)=epsilon_i p(x)+b_i on each component, with epsilon_i in {+1,-1}. Permute the old cut magnitudes among those same cut edges and choose their directed signs. For a directed cut u->v from component i to j, the required translation is

\[
b_j=b_i+\epsilon_i p(u)+d_{uv}-\epsilon_jp(v).
\]

Propagating these equations along the contracted tree is consistent and unique up to common translation. Every uncut edge preserves its magnitude; the cut magnitudes are merely permuted. This proof uses no injectivity assumption. Test the resulting span, accept only span at most m, and normalize by subtracting the minimum. A valid result still has the complete exact spectrum and integer coordinates.

This is an **explicit relaxation** of D293's admitted state predicate. D293 tested pairwise disjoint occupied sets and allowed a different cap. Here component occupied sets may intersect, and span is limited to m. The algebra transfers, but D293's executed qualification, injective-state reachability statements, and historical outcomes do not automatically apply to the new predicate. This source also need not have D293 compact-initializer ancestry.

After a pendant transfer, recompute component partitions from the current incidence. Reusing a fixed target's adjacency or cut components would be incorrect. The retained C edges stay fixed, while pendant edges follow their current hosts.

## 5. A complete unbounded P4 control

The parent Director supplied the following history; this reviewer independently checked every transformation. It establishes a scoped positive control and shows that the proposed state graph is not vacuous.

Take retained path p0-p1-p2-p3, Q>=1, m=Q+3. Start with core coordinates (0,3,1,2) and all Q pendant tokens d=4,...,m at p0 with coordinate d. This is the low-core independent source.

1. Cut p2-p3, currently weight one, and change p3 from 2 to 0, leaving the other component unchanged. The same edge still has magnitude one. The nonadjacent p0,p3 collision is allowed, and span remains m.
2. Move all Q tokens individually from p0 to p3 by equal-coordinate transfer. Each keeps edge magnitude d. No lower bound on temporary quotas is imposed.
3. Cut p0-p1 and p2-p3, of magnitudes three and one. Keep the middle component (p1,p2)=(3,1). Put p0 at 2. Reflect the p3-and-tokens component by x->4-x, putting p3 at 4 and its token coordinates at 4-d. The cut magnitudes become one and three, respectively. The middle magnitude two and all pendant magnitudes d are unchanged.
4. Normalize by adding m-4. The final core coordinates are

\[
(m-2,m-1,m-3,m),
\]

and its Q token coordinates are exactly 0,...,m-4. This is a full bijection onto 0,...,m and has differences 1,...,m on the exact final auxiliary target. Q=1,m=4 satisfies the same formulas.

The final tree is a separately specified caterpillar with all Q leaves at p3. The retained P4 skeleton is not its actual nonleaf core at both ends; this fixture tests the prospective retained-skeleton rule. It supplies no new ordinary family and no general target-quota reachability theorem.

## 6. Fixed-core invariants and why renewal matters

For a T-only orbit starting at a fully injective source, coordinates, the core labels, and both residual palettes remain fixed. Let G_h have all retained hosts as vertices, with an edge uv when (h(u)+h(v))/2 is an integer label unused by the core. Every actual midpoint move uses an edge of G_h. Reflection-pair moves change each affected quota by two, and equal-coordinate moves are absent. Therefore the total quota modulo two in each connected component of G_h is invariant. This is a necessary orbit condition, not a claim that every parity-compatible allocation is reachable: the midpoint token must actually be available at the donor, and pairs require two currently co-owned tokens. The stated unused-label graph is not a valid invariant after a colliding R state; new leaf/core coincidences and equal-coordinate hosts change the eligible transfers.

For a fixed colliding coordinate assignment, a suitable potential-transfer graph instead joins hosts of equal coordinate, and joins two unequal hosts whenever their midpoint occurs among the current pendant-token coordinates. Coordinates remain fixed during T moves, so this graph is fixed during that T segment. The same componentwise quota-parity invariant follows. It still does not establish actual availability or connectivity, and an R move may change the graph.

Even unrestricted leaf reallocation at one fixed injective core cannot supply every quota vector. For the P3 core with two positive endpoint quotas and zero middle quota, the accepted Stage 1 argument gives, after an actual symmetry, fixed labels (0,tb,b) with t>=2 and b<=floor(m/2). The other endpoint's feasible quota lies in [t-2,t+b-3], containing at most b values. At fixed m>=7 there are m-3 possible positive endpoint quota splits, more than floor(m/2). Thus no one fixed core placement can cover them all, regardless of the transfer menu.

Within that same P3 placement, the exact allocation does have a complete simple description: a forced nonroot path uses t-2 labels, and the remaining optional nonroot components are the reflection pairs {x,b-x} below b and the possible midpoint b/2. Midpoint and pair transfers toggle these optional components. They can connect the feasible numeric allocations, while still leaving the much larger original quota domain outside that fixed placement. This is a useful supplied positive control for availability, not a reason to reopen ordinary P3 coverage.

The prospective R operation changes the core labels and potential midpoint graph, so these fixed-core restrictions are not invariants of the combined T+R graph. It also enables equal-coordinate transfers. Whether those changes give a reusable renewal mechanism on the selected structures is an actual Discovery question. The P4 control proves only that at least one such sequence exists and can end injectively.

## 7. Final original and permissible conclusions

Each orbit fixes C,Q and m. A different total Q requires a separately identified auxiliary source. If an endpoint is injective and has the target quota vector, explicitly assign each current host's token labels to the frozen original leaf names at that host, fixing all core names. This host-preserving bijection gives the literal original certificate. Quota agreement alone is not a substitute for that name map and unchanged original-target checking.

A successful bounded orbit yields a specific history, or a candidate repeatable pattern if independently derived. A failure at a resource cap is INCOMPLETE. An exhausted restricted move component would concern only that source and declared move graph, and would require the relevant qualification before scientific reliance. Neither outcome establishes ordinary nongracefulness or universal connectivity. The research value lies in independently supplying transfer availability and core-coordinate renewal beyond the fixed-core limitations, with an eventual proof of the claimed structural domain.

## 8. Independent supplement: the two frozen source labelings

The proposed pair of source labelings is mathematically sound. Both label the **same** independently specified auxiliary graph C plus all Q tokens at v0. They differ only in the constructive labeling recipe:

- **L:** sweep the retained C in the declared forward spine direction, with v0=0 and labels 0,...,s; append the tokens with labels s+1,...,m.
- **S:** sweep the entire auxiliary caterpillar, including all Q tokens, in the reverse declared spine direction.

Neither construction searches for a target solution. They use the target's already supplied graph structure, total number of pendant tokens, frozen names and deterministic ordering. The target quota distribution remains a separately retained goal.

### Full-caterpillar sweep and its invariant

Let P=(w0,...,wk) be the declared spine in the chosen direction. Validate that it is a path of distinct vertices of C and that every C vertex outside P is a degree-one vertex adjacent to P. This permits nonminimal valid spines and endpoints that are leaves of C. Adding tokens at v0, an endpoint of P, preserves this property. Fix each off-spine neighbor order before labeling; any fixed order works mathematically.

Assign w0 label zero and initialize the unused interval to [1,m]. At each active spine vertex, assign all its off-spine neighbors from the far end of the current unused interval, then assign the next spine vertex from that same far end and reverse direction. At the final spine vertex, assign all its remaining off-spine neighbors and stop. The full auxiliary graph is used; no nonleaf-core extraction is performed inside this S procedure.

Here is a complete invariant. If the unused label interval is [l,r], the active coordinate is either l-1 or r+1, and the unused edge magnitudes are exactly 1,...,r-l+1. When the active coordinate is l-1, taking successive values from r downward gives exactly the largest remaining differences. When the active coordinate is r+1, taking successive values from l upward does the same. A successor taken from the far end becomes exactly one unit outside that end after it is removed, so it establishes the opposite version of the invariant. All yet-unassigned edges are the active vertex's remaining off-spine edges and the later spine attachments. At the last spine vertex, the remaining labels and differences are exhausted together. Thus every vertex is labeled once and every actual edge magnitude 1,...,m occurs once.

The argument covers zero off-spine neighbors at any step, arbitrary branch multiplicity, deterministic named tie orders, and a single-vertex spine. In the latter case it is simply the zero-centered star assignment. It proves both the full S sweep and the core-only sweep used in L, with m replaced by s for the latter.

### Universal source scope and elementary cases

For every original lobster of order at least three, its actual nonleaf core C is a nonempty connected caterpillar, as established in D293. First extract that C and then choose a valid spine **inside C**. Do not assume an endpoint of the original's supplied witnessing spine is automatically a member of C. A supplied valid C spine is sufficient; it need not be canonical or unique. The actual number Q of removed original leaves gives exactly m=s+Q and exactly the original number of vertices in the auxiliary graph.

For a singleton original use label zero, and for an edge use labels zero and one; no nonempty C is required. A one-vertex C is an original star, with direct ordinary supply. A two-vertex C causes no difficulty: use the edge as the declared spine, or another explicitly validated caterpillar spine. If L and S coincide under a proved token symmetry, they may be deduplicated as search states while preserving their actual source records. Having two distinct sources is not a mathematical requirement.

Retain a prelabel record mapping the formal tokens to the original pendant names and their original physical hosts. Their temporary source host is v0 and must not overwrite that goal record. At a successful quota endpoint, the explicit final host-preserving name bijection described above restores the caller-retained original; alternatively a packet may require each literal token already to have its specified final parent. Either convention needs to be fixed in advance and reported accurately.

### Meaning of the combined experiment

For each fixed C,Q, the question is reachability from the union of **two frozen initial states** in the same declared T+R graph. It is not two chances to reset a case budget. A multisource traversal can share visited states if the state equivalence has been proved and transitions depend only on the current state. Retain one literal parent history and its originating source for each returned endpoint; do not splice incompatible histories from the two roots.

L's no-first-T proof closes only its own T-only baseline. S may have valid midpoint or pair moves without any R. Therefore report which source and which moves an actual history uses. A T+R-permitted success from S containing no R is a T-only S witness, not evidence that R was needed. Conversely, reaching a different quota vector from L requires at least one nontrivial R under this move menu. Neither observation proves that one source or move type is necessary for ordinary gracefulness.

The state space and both source recipes are finite. This establishes termination of complete finite enumeration in principle, but not connectivity, universal target reachability, or completion within the registered resource caps. The existence of these two sources for every lobster supplies initialization only; the independent renewal, target reconstruction and structural-coverage obligations remain open.
