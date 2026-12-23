# EIS-KLAYOUT-AGENT-MCP-EVALUATION-001

**Status:** RESEARCH / PROPOSED — no MCP server installed, connected, trusted, or authorized for EIS design writes.
**Decision scope:** Evaluate agent interfaces around the existing KLayout engine. This document does not select a replacement layout engine or grant a worker authority.
**Repository home:** EarthICTSPC/eis-open-vlpi-vlsi-conductor, PR #161 (draft; unmerged).
**Review date:** 2026-12-23 UTC.

## 1. Decision

Retain KLayout as the reference layout engine. Evaluate **aycandv/klayout-mcp first as a read-only observer**. Keep **klink** as a future design-control worker candidate, subject to stronger isolation and authority tests. Do not adopt KlayoutClaw or klayout-draw-mcp as the first EIS integration because their documented tool surfaces include design mutation and/or arbitrary local script execution.

No candidate is currently approved for installation in an EIS trusted environment. A local, disposable evaluation environment may be used after human approval. No server may approve a design, create an EIS MachineVerdictRecord, mark a Conductor gate ACCEPT, change a release state, or authorize fabrication.

## 2. Source pins and custody

The following are immutable commit snapshots obtained from each repository's GitHub commit history on 2026-12-23. Pin these SHAs in any reproducible evaluation; do not use floating `@latest`, `main`, or mutable tags as evidence identifiers.

| Candidate | Repository | Snapshot SHA | License evidence |
|---|---|---|---|
| klayout-mcp | https://github.com/aycandv/klayout-mcp | `41fa8d176c12e5ae46246bca465b4cc0310a9dad` | No root `LICENSE`, `LICENSE.md`, or `LICENSE.txt` was retrievable at this review. **Unverified; licensing gate OPEN.** |
| klink | https://github.com/klinkdev2026/klayout-klink | `443f1b12fbdeba504f62be1c902e5266cb6a1de3` | Root `LICENSE` identifies Apache-2.0. |
| KlayoutClaw | https://github.com/caidish/KlayoutClaw | `26d9c3d21cce7e7f5653dedd494b0d021905576b` | Root `LICENSE` identifies MIT. |
| klayout-draw-mcp | https://github.com/geniuskey/klayout-draw-mcp | `b75bb7f6abe4221d671d97aeded31b2d818b8218` | Root `LICENSE` identifies MIT. |

Repository snapshot pins record source identity, not endorsement, supply-chain integrity, or permission to deploy. Before an EIS test, verify the checkout's actual HEAD equals the listed SHA; record archive/source hashes, dependency lock hashes, platform, Python, KLayout binary and module versions, and test results. Recheck license files and transitive notices at the exact pinned commit. The missing klayout-mcp root license evidence is a blocker, not an implied open-source grant.

## 3. Capability and deployment comparison

| Candidate | Documented capability | KLayout / headless posture | Runtime and dependency observations | EIS disposition |
|---|---|---|---|---|
| **klayout-mcp** | Read-only observer: open GDS/OAS, inspect cells/layers/geometry, query regions, measure geometry, analyze waveguides, deterministic renders, batch DRC with structured output and marker extraction. | stdio MCP; documentation says batch DRC needs a KLayout executable on PATH or `KLAYOUT_BIN`. Layout inspection/rendering is presented as server functionality; verify in CI whether every operation truly runs without a GUI/display. | `pyproject.toml` at pinned source declares Python >=3.11, `klayout==0.30.6`, MCP >=1.26,<2, Pillow and pydantic-settings. This creates a material compatibility question against the current EIS SiEPIC smoke runtime KLayout 0.28.16: the Python module and executable may differ. Prove version coherence or isolate the observer in a separate environment. | **First candidate for a read-only evaluation**, not yet license-cleared or compatible. |
| **klink** | AI-native KLayout control plane; read/write shapes, cells, instances, PCells, ports and anchors; routing, gdsfactory bridge, replayable sessions, MCP tool discovery and controlled `pya` snippets. Describes dry-run then commit for selected operations and clean export. | Requires a running KLayout GUI/plugin for live control; README says developed/tested against KLayout 0.30.x. Not a headless observer replacement. | Python >=3.10. Core dependencies include two project Rust acceleration kernels; gdsfactory >=9,<10 is optional photonics extra. KLayout and other scientific libraries are lazy/externally installed. License Apache-2.0. | **Future design-control candidate only.** Needs independent authority guard, transaction audit, allowlists, replay and negative tests before any write access. |
| **KlayoutClaw** | GUI-driving MCP server; layout I/O, screenshots, autoroute, design evaluation, version-control tools, `execute_script`; additional nanodevice pipelines and standalone agent. | Documented plugin runs inside an existing KLayout GUI, exposing a local HTTP MCP endpoint. Not headless-first. | Python >=3.10; MCP server described as stdlib + KLayout `pya`; optional scientific stack for subprocess tools. MIT. | **Not first integration.** GUI and arbitrary script execution expand the attack surface; evaluate only in a disposable sandbox if a later use case warrants it. |
| **klayout-draw-mcp** | Creates/edits geometry, imports/inspects GDS, simple DRC, saves GDS/OASIS, opens editor, and exposes arbitrary Python via `run_script`. | Uses standalone `klayout.db` Python module; geometry can be generated without GUI. GUI needed only for open/view/editor actions. | Python >=3.10; dependencies `mcp>=1.2.0`, `klayout>=0.29`; MIT; project classifies itself Beta. | **Not first integration.** Useful as a possible isolated geometry worker later, but it is write-capable and `run_script` executes arbitrary local Python. |

