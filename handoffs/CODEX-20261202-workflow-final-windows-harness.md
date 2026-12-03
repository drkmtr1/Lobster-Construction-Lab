# Final Windows workflow test-harness correction

December 2, 2026, Pacific/Honolulu. The separately authorized administrative correction starts from published transition `e2e9e4f3d263f68aaf26f39620f0a1da5ffb73f5` and its local byte-preservation candidate `72836b6bcc0b79314ae551239a3a562e57ae5789`. The bounded diagnostics found implicit CP1252 fixture decoding and identical MSYS shell access failures in the two local-clone subtests. The test-only fix uses explicit UTF-8 and real native Git checkout in temporary LF and CRLF repositories. [Correction record](../evidence/validation/LCL_WORKFLOW_WINDOWS_BYTE_IDENTITY/final-harness/README.md) · [Separate review](../evidence/validation/LCL_WORKFLOW_WINDOWS_BYTE_IDENTITY/final-harness/INDEPENDENT_REVIEW.md) · [Windows verification](../evidence/validation/LCL_WORKFLOW_WINDOWS_BYTE_IDENTITY/final-harness/WINDOWS_VALIDATION.json).

The prior failed verification records, byte-preservation implementation, revision 8/v39 policy, scientific files and issued contracts remain intact. D322 is accepted at its recorded scope. J1/J2/J3 and all twelve D323 levels remain PROVISIONAL. No science or settings change is authorized. [Live STATE](../STATE.md).

**Sole next scientific action: independent Director C01/S04 review of D323.**
