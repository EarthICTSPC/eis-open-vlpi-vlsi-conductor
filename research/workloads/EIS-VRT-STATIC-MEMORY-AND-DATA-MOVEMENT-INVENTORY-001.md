# EIS-VRT-STATIC-MEMORY-AND-DATA-MOVEMENT-INVENTORY-001

**Status:** PARTIAL / INCONCLUSIVE — source-backed static inventory not yet complete  
**Version:** 0.1  
**Date:** 2026-12-18  
**Parent:** `EIS-WORKLOAD-TO-MARKET-PERFORMANCE-REQUIREMENTS-001`  
**Workload:** `EIS-VIDEO-VSR4-REDS4-001`  
**VRT code identity:** `ed9498a9de21d80cde744b9ab5d3986e1a3bac83`  
**Purpose:** Establish a reproducible, non-executing method and record only dimensions/configuration facts already identified. This is not a measured memory profile.

## 1. Decision and evidence boundary

The inventory is intentionally static. It may inspect already-pinned source/configuration artifacts and derive tensor shapes, liveness bounds, and transfer counts. It must not acquire REDS4, VRT checkpoints, or other restricted assets; execute VRT; launch a GPU; run a simulator; or incur paid compute.

**Important limitation:** The current EIS evidence record identifies the VRT code commit and several TMSA configuration facts, but this pass did not establish a complete, locally available, hash-verified source/configuration file set from which all model tensors and lifetimes can be enumerated. Therefore this artifact is a partial inventory and an auditable gap register—not a claim that the complete VRT memory footprint has been calculated.

VRT code at the pinned commit is recorded as CC-BY-NC-4.0 in the EIS rights ledger. Commercial R&D execution/use remains blocked pending permission and legal review. This document does not grant or imply that permission.

## 2. Workload identity already recorded

| Item | Recorded value | Evidence status |
|---|---|---|
| Model family | VRT video restoration | SOURCE_REPORTED / pinned workload definition |
| Code commit | `ed9498a9de21d80cde7449b9ab5d3986e1a3bac83` | SOURCE_REPORTED |
| Dataset candidate | REDS4 sequences 000, 011, 015, 020; 100 frames each | Declared manifest scope; real custody not verified |
| Diagnostic crop | 64×64 | Diagnostic-only |
| Diagnostic temporal trace | Six-frame window | Diagnostic-only |
| Stages 1–7 embedding | 120 channels, six heads | Previously inspected TMSA configuration record |
| Stage 8 embedding | 180 channels, six heads | Previously inspected TMSA configuration record |
| Spatial window | 8×8 | Previously inspected TMSA configuration record |
| Self-attention temporal window | Six frames | Previously inspected TMSA configuration record |
| Mutual cross-half temporal window | Two frames | Previously inspected TMSA configuration record |
| Stage 8 temporal window | One frame for blocks 11/12 | Previously inspected TMSA configuration record |

These facts do not define a production operating point. The six-frame/64×64 trace must not be extrapolated to full-resolution restoration.

## 3. Static derivations permitted from the recorded configuration

The following are **conditional shape arithmetic**, not observed allocations. They assume the configured window dimensions are the dimensions presented to the relevant attention operation and must be checked against the exact source implementation before being promoted to SOURCE_VERIFIED.

Let:
- (T_w,H_w,W_w) be the temporal and spatial window dimensions;
- (N=T_w H_w W_w) be tokens per window;
- (C) be embedding channels;
- (h) be attention heads;
- (d=C/h) be channels per head;
- (b) be bytes per scalar for the relevant tensor dtype.

| Candidate operation shape | Conditional derivation | Derived value |
|---|---:|---:|
| Stages 1–7 channels/head | 120 / 6 | 20 |
| Stage 8 channels/head | 180 / 6 | 30 |
| Six-frame self-attention window tokens | 6 × 8 × 8 | 384 |
| Two-frame mutual window tokens | 2 × 8 × 8 | 128 |
| One-frame stage 8 window tokens | 1 × 8 × 8 | 64 |
| Self-attention score elements/window | 6 × 384 × 384 | 884,736 |
| Mutual-attention score elements/window | 6 × 128 × 128 | 98,304 |
| Stage 8 score elements/window | 6 × 64 × 64 | 24,576 |

