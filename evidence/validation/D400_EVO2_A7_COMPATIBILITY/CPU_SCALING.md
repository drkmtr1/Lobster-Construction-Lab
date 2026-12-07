# EVO-2 V5 native CPU and coordinated fixture selection

The installed Windows Job and V5 coordinator exercised deterministic, disjoint 65,536-proposal scoring fixtures at each fixed order and all five worker counts. Each tested count produced the same exact ordered work and score digest at its order. Every fixture used exclusive disposable outputs and retained actual per-worker rows, Job CPU and commitment, and charge-to-record verification. The 8 and 16 settings were repeated once. Medians are end-to-end native milliseconds, including coordinator and launch overhead. [Hardware](HARDWARE.json) · [Receipts and raw identities](CPU_SCALING.json)

| Fixed order | 1 worker | 4 workers | 8 workers | 16 workers | 32 workers |
|---:|---:|---:|---:|---:|---:|
| 12 | 1636 | 789 | 635 | 659 | 813 |
| 48 | 2143 | 867 | 748 | 762 | 980 |
| 96 | 3157 | 1097 | 913 | 882.5 | 1013 |
| 128 | 3685 | 1280 | 1107.5 | 1031.5 | 1096 |

Eight workers won the lower-order median. Sixteen improved the higher-order CPU-only medians while consuming more Job CPU and commitment. The 32-worker points exercise the installed limit rather than demonstrate a throughput gain. The repeated mixed run differed by 2 ms between eight and sixteen workers, with lower CPU, Job memory and GPU request latency for eight. **Eight CPU workers with one bounded Radeon queue is the chosen mixed starting configuration** for the affected D400 workflow, with stage-specific exact CPU execution where device scoring is unsuitable. The choice comes from the paired measurements, not a permanent cap. [Independent combined review](GPU_COMBINED_REVIEW.md) · [Device scope](GPU_QUALIFICATION.md)

The native four-worker pause left 3,072 actual committed units. It continued to 16,384 under the same account with the durable prefix intact. An actual hard stop retained 1,792 committed units and drained its Job. The stale code-identity test failed before making a disposable workspace. All checks used fixed unrelated inputs. The data paths were resolved from initially relative launch paths and the bundle ran with its nested installed cwd. [Continuity and accounting evidence](CPU_SCALING.json)
