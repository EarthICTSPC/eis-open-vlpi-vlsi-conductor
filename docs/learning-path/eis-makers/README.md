# EIS Conductor Makers Learning Path

**Earth ICT, SPC (EIS) — open, asynchronous engineering practice**

> Learn the tools. Coordinate the work. Make the artifact. Verify the evidence. Help others make the next one.

## Why this path exists

EIS needs a broad community of capable makers alongside a smaller number of deep domain specialists. Photonics physicists help establish what the device and physical system mean. Makers turn well-defined intent into reproducible models, circuits, layouts, tests, tools, and verified artifacts.

The aspiration — **one deep specialist enabling many makers** — is a scale principle, not a staffing ratio, productivity promise, or claim that physics expertise is unnecessary.

A maker does not need to be a photonics physicist to contribute useful engineering. A maker does need to:
- understand the purpose and boundaries of the task;
- use tools and agents competently and safely;
- preserve source inputs, versions, commands, and outputs;
- distinguish a successful tool run from a correct result;
- produce evidence another person can reproduce and inspect;
- know when to stop and ask a domain specialist.

## Two complementary learning pathways

| Photonics pathway | Conductor makers pathway |
|---|---|
| Understand light, phase, interference and devices | Understand repositories, tasks, agents, interfaces and evidence |
| Model an MZI | Reproduce a model and its tests |
| Design and verify a PIC | Coordinate toolchain steps and preserve artifacts |
| Explore photonic computation | Build repeatable workflows and independently check results |

The paths meet in the same project. The photonics path explains what the MZI is and what its behavior should be. The makers path explains how to organize, execute, verify, and preserve the engineering work that realizes it.

Neither path substitutes for the other. Makers must not guess physical requirements; specialists must not treat tool execution as proof of physical correctness.

## Maker levels

| Level | Focus | Demonstrable capability |
|---|---|---|
| Maker 101 — GitHub and evidence | Repositories, branches, commits, issues, pull requests, files, hashes, provenance | Reproduce a small task and submit a reviewable evidence packet |
| Maker 201 — Engineering tools | Python, command line, tests, JSON, schemas, artifacts, KLayout introduction | Run a pinned toolchain, diagnose a failure, and preserve outputs |
| Maker 301 — Conductor and MCP | Task contracts, service interfaces, asynchronous work, agent roles, permissions, idempotency, recovery | Define and execute a bounded multi-step workflow with explicit authorization and receipts |
| Maker 401 — PIC maker integration | MZI/PIC workflow, PDK boundaries, netlists, KLayout/SiEPIC, DRC, connectivity, independent review | Coordinate an end-to-end open PIC exercise and demonstrate what is and is not verified |

These are EIS learning-level labels, not academic credits or accredited qualifications. Time estimates should be established through pilot cohorts rather than invented in advance.

## Learning outcomes

By the end of Maker 401, a learner should be able to:

1. Fork and navigate an approved EIS repository without changing protected branches.
2. Read an issue and convert it into a bounded task with inputs, outputs, constraints, and acceptance criteria.
3. Use a command-line tool and Python test harness in a reproducible environment.
4. Read and validate JSON/JSON Schema artifacts; understand hashes and manifests.
5. Explain the difference between Git commit identity, artifact digest, provenance, and a verification result.
6. Use an AI learning mentor as an assistant without treating its confidence as evidence.
7. Distinguish MCP protocol support from a model, app, tool, service, or Conductor orchestration.
8. Understand task handles, asynchronous completion, notification, polling fallback, idempotency, retries, leases, and fencing at an introductory level.
9. Preserve logs and failures while redacting credentials and private information.
10. Coordinate a bounded MZI/PIC toolchain task and ask a photonics specialist to resolve domain questions.
11. Separate model success, layout success, DRC, extracted connectivity, simulation, measurement, and human acceptance.
12. Submit a reviewable pull request and respond constructively to independent review.

## What Conductor is — and is not

**Conductor** is the EIS process and evidence-governance layer. It assigns and tracks tasks, coordinates authorized services, manages lifecycle and recovery, preserves artifacts and receipts, and applies declared acceptance rules.

Conductor is not:
- an LLM or a particular model provider;
- the MCP protocol itself;
- a substitute for GitHub, Python, Lean, KLayout, or a simulator;
- a source of physical truth;
- a mechanism for bypassing permissions or human authority.

A service may be MCP-native or reached through a documented adapter. EIS does not require every model to speak MCP. Every participating service must expose a defined, testable interface.

## First practical workspace exercise

Complete [EIS-GITHUB-LEARNER-WORKSPACE-001](EIS-GITHUB-LEARNER-WORKSPACE-001.md) before or alongside the MZI maker project. It establishes the learner-owned fork/workspace, the Actions-or-local execution contract, least-privilege workflow permissions, versioned evidence, and mandatory independent comparison of LLM claims with source and test results. It is a curriculum activity, not R1–R8 conformance evidence. A learner's workspace belongs to the learner; EIS upstream is not the default destination for learner submissions.

## Suggested first maker project

Complete [MZI Maker Project 001](EIS-MZI-MAKER-PROJECT-001.md) alongside the photonics MZI project. Use the ideal educational MZI model already defined by the photonics curriculum; do not invent a new physical model.

The maker deliverables are:
- a fork and named working branch;
- a task statement and acceptance checklist;
- a reproducible Python model/test run;
- a machine-readable run manifest;
- hashes for the submitted artifacts;
- a pull request with known limitations and failed attempts preserved.

## Learning and assessment model

Each learner may work with a personal AI learning mentor. The mentor can explain, scaffold, suggest exercises, and provide formative feedback. It cannot change the frozen learning objectives or rubric, access another learner's private workspace, certify completion, or make institutional acceptance decisions.

An independent examiner evaluates a frozen submission against a declared rubric. A machine PASS is an examiner result, not human acceptance. Authorized human or institutional authority retains the acceptance decision.

The curriculum is model-independent and portable. Learners may change tools or model providers where the task contract permits, while preserving the required evidence.

## Safe practice

- Use synthetic data and public/open artifacts in beginner exercises.
- Never commit API keys, tokens, passwords, private keys, personal learner records, or restricted PDK files.
- Use least-privilege credentials and approved test environments.
- Do not run destructive, paid, external-write, foundry, fabrication, or production operations without explicit authorization.
- Treat agent-generated commands and code as untrusted until inspected and tested.
- Preserve negative results. Never turn an unknown into zero or a skipped check into PASS.

## Relationship to the Conductor codebase

The learning path introduces Conductor concepts without requiring learners to deploy the production service. Early exercises use GitHub-native workflows and local scripts. Later exercises use synthetic service contracts and isolated test endpoints. Live integrations require separately authorized test services and credentials.

The current integration specification is [EIS-AGENTIZED-LEARNING-INTEGRATION-001](../agentized/integration/EIS-AGENTIZED-LEARNING-INTEGRATION-001.md). Its live service gate remains blocked until real services and a synthetic test tenant are designated.

**Theory once. Engineering many times. Evidence every time.**
