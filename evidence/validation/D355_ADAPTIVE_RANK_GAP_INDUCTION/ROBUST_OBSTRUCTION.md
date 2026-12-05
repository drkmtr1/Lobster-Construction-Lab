# D355 every-log obstruction to arbitrary independent source selection

Use the actual path P8 with names v_0 through v_7 in path order. It has two endpoint deletion logs, two terminal-chain deletion logs and one two-leaf deletion log. All five retained sources are nonempty graceful paths. Here are literal bad sources for each, with reflected named assignments for opposite endpoints. The retained vectors in this proof are prescribed symbolic certificates. They are outside the registered Discovery roster.

## Single endpoint

In P7 path order use (1,5,0,6,3,2,4) with the attachment at the last vertex. Its differences are (4,5,6,3,1,2). The internal cuts 1,2,4,5 give respectively (missing weight, actual new weight)=(5,4),(4,3),(2,1),(3,1). Cuts 3 and 6 give repeated retained weights. Both end cuts miss weight 7 at the actual restored incidence. Reversing the named path supplies the other endpoint log.

## Terminal two-edge chain

In P6 path order use (4,0,5,2,1,3), restoring at the last vertex of rank 3. Its differences are (4,5,3,1,2). Interior cuts 1 through 5 respectively cross the old weight sets {4,5}, {1,2,4,5}, {2,3,4,5}, {3,4,5}, {3,5}. Adding the indicator rows to (1,2,3,4,5) gives the complete injective interior screen. The last column is the exact hole distance, which must be an absent weight for the actual new inner edge.

| Cuts | Missing weights | Hole distance |
|---|---|---:|
| 1,1 | 4,5 | 1 |
| 1,3 | 2,4 | 3 |
| 1,4 | 3,5 | 4 |
| 1,5 | 3,6 | 5 |
| 2,4 | 1,5 | 3 |
| 2,5 | 1,6 | 4 |
| 3,3 | 2,3 | 1 |
| 3,4 | 2,4 | 2 |
| 4,4 | 3,4 | 1 |
| 5,5 | 3,6 | 1 |

At (3,4) the lifted host is 4 between holes 3 and 5. Its new incidence has weight 1 in both orders, missing the required 4. With one end cut and one interior, retained injectivity restricts the interior to 1,3,4. With lower end 0 none of their hole distances equals a missing weight. With upper end 6 only (4,6) passes the hole distance, but the required boundary weight is 7 and the two actual distances to the host are 1 and 4. Cuts (0,6) give hole distance 7 but require boundary 6, whereas the distances are 4 and 3. Both repeated end cuts give hole distance 1 against missing 6,7. This excludes all hole orders for that named log, and named reflection covers the other.

## Both endpoints

In P6 path order use (3,5,0,4,1,2), restoring at hosts of ranks 3,2. Its differences are (2,5,4,3,1). Interior cuts 1 through 5 respectively cross {4,5}, {1,3,4,5}, {3,4,5}, {2,3,4,5}, {2,5}. The complete injective interior screen below compares the largest possible restored incidence across either order with the largest missing weight.

| Cuts | Missing weights | Largest possible restored weight |
|---|---|---:|
| 1,1 | 4,5 | 4 |
| 1,3 | 3,5 | 4 |
| 1,4 | 2,4 | 3 |
| 2,2 | 1,4 | 3 |
| 2,4 | 1,4 | 2 |
| 2,5 | 1,6 | 4 |
| 3,3 | 3,4 | 2 |
| 3,4 | 2,4 | 3 |
| 3,5 | 2,6 | 4 |
| 4,4 | 2,3 | 3 |

At (4,4) the two possible new weight multisets are {2,2} and {1,3}. Any end cut leaves 7 missing among retained weights. Neither retained interior host can attain an extreme, so no new pendant edge can supply 7. This covers the remaining deletion log.

## Scope and positive adaptive selection

The target P8 has independent alternating-extreme labeling (0,7,1,6,2,5,3,4). Deleting the initial endpoint gives compressed ranks (6,0,5,1,4,2,3). Deleting the last two consecutive names gives (0,5,1,4,2,3). Deleting both endpoints gives (5,0,4,1,3,2). Each is graceful on the actual retained path. The reflected full target order supplies the opposite-end versions. Thus every log on this same named original has both E_D and B_D true, by literal proofs. Choosing one adverse source independently at each log defeats every log. Adaptive compatibility holds at all its logs. This refutes the universal robust policy and leaves the universal adaptive question and the ordinary complement open. The registered comparison addresses how those quantifiers separate and whether usable adaptive logs and robust logs appear elsewhere. [General proof](PROOFS.md)