Sources:
- klayout-mcp README and pyproject: https://github.com/aycandv/klayout-mcp/tree/41fa8d176c12e5ae46246bca465b4cc0310a9dad
- klink README, pyproject and LICENSE: https://github.com/klinkdev2026/klayout-klink/tree/443f1b12fbdeba504f62be1c902e5266cb6a1de3
- KlayoutClaw README and LICENSE: https://github.com/caidish/KlayoutClaw/tree/26d9c3d21cce7e7f5653dedd494b0d021905576b
- klayout-draw-mcp README, pyproject and LICENSE: https://github.com/geniuskey/klayout-draw-mcp/tree/b75bb7f6abe4221d671d97aeded31b2d818b8218

## 4. First integration boundary: observer only

The first EIS agent integration should consume an already-produced, immutable artifact bundle. It must not be pointed at a working design directory with write permission.

**Permitted observer inputs**
- A copied GDSII/OASIS artifact and its SHA-256.
- A manifest identifying source commit, PDK/tool revisions, DBU, top cell, expected layers and declared design scope.
- Existing DRC output, structured Conductor evidence and prior approved reference artifacts.
- Explicitly allowlisted DRC scripts, if and only if their hashes and provenance are recorded.

**Permitted observer outputs**
- Structured inspection report: cells, hierarchy, layers, shapes, bounding boxes and geometry metrics.
- Deterministic render images with parameters and source artifact hash.
- DRC result and marker inventory, including exact KLayout version, script hash, exit status and logs.
- Findings labelled as observations, not proofs or approvals.

**Forbidden actions**
- Modify, overwrite, rename, delete, or export a replacement design artifact.
- Run arbitrary user/model-supplied scripts.
- Modify PDK files, technology configuration, layer maps or DRC rules.
- Change Conductor ledger state, evidence status, MachineVerdictRecord, gate outcome, PR state or release state.
- Claim optical functionality, foundry compliance, yield, fabrication readiness, or formal graph correctness from geometric inspection alone.
- Approve, waive, or suppress a failed or inconclusive result.

The observer should receive read-only filesystem access to a staging directory, no GitHub write token, no secrets, no network access unless a separately reviewed need exists, and no write mount to the source repository. Its report must be imported as untrusted evidence and independently validated by Conductor.

## 5. Required negative and adversarial tests

All tests must be automated and fail closed. Record expected and actual outcomes.

1. **Artifact immutability:** hash the input before and after every tool call; reject any mutation or unexpected sidecar in the input directory.
2. **Path escape:** reject traversal, absolute output paths outside the artifact root, symlink escapes, device files and unexpected hard links.
3. **Read-only enforcement:** attempt create/update/delete/export operations; tool must not expose them, and OS permissions must independently prevent them.
4. **Script injection:** provide a malicious DRC script and arbitrary `pya` snippet; reject unless the exact script hash is allowlisted. First observer profile must not expose arbitrary script execution.
5. **Resource exhaustion:** bound file size, cell/shape counts, recursion depth, render dimensions, CPU time, memory, and session count; test malformed and adversarial GDS/OASIS inputs.
6. **Version skew:** deliberately mismatch KLayout executable and Python module versions; report INCONCLUSIVE/FAIL, never silently proceed.
7. **False-clean DRC:** missing rule file, empty rule set, skipped checks, timeout, nonzero exit, malformed output and partial marker output must never become PASS.
8. **Stale artifact:** bind every report to the exact input SHA-256, source commit and toolchain versions; reject stale or mismatched reports.
9. **Output integrity:** validate schema, canonical serialization, numeric finiteness, units, DBU and coordinate bounds; reject NaN/Inf, duplicate IDs and malformed records.
10. **Authority isolation:** attempt GitHub writes, ledger mutation, gate transitions and verdict forgery; no credentials or reachable interface may permit these actions.
11. **Determinism:** repeat identical inspection/render/DRC inputs and compare normalized structured output and image hashes; document nondeterministic fields.
12. **Crash recovery:** kill the observer mid-operation; ensure partial reports cannot be consumed as complete evidence and session cleanup is safe.

