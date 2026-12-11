import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def test_picorv32_rtl_benchmark():
    result = subprocess.run(
        [sys.executable, str(ROOT / "run_benchmark.py")],
        cwd=ROOT,
        text=True,
        capture_output=True,
    )
    assert result.returncode == 0, result.stdout + result.stderr

    report_path = ROOT / "build" / "report.json"
    assert report_path.is_file(), (
        f"Benchmark exited successfully but did not create {report_path}. "
        f"stdout:\n{result.stdout}\nstderr:\n{result.stderr}"
    )
    report = json.loads(report_path.read_text())
    simulator_log_path = ROOT / "build" / "simulator.log"
    assert simulator_log_path.is_file(), f"Missing simulator log: {simulator_log_path}"
    simulator_log = simulator_log_path.read_text()
    assert "Not enough words in the file" not in simulator_log, simulator_log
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

    # Emit the exact report into the GitHub Actions log as a durable fallback
    # if artifact staging or upload fails later in the workflow.
    print("EIS_CONTROLLER_THROUGHPUT_REPORT_JSON=" + json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    test_picorv32_rtl_benchmark()
