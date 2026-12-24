#!/usr/bin/env python3
"""Run all Conductor Wood tests and preserve a machine-readable G4 report."""
import json
import sys
import unittest
from pathlib import Path

suite = unittest.defaultTestLoader.discover(".", pattern="test_*.py")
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
raise SystemExit(0 if result.wasSuccessful() else 1)
