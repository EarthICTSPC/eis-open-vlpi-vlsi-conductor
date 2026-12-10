"""Tests for deterministic and evidence-preserving constraint lowering."""

from __future__ import annotations

import sys
from pathlib import Path

import yaml

from lower_constraints import lower


ROOT = Path(__file__).resolve().parent


def main() -> None:
    source = yaml.safe_load((ROOT / "constraints.yaml").read_text())
    first = lower(source)
    second = lower(source)
    assert first == second, "Lowering must be deterministic"
    assert first["lowering_policy"]["invented_values"] is False
    assert first["profile_status"] == "EXPERIMENTAL_NOT_FOUNDRY_QUALIFIED"

    constraints = {item["id"]: item for item in first["hard_constraints"]}
    assert constraints["waveguide_width"]["value"] == "0.45"
    assert constraints["waveguide_width"]["evidence"] == "ASSUMED"
    assert constraints["waveguide_width"]["lowering_status"] == "CONSTRUCTION_INPUT_ONLY"
    assert constraints["minimum_bend_radius"]["lowering_status"] == "NOT_ENFORCED_BY_INITIAL_BACKEND"
    assert constraints["minimum_waveguide_spacing"]["lowering_status"] == "NOT_ENFORCED_BY_INITIAL_BACKEND"

    invalid = dict(source)
    invalid["hard_constraints"] = [
        item for item in source["hard_constraints"] if item["id"] != "waveguide_width"
    ]
    try:
        lower(invalid)
    except ValueError:
        pass
    else:
        raise AssertionError("Missing hard constraint should be rejected")

    print("CONSTRAINT_LOWERING_TESTS_PASS")


if __name__ == "__main__":
    main()
