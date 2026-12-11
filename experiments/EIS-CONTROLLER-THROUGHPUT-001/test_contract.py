import subprocess
import sys
from pathlib import Path

SCRIPT = Path(__file__).with_name("validate_contract.py")

def test_contract_guardrails():
    result = subprocess.run([sys.executable, str(SCRIPT)], capture_output=True, text=True)
    assert result.returncode == 0, result.stdout + result.stderr
    assert "structure: PASS" in result.stdout
    assert "qualification: NOT_READY" in result.stdout
