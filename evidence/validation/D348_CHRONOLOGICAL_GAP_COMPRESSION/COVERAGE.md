# D348 independent coverage synthesis

## 1. A repeatable two-port supplier with arbitrary equal local quotas

Use a genuine witnessing sweep of the actual nonleaf core. At a path vertex p assign the actual off-path core leaf b, then follow a bare physical path of length ℓ=2v+1 to q, then assign the actual off-path core leaf d at q. The path segment has no other leaf assignments or unresolved host receipts. Assume v is a positive multiple of three, so ℓ≥7. The distinct actual hosts b and d each have w original pendants for any positive integer w. What follows d can be any actual suspended sweep suffix with k≥0 edges and an independently supplied internal packing of T≥0 holes entirely in its retained interval. This means all remaining pendant labels and missing weights use that interval's own resources and exact actual quotas.

Use coordinates local to p and reflect the retained interval if p is active-high. In p-low coordinates let L=ℓ+k+1. The first assignment places b at raw rank L+1 and removes it at the high end. The following 2v+1 moves start low and end with q active-high at L−v. Then d is assigned and removed at rank v+1. The suffix occupies the exact raw interval [v+2,L−v], of length k. Along the bare path the low gaps have ranks 1,…,v+1 and the high gaps are L,…,L−v+1. Their raw old differences at gaps g and h respectively are L+2−2g and 2h−L−1. These are actual core weights at their removal events.

Choose the two distinct gap ranks
\[
 g=\frac{2v+3}{3},\qquad h=L+v+3-2g.
\]
Writing v=3j with j≥1 gives g=2j+1 and h=L+1−j. Thus each lies in its stated physical range. The high gap's raw difference exceeds the low gap's by 2j+1. The low gap lies strictly below the suffix and the high gap strictly above it, including k=0. The old differences of both gaps exceed every suffix difference. Put w holes in each of the two gaps. Add no other holes to the current block. The suffix translates uniformly by w in the local coordinates, because only the low block precedes it numerically. Its literal differences and its missing-weight indices in the increasing spectrum stay unchanged.

With one-based local block index i∈[1,w], the new source labels are g+i−1 and h+T+w+i−1. The stretched host coordinates are b=L+1+T+2w and d=v+1+w. Send the entire low source block to the actual b pendants and the entire high source block to the actual d pendants. Their literal difference intervals are
\[
 [L+T+w+2-g,\ L+T+2w+1-g],\qquad
 [h+T-v-1,\ h+T+w-v-2].
\]
Let d_g=L+2−2g and d_h=2h−L−1. The identities g+2h=2L+3 and 2g+h=L+v+3 make those intervals exactly [d_h+T+w,d_h+T+2w−1] and [d_g+T,d_g+T+w−1]. Those are precisely the two missing bands, in exchanged order, because the T suffix holes have smaller old weights. Consecutive labels within a host block can be assigned to its actual pendant names in fixed name order. Earlier sweep edges in the physical prefix retain the exact stretched core spectrum.

A local reflection reverses the suffix and the two gap coordinates in the numerical interval when p is high. The existing physical events, old weight order, hole widths, actual receipts and absolute differences are unchanged. Translation back to the true rank coordinates recovers the original names. A bare zero-quota connector can be prefixed to any supplied suffix without adding holes. All the old missing bands are in the retained interval, which may translate, and no outside resource is consumed. These two facts allow composition by backwards induction across any finite prescribed sequence of eligible modules and bare connectors. If two modules share a junction, their end and start leaf events there use distinct actual leaves in the declared order. Their respective bare paths share no edge, and every inside host quota is debited once. Each step returns an internal packing and strictly shortens the remaining list of modules for the next backwards step.

Independent base choices include an empty final suffix at quota-zero q, and a bare terminal path of positive length whose actual terminal host owns all remaining pendants. In the latter place its entire quota as holes in the last gap, using the actual terminal endpoint as the guaranteed host. At the initial actual rank-zero vertex an exact exterior quota can be placed at the consecutive new maximum labels, each giving its own difference. If that vertex is a leaf of the proposed nonleaf core, its quota is positive, so it remains an actual nonleaf of the original. This supplies named original lobsters with arbitrarily many eligible modules, independently variable corridor and connector lengths and independently variable positive w at each module. Equality is needed only within each designated pair. The theorem also composes with any independently packed downstream suffix satisfying the stated internal interface, including heterogeneous quotas there. Arbitrary competitive geometry, unequal quotas within a pair and general independent suffix supply remain separate problems.

