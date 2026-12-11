#!/usr/bin/env python3
"""Fail-closed structural validator for EIS-CONTROLLER-THROUGHPUT-001."""
from pathlib import Path
import sys
import yaml

ROOT = Path(__file__).resolve().parent
CONTRACT = ROOT / "contract.yaml"
PROFILE = ROOT / "workload_profile_sst2.yaml"

def main() -> int:
    data = yaml.safe_load(CONTRACT.read_text(encoding="utf-8"))
    assert data["schema_version"] == "eis.controller-throughput.v0.1"
    assert data["contract_id"] == "EIS-CONTROLLER-THROUGHPUT-001"
    assert data["qualification_status"] == "NOT_READY"
    assert data["architecture"]["supervisory_cpu"]["candidate"] == "PicoRV32"
    assert data["architecture"]["supervisory_cpu"]["selection_status"] == "PINNED_RTL_SIMULATION_TARGET; FPGA_BOARD_NOT_SELECTED"
    assert data["architecture"]["supervisory_cpu"]["rtl_revision"] == "ef203c2b0a3fb793280f5114941416c425c5b461"
    assert data["architecture"]["supervisory_cpu"]["simulation_engine"] == "Icarus Verilog"
    assert data["architecture"]["data_plane"]["implementation"] == "SYNTHETIC_TESTBENCH_FIFO_LOOPBACK_NOT_FPGA_DMA_IP"
    assert data["architecture"]["cpu_in_per_sample_path"] is False
    assert data["workload_references"][-1]["symbol_rate_baud"] == 5_000_000_000
    assert data["workload_references"][-1]["status"] == "SIGNAL_PATH_REFERENCE_ONLY"
    assert data["measurement_requirements"]["theoretical_rate_is_measurement"] is False
    assert data["measurement_requirements"]["mips_alone_is_acceptance"] is False
    assert data["resource_policy"]["paid_simulation_authorized"] is False
    assert data["resource_policy"]["flexcredits_authorized"] == 0
    assert data["data_plane_requirements"]["minimum_independent_runs"] >= 3

    # SST-2 is selected at the task-definition level. Keep model/runtime
    # choices and derived performance budgets unresolved until explicitly reviewed.
    sst2 = next(item for item in data["workload_references"] if item["id"] == "EIS_SST2_TEXT_KKA")
    assert sst2["status"] == "SELECTED_WORKLOAD_SEMANTICS_FROZEN_EXECUTION_PROFILE_PENDING"
    assert sst2["profile"] == "workload_profile_sst2.yaml"
    profile = yaml.safe_load(PROFILE.read_text(encoding="utf-8"))
    assert profile["profile_id"] == "EIS-SST2-CONTROLLER-WORKLOAD-001"
    assert profile["status"] == "WORKLOAD_SEMANTICS_SELECTED_EXECUTION_PROFILE_INCOMPLETE"
    assert profile["task"]["task_type"] == "single-sentence binary classification"
    assert profile["task"]["labels"] == {"0": "negative", "1": "positive"}
    assert profile["dataset"]["split_counts"] == {
        "train": 67349, "validation": 872, "test": 1821
    }
    assert profile["dataset"]["initial_labeled_evaluation_split"] == "validation"
    assert profile["execution"]["correctness"]["required_prediction_count"] == 872
    assert profile["execution"]["correctness"]["accuracy_threshold"] is None
    assert profile["dataset"]["source_revision"] is None
    assert profile["execution"]["model_architecture"] is None
    assert profile["controller_requirements"]["required_control_transactions_per_second"] is None
    assert profile["streaming_requirements"]["required_payload_bits_per_second"] is None

    # Unresolved numerical requirements must remain explicit nulls until supplied
    # by an approved platform/workload profile.
    required_unresolved = [
        data["architecture"]["supervisory_cpu"]["clock_hz"],
        data["architecture"]["platform"]["fpga_or_asic"],
        data["control_plane_requirements"]["required_transactions_per_second"],
        data["control_plane_requirements"]["max_p99_latency_us"],
        data["control_plane_requirements"]["max_worst_case_latency_us"],
        data["control_plane_requirements"]["max_control_loop_jitter_us"],
        data["data_plane_requirements"]["required_payload_bits_per_second"],
        data["data_plane_requirements"]["sustained_duration_seconds"],
    ]
    assert all(value is None for value in required_unresolved), (
        "Unapproved performance assumptions detected; keep these fields null "
        "or introduce an explicitly reviewed platform/workload profile."
    )
    print("SST-2 workload profile structure: PASS (execution and budgets remain unresolved)")
    print("EIS-CONTROLLER-THROUGHPUT-001 contract structure: PASS")
    print("Performance qualification: NOT_READY (platform/workload budgets unresolved)")
    return 0

if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (AssertionError, KeyError, TypeError, yaml.YAMLError) as exc:
        print(f"CONTRACT VALIDATION FAILED: {exc}", file=sys.stderr)
        raise SystemExit(1)
