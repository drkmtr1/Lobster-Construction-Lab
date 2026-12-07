# D397 qualification corrections and recovery

Independent readiness observed that the original post-launch controller wrongly compared the Windows cumulative `total_processes` count to the hard simultaneous active-process limit. Preserve the unrelated failing fixture and its two differently scoped counts. The corrected controller uses the hard readback Job active-process limit, peak sampled active count and drained final active count. It keeps cumulative count as telemetry. A second fixture observed a peak active count of two at a requested limit of one. The final release sets the native Job cap to three inside the issued four-process ceiling, reserving one for the controller, with one mathematical worker and the measured peak still reported.

Independent readiness also found an existing V5 bytecode cache could make a source hash insufficient to bind an executed standard import. The original worker path is preserved. The corrected path compiles the actual bounded and hash-checked installed source in a new module, adds the bundled standard-library ZIP and import configuration to the release identity, and disables bytecode writes. The controller uses its bound interpreter and a fresh cache-prefix path under ignored support. The installed package and V5 production DB did not change.

The final affected fixtures cover actual contained success, interruption, raw/charge consistency and checked denial on stale or drifted bindings. The wall guard was tightened by five seconds for native stop and accounting headroom. [Readiness](READINESS.md) Â· [Executed controls](CONTROLS.json) Â· [Preserved intermediate source and failure](recovery/)

These were pre-release preparation corrections on unrelated fixtures. No scientific rerun was allocated for them. Reserve dispositions belong to the terminal account.

## First native release

The first released original failed before the worker loaded its roster because the CLI passed a relative output subtree while starting the child inside that subtree. The affected precision is one consumed original occurrence, zero proposals, zero seeds, and eight unvisited originals. The independently requalified correction and separate allowance bookings are recorded in [recovery admission](RECOVERY_ADMISSION.md).
