# Exact disjoint controls used in D310 admission

For the P6 original x0–x1–u–v–x2–x3, use x0=leaf:x1:1 and x3=leaf:x2:1. The central quotient path x0,x1,merge:2,x2,x3 has labels (0,4,1,3,2) and actual differences (4,3,2,1). Both split quotas are zero, so at gap p the colors must put {p,σ_p(1)} on u,v. This gives the following complete by-hand obstruction for that single actual edge and supplied quotient.

| p | Obstruction |
|---:|---|
| 0 | Weight 5 forces u=0 beside x1=5 and therefore v=2. Both uv and v–x2 have weight 2. |
| 1 or 2 | The new uv weight 1 repeats the unaffected x2–x3 weight 1. |
| 3 | The new uv weight 2 repeats the unaffected x2–x3 weight 2. |
| 4 | Hosts are 1 and 4, x1=5, x2=3 and x3=2. With u=4 the left restored edge repeats weight 1; with v=4 the right restored edge repeats it. |
| 5 | Weight 5 would need an actual edge from x0=0 to new label 5. The only neighbor of x0 is the fixed x1=4. |

The ordinary P6 original remains graceful by alternating extremes in path order. The test establishes the local failure and no obstruction to other quotient inputs.

At the fixed gap zero on the disjoint P4 original, the quotient w and the two original pendant names have labels 0,1,2, respectively. In the restricted test the two host labels must be 0 and 1. With the remaining labels 2,3, allocating 2 at 0 and 3 at 1 repeats weight 2. The other allocation creates pendant weight 1, duplicating the core edge. Under full release, hosts 0 and 2 with leaf labels 3 and 1 give exactly 3,2,1. This is a fixed-gap contrast. For the separate adjacent-collision control the untouched quotient edges with labels 1–2 and 2–4 have weights 1 and 2. Gap 2 adds one to the first and zero to the second, so both become 2. For the exact R226 parity adverse with hosts 1 and 5, unused labels 2,4 and differences 1,3, the only one-label-per-host allocations use (1,1) or (3,3). Assigning both labels to one host would work in the quota-free problem. [Sealed executed fixtures](qualification-001/fixed-001/RESULT.json).
