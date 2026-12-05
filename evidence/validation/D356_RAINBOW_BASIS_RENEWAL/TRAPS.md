# D356 bounded-transposition obstruction at structural potential one

Fix an integer R≥1, a prime p>4R+3 and an odd integer s≥2R+5. Put m=ps. For the issued radius two one can take p=13, s=9 and m=117.

## Actual original and exact initial scores

The physical centers u,v of a double star are joined. Each actual leaf ℓ_i has its own name for i=1,…,m−1. Give the centers start labels 0,m and each leaf label i. Let A={±1,…,±(R+1)} modulo p and let B be its complement. Attach the leaf at u if its residue lies in A and at v otherwise, with one exception: attach ℓ_p at u. This fixes all original incidences. The exception splits {p,m−p}, which would have both leaves at v. Both host quotas are odd, because before the exception every complementary pair lived at one host and m is odd.

Every intact complementary pair supplies both its weights i and m−i. The split pair supplies p twice and omits m−p. The center edge supplies m. Thus κ=1. In the auxiliary copy, replace the edge (0,p) by (m,p). This reconnects the single detached leaf and supplies m−p. The base overlaps the target in m−1 edges, so η=κ=1.

The original is independently graceful. With a leaves at u and b at v, put u=0, v=b+1, give the actual u leaves [b+2,m] and the v leaves [1,b]. The two leaf spectra and central weight b+1 partition [1,m]. This is a literal supply for the underlying named double star.

## Changing at most 2R names cannot reach zero

Let g be any proposed graceful labeling differing from the displayed start on at most 2R actual names. Since every edge meets a center, weight m requires an extreme center. If both centers are extreme, the center edge supplies m. Each complementary leaf pair must lie within one physical host to give both its own weights, since splitting duplicates a weight within that class. With m odd, no leaf label is its own complement. Complete pairs force even quotas, a contradiction.

If exactly one center is extreme, complement both g and the starting map if needed to put that center at 0 in g. Complementing both preserves changed names, spectra and baseline residue-host membership outside the same exceptional pair {p,m−p}. Let z be the other center's rank in g, and d=min(z,m−z).

If d≥p, every edge at the z-center has weight at most m−p. The required p−1 differences m−1,…,m−(p−1) must all come from the indicated labels on actual leaves at the zero center. This high interval has no exception and contains 2R+2 baseline names at u and p−2R−3 at v. Both numbers exceed 2R. Whichever center now carries zero, at least one required high rank remains fixed on a leaf of the other physical host. That weight is unavailable.

If 1≤d<p, let P be the baseline residue set of the physical z-center, one of A,B. Both are nonempty proper subsets. There exists ρ∈P with ρ−d outside P modulo p. Otherwise the translation −d maps P onto itself and, because p is prime, has one orbit containing every residue. Take 0≤ρ<p and the 2R+1 choices a_j=pj+ρ for j=2,…,2R+2. Set y_j=a_j−d. Each of a_j, y_j and m−a_j lies strictly between p and m−p, by the bounds on s,j,d. None is an exceptional rank. Use x_j=a_j when z=d, and x_j=m−a_j when z=m−d.

The baseline x_j leaf is at the z-center by membership in P and its negation symmetry. The baseline y_j leaf is at the zero center. The pairs are disjoint because each coordinate list is injective and they use different physical hosts. At least one pair retains both its ranks after at most 2R name changes. Its two actual pendant edges duplicate weight |z−x_j|=y_j=|0−y_j|, again a contradiction.

## Consequence

At most R transpositions change at most 2R actual names. At potential one, the only strict lower value is zero. No sequence of at most R transpositions achieves a strict decrease, even with arbitrary intermediate scores. Thus radius two refutes the issued all-state rule, while the general family excludes every fixed move horizon on arbitrary starts. For arbitrarily large primes p with R=floor((p−4)/4) and s=2R+5, m=Θ(R²), giving a lower bound of order √m on the necessary transposition count along this family.

This obstruction occurs on independently graceful caterpillars. It leaves D336-initialized or otherwise restricted reachable classes, larger adaptive horizons and ordinary existence open. It is the consequential symbolic exit for the issued all-state mechanism. No candidate evaluation or numerical evidence is needed. [Structural potential proofs](PROOFS.md) · [Selection](DECISION.md)
