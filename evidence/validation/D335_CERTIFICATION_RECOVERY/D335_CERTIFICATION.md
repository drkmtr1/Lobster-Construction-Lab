# D335 exact direct audit

The one qualified B1 attempt compiled a fresh D335AuditCore and audited `FixedCore.TreeEncoding.poly_parity_packet_two_sites` against the independently frozen full proposition. Both Lean commands returned zero. The actual theorem was imported from `Next.TreeEncodingPolynomialParityPacket`. Lean reported a full exact-type match and direct axiom closure consisting of `propext`, `Classical.choice` and `Quot.sound`, followed by the required terminal marker. The controller returned zero, with observed zero active processes and no termination. [Exact contract](D335Audit.lean) · [Release and independent preflight](RELEASE.json) · [Physical gate](PREFLIGHT.json).

| Terminal identity | SHA-256 |
|---|---|
| Frozen B1 config | `057d4005514b64d8b2f2845d86fce60aa19c9e7e1566d5cdbd14a068ab924e5f` |
| Executed exact target source | `1004add823b86b07bc82e23ffee22df52e0c0e0625afa3b98a559dcb0d265866` |
| Structured direct target audit log | `414fc69cbbeb1ced0ddd9f17aa73e0381c0fa1760ccd34aa1c1801349990dfb9` |
| Native process log | `679b618679c6786747f0bd6cd7cdde5d71712f3c82139fdaa27450041d7e83a6` |
| Indexed raw evidence ZIP | `1d847715490d95e353bba7d139107967ff613bc8ee33d0c9b6d8a519aa88aef1` |

The archive contains the exact one-start record, frozen config, executed source copy, both compiler argv and output receipts, dedicated target log, worker receipt, and native supervisor receipt. Independent readback is recorded in the [final review](INDEPENDENT_REVIEW.md). The compiled project inputs were authenticated and reused, and no proof rebuild or invalidation rerun was issued. [Raw evidence index](RAW_EVIDENCE_INDEX.json) · [Raw archive](RAW_EVIDENCE.zip) · [Trust boundary](SOURCE_AUDIT.md).

