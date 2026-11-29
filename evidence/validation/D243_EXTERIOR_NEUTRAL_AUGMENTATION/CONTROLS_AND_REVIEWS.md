# D243 fixed-control verification and independent reviews

## Scope and frozen inputs

The complete four named originals and physical reversals were frozen independently of the label formulas in [ORIGINALS.json](ORIGINALS.json). The hand-derived operands in [AUXILIARIES.json](AUXILIARIES.json), the proof and the deterministic verifier were committed at 70a424d03b2ea842f9428ae8a73893d2c593133d before any final labels were constructed. The verification reads six positively audited D242 numerical operand records by their exact hashes. This reads retained data, with no D242 traversal or replay. The supplied control cores and caps undergo exactly one neutral increment each. Both actual flank growth amounts are zero.

| Control | Actual quota-five branches | Base core → augmented | Cut before → after | Base cap width → augmented | Terminals | Edges | Literal exterior exchange |
|---|---|---:|---|---|---:|---:|---|
| h10-left-five | b:1:0 at H3 | 11 → 31 | (5,3) → (15,13) | 5 → 12 | 55 | 77 | 3 ↔ 68 |
| h11-minimum-right | b:2:0 at L11 | 15 → 39 | (7,4) → (19,16) | 4 → 11 | 61 | 85 | 3 ↔ 75 |
| h12-two-fives | b:1:0 at H3 and b:2:0 at L12 | 17 → 45 | (8,4) → (22,18) | 5 → 12 | 69 | 95 | 3 ↔ 84 |
| h13-last-right-five | b:2:14 at L13 | 19 → 51 | (9,4) → (25,20) | 4 → 11 | 73 | 101 | 3 ↔ 89 |

Every other interior in the controls has quota three. The h11 control uses the minimum right side so no free pair can be assigned there. The h13 quota-five right branch is at the last original index. Its independent matching to L13 does not reorder the original incidence graph.

In the width-four starting caps the shifted old lower weight singleton is 8. New lower weights [0,6] join it, and the upper fresh range for both palettes is [15,21]. In the width-five starting caps the shifted old lower weights are {7,9}, and lower [0,6] and upper [17,23] fill the fresh palettes. In both cases the separate shifted old replacements occupy their exact vacancies. The actual new anchor rows of the core are the only old rows omitted in the terminal lift. All final complete palettes and numerical host equations were checked on the exact finite operands and then against named endpoint labels.

The single deterministic verification checked each original and reversal with the unchanged protected checker and independently checked all 16 original, fold and reversal spectra from their actual endpoint lists. Folds use only the independent endpoint calculation. There were eight protected calls and 1,432 endpoint-difference evaluations, with complete names, labels, role assignments, each endpoint spectrum and graph and graph-and-label identities archived. The one local worker used CPython 3.13.17 and -I -B -S. Its actual resolved project closure was lcl/__init__.py and lcl/verify.py, whose exact source hashes are in the output. The checker source hash was 230b852035a49eb2973a42730f31a5b94c733a92886dcc9158b50c3e94649909. The two relevant project cache paths were clear at the pre-check and -B prohibited writing new bytecode.

[Verifier](VERIFY_FIXED_CONTROLS.py) · [Exact observed output](VERIFIED_CONTROLS.json) · [Accounting and scope](CONTROL_ACCOUNTING.json).

## Independent mathematics and source inspection

**/root/d243_operands** independently verified the frozen numerical tables. For every size the reviewer checked that the listed low and high input sets and the separate weight sets form two complete permutations, each used host appears once, and the auxiliary right-exterior demand is zero. They evaluated all shifts and high sums, verified the exact L3 and L4 anchors and checked the cap's seven-row palette and zero L3 demand. They also independently derived a different \(g=7\) construction by shifting a subset of the \(g=6\) operand and filling its exact vacancies. They reviewed the fixed original profiles and the relevant base widths, cuts, actual quotas and side extremes.

**/root/d243_menu** independently derived symbolic auxiliaries at all three missing sizes and reviewed the actual manuscript and verifier. They checked the \(n=4\) empty regular lower-weight interval, old replacement counts, translated core cut signs and actual return anchors including when a special single coincides with L3 or L4. They separately derived the exact cap-only/shared-pair criterion, normalization of overlaps, lawful same-side reconstruction and the sufficient unbounded two-component reduction by removing four homogeneous core-alphabet pairs. The manuscript comparison distinguishes D236's earlier independently chosen **all-host** component shifts with standard marking from D243's neutral shifts. They inspected all six retained operand hashes and the checker source. They found no material mathematical or provenance discrepancy. Their review executed no search or checker.

Both reviews passed. D243 leaves general kernels outside the new adjacent-odd and two-component domains unresolved. The checks here are fixed construction verification, and no hybrid discovery attempt, release, recovery or new binary registry was needed.

## Separate audit of the actual fixed outputs

After verification, /root/d243_operands ran a standalone read-only archive audit with the project-local CPython and -I -B -S, using only the standard library. The reviewer matched all 48,395 raw/archive bytes, the frozen originals and operands, source and retained certificate hashes, recorded cuts, tagged sizes, quotas and actual named role incidences at each control. They recomputed all 16 graph and graph-and-label identities, both vertex and edge spectra, and each exterior exchange from the frozen original and labeled endpoints. All 1,432 endpoint checks passed. Eight protected-pass fields are present on the original and reversal records and the fold records carry no protected result. The audit made zero checker calls and used no project imports, search or file writes.

The main verification charged 13,774 fixture events with a 2,048-event bound for outer probes and archive work. Its recorded CPU portions were 0.015625 s in the verifier through checks and 0.15625 s in the outer process through verified copy. The corresponding foreground sample was 0.4982224 s. A conservative 0.9964448 s CPU allowance and separate final accounting-publication reserves were recorded. The independent audit charged 8,792 events, measured 0.015625 s script CPU and 0.0079751 s script wall, and had 0.4625365 s elapsed at its caller. These are separate boundaries. Both exact verification and independent audit fit the announced fixed-control allowances, with no native launch qualification claimed or used for scientific release.
