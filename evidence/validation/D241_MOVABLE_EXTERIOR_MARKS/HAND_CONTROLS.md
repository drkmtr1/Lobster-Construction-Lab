# D241 — Three fixed named hand controls

Only the three Owner-specified originals are used. In all tables Lk and Hk have center labels \(k\) and \(m-k\), respectively. The left and right lists give roles in actual branch index order in sections 1 and 2. The two flanks are the sole branches in sections 0 and 3. Terminal tuples give the labels of l:s:a:e in increasing \(e\), starting at zero. These controls choose increasing final input order within each host, which can equivalently be fixed before transport by pulling back the names through carried rows and the unique anchor replacements. Spine tuples are in order s:0,s:1,s:2,s:3. The fold keeps the terminal and spine edges and changes only the two exterior branch attachments. Reversal sends section \(s\) to \(3-s\), preserving branch and terminal indices, labels at the image vertices, and the differences of their actual edges. The tables plus these rules specify all four named spectra of each control. [Four independently verified seed tables and equations](../../../research/D241_MOVABLE_EXTERIOR_MARKS.md#b-independent-returning-cores-and-the-right-flank).

## Retained returning packets in these controls

Coordinates U are measured after subtracting the old \(F\). Read each ordered pair input first.

For \(P_1\) at \(n=4\) the residual is
~~~text
UU  L1(3,5) L2(5,6) L7(6,2) L8(4,-1)
LU  H1(6,0) H2(1,4) H3(3,1) H4(0,3)
~~~
Lower residual inputs are \(\{0,1,3,6\}\), lower weights empty; upper inputs \([3,6]\), upper weights \([-1,6]\). Low displacements \(2,1,-4,-5\) and high sums \(6,5,4,3\) check directly. Add L4 \((2,1)\) and L3 \((F+7,F+7)\), completing each unit demand and one L7 and L8 replacement.

For \(P_3\) at \(n=12\) the residual is
~~~text
LL  L1(0,2) L2(3,4) L3(5,5) L4(7,6)
UU  L1(18,20)(16,18) L2(20,21)(21,22) L3(12,12) L4(15,14)
UU  L7(11,7) L8(22,17)
LU  H1(14,8)(11,11) H2(6,15)(8,13) H3(1,19)(4,16) H4(9,10)(10,9)
UL  H1(13,9) H2(14,7) H3(17,3) H4(19,0)
~~~
The LL/LU inputs partition \(([0,11]\setminus\{2\})\cup\{14\}\); the LL/UL weights partition \(([0,7]\setminus\{1\})\cup\{9\}\). UU/UL inputs partition \([11,22]\); UU/LU weights partition \([7,22]\). The six low displacements are \(2,1,0,-1,-4,-5\) in L1,L2,L3,L4,L7,L8 order. The high sums are \(22,21,20,19\) in H1,H2,H3,H4 order. Add L4 \((2,1)\) and L3 \((F+23,F+23)\). This restores the two vacancies, gives three rows of each new role, and gives one row each at the two replacements. [Retained D229 S2 packet certificates](../D229_HOMOGENEOUS_PAIR_FINITE_KERNEL_SUPPLY/HAND_CONTROLS.md).

## A. Both flank quotas five, h=10 and smallest left side

Fix \([[5],[1,1],[1]^{15},[5]]\), with \(h=10,\ell=2,j=15\). Use the \(g=6\) unit core and \(I=5,W=3\). Right growth by four inserts at L5 on input \([5,8]\), weight \([3,6]\); the complete old lower and upper pieces on either side become \([0,4],[9,14]\) and \([0,2],[7,14]\). Add \(P_1\) at \(F=15\) with ordinary carry \((4,0)\). The carried strips \([4,18]\setminus\{6,18\}\) and \([0,14]\setminus\{1,14\}\) have exactly the \(P_1\) complements just given, untagged with upper base 15 and both returns installed. The replacement rows in that step are L7 \((21,17)\) and L8 \((19,14)\). The two outgoing returns are L4 \((2,1)\) and L3 \((22,22)\). Translate by \((2,2)\) and fill identities 0,1,25,26 at L3 around \([2,24]\). Sizes \(11\to15\to23\to27\) give \(m=49\).

Spine \((43,0,49,12)\). Flanks L3,L9. Left complete pairs 3,6; right all other pairs and the three unpaired slots. Left interiors in order H3,L6; right interiors in order L1,H1,L2,H2,L4,H4,L5,H5,L7,H7,L8,H8,H9,L10,L11. Reserves H6,L12.

| Role | Terminal labels | Actual terminal differences |
|---|---|---|
| L3 | 13,14,37,38,39 | 10,11,34,35,36 |
| H3 | 18 | 28 |
| L6 | 31 | 25 |
| L1 | 33 | 32 |
| H1 | 21 | 27 |
| L2 | 35 | 33 |
| H2 | 16 | 31 |
| L4 | 17 | 13 |
| H4 | 15 | 30 |
| L5 | 29 | 24 |
| H5 | 23 | 21 |
| L7 | 36 | 29 |
| H7 | 28 | 14 |
| L8 | 34 | 26 |
| H8 | 19 | 22 |
| H9 | 20 | 20 |
| L10 | 22 | 12 |
| L11 | 30 | 19 |
| L9 | 24,25,26,27,32 | 15,16,17,18,23 |

The actual terminal subtractions partition \([10,36]\) with labels \([13,39]\). The spine differences are \(43,49,37\). Complete pairs and the remaining right slots give the folded skeleton \([1,9]\cup[37,49]\) together with that spine. The folded exterior weights \(3,40\) are \(|43-3|=40,\ |12-9|=3\) on the original. Both full differences run from 1 to 49. Reverse spine \((12,49,0,43)\) with the same indexed tuples at the reverse names. This is the same target as the D238 paired positive and D236 standard-cap obstruction, with a separate ordinary marking and supply.

## B. Quota-three interiors and smallest right side

Fix \([[7],[3]^{20},[3]^3,[9]]\), with \(h=13,\ell=20,j=3\). Use \(g=9,F_0=17\). Multiplication has input blocks \([0,16],[17,33],[34,50]\), weight blocks matching at lows and reversed at highs. The middle cut is \(25,20\). In the middle block, H6 is the stipulated high \((8,2)\) in local coordinates and shifts only its input. Other highs shift only weight, including H8 at local weight 3 exactly at threshold. The displayed seed lows and L3 shift both middle coordinates; L4 and L9 shift neither. Right growth inserts six at L8 on \([25,30]\) and \([20,25]\); old inputs use \([0,24],[31,56]\) and old weights \([0,19],[26,56]\). The cut leaves L4 \((2,1)\), and moves the last-copy L3 to \((56,56)\).

At \(F=57\) use \(P_3\). Carried strips are \([12,68]\setminus\{14,68\}\) and \([8,64]\setminus\{9,64\}\); the complement is the stated \(P_3\) inventory plus returns. In particular replacements are L7 \((68,64)\) and L8 \((79,74)\); outgoing rows are L4 \((2,1)\) and L3 \((80,80)\). Outer growth shifts by \((2,2)\) and fills \([0,1]\cup[83,84]\) at L3 around \([2,82]\). Sizes \(17\to51\to57\to81\to85\) give \(m=113\). The right gap becomes the six terminal labels 55 through 60 at inherited L12.

Spine \((104,0,113,15)\), flanks L3,L12. Left pairs 1 through 11, right pair 12 plus the unpaired right slots. Left interiors in order L1,H1,L2,H2,H3,L4,H4,L5,H5,L6,H6,L7,H7,L8,H8,L9,L10,H10,L11,H11; right interiors H12,L13,L14. Reserves H9,L15.

| Role | Terminal labels | Role | Terminal labels |
|---|---|---|---|
| L1 | 18,91,93 | H1 | 29,32,88 |
| L2 | 21,95,96 | H2 | 24,26,89 |
| L3 | 16,17,23,87,98,99,100 | H3 | 19,22,92 |
| L4 | 20,25,90 | H4 | 27,28,94 |
| L5 | 42,65,82 | H5 | 37,54,77 |
| L6 | 44,67,84 | H6 | 34,51,74 |
| L7 | 46,69,86 | H7 | 30,47,70 |
| L8 | 49,72,97 | H8 | 31,48,71 |
| L9 | 39,62,79 | H10 | 38,61,78 |
| L10 | 45,68,85 | H11 | 33,50,73 |
| L11 | 43,66,83 | H12 | 35,52,75 |
| L12 | 40,55,56,57,58,59,60,63,80 | | |
| L13 | 36,53,76 | | |
| L14 | 41,64,81 | | |

For every listed \(z\) the actual edge difference is \(z-k\) at Lk and \(113-k-z\) at Hk. The verified affine equations give \(13+w\) for each such subtraction. The above disjoint normalized stage intervals partition \([0,84]\) twice, so the exact terminal label and distance intervals are \([16,100]\) and \([13,97]\). The spine differences \(104,113,98\) and remaining folded skeleton give \([1,12]\cup[98,113]\). Actual exterior differences \(|104-3|=101, |15-12|=3\) exchange the folded \(3,101\), so both full spectra are \(1,\ldots,113\). Reverse spine \((15,113,0,104)\), with indexed tuples at the reverse names.

## C. Restoring the fixed heterogeneous D236 group

Fix the original \([[7],[1,1],[1]^{15}+[5,7,9,11,13,15,17,19],[9]]\), with \(h=14,\ell=2,j=23\). Delete right branches with original indices 15 through 22. Group the actual adjacent pairs (15,16),(17,18),(19,20),(21,22). Capacity \(C_R=10\) admits four whole pairs and leaves 15 right interior branches. It leaves both left interiors and both flanks and gives \(h_*=10\). The chosen D236 packet uses these pairs at offsets 1,2,4,3 in the listed physical pair order, with last pair reversed. Its low quotas in offset order are (5,9,19,13) and its high quotas (7,11,17,15).

### Exact check of the borrowed 96-row packet

The D236 retained construction starts at sparse \(n_0=21\) before bank insertions. All U coordinates in this subsection are reflected. The inventories are \(I_L=([0,20]\setminus\{2\})\cup\{23\}\), \(I_U=[-2,18]\), \(W_L=([0,16]\setminus\{1\})\cup\{18\}\), \(W_U=[-2,22]\). The seven exceptions are
~~~text
LL L1(1,3) L2(3,4) L8(7,2)
LU H4(4,5) H2(23,22)
UL H1(5,7)
UU L7(17,21)
~~~
Their tracks use \(I_L:\{1,3,4,7,23\}\), \(I_U:\{5,17\}\), \(W_L:\{2,3,4,7\}\), \(W_U:\{5,21,22\}\). Next use L3 upper identities at \(-2,-1,1,2,3,4,7\), L3 lower identity at 5, and H3 LU at \(17,19,20\), each crossing with equal reflected endpoint coordinates. The four complements are all the same set \(D=\{0,6,18\}\cup[8,16]\). Of these, 10,11,13,15,16 bear double identities and 0,6,8,9,12,14,18 bear double crossings. This gives \(8+2\cdot5=18\) residual L3 rows and \(3+2\cdot7=17\) H3 rows. The actual L3 return raises its count to 19.

The six banks L1,H1,L2,H2,L4,H4 occupy \([8,9],[10,11],\{12\},\{13\},\{14\},\{15\}\) and insert \(2,3,4,5,6,7\) coordinates immediately after each bank. The common embedding sends \(x\) to \(x\) plus the sum of insertions at banks ending strictly below \(x\). Each nonidentity exceptional row is wholly below or wholly above each cut. The forced H3 crosses become \(44,46,47\); H2 LU becomes \((50,49)\) and the L7 upper replacement becomes \((44,48)\). The unexpanded identity double moves to 43, and the unexpanded crossing doubles become 0,6,45. Each cut is inside the four full resource bands at that location, before the suffix holes, so the exact expanded alphabets are the reflected inventories at \(n=48\). In particular the upper sets are \([-2,45]\) and \([-2,49]\), the lower input set \(([0,47]\setminus\{2\})\cup\{50\}\) and the lower weight set \(([0,43]\setminus\{1\})\cup\{45\}\).

The complete expanded bank chains, oriented by signed step \(3-k\), are:
~~~text
L1 (8,10) (9,11)
H1 (12,14,16) (13,15)
L2 (17,18,19,20,21)
H2 (22,23,24,25,26,27)
L4 (34,33,32,31,30,29,28)
H4 (42,41,40,39,38,37,36,35)
~~~
For each consecutive pair \(x,y\), a low chain assigns LL \(x\to y\), UU \(y\to x\) to that low host; its ends \(x_0,x_t\) give H3 UL at \(x_0\) and H3 LU at \(x_t\) with identical reflected coordinates. A high chain assigns its host LU \(y\to x\), UL \(x\to y\); its ends give L3 LL at \(x_0\) and L3 UU at \(x_t\). Hence every tagged input and weight on the chain is used once, the two reservoir rows per chain persist, and every fresh position adds two rows at the designated host. The signed steps \(2,2,1,1,-1,-1\) give exactly the required signed equations in each tag. The exceptions' signed shifts in the displayed order are \(2,1,-5,-(3-4),-(3-2),3-1,-(3-7)\), i.e. \(2,1,-5,1,-1,2,4\). The added host counts are \(4,6,8,10,12,14\), so after both exact returns the low counts are (5,9,19,13) and the high counts (7,11,17,15). There is exactly one L7 and L8 replacement. This is the complete deterministic D236 packet, reconstructed from its retained arithmetic recipe. Neither the old numerical input size nor the standard marking is used in these reflected row calculations. [D236 control record](../D236_ARBITRARY_ODD_PHYSICAL_KERNEL/CONTROLS.md#physical-capacity-control-with-no-right-units) · [Retained arithmetic recipe, read only](../D236_ARBITRARY_ODD_PHYSICAL_KERNEL/VERIFY_CONTROLS.py).

### Final lift and physical names

At \(g=6\) grow the right flank by \(G=8\) at cut \((5,3)\) to \(F=19\). Apply the checked \(n=48\) packet, with old rows shifted by \((48,44)\). Its U coordinates unreflect as \(19+92-x=111-x\) for either palette. Insert L4 \((2,1)\) and L3 \((114,114)\). These anchors are replaced by the final \(P_1\) at old size 115. This last step carries ordinary coordinates by \((4,0)\) and inserts outgoing anchors L4 \((2,1)\), L3 \((122,122)\). Its replacement rows are L7 \((121,117)\) and L8 \((119,114)\). After translating by \((3,3)\) the final packet's two replacements are \((124,120),(122,117)\). The earlier D236 replacements are now L11 \((74,66)\) and L12 \((14,5)\). Thus a borrowed residual row at reflected \(x,y\) appears in the final normalized allocation at host offset \(k+4\), input \(x+7\) if L and \(118-x\) if U, weight \(y+3\) if L and \(114-y\) if U. This also checks where the dense host quotas appear in the final lists below. Fill the added outer identities at L3 on \([0,2]\cup[126,128]\). The exact sizes are \(11\to19\to115\to123\to129\); \(m=159\).

Spine \((149,0,159,16)\), flanks L3,L13. Left pairs 3,10; all other pairs on the right along with unpaired low slots. Left interiors in order H3,L10. Right indices 0 through 14 in order are L1,H1,L2,H2,L4,H4,L9,H9,L11,H11,L12,H12,H13,L14,L15, with one terminal each, in this order:
~~~text
138 26 140 21 22 20 86 76 91 85 31 72 73 75 87
~~~
Reserves H10,L16. Other named branches have the following complete ordered terminal tuples.

| Actual branch | Role | Terminal labels |
|---|---|---|
| b:0:0 | L3 | 17,18,19,142,143,144,145 |
| b:1:0 | H3 | 23 |
| b:1:1 | L10 | 88 |
| b:2:15 | L5 | 25,32,33,124,125 |
| b:2:16 | H5 | 38,39,40,121,122,123,130 |
| b:2:17 | L6 | 27,41,42,43,44,114,115,116,117 |
| b:2:18 | H6 | 47,48,49,50,51,74,109,110,111,112,113 |
| b:2:19 | L8 | 53,54,55,56,57,58,102,103,104,105,106,107,139 |
| b:2:20 | H8 | 28,59,60,61,62,63,64,65,93,94,95,96,97,98,99 |
| b:2:21 | H7 | 24,30,34,35,45,52,68,69,70,71,90,101,118,126,127,129,135 |
| b:2:22 | L7 | 29,36,37,46,66,67,92,100,108,119,120,128,131,132,133,134,136,137,141 |
| b:3:0 | L13 | 77,78,79,80,81,82,83,84,89 |

As exact endpoint evaluations, the 15 unit weights on the right are \(137,132,138,136,18,135,77,74,80,63,19,75,73,61,72\). The following weights are in the listed \(e\)-order:
~~~text
b:0:0: 14 15 16 139 140 141 142
b:1:0: 133
b:1:1: 78
b:2:15: 20 27 28 119 120
b:2:16: 116 115 114 33 32 31 24
b:2:17: 21 35 36 37 38 108 109 110 111
b:2:18: 106 105 104 103 102 79 44 43 42 41 40
b:2:19: 45 46 47 48 49 50 94 95 96 97 98 99 131
b:2:20: 123 92 91 90 89 88 87 86 58 57 56 55 54 53 52
b:2:21: 128 122 118 117 107 100 84 83 82 81 62 51 34 26 25 23 17
b:2:22: 22 29 30 39 59 60 85 93 101 112 113 121 124 125 126 127 129 130 134
b:3:0: 64 65 66 67 68 69 70 71 76
~~~
The row and palette checks give labels \([17,145]\) and weights \([14,142]\). The folded attachments are 3 on the left flank, \((156,10)\) on its interiors, \((158,1,157,2,155,4,150,9,148,11,147,12,13,145,144,154,5,153,6,151,8,7,152)\) on the right interiors and 146 on the right flank. Adding spine differences \(149,159,143\) gives \([1,13]\cup[143,159]\). The original exterior attachments give \(|149-3|=146, |16-13|=3\), the literal exchange \(3\leftrightarrow146\). Thus both full differences run from 1 to 159. Reverse spine \((16,159,0,149)\) with exactly the indexed names specified by the reversal rule. All four spectra follow by actual edge transport.

All three certificates were checked by hand arithmetic and interval/role accounting. No solver, diagnostic, scientific task, protected checker or historical replay was invoked.
