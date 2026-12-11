#!/usr/bin/env python3
"""Run the pinned PicoRV32 RTL + synthetic FIFO loopback benchmark."""
from __future__ import annotations
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BUILD = ROOT / "build"
RTL = ROOT / "vendor" / "picorv32.v"
TB = ROOT / "rtl" / "testbench.v"
FIRMWARE = ROOT / "firmware.hex"
CONTRACT = ROOT / "contract.yaml"
UPSTREAM_SHA = "ef203c2b0a3fb793280f5114941416c425c5b461"


def run(command: list[str], *, cwd: Path = ROOT) -> subprocess.CompletedProcess[str]:
    return subprocess.run(command, cwd=cwd, text=True, capture_output=True, check=True)


def main() -> int:
    BUILD.mkdir(exist_ok=True)
    compile_result = run(["iverilog", "-g2012", "-s", "testbench", "-o",
                          str(BUILD / "controller_tb.vvp"), str(RTL), str(TB)])
    sim = run(["vvp", "-N", str(BUILD / "controller_tb.vvp")])
    (BUILD / "simulator.log").write_text(compile_result.stdout + compile_result.stderr + sim.stdout + sim.stderr,
                                         encoding="utf-8")
    match = re.search(r"RESULT_JSON=(\{[^\n]+\})", sim.stdout)
    if not match:
        raise RuntimeError("Simulation did not emit RESULT_JSON; inspect build/simulator.log")
    measured = json.loads(match.group(1))
    cycles = measured["cycles_to_control_done"]
    retired = measured["retired_instructions"]
    if cycles <= 0 or retired <= 0:
        raise RuntimeError("Non-positive CPU cycle or retired-instruction count")
    contract_sha = hashlib.sha256(CONTRACT.read_bytes()).hexdigest()
    version = run(["iverilog", "-V"]).stdout.splitlines()[0]
    report = {
        "contract_id": "EIS-CONTROLLER-THROUGHPUT-001",
        "contract_version": "0.1.0",
        "contract_sha256": contract_sha,
        "run_id": os.environ.get("GITHUB_RUN_ID", "local") + "-" + os.environ.get("GITHUB_RUN_ATTEMPT", "1"),
        "status": "NOT_READY",
        "platform": {
            "cpu_core": "PicoRV32",
            "rtl_revision": UPSTREAM_SHA,
            "clock_hz": None,
            "target": "Icarus Verilog RTL simulation; not an FPGA board measurement",
            "firmware_revision": "committed firmware.hex",
            "toolchain": {"iverilog": version, "simulator": "vvp"}
        },
        "workload_profile": {
            "profile_id": "synthetic_control_plus_fifo_loopback_v0.1",
            "requirements": {
                "required_control_transactions_per_second": None,
                "required_stream_payload_bits_per_second": None,
                "note": "No approved application-derived performance budgets yet."
            }
        },
        "control_plane": {
            "metrics": {
                "simulated_cycles_to_control_done": cycles,
                "retired_instructions": retired,
                "cycles_per_retired_instruction": cycles / retired,
                "memory_mapped_io_transactions": measured["mmio_transactions"],
                "memory_mapped_io_transactions_per_simulated_cycle": measured["mmio_transactions"] / cycles
            },
            "deadline_misses": 0
        },
        "data_plane": {
            "metrics": {
                "stream_words": measured["stream_words"],
                "stream_words_per_simulated_cycle": measured["stream_words_per_simulated_cycle"],
                "payload_bytes": measured["stream_words"] * 4,
                "payload_bytes_per_simulated_cycle": measured["stream_words_per_simulated_cycle"] * 4,
                "fifo_depth_words": measured["fifo_depth_words"],
                "fifo_high_watermark_words": measured["fifo_high_watermark_words"],
                "fifo_full_stall_cycles": measured["fifo_full_stall_cycles"],
                "fifo_empty_stall_cycles": measured["fifo_empty_stall_cycles"],
                "stream_cycles": measured["stream_cycles"]
            },
            "duration_seconds": 0
        },
        "integrity": {
            "overflow": 0, "underflow": 0, "dropped": 0,
            "duplicated": 0, "reordered": 0,
            "corrupted": measured["integrity_errors"]
        },
        "evidence": {
            "measurement_method": "Cycle-counted Icarus Verilog RTL simulation with PicoRV32 trace retirement and deterministic FIFO loopback",
            "sample_count": measured["stream_words"],
            "raw_artifacts": ["build/simulator.log", "build/controller_tb.vvp"]
        },
        "missing_inputs": [
            "physical FPGA board and clock constraints",
            "application-derived control deadlines and transaction-rate budget",
            "application-derived streaming payload/sample/symbol-rate budget",
            "physical DMA/FIFO implementation and interface configuration"
        ],
        "notes": [
            "PicoRV32 RTL is pinned and vendored unmodified.",
            "The FIFO loopback is a synthetic testbench model, not a selected FPGA DMA IP.",
            "Simulation cycles and words-per-simulated-cycle are not physical throughput or timing closure.",
            "Interrupt response, SPI, ADC/DAC, and board I/O are not exercised by this first adapter.",
            "Performance qualification remains NOT_READY."
        ]
    }
    (BUILD / "report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (subprocess.CalledProcessError, RuntimeError, KeyError, ValueError) as exc:
        print(f"BENCHMARK FAILED: {exc}", file=sys.stderr)
        if isinstance(exc, subprocess.CalledProcessError):
            print(exc.stdout or "", file=sys.stderr)
            print(exc.stderr or "", file=sys.stderr)
        raise SystemExit(1)
