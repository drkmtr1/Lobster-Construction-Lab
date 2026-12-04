# D347 exact S1 region coverage and small-skeleton consequences

## 1. Zero exterior supplies N at every requested pair of long lengths

Preserve S1's actual junction p and actual core leaves a,b,c with unit quotas and no junction quota. Let the core arms p–a and p–b have lengths 2n and 2u, and p–c have length one. For the required domain both n and u are positive multiples of 15. Orient from the shorter arm so 15≤n≤u, labeling the actual shorter endpoint a and the actual longer endpoint b. Tie in either actual order. The complete sweep starts at a at rank zero, follows a→p→b, and processes c as the off-path core leaf at p. There are s=2n+2u+1 core edges. After 2n moves p is active-low at rank n. The actual ranks of b,c are n+u and n+2u+1. Each name of each long arm stays on its actual path.

Put one hole in each of three gaps. In rank coordinates relative to p these are

\[
g=(2u-n+5)/5,\qquad h=2g-1,\qquad j=u+1.
\]

The two low gaps satisfy 1≤g<h≤u, since g≥(u+5)/5≥4 and h≤(4u−2n+5)/5≤u. Both are integral because 5 divides 2u−n. The third is the final high gap. The old weights at these gaps, in source order, are d₁=2u−2g+2, d₂=2u−2h+2 and d₃=1, strictly decreasing. This follows directly from successive low removals and the last high removal of the even tail. The three literal source labels are x₁=n+g, x₂=n+h+1 and x₃=n+u+3. The stretched hosts are a=0, b=n+u+2 and c=n+2u+4. Give x₁ to the pendant at a, x₂ to the pendant at c and x₃ to the pendant at b. Their actual differences are

\[
n+g=2u-2h+3=d_2+1,\quad
2u+3-h=2u-2g+4=d_1+2,\quad 1=d_3.
\]

These are exactly the three missing weights, with the first two exchanged across bands. All other differences are the stretched original core spectrum by D346. All three actual pendants are internal, so there is zero exterior. This proves N on the entire two-dimensional domain of the D346 one-exterior obstruction, while preserving that obstruction at its exact scope. The same displayed branch works whenever the even half-lengths satisfy its literal guard 2≤g<h≤u and 5 divides 2u−n. There is no need to bound one long length in terms of the other beyond the optional choice of the shorter starting arm.

This is an explicit eliminated region, not a solver-produced operand. Let G₁=n+g, G₂=n+h, G₃=n+u+1 be its absolute gap indices. The assigned hosts are (a,c,b), signs (+,−,+), and π=(1 2)(3). The original affine rows, or direct exact elimination of their displayed linear system, give

\[
\begin{pmatrix}1&2&0\\-2&1&0\\0&0&-1\end{pmatrix}
\begin{pmatrix}G_1\\G_2\\G_3\end{pmatrix}
=\begin{pmatrix}2n+2u+3\\-n-1\\-n-u-1\end{pmatrix}.
\]

The determinant is −5. The second row gives G₂=2G₁−n−1 and the first yields 5G₁=4n+2u+5. The third is the actual final gap. Hence its sole nontrivial integrality condition is 5 | (2u−n). The stable inequalities above fix the physical run and target ordering. All equations were rederived from actual gap and host roles, so the two-cycle is a constructive cross-band exchange with one exact fixed final token.

## 2. Exact adaptive B on this domain

