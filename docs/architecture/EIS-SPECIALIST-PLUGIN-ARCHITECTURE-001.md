# EIS-SPECIALIST-PLUGIN-ARCHITECTURE-001 — Open Engineering Specialist Ecosystem

**Status:** DRAFT / RESEARCH ONLY / NOT APPROVED FOR IMPLEMENTATION  
**Owner:** Earth ICT, SPC (EIS)  
**Target:** provider-neutral specialist package architecture, with Claude plugin compatibility as one distribution target  
**First specialist:** Tian KKA G0 Software-Gate Specialist (read-only)  
**Related:** EIS-KKA-001; EIS-REBOOT-001; EIS-TIAN-KKA-PARALLEL-FABRIC-RESEARCH-001 (research branch); EIS Conductor

## 1. Purpose

Specify a portable, auditable architecture for domain-specialist AI packages that can operate across compatible agent runtimes (Claude, ChatGPT, Codex, and other MCP-capable clients) without making any model or vendor the source of truth.

The first package is a **read-only Tian KKA G0 Software-Gate Specialist**. Its job is to help establish whether the exact KKA operator proposed for a target workload preserves useful attention behaviour well enough to justify subsequent photonic-device engineering.

This is a research specification. It does not authorize simulation spend, cloud credits, PDK access, layout edits, hardware selection, foundry engagement, fabrication, PR merge, or a Conductor verdict.

## 2. Architecture principle

**The specialist is a portable capability package; the agent runtime is replaceable; the repository is the source of truth; Conductor governs authority; evidence establishes the result.**

A specialist is not merely a prompt or a branded chatbot. It is a versioned package containing:
- domain skills and source navigation;
- task contracts and explicit input/output schemas;
- read-only tool interfaces (where available);
- reproducible reference fixtures and tests;
- evidence and provenance requirements;
- explicit permission boundaries and prohibited actions;
- provider-specific packaging adapters, kept outside the canonical technical content.

The same specialist capability should be usable by more than one model/runtime. Vendor plugin formats are adapters, not canonical architecture.

## 3. Interoperability example: FlexCompute

FlexCompute is a concrete example of a specialist capability distributed through multiple integration forms. Its public ecosystem describes FlexAgent/MCP and plugin integrations for photonic engineering workflows, including Tidy3D and PhotonForge. Depending on the product and integration, these packages can provide domain skills, documentation access, MCP tools, code assistance, simulation workflow support, and GUI-oriented interaction.

Useful public references:
- FlexCompute plugin marketplace: https://github.com/flexcompute/plugin-marketplace
- FlexCompute AI / FlexAgent: https://www.flexcompute.com/ai/
- Tidy3D agent/plugin documentation: https://docs.flexcompute.com/projects/tidy3d/en/latest/
- PhotonForge documentation: https://docs.flexcompute.com/projects/photonforge/en/latest/

EIS should learn from the **separation of specialist knowledge, tool interfaces, and runtime integration**, not copy a vendor-specific implementation or assume all listed features are available in every runtime.

A plugin is not itself the agent, and a plugin does not automatically include the simulation engine, licensed data, cloud compute entitlement, or authority to spend. The connected tool/service and its permissions remain distinct. Any paid execution must be separately authorized by EIS.

## 4. Reference architecture

### 4.1 Layers

1. **Canonical EIS repository** — versioned technical content, task definitions, reference implementations, fixtures, evidence records and change history.
2. **Specialist package** — skills, task router, source map, schemas, tests, and read-only tool declarations.
3. **Runtime adapter** — Claude plugin, MCP client configuration, ChatGPT app/plugin integration, Codex skill/plugin, or another compatible host format.
4. **Tool services** — GitHub, Lean toolchain, local numerical runner, and later explicitly authorized EDA/simulation services.
5. **Conductor** — task assignment, permission enforcement, evidence validation, replay, provenance, and ACCEPT / REJECT / INCONCLUSIVE verdicts.

The specialist may explain evidence and identify gaps. It may not self-certify, override Conductor, infer unrun tests, or promote assumptions to measured facts.

