# D301 review deductions: high weights and quota blocks

**Status:** symbolic review deductions, separate from the frozen D301 campaign. They do not rewrite its published claims, promote its exploratory receipts, or authorize another execution. The reviewer derived these statements during the C01 review. The parent Director independently checked the core-A extension; the general lemmas below are supplied for separate review before reliance.

## 1. Exact actual-incidence test for a high weight

Let T be an original tree with m edges and nonleaf core C. Suppose its proposed core labels h are distinct integers in [0,m]. Every original edge has at least one endpoint in C. For a weight d=m-j, its only possible unordered label pairs are

\[
\{i,m-j+i\},\qquad i=0,\ldots,j.
\]

Each pair can represent an actual original edge only in one of these ways:

- Both labels belong to C, and their actual core vertices are adjacent.
- Exactly one label belongs to C, at a vertex with a positive actual pendant quota, and the other label is unused by C.

A pair with two noncore labels cannot be an edge in a tree of order at least three: both vertices would be leaves. A core/noncore pair at a zero-quota core vertex is also impossible. Thus if none of the displayed pairs is eligible, the proposed placement cannot extend to an ordinary graceful labeling. This is a necessary screen, not a supply theorem or a general completeness criterion.

For a collection W of missing weights, label and host capacities must also be respected jointly. If X is a set of unused labels and U a set of actual hosts such that every eligible arc for every d in W uses a label in X or a host in U, then necessarily

\[
|W|\le |X|+\sum_{u\in U}q_u.
\]

The chosen arcs with labels in X use at most |X| labels; all others must use host capacity from U. This inequality is only a necessary condition and does not assert that separate capacity tests suffice.

## 2. Isolated low core label at a zero-quota extreme

Assume distinct actual core vertices z,w,v have labels 0,j,m, where 1<=j<m/2. Suppose:

\[
q_z=0,\quad h(C)\cap[0,j]=\{0,j\},\quad
h(C)\cap[m-j,m]=\{m\},\quad wv\notin E(C).
\]

Then weight m-j is impossible. In its pair list:

- The i=0 pair {0,m-j} would need a pendant at z, whose quota is zero.
- The i=j pair {j,m} belongs to the nonadjacent core vertices w,v.
- For 0<i<j, both labels are outside the core by the two palette assumptions.

This proves the obstruction for any original tree satisfying the hypotheses. It imposes no root requirement on ordinary gracefulness: it rules out the particular supplied placement. Other placements may put zero elsewhere, add a core label to one of the relevant high/low intervals, or realize the needed pair as an actual adjacent core edge.

## 3. General fixed-order quota-block obstruction

Fix an ordering u_0,...,u_s of the actual core, with s>=2. Partition [0,m] into consecutive blocks of lengths q_(u_i)+1, and choose each core label anywhere in its own block. Assume:

1. q_(u_0)=0.
2. q_(u_1)=t, with t>=0.
3. q_(u_s)>=t+1.
4. u_1 and u_s are not adjacent in the actual core.

No such within-block placement can be gracefully completed.

The first block is {0}, so h(u_0)=0. By the forced-tail lemma, a zero-quota root requires maximum core label m. Only the final block contains m, hence h(u_s)=m. The second core label j lies in [1,t+1]. Every intervening core block starts after t+1, so the only core labels in [0,j] are 0 and j. Every core block before the final one ends at most m-q_(u_s)-1, which is strictly below m-j because q_(u_s)>=t+1>=j. Thus the only core label in [m-j,m] is m. Also m>=2t+3>2j: the first, second, and final blocks already have total size at least 1+(t+1)+(t+2). The hypotheses of the preceding lemma apply with w=u_1 and v=u_s.

This rules out all independently chosen endpoints and all interior offsets within those same blocks. It is not limited to the four uniform/alternating patterns used by D301. It does not rule out different core orders, different block definitions, core labels outside their assigned blocks, or other ordinary constructions.

## 4. Application to D301 core A

Core A has actual path v0-v1-v2-v3, an arm a at v1, and an arm b at v2. Its quotas in that named order are (2,0,0,1,alpha,beta), with alpha,beta>=2 and m=alpha+beta+8.

The actual deterministic core sweep has rank order

\[
(v1,v3,b,v2,a,v0).
\]

Its consecutive block lengths are

\[
(1,2,\beta+1,1,\alpha+1,3).
\]

The general block obstruction applies with first vertex v1 of quota zero, second vertex v3 of quota t=1, final vertex v0 of quota 2, and v3,v0 nonadjacent. Hence **every placement inside these blocks fails**, even with arbitrary independent interior offsets.

Equivalently, the forced tail makes v0=m and v3 is either 1 or 2. All other positive core labels lie in [3,m-3]. If v3=1, the missing weight is m-1; if v3=2, it is m-2. The actual pair analysis in section 2 excludes it. This proves the extension without using a bounded solver result, any observed failed receipt, or an exhaustive enumeration.

## 5. Reversed block order and complement

If a forward block is [P,P+q], the corresponding block in the reversed order is [m-P-q,m-P]. Complementation x->m-x maps it exactly onto the forward block, sending any selected interior position to another allowed interior position. Complementation preserves the same named original and all absolute edge differences. Therefore the reverse-order within-block placements are excluded as well. A normalizer that only complements or discards a placement cannot introduce a surviving case.

## 6. Scope and strategic use

The published D301 theorem remains the obstruction to its frozen at-most-eight selector choices. The review deduction shows that adding more endpoint modes, or simply freeing each offset inside those same blocks, cannot repair core A. A materially different candidate must change an assumption used above, such as the order, the block organization, the zero site, or the allowed placement ranges. The lemma does not select which change is promising and does not supply the broader MT-03/04 construction.
