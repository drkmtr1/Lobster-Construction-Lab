# D362 unreleased diagnostic roster and exact bounds

The following are the issued minimum-support originals, derived using the repository profile convention. The listed \(s:i\) form the actual spine in index order, and each listed center \(b:i:j\) joins its actual \(s:i\). Each center has the one actual terminal \(l:i:j:0\) and the spine vertices have no pendant quota. All and only the displayed spine names and centers are in the induced nonleaf core. This accounts for the literal edges without choosing candidate labels. [Profile implementation](../../../lcl/model.py) [Issued roster and scope](ISSUED_PACKET.md)

| Case | Profile | Spine names | Actual occupied centers | \(n,k,p\) | Chamber scope |
|---|---|---|---|---|---|
| 01 | \([[1,1,1]]\) | \(s:0\) | \(b:0:0,b:0:1,b:0:2\) | \(7,4,3\) | all six named orders |
| 02 | \([[1,1],[1]]\) | \(s:0,s:1\) | \(b:0:0,b:0:1,b:1:0\) | \(8,5,3\) | all six named orders |
| 03 | \([[1],[],[1,1]]\) | \(s:0,s:1,s:2\) | \(b:0:0,b:2:0,b:2:1\) | \(9,6,3\) | all six named orders |
| 04 | \([[1,1],[1,1]]\) | \(s:0,s:1\) | \(b:0:0,b:0:1,b:1:0,b:1:1\) | \(10,6,4\) | \(b:0:0,b:1:0,b:0:1,b:1:1\) |

Literal reversal sends section \(i\) to the last index minus \(i\), retaining branch and terminal indices in each transported section. Each actual center retains its edge to the transported spine and terminal. Case 03 keeps the empty middle section as the actual degree-two spine vertex. Case 04 has two adjacent degree-three spine junctions. These are structural identities for the unreleased roster. No production freeze was issued. The three-arm proof concerns precisely the symbolic named topology of Case 01 and applies independently of permutations of its three named centers. No diagnostic residual membership is assumed.

For each path, write \(a_t\) for its number of cells at host column \(t\). The path enters each column once, makes \(a_t-1\) gap steps and then moves to the next column, so it is in bijection with positive compositions of \(k+p-1\) into \(p\) parts. Their count is \(\binom{k+p-2}{p-1}\). Each fixed rank and orientation contributes \(\prod a_t\) base assignments. For cases 01–03 the identical prefix-subset cache would leave \(\prod(1+a_t)-1\) ray proposals at each base, and for case 04 it leaves \(\sum_r\prod_{u\in P_r}a_u\). Each chamber's full joint choices including the base contribute \(\prod_{i} a_{\sigma(i)}^{p-i+2}\). Sum over compositions and named chambers, and multiply by \(2k!\). This gives:

| Case | Base envelope | Direction envelope | Tuple envelope | Execution disposition |
|---|---:|---:|---:|---|
| 01 | 2,688 | 60,672 | 741,888 | **UNVISITED / NOT RELEASED** |
| 02 | 30,240 | 920,160 | 20,364,480 | **UNVISITED / NOT RELEASED** |
| 03 | 362,880 | 14,463,360 | 532,707,840 | **UNVISITED / NOT RELEASED** |
| 04 | 1,140,480 | 35,568,000 | 2,281,864,320 | **UNVISITED / NOT RELEASED** |
| Total | 1,536,288 | 51,012,192 | 2,835,678,528 | 19 chamber menus unreleased |

For an independent expression for the arithmetic let \(A_j(z)=\sum_{x\ge0}(x+1)^j z^x\). Coefficients at \(z^{k-1}\) of the corresponding products compute sums over the positive compositions by \(a_t=x_t+1\). For tuples these coefficients in post-base exponent order \(2,\ldots,p+1\) are \(2576,14142,61656,1584628\), each multiplied by \(2k!\) and its number of named chambers. For full named subset reuse the direction generating function is \(2^p(1-z)^{-3p}-(1-z)^{-2p}\). For case 04 the direction coefficient sum is \(1782+3652+6930+12336=24700\), from \(\sum_{r=1}^4 A_2^r A_1^{4-r}\). These are prospective unfiltered envelopes, not executed work. No traversal, prefix or tuple receipt exists.