For S6 this gives a direct, three-length supplier for central length ℓ≡1 mod 6 with ℓ≥7, independently arbitrary positive start and terminal arm lengths, and the two specified short off-path arms of length one. Take one module with w=1, one exterior at the starting host and the terminal host supplied from the final gap. The central residue does not require a central-to-terminal length inequality or a terminal parity. This is a different region from D346's particular long central own-band construction. [D346 small-quota domains](../D346_MARKED_CORE_LENGTH_COVERAGE/SMALL_QUOTAS.md).

## 2. Exact coverage on every registered fallback ray

Use the named skeletons and ordered length slots in [the fixed register](ORIGINALS.json). For t≥1 every stated length is positive. S1–S3 have the short c arm. S4 has the short c arm beside its always-nonleaf marked arm. S5 has the two short c,d arms. S6 has one short arm at each junction. These are the exact D346 caterpillar admission predicates. None of these assertions uses a trial labeling.

The recipes below start at the named indicated actual outer core vertex, sweep through the junctions and into the terminal arm, and give every path vertex its actual rank by the alternating-extreme rule. Core holes are stretched by D346, independently of their host assignment. Unless marked absolute, the gap indices and labels are local to the retained interval at p, with its current rank as origin. Each starting arm below is even, so p is active-low. A common local translation disappears from each internal difference. The exterior receipt, if present, always uses the actual initial rank-zero host.

### S1

Write the actual a and b arm lengths as 2n and 2u, with n=15t and u=15t+6. Start at a, assign c at p and end at b. After the start, p's absolute rank is n. The raw local ranks of b,c are u,2u+1. Use three singleton high gaps f=u+1, g=u+2, h=2u−2. The actual terminal gap is f, and f<g<h≤2u+1. The other two are actual high-removal gaps with old weights 2g−2u−1 and 2h−2u−1. Use no exterior.

The absolute source labels in gap order are n+f,n+g+1,n+h+2. Assign them to b,a,c, with stretched absolute labels n+u,0,n+2u+4. Their differences are 1, n+g+1=2h−2u+1, and 2u+2−h=2g−2u. These are exactly the three missing values. More generally the same branch solves g−2h=−2u−n and 2g+h=4u+2, hence g=(6u+4−n)/5 and h=4u+2−2g. Its stationary congruence is 5 | (u+4−n), with physical guards u+1<g<h≤2u+1. At the issued ray all guards hold and this is a genuinely new two-arm supply away from the D347 multiples-of-30 subdomain.

### S2

Use absolute ranks in this paragraph. Start at the actual doubled host a with arm 2n, n=15t+6; the other long arm is 2u with u=15t. Assign c at p and end at b. In the unit-quota base take singleton gaps G=n+u, F=n+u+1, H=n+2u+4. They are respectively the penultimate low, final high, and an earlier high gap from the starting arm. For H the zero-based number of preceding high removals is n−3, within the starting arm. The old differences at G,F,H are 2,1,2u+6, and the missing differences are 3,1,2u+8.

The labels at b,c stretch to n+u+1 and n+2u+3, while a stays zero. Give G, F+1, H+2 to b,a,c in order. Their differences are 1, n+u+2=2u+8, 3. Give the second actual pendant at a the new maximum label as an exterior receipt. It creates the same new difference. For the three internal rows, forcing b's weight one fixes G=n+u, and c's difference three fixes H=n+2u+4. The remaining affine row requires n=u+6, exactly the issued ray. No change to the physical doubled-host designation is needed.

### S3

Start b on the even 30t+4 arm, give b its exterior leaf and end at a on the odd tail k=30t+1. Write u=(k+1)/2. After assigning c, put singleton holes at local low gap g=10t+1 and high gap h=25t+2, with g≤u<h≤k+1. The difference ranks are k−2g+2 and 2h−k−1, in increasing order. Assign internal labels g,h+1 to c,a, whose local labels become k+3,u+1. The equations g+2h=2k+3 and 2g+h=k+u+2 give exactly the crossed missing weights. These are the admitted D346 odd-tail operands.

