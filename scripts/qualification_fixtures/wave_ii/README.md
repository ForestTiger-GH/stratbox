# Cross-revision durable fixture

`create_baseline.py` creates a temporary profile through the actual 0.29 package.
`verify_current.py` opens that profile through 0.30, verifies exact artifacts and
unknown receipts, then exports/restores the profile and checks namespace fences.
They run in separate interpreters with an explicitly selected source path.

```bash
cd /path/to/baseline
PYTHONPATH=src python /path/to/current/scripts/qualification_fixtures/wave_ii/create_baseline.py /path/to/temporary-fixture
cd /path/to/current
PYTHONPATH=src python scripts/qualification_fixtures/wave_ii/verify_current.py /path/to/temporary-fixture
```

Use a fresh temporary fixture for each run. The test transfers its writer
namespace; its source profile is deliberately fenced after restore. Keep the
compact result report. The temporary profile and its host-specific expected
paths are generated verification data, not published fixtures.
