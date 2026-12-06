# D392 exact circular balance, rotation and deletion classes

## 1. Complementary spectral classes of an inserted named leaf

Let Q=T−z have n≥1 vertices, with actual retained parent r of z. Let h be graceful onto [0,n−1] and put N=n+1. Insert at old cut c in [0,n], set F(z)=c and shift each old rank at least c by one. The old weight d becomes d+ε_d, where ε_d is the crossing flag of its actual old edge. Use sentinels ε_0=0, ε_n=1. For j=1,…,n the retained literal multiplicity is
```text
m_j=1−ε_j+ε_(j−1).
```
This formula counts an unshifted original j and a shifted original j−1; the sentinels exclude nonexistent old edges at both boundaries. The new literal weight w=|F(r)−c| lies in [1,n]. Rotation can only exchange j with N−j. For A_j=ε_j−ε_(n−j), the combined target multiplicities at j and N−j are
```text
2−(A_j−A_(j−1))+1[j=w]+1[j=N−w].
```
Thus the exact class balance is A_j−A_(j−1)=1[j=w]+1[j=N−w] for j=1,…,n. At j=N−j this expression doubles the same literal multiplicity, so it still requires exactly one owner. Equivalently
```text
A_j=−1+1[j≥w]+1[j≥N−w],       0≤j≤n.
```
The profile is antisymmetric under j↦n−j, has two unit jumps (one jump of two when they coincide), and ends at +1. A run with A_j=0 means equal complementary old flags, without prescribing their shared value. At an end cut all actual flags are zero and the only viable new class is {1,n}. For n=1 the sentinels alone give jump two at 1 and the actual new edge is the singleton class with required weight 1.

After class balance, the D353 interval-XOR selector must use **all actual enlarged edges**. For ranks l<u on one edge, new origin t exchanges its literal d with N−d exactly when l<t≤u. For two edges e,f in a size-two class let β indicate that its current literal weight is the larger member. The exact separation condition is I_e(t) xor I_f(t) = 1 xor β_e xor β_f. The self-complementary class needs no separation. Each pair's forbidden t values are the constant-XOR cells cut out by at most four interval endpoints. Add one over each forbidden integer range using a difference array of length N+1. Exactly the t with cumulative count zero supply a graceful target. Class buckets indexed by min(d,N−d), bounded endpoints per pair and one scan cost O(N) time and space for one gap after F is given. For all gaps at one host this costs O(n²) indexed time. Labels are bijective for every origin by rotation modulo N; the remaining test is precisely the ordinary difference inventory. Class-preserving orientation constraints cannot be inferred from the jump profile alone. [D353 primary selector](../D353_LARGEST_SPECTRUM_CONTRACTION/PROOFS.md#circular-cut-selector)

Complementing h and replacing c by n−c preserves each old ε and w, swaps F with n−F and maps target rotation parameter t to −t mod N. Complementing the old cyclic origins similarly preserves all graceful rotations up to complementary labels. The argument applies at the endpoints and to the actual new edge. For source enumeration each real maximum edge has one chosen numerical orientation. Its omitted orientation is exactly this named complement and preserves every evaluated predicate, with actual certificates easily complemented.

## 2. Linear and circular predicates and witness correspondence

For a fixed graceful named source and eligible host, E0 means the host is extreme on h. L means an actual one-gap D355 lift on h. E1 means extreme on some graceful numerical rotation of h. R means such a linear lift on some graceful numerical rotation of h. C means insert into the original circular order and choose any final graceful origin. A physical zero host can attach the new maximum n at c=n, and an old maximum host attaches zero by shifting all old labels at c=0. Thus E0⊆L⊆R⊆C and E1⊆R. The end gap is represented twice as c=0,n, with the same circular insertion at origins differing by one. No menu omission follows from that identity.

A rotated source h_s and insertion put all old names in their inherited circular order and put z between two cyclic neighbors. This is an insertion before the corresponding old rank of h, followed by a final rotation. Conversely, a C witness with z at literal rank i yields a unique increasing compression deleting i. The old circular order stays fixed, so the compressed actual Q labels are a numerical rotation of h. The witness has a graceful compression iff that rotated map lies in the graceful source set. In that case insert at its actual literal cut i to recover the exact target. Therefore R witnesses are exactly C witnesses whose actual compression is graceful. A single nongraceful compression does not itself imply R-negative on the fixed operand: another C witness may compress gracefully. A C-positive/R-negative operand yields ordinary gracefulness at that target, with no A7 rank-gap instance supplied by that operand.

