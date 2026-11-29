# D235 V1 operational qualification — blocked before scientific release

**Disposition: BLOCKED BEFORE SCIENTIFIC RELEASE — HARD WORKING-SET CEILING UNQUALIFIED (WINERROR 1314).** D235 scientific invocations: zero. Scientific receipt and both registered directories remain vacant.

## Authority, identity and executed scope

- Frozen preparation `b33ee51272a319399fb4ad41883e69f7ba728372`.
- Separate synchronized Director acceptance and integrated Owner authority `42006295fb3f02e9825ea6643bf3e559c8d2c7bb`.
- Synchronized V1 adaptation candidate `14866f94c57b569e18267392fa3c197a828fb6ed`. Both ancestry steps are direct.
- The run identity is `d235-growth-marked-pair-kernel-001`. The exact scientific interpreter and argv remain as specified in the frozen contract. They were not invoked.
- Scientific source-manifest SHA-256 `d589dfc275b866a10a188db52a8bd452b8dbc948a85497980837d28fd903bee7`, registration `d9cfba75f6400dd6182a0ff4c0ad8280cea57f2fc2fa552ed5c4b4e299fb5bfb`, runtime identity document `3fd9fe7d3cac4fa6bfea406e2e8e0a2d07817a82fabba54993d97e23826b8241` and protected checker `230b852035a49eb2973a42730f31a5b94c733a92886dcc9158b50c3e94649909`.

The qualification shell used PowerShell 7.6.9 and .NET 10.0.14 with the project CPython 3.13.17 AMD64. The command was `& './research/d235_operations/invoke.ps1' -Mode Qualify -Pass pass-1`. All nine non-scientific admission checks passed. They verified clean synchronized LCL ancestry, exact protected refs and baseline, 22 scientific byte/blob bindings, both scientific destinations and sidecar vacancy, 59 retained V3 bindings, 68,269 bytes of seven quarantined objects, absence of conflicting processes, all exact runtime files and the 16-path inert import-closure probe with 23 stdlib shadow checks. All 13 adverse and equivalent-metadata regressions in the archived record passed, including immutable overwrite rejection, exact UTC ticks, receipt digest and coherent wrong-field checks. No scientific module, search or checker was run.

## Observed native blocker

The D235-only adaptation retained V9 atomic Job membership at suspended creation, hidden console, limited inherited stream handles, the two-member Job and the single resume. It adds the D235 receipt/runtime identity and deadlines, an absolute cross-process release deadline checked before and after the durable release marker, and a native per-process working-set attempt. The configured working-set flag and range must pass Job readback before creation and actual hard-maximum readbacks for the suspended launcher and inherited worker. The planned inert memory test touches each 4 KiB page of 276 MiB and independently checks hard-maximum status and resident lifetime peak. This test was ordered first.

At observer setup, `SetInformationJobObject(JobObjectExtendedLimitInformation)` rejected the Job working-set setting with **WinError 1314** (“A required privilege is not held by the client”). The call occurs before the completion port, child stream creation and any `CreateProcessW` call. The inert observer signaled, exit 1. Its record shows `released=false`, no member handles, 0.3816629 foreground seconds, 0.1875 observer CPU seconds and 0.171875 monitor CPU seconds. The combined field is null because no terminal Job accounting record was produced. No launcher, worker, resume marker or scientific record exists. A process inspection after the inert stop found zero matching D235 processes. The memory payload and the other normal, inner-timeout and outer-timeout cases remained unrun. There was one validation pass, one inert observer attempt, zero child test releases, and no corrective revisions or repeat launches.

A diagnostic with empty disposable Jobs isolated the working-set flag on the same host. The retained D233-style Extended API call without the working-set flag succeeded. Basic and Extended calls containing only `JOB_OBJECT_LIMIT_WORKINGSET`, with a smaller 81,920-byte minimum and the same 268,435,456-byte maximum, each returned 1314. All Jobs had zero active and zero lifetime processes. The read-only token list showed a disabled `SeIncreaseWorkingSetPrivilege` and no `SeIncreaseBasePriorityPrivilege` or `SeIncreaseQuotaPrivilege`. The error identifies a privilege gate without proving which undocumented privilege rule applied. No token, runtime installation or security configuration changed. [Empty-Job observations](records/pass-1/native-gate-probe.json).

