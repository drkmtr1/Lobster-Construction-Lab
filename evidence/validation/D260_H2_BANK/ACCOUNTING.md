# D260 fixed-only accounting

The [phase registration](REGISTRATION.json) reserves the full 180 CPU seconds, 600 executable wall seconds, 5M events, 128 MiB input, 32 MiB output and 64 named evaluations in disjoint envelopes. Only ten frozen originals, ten reversals and twenty protected calls were used, maximum order 150. No repair cycle, scientific search node or discovery release was used.

| Measurement boundary | CPU s | Wall s | Events | Named calls |
| --- | ---: | ---: | ---: | ---: |
| Named freeze | 0.015625 | 0.0124929 internal | — | 0 |
| Preflight through first identity snapshot | 0.109375 | 0.1055433 internal | — | 0 |
| Fixed meter through certificate publication | 0.09375 | 0.0889554 internal | 82,538 | 20 |
| Fixed meter including measurement-file publication | 0.09375 | 0.0899964 internal | 82,541 | 20 |
| Independent verification and raw audit | 0.03125 | 0.2768312 outer | 122,989 | 0 |

The full fixed command took 0.6174463 outer wall seconds, including startup, preflight, fixed checks, evidence publication and identity recheck. The two fixed measurements are nested and must not be added. The audit's internal wall was 0.0607401 seconds. The full fixed meter read 8,697 bytes and wrote 100,753 bytes, covering the 100,615-byte raw certificate and 138-byte measurements record. The audit counted each of its 112,174 input bytes once plus explicitly counted verification work.

Project Python 3.13.17 bound sixteen current executed project source paths, the executable, base, loaded DLL and venv config before and after the fixed run. The closure's cache locations were checked before constructor import and after the run. The fixed runner verified the registered originals digest and used exclusive publication. It exercised the padding, reserve, midpoint and skew adverse fixtures plus missing, duplicate and unexpected exact designation checks, with successful actual higher-quota inherited replacements and both additional P1/P3 restorations. The retained named adapter's order-224 ceiling was sufficient for all fixed controls.

Fixed source and runtime probes, intake, navigation smoke checks, reviews and Git/publication overhead outside the timed sample were conservatively covered by their registered phase envelopes. The aggregate boundaries are reserved ceilings, not a claim of fully sampled work. Native science admission, its interruption branches and the historical margin path were outside this fixed-only invocation. There was no solver, bootstrap for scientific discovery, historical replay or second attempt.
