# Quota-aware cut minors and physical transfer

## 1. Exact balanced cut

Let |R₁|=|D₁| and |R₂|=|D₂| for the actual residual alphabets. At each cell put the sum of the variables z_u of its eligible physical hosts. Host alternatives with the same cell remain separate summands. Put t on the two cross rectangles B and C, and write A,E for the internal rectangles. In any full bijection, if r rows of R₁ leave D₁, exactly r columns of D₁ remain for R₂. Thus the cut grade is 2r.

A word determines four unique crossing sets I⊂R₁, J⊂R₂, K⊂D₁, H⊂D₂, each of size r. Its four independent *resource* bijections are the matchings I→H, J→K, R₁∖I→D₁∖K and R₂∖J→D₂∖H. Conversely these four bijections, together with their actual host choices, reconstruct the word. Write

```text
P(I,J,K,H) = per B[I,H] · per C[J,K]
             · per A[R₁∖I,D₁∖K] · per E[R₂∖J,D₂∖H].
F_cut(t) = Σ_r t^(2r) [z^q] Σ_(I,J,K,H of size r) P(I,J,K,H).
```

The rectangles in this product have no grade t attached. An empty matching contributes 1, including all four empty blocks when no resources remain. An impossible nonempty block contributes 0. Over characteristic two the signs in each determinant disappear, so permanent may be replaced by determinant in all four factors and in the full matrix. This is coefficient-wise reduction of the literal integer formula. Over the integers positive and positive-even counts are distinct from zero. In characteristic two equal weighted words may cancel, including contributions from different crossing sets.

## 2. Physical quotas, truncation and ranks

Carry out the calculation in S[z]/(z_u^(q_u+1) for every u), for S=Z or F₂ (and extend by t). The residue classes of the monomials with every exponent at most q_u form an S-module basis, by the monomial ideal. Multiplication only discards over-quota monomials. No discarded receipt could subsequently contribute to z^q because further exponents are nonnegative. Thus the target coefficient survives exactly and [z^q] is a coefficient functional on this basis. At q_u=0 this simply removes host u. All four factors must use the same variables. A surviving contribution requires four receipt vectors adding to q. Independently taking four target coefficients or independently counting the budget twice loses shared-host information.

The following filters are sufficient, with their stated scope.

1. In any rectangle a literal host u has receipt capacity at most the smaller of q_u and the number of its distinct eligible rows and columns. With fixed h and a fixed positive d its incident labels are at most h(u)−d and h(u)+d. Any collection of rows or required columns confined to a host set U uses at most Σ_(u∈U)q_u such receipts. Apply this test jointly to disjoint row sets in *both* crossing rectangles. More generally, for fixed crossing sets let S_B,S_C be the supports of the crossing permanents (integer nonnegative coefficients) in their exponent vectors. If no b∈S_B,c∈S_C satisfy b+c≤q, the entire term vanishes. The internal blocks must then jointly supply q−b−c. These bounds detect capacity constraints even when both projected crossing matchings separately exist.
2. An identically zero **permanent** on the unweighted-support indicator matrix means no projected matching and excludes its corresponding term integrally. A zero determinant minor in the actual polynomial ring or the characteristic-two quota quotient excludes the term modulo two. A zero determinant minor alone gives no integral exclusion. Independent cancellations after evaluating all variables at 1 say nothing about a particular quota monomial.
3. If either crossing rectangle has rank less than r over the fraction field of F₂[z], all its r-minors vanish as polynomials, by injection of the polynomial ring into its fraction field. The same vanishing suffices in the quotient. In a commutative quotient ring an explicit factorization through s<r columns implies minor vanishing by Cauchy–Binet, whose determinant expansion is valid over a commutative ring. This is a specific certified bound; the truncated ring can have zero divisors and requires no ambient field-rank interpretation. Integer/rational determinant rank alone does not exclude positive integer counts.
4. When support and quotas force crossing sets and particular physical receipts, debit each of their actual rows, columns and host positions. Decoding a surviving block contribution restores those exact receipts. The remaining polynomial carries the corresponding monomial factor and actual crossing grade. If the remaining blocks still share a host, use the combined remaining quota throughout. An odd term at one set is enough for full oddness only when all other terms in the total are proved even or eliminated.