In fact take n,u≥9 divisible by three, still with c of length one and all outer quotas one. On this larger domain adaptive B holds **exactly when one long arm is twice the other**. First D346 excludes one exterior for B: either direction has even terminal length at least 18 divisible by six. These tails satisfy neither k≡2 mod 3 nor k=6, the complete even-tail one-exterior B condition proved in D346. More exterior leaves exceed the unit quota of the forced host. It remains to treat every zero-exterior B placement. [D346 one-exterior proof](../D346_MARKED_CORE_LENGTH_COVERAGE/SMALL_QUOTAS.md#3-exact-one-exterior-limitation-for-s1).

The actual witness path of the core contains the entire nonleaf path. With both long arms present, it begins on one long arm either at its outer endpoint a or just one vertex inward from a. If it starts inward at rank zero, its first sweep leaf is a at rank s. Since there is zero exterior, numerical complement through m gives a raw rank complement s−r and preserves B. The complemented first rank-zero endpoint is a. Its first edge may be read as a spine move into the inward vertex at rank s, with the same nested interval and physical active host for every later step. Continuing the complemented sweep gives the same rank vector as the outer-start path. The last assignment to b may be called a move or a leaf assignment without changing the gap. Thus, up to complement and the actual choice of starting arm, we may start at a at rank zero. Do not require the starting arm to be shorter in this necessity proof.

Write r_a=0, r_b=n+u and r_c=n+2u+1 for these ranks. After removing c at p, in the remaining 2u tail moves the low gaps have absolute index n+t+1 and the high gaps have index n+2u−t, for zero-based preceding counts 2t and 2t+1 respectively, with 0≤t<u. For each step let H be the guaranteed opposite endpoint of the new gap and let S be the stretched span of the previous smaller interval. The band consists of distances [S+1,S+w] for width w. If an actual host is on the same side of the gap as H, every distance there is shifted from the H distance by the same signed coordinate difference. To hit even one required weight the absolute shift is at most w−1. Distinct core ranks are at least their rank distance apart in stretched coordinates. This comparison applies without knowing the other gaps' widths.

### The terminal host uses the last gap alone

The host b remains in the retained interval at every gap before the final one. Through the entire prefix and removal of c its rank distance from the opposite endpoint is at least u. Indeed the low endpoints in that prefix are at most n, while the high endpoints used opposite a low gap are at least n+2u+2. At the removal of c the opposite endpoint is p of rank n. In a tail step with old difference d, b's rank distance from H is ⌊d/2⌋, by the two alternating endpoint formulas. This also applies at d=1 with b itself opposite the final gap. Since w≤3, b can use only a band with d≤5. Both endpoints of any such gap are within three ranks of b. The closest possible source in it gives difference at least u−1≥8 to c and at least n+u−2 to a. These lower bounds use the strict interior of the gap and monotone rank stretching. The largest missing weight of that band is at most d+2≤7, since the original has only three hole tokens. Thus neither other quota host can share it. The band used by b has width one, forcing b=H and d=1. It is the final high gap.

### The other two hosts must share a width-two gap

Suppose both have their own singleton bands. The rank-zero a can use only a low-removal gap. A high-removal gap, including the removal of c, has a different low opposite endpoint, so its singleton same-side shift is nonzero. Before c's assignment it remains on the retained side and is never the guaranteed endpoint; at its own removal its distance to an adjacent singleton hole is only one. Its old removal edge has weight rank 2u+1. After that, c cannot take a singleton in a low-removal gap, being strictly beyond the high guaranteed endpoint. Thus c takes a high removal at even tail move 2t, with 1≤t<u because b already uses the last. All other holes are below that gap, including a's low gap and b's final gap. Hence the stretched distance from c to the upper gap endpoint equals the raw rank distance t. For c to serve this singleton on the opposite side it must be at distance exactly S beyond that endpoint, where S is the smaller stretched span. The old subsequent span is 2u−2t, and it gains the b hole and possibly a hole from a later event. Therefore

\[
t=2u-2t+1+\delta,\qquad \delta\in\{0,1\}.
\]

This forces 3t=2u+1+δ, impossible when 3 divides u. Thus a and c must share a single width-two gap, with b still alone in the last band.

### The shared gap forces the ratio

Before c is removed it is in the retained interval. For a prefix high removal the guaranteed low endpoint is too far from c to permit shift of at most one. For a prefix low removal after 2t prior moves the rank distance from c to the guaranteed high endpoint is n−t. Only t=n−1 is possible. That gap has raw index n and old difference 2u+3. Its sources are n,n+1 because the final b hole is numerically later. The only smaller-band hole is b's, so S=2u+3. Host c is one unit toward the gap from H, with b's internal hole shifting c and H equally. It must take the smaller available difference S+1, leaving a to supply S+2 from label n+1. This would give n=2u+4, impossible for n,u divisible by three. At c's own removal its distance to any source in the new width-two gap is at most two, below the band. Thus the shared gap is later.

After c's removal a cannot use a high-removal width-two band, because its low host H has rank at least n. In a low removal after 2t prior tail moves, c is t+1 ranks above H at the high end. Hence t=0. The band is the first tail gap, with absolute index n+1. Its sources are n+1 and n+2 and its weights are 2u+1 and 2u+2. The c label is n+2u+4. It must take n+2 to produce 2u+2, leaving n+1 at a, which gives the remaining 2u+1 exactly when n=2u. Conversely that equality permits these assignments and the final singleton from b at n+u+2 to its pendant n+u+3, giving difference one. The exact missing-weight inventory and every actual incidence then hold by D346. This proves the ratio-two criterion with either named orientation and excludes all other B placements in the stated domain.

## 3. Consequences for geometry and the portfolio

On the entire multiples-of-30 domain, N is independently supplied, while B holds exactly at ratio two in either direction. Thus outside the two ratio lines every nested graceful labeling on these originals uses cross-band allocation. This is an all-placement exclusion of B, and the ordinary original is supplied by N. In the S1 length section with third arm fixed at one, B is not eventually invariant under a positive step in a single long coordinate, even when both long lengths are sufficiently large. For any proposed step P, start at a large ratio-two pair of multiples of 30. Increase the longer coordinate by lcm(P,30) using steps of P. The endpoint stays in the multiples-of-30 domain but loses the ratio-two condition. This is compatible with eventual periodicity along each fixed ray.

The independently constructed N region transfers with exact named quotas in three other skeletons. In S2, if the doubled host is the actual chosen starting a, append its second leaf at the new maximum, using the same new weight. This one exterior receipt preserves all prior core bands and the cross-band exchange. In S3, put a new singleton internal hole at the gap removed by the actual spine move into p. That move is even and removes the previous high endpoint. The new gap lies above the retained interval containing every later core event and chosen hole, and uses p as the guaranteed low host. Its pendant difference is exactly its own new band. Neither a=0 nor any later label changes, and the new weight is above all later bands. Thus zero-exterior N holds on the entire same multiples-of-30 domain with the added actual junction quota. D346 already supplies one-exterior B on that S3 length subdomain. In S4 place the mark z at a positive even distance along the starting arm from a, before reaching p. Inserting its single hole in the gap removed by the spine move into z gives the same guaranteed-anchor and outside-interval argument. This supplies zero-exterior N for the stated shorter marked starting arm, with both total long arm lengths multiples of 30 and c short. Each transfer retains all old actual core vertices, preserves the exact new host and changes no unrelated incidence.

| Skeleton | Reviewed D347 disposition |
|---|---|
| S1 | Exact N and exact adaptive B on the two-dimensional multiples-of-30 domain, plus the larger stated B and branch-specific N domains. Complete admitted-domain N/B still open. |
| S2 | N region with the additional natural exterior at the doubled starting host. Other complete admitted-domain claims remain open. |
| S3 | Independent zero-exterior N on both long lengths divisible by 30, with c short. Complete admitted-domain answers remain open. |
| S4 | Independent zero-exterior N when the marked host is at an even distance along the specified starting arm. Other lengths and complete coverage remain open. |
| S5 and S6 | Exact common elimination applies to all length variables. Preserve the D346 constructive subdomains. No new complete-domain claim is made. |

The proximity test for any same-side host and the exact restriction to a physical run or gap generalize to fixed Q. Position isolation of the terminal band, the two remaining unit-host cases and the particular congruence and ratio calculations depend on Q=3 and S1's structure. None of these facts proves adaptive B insufficiency across every ordinary construction or proves any ordinary nongracefulness. [Prior small-quota portfolio](../D346_MARKED_CORE_LENGTH_COVERAGE/SMALL_QUOTAS.md) · [General elimination](PROOFS.md).
