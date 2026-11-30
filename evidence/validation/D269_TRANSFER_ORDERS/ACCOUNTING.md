# D269 disjoint resource accounting

See [registered ceilings](REGISTRATION.md). The fixed job, stale binding, actual native interruption and one exact scientific job are distinct. Process user+kernel is derived from the actual Windows process lifetime in 100 ns ticks. It is added once to the controller's own CPU. Job accounting and child-side Python CPU are alternative observations, not added to these totals. Foreground wall time is the inclusive controller boundary and is not added to nested child wall time. Both startup gates have fixed wall limits. Native process and Job commitment caps are 512 MiB each, with one verified admitted member.

| Successful path | Worker + controller CPU seconds | Inclusive wall seconds | Protected checks |
|---|---:|---:|---:|
| Normal fixed | 0.437500 | 0.569382 | 20 |
| Stale fixed admission | 0.265625 | 0.321040 | 0 |
| Native interruption | 0.265625 | 0.385403 | 0 |
| Scientific B2 | 0.546875 | 0.615258 | 2 |

The normal fixed child charged 15,616 events and its read/write meters recorded 59,922/35,614 bytes before its terminal write. B2 charged 7,677 events before terminal write, of which 104 were visits. It recorded 28,079/3,795 metered input/output bytes at that point. Controller reads and runtime/source hashing are separate. Science native post-drain peaks were 21,508,096 bytes for both process and Job. The highest normal qualification recorded 22,044,672 bytes. Each final archive recorded one actual startup member, zero after drain and lifetime membership one. There were zero independent negative charges and zero scientific reruns. The original failed fixed path did 20 protected checks before its controller failure. Thus there were 42 observed protected checks in total and none on the other failed gates or reviewers.

There are 28 frozen source/config identities (174,814 bytes) and 93 runtime/source/cache-candidate bindings (8,829,563 bytes). These sizes describe one binding pass, not total input inspection. A science controller admission, worker admission and worker final check each bind this set once. Metered archive readbacks, imports and custody reads are separate. The portable entry uses copies of the existing project interpreter executable, DLL and runtime files and the installed matching standard library. No installation occurred.

For unmetered process starts, source reading and hashing, review support, computation before counters, failure drains and publication, charge the conservative full disjoint reservations below. Initial preparation includes custody, portfolio review and the clean fixed verification. Repair phase ceilings cover the distinct failed qualifications, probes, rebindings and adverse requalification. The scientific reserve covers the sole scientific release and readback. The table is a debit, not a claim that the observed consumption approached those amounts. No unobserved portion is assigned to a second simultaneous category.

| Debit envelope | Events | CPU s | Executable wall s | Input MiB | Output MiB | Checker ceiling |
|---|---:|---:|---:|---:|---:|---:|
| Preparation, fixed checks and closeout | 4M | 240 | 480 | 96 | 48 | 64 |
| Three repairs and all failed pre-release work | 6M | 360 | 720 | 144 | 72 | 192 |
| One scientific release and audit | 12M | 600 | 900 | 64 | 48 | 128 |
| Total reserved/debited | 22M | 1,200 | 2,100 | 304 | 168 | 384 |
| Remaining against aggregate ceilings | 12M | 600 | 900 | 64 | 48 | 128 |

All three repair cycles were used before science; none changed the solver, question, originals or protected checker. The residual aggregate allowance conveys no successor or additional release authority. Independent endpoint audit and the actual pre-release failures are separately described in the [review](REVIEWS.md).
