# D235 V2 operational qualification

**PASS** at operational source checkout `11805a60357b3c145094ef3542a02ba2398fb183`. Qualification passed under native **committed-memory** limits, specifically 268,435,456 bytes for each Job process and 536,870,912 bytes for the Job. Both cover only Job members. The outside observer and watchdog have separate CPU and foreground accounting. V1's resident working-set gate and original blocked status remain historical.

The separate authority is `ed2b8a7f5cf000e837668d85063b414fbf5898e6`. The versioned entry calls the original byte-identical `admit`, `register` and `execute` functions after checking the exact versioned registry comparison and receipt memory contract. The existing entry's admission decision literal is retained and bound to run `d235-growth-marked-pair-kernel-002` and operational version `D235-operations-v2`. The 26-binding manifest includes all 22 prepared files and binds the historical manifest itself, V2 entry, registration and copied exact runtime document. Parse-only inspection accepted 18 Python ASTs and both PowerShell sources. The 30 exact residual keys and 2,136 placements, order, algorithms, audits, ceilings except the explicitly revised memory fields, and original graph rule remain identical. [Parse-only checks and exact registration comparison](PARSE_PREFLIGHT.json).

Before inert launch the unchanged local token allowed an empty Job readback at flags 0x230C, active-process limit two, suspended-creation resource inputs and zero members/peaks. The observer configures and queries the same memory fields in the actual Job before creating the launcher, with an atomic Job list, restricted inherited stream handles, hidden console, single resume and absolute deadline checks. The observer keeps process handles for terminal observations. The exact observer-held Job handle provides the inherited worker readback even if the redirector has a nested Job. [Empty Job](EMPTY_JOB.json) · [Microsoft limit fields](https://learn.microsoft.com/en-us/windows/win32/api/winnt/ns-winnt-jobobject_extended_limit_information).

All nine live qualification admission checks and 13 regressions passed. The first full pass ran four benign cases with dedicated receipt/stream paths. The native memory worker allocated and released 16,777,216 private committed bytes using `VirtualAlloc(MEM_RESERVE|MEM_COMMIT, PAGE_READWRITE)` and `VirtualFree(MEM_RELEASE)`. Its sole 285,212,672-byte attempt returned NULL, native `ERROR_COMMITMENT_LIMIT` 1455. Outer Job completion message 9 identified the same held worker PID 31452. The native terminal per-process and Job commit peaks were 27,324,416 and 28,176,384 bytes. The 512 MiB Job flag and field were verified directly. With at most two 256 MiB members there was no separate aggregate-only overage trial. [Raw worker result](records/pass-1/memory/inert-stdout.txt) · [Native observer record](records/pass-1/memory/inert-foreground.json).

| Inert case | Terminal outcome | Combined CPU seconds | Foreground seconds |
| --- | --- | ---: | ---: |
| Native commitment | Natural exit 0, Job drained | 0.46875 | 0.7398499 |
| Normal | Natural exit 0, Job drained | 0.9375 | 0.6731570 |
| Inner timeout | INNER_WALL and controlled drain | 2.125 | 2.0839825 |
| Outer timeout | OUTER_WALL, both birth-matched held member handles signaled | 0.515625 | 2.5250676 |

Totals were 4.046875 combined CPU seconds and 6.022057 foreground seconds. Observer and outer CPU are added once to Job user+kernel. The outer kill uses both held members' terminal process times when the observer's terminal Job snapshot is absent. Missing terminal peaks in the outer-kill case are not extrapolated. No qualification correction was required. No scientific release occurred during qualification and no task module or protected checker ran. No privilege, installation or security changes. All scientific paths were observed vacant.

Three separate independent read-only reviews passed within this scope.

- **Operational correctness** by `/root/d235_impl`. Checked 26 bindings, exact accepted delta, live admission predicates, the four receipt and inner-report identities, both timeout paths, actual allocation denial, and terminal sums without double-counting.
- **Containment and accounting** by `/root/d235_scope`. Independently confirmed exact fields, active two, one resume, worker identity, native denial/message/commit peaks, both held-child terminal outcomes and all measured sums.
- **Evidence custody** by `/root/d235_math`. Independently compared all 46 pass-1 files to source, checked receipt/runtime/checkout bindings, immutable V1 custody, all 22/26 byte bindings and scientific location vacancy.

The complete pass-1 archive contains 46 files and 49,185 bytes. The empty-Job control is separate. Fresh admission at the synchronized execution checkout is mandatory before the sole authorized release. Unexpected native interruption or missing scientific summary remains incomplete regardless of exit status. [Pass-1 inventory](RAW_SHA256_INVENTORY.json).
