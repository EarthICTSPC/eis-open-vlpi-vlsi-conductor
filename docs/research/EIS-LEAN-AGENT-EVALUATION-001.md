# EIS-LEAN-AGENT-EVALUATION-001

**Status:** Candidate discovery complete; evaluation not dispatched or installed.
**Owner:** EIS / Conductor
**Purpose:** Find an independent Lean 4 proof specialist to complement Claude, not replace Lean's kernel or EIS review authority.

## 1. Candidate shortlist

### Candidate A — AIProver (first research candidate)

Repository: https://github.com/AIProver/AIProver
Project: https://aiprover.github.io/

The project describes an open-weight Lean specialist and a harness/orchestration system. Its published page reports that AIProver can act as a specialist called by Claude Code or Codex, and that it uses Lean checks, statement-faithfulness checks, vacuity/counterexample checks, and a separate reviewer. The page reports an open-weight 119B model and GPU serving requirements of roughly 112 GB or more of GPU memory.

**Why EIS should evaluate it:** It is designed specifically as a Lean prover and can be independent of Claude as the proof worker. Its stated workflow also distinguishes proof compilation from semantic/source-faithfulness review.

**Compatibility risks:** The orchestration page's stated task environment uses Lean/Mathlib v4.23.0. EIS's current target is Lean 4.36.0. Do not assume compatibility. The orchestration is described as work in progress. GPU and hosting costs may be prohibitive for EIS; do not provision hardware or incur spend without authorization.

### Candidate B — OpenProver (lower-friction pilot candidate)

Repository: https://github.com/open-prover/openprover

The project describes a planner with parallel workers, whole-file proof repair, Mathlib/Lean search, and a Lean verification mode using `lake env lean`. It documents support for Claude Code, Mistral Leanstral, GLM, OpenRouter models, and local OpenAI-compatible models.

**Why EIS should evaluate it:** It may allow a low-cost, small-theorem pilot using an alternative prover model while retaining Lean as the verifier. Its interactive mode and per-worker task separation may fit EIS's evidence-first workflow.

**Compatibility risks:** Its model backend is configurable, so independence depends on the selected backend. Confirm exact Lean 4.36.0 compatibility, dependency behavior, sandboxing, licence, and cost before use. Do not grant repository write credentials.

### Candidate C — LeanDojo-v2 (infrastructure, not first agent choice)

Project: https://github.com/lean-dojo/LeanDojo-v2
Documentation: https://leandojo.org/leandojo

LeanDojo-v2 provides repository tracing, proof-state/tactic extraction, premise retrieval, and agent frameworks including whole-proof generation and interactive tactic search through Pantograph. It is better treated as a research/evaluation infrastructure option than as a turnkey EIS proof agent.

## 2. EIS evaluation protocol

Use a small, frozen task suite from EIS's Tian formalization. No agent may edit the canonical repository or push branches during the trial.

Tasks:
1. Prove the coefficient-one/coefficient-two algebraic identity from explicit definitions.
2. Prove the total-intensity expansion.
3. Prove the EIS score = 2 × Tian score identity.
4. Prove the proportional-encoding factor-four result with hypotheses explicit.
5. Produce a counterexample for the one-arm encoding showing no universal fixed factor.
6. Prove gain recovery only under a nonzero calibration hypothesis.
7. Preserve both main-text Eq. (2) and SI-13 candidate pipelines without assuming equivalence or assigning meaning to α.

For every attempt, capture agent/model/backend and exact version; Lean and Mathlib versions; exact source/task commit and prompts; proof candidate and dependencies; exact command and exit code; kernel compilation result and axiom report; proof-hole/axiom scan; independent source-faithfulness review; wall time, human time, API/GPU cost, retries and repair count.

## 3. Independence requirements

- Prefer a prover model different from Claude's model for the specialist role.
- No shared hidden scratchpad or prior proof text between agents during the blind trial.
- Each candidate receives the same theorem statement, definitions, imports, and permitted Mathlib search interface.
- Lean 4.36.0 is the required target. A candidate that only supports another toolchain is recorded as incompatible, not silently downgraded.
- All proofs are checked by EIS-controlled GitHub Actions on the exact candidate commit.
- A separate human/formal reviewer checks that the theorem statement matches the Tian source and that assumptions are not vacuous.
- No model verdict can override the Lean kernel, source traceability, or EIS acceptance.

## 4. Gate sequence

- G0: inspect repository, licence, dependencies, security model, and toolchain support.
- G1: run a no-write smoke test on a disposable fork/sandbox.
- G2: run the frozen elementary theorem suite on Lean 4.36.0.
- G3: adversarial counterexample and assumption-vacuity checks.
- G4: compare success rate, proof correctness, source faithfulness, elapsed time, human effort, and cost.
- G5: independent review and reproducibility packet.
- G6: only then consider an EIS specialist integration card/MCP interface.

## 5. Non-goals and controls

- No GPU purchase, cloud deployment, API spend, subscription, or paid service is authorized.
- No GitHub write access, secrets, or production repository permissions for an agent.
- No agent-produced proof is accepted without EIS-controlled Lean CI and source-faithfulness review.
- No claim of Tian KKA reproduction follows from proving elementary algebraic lemmas.

**Initial recommendation:** Evaluate AIProver first as the specialist model/harness candidate, subject to 4.36 compatibility and resource feasibility. Evaluate OpenProver in parallel as a lighter orchestration candidate with a genuinely different prover backend. Do not deploy either until G0 is complete.