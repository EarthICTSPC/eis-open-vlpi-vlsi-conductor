#!/usr/bin/env python3
"""Validate EIS operational energy / CO2e reporting contract fixtures."""
from __future__ import annotations

import json
import math
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parent
SCHEMA_PATH = ROOT / "report.schema.json"
FIXTURE_PATH = ROOT / "example-illustrative.json"


def load(path: Path):
    with path.open(encoding="utf-8") as handle:
        return json.load(handle)


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def main() -> None:
    schema = load(SCHEMA_PATH)
    record = load(FIXTURE_PATH)
    Draft202012Validator.check_schema(schema)
    errors = sorted(
        Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(record),
        key=lambda error: list(error.absolute_path),
    )
    if errors:
        for error in errors:
            location = "/".join(str(part) for part in error.absolute_path) or "<root>"
            print(f"SCHEMA ERROR {location}: {error.message}")
        raise SystemExit(1)

    # Referential integrity checks.
    facilities = {item["facility_id"] for item in record["facilities"]}
    workloads = {item["workload_id"] for item in record["workloads"]}
    energy = {item["energy_record_id"]: item for item in record["energy_records"]}
    factors = {item["factor_id"]: item for item in record["emission_factors"]}
    evidence = {item["evidence_id"] for item in record["evidence"]}

    for item in record["energy_records"]:
        require(item["facility_id"] in facilities, f"Unknown facility: {item['facility_id']}")
        if item.get("workload_id") is not None:
            require(item["workload_id"] in workloads, f"Unknown workload: {item['workload_id']}")
        for ref in item["evidence_refs"]:
            require(ref in evidence, f"Unknown evidence reference: {ref}")

    for item in record["accepted_work_records"]:
        require(item["workload_id"] in workloads, f"Unknown accepted-work workload: {item['workload_id']}")
        require(item["accepted_count"] <= item["attempted_count"], "accepted_count exceeds attempted_count")
        if item.get("completed_count") is not None:
            require(item["accepted_count"] <= item["completed_count"], "accepted_count exceeds completed_count")
        for ref in item["evidence_refs"]:
            require(ref in evidence, f"Unknown accepted-work evidence reference: {ref}")

    for calculation in record.get("emissions_calculations", []):
        factor_id = calculation["emission_factor_id"]
        require(factor_id in factors, f"Unknown emission factor: {factor_id}")
        factor = factors[factor_id]
        source_energy = []
        for ref in calculation["energy_record_refs"]:
            require(ref in energy, f"Unknown energy record: {ref}")
            value = energy[ref]["energy_kwh"]
            require(value is not None, f"Cannot calculate emissions from unknown energy: {ref}")
            source_energy.append(value)
        expected = sum(source_energy) * factor["value_kgco2e_per_kwh"]
        require(
            math.isclose(expected, calculation["calculated_kgco2e"], rel_tol=1e-9, abs_tol=1e-9),
            f"Emissions calculation mismatch: expected {expected}, got {calculation['calculated_kgco2e']}",
        )

    # Direct Scope 1 activity records (e.g. fuel combustion or refrigerant leakage).
    for item in record.get("direct_emissions_records", []):
        require(item["facility_id"] in facilities, f"Unknown direct-emissions facility: {item['facility_id']}")
        require(
            math.isclose(
                item["activity_value"] * item["emission_factor_kgco2e_per_unit"],
                item["calculated_kgco2e"],
                rel_tol=1e-9,
                abs_tol=1e-9,
            ),
            f"Direct-emissions calculation mismatch: {item['direct_emissions_record_id']}",
        )
        require(item["factor_source_evidence_ref"] in evidence, "Unknown direct-emissions factor evidence")
        for ref in item["evidence_refs"]:
            require(ref in evidence, f"Unknown direct-emissions evidence reference: {ref}")

    # Test fixtures and assumptions must never masquerade as real inventory evidence.
    if any(factor["basis"] == "ILLUSTRATIVE_TEST_ONLY" for factor in record["emission_factors"]):
        require(
            record["record_status"] == "ILLUSTRATIVE_TEST_ONLY",
            "Illustrative emission factors require ILLUSTRATIVE_TEST_ONLY record status",
        )
    if record["record_status"] == "ILLUSTRATIVE_TEST_ONLY":
        require(
            "TEST ONLY" in (record.get("notes") or "").upper(),
            "Illustrative records must carry an explicit TEST ONLY note",
        )

    print("PASS: JSON Schema 2020-12 validation")
    print("PASS: facility/workload/evidence referential integrity")
    print("PASS: accepted-work count invariants")
    print("PASS: emissions arithmetic and factor linkage")
    print("PASS: illustrative-fixture anti-misrepresentation guard")


if __name__ == "__main__":
    main()
