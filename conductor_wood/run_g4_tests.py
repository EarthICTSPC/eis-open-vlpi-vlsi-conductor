#!/usr/bin/env python3
"""Run the historical G4 suite without folding later G5 tests into its count."""
import json
import sys
import unittest
from pathlib import Path

def without_later_gates(suite):
    filtered = unittest.TestSuite()
    for item in suite:
        if isinstance(item, unittest.TestSuite):
            filtered.addTests(without_later_gates(item))
        elif "test_g51_recovery" not in item.id() and "test_g54_lease_fencing" not in item.id():
            filtered.addTest(item)
    return filtered

def main():
    suite = unittest.defaultTestLoader.discover(".", pattern="test_*.py")
    suite = without_later_gates(suite)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    report = {
        "gate": "G4",
        "artifact": "EIS-G4-SPECIALIST-CONDUCTOR-INTEGRATION-001",
        "status": "PASS" if result.wasSuccessful() else "FAIL",
        "tests_run": result.testsRun,
        "failures": len(result.failures),
        "errors": len(result.errors),
        "python": sys.version,
        "scope": "public synthetic SQLite WoodLedger specialist binding, artifact-byte custody, idempotency and replay",
    }
    out = Path("g4-evidence")
    out.mkdir(exist_ok=True)
    (out / "G4-RESULT.json").write_text(json.dumps(report, indent=2) + "\n")
    return 0 if result.wasSuccessful() else 1

if __name__ == "__main__":
    raise SystemExit(main())