### 4.2 Initial read-only capability

The first specialist may:
- read the canonical EIS repository and pinned source documents;
- identify the exact KKA operator and report unresolved definitions;
- run or inspect repository-contained software-only G0 fixtures where the execution path is explicitly read-only and non-billable;
- compare outputs against frozen baselines;
- prepare Lean 4 proof candidates and numerical test proposals;
- produce a structured review report with source links, hashes, assumptions, and unresolved questions.

It may not:
- write to the canonical branch or alter repository files;
- dispatch other agents or request credentials;
- run paid cloud simulations or consume credits;
- access or upload proprietary PDK/foundry material;
- create/modify layouts, netlists, or fabrication outputs;
- claim a physical result from mathematical or software evidence;
- issue a Conductor verdict.

## 5. First specialist: Tian KKA G0 Software-Gate Specialist

### 5.1 Decision question

Does the **exactly specified** KKA computation preserve useful attention behaviour for a declared workload, at an acceptable quality and software-compute cost, compared with a conventional SoftMax-attention baseline and relevant controls?

G0 is an algorithm/software gate, not a photonic simulation. It must be completed before substantial T1 tile or wafer-fabric research is treated as justified.

### 5.2 Required comparisons

At minimum, the G0 experiment must distinguish:
1. conventional SoftMax attention baseline;
2. exact EIS/Tian KKA operator as formally and operationally defined;
3. the proposed nonlinear / amplitude-phase-coupled second-step implementation, if distinct from the exact KKA operator;
4. a linear-score control, to isolate the effect of the nonlinear or phase-coupled component.

Do not assume the linear-attention identity \((QK^H)V = Q(K^HV)\) applies to an operator whose second stage is nonlinear in the score. State and prove the precise conditions under which any reassociation is valid. Do not infer that a rank argument alone proves or disproves SoftMax equivalence.

### 5.3 Freeze before scoring

The task owner must pin:
- operator version and equations;
- tensor shapes, axes, reductions, scaling, normalization, and encoding;
- real/complex field and detector-value boundaries;
- sequence lengths, head dimensions, model/workload and data split;
- training/inference mode and initialization;
- numerical precision and tolerance;
- quality metrics and acceptance criteria;
- random seeds, software versions, hardware/runtime, and baseline configuration.

If any of these are unresolved, report **BLOCKED / INCONCLUSIVE** rather than silently choosing a conventional interpretation.

### 5.4 Required G0 outputs

- machine-readable experiment manifest;
- pinned baseline and candidate implementations;
- deterministic tests and regression fixtures;
- task-quality results and uncertainty/variance across seeds;
- convergence/training-stability results if training is in scope;
- long-context and sequence-length behaviour;
- software compute and memory cost (clearly separated from projected photonic energy);
- limitations, failed cases, and reproducibility instructions;
- structured evidence index with source, code, commit, environment, run ID, and hashes.

No energy-saving or photonic performance claim may be inferred from G0.

## 6. Claude + Lean 4 participation

Claude with Lean 4 is proposed as an **independent formalization and review lane** for G0. This is not a claim that Claude has been connected, dispatched, or has executed any proof.

A dedicated handoff is provided in:
`docs/specialists/assignments/EIS-TIAN-KKA-G0-CLAUDE-LEAN4-001.md`

Claude's bounded role:
- inspect the pinned EIS KKA contract and G0 operator definition;
- identify ambiguities before formalization;
- formalize the mathematical identities and conditional lemmas that are actually supported;
- prove the linear reassociation identity only under explicit linearity/type assumptions;
- formalize small finite-dimensional reference semantics where appropriate;
- write Lean 4 tests/examples that expose type, shape, conjugation, normalization, and nonlinear-boundary mistakes;
- report all axioms, admitted proofs, `sorry`, `unsafe`, noncomputable dependencies, and assumptions;
- submit code and a review report on a separate branch or as a patch for EIS review.

