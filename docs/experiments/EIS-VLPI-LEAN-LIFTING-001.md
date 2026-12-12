# EIS-VLPI-LEAN-LIFTING-001 — Formal lifting for VLPI field operations

**Status:** Experimental proposal / first executable slice  
**Toolchain target:** Lean 4.36.0 + Mathlib v4.36.0  
**Python interaction candidate:** Oliver Dressler's `leanclient` 0.13.2  
**Related:** VLPI-PLATFORM-001, EIS-KKA-001, EIS-KIMINA-LEAN-INTEGRATION-001

## 1. Objective

Test whether Lean can serve as the formal lifting layer for VLPI design: translate a small, explicitly specified field operation into a mathematical model, prove its algebraic obligations, and expose the resulting declarations and diagnostics programmatically.

This is not a photonic layout generator, PDK checker, electromagnetic solver, or physical qualification flow.

## 2. First vertical slice

Use the scalar signed interference cross-term from EIS-KKA-001 as the first field-math primitive:

`cross(a,b) = 2 (a.re*b.re + a.im*b.im)`

The Lean model represents a complex field envelope by its real and imaginary coordinates. The first proof obligations are:

1. symmetry: `cross(a,b) = cross(b,a)`;
2. conjugation invariance: conjugating both inputs leaves the cross-term unchanged;
3. zero-input behavior: a zero input produces zero cross-term.

The coordinate model is an explicit mathematical abstraction. It does not establish a device transfer function, detector calibration, optical normalization, or a physical KKA implementation. The factor of two is retained to match the signed cross-term convention in EIS-KKA-001.

## 3. Role of leanclient and Kimina

**leanclient** is a Python wrapper around Lean's native Language Server Protocol (LSP). Its documented capabilities include diagnostics, goals, document symbols, hover, InfoTrees, and a multiprocessing pool with one Lean language-server client per worker. It is useful for interactive development, incremental inspection, source navigation, and parallel file-level analysis.

**Kimina Lean Server** is a different interface: a REST service built on Lean REPL workers, with server-side request parallelism and LRU reuse of imported contexts. It is better suited to batch theorem checking and proof-candidate verification.

They are complementary, not interchangeable. Neither tool chooses a physically valid VLPI topology or proves a foundry implementation.

## 4. Lifting / lowering boundary

- **Lifting:** express a field operation, RU contract, or transformation rule as a typed mathematical object and prove its stated invariants in Lean.
- **Lowering:** convert a proved abstract operation plus explicit implementation constraints into VLPI-IR / RU graph / constraint records for deterministic evaluation and later physical realization.
- **Conductor:** records source contract, toolchain, theorem results, constraints, provenance, and gate status.

A theorem about an abstract operation must never be promoted to a claim about a particular PIC, PDK, layout, or measured device without separate evidence.

## 5. Initial experiment

The isolated project under `experiments/EIS-VLPI-LEAN-LIFTING-001/` will:

1. pin Lean 4.36.0 and Mathlib v4.36.0;
2. formalize the three scalar cross-term obligations;
3. build with Lean in GitHub Actions;
4. install the pinned MIT-licensed `leanclient==0.13.2`;
5. query Lean LSP diagnostics and document symbols;
6. exercise two independent Lean source files through a two-worker `LeanClientPool`;
7. archive logs and a machine-readable result.

The first experiment does not require Kimina-Prover inference, a GPU, FlexCredits, a foundry PDK, Tidy3D, PhotonForge, or a GUI.

## 6. Acceptance criteria

- Exact Lean and Mathlib versions are recorded.
- `lake build` succeeds.
- The three named theorem declarations are present and kernel-checked.
- LSP diagnostics report no errors for the two source files.
- `leanclient` can retrieve document symbols for both files.
- The two-worker pool completes both file tasks and returns distinct file results.
- CI preserves logs and result JSON.

Passing these criteria demonstrates a working Lean/LSP development and inspection path for this small formal model. It does not demonstrate high-throughput server scalability, correctness of the full VLPI-IR, optical function, or physical qualification.

## 7. Evidence labels

- Lean theorem build: `FORMALLY_PROVED` for the exact abstract statements and source revision.
- LSP diagnostics / symbol extraction: `NUMERICALLY_TESTED` or software integration evidence, not mathematical proof.
- Physical interpretation and mapping: `ASSUMED` / `UNKNOWN` until separately supported.
- Any future simulation or measurement must be recorded under its own evidence class and provenance.

## 8. Guardrails

- Keep this experiment on its own branch.
- Do not modify existing VLPI, KKA, Physlib, or Kimina compatibility contracts.
- Do not generate or modify foundry-specific geometry.
- Do not treat LSP success as proof; the Lean kernel build is the proof check.
- Do not treat a proof of the coordinate model as proof of physical behavior.
- No model inference, training, paid compute, or PR/merge is authorized by this experiment.
