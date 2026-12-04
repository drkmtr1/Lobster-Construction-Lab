# D344 provisional geometry comparison

The one admitted tranche finished all six actual originals. Each completed trace and every numerical disposition is PROVISIONAL. Ordinal counts below refer to actual named core injections and host maps modulo permutations strictly among sibling leaves at their true hosts. All core names, physical reversals and actual host quotas were retained. [Admission](ADMISSION.md) · [Frozen originals](ORIGINALS.json).

| Original | Core injections | Repeated core weights | Nested distinct core placements | Quota maps | U only | N outside B | B outside Z | Z |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A | 120 | 12 | 80 | 324 | 0 | 2 | 0 | 4 |
| B | 840 | 216 | 420 | 3,744 | 0 | 48 | 12 | 0 |
| C | 5,040 | 840 | 2,520 | 756,000 | 0 | 268 | 64 | 0 |
| D | 1,680 | 564 | 280 | 13,392 | 30 | 14 | 22 | 6 |
| E | 15,120 | 7,956 | 1,008 | 85,968 | 88 | 28 | 8 | 0 |
| F | 15,120 | 9,096 | 504 | 72,288 | 124 | 16 | 24 | 4 |
| **Total** | **37,920** | **18,684** | **4,812** | **931,716** | **242** | **376** | **130** | **14** |

There were 762 successful host maps in U, of which 520 were in N, 144 in B and 14 in Z. The 930,954 other host maps failed the literal inventory check. Four, zero, zero, six, zero and four core placements satisfied the Z forest consumer in A–F respectively. On every nested frame the literal quota allocation and the independently run Z consumer agreed on existence. B and C are independently excluded from Z by the star-core obstruction. E's all-placement Z nonfinding retains its bounded Discovery scope. Every registered original had a B completion, and there was no observed all-placement separation between B, N and U. [Proofs](PROOFS.md) · [Archive index](RAW_INDEX.json).

## Retained separating examples

Each row records the first certificate for an observed class in that original, using zero-based `(core injection, host map)` ordinals. Within a class the criteria stayed fixed across the traversal.

| Original | U only | N outside B | B outside Z | Z |
|---|---|---|---|---|
| A | — | (13,2) | — | (8,2) |
| B | — | (31,5) | (15,5) | — |
| C | — | (83,176) | (397,56) | — |
| D | (185,8) | (157,6) | (184,0) | (163,6) |
| E | (179,4) | (747,6) | (2936,2) | — |
| F | (1472,9) | (1276,11) | (1475,2) | (1270,11) |

Original B supplies both a fixed B frame outside Z and an N frame that uses a cross-band cycle. With actual core `(u,a,b,c)=(0,1,5,6)`, terminal labels 2, 3 and 4 go to c, b and a respectively. Their differences 4, 2 and 3 permute the one internal band `[2,4]`. At `(u,a,b,c)=(0,2,4,6)`, resource labels 1, 3 and 5 go to c, b and a, with differences 5, 1 and 3. The three singleton source bands route to target bands 2, 0 and 1 in zero-based band order. D, E and F also have successful nonnested core placements, alongside different placements that succeed within B. No observed frame separation excludes a different geometry for its original. [Archive index](RAW_INDEX.json).

At each of the six first retained N-outside-B frames, independent readback of the complete recorded core row found exactly one successful map. Thus on each of these particular placements cross-band use was necessary within the completed provisional record. The respective core ordinals are 13, 31, 83, 157, 747 and 1276. [Independent readback](INDEPENDENT_REVIEW.md).

The six `science-*/result.json` members retain the 17 certificates, the coordinates and free-label/host sequences, complete actual weights, literal named reversals, cross-band routes where defined and maximal same-host runs. The largest run in the retained first representatives has length two. The symbolic fixed-geometry family proves arbitrarily many required runs in B, so the retained examples give no uniform run bound. Each `science-*/primary.bin` member contains a little-endian `<IHB` core record with ordinal, map count and flags, followed by one predicate byte for each attempted map. Core flags specify repeated weights, nesting and forest feasibility in the frozen source. Map flags are `0` for failure, `1` for U only, `3` for N outside B, `7` for B outside Z and `15` for Z. The exact ordinal and frozen original reconstruct each attempted map or repeated-weight rejection. [Trace source](gap344.py) · [Archive index](RAW_INDEX.json).

## Literal comparator

The separate frozen comparator tested 5,040 full named permutations on B and 362,880 on F. It evaluated literal edge spectra independently of the primary allocation and forest code. B gave 60 named positive labelings and 60 distinct successful host maps. F gave 336 named positive labelings and 168 successful host maps, with the sole sibling factorial of two. Every successful map flag and its multiplicity matched the primary trace. B's 60 named positives split into 48 N outside B and 12 B outside Z. F's 336 split into 248 U only, 32 N outside B, 48 B outside Z and eight Z. The comparator also checked all 17 retained original and reversal pairs. [Comparator source](audit344.py) · [Archive index](RAW_INDEX.json).

The evidence distinguishes requiring zero offsets, confining labels to their own bands and requiring nested core ranks at a fixed frame. It leaves open whether an independently selectable B or N geometry exists throughout the ordinary residual. The ordinary supplier union is unchanged. [Single decision record](DECISION.md).
