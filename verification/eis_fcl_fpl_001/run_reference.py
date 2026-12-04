#!/usr/bin/env python3
"""Run the frozen EIS-FCL-FPL-001 numerical suite and emit JSON evidence.

PRNG: explicitly specified SplitMix64 (not Python's version-dependent random
module API). One output word supplies one binary64 uniform component.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterator

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from verification.eis_fcl_fpl_001.interference_reference import (  # noqa: E402
    ATOL,
    RTOL,
    compare,
)
SEED = 0xE15FC1F1001
SAMPLE_COUNT = 10_000
MASK64 = (1 << 64) - 1
DOMAIN_MAX = 1.0e6
PRNG_NAME = "SplitMix64"
PRNG_SPEC = "state += 0x9E3779B97F4A7C15 mod 2^64; standard SplitMix64 mix constants; output top 53 bits"


class SplitMix64:
    """Small, fully specified 64-bit generator for reproducible test vectors."""

    def __init__(self, seed: int) -> None:
        self.state = seed & MASK64

    def next_u64(self) -> int:
        self.state = (self.state + 0x9E3779B97F4A7C15) & MASK64
        z = self.state
        z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & MASK64
        z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & MASK64
        return (z ^ (z >> 31)) & MASK64

    def uniform_component(self) -> float:
        unit = (self.next_u64() >> 11) * (1.0 / (1 << 53))
        return (2.0 * unit - 1.0) * DOMAIN_MAX


EDGE_CASES = (
    ("both_zero", 0.0 + 0.0j, 0.0 + 0.0j),
    ("a_zero", 0.0 + 0.0j, 3.0 - 4.0j),
    ("b_zero", 3.0 - 4.0j, 0.0 + 0.0j),
    ("equal_real_fields", 2.0 + 0.0j, 2.0 + 0.0j),
    ("equal_complex_fields", 1.5 + 2.0j, 1.5 + 2.0j),
    ("opposite_phase_real", 2.0 + 0.0j, -2.0 + 0.0j),
    ("opposite_phase_complex", 1.5 + 2.0j, -1.5 - 2.0j),
    ("quadrature_phase", 1.0 + 0.0j, 0.0 + 1.0j),
    ("unequal_magnitudes", 0.25 - 0.5j, 7.0 + 3.0j),
    ("near_domain_positive", 1.0e6 + 1.0e6j, 1.0e6 - 1.0e6j),
    ("near_domain_negative", -1.0e6 - 1.0e6j, -1.0e6 + 1.0e6j),
    # Regressions captured from the first hosted binary64 run. These inputs
    # expose cancellation sensitivity without changing the frozen tolerance.
    (
        "cancellation_regression_04171",
        complex(887658.9453450057, -436685.54799366824),
        complex(-892413.5405573774, 439983.66367990547),
    ),
    (
        "cancellation_regression_05583",
        complex(919976.4507650834, -511711.92798952525),
        complex(-926002.0672695937, 521327.82625386585),
    ),
)


def randomized_cases() -> Iterator[tuple[complex, complex]]:
    generator = SplitMix64(SEED)
    for _ in range(SAMPLE_COUNT):
        a = complex(generator.uniform_component(), generator.uniform_component())
        b = complex(generator.uniform_component(), generator.uniform_component())
        yield a, b


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def case_record(name: str, a: complex, b: complex) -> dict:
    result = compare(a, b)
    return {
        "case_id": name,
        "input": {
            "a": [a.real, a.imag],
            "b": [b.real, b.imag],
        },
        "y_direct": result.y_direct,
        "y_decomposed": result.y_decomposed,
        "absolute_error": result.absolute_error,
        "relative_error": result.relative_error,
        "tolerance_limit": result.tolerance_limit,
        "passed": result.passed,
    }


def build_evidence() -> dict:
    cases = [
        case_record(name, a, b)
        for name, a, b in EDGE_CASES
    ]
    cases.extend(
        case_record(f"splitmix64_{index:05d}", a, b)
        for index, (a, b) in enumerate(randomized_cases())
    )
    failures = [case["case_id"] for case in cases if not case["passed"]]
    source_files = {
        "reference_module": ROOT / "verification/eis_fcl_fpl_001/interference_reference.py",
        "test_module": ROOT / "tests/eis_fcl_fpl_001/test_interference_reference.py",
        "runner": ROOT / "verification/eis_fcl_fpl_001/run_reference.py",
    }
    return {
        "evidence_schema": "EIS-COMPUTATIONAL-EVIDENCE-1.0",
        "artifact_id": "EIS-FCL-FPL-001-PYTHON-REFERENCE",
        "evidence_class": "computational",
        "contract": {
            "id": "EIS-FCL-FPL-001",
            "version": "1.0.0",
            "path": "docs/01-architecture/EIS-FCL-FPL-001/contract.md",
            "sha256_git_blob": "d67a23653433553832b934e8c40bfa934ec86e33",
        },
        "execution": {
            "started_at_utc": datetime.now(timezone.utc).isoformat(),
            "source_revision": os.environ.get("GITHUB_SHA", "not_available_outside_github_actions"),
            "python_version": platform.python_version(),
            "implementation": platform.python_implementation(),
            "platform": platform.platform(),
            "dependencies": "Python standard library only",
            "arithmetic": "IEEE-754 binary64 Python float",
            "source_sha256": {
                label: sha256_file(path)
                for label, path in source_files.items()
            },
        },
        "numeric_policy": {
            "max_abs_real_component": DOMAIN_MAX,
            "max_abs_imag_component": DOMAIN_MAX,
            "absolute_tolerance": ATOL,
            "relative_tolerance": RTOL,
            "acceptance": "absolute_error <= atol + rtol * abs(y_direct)",
            "zero_reference_relative_error": None,
        },
        "randomized_test_policy": {
            "algorithm": PRNG_NAME,
            "algorithm_specification": PRNG_SPEC,
            "seed_hex": hex(SEED),
            "seed_integer": SEED,
            "sample_count": SAMPLE_COUNT,
            "components_per_sample": 4,
            "mapping": "top 53 bits to [0,1), then affine map to [-1e6,1e6)",
        },
        "summary": {
            "edge_case_count": len(EDGE_CASES),
            "randomized_case_count": SAMPLE_COUNT,
            "total_case_count": len(cases),
            "passed_case_count": len(cases) - len(failures),
            "failed_case_count": len(failures),
            "failed_case_ids": failures,
            "disposition": "PASS" if not failures else "FAIL",
        },
        "cases": cases,
        "evidence_boundary": {
            "lean_proof": "separate evidence; not generated by this run",
            "physical_simulation": "not performed",
            "experimental_measurement": "not performed",
            "qualification_claim": False,
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--output",
        type=Path,
        default=ROOT / "evidence/EIS-FCL-FPL-001/python-reference-run.json",
    )
    args = parser.parse_args()

    report = build_evidence()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(report["summary"], indent=2, sort_keys=True))
    print(f"Evidence written to: {args.output}")
    return 0 if report["summary"]["disposition"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