For a tensor with shape ([B,N,C]), its nominal dense storage is (BNCb) bytes. For an attention score tensor ([B,h,N,N]), nominal dense storage is (B h N^2 b) bytes. These formulae do not account for fused kernels, recomputation, in-place updates, padding, masks, allocator alignment, workspace, fragmentation, or whether scores are materialized at all.

No byte total is assigned because batch, dtype, exact source tensor shapes, number of windows, simultaneous live tensors, checkpoint/weight layout, and implementation workspace have not been verified.

## 4. Inventory schema — required rows

Every tensor/buffer row in the completed inventory must contain:

| Field | Required meaning |
|---|---|
| Stable tensor/buffer ID | Unique identity tied to source symbol and call site |
| Source locator | Repository, commit, path, symbol, line range |
| Producer / consumers | Exact graph edges and call ordering |
| Shape expression | Symbolic dimensions and resolved dimensions where proven |
| Dtype / precision | Storage, accumulation and conversion precision separately |
| Layout / strides | Physical or logical ordering and contiguity |
| Lifetime | First definition to final consumer; overlap with other live values |
| Reuse / aliasing | Buffer reuse, view, in-place or alias semantics |
| Residency | Register, shared/local, on-chip SRAM/cache, device DRAM, host or unknown |
| Movement | Bytes and direction across each named boundary |
| Multiplicity | Per frame, per window, per block, per stage, per sequence |
| Derivation | Formula, assumptions and checker/reviewer |
| Evidence | Source hash, configuration hash, provenance and status |

Do not treat a parameter count as peak memory. Peak working set is the maximum simultaneous live storage, including weights, activations, residuals, masks, temporal state, staging buffers, runtime workspaces and required copies.

## 5. Data-movement inventory

The source-backed pass must enumerate, separately:

1. Input frame ingress and color/format conversion.
2. Patch/window partitioning, padding and any tensor rearrangement.
3. Q/K/V projection inputs, outputs, weights and intermediate materialization.
4. Self-attention QK, bias/mask, normalization/SoftMax in the electronic reference path, weighted V, and output projection.
5. Mutual cross-half attention calls and their separate QKV projection path.
6. Residual and normalization reads/writes.
7. MLP/GEGLU expansion, activation and contraction.
8. Inter-stage feature movement, skip connections and concatenation.
9. Temporal overlap/reuse, frame buffering and boundary padding.
10. Output reconstruction, cropping and frame egress.
11. Host/device transfers, staging, synchronization and allocator/runtime overhead where represented in source/configuration.

For each edge, record bytes as
`elements × bytes_per_element × transfer_multiplicity`,
with a distinct record for each memory/interface boundary. Do not count a logical tensor read as off-chip traffic unless its residency/transfer is established. Do not assume cache reuse or fused execution without source/compiler evidence.

KKA substitution is a separate hypothetical embodiment. Keep the pinned electronic VRT dataflow as the baseline; mark candidate KKA-addressable operations separately. Do not erase electronic companions or assume that removing SoftMax removes the surrounding QKV, bias/mask, projection, residual, MLP, windowing or memory traffic.

## 6. Known unknowns / blockers

| Missing item | Why it blocks a byte-accurate inventory | Required resolution |
|---|---|---|
| Exact source file manifest at pinned commit | Cannot cite every tensor/call site | Rights-cleared source review and file hashes |
| Exact model/configuration file and hash | Diagnostic values may not cover every stage/block | Identify and hash the exact config |
| Full model stage/block graph | Cannot enumerate all repeated tensors and skip paths | Extract source graph and stage schedule |
| Input/output resolution and format | Determines frame tensor dimensions and traffic | Freeze workload I/O contract |
| Dtype per operation | Bytes and conversion traffic unknown | Extract implementation/config precision |
| Batch/concurrency | Multiplies live tensors and buffers | Service owner requirement |
| Activation checkpointing/recomputation | Changes peak liveness and movement | Source/compiler configuration |
| Kernel fusion/materialization | Changes intermediate allocations and DRAM traffic | Source/compiler evidence; no GPU required for source-level classification |
| Allocator/workspace policy | Runtime overhead and fragmentation unknown | Pin runtime/backend policy before runtime phase |
| Full frame/temporal schedule | Window count, overlap and reuse unknown | Freeze exact sequence/boundary semantics |
| Checkpoint layout/size | Weight residency unknown | Rights-cleared metadata only; no checkpoint acquisition authorized |
| Hardware memory hierarchy | Cannot map tensors to physical tiers | Candidate platform definition; no device qualification implied |

