# D432 scientific account

I sealed 225 F, 225 P and 68 G records under one native allocation. G includes 34 pure tests, four direct mixed tests and 30 derived mixed verifications without further selector traversal. There were no unsealed debits, stops at caps or invalidation reruns. I and unused R1–R3 are closed. [Results](RESULTS.json) · [Custody](CUSTODY_I.json) · [Gate review](GATE_REVIEW.md)

| Measure | I actual |
|---|---:|
| Charged primitives, including controller | 2,262,526,632 |
| Charged states, including controller | 12,589,388 |
| Combined process seconds | 306.296875 |
| Active scientific wall seconds | 16.5918324 |
| Native read bytes | 1,117,542,722 |
| Native write bytes | 6,542,599 |
| Combined commitment bytes | 537,935,872 |
| Retained bytes before native finalization | 6,537,419 |
| Qualified and peak workers | 32 |
| GPU execution and VRAM | 0 |

Of the 210 registered branch/endpoint lane contexts, 176 had no positive structural parent, so their G predicates were never eligible. First-positive structural and growth exits preserve unvisited candidates beyond the sealed cursor. The controller charge is one billion primitives and ten million states. Native and logical counters are cumulative across all phases, with finalization headroom reserved within the same allocation. The archive has 3,114 individually verified members. [Retained audit](AUDIT.md) · [Separate support account](SUPPORT_ACCOUNT.md)

