# D328 literal symbolic controls

## Small boundaries and direct leaves

The singleton uses root value 0 and has empty branches, weight inventory and sum. The edge \(ra\) uses \((r,a)=(0,1)\), with weight 1 and a single-branch weave. For an arbitrary actual star with \(m\) distinct named direct leaves, keep \(r=0\) and assign the leaves \(1,\ldots,m\) in any predetermined name order. Each direct leaf is individually a legal one-position compact branch, its sole coefficient is 1 and its actual difference equals its assigned label. Every shuffle already has the entire spectrum and moment \(M\), with \(D=0\).

## Homogeneous bouquets

For actual \(k=2,n=2\), retain the two unit arms \(r-u-u'\), \(r-v-v'\). Both compact root-zero branches alone have center 2 and terminal 1. Their coefficient lists \((-1,2)\) give \(S_0=8\) and all exact moments congruent to 8 modulo 3. The target 10 cannot occur. The literal ordinary labeling \(r=0,u=4,u'=1,v=2,v'=3\) instead has weights \(4,3,2,1\) on the ordered edges \(ru,uu',rv,vv'\). Its second leaf is above its center, so the compact-order obstruction is scoped. The positive is the same named two-unit-arm geometry already used by D285. [D285 whole-packet comparison](../../../research/D285_STRUCTURAL_PACKET_REPEATABILITY.md#1-whole-packet-compatibility).

For \(k=3,n=2\), name unit centers \(u,v,w\) and their respective terminals \(u',v',w'\), with \(r=0\) and actual edges \(ru,rv,rw,uu',vv',ww'\). Keep the center labels \(6,5,3\) on \(u,v,w\), respectively.

| Terminal labels on \(u',v',w'\) | Actual ordered differences | Literal moment | Status |
|---|---|---:|---|
| \(4,2,1\) | \(6,5,3,2,3,2\) | 21 | Weights 2 and 3 repeat, with 1 and 4 missing. |
| \(4,1,2\) | \(6,5,3,2,4,1\) | 21 | Both alphabets exhaust exactly. |

Both vertex placements use \([0,6]\), and each terminal remains below its own center. The local independently compact order is preserved in both rows. The divisibility \(3\mid3\cdot2\) agrees with moment availability, with no sufficiency of moment for gracefulness. The positive uses the same physical layout as the accepted D281 example. [D281 three-unit-arm comparison](../../../research/D281_SIBLING_KERNEL_INFLATION.md#3-the-singleton-star-obstruction-and-coupled-alternatives).

## Unequal branches and a lattice hole

Take a compact unit arm and one actual direct leaf at a common root. The local totals are 3 and 1 on branch sizes 2 and 1. The exact expectation is \(4(3/3+1/2)=6=M\). For example term-center-direct \(1,2,3\) gives weights \(2,1,3\). Direct-term-center gives weights \(1,3,1\) and moment 5, while term-direct-center gives \(3,2,2\) and moment 7. These are small literal checks of the expectation arithmetic.

For a stronger lattice-hole control, use two short unit arms and one actual direct leaf, keeping the independently compact terminal-before-center order on each unit arm. Now \(m=5\), \(M=15\), and the coefficient differences between a unit arm and the direct leaf have absolute values 1 and 2; between the two unit arms they also include 3. Thus \(G=1\). Let \(C\) be the sum of the two center labels and \(d\) the direct leaf's label. Since \(H=0\), the exact-moment equation is \(3C+2d=30\). Because \(1\le d\le5\), \(C\in\{7,8,9\}\). Parity forces \(C=8\), then \(d=3\). No distinct labels of \(\{1,2,4,5\}\) sum to 8. The exact target is missing despite gcd compatibility. For a literal bracket, concatenation of the two unit arms followed by the direct leaf gives moment 13, and putting the two terminals first, the direct leaf next and the two centers last gives moment 18. No enumeration or numerical scientific test is needed for the impossibility.

## Literal open chain and ownership balance

Use the D326 actual named control with root \(r=0\), \(u=3\) having terminals \(p=8,q=5,s=2\), and \(v=9\) having terminal \(t=1\). Three actual direct leaves at \(r\) get labels \(4,6,7\). The root incidences at \(u,v\) have weights 3 and 9. The first branch's actual terminal weights are 5, 2 and 1, producing the open path \(8\to5\to2\to1\). The second gives weight 8, producing \(1\to8\). The paths exchange exactly matching start and end labels in the prescribed directions, so each branch has one open path and one owner either way across its cut. Remaining weights come from the root direct leaves. The two high sources of \(u\)'s path give \(H_u=(8-3)+(5-3)=7=2\cdot8-3\cdot2\cdot3/2\), and \(H_v=0\). The global equation reads \(5\cdot3+3\cdot9+2(4+6+7)+2\cdot7=90=9\cdot10\). No continuation is retained here. [D326 control origin](../D326_RESOURCE_CHAIN_SUPPLY/CONTROLS.md).

## Independent noncompact source and rank compression

On the actual rooted chain \(r-u-v-w\), D297's successive halves give positive labels \(1,1/2,1/4\), scaled by 4 to \(4,2,1\). With \(r=0\) the positive vertex set and edge weight set both equal \(\{1,2,4\}\). After compression to consecutive ranks \((0,3,2,1)\), the actual weights are \((3,1,1)\) and the local moment is 5 instead of 6. This excludes the inference that independent consistent order implies compact graceful order. If one actual direct branch is added, the independent chosen orders of sizes 3 and 1 give expectation \(5(5/4+1/2)=35/4\), different from compact \(M=10\). [D297 branch construction](../../../research/D297_ROOT_CONSISTENT_PARITY_BASES.md#1-source-scope-and-independently-reconstructed-existence).

## Closed unit fill

Take the actual named \(k=3\) bouquet of unit arms \(r-u-u'\), \(r-v-v'\), \(r-w-w'\), and two actual direct leaves \(a,b\). Use \(r=0\), terminal–center pairs \((1,2),(3,6),(4,8)\) on the respective physical arms, and \(a=5,b=7\). The named incidence differences are \(2,1,6,3,8,4,5,7\) in the displayed branch order. They exhaust \([1,8]\). The equality \(c=2x\) preserves resources on each actual unit arm. At \(m=7\), matching the full doubling paths \((1,2,4)\), \((3,6)\), \((5)\), and \((7)\) gives at most two pairs. Thus \(q=2\) is exact for three unit arms in the fixed closed hub-zero model. The D326 uniform band threshold for this case is \(q=4\). This smaller reserve fixture is an exact construction, with no new ordinary coverage asserted. [Structural proof](SUPPLY.md).
