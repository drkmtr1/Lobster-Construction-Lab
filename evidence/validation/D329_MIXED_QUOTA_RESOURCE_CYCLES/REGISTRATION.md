# D329 named roster, analytic closure and exact Discovery envelope

The only registered roster is X1–X6 as issued. Names are `p0,p1,...` in path order from actual root `p0`, `cI` for the I-th actual branch, `cI:lJ` for its J-th terminal, and `dJ` for a direct leaf at `p0`. An independent literal reversal reverses the displayed path names and retains each branch/terminal/direct name at the transported physical incidence. The identity, all incidences, path coordinates and quota order are frozen before the literal witness cross-checks. X1, X2 and X6 use the stated compact path placements, and X3/X4/X5 use the stated dyadic consistency. The path label/edge palettes are respectively {1}, {1,2}, {1,2,4}, {1,2,4,8}, {1,2,4}, {1,2,3}, checked by consecutive differences. [Proofs](PROOFS.md) · [Immutable roster](ORIGINALS.json).

| ID | F max | Declared complete-domain analytic dispositions | Bounded computation |
|---|---:|---|---|
| X1 | 2 | E,P2,P3,P4 yes. D,C no. | None |
| X2 | 5 | E,D,C,P2,P3,P4 yes. | None |
| X3 | 0 | E,D,P4 yes. C,P2,P3 no. | None |
| X4 | 0 | E,D yes. C,P2,P3,P4 no. | None |
| X5 | −1 | All no at fixed prefix. | None |
| X6 | 0 | E,D,P3,P4 yes. C,P2 no. | None |

For X1 the all-high and quota-three-low sorted bounds are 2 and −1. X2 has terminal resources 3 through 8, and sorted center resources 10 through 13 with quotas 1,1,2,2, yielding 5. For X5 the all-high maximum is \((10+11+3\cdot12)-2(3+5+6+7+8)=-1\); the quota-three-low orientation gives \(-3\cdot3-2(5+6)+11+12=-8\). Quota-one endpoints dominate, so X5 cannot complete at the fixed prefix. This excludes no ordinary original.

## X1 slack certificate and X2 closed certificate

For X1, replace each actual center coordinate by the largest resource \(g\) of its own branch, without moving resources between branches. A non-high center \(c=g-d\), \(d>0\), incurs loss \((t+2)d-2H\) from that all-high value, where \(H\) is the sum of its terminal excesses above \(c\). This follows by subtracting \(F_i(c)=(t+2)c-2\sum A_i+2H\) from the expression at \(g\). For quota one the loss is \(d\); for quota two it is at least 2, because one high terminal gives \(2d\), while two high terminals have total excess at most \(2d-1\). For quota three with one or two high terminals, the loss is at least 3: one gives \(3d\) and two give at least \(d+2\). Quota three cannot have all three terminals high in any scalar-zero placement, since replacing the other two centers by their group maxima increases the scalar and the quota-three-low orientation has exact upper bound \(-1\).

Consequently in any exact completion the quota-three center is high and at most one of the short-quota centers is not high. The all-high surrogate must attain at least 0 and at most 2. Its centers must be the largest three resources \(8,9,10\), since swapping any smaller center across a terminal increases the linear objective by at least 3. They have respective coefficients 1,2,3 on quota order. The possible positive surrogate values are 2 for centers \((8,9,10)\), and 1 for either adjacent transposition. The three other orderings have weighted loss 3,3,4 and are negative. No surrogate is exactly zero, proving \(D\) and \(C\) fail.

A non-high quota-two center could only have loss 2 at the sorted surrogate, with maximum 9 and the quota-one center 8. With one high terminal this forces \(d=1,c=8\); with two it forces the upper pair \(9,8\) to appear in that branch for the loss to be minimal. Both conflict with the other center. Thus the quota-one center is the non-high center. At sorted surrogate its literal center is 6 with terminal 8. The swapped orders force either a quota-one center equal to the quota-two center 8 or center 7 with terminal 8 and forbidden prefix weight 1. At the surviving frame, the actual centers in quota order are \(6,9,10\). The quota-one arc is \(8\to2\). Image 8 then requires source 2 at center 10. Among remaining sources \(3,4,5,7\), the quota-two center 9 can only use 4 and 5, exchanging them. Center 10 exchanges 3 and 7. Thus the exact resource permutation comprises three two-cycles and establishes E and P2 through P4. This resolves the fixed-prefix discriminator without a search.

For X2 attach unit terminal 4 at center 8, unit terminal 5 at center 10, terminals {3,9} at center 12, and terminals {6,7} at center 13, with direct label 11. Each branch has exactly its own terminals as weights. This explicit closed completion proves all six positive predicates. No census is claimed.

## Three forced-bank cases

For X3, the forced terminal set is {3,5,6,7} and the center set is {9,10,11,12}. Cycle $3\to6\to5\to7\to3$ uses distinct sums (9,11,12,10). A two-cycle would require the same unit center on both arrows and is impossible in these downward banks. Only 5 and 6 can loop. A possible cycle decomposition of length at most three would need a triangle and one loop, or all loops. Loop 5 leaves a triangle including 6+7=13. Loop 6 leaves one including 3+5=8. This proves the registered contrasts.

