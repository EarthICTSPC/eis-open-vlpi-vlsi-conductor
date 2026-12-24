"""Run G5.4 adversarial tests and preserve machine-readable evidence."""
import json
import sys
import unittest
from pathlib import Path

def main():
    suite = unittest.defaultTestLoader.loadTestsFromName("test_g54_lease_fencing")
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    out = Path("g54-evidence")
    out.mkdir(exist_ok=True)
    report = {
        "gate": "G5.4",
        "artifact": "EIS-G54-CONCURRENT-RECOVERY-LEASE-FENCING-001",
        "status": "PASS" if result.wasSuccessful() else "FAIL",
        "tests_run": result.testsRun,
        "failures": len(result.failures),
        "errors": len(result.errors),
        "failure_test_ids": [str(test) for test, _ in result.failures],
        "error_test_ids": [str(test) for test, _ in result.errors],
        "python": sys.version,
        "scope": "two OS worker processes, single-host SQLite and synthetic downstream fence/idempotency receiver",
        "eis_acceptance": "NOT_ISSUED",
    }
    (out / "G54-RESULT.json").write_text(json.dumps(report, indent=2) + "\n")
    return 0 if result.wasSuccessful() else 1

if __name__ == "__main__":
    raise SystemExit(main())