The additional actual junction host p uses a high gap from the final even spine move into p. If n=(30t+4)/2, this gap has absolute index n+k+2 and raw difference k+2. It sits above the entire later retained interval and creates the next largest missing band. Its single source label n+k+4 at p=n gives difference k+4, with both previous holes counted. It preserves the tail calculation and the exterior max at the actual b.

### S4

Start b on the even 30t+12 arm and give b its exterior. After c's assignment, the tail to a has length 2u=30t+2. The actual marked z is its immediate predecessor. Raw local ranks of a,z,c are u,u+1,2u+1. Use singleton gaps g=u−G with G=6t−1, final high f=u+1, and high h=u+H with H=3t+1. All three are in the stated physical ranges; the low weight 2G+2 exceeds the other high weight 2H−1. The missing spectrum is 1,2H,2G+4.

The source labels are g,f+1,h+2. Their actual hosts z,a,c have stretched local labels u+3,u+1,2u+4, respectively. The differences are G+3=2H, 1, and u+2−H=2G+4. The two nonfinal rows give G−2H=−3 and 2G+H=u−2. They uniquely determine the stated integral affine region and respect the physical z port.

### S5

Start b on the even 30t+2 arm and give b its exterior. At p assign the actual off-path leaves c then d, and follow the odd tail 2u−1=30t+1 to a. The raw local ranks of a,c,d are u,2u+1,2u. Place singleton holes at final low f=u and high gaps g=(4u−1)/3=20t+1 and h=g+1. The bounds u+1≤g<h≤2u−1 hold for t≥1. The old high differences are 2g−2u and 2h−2u. Together with the final weight one this gives missing values 1,2g−2u+1,2h−2u+2.

Give local source f,g+1,h+2 to actual hosts a,c,d whose stretched local labels are u+1,2u+4,2u+3. The differences are 1,2u+3−g=2h−2u+2,2u+1−h=2g−2u+1. The last two equations are the independent rational system g+2h=4u+1 and 2g+h=4u. The same recipe works for odd terminal length 2u−1 with u≥4 and u≡1 mod 3, either initial polarity by local reflection, and arbitrary starting-arm length.

### S6

Apply §1 with w=1, v=15t, k=30t+3, starting a at zero and giving it one exterior. Use b and d as actual module leaves, and give c the final-gap source. Then L=60t+5. The two central gaps are g=10t+1 and h=55t+6; the terminal gap is f=30t+4. The old differences at those three gaps in g,f,h order are 40t+5,1,50t+6. The missing weights are 1,40t+6,50t+8. The actual b,c,d coordinates become 60t+9,30t+4,15t+2 in the local interval. Assign g,f+1,h+2 respectively to b,c,d. Their differences are 50t+8,1,40t+6. The two nonfinal equations g+2h=2L+3 and 2g+h=L+v+3 are also the direct rational elimination of its two central locations. This witness uses the entire specified ray, and §1 supplies strictly more than that ray.

## 3. Exact region and limits

In each displayed branch the unknown gap coordinates are either fixed physical events or determined by the displayed independent affine rows. Their right sides and the obtained coordinates are integral affine in t. All range, chronological order, quota and difference ownership guards hold for every integer t≥1. Each sufficient region restricted to its registered ray is therefore the exact interval [1,∞) in residue zero modulo one. The union is already the entire ray. No exhaustive branch menu is needed for this sufficiency conclusion. No other length vector is inferred from the ray result alone. For every formula the inverse D346 sweep expansion yields distinct original labels, the stated missing resources and the entire original edge-difference set. Literal reversal applies the fixed named bijection to every core and pendant vertex, preserving each absolute difference and its occurrence.

The six registered full-domain questions for N remain unresolved. The repeatable supplier gives arbitrary module count, arbitrary eligible central lengths and equal local quotas independently varying across modules, plus any compatible internal suffix. It leaves irregular corridors, general distributed quotas, arbitrary interleavings of active ports and arbitrary unpaired hosts open. D347's adaptive B limitation and retained B suppliers are unchanged. No expansion of the accepted ordinary union or ordinary nongracefulness follows from a restricted allocation interface.
