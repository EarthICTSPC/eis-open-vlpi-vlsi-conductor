# EIS Lean Workspace 001 — first kernel-checked exercise

**Purpose:** compile a tiny Lean library with the official `leanprover/lean-action` GitHub Action, then separately observe an evaluation result.

## Pinned environment

- Lean toolchain: `leanprover/lean4:v4.36.0`
- Action: `leanprover/lean-action` at commit `ba3fdfe5c4476c925da13bf11a005ddb47e47aee` (release v1.7.1)
- No Mathlib dependency; no Docker, secrets, external service, or paid tool.

## Local-equivalent commands

Run from this directory with elan/Lake installed:

```bash
lake build
lake env lean --run Observe.lean
```

The first command builds the default Lean library target. The second imports that library and evaluates `addOne 41`, expected to print `42`.

## What a PASS means

A successful `lake build` means Lean elaborated and kernel-checked the declarations included in the build. It does not prove that the specification is useful, that the theorem states the intended property, or that a physical design is correct.

The observation is deliberately separate from the library source. It is not the proof gate.

## Evidence

The workflow writes `evidence/lean-status.json` and uploads it even when the build fails. Empty action output fields mean the corresponding feature did not run; they must not be converted to PASS.

This is a synthetic Maker exercise, not evidence for the EIS PhysLibAlpha project, PR #181 live integration, or any photonic hardware claim.
