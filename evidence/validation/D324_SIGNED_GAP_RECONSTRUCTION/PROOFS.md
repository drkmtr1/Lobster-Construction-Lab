# D324 exact gaps and bounded signed reconstruction

**Status:** independently challenged Development, pending independent Director C01/S04. The signed bound is a theorem about a supplied named signature. It establishes neither universal signature selection nor ordinary coverage of a new family. [Separate D323 acceptance](D323_ACCEPTANCE.md) · [Original Director derivations](ORIGINAL_PACKET.md).

## 1. Exact gap representation

Fix an actual named rooted retained tree $R$, with $b$ edges and root $r$. Add $q\ge1$ actual new leaves at $r$ and set $m=b+q$. Use a structurally admissible D323 signature $\sigma$. This data specifies a root coordinate $a$ with $0\le a\le b$, the exact distinct coordinates and strict order of retained low names in $[0,2a]$, the remaining actual names in high order $w_1,\ldots,w_k$, and the actual retained edge types and owners. Low weights are distinct in $[1,a]$ and obey exact low-pair occupancy. Upper offsets are exactly $1,\ldots,a$, each once. Middle owners are in bijection with the high names. These fixed requirements precede testing the gap equations. The signature fixes signs of all actual retained edges through its order. [D323 exact palette theorem](../D323_LEAF_AUGMENTATION_SIGNATURES/PROOFS.md#exact-local-palettes-give-global-signatures).

If $\ell$ is the number of low retained edges, one retained root and the $a$ disjoint low pairs contribute $1+a+\ell$ low labels. Counting all $b+1$ retained names gives $b=a+\ell+k$. The unoccupied part of the low zone has $p=a-\ell$ labels. Each is used by an actual added root leaf. In particular $p\ge0$. With $d=k+1$, let $\gamma$ be the nonnegative integer vector of extra spaces before each high name and after the last. For $k=0$ use the single tail gap $m-2a$. In either case the reconstruction is

$$
h(w_i)=2a+i+\sum_{j\le i}\gamma_j,\qquad
m=2a+k+\mathbf1^T\gamma,\qquad
q=p+\mathbf1^T\gamma.
$$

For a high name of index $i$, let $P_w$ be the row whose first $i$ entries are 1 and whose remaining entries are 0. Put $P_w=0$ for low names. Let $\beta_w$ be the fixed low coordinate or $2a+i$, respectively, so $h(w)=\beta_w+P_w\gamma$. Write $D_e=P_H-P_L$ and $\beta_e=\beta_H-\beta_L$ for the actual edge oriented by its endpoint order. Each component of $D_e$ is 0 or 1 because the label order makes the prefixes nested. Substitution gives exactly one row per actual edge.

| Type and prescribed value | Row of $A_\sigma$ | Right side of $c_\sigma$ |
|---|---|---|
| Low, $e$ | $D_e$ | $e-\beta_e$ |
| Upper, $m-a+j$ | $D_e-\mathbf1^T$ | $a+k+j-\beta_e$ |
| Middle, $h(w)-a$ | $D_e-P_w$ | $\beta_w-a-\beta_e$ |

Thus $A_\sigma$ has $b$ rows before redundant rows are discarded, $d$ columns, and entries in $\{-1,0,1\}$. The representation is an exact bijection between retained realizations of the signature at $q$ and nonnegative integer solutions of
$$
A_\sigma\gamma=c_\sigma,\qquad\mathbf1^T\gamma=q-p.
$$
Necessity follows from the actual ordered spacings. Conversely, all high labels are strictly increasing above $2a$, every low coordinate is retained verbatim, $m\ge2a$, $m=b+q$ and all three classes of signed edge equations hold. Low weights, middle-owner weights and upper weights lie in disjoint ordered bands. The low-pair occupancy and ownership guarantee precisely one unused label at the required root distance for each missing weight. Assign those labels to the original added leaf names in any fixed order. This exhausts both inventories with every incidence literal.

Zero gaps are allowed, including equality of a retained maximum with $m$. If $m=2a$, the high set is empty and the tail gap is zero, with $q=p$. The upper equations still apply unchanged, including at the maximum weight. When $a=0$ there are no low or upper weights, and only the root is low. For singleton $R$, $b=a=k=p=0$, $A_\sigma$ has no rows, $\gamma=(q)$ and the original is a named star. An original singleton is elementary without augmentation. Complementation before forming the signature preserves labels as an alphabet and preserves all actual differences.

## 2. Signed moves remove the fixed-placement limitation within a shared signature

Fix $q\ge2$, a feasible source $x$ at $q$, and suppose the same signature has some feasible vector $y$ at $q-1$. Then $\Delta=x-y$ satisfies $A_\sigma\Delta=0$ and $\mathbf1^T\Delta=1$. Choose signs $\epsilon_i$ with $\Delta_i=\epsilon_i|\Delta_i|$, choosing either sign at zero. Multiply the first $d$ columns of the stack $(A_\sigma;\mathbf1^T)$ by their signs and append one column supported on the last row with entry $-1$. The resulting matrix $B$ has $d+1$ columns, entries in $\{-1,0,1\}$ and rank $\rho\le b+1$. The vector $(|\Delta|,1)$ belongs to its nonnegative integer kernel.

D281 §2 applies to this matrix. On a support-minimal ray, the primitive integral generator has each coordinate at most $\max(1,\rho!)$ by independent-row signed minors and determinant expansion. Zero columns use the order-zero minor. Subtracting the largest possible real multiple of a ray in the support removes a coordinate, so at most $d+1$ such rays express any real kernel vector in the nonnegative orthant. A componentwise-minimal nonzero integral vector is either a primitive ray or has every coefficient in such a representation less than one, since otherwise a primitive integral ray could be subtracted. Its coordinates are consequently at most $(d+1)\max(1,\rho!)$. Repeated subtraction of smaller nonzero componentwise kernel vectors, with the coordinate sum decreasing, decomposes an integral vector into these minimal vectors. [Accepted D281 proof](../../../research/D281_SIBLING_KERNEL_INFLATION.md#2-effective-integer-basis-and-physical-compression) · [Director acceptance](../D282_WEIGHTED_BLOCKS/D281_ACCEPTANCE.md).

Exactly one summand in this decomposition has final coordinate 1. Restore the original signs on its first $d$ coordinates to obtain $v$. Then
$$
A_\sigma v=0,\qquad \mathbf1^Tv=1,\qquad x-v\ge0,qquad
\lVert v\rVert_1\le d(d+1)\max(1,(b+1)!).
$$
Indeed each summand is bounded by $(|\Delta|,1)$ componentwise. On a positive coordinate $v_i\le\Delta_i=x_i-y_i\le x_i$. On a negative coordinate subtracting $v_i$ increases $x_i$. On a zero coordinate $v_i=0$. The last equation of $B$ makes the restored sum exactly 1. The bound is finite in the retained edge count and high-name count, independent of width.

The algorithm, if used, needs only the supplied $x$ and signature. It can test the finite signed integer ball for these equations and inequalities. The proof uses $y$ to establish the existence of a move, and the test requires no target operand. Conversely, any such move returns a feasible target $x-v$ at $q-1$ by §1. **At a signature feasible at $q$, feasibility at $q-1$ is equivalent to a bounded move from some supplied placement and to a bounded move from every supplied placement.** There is no claim for a signature absent at either width. In reconstructing the exact target, delete one specified actual original added leaf and assign the new complement bijectively to the remaining actual root leaves. No retained name or edge is removed. Remaining added labels may change. The signed move does not require a common label order across disappearing leaves or binary motion of retained coordinates. No test over the finite ball was executed.

## 3. An exact cofinite signature that never has a binary decrement

Take the actual named retained edges
$$
rH,\ zH,\ XA,\ AH,\ HC,\ CY,\ YB.
$$
These form a tree with path $H-C$ witnessing the lobster for every augmented original. The vertices $r,z,A,Y$ are one step from the path, and $X,B$ and all added actual root leaves are at distance two. Use $a=1$, integers $y\ge2$, $x>3y$, and $m=1+2x+3y$. The ordered named coordinates are
$$
(z,r,Y,B,C,X,A,H)=(0,1,1+y,1+2y,1+3y,1+x,1+2x,m).
$$
The strict order follows from the two inequalities. In the stated actual edge order the weights are $(m-1,m,x,3y,2x,2y,y)$. Weight 1 is absent, the low pair $(0,2)$ contains exactly one retained label, and the only upper edge is $zH$ at weight $m$. The other six edges own $H,X,C,A,B,Y$ in the stated order with $zH$ omitted. Their distinct weights equal the six high labels minus one. All signature conditions hold. The $q=m-7$ actual added root leaves take the complement in increasing order of their names.

Conversely write $y_w=h(w)-1$ on the six high names. The same edge-type and owner equations force
$$
y_A=2y_X,\quad y_B=2y_Y,\quad y_C=y_Y+y_B,\quad
y_H=y_A+y_C=m-1.
$$
The high zone lower bound gives $y_Y\ge2$, and $C<X$ gives $y_X>3y_Y$. No other constraint beyond these two inequalities remains, by the explicit construction above. With $y=2+s$ and $x=3y+1+t$, the exact widths are
$$
m=21+2t+9s,\qquad s,t\in\mathbb Z_{\ge0}.
$$
Odd widths begin at 21, even widths begin at 30, and all widths $m\ge29$ occur. The largest missing width is 28.

For every potential binary decrement within this signature, the low bits at $z,r$ vanish and the D323 equations require
$$
z_A=2z_X,\quad z_B=2z_Y,\quad z_C=z_Y+z_B,\quad
z_H=z_A+z_C,\quad z_H=1.
$$
The first two equalities force both pairs of bits zero, so the next two force $z_H=0$, a contradiction. In particular shared feasibility of a signature at adjacent widths does not guarantee any binary witness in it. This result refutes the per-signature implication, leaving global H-Z, global H-S and ordinary gracefulness outside its negative scope.

Here is a literal adjacent comparison. Use the original $R$ above and a pool of actual leaves $\lambda_1,\ldots,\lambda_{23}$, all at $r$. At width 29 delete $\lambda_{23}$ and keep the other 22 literal names.

| Width | $x,y$ | Retained labels in order $z,r,Y,B,C,X,A,H$ | Edge differences in order $rH,zH,XA,AH,HC,CY,YB$ | Gaps in high order, then tail |
|---:|---|---|---|---|
| 30 | $10,3$ | $0,1,4,7,10,11,21,30$ | $29,30,10,9,20,6,3$ | $1,2,2,0,9,8,0$ |
| 29 | $11,2$ | $0,1,3,5,7,12,23,29$ | $28,29,11,6,22,4,2$ | $0,1,1,4,10,5,0$ |

At each row assign the increasing complement of the displayed retained labels in $[0,m]$ to the successive actual $\lambda_i$. Its edge weights are these same values minus one. The unassigned high labels exactly match the missing middle differences after subtraction, and the actual leaf labeled 2 supplies weight 1. The retained edges supply the unique maximum. This is a full named construction at both widths.

The signed move is $(1,1,1,-4,-1,3,0)$ with norm 11. In this family any adjacent signed move has
$$
v=(\Delta y,\Delta y,\Delta y,\Delta x-3\Delta y,\Delta x,3\Delta y,0),\qquad
2\Delta x+3\Delta y=1.
$$
With $|\Delta y|\ge3$, the first three and sixth coordinates alone cost at least 18. The only other possibilities have $\Delta y=1$ or $-1$, since it is odd. These give norms 11 and 13 respectively. Thus 11 is exact at the displayed pair. The construction and all arithmetic above are symbolic.
