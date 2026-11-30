# Reconstructing the freeze03 → freeze04 test-only bridge

This Work evidence preserves both exact test versions after the working repository adopts the corrected test. Production source, measurement scripts, examples and project configuration were verified byte-identical. The only difference is a deterministic ownership-pin barrier in `tests/core_target/test_payload_preparation_reuse.py`.

Keep these files together when copying the evidence:

| File | Purpose |
|---|---|
| `test-only-equivalence-03-04.json` | Immutable verified bridge, complete unified diff, complete scoped inventory and both original executable hashes |
| `test_payload_preparation_reuse-freeze03.py.txt` | Original 11,074 test bytes; SHA256 `f970884f03abcc6f359395cb1183b7faee409fb6a5dde0de07e5cec59270c0d1` |
| `test_payload_preparation_reuse-freeze04.py.txt` | Corrected 11,638 test bytes; SHA256 `eb73160f23e8acdeecee5f7314c9188eb0b209309d9a9d0c9426b12465d8eb18` |
| `test_payload_preparation_reuse-03-04.bytes.json` | Exact byte counts and hashes tied to the bridge manifest |
| `verify_saved_test_only_equivalence_03_04.py` | Portable verification using explicit evidence and repository paths |
| `verify_test_only_equivalence_03_04.py` | Original independent observation script, retained unchanged as referenced by the manifest |

The manifest SHA256 is `4bd7b1d1ba42242c479e811d6408e6c515c515d4ae5ecb1897ac4409cb034e50`. The manifest and its original observation script remain immutable.

## Verify the saved test bytes and complete diff

Run the portable script with Python 3.12 and an explicit evidence directory:

```bash
python -B /path/to/evidence/verify_saved_test_only_equivalence_03_04.py \
  --evidence-dir /path/to/evidence
```

This verifies the exact manifest hash, both saved test files and their byte counts, then recreates and compares the complete unified diff. It requires no original scratch checkout.

## Reconstruct both aggregate executable hashes

Use a checkout with the freeze03/04 production tree. Its test file may contain either of the two retained versions:

```bash
python -B /path/to/evidence/verify_saved_test_only_equivalence_03_04.py \
  --evidence-dir /path/to/evidence \
  --repository /path/to/stratbox
```

The verifier checks the complete tracked plus nonignored untracked inventory within `src/**`, `scripts/**`, `tests/**`, `examples/**` and `pyproject.toml`. It verifies every unchanged file against the immutable manifest and all four production group hashes, then substitutes each retained test version **in memory** to reconstruct the exact executable and test-tree hashes. It writes no repository files. A later production edit, another test edit, an addition or a deletion causes verification to fail.

Expected executable hashes:

- Freeze03: `ceee14312b7b8222a832f6aa063519ab773db7cba67201cea145570e983865b9`.
- Freeze04: `309c0a1d2c4cfaf27abd4e1f708306263ecb7d5f9e5fecf005b6fe3455169f1a`.

This bridge permits only the exact recorded combination of freeze03 production measurements and freeze04 full-suite qualification. It grants no exception for future source or test changes. `docs/**` and `_mw/**` are outside the frozen executable scope and may contain the final reports and these evidence files.
