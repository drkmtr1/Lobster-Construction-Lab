# D249 — Complete independent one-triple supplement

For arbitrary positive odd compulsory quotas \((q,v,a,b)\) at \((L2,H5,L6,L7)\), with \(v\ge a\ge b\), and arbitrary positive odd exterior quota \(t\) at L5, the movable \(g=6\) core supplies L3 at quota three and the five other free hosts at quota one. Both exact S2 anchors are present. The result uses the three alternative transports in [D249 §4](D249_INDEPENDENT_ANCHOR_RELOCATION.md#4-exact-conditional-one-triple-alternatives) and the explicit small operands below. The rigid shell relation is separate.

## 1. Complete dispatch through the retained suppliers

For \(v\ge11\), use the D247 even shared reservoir on UNIT_SHARED. For \(v\le9\) and \(q\ge67\), use D247's dominant-L2 supplier, whose closed midpoint has a residual L2 quota at least eleven. For the remaining canonical keys use the [D248 exact source menu](D248_COMPLETE_UNIT_FREE_CORE.md#2-balanced-blocks-and-arithmetic-crosswalk), selecting an alternative operand as follows.

- The even and odd sorted or packed reservoirs, the tail map and the small odd maps use the actual UNIT_SHARED corner rows. Apply the D249 nine-corner repair after giving L5 its actual quota. For \(q=1, v\ge5\), D247's right-only reservoir also uses those corners.
- The dominant-L2 supplier uses a closed midpoint with its added blocks. Insert the D249 L3 identity column at the closed boundary. For \(a=b=1, q\ge11\), D247's three-variable supplier has the same closed boundary.
- For either D248 raw three-band family, widen the actual central band by the D249 H5/L5/L3 exchange. This uses the requested \(t\) directly.
- If \(a=b=1\) and \(v\ge5\) then the odd sorted reservoir provides a corner-bearing source at any \(q\). When \(a=b=1\) and \(v\in\{1,3\}\), the remaining \(q\) are 1, 3, 5, 7 and 9. At \(q=1\) the shared source grows H5 and L5 alone, retaining the corners. At \(q=3,5,7\) use §2. At \(q=9\) use §3.
- The only other binary cases have \(v=3, a=3, b\in\{1,3\}, q\in\{1,3\}\). For \(q=1,b=1\) the odd reservoir guard is satisfied. For \(q=3\), the odd matching maps are \(f\to e\) given by \(0\to2,2\to0\) when \(b=1\), and by \(0\to2,1\to4,2\to0\) when \(b=3\). The half widths are three and four respectively. These maps have the exact shifts \(-2,+2\) and \(-2,+2,+3\), with no duplicate coordinate. Both yield the corner-bearing source and retained skew exterior growth. The last case \(q=1,v=a=b=3\) uses §2.

This dispatch uses the canonical order throughout the accepted D248 bound and on its outside-bound suppliers.

## 2. Calibrated hand sources already carrying the triple

Each row of the table starts at \(v=t=1\), has L4(2,1), and lists the other low rows and all four high rows. At L2, each displayed input \(i\) uses \((i,i+1)\). At L3, each displayed index \(i\) uses \((i,i)\). An unlisted multiplicity is one.

| \(q,a,b;F;(I,W)\) | L1 | L2 inputs | L3 identities | L5 | L6 | L7 | H1, H3, H4, H5 |
|---|---|---|---|---|---|---|---|
| \(3,1,1;15;(6,4)\) | (9,11) | 1,11,12 | 0,6,14 | (10,8) | (8,5) | (13,9) | (3,10),(4,7),(7,3),(5,4) |
| \(5,1,1;17;(7,5)\) | (12,14) | 1,3,8,11,14 | 0,7,16 | (15,13) | (13,10) | (10,6) | (4,11),(5,8),(9,3),(6,5) |
| \(7,1,1;19;(8,6)\) | (9,11) | 1,3,4,13,14,15,16 | 0,8,18 | (12,10) | (10,7) | (17,13) | (5,12),(6,9),(11,3),(7,6) |
| \(1,3,3;17;(7,5)\) | (13,15) | 12 | 0,9,16 | (14,12) | (5,2),(6,3),(8,5) | (10,6),(11,7),(15,11) | (1,14),(3,10),(4,8),(7,4) |

In each operand the inputs and the weights each run through \([0,F-1]\) once. In the first three operands the early low weights are precisely \([0,W-1]\setminus\{3\}\) and late-input H4 gives weight 3. In the fourth the early low weights are 0 through 3 and late-input H5 gives weight 4. The other high inputs are early and their weights are at or above \(W\). All late low rows have weights at or above \(W\). The low displacements and high sums agree with \(3-k\) and \(F-1-k\), and the displayed terminal L3 identity is the actual maximum.

Thus \(W-I=-2\) and \(I+W=F-5\) are exact shared-cut identities. Apply the [D247 shared gap](D247_SHARED_HIGH_RESERVOIR.md#1-shared-h5-reservoir-and-exact-exchange) with \((t-1)/2\) reflection pairs converted to L5 identities relative to the gap and \((v-1)/2\) pairs kept at H5. This grows L5 and H5 independently and preserves the triple, all other demand counts and both anchors. The last operand is allowed before the H5 increase even though its initial H5 quota is below its L6/L7 quotas. At the final canonical target, H5 has the requested maximal quota.

## 3. The closed midpoint at \(q=9\)

With \(v=1\), use the D246 literal closed prefix, its width-nine raw center at \(t=1\), and its exact inner skew \((4,2)\) for every larger \(t\). With \(v=3,t=1\), use the same prefix and width-eleven center. The special midpoint rows are

```text
L6(3,0)  L7(10,6)  H3(5,2)  H5(1,4),(0,5),(4,1)
```

The default L2 rows are \(i\to i+1\) for \(i=2,6,7,8,9\). The special weights are \(0,6,2,4,5,1\), and the default weights are \(3,7,8,9,10\). These partition the center exactly, with the prescribed host equations and counts. With \(v=3,t\ge3\), instead start from the width-nine \(v=t=1\) midpoint. Grow L5 by two at the inner skew \((4,2)\), retaining the same thresholds. The width is now eleven and \(I+W=6=11-5\), so the shared gap gives the remaining L5 increment and H5 increment two. Neither construction changes the closed reflected prefix. Insert the L3 identity column at that closed boundary for the two additional L3 rows with both anchors still exact.

## 4. Physical consequence

Place the numerical pair (L3,H3) on the same physical side as the one actual free triple, assigning that branch to L3 and its actual unit partner to H3. The other two free pairs and all actual singles retain lawful side assignments. The D249 named cap join, both anchor replacements, literal exterior exchange, arbitrary left flank growth and physical reversal follow with the same incidence rules. This supplies all six one-triple physical binary free keys, including under any admitted D236 restoration with this remaining core. Together with the 28 rigid-shell keys it proves unconditional supply for 34 of the 44 physical binary free keys. Eight total-two and two total-four keys remain open, along with general bounded-free supply.
