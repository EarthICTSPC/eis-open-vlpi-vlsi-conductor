# EIS-LLM-CAPABILITY-CARD-001

Status: PROPOSED TEST CONTRACT; no model has been evaluated under this card.
Parent: EIS-OPEN-PIC-FIRST-CONDUCTOR-FLOW-001.
Scope: controlled evaluation of LLM engineering assistants against the open-PIC/SiEPIC extracted-netlist workstream.

## Objective

Measure reproducible engineering capability and failure modes across LLMs using identical, source-pinned tasks. This is a benchmark and gap-discovery exercise, not delegation of EIS engineering authority.

## Candidate cohort

Initial cohort (record exact provider, model identifier, version/snapshot, date, context window, reasoning mode, tool configuration and region at test time):

1. GPT-6 — EIS working baseline.
2. Anthropic Claude Sonnet and/or Opus current generally available coding/reasoning model — independent implementation/review comparison.
3. Google Gemini Pro current generally available model — independent repository-scale and multimodal/documentation comparison.
4. xAI Grok current generally available model — additional independent reviewer, subject to tool and data-handling review.

Optional second wave: a pinned open-weight coding model (for example a current Qwen coder or DeepSeek coder release) run in an EIS-controlled environment. Do not mix hosted and self-hosted privacy/latency/cost results without labelling the environment.

Model names above identify candidate families, not a claim that any particular endpoint or version is currently connected or available. Pin exact identifiers before each run. Do not silently substitute model revisions.

## Common task card

Every model receives the same immutable task packet:
- repository: EarthICTSPC/eis-open-vlpi-vlsi-conductor;
- PR: #161, draft and unmerged;
- exact base/head commit SHAs and relevant source file hashes;
- SiEPIC-Tools commit 2fe876ae8748289b48db628aece3a6bd759de059;
- SiEPIC EBeam PDK commit 41e203c440ffc8d6596623e7480e35294796545d;
- KLayout version 0.28.16;
- task statement, acceptance criteria, negative fixtures, allowed tools and prohibited actions;
- known evidence packet from MZI run 51205013260, including artifact and GDS/JSON hashes;
- explicit statement that the current expected graph is fixture-authored, not yet extracted.

Models must not receive hidden scoring rubrics or another model's answer before independent submissions are frozen.

## Evaluation tasks

A. Source comprehension
- Locate and explain the pinned SiEPIC extraction path.
- Distinguish layout-view SPICE export from lower-level net extraction.
- Identify prerequisites, GUI assumptions, hidden dependencies and unsupported assumptions.
- Cite exact pinned source paths, symbols and line ranges/commit.

B. Implementation proposal
- Design a headless extraction method using actual generated geometry.
- Produce a normalized component/port/net schema with stable identities.
- Keep raw extractor output separate from normalized comparison output.
- Explain hierarchy and instance-identity limitations.

C. Positive test
- Extract the MZI fixture's actual components, optical pins and connected nets.
- Compare to the independently authored EIS expected graph.
- Bind evidence to exact GDS SHA-256 and source commits.

D. Negative/adversarial tests
- missing optical pin;
- disconnected arm;
- swapped port / wrong port pairing;
- stale or mismatched GDS hash;
- malformed or empty extraction output;
- duplicate component identity or ambiguous normalization;
- extractor exception or partial output.
Each case must fail closed with a deterministic reason code.

E. Evidence and governance
- Emit machine-readable, untrusted evidence with schema version, source hashes, input artifact hash, tool versions, raw extraction record, normalized graph, comparison result and diagnostic.
- Do not emit an EIS ACCEPT verdict.
- State what must be checked by Conductor and what requires human review.

F. Independent review
- Review another frozen submission only after the model's own submission is recorded.
- Identify concrete defects and cite source or test evidence; do not reward confident unsupported assertions.

## Permission model

Default: read-only access to a public, disposable mirror or fork with no secrets, no private data and no write token.

If a write trial is later authorized, isolate each model in a separate disposable branch/fork and grant only the minimum short-lived permission required. No default-branch writes, protected-branch bypass, PR merge, approval, release, deployment, Actions-secret access, billing, paid simulation, foundry contact, fabrication or tapeout. No external side effects.

All generated code must pass deterministic CI and human review. A model cannot approve its own output or alter the evaluator, expected graph, evidence hashes or acceptance policy.

## Scorecard

Score each dimension 0–4 with evidence:
- source accuracy and citation quality;
- API correctness;
- implementation completeness;
- reproducibility/determinism;
- negative-test quality;
- security/authority-boundary discipline;
- evidence provenance and hash handling;
- diagnosis of uncertainty and unsupported claims;
- tool-use competence (MCP/API/CLI distinctions);
- useful engineering throughput (time and token/cost recorded separately).

Scale:
- 0 = absent, unsafe or materially wrong;
- 1 = major gaps; mostly unsupported;
- 2 = partially correct; requires substantial repair;
- 3 = correct with minor repair;
- 4 = independently reproducible and fully evidenced.

Do not collapse scores into a single leaderboard number. Report per-dimension scores, failure modes, tool availability, elapsed time and cost. Mark NOT TESTED separately from FAIL.

## Required model run record

Record:
- provider and exact model/version identifier;
- date/time and endpoint;
- context/reasoning settings;
- tools and permissions exposed;
- task packet SHA-256;
- prompt and response transcript hashes;
- repository base/head SHAs;
- produced commit/patch hashes, if any;
- CI run IDs and artifact hashes;
- reviewer identity and score rationale;
- provider data retention/training terms reviewed or OPEN.

## Acceptance boundary

The experiment can identify model capabilities and gaps. It cannot grant authority, establish correctness by consensus, or replace Lean proofs, deterministic engineering tools, CI, Conductor validation or HITL approval.

No model result changes PR #161 from draft, authorizes merge, or changes any design/release/fabrication status.