Claude must not:
- invent the missing KKA tensor semantics;
- prove physical device behaviour from ideal complex algebra;
- claim a proof is accepted without the pinned EIS Lean CI passing;
- change the canonical source of truth or merge its own work;
- select the photonic topology or claim G0 success from Lean proofs alone.

**Proof boundary:** Lean can establish mathematical properties of the frozen formal model. It cannot establish model quality, training stability, physical amplitude-phase response, energy, manufacturability, or measured device performance.

### 6.1 Required Lean deliverables

1. A version-pinned Lean project or patch compatible with the EIS-declared toolchain.
2. Definitions whose names and types map unambiguously to the frozen operator contract.
3. Proofs for the applicable algebraic identities and conditional reassociation result.
4. Counterexamples or explicit non-theorems where a proposed identity fails without its assumptions.
5. A machine-readable proof inventory listing theorem, assumptions, axioms, dependencies, and status.
6. CI transcript/run URL and commit SHA, if CI is actually executed; otherwise mark NOT RUN.
7. Independent review notes separating proved mathematics from empirical G0 results.

The EIS toolchain and Conductor evidence rules—not Claude's narrative—determine proof status.

## 7. Package structure (proposed)

```text
eis-tian-kka-g0-specialist/
  README.md
  manifest.yaml
  skills/
    eis-source-navigation/
    tian-kka-operator/
    g0-experiment-review/
    lean4-formalization/
    evidence-and-provenance/
  tasks/
    g0-review.schema.json
    g0-run-manifest.schema.json
  references/
    pinned-source-map.yaml
  fixtures/
    operator-corner-cases/
    g0-smoke/
  adapters/
    claude-plugin/
    mcp/
    codex/
  policies/
    read-only-policy.yaml
    prohibited-actions.yaml
```

This is a proposed logical structure, not a claim that the package has been implemented.

## 8. Interoperability contract

Prefer MCP for tool interoperability where a suitable server exists. Keep skills and task contracts portable even when a runtime cannot use MCP directly. Each tool must declare:
- stable name and version;
- input/output schema;
- read/write classification;
- side-effect and billing classification;
- authentication requirements;
- provenance fields;
- deterministic error semantics;
- test fixtures and conformance tests.

A tool is not authorized merely because a runtime can call it. EIS permission policy and Conductor remain authoritative.

## 9. Acceptance gates

- **S0 — Specification review:** scope, terms, and evidence boundaries accepted by EIS.
- **S1 — Package skeleton:** portable manifest, source map, skills, schemas, and tests; no write-capable tools.
- **S2 — Learner test:** independent runtimes can retrieve source, explain claims/non-claims, and identify blockers correctly.
- **S3 — G0 reproducibility:** pinned software experiment can be independently reproduced.
- **S4 — Lean evidence:** Claude-authored or other independent Lean patch passes the EIS-pinned Lean CI and is reviewed; proof claims remain scoped.
- **S5 — Conductor integration proposal:** only after read-only learner tests and evidence schemas pass; no authority escalation by default.

Each gate is independently recorded. Passing one does not imply passing later gates.

## 10. Open questions

1. Which plugin packaging formats should be supported first without duplicating canonical skills?
2. What is the minimal portable skill/manifest contract across Claude, ChatGPT, Codex, and MCP clients?
3. What exact G0 KKA tensor operator is authoritative, and what remains unresolved in EIS-KKA-001?
4. Which Lean definitions should be shared between PhysLibAlpha and PhysTianLib, and which belong in the workload-specific KKA model?
5. How should evidence receipts and tool provenance be represented consistently across plugin runtimes?
6. What is the minimum independent learner test that demonstrates actual specialist competence rather than simple source retrieval?

## 11. Non-claims

This specification does not claim:
- an EIS plugin exists or is installable today;
- Claude has been connected or has completed Lean work;
- FlexCompute's plugin implementation is open or directly reusable by EIS;
- G0 has passed;
- KKA is equivalent to SoftMax attention;
- Tian's physical device has been reproduced;
- any photonic energy, area, latency, or throughput advantage has been measured.

**EIS principle:** Theory once. Engineering many times. Evidence every time.