For the root-zero star Q of order n≥2, let a specific leaf have old rank p=1,…,n−1. At every interior cut c the low count is c−1 and the missing weight is c. The marked leaf can pay it exactly at c=(p+1)/2 when p is odd. At c=0 it can pay n iff p=n−1; c=n cannot lift at a true leaf host. So L iff p is odd or p=n−1. Graceful star rotations must put its center at 0 or n−1 by incidence of the maximum edge, giving only t=0,1. Complement of the t=1 source fixes the center at zero and sends the marked rank to n−p. Hence R holds for even nonextreme p exactly when n is odd.

In fact C=R for this family. In a graceful one-leaf extension, each of the n−1 old differences is incident to the old center. At most one edge is outside it. If the center's literal location is neither extreme, the new edge must pay n and the old center must still see weight n−1. Thus the center rank is 1 or n−1. At center rank 1, the retained vertex of rank n must be the old host and z must be zero; its deletion makes the center extreme in the compressed star. The complementary case follows by reversal. If the center was already extreme it remains extreme after compression. In tiny cases including n=2 the same argument applies with duplicated rank options, and a singleton Q lifts directly.

For n=5,p=2 the prescribed c=4 and t=1 modulo 6 give center 5, retained leaf labels 0,1,2,4 and new z=3 adjacent to the old leaf at 1. Center-edge weights are 5,4,3,1 and the new edge gives 2. This is strict beyond L for that source, with a graceful compressed star and hence an R witness.

## 3. A strict C witness and a correlated all-host adverse source

Use actual path q_0,…,q_6 with fixed D355 ranks (1,5,0,6,3,2,4). Old weight-owner rank endpoints by weights 1,…,6 are (2,3),(2,4),(3,6),(1,5),(0,5),(0,6). In the mod-7 old ring, class {1,6} permits only origins 0 and 3, as its two interval bits must agree. Class {3,4} excludes 3. Thus the only graceful numerical rotation is the given source.

Attach z to actual q_4 of old rank 3. The only interior injective linear cuts 1,2,4,5 miss respectively 5,4,2,3, while the actual new edge pays 3,2,1,2. End cuts miss 7 and pay 4. Thus R fails. At c=1 the old enlarged path ranks are (2,6,0,7,4,3,5), with z=1. Rotate at t=4 modulo 8. The final path ranks are (6,2,4,3,0,7,1) and z=5. The actual path differences are 4,2,1,3,7,6 and the new edge pays 5. The target is a caterpillar using the actual old path as spine. Deleting rank 5 compresses the old path to (5,2,4,3,0,6,1), with a repeated 3. This proves strict C beyond R at one fixed source and actual host.

For P8 with only single deletions, the representative Q=P7 has one unrooted class and both actual endpoint hosts are eligible. With the same h they have ranks 1 and 4. The table follows directly from the crossing flags of the six actual rank pairs above. A dash means the two-jump profile is impossible even with arbitrary permissible w.
```text
c                       0      1      2     3     4      5     6     7
class-balanced w        1,7    3,5    4     —     2,6    3,5   —     1,7
actual host p=1         2      1      1     2     3      4     5     6
actual host p=4         5      4      3     2     1      1     2     3
```
Thus one actual shared source defeats both real single-deletion hosts even for C. This is a counterexample to the proposed universal shared-class C robustness assertion and its narrower R version for one-name P8, without excluding adaptive choices, two-name logs or ordinary gracefulness. [D355 exact preceding adverse sources](../D355_ADAPTIVE_RANK_GAP_INDUCTION/ROBUST_OBSTRUCTION.md)

## 4. Exact rooted transport and structural coverage

For a finite named tree use the parenthesized rooted code built from sorted child codes, enclosing their concatenation in one pair of parentheses. Balanced strings parse uniquely into their children. By induction two such rooted codes agree iff a rooted named isomorphism exists. Pair equal-code children with actual-name tie ordering and recurse to construct a literal bijection. The least rooted code over all actual root choices is an exact unrooted canonical form. Directly checking vertex bijections and complete edge images verifies each recorded map independently. These operations use exact strings, with no reliance on hash equality. Computing all rooted codes by direct recomputation is polynomial, for example O(n³ log n) symbol work with bounded-length strings and naive sorting.

For one deletion class choose an actual representative Q and include r in S exactly when a rooted isomorphism to some actual retained graph maps r to that log's physical host. Retain the corresponding named map for each eligible pair. If S meets every actual edge, the true weight n−1 edge of every graceful labeling has an endpoint in S. That endpoint is extreme and its mapped deletion therefore lifts by an end gap. For n=1 actual S is nonempty whenever a real log exists, so it lifts as well. It suffices more generally to hit the support of all possible maximum edges over graceful sources. This support is a theorem duty rather than an independent input supplied by sample counts. Robust R in some class at every residual original would give one-name A7 under induction. Robust C would give ordinary induction on the same proved domain, with no claim about compression. Ordinary proof does not require either robustness assertion, as the exact P8 control demonstrates. [Independent selection and limits](SELECTOR.md)
