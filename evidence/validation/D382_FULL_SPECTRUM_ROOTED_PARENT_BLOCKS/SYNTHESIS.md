# D382 synthesis of two retained comparator witnesses

Read the designated compact records C399 and F6081 and their frozen original identities. Their exact archived stream references, offsets, retained maps and frame ancestry are bound in [RETAINED_BINDINGS.json](RETAINED_BINDINGS.json). No archived stream was traversed. The D381 C2/P and comparator results remain PROVISIONAL. The block calculations below follow from these two literal maps and the stated original incidences.

## F6081

In the retained actual original F, root at p4=0 and orient the spine p4–p3–p2–p1–p0. The actual branches are b1,b2 at p1 and b3,b4 at p3. The core map in physical order p0,…,p4,b1,…,b4 is (14,15,3,16,0,12,13,1,2). The table constructs one homogeneous AP at each actual parent. A singleton may use stride 1.

| Actual parent | Core-child labels | Named pendant labels in index order | All child labels | Required differences |
|---|---|---|---|---|
| p4 | 16 | 11 | 11,16 | 11,16 |
| p3 | 3,1,2 | ∅ | 1,2,3 | 13,14,15 |
| p2 | 15 | 7 | 7,15 | 4,12 |
| p1 | 14,12,13 | ∅ | 12,13,14 | 1,2,3 |
| p0 | ∅ | 4 | 4 | 10 |
| b1 | ∅ | 6 | 6 | 6 |
| b2 | ∅ | 5,8 | 5,8 | 5,8 |
| b3 | ∅ | 10 | 10 | 9 |
| b4 | ∅ | 9 | 9 | 7 |

The parent coordinate puts all children at that parent strictly on one side. Nonunit strides are 5 at p4, 8 at p2 and 3 at b2. The child-label and difference columns each independently partition [1,16]. Thus core and pendant edges are certified together, including p3's three distinct core children with its actual zero pendant quota.

## C399

In the retained actual original C root at p0=0 and orient p0–p1–p2, with b1,b2,b3 at p1. The physical core map in order p0,p1,p2,b1,b2,b3 is (0,12,11,2,1,10).

| Actual parent | Core-child labels in block | Named pendant labels in index order | All child labels | Required differences |
|---|---|---|---|---|
| p0 | 12 | 9 | 9,12 | 9,12 |
| p1 | 1,2 | ∅ | 1,2 | 10,11 |
| p1 | 10,11 | ∅ | 10,11 | 1,2 |
| p2 | ∅ | 3,4 | 3,4 | 7,8 |
| b1 | ∅ | 8 | 8 | 6 |
| b2 | ∅ | 5,6 | 5,6 | 4,5 |
| b3 | ∅ | 7 | 7 | 3 |

Both palettes partition [1,12]. p1 has the four actual core children p2,b1,b2,b3, no direct pendants, and two same-side consecutive blocks. Its full set {1,2,10,11} has successive gaps 1,8,1, so it is no single AP for this literal word. The root p0 uses stride 3. The statement is about the given map and root. It excludes neither different core roots nor different allocations.

## What the witnesses separate

The retained comparator mechanisms give physical arrays even though the supplied rank-pairing menus exhausted negatively on those frames. The whole-tree blocks absorb the actual core-edge weights that the arithmetic-track problem first removed. A row that is scattered in pairing rank may belong to a short physical parent block after adding back its parent's core-child edges. F6081 uses heterogeneous strides and C399 splits one zero-direct branching parent. These are concrete reasons to permit multiple blocks and choose their physical parents first. Neither witness supplies orders, lengths and signs for arbitrary inputs or certifies a minimal number of blocks. [Primary block and conversion theorems](PROOFS.md) · [Selection](SELECTOR.md)
