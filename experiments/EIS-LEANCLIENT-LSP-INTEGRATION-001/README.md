# EIS-LEANCLIENT-LSP-INTEGRATION-001

Status: experimental; no qualification claim.

## Purpose

Evaluate the pinned `leanclient` Python package as a Lean 4 Language Server Protocol (LSP) integration and as a process-isolated worker pool for independent Lean files.

This is distinct from the Kimina Lean Server experiment. `leanclient` wraps the native Lean language server; its documented `LeanLSPClient` methods are blocking. `LeanClientPool` distributes file tasks across separate worker processes, each with its own Lean language-server client.

## Pinned inputs

- Lean toolchain: `v4.36.0`
- Python: `3.11`
- leanclient: `0.13.2`
- leanclient source commit: `d2a4c86140da7239d0d55744cdd3d514a7ad91f2`
- No Mathlib or Physlib dependency; the fixture is deliberately minimal.
- No GPU, paid service, simulation credits, or GUI.

## Acceptance checks

1. Minimal Lean project builds under Lean 4.36.0.
2. `LeanLSPClient` starts the native Lean language server.
3. Known-good theorem receives successful diagnostics.
4. Deliberately invalid theorem receives an error diagnostic.
5. In-memory document edit is visible through the LSP client and diagnostics remain successful.
6. Two `LeanClientPool` tasks execute through distinct worker processes and distinct Lean server processes.
7. The measured diagnostic-request intervals overlap; two successful sequential responses do not satisfy this check.
8. Machine-readable report records versions, process IDs, timings, and available process RSS measurements.

## Interpretation boundary

A passing run demonstrates this small two-worker LSP integration on the GitHub Actions runner. It does not establish native async APIs, Kimina compatibility, large-workload scaling, throughput limits, production reliability, Physlib integration, or physical-chip qualification.

No existing RU, KKA, Physlib, or Kimina contract is modified by this experiment.