For X4 the corresponding sets are {3,5,6,7,9} and {10,11,12,13,14}. Cycle $3\to7\to6\to5\to9\to3$ supplies the five required sums. Required sums 11 and 13 force edges 5–6 and 6–7. Each vertex on these edges must participate in the directed permutation beyond a loop, while 3 and 9 cannot loop by size. Downward unit two-cycles are impossible. Only length five can cover all five names without a loop or a two-cycle. This is an actual hole-compensating result without direct reserve on the supplied noncompact prefix.

These two noncompact prefixes do more than leave harmless holes. With the same \(b,k,q\) and common unit quota, a compact palette \([1,b]\) would give \(F_{\max}=-2\) for X3 and \(-10\) for X4 by the exact formula. Their actual dyadic prefixes instead allow the exact fills above. This contrasts prefix palettes at the fixed architecture, without forcing noncompactness in ordinary gracefulness or at other roots.

For X6 the terminals are $4+i$ for $i=0,\ldots,6$. Permitted distinct index sums are 3 through 9. Triangles $(1,2,6)$ and $(0,4,5)$, and loop 3, use respectively sums {3,8,7}, {4,9,5}, {6}. At most three indices can loop, and no two-cycle can use distinct unit centers, so P2 and C fail. Each positive uses the exact forced bank, actual physical branch names by ascending center and canonical terminals.

The equality control $B=2,k=5,q=0,t=1$ needs index sums 2 through 6 on indices 0 through 4. A loop is possible only at 1,2,3. No downward unit two-cycle is possible. A bound of three would require five loops or a triangle and two loops. Loops (1,2) leave the pair sum 3+4=7 in the triangle, loops (1,3) leave sums 0+2=2 and 2+4=6 already consumed, and loops (2,3) leave 0+1=1. The cycle $0\to3\to2\to4\to0$ with loop 1 gives sums 3,5,6,4 and 2. This separates exact equality supply from a three-cycle cap.

## Traversal and charge

The reviewed symbolic arguments decide all registered predicates, so **no Discovery release** is needed. No source order, quotient or pruning was exercised through a traversal. The preselected method would have taken canonical injective center tuples, ascending within each equal quota class, one actual direct subset and each remaining color with quota for the next ascending terminal label. This is included to retain the issued comparator and check the planned bound. The orbit proof in [capacity](PROOFS.md#exact-scalar-bound) retains the literal branch automorphism and leaves all registered predicates invariant.

Center choices and direct subsets give $F=(R)_k\binom{R-k}{q}/\prod_t g_t!$ before allowed analytic reductions. Partial color words are bounded by $P=\sum_{a_i\le t_i}(\sum a_i)!/\prod a_i!$. A frame submission and each attempted arc count once in each state counter. Each partial word has at most $k$ attempted arcs, so the bound is $F(1+kP)$. Charge the frame generator, rejected images, checker, serialization and admission separately as events.

| ID | Planned quotient frames | Partial words per frame | Both planned state bounds |
|---|---:|---:|---:|
| X1 | 504 | 189 | 286,272 |
| X2 | 13,860 | 523 | 29,008,980 |
| X3 | 1 | 65 | 261 |
| X4 | 1 | 326 | 1,631 |
| X5 | 1,512 | 64 | 291,816 |
| X6 | 1 | 13,700 | 95,901 |
| Total | 15,879 | | 29,684,861 |

After the first symbolic reductions, the prospective X1/X2 envelope would have been 14,364 frames and 29,295,252 states in each counter. These counts are bounds on an unvisited computational traversal. All counts for actual scientific frames, states, starts and caps are zero. The negatives above follow from scoped proofs rather than computational exhaustion.

## Independent release and accounting

The issued Discovery option would require a single controller and serial worker in the applicable 512 MiB/process and 1 GiB native Job, actual affected fixed controls, fresh source/environment binding and distinct mathematical/implementation readiness PASS. No worker or native admission controller started. Computational admission, fixture suites, and scientific promotion were not invoked. All explicit symbolic controls and literal certificates retain their proof scope.

Original authority remains per case 32M states each, 15,000 frames, 5B events, 900 CPU seconds, 1,200 active wall seconds, 256/32 MiB input/output. Original phase limits for preparation, initial science, three repairs, qualifying rerun and final closeout are preserved as issued in the packet. The initial phase maxima are 3,600 CPU seconds, 4,800 active wall seconds, 35M states each, 15B events, 1,536/192 MiB. Aggregate 7,650 CPU seconds, 12,300 active wall seconds, 69.5M states each, 21.2B events, 3,584/512 MiB. Six initial starts and 16,000 frames plus at most one qualifying rerun of one affected case with aggregate seven starts and 31,000 frames. Three independent defect-only reserves, separately budgeted, retain their original caps and predicates. The 20-hour clock is continuous. [Intake](INTAKE.md).