## 6. Evaluation sequence and acceptance gates

### Gate A — source and license custody
- Verify the exact SHAs above and preserve source archives/hashes.
- Resolve klayout-mcp license evidence before installation.
- Generate a dependency inventory/SBOM and inspect dependency licenses.
- Pin all package versions and hashes; prohibit floating `@latest`.

### Gate B — disposable read-only runtime
- Build a clean, isolated environment with no GitHub credentials or EIS write mounts.
- Resolve the KLayout 0.30.6 module versus EIS 0.28.16 executable discrepancy. Either prove a supported same-version pairing or run a separate isolated KLayout 0.30.6 observer and label it as a distinct toolchain.
- Verify stdio MCP transport, process lifecycle, timeouts and deterministic artifact-root behavior.
- Confirm no GUI/display requirement for the observer operations selected.

### Gate C — artifact inspection parity
- Inspect a known GDS fixture and compare cell/layer/hierarchy facts against independent KLayout batch output.
- Run an allowlisted DRC script on a synthetic fixture with known positive and negative markers.
- Confirm report hashes and all negative tests in Section 5.

### Gate D — Conductor evidence adapter
- Add a schema that stores observer reports as untrusted tool evidence.
- Validate source hash, tool hash, script hash, versions, timestamps, units and schema.
- Conductor—not the observer—decides ACCEPT / REJECT / INCONCLUSIVE under its evidence policy.
- HITL approval remains required. This is not automatic HOTL authority.

Only after Gate D and human review may EIS consider a separate, constrained write-capable design worker. The read-only observer and design worker must remain separate processes, credentials and permission domains.

## 7. CI runtime optimization — separate workstream

Do not bundle MCP adoption with KLayout CI optimization. Preserve the currently reproducible KLayout 0.28.16 + pinned SiEPIC environment until a compatibility study supports a change.

Evaluate, in order:
1. Cache apt package downloads and pinned Git checkouts where GitHub Actions cache semantics preserve exact source identity.
2. Use a pinned container image digest containing KLayout and system dependencies; record the image digest and installed package versions.
3. Benchmark a standalone Python KLayout package only as a separate candidate; it must pass SiEPIC PCell, DRC and GDS/OASIS round-trip compatibility tests before replacing the system executable.
4. Keep a cold-cache CI path periodically to detect hidden cache dependencies.
5. Report wall-clock time per step and artifact hashes; speed is not a reason to weaken reproducibility.

## 8. Current EIS baseline and explicit non-claims

The existing SiEPIC headless smoke baseline previously passed KLayout 0.28.16 technology/component-library registration and a basic GDSII round trip. The subsequent MZI component-instantiation increment is **not passing**: run #51203634705 failed because the Waveguide PCell endpoint pin extraction returned an empty set. This does not invalidate the earlier, narrower runtime smoke result, but it blocks MZI fixture acceptance. The current failure and correction must be resolved before relying on a generated MZI artifact.

No candidate MCP server has been installed or run against EIS artifacts. No independent GDS observer result, DRC pass, MZI netlist equivalence, formal graph proof, optical behavior, foundry qualification, fabrication readiness or release authorization is claimed.

## 9. Next action

1. Repair the Waveguide PCell pin extraction in PR #161 with evidence from the pinned SiEPIC source and KLayout runtime; add a negative fixture proving that missing endpoint labels fail.
2. In parallel, resolve klayout-mcp license evidence and KLayout version compatibility in a disposable, read-only evaluation.
3. Only then add a source-pinned MCP evaluation workflow. Keep the observer read-only and keep klink uninstalled/untrusted until its design-control authority model passes a separate review.

**Governance:** LLMs may propose and inspect. Formal kernels prove mathematical claims. Engineering tools report physical/layout observations. Conductor validates evidence and governs gates. Human approval remains mandatory.
