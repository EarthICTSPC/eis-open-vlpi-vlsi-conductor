import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent

def test_picorv32_rtl_benchmark():
    result = subprocess.run([sys.executable, str(ROOT / "run_benchmark.py")],
                            cwd=ROOT, text=True, capture_output=True)
    assert result.returncode == 0, result.stdout + result.stderr
    report = json.loads((ROOT / "build" / "report.json").read_text())
    assert report["status"] == "NOT_READY"
    assert report["platform"]["cpu_core"] == "PicoRV32"
    assert report["control_plane"]["metrics"]["retired_instructions"] > 0
    assert report["control_plane"]["metrics"]["memory_mapped_io_transactions"] >= 3
    assert report["data_plane"]["metrics"]["stream_words"] == 256
    assert report["integrity"]["corrupted"] == 0
    assert report["data_plane"]["metrics"]["fifo_high_watermark_words"] <= 16
    assert report["data_plane"]["metrics"]["stream_words_per_simulated_cycle"] > 0
    assert 320 <= report["data_plane"]["metrics"]["stream_cycles"] <= 321
    assert 0.797 <= report["data_plane"]["metrics"]["stream_words_per_simulated_cycle"] <= 0.801
    print(json.dumps(report, indent=2))
