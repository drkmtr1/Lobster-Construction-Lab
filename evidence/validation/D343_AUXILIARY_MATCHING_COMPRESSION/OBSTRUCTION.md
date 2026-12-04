# D343 all-choice obstruction for the auxiliary lift-and-compress architecture

## 1. Family and complete matching split

Take the named hub u, n−1 unit arms u–a_i–b_i and three actual direct leaves, with

    n=720+5355j, j≥0.

These originals are graceful by the independently supplied D313 unequal-lane construction. We show that no D343 auxiliary compression works on them, across all actual nonleaf-saturating matchings and graceful quotient rank assignments, with either lift orientation.

The edge matched to u determines the two possible classes. If u matches a direct leaf, each a_i matches its own b_i and there are two unmatched leaves, both at u. The quotient is a star with r=n+2, so its center is at rank zero or r−1. In the first case the folded modulus is 2n+3, congruent to 3 modulo 5 and to 0 modulo 3. In the second, the effective folded modulus is 2n+1, congruent to 1 modulo 5 and to 1 modulo 3. A nonzero folded doubling permutation has at most one fixed point, available precisely when 3 divides its odd modulus, and has a 2-cycle precisely when 5 divides its modulus. Indeed, fixed residues satisfy 2x=±x modulo M, and a new fixed point of the square satisfies 4x=±x modulo M. A size-two cycle union in the first case is impossible, since there is only one fixed point and no 2-cycle. The second case has neither, including when one of the two auxiliary ranks is the optional exterior rank. This excludes the entire hub-to-direct matching class by the exact star criterion. [D343 star selector](PROOFS.md#5-exact-independent-star-selector-for-one-physical-host).

Otherwise u is matched to one a_i, say a_1 after renaming actual identical unit arms. Every other a_i must match its own b_i. The four unmatched leaves are b_1 at a_1 and the three directs at u. The quotient is again a star, with r=n+3 and original auxiliary lift constant

    c=2n+5=1445+10710j.

In particular c≡0 mod 85, c≡3 mod 7, c≡5 mod 18. The quotient star center must have rank zero or r−1, forced by its maximum weight. Use the global auxiliary complement to put u in the even lane. At center rank zero set M=c. At center rank r−1 reflect the literal coordinates by c−1−x and reindex an old outer rank i as d=r−1−i. The zero host is still u in these reflected coordinates, and the opposite host is M=c−2. Every interior outer index d, coming from i>0, has its usual same-lane label 2d and other label M−2d. Its deleted matching weight, if any, is |M−4d|. Reflection preserves all strict-interior counts and compressed differences, since a reversal of the ordered label list preserves differences of ranks.

For the upper-center case, old rank zero is exterior. If genuine, its even connector contains all four deletions and is rank-exact, leaving the interior four-deletion problem. If a direct auxiliary pair, its deleted label −1 and weight c lie outside all relevant cut counts, and its connector is rank-exact with the other three deletions interior. If the b_1 pair is exterior, its surviving endpoint is −1, its opposite host M and its deleted label M+1. Its own interval (−1,M) contains the three interior deleted labels, and all three of their weights are below that connector's old weight c−1. Thus its connector is rank-exact. The remaining three deletions are all at the zero host, demanding a size-three cycle union modulo M. There is only one nonzero fixed point and no cycles of length two or three for M=c−2, as shown below, so this is impossible.

## 2. Interior notation and possible reorderings

In the remaining cases put b=(M−1)/2 and use index d∈[1,b]. The three possible effective situations are (M,h)=(c,4),(c−2,3),(c−2,4). The special opposite-host b_1 rank is R∈[1,b]. The h−1 distinct direct ranks form D⊆[1,b] excluding R. The two relevant sets are

    L={2R} ∪ {M−2s : s∈D}
    W={|M−4s| : s∈D∪{R}}.

All L lie strictly between 0 and M, all W are distinct odd values below M, and none of these holes is a surviving endpoint. Put G_d=|{ℓ∈L:ℓ<2d}| and F_d=|{w∈W:w<2d}|. For d≠R the actual deletion count is G_d, while at the special edge from M to M−2R it is

    C_R=|{s∈D:s<R}| + 1[4R>M].

Set G_0=F_0=0 and note G_b=F_b=h when R<b. When R=b, G_b=h−1 because the even hole equals 2b. F increases by at most one per unit index. Among d≠R the actual compressed differences 2d−G_d are strictly increasing. Across one step avoiding R, at most one odd deleted value can enter and the only even deleted value 2R does not enter. Across the skipped index R, at most three deleted values enter over a span of four. Hence every successful order preserves the relative order of all edges other than R. The displacement theorem restricts R to a move of at most two, with the intervening edges shifting by one. Moving forward two would require h=4, C_R=0, F_{R+2}=4 and G_{R+2}=F_{R+1}+2≥5, impossible. Moving backward two requires C_R=4, F_{R−2}=0 and G_{R−2}=F_{R−1}−2<0. It suffices to exclude each adjacent move and rank preservation.

## 3. Adjacent backward move is impossible

If R moves to R−1, then G_{R−1}=F_R−2 and C_R=F_{R−1}+2. At R−2 there is equality G=F, using index zero if needed. Monotonicity of G and unit increments of F force W to contain the two odds 2R−3 and 2R−1. Consequently C_R−G_{R−1}=3.

If 4R<M, then C_R≥3 means all three directs have s<R. All their weights and the special weight are M−4s, together in one residue modulo four. They cannot contain those consecutive odds.

If 4R>M, C_R is either three or four. Write r'=b+1. The rank threshold for inclusion in G_{R−1} is s≥r'+1−R, so directs not counted there satisfy s≤r'−R. In the C_R=3 case G_{R−1}=0, all directs satisfy that bound and therefore are below R because r'−R≤R and s≠R. It follows that h=3. Such directs are in the low branch s<M/4: when r'−R=R the strict bound s<R suffices, and otherwise r'−R<M/4+1/4 and integrality with odd M gives the same conclusion. In the C_R=4 case G_{R−1}=1, so two directs are low by this bound and all directs are below R. Any high-branch direct s<R has weight 4s−M≤2R−5 since M≥2R+1. Therefore in both cases the only possible high-branch contributor at one of the two required consecutive odds is θ(R). This forces M=2R+1 or 2R+3. The respective bounds r'−R are 1 or 2. Two distinct low directs are impossible in the first case. In the second they are 1 and 2, yielding weights 2R−1 and 2R−5. For h=3 the latter contradicts F_{R−2}=0. For h=4, the third direct s satisfies 2<s<R, which gives weight at most 2R−5 in either folded branch. This adds a second weight below 2(R−2) and contradicts F_{R−2}=1.

## 4. Adjacent forward move is impossible on both moduli

If R moves to R+1, then G_{R+1}=F_R+2 and C_R=F_{R+1}−2. The index R+1 is not the last, since G_b=F_b=h and a step of F is at most one. Equality G_{R+2}=F_{R+2} forces W to contain both 2R+1 and 2R+3, using monotonicity of G and unit increments of F. Thus G_{R+1}−C_R=3.

If 4R>M, the special even hole contributes to both counts, so equality requires h=4, C_R=1, and all three directs above R. Their weights lie on the high branch and are spaced by multiples of four, and θ(R)<2R. This cannot give both of the consecutive odds.

Suppose 4R<M. A direct contributes to G_{R+1} iff s≥b−R, and b−R≥R. If C_R≥1, it must be 1, with G_{R+1}=4, which would put every direct at or above b−R. This contradicts a direct s<R. Thus C_R=0, G_{R+1}=3, F_R=1 and F_{R+2}=3. Exactly two directs are at or above b−R and are in the high branch s>M/4. If θ(R) is neither consecutive odd, the two odds must be from one low direct s_L>R and one high direct s_H≥b−R. The high inequality follows because a low direct is not one of the two large directs and there are at most three. Write the low and high weights as 2R+k_L and 2R+k_H, where {k_L,k_H}={1,3}. Then

    M≥6R+k_L+4,    M≤6R+k_H+2.

This forces M=6R+5, k_L=1 and k_H=3. The other large direct has rank at least 2R+3 and weight at least 2R+7. Now no weight is below 2R, including θ(R)=2R+5, contradicting F_R=1.

Hence θ(R) provides one of the consecutive odds and M=6R+1 or 6R+3. The modulus c is 5 modulo six and is excluded. For M=c−2 only M=6R+3 is possible. Then θ(R)=2R+3 and the direct producing 2R+1 has s_1=2R+1. Write the other large direct s_2=2R+j with j≥2. Its weight exceeds 2R+3. For h=3 that contradicts F_{R+2}=3. At h=4 the remaining direct s_3 gives the sole W below 2R. The direct deletion at s_2 gives the sole L below 2R and the deletion at s_3 the sole L above 2R+3. Since the remaining upper W is the weight at s_2 and threshold counts agree outside the swap interval, the sole low values agree and the sole high values agree. The low comparison uses also G_R=F_R=1, and the high comparison starts with G_{R+2}=F_{R+2}=3. Thus s_3=2R+3−2j and

    |−2R−9+8j|=2R+3−2j.

The negative sign gives j=1, excluded, and the positive sign gives 10j=4R+12. This yields R≡2 mod 5 and M≡0 mod 5. But c−2≡3 mod 5. This completes the exclusion of the reordered cases.

## 5. Rank-preserving case and folded path arithmetic

For the threshold counts G, replace 2R in L by 2R+1. This pseudo-multiset P has the same strict counts at all even thresholds. At d≠R rank preservation forces P and W counts to agree. Thus their occupancies can only differ at the two odd bins 2R−1 and 2R+1. If ε=C_R−G_R, the change increases the lower bin by ε and decreases the upper one by ε. Because W has multiplicity at most one and P's upper bin includes the substituted 2R+1, ε can only be 0 or 1. This proof also covers the last possible R, using the equal total counts after the last bin. Mapping an odd value to its folded rank by M−2x, we conclude

    μ(D ∪ {R}) = D ∪ {T},   T=b−R+ε,   μ(x)=min(2x,M−2x).

The right set cannot have duplication with D because W has h elements. The map μ permutes [0,b] and fixes 0. Thus no T=0 occurs in a candidate. When R≠T, follow μ starting at R. The only allowed endpoint without an outgoing arc is T. A repeated vertex would create a vertex with two preimages from the path, or force R into the image, both impossible. If R=T, follow the entire cycle through R, including its return edge. In either case let k≥1 be the number of arcs. Then k≤h, μ^k(R)=T, and k−1 intermediate direct ranks are consumed. The h−k other directs have one incoming and one outgoing arc each, forming closed cycles.

In addition to the length-one and length-two criteria from §1, every nonzero 3-cycle requires 7 or 9 dividing M. The third iterate fixes a folded residue only if 8x=±x mod M, equivalently 7x or 9x is divisible by M. If the additive order of x is only 3, the folded class is already fixed. Hence for M=c there is no cycle of length one or three, and for M=c−2 there is exactly one nonzero fixed point M/3 and no cycle of length two or three. In all cases k=1 is excluded by the remaining cycle count. The only possible path lengths are

| Effective modulus and h | k | Required extra cycle ranks |
|---|---:|---|
| c, 4 | 2 | M/5 and 2M/5 |
| c, 4 | 4 | none |
| c−2, 3 | 2 | M/3 |
| c−2, 3 or 4 | 3 | none for h=3, M/3 for h=4 |
| c−2, 4 | 4 | none |

To check each path, folding 2^kR modulo M gives precisely one of the two signed affine expressions for μ^k(R). The equation μ^k(R)=b−R+ε then takes one of the forms

    2(2^k+1)R = yM−1+2ε  (positive slope)
    2(2^k−1)R = yM+1−2ε  (negative slope)

for odd y in [1,2^k−1]. This follows by taking the nearest multiple of M to 2^kR; it is unique since M is odd. The following arithmetic disposes of all possibilities. In the surviving residue branch in each row, the displayed D is forced by the intermediate folded ranks and the leftover cycles. The counts C_R and G_R follow by testing each listed s against R and b−R, and including 1[4R>M] in C_R. All comparisons are strict as needed for M≥1443.

| Modulus and k | Residue restriction on the two slopes | Forced D if any | (C_R,G_R) |
|---|---|---|---|
| c, 2 | Positive is impossible modulo 5. Negative modulo 6 requires y=1, ε=0 and R=(M+1)/6. | {2R,M/5,2M/5} | (0,2) |
| c, 4 | Positive fails modulo 17 and negative modulo 5, since both divide M. | none | — |
| c−2, 2 | Negative fails modulo 3. Positive modulo 5, with M≡3, requires y=3, ε=1 and R=(3M+1)/10. | {M−2R,M/3} | (1,2) |
| c−2, 3 | Positive fails modulo 3. Negative modulo 7, with M≡1, requires y=1, ε=1 and R=(M−1)/14. | {2R,4R}, plus M/3 when h=4 | (0,0) |
| c−2, 4 | Negative fails modulo 3. Positive modulo 17, with M≡−2, requires y=9, ε=1 and R=(9M+1)/34. | {(16M−2)/34,(2M+4)/34,(4M+8)/34} | (3,1) |

In the last row, successive folding branches are M−2R, then M minus twice that value, then double the result. In the first row b−R=2R−1, so the intermediate 2R is counted in G_R. Each row with a candidate gives C_R−G_R different from the required ε. Rank preservation is impossible, completing the all-choice obstruction. The proof bounds and eliminates a finite set of exact affine cases for an infinite family; it does not enumerate graph labelings.

## 6. Consequence at the exact scope

This excludes a universal independent selection theorem within the D343 architecture even if every smaller quotient gracefulness premise can be supplied. It is stronger than failure of particular sweeps, ranks, deletion counts or a rank-preserving-only rule. The family has independent ordinary supply, and the proof places no restriction on other augmentations, unequal lane lifts, non-rank reconstruction after deletion, or a theorem that bypasses these already supplied originals. The reviewed result meets the symbolic exit; the conditional roster remains unreleased.
