# D345 bounded provisional outcome

All six original rows completed the one initially admitted traversal. The actual grand totals equal the independently proved tight registration: 12,360 rank attempts, 32,144 coordinate frames, 2,102,016 full quota maps and 5,876,080 recursion states. All six completed numerical dispositions remain PROVISIONAL. Counts preserve all actual core vertices and either numerical orientation, and quotient only alternative naming among actual sibling leaves at the same host. [Registration](REGISTRATION.md) · [Archive index](RAW_INDEX.json).

## Per-word and per-frame masks

The disjoint columns below record individual positive host words. The same feasibility predicates at a fixed frame are summarized in the following table. A width, rank or actual host assignment for a different frame constitutes a different trial.

| Original | Host words | N only | B without K | K without B | K_own |
|---|---:|---:|---:|---:|---:|
| A | 564,480 | 252 | 60 | 300 | 24 |
| B | 69,888 | 40 | 48 | 24 | 32 |
| C | 362,880 | 104 | 30 | 92 | 26 |
| D | 56,448 | 18 | 12 | 38 | 20 |
| E | 322,560 | 30 | 12 | 54 | 4 |
| F | 725,760 | 196 | 84 | 228 | 124 |
| **Total** | **2,102,016** | **640** | **246** | **736** | **230** |

The 1,852 N host words contain 476 B words and 966 K words, with 230 in their intersection K_own. The 2,100,164 remaining host words fail the literal difference inventory.

| Original | Frames | No N | N, neither B nor K | B, no K | K, no B | K_own available |
|---|---:|---:|---:|---:|---:|---:|
| A | 9,408 | 8,952 | 150 | 48 | 234 | 24 |
| B | 2,912 | 2,784 | 40 | 32 | 24 | 32 |
| C | 6,048 | 5,832 | 84 | 24 | 84 | 24 |
| D | 2,352 | 2,268 | 18 | 8 | 38 | 20 |
| E | 5,376 | 5,288 | 28 | 8 | 48 | 4 |
| F | 6,048 | 5,592 | 112 | 36 | 208 | 100 |
| **Total** | **32,144** | **30,716** | **432** | **156** | **636** | **204** |

Frame flags are the bitwise OR over individual maps. In principle a frame can have both B and K without a common positive. This would be mask 7 and occurred zero times here. All four positive disjoint frame types occur in every original. Each original has K_own at alternate placements. The retained data therefore separate three design choices at fixed frames, with no observed all-placement separation among these predicates on this roster.

## Literal witnesses and custody

The first positive host word for each of the four disjoint classes is retained per original. These zero-based `(rank,frame,map)` ordinals identify the witnesses exactly. Complete per-frame flags are available in the archived traces.

| Original | N only | B without K | K without B | K_own |
|---|---|---|---|---|
| A | (0,51,45) | (0,55,19) | (0,80,33) | (0,170,59) |
| B | (64,94,7) | (64,69,23) | (64,64,12) | (64,34,23) |
| C | (64,86,33) | (64,125,59) | (64,90,43) | (70,55,57) |
| D | (400,68,13) | (1928,14,19) | (400,104,15) | (400,54,19) |
| E | (546,480,2) | (546,20,23) | (546,70,19) | (546,230,48) |
| F | (64,88,119) | (64,121,119) | (64,106,87) | (64,52,119) |

For example, A's B-without-K witness uses core `(u,a,b,c,d)=(0,1,7,8,9)`. Labels 2,3,4,5,6 belong to b,d,a,d,c, respectively. Within one band their cycle is 2→5→4→3→6→2. It has length five and includes reflected moves, so the declared long K branch rejects it. A's K-without-B witness instead uses core `(0,2,4,8,9)`, with the cycles 1→7→5→1 and 3→6→3, each crossing bands. Its K_own witness uses core `(2,3,7,8,9)` and fixes the two exterior cells at actual host d, using one wholly internal three-cycle. All retained K or K_own first representatives have maximum cycle length at most three. This last statement is about the 12 retained representatives, not every successful map in those classes. [Proofs](PROOFS.md) · [Archive index](RAW_INDEX.json).

At 21 selected first-witness frames there was exactly one successful map. The other three recorded frames have exactly two successes each. C's selected K-without-B frame and E's selected B-without-K frame have two successes in their respective classes. F's selected K-without-B frame has one K-without-B map and one N-only map. The additional maps leave each selected frame's recorded existence class unchanged. [Independent readback](INDEPENDENT_REVIEW.md).

Each `science-*/ranks.bin` keeps one acceptance byte for every attempted rank. Each `science-*/primary.bin` keeps `<HHHB` with zero-based rank and frame ordinals, map count and exact union flag, then one byte per attempted host word in registered order. Map bytes are 0, 1, 3, 5 and 15 for the above classes; a partial frame would carry bit 128. The per-original result JSON retains actual named coordinates, resource-to-host words, both label certificates, literal original differences and all selected colored arcs. Differences between consecutive oriented target and source indices and pure-translation flags are retained even for short cycles. The trace is a lossless reconstruction reference to other individual tried maps; no additional graph originals or hidden attempts were introduced. [Traversal](cycles345.py) · [Originals](ORIGINALS.json).

## Independent comparison and scope

The separate review worker completed, drained and verified literal named inventories for all 24 retained pairs. Its B/D comparison independently generated 5,264 nested frames, 126,336 resource permutations, 3,232 complete color choices and 212,040 color-recursion states. It reconciled every individual flag and both trace digests, with no difference. Cases B and D have sibling multiplier one, so the 144 and 88 successful host maps respectively correspond to the same number of actual named labeling witnesses in that restricted nested traversal. The comparator did not traverse unrestricted core geometries or the other four originals. [Comparator](comparator345.py) · [Independent readback](INDEPENDENT_REVIEW.md).

The evidence shows why a selector needs to adapt actual geometry before treating any observed fixed-frame restriction as intrinsic. The separate symbolic constructions prove fixed-frame incomparability and an infinite adaptive rescue without relying on these numerical counts. The finite tests establish no universal K, B or N selector and no expansion of the ordinary supplier union. [Decision](DECISION.md).
