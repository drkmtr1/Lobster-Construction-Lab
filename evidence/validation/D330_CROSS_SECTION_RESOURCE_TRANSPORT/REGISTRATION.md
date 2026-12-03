# D330 fixed roster, both sweeps and symbolic dispositions

The graph-only roster is the four exact ordered section lists issued for Y1, Y2, Y3 and Y4, on physical spine names \(p0,p1,\ldots\). A positive quota supplies one actual center and its named terminals. Zero is a real direct leaf and an empty section gives no new name. The roster file records each original, both fixed collapsed sources and banks, the exact named collapse log and the physical vertex reversal map. Source direction orders the traversal only. The displayed spine vectors below always use original physical order. No target-label traversal took place. [Frozen originals and two sources](ORIGINALS.json) · [Collapse construction](PROOFS.md#1-a-universal-named-collapse-and-independent-sweep).

| Original | Direction | Frozen spine coordinates | B0 | B1 | B2 |
|---|---|---|---|---|---|
| Y1 | Forward | (0,5,1,4) | No | No | No |
| Y1 | Reverse | (4,1,5,0) | No | No | No |
| Y2 | Forward | (0,5,1,2) | No | No | No |
| Y2 | Reverse | (6,3,7,0) | No | No | No |
| Y3 | Forward | (0,9,4,7) | No | No | No |
| Y3 | Reverse | (5,2,9,0) | No | No | No |
| Y4 | Forward | (0,8,1,4,2) | No | No | No |
| Y4 | Reverse | (2,7,1,11,0) | No | No | No |

All 24 predicates are fixed-spine symbolic exclusions, because each B2 exclusion implies the associated B1 and B0 exclusions. A different spine or labeling geometry is outside this claim. In fact Y1 is an actual path, extending the chosen spine through both arms. Y2 is a caterpillar whose actual nonleaf path is center at \(p0\), \(p0,p1,p2\), center at \(p2\). Their actual path/nonleaf path sweep supplies ordinary labels independently. This is a concrete example where changing the chosen witness spine removes a fixed-spine failure. [Independent sweep](../../../research/D281_SIBLING_KERNEL_INFLATION.md#4-constructive-full-support-for-caterpillars).

## Y1 and Y2

Y1 in either direction and Y2 forward meet the extreme obstruction in [the proof](PROOFS.md#5-shifted-nonadjacent-transport-and-the-global-interface). Each starts at a single unit arm, then an empty section. Weight 7 forces actual center 7 at spine host 0 and weight 6 has no available incidence: its endpoint possibilities are \(\{0,6\}\) and \(\{1,7\}\), with coordinate 1 fixed at the third spine host.

For Y2 reverse the remaining labels are \(\{1,2,4,5\}\) and remaining weights \(\{1,2,5,6\}\). Terminal edges have span at most 4. The two actual centers are at hosts 6 and 7. Weight 6 requires center 1 at host 7, and weight 5 could use that same used root incidence or center 1 at host 6. The only other weight-5 pair uses a fixed spine label: label 0 at the opposite endpoint has no off-spine incidence. Thus no collision-free placement exists.

## Y3

In the forward direction the remaining labels are \(\{1,2,3,5,6,8,10,11\}\), required weights \(\{1,2,4,6,7,8,10,11\}\), and the only off-spine edges at hosts 0,9,4,7 are to a unit center, quota-two center, direct leaf and unit center, respectively. Weight 11 forces center 11 at host 0. Then weight 10 forces its terminal 1, since \(\{0,10\}\) no longer fits. Among remaining resources, weight 8 can only use the pair \(\{2,10\}\) as a terminal edge. That center cannot attach to host 7: center 2 gives weight 5 already on the spine, and center 10 gives weight 3 already on the spine. Thus it attaches to host 9.
- If its center is 10, then its terminal is 2, and its root edge has weight 1. Weight 7 now requires its other terminal 3. The labels \(\{5,6,8\}\) at remaining hosts 4 and 7 and their off-spine incidences cannot supply weight 6.
- If its center is 2, its root edge has weight 7 and its terminal is 10. Weight 6 forces its other terminal 8. Labels \(\{3,5,6\}\) and weights \(\{1,2,4\}\) remain. Only the host-7 center 3 can give weight 4. Terminal 5 and direct label 6 would duplicate weight 2, whereas terminal 6 would have unavailable weight 3.

In reverse the spine is \((5,2,9,0)\), with the same off-spine set and remaining weights \(\{1,2,4,5,6,8,10,11\}\). The same two largest weights force center 11 and terminal 1 at host 0, immediately conflicting with the singleton B1 direct bank \(\{1\}\) at host 9. In B2, among \(\{3,4,6,7,8,10\}\) the span is 7, and weight 8 requires the quota-two center 10 at host 2. It can only use terminals from \(\{4,6,8\}\), with weights \(\{6,4,2\}\). The next required weight 5 can only come from direct label 4 at host 9 or an actual terminal edge \(\{3,8\}\) in the remaining unit arm at host 5.
- Direct label 4 forces terminals 6 and 8 at center 10, already using weights 4 and 2. The remaining unit arm uses 3 and 7 and repeats both.
- For edge \(\{3,8\}\) the unit center must be 3, since center 8 gives weight 3 at host 5, already in the spine. That center uses weight 2. The two terminals of center 10 then have to be 4 and 6, and remaining direct label 7 at host 9 duplicates weight 2.

## Y4

Forward off-spine labels are \(\{3,5,6,7,9,10,11,12\}\), with remaining weights \(\{1,4,5,6,9,10,11,12\}\). The terminal span is 9. Weight 12 forces the first host 0 to have center 12. Weight 11 then requires its other center 11, since label 1 is already the spine host \(p2\) and the fixed spine incidences do not meet off-spine label 12. Weight 10 would use hosts 0,1,2 with partners 10,11,12, respectively. The two center slots at 0 are full, and the required partners at 1 and 2 are already centers at host 0. A terminal edge cannot supply weight 10.

Reverse off-spine labels are \(\{3,4,5,6,8,9,10,12\}\), with remaining weights \(\{1,2,3,4,7,8,9,12\}\). Weight 12 forces the real direct leaf at host 0 to use 12, leaving terminal span at most 7. Weight 9 forces the quota-two center 10 at host 1. Weight 8 can then only use a unit center 10 at host 2, since the center slot at host 1 is occupied and terminal span stays below 8. This is impossible.

## Prospective traversal, exact bounds and actual gate

The issued traversal would assign actual off-spine names in deterministic order with centers/directs before their dependent terminals, retaining both frozen source directions. Its sound early reject is a previously used label or weight. There is no sibling/branch quotient. B0 and B1 membership would be assessed on full B2 placements, with no tolerance or unconstrained original solver.

The literal off-spine name counts are \(4,4,8,8\). At depth \(j\) a direction has at most \(n!/(n-j)!\) attempted assignments, including the one initial direction at depth zero. The one-direction totals are 65 and 109,601. This gives 161,376 full frames and 438,664 states per counter across all four cases and both directions. Each order-eight off-spine case would submit at most 80,640 frames and 219,202 states including both directions. Recorded counts are planning bounds only.

The proof resolves all scope questions of the registered discriminator. **The conditional scientific traversal is UNVISITED / NOT RELEASED.** No D.1 computational admission, fixture lifecycle, candidate enumeration, native runner or Discovery attempt took place. The actual literal cross-checks only attest independent source and constructed witness certificates. No numerical claim of exhaustion or Certification. [Proof controls](CONTROLS.md) · [Review](INDEPENDENT_REVIEW.md) · [Accounting and retained limits](ACCOUNTING.md).
