# D243 — Exterior-neutral augmentation and independent component growth

**SYMBOLICALLY PROVED.** In the D241 geometry, every registered named four-section original with \(h\ge10\), even \(\ell\ge2\), odd \(j\ge3\), \(\ell+j=2h-3\), and all interiors in \(\{q,q+2\}\) for any positive odd \(q\), is graceful with independently arbitrary positive odd flank quotas \(p,t\). This includes physical reversal. The construction also supplies the two-component menu defined below, and exact restoration of any admitted D236 deletion log to a reduced kernel in either domain. The four core auxiliaries and the cap auxiliary are explicit. No scientific release or expanded binary registry is needed.

## 1. Terminal cap sandwich

Take a supplied S2-source terminal cap, with \(n\ge4\), describing the \(2n\) fresh quota rows and two inherited replacements. Hold its actual source size \(F\ge11\) fixed and express each upper coordinate as its offset from \(F\). Its pre-anchor inventories are
\[
 I_L=[0,n-1]\cup\{n+2\},\quad W_L=[0,n-5]\cup\{n-3\},
 \quad I_U=[n-1,2n-1],\quad W_U=[n-5,2n-1].
\]
Empty intervals are allowed. The low equations are same-tag displacements \(3-k\); the high equations are opposite-tag sums \(2n-1-k\). They apply with the same bounds at any enlarged source or cap width by the exact D230–D241 transport. [D230](PARAMETERIZED_INDEPENDENT_PAIR_QUOTA_GROWTH.md#2-returning-s2-transport-at-arbitrary-width) · [D241](D241_MOVABLE_EXTERIOR_MARKS.md#c-packet-transport-with-the-displaced-reserves).

Take an independent auxiliary on the eight new hosts with both palettes \([0,d-1]\). Auxiliary demands may be zero. Its low equation is \(y-x=3-k\) and high equation \(x+y=d-1-k\). At \(n'=n+d\), translate every original tagged offset by \(d\), including the unique L7 and L8 replacement. The resulting occupied sets and complements are:

| Resource | Shifted old occupants | Complement in the new pre-anchor resource |
|---|---|---|
| \(I_L\) | \([d,n+d-1]\cup\{n+d+2\}\) | \([0,d-1]\) |
| \(W_L\) | \([d,n+d-5]\cup\{n+d-3\}\) | \([0,d-1]\) |
| \(I_U\) | \([n+d-1,2n+d-1]\) | \([2n+d,2n+2d-1]\) |
| \(W_U\) | \([n+d-5,2n+d-1]\) | \([2n+d,2n+2d-1]\) |

At \(n=4\), the old regular \(W_L\) interval is empty; the new regular interval is precisely \([0,d-1]\), and the shifted singleton is \(d+1\). All exceptional lower endpoints remain disjoint. The upper/lower distinction refers to tags and actual offsets even when relative offsets agree. Actual lower and upper blocks are separated as in D230 at \(n'\). Translating old rows preserves low differences and gives high sums \(2(n+d)-1-k\) by adding \(2d\).

Write \(U=2n+d\). Copy every auxiliary low row into LL as \((x,y)\) and UU as \((U+x,U+y)\). Copy every auxiliary high row into LU as \((x,U+y)\) and UL as \((U+x,y)\). The low differences remain \(3-k\); the high sums are \(U+d-1-k=2(n+d)-1-k\). Each auxiliary input and output occurs once in each of its two blocks because each original row gives one input and one output per block. The copies fill exactly the four complements and add two times the auxiliary demand at each fresh host. L7 and L8 still have one inherited row apiece. This is a pre-anchor to pre-anchor construction, and it adds no outgoing-state condition. An empty auxiliary makes the identity operation.

Use the width-seven auxiliary
\[
 L_1:(4,6),\quad L_2:(3,4),\quad L_4:(6,5),\qquad
 H_1:(5,0),\quad H_2:(1,3),\quad H_3:(2,1),\quad H_4:(0,2).
\]
Low inputs are \(\{3,4,6\}\), high inputs \(\{0,1,2,5\}\), low weights \(\{4,5,6\}\), high weights \(\{0,1,2,3\}\). The low shifts are \(2,1,-1\) and the high sums \(5,4,3,2\). Consequently every cap interior gains two, while the actual exterior L3 remains at its base quota. Iterate by substituting the new \(n\) each time. No intermediate cap is used as a physical growth step. In particular the width-five cap with no outgoing S2 remains a valid starting operand.

## 2. Four right-exterior-neutral core auxiliaries

Use the D241 active roles at \(g=6,7,8,9\). The desired auxiliary omits the actual demand at L(g−1) and the absent numerical high H(g−4). There are \(g\) used low roles and \(g-2\) used high roles. Hence \(G=2g-2\), and \(M=G-1=2g-3\). The L4 row \((2,1)\) and L3 row \((M,M)\) are included at each size. A zero demand at the right exterior in these **auxiliary** operands leaves that host and its actual old terminals present when the operand is added to a core.

For a hand construction, sum \(w-i\) over the equal palettes. The sum of the high inputs must be \(g(g-3)/2\), since twice that sum is the total of \(M-k\) over the highs plus the total low displacement. The high offsets sum to \(g(g-1)/2-(g-4)\). The low displacements sum to \(-(g-4)(g-1)/2\). Choose high inputs \(\{0,1\}\cup[3,g-3]\cup\{g-1\}\), which meet that moment and avoid the anchored inputs. The free low inputs after both anchors then are \(\{g-2\}\cup[g,M-1]\). At \(g=7,8,9\) put \(g-2\) at L(g+1) giving weight 0. Assign the remaining low and high inputs by direct subtraction. The following completed tables give the ordered rows, including the Director's \(g=6\) operand.

| \(g\) | Low rows \((i,w)\) | High rows \((i,w)\) |
|---|---|---|
| 6 | L1(4,6), L2(7,8), L3(9,9), L4(2,1), L6(8,5), L7(6,2) | H1(1,7), H3(3,3), H4(5,0), H5(0,4) |
| 7 | L1(8,10), L2(7,8), L3(11,11), L4(2,1), L5(9,7), L7(10,6), L8(5,0) | H1(1,9), H2(6,3), H4(3,4), H5(4,2), H6(0,5) |
| 8 | L1(10,12), L2(9,10), L3(13,13), L4(2,1), L5(11,9), L6(8,5), L8(12,7), L9(6,0) | H1(1,11), H2(5,6), H3(7,3), H5(0,8), H6(3,4), H7(4,2) |
| 9 | L1(12,14), L2(11,12), L3(15,15), L4(2,1), L5(13,11), L6(10,7), L7(9,5), L9(14,8), L10(7,0) | H1(1,13), H2(3,10), H3(6,6), H4(8,3), H6(0,9), H7(4,4), H8(5,2) |

The input split is the chosen high set and its precise complement at all four sizes. The weights and row equations check by direct arithmetic:

| \(g\) | Low weight set | High weight set | Low shifts in row order | High sums in row order |
|---|---|---|---|---|
| 6 | 1,2,5,6,8,9 | 0,3,4,7 | 2,1,0,−1,−3,−4 | 8,6,5,4 |
| 7 | 0,1,6,7,8,10,11 | 2,3,4,5,9 | 2,1,0,−1,−2,−4,−5 | 10,9,7,6,5 |
| 8 | 0,1,5,7,9,10,12,13 | 2,3,4,6,8,11 | 2,1,0,−1,−2,−3,−5,−6 | 12,11,10,8,7,6 |
| 9 | 0,1,5,7,8,11,12,14,15 | 2,3,4,6,9,10,13 | 2,1,0,−1,−2,−3,−4,−6,−7 | 14,13,12,11,9,8,7 |

Both partitions run through \([0,M]\) without repeats. The listed offsets show every required used host once, both exact anchors, no auxiliary row at L(g−1), and no row at H(g−4). The auxiliaries need no growth cut.

## 3. Core sandwich and exact translated cut

Let A be any D242 cut-certified exact core at the same \(g\), of size \(F\) and cut \((I,W)\). Put its translation by \((G,G)\) in the middle of both alphabets of size \(F+2G\). Use the two D227 outer blocks \([0,G-1]\), \([F+G,F+2G-1]\) for the auxiliary, with matched blocks for low copies and opposite blocks for high copies. This fills both palettes. Middle high sums gain \(2G\); auxiliary highs add \(F+G\) to \(G-1-k\), so every high obeys \(F+2G-1-k\). Both kinds of low row retain their displacements. The increment is two at each interior host, zero at L(g−1).

The new thresholds \((I+G,W+G)\) lie in the middle blocks. Translated middle rows have their old comparison signs. Below/above outer blocks have the same side for each low and opposite sides for each high. The displacement of the growth cut is still \(W-I=4-g\). The actual return L4 row \((2,1)\) is in the lower copy, and the new L3 maximum identity in the upper copy. The previous middle copies of both anchors remain ordinary rows. The case \(g=7\) has L3 as the core left single and \(g=8\) has L4 as that single, and the same palette argument applies without changing their physical roles. Only the two new designated anchor rows are removed in a subsequent exact S2 transport. [D227 outer addition](INDEPENDENT_CAPACITY_FREE_PAIRED_PACKET_SUPPLY.md#2-independent-outer-addition) · [D242 exact cut](D242_BINARY_INTERIOR_KERNEL_SUPPLY.md#exact-compatibility-and-reconstruction).

## 4. Adjacent-odd theorem without a flank inequality

Choose the D242 binary numerical and physical join for the prescribed \(10\le h\le13\) and the count types obtained by \(q\mapsto1,\ q+2\mapsto3\) in the interior. The base flanks are both one. Repeat sections 1 and 3 independently \((q-1)/2\) times on the two numerical operands. Their actual positive interior demands are now \(q,q+2\) and both exteriors still have one terminal. Use the preserved right growth cut to add \(t-1\) to the inherited exterior; its normalized equation has exactly the cut displacement. This preserves S2. Use any actual independently supplied D236 packets in reverse deletion order, then apply the enlarged terminal cap using the actual old core size \(F\). The cap vacancy construction is uniform in \(F\ge11\), so changing the core, right quota or preceding packet sizes needs no cap change. The actual exterior at L3 then receives \(p-1\) by the D241 identity insertion around the whole allocation. Zero increments on either exterior are included.

To restore physical names, positions 1 through 4 are the cap, with three free pairs at 1,2,4 and H3 the distinguished left interior. After \(r\) returned groups, restored bands are \([5,4r+4]\), the old kernel offsets above 4 shift by \(4r\), and the two spine reserves become H(h−4) and L(h+2). The right flank is L(h−1), and the compulsory other singles have their prescribed sides. Carry each row's terminal identity within its actual branch, using unused indices for inserted rows and assigning each omitted anchor terminal to its unique replacement at L7 or L8. Match actual quota-equal whole branch pairs within the chosen physical side, with fixed directions for the supplied packet groups. In a reduced kernel the terminal spectra before the exterior edge exchange are exactly the D241 palettes: terminal labels \([h+3,m-h]\), terminal differences \([h,m-h-3]\), and folded skeleton differences \([1,h-1]\cup[m-h-2,m]\). The marked vertices in the ordered D241 marks have values \((0,m,m-h+4,h+2,3,h-1)\). The two restored original incidences exchange exactly \(3\) and \(m-h+1\). Reversal maps each section \(s\) to \(3-s\) and carries the exact branch and terminal indices and incident edge data. The same formulas apply after any admitted larger reconstruction at its actual \(h\) and \(m\).

For a larger adjacent-odd original use D242's same-quota pair capacity argument with the two quotas \(q,q+2\). At \(h\ge14\) the total available truncated side capacity is at least \(h-4\ge10\), so some quota has at least four removable same-side pairs. Preserve the two flank centers, both side minima and the exact chosen names. Iterate \(h\mapsto h-4\) to the unique reduced \(h\) in 10 through 13, then restore using Pq or P(q+2). The binary registry remains unchanged and the proof does not introduce any new return state.

## 5. Exact wider-gap two-component menu

In a reduced kernel \(h=g+4\), fix positive odd \(a,b\) independently. Let \(K=\{a,a+2\}\) be the core alphabet and \(C=\{b,b+2\}\) the cap alphabet for interior quotas. Before forming any pairs, choose distinct actual names for the two left singles H3 (cap), L(h−4) (core), and the three right singles H(h−1), Lh, L(h+1) (core). Each selected name must have a quota in its component alphabet. There is no alphabet condition on the two exterior quotas.

For each actual side and each quota, the remaining count must be even. Form same-quota whole pairs using that section and its named branch indices. Exactly \(g=h-4\) pairs remain, in counts \((\ell-2)/2\) and \((j-3)/2\) on the two sides. Each pair must have a quota in \(K\cup C\). Count \(E\) pairs with quotas only in \(C\) and \(O\) pairs with quotas in both alphabets. Then the exact final condition is
\[
 E\le 3\le E+O.
\]
Necessity follows from the three cap free offsets 1,2,4 and the homogeneous pair rule within this menu. For sufficiency assign all \(E\) cap-only pairs and any \(3-E\) shared pairs to the cap. Assign every other pair to the core. These choices respect each pair's actual side, so each side continues to receive precisely its required number of centers, regardless of how many cap pairs went to that side. Each D242 free pair position is assignable wholly to either side. There are exactly \(g-3\) core free pairs and no unassigned names. When the alphabets coincide, \(E=0\) and all pairs are shared. When their odd minima differ by two, shared pairs use the single common quota. When disjoint, precisely three pairs must have a cap-alphabet quota. Parity and the counts may be tested on each admissible choice of actual singles, rather than imposing a fixed five names.

Normalize independently within each component to binary demands. The exact core key is its count of triple pairs and ordered four binary singles, and the exact cap key is its H3 bit and the ordered three binary pairs. Every such numerical key has an independent positive in the accepted D242 relation. After reading the core's certified placement, put the known pairs with matching quotas into its available free positions and take their two centers on their own declared side. This produces a compatible binary join, even when a shared actual quota normalizes differently in different components. Apply \((a-1)/2\) core augmentations and \((b-1)/2\) terminal-cap augmentations. Neither advances physical \(h\) nor constrains the other component's width. Grow the flanks from one as above. The result supplies exactly the stated sufficient menu, with an if-and-only-if assignment test **within the menu**. Profiles outside it may admit other labelings.

For example at \(h=10,\ell=2,j=15\), take left singles of quotas \((b+2,a+2)\), right singles all \(a\), core pairs of quotas \(a,a+2,a\) and cap pairs of quotas \(b,b+2,b\), all six pairs on the right. Both flanks can be one. For disjoint alphabets all four values occur and the gap of the two component magnitudes is unrestricted. This example can add homogeneous core-alphabet groups on the right. More generally, impose the same singles/eligibility test on an entire registered \(h\ge10\) original, with exactly three cap free pairs and \(h-7\) core free pairs. Fix those cap pairs and all five singles. If \(h\ge14\), at least seven core pairs remain in just the two values \(a,a+2\). Thus at least four core pairs have the same quota and can be removed, keeping the fixed five names and three cap pairs. The actual side minima follow from the fixed singles. Repeat to the reduced range and restore with the two homogeneous pumps. This gives an unbounded sufficient two-component domain in addition to all admitted D236 logs ending at a kernel that passes the test.

## 6. Exact comparison and remaining obligation

D227 allows zero auxiliary demands abstractly. D243 gives a zero-right-exterior numerical supplier at every relevant size with both exact anchors, and proves a sparse exterior-neutral pre-anchor cap operation. D230's common even augmentation of returning packets increments every fresh host including L3 and keeps a required return. D234's cap-to-return augmentation similarly increments all eight quotas. D236 already proves separate uniform component shifts starting from a compatible D229 core/cap under the **standard** marking, using D227 and D234. Those increments also enlarge both component exteriors, so flanks of one force both shift amounts to zero in that particular scheme. Its separate witnessed frontier loops are a different mechanism. D242 used all-host shifts and then enlarged exteriors only upward. D243 uses D241's movable exterior roles, retains the growth cut and S2, leaves the flank demands one in the component shifts, and removes both flank inequalities. Its higher spread claim is independent *between* the two assigned components. Neither supplies arbitrary independent magnitudes within a single component nor replaces the requirement to supply each actual returning group.

General arbitrary-odd kernels may have no compatible set of five named singles or no same-side homogeneous pairing to these two alphabets. For instance three interior values pairwise differing by more than two cannot all lie in the union of two adjacent-odd alphabets; this is a menu boundary, not nongracefulness. Other profiles can fail the cap-pair cardinality even with alphabet containment. Further general supply, parity, direct leaf, empty section and finite spine-word questions remain in their own scopes. The D236 standard-cap obstruction, D239/D240 restrictions and the six D235 deferred types retain their original meanings. [D236 component growth](ARBITRARY_ODD_PHYSICAL_REDUCTION_AND_COMPATIBLE_KERNEL.md#6-cap-lifting-joint-placement-and-a-proved-compatible-unbounded-family) · [D242 accepted closeout](../evidence/validation/D242_BINARY_INTERIOR_KERNEL_SUPPLY/SCIENTIFIC_CLOSEOUT.md).
