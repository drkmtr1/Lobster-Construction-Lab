# D309 proofs — common-center exchanges and finite magnitude reduction

## 1. Theorem and physical setting

Let C be the actual nonleaf caterpillar core of a finite original, with s≥1 edges. All actual core leaves have positive pendant quota. Fix a nonempty grow set G of positive-quota hosts, a positive parity and its minimum μ_v∈{1,2} for v∈G, and every actual quota f_v outside G, including zeros. Write P for the sum of these fixed quotas and Z for the inactive even-degree core vertices. Rootings, type assignments and reservations below choose actual names and edges of this C and its leaf pools.

**Common-center theorem.** Suppose |G|≥2 and all of G are neighbors of one p∈Z. Unless C is the three-vertex path with G its two endpoints, there is an independent named retained affine base at an actual grow root, with an opposite-type grow buffer, exact equal positive palettes and a pure zero seam. Its selected-growth thresholds are bounded by the unchanged D306 A(s,P). For that three-vertex exception the entire original is an ordinary caterpillar with spine C and has the independent D290 sweep at all actual quotas. The D307 all-parity mixed-band pure-zero-seam obstruction on that support still holds.

**Magnitude reduction.** With the same D306 recurrence, every original with s-edge actual core and some quota at least L_(s+1) is graceful, for every support. The possible nongraceful residual is finite in pendant magnitudes at each s. The proof places no bound on s and does not decide that finite residual. The trivial singleton, edge and singleton-core originals retain elementary supply.

## 2. Local completion rules and named eligibility

Choose the retained count at each fixed host to be exactly its literal quota. At a low nonroot grow host choose μ_v. At a high nonroot grow host with k actual core children choose the least positive integer f≥k+2 of its prescribed parity, so f≤k+3. The root retains no pendant until completion. A reservation selects an actual child from this finite retained graph and accounts for its edge immediately. A reserved low child can be the root of an as-yet unfinished ordinary low subtree.

In the unreserved high-parent rule, with k ordinary core children and f ordinary pendants, reserve e=(k+f) mod 2 pendants for midpoint use (so e≤f is required). Put d_0=(k+f−e)/2. Choose h high core children from those with recursively witnessed D306 E, where

    max(0, d_0−f+e) ≤ h ≤ min(k,d_0,E_count).

Choose d_0−h high pendants, giving d_0 pairs of one low and one high child. Unselected core children and their descendants can all be low. This is exactly the D306 condition applied to unreserved resources, with original incidences retained. All actual core leaves are E by k=0 and f≥1.

