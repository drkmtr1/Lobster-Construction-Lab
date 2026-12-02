# D311 disjoint symbolic controls

## A fixed global negative

Use the actual frozen Fpath10, the P10 original with its first two core vertices x1,x2 split from the vertex at position 1 of the quotient P9. In quotient path order the labels are (6,2,7,1,8,0,3,5,4). These are the reversed-prefix construction of the proof at h=3. At both endpoint gaps an extreme has only fixed non-extreme neighbors. At p=4,5 the unchanged edges of old label pairs 0–3 and 3–5 repeat new difference 3. At the other gaps L is the fixed first core vertex next to x2 and H is the last fixed host. The four free labels must occupy the first original pendant, x1,x2, and last original pendant. Enumerate the last pendant t and x2=b. From remaining labels x,y, the three weights |t−H|, |b−L| and |x−y| must be distinct elements of D. This leaves the displayed possibilities; the last missing weight must come from b to one of x,y.

| p | L,H | Free labels | D | Remaining t,b; {x,y} | Missing weight |
|---|---|---|---|---|---|
| 1 | 8,6 | 1,3,5,7 | 1,3,5,8 | none | |
| 2,3 | 8,6 | 2,3,5,7 | 1,3,5,6 | 7,3; {2,5} | 6 |
| 6,7 | 8,5 | 2,4,6,7 | 1,4,5,6 | 6,4; {2,7} | 6 |
| 8 | 7,5 | 2,4,6,8 | 1,4,5,7 | 6,2; {4,8} | 7 |

The three remaining sets of possible |b−x| or |b−y| are {1,2}, {2,3} and {2,6}, all excluding the corresponding required weight. This finite symbolic failure concerns only this supplied quotient at this actual edge. The actual original path is ordinarily graceful by alternating extremes. It does not resolve the arbitrary-core selection question.

## Fixed global rescue and resource controls

For the disjoint Fpath P6, D310's symbolic control excludes every local split at its central edge for quotient path labels (0,4,1,3,2). At the right endpoint gap 5 the full global release supplies the actual original path labels (1,4,0,5,3,2), with differences 3,4,5,2,1. The first original pendant changes from 0 to 1 and the other stays at 2. This supplies one explicit bounded-defect rescue without repeating the D310 search. The Fshort and Fzero controls cover inclusion, empty outside resources and zero host quota.

For a Hall obstruction take hosts 6 and 12, residual labels {5,7,8}, differences {1,2,4}, quotas (2,1). Labels 5 and 7 both reach only weight 1 even though every resource occurs in an eligible row. For quota-only obstruction take hosts 1 and 5 with labels {2,4}, differences {1,3}, quotas (1,1). Quota-free perfect matchings exist, while either one-per-host assignment repeats a weight. The executed cycle fixtures include distinct colors on parallel edges and the disjoint actual signed weight receipts specified in the fixed source. [Main proof](PROOFS.md) · [D310 P6 control](../D310_CORE_EDGE_SPLIT/FIXED_MATH.md).

For Fpath the lower bound of one changed outside assignment is exact: zero changes would be one of the already excluded D310 local splits. The fixed endpoint and all-gap minima are therefore both one.

The infinite endpoint obstruction also has an explicit globally liftable instance. Use the same P9 quotient labels (6,2,7,1,8,0,3,5,4) and split its vertex at position 7 instead. Both fixed extremes still have only unchanged core neighbors. Both endpoint gaps fail. At p=3, labels (7,2,8,1,9,0,4,5,3,6) on the actual P10 in path order give weights (5,6,7,8,9,4,1,2,3). The unchanged quotient positions 1 through 6 have the prescribed transported labels. This independently proves interior-gap necessity for this exact globally liftable input.
