#!/usr/bin/env python3
"""Exercise APOLLO's pinned REPL directly; no model or API is needed."""
import argparse
import json
import subprocess
from pathlib import Path


def ask(repl_dir: Path, code: str) -> dict:
    request = {
        "cmd": code,
        "allTactics": False,
        "ast": False,
        "tactics": False,
        "premises": False,
    }
    proc = subprocess.run(
        ["lake", "exe", "repl"],
        cwd=repl_dir,
        input=json.dumps(request) + "\n\n",
        text=True,
        capture_output=True,
        timeout=90,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(
            f"REPL process failed ({proc.returncode})\nstdout:\n{proc.stdout}\nstderr:\n{proc.stderr}"
        )
    try:
        return json.loads(proc.stdout)
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"REPL did not return JSON: {proc.stdout!r}") from exc


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repl-dir", required=True, type=Path)
    args = parser.parse_args()
    repl_dir = args.repl_dir.resolve()

    # Keep the control proposition deliberately minimal. This is a REPL
    # protocol/completeness test, not an arithmetic benchmark.
    complete = ask(repl_dir, "theorem eis_repl_complete : True := by trivial")
    errors = [m for m in complete.get("messages", []) if m.get("severity") == "error"]
    if errors or complete.get("sorries"):
        raise SystemExit(f"G1 complete proof failed: {complete}")

    incomplete = ask(repl_dir, "theorem eis_repl_incomplete : True := by sorry")
    messages = incomplete.get("messages", [])
    has_sorry = bool(incomplete.get("sorries")) or any(
        "sorry" in str(m.get("data", "")).lower() for m in messages
    )
    if not has_sorry:
        raise SystemExit(f"G1 failed to detect the intentionally incomplete proof: {incomplete}")

    print(json.dumps({
        "gate": "G1",
        "status": "PASS",
        "complete_control": "PASS",
        "incomplete_control": "DETECTED",
        "incomplete_is_not_accepted": True,
    }, indent=2))


if __name__ == "__main__":
    main()