For more than two bands, dispatch each row-band's rows by destination and each column-band's columns by source. Match corresponding dispatch pieces when their sizes agree. The chosen dispatches partition words exactly into products of rectangle permanents. Diagonal contributions use grade zero and off-diagonal ones grade one for total band crossings, or use separate variables per ordered pair. Summed blocks conserve in- and outflow at every band. A cut which groups several bands counts only crossings of the group boundary and can project same-group off-diagonal transfers to grade zero. An adaptive cut chosen as a function of the supplied frame can be analyzed by this formula. Word-dependent cuts need a disjoint canonical assignment or explicit weights to avoid counting a word twice.

## 3. Baseline schedules and physical cycles

Use the given actual core C and B=C+v₀ with v₀ an actual pendant at an endpoint u*. D290 starts at v₀=0 and puts u* at the top raw rank. Internal nested cuts leave v₀ at 0 and push u* to the final maximum. That receipt (weight m) is forced in the full core fiber, since only the pair 0,m realizes weight m. Debit the actual host and restore the named v₀ after allocation. For each cut of width w_i the base labels, new band starts and weight starts obey

```text
h(u)   = g(u) + Σ_(r_j≤g(u)) w_j
r'_i   = r_i  + Σ_(r_j<r_i) w_j
d'_i   = d_i  + Σ_(d_j<d_i) w_j .
```

D344/D345's actual anchor correspondence maps each free label x to a unique baseline required difference φ(x); it covers both alphabets regardless of the anchor totals q⁰. Relative to φ, any literal matching defines a resource permutation. On each cycle C the change is the sum of e_new host−e_anchor at its actual rows. An alternative host with the same difference is a length-one cycle. Distinct cycles of one permutation have disjoint labels and difference receipts. Conversely choose disjoint slot cycles with eligible actual hosts and fill all unused cells by their baseline anchors. This supplies literal spectrum and exact host load q⁰+Σ_CΔ(C). There is no requirement for an individual cycle to respect the target quota in isolation. Repairs which share an actual row or output weight cannot be combined simply by adding vectors.

As D345 shows, signed affine itineraries must hit literal destination intervals, close and avoid repeated slots. A vector decomposition ignoring these constraints is insufficient. A reflection between opposite hosts across two bands supplies the special independent selection below. D375 signed orders prevent a universal bounded-length rule even on some fixed frames, so other geometries and the general itinerary remain available. [D290 §3](../../../research/D290_ADAPTIVE_RECURSIVE_PHASE.md) · [D344 §§1–4](../D344_NESTED_CORE_GAP_ALLOCATION/PROOFS.md) · [D345 §§1–4](../D345_SIGNED_DISPLACEMENT_CYCLES/PROOFS.md) · [Independent selector](SUPPLY.md)

## 4. Exact source comparison

D345 supplies the physical baseline and cycle packing, including affine closure and capacity guards for an itinerary. D348 compresses chronological paired resources with literal ownership; its finite parameter regions do not independently supply crossing choices at arbitrary order. D349 factors along actual closed boundaries with shared endpoints and shows unbounded width within its declared architecture, even on known ordinary originals. D357 supplies the ordinary colored permanent, parity and alternating cycles. D372 removes unsupported physical triples count-preservingly. D375 grades the same physical words by total interband crossings and derives literal circulation. The cut-minor identity reorganizes that existing polynomial at a balanced separator and exposes how one host quota can couple opposite directions. These uses require the full eligible host identities. [D348](../D348_CHRONOLOGICAL_GAP_COMPRESSION/PROOFS.md) · [D349](../D349_MULTIPORT_BOUNDARY_DECOMPOSITION/BOUNDARIES.md) · [D357](../D357_ALGEBRAIC_QUOTA_NONVANISHING/PROOFS.md) · [D372](../D372_QUOTA_SUPPORTED_GEOMETRY/PROOFS.md) · [D375](../D375_CROSS_BAND_CIRCULATION/PROOFS.md)
