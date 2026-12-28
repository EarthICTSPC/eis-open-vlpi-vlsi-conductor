# EIS-APOLLO-LEAN-PROOF-REPAIR-001

Version: 0.1.0  
Status: draft experiment; G1–G5 implemented as reproducible gates  
Isolation: standalone experiment directory and workflow; no changes to PhysLibAlpha, existing Conductor proof workflows, or the Lean Maker workspace.

## Purpose

Evaluate the upstream APOLLO proof-repair framework as an optional, replaceable specialist for Lean proof generation and repair. EIS does not adopt APOLLO as a trust authority or make it a required dependency.

Upstream:
- Repository: https://github.com/aziksh-ospanov/APOLLO
- Frozen revision: `b6d94e872d3efbeba321ac82d36ca330af5ebfe7`
- Frozen REPL submodule revision: `0d0e88de2e5d5bebe311d5009f9f4c0b53d4377d`
- Upstream license: MIT (license file is checked in G1)
- Upstream README specifies Linux, Python 3.10 and Lean 4.17.0; it uses a Git submodule for its Lean REPL.

The upstream `requirements.txt` is a Conda-export-style environment listing with CUDA/PyTorch packages, not a small, portable pip requirements file. The default G1–G3/G5 path deliberately does not install this heavyweight model environment.

## Gate plan

| Gate | Experiment | Default CI behavior | Acceptance |
|---|---|---|---|
| G1 | Reproduce APOLLO's pinned Lean REPL | Runs | Upstream and REPL revisions are exact; REPL builds; valid proof has no errors/sorries; incomplete proof is detected as incomplete |
| G2 | EIS baseline proof | Runs | Pinned Lean 4.17.0 package builds and the two baseline theorems compile |
| G3 | Deliberately false theorem | Runs | Lean rejects `(0 : Nat) = 1`; a compiler failure is the expected result, not a workflow failure |
| G4 | APOLLO model-assisted repair | Manual, isolated self-hosted GPU runner only | APOLLO repairs a deliberately broken proof; final proof independently rechecked by Lean; no sorry; receipt preserved |
| G5 | Proof hygiene and axiom audit | Runs | No `sorry`/`admit` in EIS proof sources; Lean axiom output for baseline theorems contains no non-standard axioms |

## G1 details and an important distinction

APOLLO's published REPL smoke example intentionally sends a theorem containing `sorry`. The REPL may report `pass: true` because there are no elaboration errors while also reporting `complete: false`. Those values are not equivalent.

This experiment tests both:
1. a complete, valid theorem: no errors and no remaining sorries;
2. an intentionally incomplete theorem: Lean REPL reports a remaining sorry.

A REPL transport/elaboration pass is not accepted as a completed proof.

## G4 resource boundary

G4 is not run on ordinary GitHub-hosted PR runners. APOLLO's example model configuration targets `AI-MO/Kimina-Prover-Preview-Distill-7B` and the upstream stack expects a Linux/Python 3.10 model-serving environment with substantial ML dependencies and model weights. The G4 workflow therefore requires a separately provisioned self-hosted runner labelled `apollo-gpu`, with APOLLO's documented dependencies and model already available. No model download, paid API, credential, or GPU provisioning is initiated by this PR.

The manual job uses the upstream Kimina configuration as a reproducibility starting point. A missing model, unavailable weights, or unsupported environment is BLOCKED/failed evidence—not a proof-repair PASS.

## G5 proof hygiene

The EIS source scan is a policy guard, not a substitute for Lean. The axiom report is produced by Lean itself for the baseline declarations. This experiment permits only Lean's standard foundational axioms:
`propext`, `Classical.choice`, and `Quot.sound`.
The current elementary proofs are expected to use none.

The deliberate false theorem is a negative control and is excluded from the source proof-completeness inventory; it must fail compilation in G3.

## Evidence and limits

The default workflow emits logs and a machine-readable evidence record containing the source revision, frozen APOLLO revision, REPL submodule revision, toolchain, and gate outcomes. G4 emits a separate repair artifact only when manually enabled.

This experiment does not establish:
- compatibility with EIS Lean 4.36.0;
- performance or energy efficiency;
- correctness of PhysLibAlpha or Conductor proofs;
- correctness of any photonic device, PDK, netlist, layout, or fabricated PIC;
- that APOLLO's output is trustworthy without independent Lean checking and source/axiom review.

## Reproduction

From this directory, with Lean 4.17.0 installed:

```bash
lake update
lake build
lake env lean AxiomAudit.lean
```

The full G1–G3/G5 workflow is `.github/workflows/eis-apollo-lean-proof-repair-001.yml`. G4 is a manual workflow-dispatch option and is intentionally isolated from ordinary PR CI.
