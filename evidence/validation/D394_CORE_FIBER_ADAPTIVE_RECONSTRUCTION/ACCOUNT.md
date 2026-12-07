# D394 actual scientific account

Six serial initial jobs sealed COMPLETE. They account for all complete P1 jobs and the two gated P2 positive stops, with both distinct blocks unvisited. No scientific invalidation or rerun. All three separately allocated replacement jobs were closed unused. No historical archive traversal, full source/target label search, accelerator use or numerical promotion. All numerical results remain PROVISIONAL. [Issued limits](ISSUED_INPUT.txt) · [Exact release](RELEASE.json) · [Recovery](RECOVERY.md)

| Metric | Six-job aggregate |
|---|---:|
| Charged entries | 3,471 |
| Charged events | 19,539 |
| Charged primitive operations | 34,031,496 |
| Actual worker CPU seconds | 1.328125 |
| Actual worker active wall seconds | 1.2703319 |
| Booked worker CPU seconds | 7.328125 |
| Booked worker active wall seconds | 7.2703319 |
| Peak actual worker commit bytes | 17,293,312 |
| Actual worker read/write bytes | 73,183,705 / 224,382 |
| Booked worker read/write bytes | 79,694,714 / 6,515,838 |
| Measured controller read/write bytes within jobs | 243,947 / 0 |
| Measured combined read/write bytes | 73,427,652 / 224,382 |
| Booked worker plus measured controller read/write bytes | 79,938,661 / 6,515,838 |

The raw sealed job outputs total 223,460 bytes across 635 event rows, with a separate 2,112-byte controller journal. Checks used the per-job exact native worker and controller measurements and the finite conservative guards. The numeric bound on primitive operations uses the charged semantic model, not processor instruction counters. Native checks include conservative pre-digest and post-exit controller usage. [Results and individual books](RESULTS.json) · [Archive index](archive/INDEX.json) · [Controller journal](archive/JOURNAL.jsonl)

Qualification, recovery, independent math/source/readiness/audit, archive and publication are separately scoped support. Surrounding Git and connector costs cannot be inferred from the measured parent-only subprocess orchestration. [Support scopes](SUPPORT.json) · [Manifest](MANIFEST.json)
