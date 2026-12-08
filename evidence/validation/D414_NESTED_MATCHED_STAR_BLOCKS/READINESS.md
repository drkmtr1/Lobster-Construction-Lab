# Independent D414 implementation readiness

Separate reviewer `d414_ready` passes the exact scoped implementation and controls, subject to the actual clean live release. Current SHA-256 bindings:

| Source or executed receipt | SHA-256 |
|---|---|
| `tools/d414_blocks.py` | `d0dce8cf7f63c739430d768bf35ae8482251cebd326be229046a724d834de9ba` |
| `tools/d414_freeze.py` | `ad338f8a29d97631ea75d3b5f0c116a7020b45c2e1894b024005080a684b1615` |
| `tools/d414_worker.py` | `481ec8832205dbd1451e1ff81192bf17139d85fa928ab028b52905489db7f58f` |
| `tools/d414_run.py` | `a1a8149c5671e500a0ec2522285bd62670af8a385b29bc6face2d7c30b253ea4` |
| `tools/d414_controls.py` | `5ca1b3ecd9838509abf44ba4c9736f58bd22118ac8001198f9d0dad49db78999` |
| Integrated executed controls | `16045dc95da3e0bd35af5cd747509e013191cd5bc2b568f47fa988c5d94af6b3` |
| Independent local native control summary, 2,497 bytes | `53d4d34f6deb431ce82f9713d33099a68a9c04aefff252af5cb6674e238096bd` |

The independent exact arithmetic oracle tested 54,452 literal vectors and 10,408 fixed assignments (528 feasible, 9,880 impossible and 258 multiple), 54 strong source reconstructions, six Boolean rejections, arbitrary hypothetical quotas exercising two-variable forest rows, and preservation of original input metadata. The tiny worker oracle checked 53 canonical frames with 347 vectors and 894 numeric evaluations, 16 partitioned receipts and 21 retained witnesses. The native review passed ordinary A/B, hard precharge, shared and job read stops, job write stop, hard 1 GiB denial, stale hash/purpose/quota and exclusive-output rejection, and 32-worker interrupted drain to zero. The containment mechanism remains the unchanged qualified D409 detached nested Job path. [Main controls](CONTROLS.json) · [Recovery](RECOVERY.md)

The exact static job reservations are independently recomputed in the native supervisor and precharged at the worker. Aggregate sealing includes controller reads, writes and wall time after receipt checks. Abnormal unsealed science jobs retain their full reservation as conservative accounting, with exact coverage left unknown. Valid bounded zeros remain distinct from caps and invalidation. [Reviewed freeze](ROSTER_REVIEW.md) · [Admission](ADMISSION.md)

Measured support: independent native review 3.0844 wall and 0.78125 reviewer CPU seconds; force fixture 6.109375 combined native CPU seconds; independent tiny worker 0.212 wall/0.0625 CPU seconds; independent algebra 3.582 wall/3.515625 CPU seconds. The integrator controller measured 3.202883 wall/0.703125 CPU seconds for the main control packet, with worker activity accounted in its native receipts. No scientific target or candidate was used in these disposable controls. The admission check detected CPython 3.13.17 on Windows AMD64, 32 logical processors, 43,055,828,992 physical available bytes, 95,953,321,984 available commit bytes and 1,468,202,655,744 free disk bytes. The launch samples these limits again.
