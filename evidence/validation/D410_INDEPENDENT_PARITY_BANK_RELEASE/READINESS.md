# Independent implementation readiness

Separate reviewer `d410_ready` reported PASS for the exact released arithmetic, native and handoff scope after reproducing the isolated import defect and challenging predecessor binding, roster identity and precharges. The final identities are:

| Source | SHA-256 |
|---|---|
| `tools/d410_bank.py` | `6123ee932bef8c5dde58a9fc5db2213598f69c85aff528c4cb742cd0ba8783ce` |
| `tools/d410_worker.py` | `f36ba0ee12f73099421ed6dddd7c2b211b264f14fc308dbe4a5a50c2ce92d016` |
| `tools/d410_run.py` | `6685b87af481bbbe20527f78593e27e96422b05f13922f19795e513ef88ebf52` |
| `tools/d410_controls.py` | `c162b47a4e6d4cea1ecd28446fecaf03106ceddd804ae6f1166b8b7798351de6` |
| `tools/d410_freeze.py` | `fe3ff487e953bf22eb3629f2de4dd7762f207f11282981d102e7804af756830a` |

The separate kernel oracle checked all literal matched edges, temporary positions and compressed differences in 3,480 fixed fixture permutations. It compared exact S, F and effective F outside S positive sets under both phase directions. Worker preflight rejected wrong temporary owner, wrong phase model, changed source hash and altered predecessor before opening a journal. Isolated native CLI passed. A fresh detached two-role comparison in `runs/d410-readiness-dfs-a93e/` exercised F after an S-complete scope, with S raw frames 42/22, F temporary frames 15/5, F states 84/13 and five reused S no-goods. It drained to zero workers. Its outer receipt SHA-256 is `320b6d4c20b5dc88dee0f6db4d05ec8eb2b07c3422a63bc66211308979be55e4`. The other disposable paired controls exercised F reuse of an S positive. The six-lane control directly observed six simultaneous native worker processes and complete drain. Measured hard commit, read guard, exact state cap, forced interruption and exclusive paths all passed. This review used no scientific candidates or private data. [Native and mathematical controls](CONTROLS.json) · [Admission](ADMISSION.md)
