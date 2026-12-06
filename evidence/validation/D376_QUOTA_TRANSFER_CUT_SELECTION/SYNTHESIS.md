# D376 exact synthesis of the retained B1/B2 contrast

The two specified compact D375 records are B1 and B2 retained index 6 (zero based), recipe 0, widths [0,0,0,0,2,0,5,0,0]. They share R=(5,6,9,10,11,12,13), D=(2,3,6,7,8,9,10) and the same actual coordinates. The recorded contrast is one grade-zero word versus three grade-two words. The two locator offsets and frame hashes bind the exact records without requiring archive access. The following is an independent symbolic calculation on the issued retained frame, and the original computation remains PROVISIONAL. [Compact record](../D375_CROSS_BAND_CIRCULATION/SELECTED_SYNTHESIS.json) · [Exact identities](PRIMARY_SOURCES.json) · [D375 synthesis](../D375_CROSS_BAND_CIRCULATION/SYNTHESIS.md)

## Literal support and grade

Use (a,b,c,u,v,w) for hosts (b1,b2,b3,p0,p3,p5), at (15,2,4,16,3,7). The actual residual target receipts are a c² v w times b² in B1 and times bu in B2. The omitted physical hosts are zero quota after the exact debit. The small block has rows (5,6) and weights (2,3). For each row, the six absolute differences in host-variable order, including those outside D, are

| x | a | b | c | u | v | w |
|---:|---:|---:|---:|---:|---:|---:|
| 5 | 10 | 3 | 1 | 11 | 2 | 2 |
| 6 | 9 | 4 | 2 | 10 | 3 | 1 |
| 9 | 6 | 7 | 5 | 7 | 6 | 2 |
| 10 | 5 | 8 | 6 | 6 | 7 | 3 |
| 11 | 4 | 9 | 7 | 5 | 8 | 4 |
| 12 | 3 | 10 | 8 | 4 | 9 | 5 |
| 13 | 2 | 11 | 9 | 3 | 10 | 6 |

Restricting columns to D gives the matrix in the issued input, including same-cell distinct colors at (5,2), (9,6), (9,7) and (10,6). With both small rows outbound, row 5 is forced to 10a and row 6 cannot repeat weight 10. Row 6 must use 9a, which exceeds the common a quota. Thus grade four vanishes over the integers in both envelopes. There are only two bands, so cut and total-band grades agree here. [Exact issued matrix](ISSUED_INPUT.txt) · [Cut theorem](PROOFS.md)

## The cut minors by forced receipts

Write xdH, or x→dH, for row x receiving difference d through host H. In grade zero all w receipts must occur at row 5 or row 13. If w occurs at 13→6w, the required a is unavailable in the diagonal blocks: its only internal occurrence is 9→6a. Thus row 5 uses 2w, row 6 uses 3v and row 9 uses 6a. Host v is debited, forcing 10→8b. Weight 7 then forces 11→7c, and the remaining rows 12,13 give 10b,9c respectively. This contributes one word with b², and no word with bu.

For grade two the outbound block has only three literal terms. The forced consequences below use the physical budgets of both targets together. In particular the common exponent envelope caps a,v,w,u at one and c,b at two. The degree of the two remaining target slots permits only b² or bu.

| Outbound term | Surviving inward term and internal factor, or forced reason for vanishing |
|---|---|
| 5→10a | If 6→2c, inbound weight 3 requires 10→3w or 13→3u. The first needs c at both 12 and 13, exceeding quota with row 6. The second leaves w nowhere. If 6→3v, inbound weight 2 must be 9→2w. Rows 13,12,11 are then forced to 9c,8c,7c. Thus this outbound term contributes zero. |
| 6→9a | If 5→3b, inbound 9→2w is forced and rows 13,12,11,10 are forced to 10v,8c,7c,6u. This is one bu term. If 5 uses weight 2, inbound 10→3w forces v at 5 and leaves 13 empty. Inbound 13→3u instead forces w at 5 (the last w position), b at 12 (weight 10), and v at 9 (remaining 6 or 7, with b and u spent). Row 10 has no legal receipt. The a inbound option is exhausted. |
| 6→10u | If 5→3b, inbound 9→2w leaves a nowhere, and inbound 13→2a leaves w nowhere. If 5 takes weight 2 and 10→3w, row 5 takes v and rows 13,12,11 require three c. The remaining option is 12→3a. Now w is forced at 5 and c at 13 (weight 9). On rows 9,10,11 and weights 6,7,8 the remaining colors are b,c,v once each. Row 9 takes 6v and forces 8b then 7c, or takes 7b and forces 6c then 8v. This is two bu terms. |

Thus within the two targets the constant term is b² and the grade-two term is 3bu times the common a c² v w. Equivalently their exact polynomials are 1 and 3t², and both are odd at t=1. This is a hand factorization by the three outward minor terms and literal quota debits. No scientific coefficient job, archive traversal or recount was run.

## Relative physical circuits

The B1 word on the increasing rows is

```text
weights        2  3  6  8  7 10  9
physical hosts w  v  a  b  c  b  c
```

The B2 retained representative of the two-word stratum has weights (2,10,7,6,8,3,9) and hosts (w,u,b,c,v,a,c). Comparing by **old weight to new weight at the same actual row** yields cycles (3,10) on residues at labels {6,12} and (6,7,8) at {9,10,11}. They are disjoint in rows and in actual differences. The first replaces (v,b) by (u,a), so Δ₁=e_p0+e_b1−e_p3−e_b2. The second replaces (a,b,c) by (b,c,v), so Δ₂=e_p3−e_b1. Labels 5 and 13 are unchanged. The sum e_p0−e_b2 is the quota relocation. Applying only the first circuit violates the target a/v host balances, and the second restores them. The relative cycles are distinct from each frame's canonical slot cycles.

The other retained B2 representative has weights (3,9,2,6,7,8,10) and hosts (b,a,w,u,c,c,v). Relative to B1 this follows the six-cycle (2,3,9,10,8,6), with the receipt at old weight 7 fixed. The second term from the last minor also proves a third word with weights (2,10,6,8,7,3,9) and hosts (w,u,v,b,c,a,c); the record does not supply this as a separate retained named representative. Its weight swap (3,10) is accompanied by an alternate-host loop at weight 6, changing a→v. Thus a one-unit relocation need not act as a single resource cycle in a specific endpoint pair, and the same relocation can arise by distinct mechanisms. No necessity of these two small circuits is inferred on other frames or originals. [Independent retained scope](CUSTODY_REVIEW.md) · [Structural generalization](SUPPLY.md)
