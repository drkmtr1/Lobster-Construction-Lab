# D370 bounded outcome

All six initial jobs sealed, with every declared geometry lane completed and both frozen panels counted. All results are **PROVISIONAL**. Geometry counts refer to distinct named core maps within each lane. Balancing gives an exact scalar assignment at the recorded frame, including frames with repeated core weights. “Eligible” below means admissible and exact-balanced, and “screens” means these eligible frames also passed all declared necessary checks. [Original raw index](ARCHIVE_INDEX.json)

| Lane | Geometry | Correct residue | Scalar balance | Distinct core differences | Eligible | Screens |
|---|---:|---:|---:|---:|---:|---:|
| G0 | 280 | 64 | 16 | 130 | 9 | 8 |
| G1 | 500 | 407 | 141 | 252 | 72 | 53 |
| G2 | 1,960 | 925 | 304 | 903 | 157 | 107 |
| Total | 2,740 | 1,396 | 461 | 1,285 | 238 | 168 |

Among residue-correct frames without balance, 922 had target outside the overall attained endpoints, and 13 had a hole in the union despite correct residue and in-range target. Repeated core differences occurred on 1,455 frames, including 223 with scalar balance. Across the 238 eligible frames, overlapping necessary failures were 59 unsupported inventories, 64 deficient matchings and 11 inadequate actual host bounds. No eligible frame failed the odd/even inventory check. Eight other admissible, residue-correct frames failed the parity-capacity bounds despite correct scalar parity. [Interpretation and falsifiers](SYNTHESIS.md)

### Exact issued panel boundaries

Entries below are zero / positive-even / odd counts. A dash denotes an empty released panel, including every E-case G0 by parity. Each original had at least one retained odd frame in both singleton lanes. No result outside its selected panel is inferred.

| Original | G0 A | G0 B | G1 A | G1 B | G2 A | G2 B |
|---|---|---|---|---|---|---|
| E1 | — | — | 4 / 1 / 1 | 0 / 1 / 5 | 5 / 0 / 1 | 1 / 0 / 3 |
| E2 | — | — | 5 / 0 / 1 | 5 / 0 / 1 | 5 / 0 / 1 | 2 / 1 / 2 |
| E3 | — | — | 4 / 0 / 2 | 3 / 2 / 1 | 3 / 0 / 3 | 3 / 2 / 1 |
| E4 | — | — | 4 / 2 / 0 | 1 / 2 / 3 | 2 / 4 / 0 | 4 / 0 / 2 |
| M1 | 0 / 3 / 1 | — | 0 / 2 / 4 | — | 3 / 1 / 2 | 2 / 2 / 2 |
| M2 | 2 / 1 / 2 | — | 0 / 2 / 1 | — | 3 / 2 / 1 | 3 / 2 / 1 |

Total 135 counted frames, with 64 zero, 30 positive-even and 41 odd. Among those, 113 passed all global necessary screens, including 42 zero counts. The other 22 counted frames all had zero. Panel B totals by lane are G1 9 / 5 / 10 and G2 15 / 7 / 11. All 2,605 geometry frames outside the panels have unvisited spectral counts, including 103 eligible frames. No adaptive panel, correction menu, scientific replay or qualifying rerun occurred.

The 71 positive frames retain representative literal checker certificates, conditioned by actual host when appropriate. A frame may retain several occurrences of the same named allocation through distinct report fields. D358 fully forced 15 odd words, rejected 42 by forcing and seven by a component contradiction, and left 71 with interior components (26 odd, 30 positive-even, 15 zero). No positive frame needed an extremal-moment certificate or had multiple nonempty residual components in this comparison. [Independent audit](AUDIT_REVIEW.md) [Account](ACCOUNT.md)
