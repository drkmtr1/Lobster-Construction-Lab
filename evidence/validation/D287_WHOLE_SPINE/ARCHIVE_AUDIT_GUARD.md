# D287 independent archive audit guard correction

The first isolated read-only archive audit exited on an assertion at line 161, after rehashing the frozen closure and sealed payloads and independently reconstructing 12 named labelings and 194 actual edge differences. The audit ran via standard input under the project-local interpreter with `-I -S -B`. The process returned exit 1 with this diagnostic.

```text
Traceback (most recent call last):
  File "<stdin>", line 161, in <module>
AssertionError
```

The failing code was:

```python
    for e in rec["edges"]:
        (a,k),(b,l)=e
        assert b==a+1 and (k,l)==("j","r") and physical(w[a]).endswith("S") and physical(w[b]).startswith("S")
        rebuilt.extend(endpoint_coeff(i,r) for i,r in e)
        diffs.append(abs(starts[a,k]-starts[b,l]))
```

This audit-only assertion confused the last physical spine role with the last physical atom. An A macro emits two spine sections, each with a genuine center, so its second spine role J is followed by a branch atom. For example, the marked connector from occurrence 1's J to occurrence 2's R is legal even though occurrence 1's emitted subword does not end in S. The required test checks endpoint spine roles and no physical S in the strict intervening atom sequence. The archived fixed native receipt, all original certificates and the admitted implementation remain unchanged.

The coordinator separately reviewed the precise defect and approved an audit-only correction. The source of the unsuccessful stdin audit is recovered from the executed command text. The original pipe bytes were not retained or hashed separately. The [recovered source](audit-repair-002/FAILED_STDIN.py) and [corrected source](audit-repair-002/archive_audit.py) differ only at the physical guard. The corrected guard maintains consecutive macro occurrences and the J-to-R names, verifies both endpoint atoms are S, and independently checks their open physical interval.

The corrected [audit result](audit-repair-002/RESULT.json) passed. It rehashed 46 source and 97 runtime bindings, the fixed originals, qualification seals, native archive hashes and all six receipt payloads. It independently reconstructed 12 label maps and graph digests and 194 actual-edge differences. It recomputed 12 marked prefixes with 64 archived nonzero terms, using 116 literal reference/unit evaluations over three connector pairs. It reconstructed the seven-step Euler walk and the two explicit physical A/B residual words. It did not replay discovery, native execution or fixture qualification and made no calls to the protected checker.

The successful read-only process explicitly read 160 files and 9,400,696 bytes and measured 0.03125 CPU seconds and 0.0279272 wall seconds inside the script. The failed process returned after approximately 0.4963 externally measured command seconds. Its inner CPU and byte counters were unavailable at the failed assertion and are conservatively charged under the separate second repair envelope, also covering audit compilation, I/O bookkeeping, source preservation and review. The two audit processes were sequential and changed no scientific data or qualification artifacts.