## 7. Completion protocol

A later source-backed completion pass may proceed only when the exact source/config artifacts are available under an approved rights basis. It should:

1. Record repository URL, immutable commit, file paths, blob hashes, license and authorization basis.
2. Extract module/block graph, configuration and all tensor-producing operations.
3. Resolve shapes symbolically first; resolve numeric dimensions only from pinned configuration or explicit workload contract.
4. Build producer-consumer edges and lifetime intervals.
5. Compute per-operation and peak-live storage by memory tier, with dtype and alignment assumptions explicit.
6. Build per-boundary data-movement totals with cache/reuse/fusion assumptions separated.
7. Cross-check formulas using an independent parser or reviewer; preserve disagreements.
8. Emit machine-readable JSON/CSV alongside this report and hash all outputs.
9. Mark unsupported values UNKNOWN; do not impute.
10. Keep all runtime-measured values out of the static inventory.

**Completion acceptance:** every claimed numeric byte count traces to a source/config hash and derivation; peak storage accounts for simultaneous liveness; movement is separated by boundary; assumptions are explicit; and no restricted assets or runtime execution were used.

## 8. Relationship to the service-profile freeze

The static inventory supplies workload-side capacity and bandwidth demand. It does **not** decide how much memory a customer platform must provide, nor what speed or latency is commercially acceptable.

The next artifact, `EIS-VRT-SERVICE-PROFILE-FREEZE-001`, is a requirements approval packet. It identifies one proposed VRT restoration service profile and the exact decisions needed from accountable owners. It remains PROPOSED / NOT APPROVED until quality, I/O mode, memory headroom, throughput, latency, concurrency, duty cycle, energy boundary and approval are explicitly supplied.

No device or population may be physically qualified against a profile whose mandatory predicates are TBD.

## 9. Non-authorization

This inventory authorizes documentation and static reasoning only. It does not authorize dataset/checkpoint download, license circumvention, VRT execution, GPU use, benchmarking, paid compute, simulation, measurement, foundry contact, PDK access, fabrication, or commercial claims.

---
**End of partial static inventory.**


## 10. Hash-backed source package and machine-readable records

The machine-readable record contract is `research/workloads/schemas/EIS-VRT-STATIC-INVENTORY-1.0.schema.json`; the empty manifest is `research/workloads/manifests/EIS-VRT-STATIC-INVENTORY-1.0.template.json`.

Before source extraction, the source manifest must record each included file's repository path, immutable Git blob SHA, independent SHA-256, byte size, role, and applicable license. The manifest itself must be deterministically serialized and SHA-256 hashed. The workload commit alone is not a substitute for file-level provenance; configuration files and any generated source inputs must be separately identified.

The authorization field must be `AUTHORIZED_FOR_STATIC_REVIEW` with a review reference before any VRT source is fetched/copied for this work package. The EIS rights ledger currently records CC-BY-NC-4.0 and pending permission/legal review for commercial R&D use. Until that gate is resolved, the template remains PENDING and no source extraction is claimed.

Every tensor row must point to a source-file SHA-256 and exact symbol/line range. Every resolved shape, dtype, lifetime and byte count must have a provenance status. Every movement row must identify both memory boundaries and distinguish source-established traffic from cache/fusion assumptions. Unknown fields remain UNKNOWN; they are never silently set to zero.

The schema and template are scaffolding, not an extracted inventory. Their existence does not change this artifact's PARTIAL / INCONCLUSIVE status.

## 11. Next authorized action

Obtain written confirmation of the permitted source-review scope and intended use from the rights owner/legal reviewer. If permission is granted, create a read-only, immutable source snapshot and populate the file manifest before analysis. If permission is denied or not obtained, use only independently authored EIS abstractions and configuration facts already lawfully held; do not copy or derive additional VRT implementation details.