Microsoft's Job API defines per-process working-set limits separately from process committed memory. Its process API permits checking a hard working-set maximum, but the retained CPython venv launcher starts its redirected worker without `CREATE_SUSPENDED`. A post-start per-worker setter or memory sampler cannot establish the at-creation bound. The approved launch path has no qualified way to enforce the exact 256 MiB ceiling under this token. A different metric, after-release check, change of privileges or substituted runtime would leave the required gate unsatisfied. [Job limit fields](https://learn.microsoft.com/en-us/windows/win32/api/winnt/ns-winnt-jobobject_basic_limit_information) · [Hard limit setting](https://learn.microsoft.com/en-us/windows/win32/api/memoryapi/nf-memoryapi-setprocessworkingsetsizeex) · [CPython 3.13.17 launcher](https://raw.githubusercontent.com/python/cpython/v3.13.17/PC/venvlauncher.c).

## Separate reviews

- **Operational correctness.** Read-only `/root/d235_impl` inspected the actual six V1 sources at the candidate, all non-scientific checks and native failure. PASS for safe fail-closed behavior and observed pre-creation stop. No qualification for a scientific release. The reviewer separately confirmed the exact hash-bound receipt configuration, timing guard, and the raw absence of release and all child-side evidence.
- **Containment and resource accounting.** Read-only `/root/d235_scope` inspected the at-creation Job path, resource and timeout predicates and actual empty-Job controls. PASS for the exact fail-closed scope. The measured inert observer and monitor contributions and null combined field do not constitute scientific measurements. The hard resident-page ceiling, child stress and termination controls remain unqualified.
- **Evidence custody and scientific disposition.** Separate read-only reviewer `/root/d235_math` independently checked the direct preparation, acceptance and candidate ancestry and all six candidate operational source blobs. The reviewer checked all 22 frozen bytes and their preparation/candidate blobs, protected checker and the archived observer and receipt bindings, 11 raw files and vacant scientific locations. It also rehashed the 628 D233 raw-inventory paths and all 634 full D233 inventory paths without changing evidence. PASS for documented custody. The review confirms zero D235 placement observations, no completed scientific audits, no exhaustion and no scientific archive.

## Evidence and measured disposition

The qualification-only archive contains 11 raw files and 17,313 bytes copied exactly. Its [raw SHA-256 inventory](RAW_SHA256_INVENTORY.json) is `8fc52ec96cfb9d2b45fbc2711b8abcaeccd44256bbdbdcf471d8bfed0620731c`. The inert receipt hash is `f173aefdefeeec172d2bcfccd57c6c0714f46f9aba28622b605108ecbe65ac87`. The setup traceback hash is `50a0775ced093b06512194fbac6d3c09d0b0aa40c04d87258e2ecccb0a36d7dc`. The outer record hash is `88cd05d6b3b3c4de40081f9d3decc117001bf56653a08699fff28d31f23d526c`. Scientific nodes, row attempts and records are zero. No scientific foreground CPU or wall time was incurred or measured.

The 30 residual keys remain unresolved and all 2,136 placements unvisited, with no numerical positives, negative exhaustions, placement caps, pending audits, contradictions or incomplete aggregate summaries from a scientific invocation. The 67 accepted whole-type suppliers remain in force. Universal heterogeneous returning S2 and the full conditional K_s physical theorem are uninstantiated. The separate mathematical closure rests on accepted CCCC and D233 supply and does not add a scientific result to D233's historical run.

| D235 V1 candidate source | Bytes | SHA-256 |
| --- | ---: | --- |
| `admission.ps1` | 13060 | `a751067b01cb3d80261a9480b49d3a1c8b04d8541b8d922845c36ac445a7ca7c` |
| `identities.json` | 2997 | `a7d4e12bbacfe3ec231b8ceeb3ea015949e05c14760d8b542aa9cd50947fc004` |
| `invoke.ps1` | 18692 | `8915b7e49dde8eb510c56df215ef6c0400a2c760be6c86838123a107fe7fd5d3` |
| `memory_probe.py` | 2318 | `8539dcbf9c17b53b12cedf8a9016c4dc0e38d5bd4944aa9ff6c188deeaabec54` |
| `observe_v1.py` | 16455 | `31f3dbde127d1cd453def5132ede85d23321a71b56c31fef144d90c43463a940` |
| `probe.py` | 3331 | `25e08de11448e1d7bf00dda87c9cd6766f58b79f02c8cd3cb06d7a37a9b29888` |
