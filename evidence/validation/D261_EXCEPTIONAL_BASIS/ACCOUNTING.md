# D261 fixed-only accounting and recovery

The [initial registration](REGISTRATION.json) and [repair registration](repair-001/REGISTRATION.json) reserve disjoint phase allowances within 180 CPU seconds, 600 executable wall seconds, 5M events, 128 MiB input, 32 MiB output and 64 protected invocations. One scripted Python worker at any time, using project-local 3.13.17, no bytecode import candidates in the admitted project closure. The fixed repair bound sixteen current executed source files and the actual executable, base, loaded DLL and venv config before and after execution.

| Boundary | CPU s | Wall s | Charged events | Protected checks |
| --- | ---: | ---: | ---: | ---: |
| Initial freeze | 0.015625 | 0.0170677 internal | — | 0 |
| Initial fixed failure | reserved | 1.3310981 outer tool slice | reserved | 12 completed |
| Repair refreeze | 0.015625 | 0.0134728 internal | — | 0 |
| Repair preflight through first identity snapshot | 0.09375 | 0.0988768 internal | — | 0 |
| Repair fixed through measurement publication | 0.09375 | 0.1071259 internal | 185,750 | 18 |
| Independent read-only repair audit | 0.0625 | 0.3445796 outer | 192,659 | 0 |

The final complete repair child took 0.6727343 outer wall seconds. The published fixed measurement excludes its own 139-byte record and gives 185,747 events, 0.078125 CPU and 0.1063296 internal wall seconds. These nested readings are not additive. The complete repair verifier read 8,144 bytes and wrote 166,504 bytes. The arithmetic-only widths were 199, 1,135, 103 and 703. Named checks reached order 198 and came from the independently frozen nine-profile roster. Total observed invocations including the failed prefix were 30. Conservatively charge all 32 calls and the entire initial fixed envelope to the failed attempt, plus the 18 repair calls. No completed seed or original from the failed attempt was promoted as a durable positive.

Phase reserves cover fixed bootstrap, original and source binding, filesystem/Git work, intake, review and publication costs outside sampled boundaries. No fully sampled aggregate is claimed. The repaired first child verified the old rejected extrapolation, both threshold directions, half-integrality, collisions, P1/P3 and exact missing/duplicate/unexpected designations. No native science admission or unrelated historical qualification was invoked. Search nodes, solver releases, replays and out-of-scope work remain zero. The single fixed repair allowance has been used.
