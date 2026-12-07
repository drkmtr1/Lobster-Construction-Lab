# D409 scientific allocation and separately metered support

## Scientific I — closed after normal drain

| Counter | Per-allocation ceiling | Actual I |
|---|---:|---:|
| Named originals / matching roles / active totals | 10 / 20 / 40 | 10 / 20 / 39, plus one NOT APPLICABLE |
| Entered rank-slot frames | 80,000,000 | 14,361 |
| States | 800,000,000 | 5,842,069 |
| Conservative primitive transitions | 16,000,000,000 | 7,016,022,313 |
| Conservative difference evaluations | 16,000,000,000 | 493,273,985 |
| Full named original checks | 10,240 | 49 |
| Combined CPU seconds / active wall seconds | 60,000 / 7,200 | 850.203125 / 61.597796 |
| Maximum per-role CPU seconds / wall seconds | 2,500 / 3,600 | 57.6875 / 61.543509 |
| Simultaneous native commitment | 34 GiB | 401,195,008 B controller-inclusive conservative peak |
| Maximum child Job commitment | 1 GiB | 14,086,144 B |
| Scientific native reads / sealed output | 8 GiB / 2 GiB | 35,897,862 B / 8,240,893 B |
| Maximum per-role native reads / evidence before seal | 256 MiB / 32 MiB | 920,458 B / 2,167,639 B |
| Combined native writes before final seal | Guarded inside 2 GiB evidence ceiling | 8,226,104 B |
| Mathematical workers / accelerator work | 32 / 0 | 32 peak / 0 |
| Simultaneous native processes including supervisor | 34 | 32 peak within Job plus one supervisor |

G entered 12,281 frames, completed 11,965 and stopped after a positive in 20 frames, leaving 296 live frontiers and 1,649,954,519 unvisited. D entered 2,080, completed 1,778 and stopped after a positive in 27 frames, leaving 275 live frontiers and 1,649,964,719 unvisited. The optional charged-but-unentered frame counter is zero. All 39 jobs exited zero. Fifteen valid transition-cap jobs are INCOMPLETE, and three of those retain a checked positive. Twenty-three closed at their two-positive information exit. The remaining single executed job completed a restricted nonfinding. No native cap invalidated a role. [Native accounting](NATIVE_I.json) · [Exact outcomes](RESULTS.json)

The authorized four explicit new profiles generated four named originals. The six other originals were read from the D408 freeze. There were zero unrestricted whole-target search jobs, historical science reruns, CPS database or V5 inputs, and accelerator dispatches. R1–R3 closed unused. Four times I was the complete permitted consumptive allocation with unchanged simultaneous limits. [Release](RELEASE_I.json) · [Recovery](RECOVERY.md)

## Separate support

- Topology and matching freeze used no observed CPU tick, 0.007576 wall s, 131,187 read B, 102,311 write B and 14,331,904 B observed peak. The separately measured independent topology and runtime reviews verified original-bound identity. [Freeze review](ROSTER_REVIEW.md) · [Freeze receipt locator](CUSTODY_I.json)
- Exact controls, changed nested memory and per-job I/O qualification, failure preservation, review and corrected saturation tests were support. Both the failed initial console-helper control and the separate verified correction remain recorded. [Controls](CONTROLS.json) · [Readiness](READINESS.md) · [Recovery](RECOVERY.md)
- Compact publication shaping used 0.171875 CPU s, 0.674965 wall s, 22,195,924 read B, 1,497,831 write B and 22,544,384 B peak. Independent audit, proof and both generated views were separately metered. [Shaping](CUSTODY_SUPPORT.json) · [Audit](AUDIT.md) · [Mathematical review](MATH_REVIEW.md) · [Terminal navigation](TERMINAL_NAVIGATION.json)