A nonroot core vertex with a nonleaf parent has at most one nonleaf core child: the nonleaves of a caterpillar induce a path. With f≥1, e≤f and the lower endpoint of the interval is max(0,ceil((k−f)/2)); it is at most both k and d_0, and is at most k−1 when k≥2 and zero when k≤1. Since at least k−1 children are eligible leaves when k≥1, the interval is nonempty. An inactive odd-degree such vertex has k even ≥2 and can select k/2 eligible core leaf children since k−1≥k/2. An inactive even-degree vertex has odd k and f=0, failing the required midpoint. Thus under a nonleaf parent E holds exactly for active vertices and inactive odd-degree vertices. This observation uses neither a guessed E state for a nonleaf child nor an unproved eligibility rule. [D306 local rule](../D306_SPARSE_PRESERVING_GROWTH/PROOFS.md#2-exact-marked-criterion-for-the-local-grammar) · [D307 barrier proof](../D307_STRUCTURAL_AFFINE_REALIZABILITY/PROOFS.md#1-the-exact-local-structural-condition).

## 3. Centers of degree at least four

### Four-neighbor seed

Root at r and choose distinct actual neighbors r,t,c,d of p with r,t∈G. Choose an actual child w of c in the retained graph and an actual retained pendant ℓ at t. A nonleaf c has a core child in this rooting. If c is a core leaf it has at least one retained pendant because its quota is positive. Take A=5, D=13, with the three low values A,D,D−A=8 in distinct dyadic classes. For H formally large put

    r=0, p=H, t=H−A, c=A, d=H−D, w=D, ℓ=D−A.

On the actual edges rp, pt, pc, pd, tℓ, cw, the weights are H, A, H−A, D, H−D, D−A, with respective owners p,c,t,w,d,ℓ. These are the distinct positive seed labels. Consume the reserved w edge before continuing c and w as ordinary low vertices. At t after removing ℓ there are f−1≥k+1 pendants, enough to pair every core child low with a high pendant. Of the f−1−k excess pendants, use one as a midpoint precisely when that number is odd and split the rest into low/high pairs. At d use its ordinary E witness. Pair the remaining deg(p)−4 core children of p half high and half low, with no midpoint at p. Other root core children begin independent low branches.

For even deg(p)≥6, choose any distinct growers r,t. Among the remaining neighbors at least deg(p)−4≥2 are core leaves, so choose d to be an eligible core leaf. Choose c among the remaining neighbors, taking a noneligible one if present. At most one noneligible neighbor remains in the ordinary list, because there were at most two nonleaf neighbors altogether. Its even length K=deg(p)−4≥2 therefore has at least K−1≥K/2 eligible choices. This proves the required physical pairing even when the ordinary list has only two children.

For deg(p)=4, the ordinary list is empty and only d needs ordinary E. With at least three growers, among them is a core leaf since p has at most two nonleaf neighbors. Choose it as d and two other growers as r,t. With exactly two growers, use them as r,t and choose one of the two other neighbors as d if it is E. Failure of this particular seed is exactly the case where both other neighbors are inactive even-degree nonleaves. There can be no third nonleaf neighbor, so r and t are then both core leaves. The converse also holds for this seed's ordinary-E requirement.

### Exchange for the remaining degree-four case

Use those two inactive even-degree neighbors as c,d. Reserve actual child w at c, actual core child j at d and two distinct retained pendants ℓ,u at t. Choose j to be the nonleaf child of d if one exists, otherwise choose any of its core children. There is at least one since d has even degree and parent p. After reserving j, the remaining core children of d are an even number of eligible leaves. At t the high retained count f≥k+2 leaves f−2≥k other pendants. Pair k of them high with the k ordinary low core children, and split the f−2−k excess into low/high pairs with exactly one actual midpoint if odd. This remains exact for both quota parities. In this exceptional case t itself is a core leaf, but the count proof does not require k=0.

Choose A=13, D=5, E=7. The distinct positive low values A,D,A−D,E are pairwise dyadically inequivalent. Put

    r=0, p=H, t=H−A, c=D, d=H−D,
    w=A, j=A−D, ℓ=E, u=H−A−E.

| Actual edge | Magnitude | Owner |
|---|---:|---|
| rp | H | p |
| pt | A | w |
| pc | H−D | d |
| pd | D | c |
| cw | A−D | j |
| dj | H−A | t |
| tℓ | H−A−E | u |
| tu | E | ℓ |

The high offsets 0,A,D,A+E are distinct and nonnegative. Thus the added incidences dj and tu close the seed palette with no new quota. Both c and d use the actual reserved edges in the seed; c and w continue low, as does j, and d pairs the even remainder. All ordinary assignments use §5. This handles exactly the exceptional structure left by the first degree-four seed.

## 4. Centers of degree two

Here G={r,t}. If both neighbors of p are core leaves, connectedness gives C=r–p–t. The original, with no pendants at p, is an actual caterpillar and the accepted D290 sweep applies to its literal original spine. In that sweep the current endpoint label is immediately beyond one end of the consecutive unused interval; assign actual leaves and then the next spine vertex from the far end, reversing ends at the next vertex. The actual edge differences successively exhaust the largest remaining values. This bypass retains the D307 architectural obstruction and works for both positive endpoint parities. [D290 sweep](../../../research/D290_ADAPTIVE_RECURSIVE_PHASE.md#3-independent-all-caterpillar-supplier-and-renewal) · [D307 P3 obstruction](../D307_STRUCTURAL_AFFINE_REALIZABILITY/PROOFS.md#3-slope-counts-and-the-p3-boundary).

Otherwise orient r so it is nonleaf and choose any actual extra core neighbor d of r. This d is outside G, and has at most one nonleaf core child under parent r. The other actual root core children, except p and d, begin ordinary low branches.

### Single reservation at d

Reserve one actual child w at d. If there are core children, use a core child, favoring the only nonleaf one when present. Otherwise d is a core leaf with a positive fixed quota and w is an actual retained pendant. For a>0 put

    r=0, p=H−2a, t=H−a, d=H, w=a.

The weights on rp, pt, rd, dw are H−2a, a, H, H−a with owners p,w,d,t. One ordinary low seed class suffices. At t use its entire retained count to pair low core children with high pendants, with one actual midpoint on an odd excess and equal pairs on the rest. The same count choice as in §3 gives this.

If d has positive fixed quota and at least one core child, its remaining core children are eligible leaves, and its positive unchanged ordinary pendant count supplies e≤f and the exact feasible interval of §2. If d is a core leaf, its remaining f−1 pendants give pairs and a midpoint only when at least one remains and the count is odd. If d is inactive of even degree its odd number of core children becomes even after reservation; all remaining children are eligible leaves and half can be high. If d is inactive of odd degree, its even number of core children would leave an odd remainder and no pendant for a midpoint. This last case requires the two-reservation exchange below.

### Two reservations at an inactive odd-degree d

The number k of core children at d is even and at least two. Reserve two distinct actual core children w1,w2, and one actual retained pendant u at t. At d the remaining k−2 is even. When positive, this list has at most one nonleaf and hence at least k−3≥(k−2)/2 eligible leaf children; when empty, no choices are needed. At t the remaining f−1≥k_t+1 pendants supply exact high pairing for its k_t ordinary core children and excess pendants as in §3.

The given seed uses

    r=0, p=H−3a, t=H−a, d=H, w1=a, w2=2a, u=H−2a.

The weights on rp,pt,rd,dw1,dw2,tu are H−3a, 2a, H, H−a, H−2a, a, with owners p,w2,d,t,u,w1. If an actual child of d has even total ordinary child count in its low retained state (core children plus its fixed pendants), choose it as w2. Process w2 to fullness with fresh dyadic pairs and no half-step. Keep its label 2a out of the ordinary ancestor comparison and forbid its class on all fresh choices. Include w1=a in that class's ordinary collection. Its ordinary last-half operations can only run down the descendants of w1 using lower powers of two; they cannot hit 2a. The seed w2 is never processed again, and no other operation enters this shared class afresh. Thus every new member in w1's portion still obeys the ordinary invariant with the other ordinary entries. If w2 has an odd total and the given seed is kept with ordinary pairs and a final half, that half equals w1=a. Reordering the same operations does not repair the collision.

For an odd-count w2 use the following refinement instead. Reserve one of its actual children j, which exists (a fixed retained pendant or a core child). This leaves an even ordinary list at w2. Use X=5, Y=13, Z_0=Y−X=8, pairwise dyadically inequivalent, and put

    r=0, p=H−X−Y, t=H−X, d=H,
    w1=X, w2=Y, u=H−Y, j=Z_0.

| Actual edge | Magnitude | Owner |
|---|---:|---|
| rp | H−X−Y | p |
| pt | Y | w2 |
| rd | H | d |
| dw1 | H−X | t |
| dw2 | H−Y | u |
| tu | Y−X | j |
| w2 j | Y−Z_0 | w1 |

All high offsets 0,X,Y,X+Y are distinct and nonnegative. No ordinary half collides with an existing dyadically related seed in this version. The extra edge rearranges ownership while preserving every old physical count. The argument applies also when every actual choice for w2 has odd count. Thus every non-P3 degree-two face is covered.

## 5. Ordinary assignments, exact affine ownership and width

First choose the complete finite physical types and all reserved names in the rooted tree. Install the entire appropriate seed. For each ordinary branch continue from the nearest already assigned vertex; install each remaining parent before its children. A parent with already installed children counts those reservations as used. Other children of zero receive fresh positive rational lows in (1,2) and their root-edge weights are their own values. At each ordinary high parent H−b process the selected low/high pairs using x and H−(b+x) with x∈(1,2). Their two actual differences exchange their two labels. Use one actual retained pendant for any prescribed midpoint (H−b)/2, delaying its numerical evaluation. Each fresh low x avoids all old positive low dyadic classes, and b+x avoids all earlier high offsets. A prescribed high seed has already been installed, so it participates in all later offset exclusions.

At a low parent a>0, label paired ordinary children x,a−x with a/3<x<a/2, avoiding every old dyadic class in both coordinates. Their ratio is strictly between one and two, and edge weights exchange the two values. These exclusions leave rational choices: for each existing low value only finitely many powers of two are possible in the positive bounded intervals, and each high-offset equality excludes one rational. Both coordinates are positive. If one ordinary child remains, give it a/2 so the edge has its value. In the ordinary collection the larger value of any dyadically related pair is a full actual ancestor of the smaller. Before a final half-step the unfinished parent a rules out any older equal or smaller dyadically related value at or below a/2. Older larger values in the same class are the parent or its full ancestors, and the parent becomes full at this step. This proves the invariant. Initially the installed seed lows are class-disjoint except for the explicitly protected even-w2 case in §4. There, every freshly created class avoids a and 2a, and the ancestor assertion is used only in the ordinary collection that excludes the already processed w2. Its protected larger value cannot collide in the later half chain. No global ancestor claim is needed across those two roots. Reserved seed edges need only have their proved ownership, regardless of whether a reserved low child is larger than its parent.

There is one delayed midpoint at most for each distinct high parent offset b, so their slope-one offsets −b/2 are distinct. All other lows and highs are separately distinct as proved. Set H=2T formally. Every core slope is 0 or 2, every retained pendant slope is 0, 1 or 2, and every slope-zero label except root is positive. The seed's edge-owner list and the exchanges, root identities and midpoints assign each positive retained vertex label to exactly one actual edge. For sufficiently large T all declared signs are correct. Thus the signed slope and offset equations of D307 hold with a literal edge-owner bijection, fixed root zero, a marked high host t and nonpositive high offsets. A uniform positive scaling of the rational offsets clears denominators if needed for the initial feasible point. The D307 determinant argument keeps the signed equations and ordering inside slope classes while supplying integer offsets. [D305 pairing](../D305_CONSISTENT_BAND_SUPPLY/PROOFS.md) · [D307 affine criterion and determinant](../D307_STRUCTURAL_AFFINE_REALIZABILITY/PROOFS.md#2-affine-equivalence-at-fixed-retained-counts).

The reservations above never add retained counts. For the retained graph R the total nonroot growing pendant count is at most 4s: their actual core child counts sum to at most s, and at most s such hosts contribute at most three additional each. Fixed pendants contribute exactly P. Thus b_R=|E(R)|≤5s+P. The constructive D307 bound gives a width

    B ≤ 1+floor(sqrt(5^(b_R+1))) ≤ 1+3^N ≤ B*(s,P),
    N=5s+P+1,  B*(s,P)=1+2N·2[12(N+1)]^N.

This also proves that the additional reserved incidences in the two refinements require no new width or quota function.

## 6. Literal scale, seam and unchanged threshold

Choose the least m0≥max(16B,b_R+μ_r) of parity b_R+μ_r and evaluate at T=floor(m0/2). The high offsets from the actual maximum m0 are in [0,B], the low labels are in [0,B], and the slope-one resources are at radial positions at least T−(B−1)>5B, by D307. Its scale inequalities ensure positivity, all stable edge signs and distinct slope classes. The equality of the retained positive palettes allows the m0−b_R unused values to label exactly that many actual root pendants. Every added edge at zero has its own label as weight. This gives q0_r≥μ_r with the prescribed parity. Every nonroot pendant has source radius either at most B or above 5B. Therefore the source window [3B+1,5B] is of zero color, and the exact pure crossing mask at 4B is empty. Since floor(m0/2)≥8B and B≥1, 3B+1≤4B≤floor(m0/2)−3B−1.

Use the actual t∈G as high buffer and r as zero anchor, with D306's overhead c on G only. In pair units the anchor overhead is at most (s+2)B, and the buffer overhead is at most (s−1)(2B+1); there are at most s nonroot grow vertices and at least one is high. The other overheads vanish. Also m0≤max(16B,5s+P+2)+1 and every nonroot growing retained quota is at most s+3. Consequently the coordinatewise threshold q0+2c is bounded at r by (2s+20)B+5s+P+3, at t by (4s−4)B+3s+1, and elsewhere on G by s+3. All are bounded by the accepted

    A(s,P) = max(5^(s+P)+2, (4s+24)B*(s,P)+8s+P+8).

For actual target quotas q≥q0+2c on G at the prescribed parities, choose t_v=(q_v−q0_v−2c_v)/2 independently. Choose every old base name from its actual target host pool, including the q0_r root names. D304 insertion and guarded direct/buffer recoloring in the D306 construction preserve actual old host incidences, both outer seams and fixed quotas. Assign each newly available source to a distinct remaining actual leaf at its required host. The total inserted columns are Σ(c_v+t_v), and every quota, inventory and the final edge count equals the actual original. Structural witness selection, rational exclusions, a finite tight-row construction, root fill and finite prescribed column insertions all terminate. No hypothetical original outside these actual quotas is used as a restoration target. [D304 growth and seam](../D304_FOLDED_COLUMN_GROWTH/SELECTION_AND_PROOFS.md) · [D304 guarded seam renewal](../D304_FOLDED_COLUMN_GROWTH/SEAM_RENEWAL.md) · [D306 selected growth](../D306_SPARSE_PRESERVING_GROWTH/PROOFS.md).

## 7. Exact residual of the combined suppliers

For |G|=1, D306 uses independently consistent D297 supply on the actual s+P-edge retained tree with root zero and determinant bound, then fills at zero. The same A(s,P) dominates its required size. For |G|≥2, take a pair in the same component of C−Z if there is one (D307), or a pair at distance at least three (D308). Otherwise all pairwise distances are exactly two and their middles are barriers. They share the same middle because in a tree any vertex at distance two from both endpoints of a length-two path projects to its middle and has distance one from that middle. These are precisely the common-center faces above. Thus at every face either a threshold at most A(s,P) is available, or there is the all-quota P3 ordinary bypass. The mixed-band architecture itself still has that exact exception.

Fix all zeros initially. Define L_0=0 and L_(j+1)=max(L_j,A(s,jL_j)) for j=0,…,s. At stage j, exactly j positive coordinates have been fixed at their actual values below L_j. Thus P≤jL_j and A is nondecreasing in P by its formula. If G is empty, all its originally positive coordinates are already below L_(s+1). If the P3 bypass applies, supply the actual original outright. Otherwise, if all remaining positive grow quotas are at least L_(j+1), use the available supplier. If some is below, freeze one such coordinate at its actual value and continue. This preserves the stage invariant and terminates because each freezing reduces G. A coordinate ≥L_(s+1) is never frozen. If one exists a supplier applies throughout, including at the latest singleton stage, where the quota meets its threshold. Consequently any possibly nongraceful original has all quotas <L_(s+1). This improves the D308 reduction also when exactly one quota is large and on zero supports. The sizes and residual boxes remain symbolic.

The preceding residual pertains to this combined magnitude reduction. Other accepted ordinary suppliers may cover some of its finite-magnitude originals. The ordinary unresolved complement is the original universe outside the exact union of accepted ordinary suppliers, with a conditional reconstruction mechanism contributing only where its premises are independently supplied. D309's reviewed scope awaits separate Director disposition. No finite residual decision, arbitrary-core-size bound or universal ordinary theorem follows. See the [single decision](DECISION.md) and [independent symbolic Y4 derivation](Y4_SYMBOLIC.md).
