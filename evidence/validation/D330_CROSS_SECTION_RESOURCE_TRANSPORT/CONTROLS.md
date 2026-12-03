# D330 literal symbolic controls

The collapse and reversal logs record every actual incidence \((p_i,u,\ell)\) and its exact inverse. For singleton use label 0. For an edge with both endpoints on the witness use 0,1. Direct-only and empty sections use the independent alternating sweep without a changed edge. A section with both terminals and zero-quota direct arms moves only its actual terminal incidences. These boundaries follow the named construction, regardless of direction. [General proof](PROOFS.md#1-a-universal-named-collapse-and-independent-sweep) · [Frozen names and literal inverse records](ORIGINALS.json).

## Adjacent and heterogeneous construction

On two unit-arm sections the collapsed spine is 0,3 with banks \(\{4,5\}\) and \(\{1,2\}\). Use centers 5 and 2 and actual terminals 1 and 4, respectively. The spine difference is 3, the center incidences 5 and 1, and the terminal differences 4 and 2. This is the \(P=\{1,2\}\) seed for the even-section composition.

At the requested common local support \([1,9]\), give each side direct 1, center resources 7,8,9 and terminal support \(\{2,3,4,5,6\}\). The A local permutation \(2\to6,3\to4,4\to5,5\to3,6\to2\) gives center-sum columns \(8,7,9,8,8\), yielding exact quotas (1,3,1). B's \(2\to5,3\to6,4\to4,5\to2,6\to3\) gives \(7,9,8,7,9\) and quotas (2,1,2). Each simultaneously exhausts the local terminal label and image sets. For the actual two-section original, use hosts 0,10 and the banks [11,19], [1,9]. In center order place:
- A centers 17,18,19 with terminals (3), (2,5,6), (4), and actual direct label 11.
- B centers 7,8,9 with terminals (12,15), (14), (13,16), and actual direct label 1.

The A center/direct differences are 17,18,19,11 and its terminal differences are \(14,16,13,12,15\), exhausting [11,19]. The B center/direct differences are 3,2,1,9 and its terminal differences are \(5,8,6,4,7\), exhausting [1,9]. Spine weight 10 completes all differences of the order-20 original. Assign names in increasing local terminal index within each real host. The two independent color matchings need not be inverses of one another. A wrong actual quota (such as sending B's first terminal to its second center) violates the physical host constraint and the complete labeled spectrum, even though the names and label alphabet stay the same. Likewise retaining both unit-arm terminal labels within their native banks fails the exact bank condition.

## Shifted positive and negative

Use the actual sections \([[1,0],[],[],[1,0]]\). The sweep spine is \((0,6,1,5)\), high bank \([7,9]\), low bank \([2,4]\). The independent local unit arm uses terminal 2 and center 4, owning \(P=\{2,4\}\) with its fixed point. The inclusions are \(5+P=\{7,9\}\), \(0+P=\{2,4\}\), one actual direct left in each bank. Place centers 9 and 4, swapped terminals 2 and 7 and actual directs 8 and 3. The terminal differences are 7 and 3, center differences 9 and 1, direct differences 8 and 2, and spine differences 6,5,4. Exact names and reversals are retained.

Compact \(P=[1,2]\) fails on these same banks, since the first shifted resources lie below both banks. The physically smaller Y1 has no extra directs and fails even B2 on that fixed spine by the extreme screen. The positive is an independent noncompact embedding from actual names, not implicit slack or a numerical search.

These are exact symbolic controls and fixed literal checks. Native stale identity, interruption, software caps and nonreplacement would be compulsory for a computational release. They remain unexercised because all registered results are decided symbolically.
