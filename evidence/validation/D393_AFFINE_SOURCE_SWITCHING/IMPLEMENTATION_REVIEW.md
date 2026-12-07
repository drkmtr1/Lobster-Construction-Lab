# D393 independent implementation readiness

**PASS** on the exact final standalone source and runtime freeze. The separate reviewer verified 22 source and 131 runtime members totaling 10,124,970 bytes, checker Git `d008f35f0843e1a5c770db3e7f42ed7d987360d7`, unchanged roster, one worker, no fresh output reuse, and invariant/guard continuity. The reviewer explicitly held an earlier freeze for an uncovered P2 gate path and ambiguous partial state scope. The revised fixed injected P1 completion exercises the actual positive P2 release path. The actual P2 cap preserves first-stage and second-stage coordinates separately. The initial malformed fixture failure was retained and reproduced at its expected frame-order check. All 24 fixed controls and the actual native watchdog stop and drain now pass. No candidate generation or control execution by the reviewer. [Recovery and held versions](RECOVERY.md) · [Source freeze](SOURCE_FREEZE.json)

| Binding | SHA-256 |
|---|---|
| SOURCE_FREEZE.json | `5d093e05062c46a9dfe7d5d26b5d8483a6f2430077bc799fd900884735bbcff4` |
| affine393.py | `c3e7aa3a5f9f89c1373933f806ae5c61a1298b42c16f98bf33e58429e91c7c44` |
| worker393.py | `39d5843a7f5f360322b50cbc736bd45122064fa87f44828889e7c8137a39c787` |
| CONTROL_RECEIPT.json | `2e37ac3f0f3f513b4269d3005da57476edf7fd290c28241ff586bef62a2d5382` |
| STOP_RECEIPT.json | `bba81b26547a64c54c4124217634a79d8b01b953dffdf04ba12ee77bcc7e7ed3` |

Final independent PowerShell rehash interval measured 0.194773 wall seconds, 0.171875 CPU seconds and 44,740,608 bytes peak paged memory. This is readiness for the declared provisional comparison. Exhaustion certification and promotion remain outside scope.
