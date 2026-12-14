# EIS-CONDUCTOR-COMPLEXITY-001
## Governing architectural principle: the Conductor absorbs complexity

- **Status:** Accepted architectural principle; implementation is incremental.
- **Date:** 2026-12-13
- **Scope:** EIS VLPI/VLSI design, verification, toolchain, AI-agent and evidence workflows.
- **Decision authority:** EIS founder approval recorded 2026-12-13.

## Decision

**Make complexity something the Conductor absorbs—not something Art has to manage manually.**

EIS will use mathematical abstractions, formal contracts, deterministic lowering, AI-assisted exploration and independent validation to make VLPI design tractable. The Conductor is the governing system that coordinates these capabilities and preserves their provenance.

The objective is not to eliminate complexity from photonic computing. It is to contain, structure and progressively reduce the complexity exposed to the human designer.

## Architectural model

1. **Design intent** — computation, accuracy, latency, energy, bandwidth, operating conditions and manufacturing constraints.
2. **Mathematical abstractions** — complex amplitudes, phase, interference, transfer functions, couplers, interferometers, matrix operations, error and resource bounds.
3. **Formal contracts and proofs** — Lean specifications and proofs for mathematical obligations; explicit assumptions for claims not yet proved.
4. **Deterministic lowering** — validated transformations from abstractions to virtual netlists, component parameters, layouts, PDK-specific representations and fabrication handoff.
5. **Independent validation and evidence** — unit/property tests, CI, numerical analysis, DRC/LVS, simulation, calibrated measurement and physical qualification.

AI models and agents may assist at every layer. They may propose abstractions, generate candidate implementations and proof attempts, explore alternatives, find counterexamples, explain failures and review evidence. They do not certify their own outputs or replace the governing contracts and validators.

## Governing invariants

- **One source of truth:** versioned contracts, tool configurations, experiment manifests and evidence live in the repository.
- **Explicit provenance:** distinguish source-reported, assumed, derived, formally proved, software-tested, simulated, measured and physically qualified results.
- **No authority by assertion:** an LLM response, successful tool invocation or solver completion is not proof of correctness or physical validity.
- **Correctness-preserving transformations:** each lowering stage declares its inputs, outputs, assumptions, invariants and validation obligations.
- **Composable abstractions:** prefer small, independently specified components with explicit interfaces over monolithic device- or workload-specific proofs.
- **Reproducibility:** pin tool versions and dependencies; record source revisions, parameters, seeds, commands, costs and artifacts.
- **Fail visibly:** missing evidence, unsupported parameters, failed checks and unresolved assumptions remain explicit; do not silently substitute defaults.
- **Human authority remains clear:** the human sets goals, approves consequential trade-offs and spending, and accepts releases. The Conductor handles routine orchestration and evidence bookkeeping.

## Complexity absorption policy

A new abstraction, agent, MCP server, model, EDA tool, PDK integration or workflow is admitted only when its proposed contribution is stated and testable.

For each candidate capability, record:

- the specific job and design stage it serves;
- its declared inputs, outputs and interface contract;
- version, dependencies, permissions and operating environment;
- expected reduction in human effort, design uncertainty or execution cost;
- failure modes, fallback behavior and recovery path;
- validation method and evidence artifact;
- runtime, compute, licensing and financial cost;
- owner and maintenance burden.

Prefer reuse and composition over introducing another tool. Reject or defer capabilities whose operational burden exceeds their demonstrated value. Do not add orchestration layers merely to orchestrate other orchestration layers.

## Human-facing operating rule

The Conductor should present the human with decisions that genuinely require human judgment:

- design objectives and trade-offs;
- unresolved assumptions or conflicting evidence;
- resource, licensing or paid-compute authorization;
- acceptance of risk and release/qualification decisions.

Routine work—dependency resolution, job scheduling, tool invocation, artifact collection, provenance capture, regression checking and status reporting—should be automated where safe and reproducible.

The system must never conceal uncertainty behind a green dashboard. Every status must identify what was actually checked and what remains unestablished.

## Incremental implementation sequence

1. **One component:** prove and test a small mathematical photonic component (initially the balanced 50/50 coupler) and preserve its assumptions and provenance.
2. **Composition:** compose verified components and test interface compatibility and invariant preservation.
3. **Contract boundary:** compile and validate the VLPI contract independently before connecting it to a larger end-to-end witness.
4. **Deterministic lowering:** generate a candidate virtual netlist and layout from the contract without GUI-dependent manual steps.
5. **Independent checks:** run applicable numerical, package, PDK, DRC/LVS and simulation checks, each with explicit evidence.
6. **Physical correlation:** compare simulations with calibrated measurements before making physical performance or qualification claims.
7. **Scale the Conductor:** add concurrency, agents and tool integrations only when measured workload or demonstrated capability requires them.

Each stage has its own acceptance criteria. Passing one stage does not imply that later stages have passed.

## Resource strategy

Use AI to increase exploration and engineering throughput, but concentrate scarce human specialist time on the boundaries AI cannot independently validate:

- photonics expertise for physical models, device behavior and measurement interpretation;
- Lean/formal-methods expertise for proof architecture and mathematical interfaces;
- EDA/software integration expertise for deterministic lowering, PDK integration and verification;
- fabrication and measurement partners when the design is ready for physical correlation.

Prefer small, targeted engagements and reproducible experiments. Paid simulation, licensing and fabrication expenditure remain behind explicit evidence, budget and authorization gates.

## Non-goals

This decision does not assert that VLPI is already solved, that the present Conductor implements every layer, or that formal proofs establish manufacturability or measured performance. It does not authorize any paid service or physical run. It does not require a particular LLM vendor or model.

## Acceptance test for this principle

The principle is being implemented when a new VLPI task can be expressed as design intent and contracts; the Conductor can select and invoke governed tools; intermediate outputs are reproducible and traceable; failures are surfaced with actionable evidence; and the human is asked to decide only matters requiring human authority.

**Success is not maximum automation. Success is useful, verified photonic computation with less complexity imposed on the human.**
