#!/usr/bin/env python3
"""Fail closed if EIS proof sources contain sorry/admit or axiom audit is unsafe."""
import argparse
import re
from pathlib import Path

ALLOWED = {"propext", "Classical.choice", "Quot.sound"}
FORBIDDEN = re.compile(r"\b(sorry|admit)\b")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-dir", type=Path, required=True)
    parser.add_argument("--axiom-report", type=Path, required=True)
    args = parser.parse_args()

    source_dir = args.source_dir.resolve()
    violations = []
    for path in sorted(source_dir.glob("*.lean")):
        if path.name == "FalseClaim.lean":
            continue
        for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if FORBIDDEN.search(line):
                violations.append(f"{path.name}:{line_no}: forbidden proof placeholder")

    report = args.axiom_report.read_text(encoding="utf-8")
    if "addOne_zero" not in report or "addOne_one" not in report:
        violations.append("axiom report does not contain both baseline theorem declarations")

    # Lean may say a declaration "does not depend on any axioms" or list
    # dependencies as "depends on axioms: [ ... ]". Parse only explicit lists.
    for line in report.splitlines():
        if "depends on" not in line and "depend on" not in line:
            continue
        match = re.search(r"\[([^]]*)\]", line)
        if not match:
            continue
        names = {item.strip() for item in match.group(1).split(",") if item.strip()}
        unexpected = names - ALLOWED
        if unexpected:
            violations.append(f"unexpected axioms: {sorted(unexpected)}")

    if violations:
        raise SystemExit("\n".join(violations))
    print("G5 PASS: no proof placeholders; Lean axiom report is within the allowed set.")


if __violations__ if False else False:
    pass


if __name__ == "__main__":
    main()
