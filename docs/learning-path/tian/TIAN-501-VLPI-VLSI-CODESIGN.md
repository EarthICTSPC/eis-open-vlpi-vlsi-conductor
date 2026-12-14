# Tian 501 — Postgraduate Co-design: VLPI–VLSI

**Level:** postgraduate / research engineering  
**Central question:** How do we co-design photonic computation and electronic I/O as one correct-by-construction, verifiable system?

## Learning objectives

1. Define the VLPI–VLSI boundary as an explicit interface contract.
2. Separate photonic compute from electronic control without treating either as an isolated subsystem.
3. Formalize mathematical obligations before implementation.
4. Lower contracts deterministically into netlists, constraints, and physical-design artifacts.
5. Govern tools, agents, PDKs, simulations, and evidence through a common Conductor.
6. Define what constitutes simulation, measurement, and qualification.

## 1. The co-design premise

EIS treats VLSI as the electronic I/O and control plane and VLPI as the photonic computation and information-movement substrate. This is an architectural division of responsibility, not a claim that the boundary is simple. Electrical drivers, DACs, ADCs, detectors, memory, clocking, thermal control, packaging, and optical routing all affect system behavior.

The product is the electron–photonic interface: the boundary where electrical state and optical state are encoded, transformed, controlled, and observed.

## 2. Contract-first interface

A VLPI–VLSI transaction contract should specify:
- data types, shapes, and numerical interpretation;
- field encoding, amplitude and phase conventions;
- clocking, timing, synchronization, and handshake;
- control and reconfiguration semantics;
- optical and electrical port identities;
- precision, error, and calibration budgets;
- reset, fault, timeout, and recovery behavior;
- power and energy accounting boundary;
- provenance and evidence requirements.

A contract is not a diagram. It is an executable and reviewable statement of obligations at the interface.

## 3. Formal lifting and deterministic lowering

The EIS development sequence is:

**Intent → mathematical model → formal proof → deterministic lowering → independent validation → physical evidence.**

- Intent captures the workload and system objective.
- Mathematical abstractions make assumptions and transformations explicit.
- Lean contracts and proofs establish stated logical properties.
- Deterministic lowering produces constrained netlists and implementation handoffs.
- Independent validators check the lowered artifacts.
- Simulation and measurement provide evidence about physical behavior.

A proof does not validate the lowering implementation unless the refinement relationship is itself established. A successful layout export does not prove physical correctness.

## 4. Conductor-governed toolchain

The Conductor should govern not only the candidate design but also the tools that create and validate it. Every agent, MCP server, compiler, PDK adapter, simulator, layout generator, and validator needs a declared capability record:

- purpose and allowed stage;
- version, dependencies, and environment;
- input/output schema;
- permissions and data access;
- execution authority;
- cost and resource requirements;
- failure modes and fallback;
- validation method and evidence;
- owner and maintenance status.

Listing a capability does not grant it permission to execute. Paid compute requires explicit approval. An agent must not certify its own output.

## 5. Headless, reproducible physical design

The intended workflow is CI-first and headless:
1. select an admitted technology and PDK adapter;
2. compile the formal contracts;
3. lower to a virtual netlist and physical constraints;
4. generate a candidate layout;
5. run independent DRC/LVS and interface checks where supported;
6. record all source revisions, tool versions, logs, and artifacts;
7. gate expensive simulation behind evidence and accounting review;
8. compare simulation with physical measurements when available.

A GUI may be useful for inspection, but it is not the source of truth and must not be a prerequisite for correct-by-construction generation.

## 6. Research and qualification gates

A useful staged programme is:

- **G0 — environment:** pinned toolchain and reproducible project setup.
- **G1 — core formal model:** compile and prove the mathematical core.
- **G2 — interface contract:** compile the supplied interface contract unchanged.
- **G3 — deterministic implementation:** known-answer tests and refinement checks.
- **G4 — numerical validation:** independent tests over defined input ranges.
- **G5 — simulation calibration:** only after evidence, cost, and authorization gates.
- **G6 — physical correlation:** compare predictions with measurements.
- **Qualification:** only against explicit acceptance criteria and sufficient evidence.

These labels describe a proposed staged discipline; passing one gate does not imply passing the next.

## 7. Capstone research project

Design one VLPI–VLSI interface transaction for a balanced-interference compute primitive.

Deliver:
1. a workload and interface specification;
2. a mathematical model with explicit conventions;
3. Lean theorems for the stated invariants;
4. deterministic lowering and known-answer fixtures;
5. an independently validated virtual netlist;
6. a headless layout export and DRC/LVS report, where the admitted toolchain supports them;
7. an evidence manifest;
8. a plan for simulation and physical measurement, with cost and authorization gates.

The capstone is complete as a formal/software project only when the relevant software and proof gates pass. Physical qualification requires physical evidence.

## Governing principle

**Make complexity something the Conductor absorbs—not something the human has to manage manually.** The human retains authority over goals, unresolved assumptions, risk, resource commitments, and release or qualification decisions.
