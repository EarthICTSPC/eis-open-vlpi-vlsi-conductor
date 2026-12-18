# EIS-MEMORY-AND-DATA-MOVEMENT-MODEL-001

**Status:** DRAFT / SOURCE-INDEPENDENT / NOT AN IMPLEMENTATION PROFILE  
**Version:** 0.1.0  
**Purpose:** Define an EIS-owned representation for workload tensors, dataflow, storage lifetime, memory tiers and movement across boundaries. This model is independent of VRT source and does not assert any VRT tensor, allocation, byte count or measured traffic.

## 1. Design boundary

The model describes *what must be represented* before memory demand or bandwidth can be calculated. It is not a model of one framework, accelerator, memory hierarchy, optical topology or product.

It may be populated from:
- EIS-authored workload/operator contracts;
- source material that EIS is authorized to inspect;
- explicitly supplied workload and service requirements;
- measured runtime or device evidence, kept in separate evidence records.

It must not be populated by guessing missing shapes, dtypes, execution order, cache behavior, fusion, residency or allocation sizes. Unknown is a first-class value, not zero.

This artifact does not authorize source acquisition, execution, GPU use, simulation, paid compute, physical measurement or foundry activity.

## 2. Three identities that must not be conflated

1. **Logical tensor version** — a value in the workload graph, with semantic identity, shape, dtype and producer/consumer relationships.
2. **Storage allocation** — a concrete or abstract storage region that may hold one or more tensor versions over different or overlapping lifetimes. Aliasing and reuse are explicit relations; they are not inferred from equal shapes.
3. **Movement event** — a transfer or access across a named boundary. A logical read is not automatically a DRAM read; a tensor edge is not automatically a physical transfer.

This separation prevents a graph-level tensor count from being mistaken for peak memory or off-chip bandwidth.

## 3. Core record model

The companion JSON Schema defines the machine-readable envelope. The principal entities are:

| Entity | Minimum meaning |
|---|---|
| Workload identity | Stable workload ID, version, input contract and provenance references |
| Event | Named production, consumption, allocation, release or transfer event |
| Operator | Stable operator ID/version, function contract, input/output tensor IDs and firing semantics |
| Tensor version | Stable value ID, symbolic/resolved shape, dtype/precision, producer, consumers and evidence |
| Storage allocation | Allocation identity, capacity, tier, live interval, owners, alias/reuse relations |
| Memory tier | Abstract tier identity, capacity/port/bandwidth properties where known, and evidence |
| Movement | Source/destination boundary, direction, payload, multiplicity, trigger, overlap and evidence |
| Derivation | Formula, input record IDs, assumptions, units, result status and checker/reviewer |
| Unknown | Explicit unresolved quantity, reason, dependency and closure evidence |

IDs are stable within a versioned inventory. A changed operator, tensor definition, shape, dtype, allocation, or boundary creates a new version or record revision; it must not silently overwrite prior evidence.

## 4. Tensor and operator semantics

A tensor record identifies a *versioned value*, not merely a variable name. It records:
- rank and named axes;
- symbolic shape expressions and separately resolved dimensions;
- storage dtype, accumulation dtype and conversion points separately;
- layout/strides where known;
- producer and all consumers;
- multiplicity (per invocation, frame, tile, window, stage or sequence);
- semantic role (activation, weight, mask, index, state, output, workspace, etc.);
- provenance for each resolved property.

An operator record declares its function and the exact tensor versions it consumes and produces. It also records whether the operator is stateless/stateful, its firing/enable condition, ordering requirements, fan-out/multicast behavior, and whether inputs are consumed, peeked or retained.

The model is generic. KKA-specific semantics, including its operator equation, detector observable and no-electronic-SoftMax path constraint, belong in a separately versioned operator contract. The generic model must not insert SoftMax or assume KKA is equivalent to conventional attention.

## 5. Liveness and allocation rules

For a fixed execution schedule, a tensor version becomes live when its producer makes the value available and remains live until its final required consumer completes, unless a declared retention, state, alias or asynchronous transfer extends that interval.

A storage allocation is live over the union of the intervals of the values it owns. Reuse is permitted only when the relevant lifetimes do not overlap under the declared schedule and all aliasing, asynchronous completion and ownership rules permit reuse.

The model distinguishes:
- **graph liveness** — dependencies and last-consumer relations without a concrete schedule;
- **schedule liveness** — intervals under one explicit partial/total schedule;
- **allocation liveness** — intervals after aliasing, reuse and allocator policy;
- **runtime residency** — observed placement and high-water marks, requiring runtime evidence.

A DAG alone may not determine a unique peak. If concurrent scheduling choices affect overlap, report a schedule-specific result or a conservative bound over the declared admissible schedules. Do not present a single peak number without stating which interpretation was used.

For each memory tier, peak live capacity is the maximum simultaneous capacity of distinct live allocations assigned to that tier, including declared alignment, padding, allocator metadata and workspace where applicable. Aliased views must not be double-counted as independent storage; distinct copies must not be collapsed.

## 6. Memory tiers and transfer boundaries

Memory tiers are abstract and workload/platform-neutral. A later platform profile may map them to registers, local/shared memory, on-chip SRAM/cache, device DRAM, host memory, persistent storage or optical/electrical staging. The model does not assume those tiers exist or that any tensor resides in one.

Every movement record names both endpoints using a declared boundary vocabulary or an explicit platform extension. Examples of possible boundaries include:
- operator-local storage ↔ shared/on-chip storage;
- on-chip storage ↔ device memory;
- device memory ↔ host memory;
- host memory ↔ network/storage;
- electrical source ↔ E/O staging;
- optical path ↔ O/E receiver staging.

These are examples, not an asserted EIS architecture.

For each movement, record payload bytes or an explicit unknown; direction; transfer multiplicity; triggering operator/event; synchronization and completion semantics; overlap with compute; and whether the value is a logical access, a tier-to-tier transfer, or a measured interface transaction.

A byte estimate may be derived only when element count, bytes per element, multiplicity and transfer semantics are known. Cache reuse, compression, recomputation, fusion, tiling, DMA coalescing and eviction are separate assumptions or measured facts. Never infer off-chip traffic from logical reads alone.

## 7. Deterministic derivation protocol

1. Freeze the workload identity and input/output contract.
2. Enumerate operator and tensor versions with symbolic dimensions.
3. Resolve dimensions only from cited workload/configuration evidence.
4. Build producer-consumer and event-order relations.
5. Determine graph liveness; do not claim scheduled liveness without a schedule.
6. Declare memory tiers and storage allocation policy.
7. Resolve aliasing/reuse and asynchronous completion constraints.
8. Compute per-tier live-set bounds and, where schedule is fixed, schedule-specific peaks.
9. Enumerate transfers by boundary and distinguish logical accesses from physical transactions.
10. Emit derivation records with units, input IDs, formula, assumptions and checker.
11. Preserve unknowns and contradictory evidence; never impute zero.
12. Hash the input manifest and generated outputs; version any change to the contract or derivation method.

Independent validation should check referential integrity, acyclic dependency constraints where applicable, event-order consistency, producer/consumer completeness, allocation overlap rules, unit consistency, boundary completeness and deterministic recomputation.

## 8. Evidence classes and status

Use the EIS evidence vocabulary:
- SOURCE_REPORTED — stated by a cited source;
- DERIVED — reproducibly calculated from identified inputs;
- MEASURED — captured by a qualified measurement process;
- ASSUMED — an explicit modeling assumption;
- UNKNOWN — unresolved or unavailable.

Inventory completion states:
- INCOMPLETE — required records are absent;
- INCONCLUSIVE — records exist but do not support the requested result;
- REVIEW_REQUIRED — a candidate result awaits independent review;
- STATIC_COMPLETE — static graph/liveness/movement model complete for its declared scope;
- RUNTIME_CORROBORATED — static model has been compared with runtime evidence for the same identity and scope.

STATIC_COMPLETE does not mean measured, physically qualified, or commercially approved. RUNTIME_CORROBORATED does not itself mean physical qualification.

## 9. Conductor acceptance obligations

The deterministic checker should fail closed on:
- duplicate or missing stable IDs;
- dangling producer, consumer, event, allocation, tier or movement references;
- invalid event ordering or cycles where a DAG is required;
- a consumer preceding production without an explicit state/stream rule;
- lifetime endpoints inconsistent with producer/consumer events;
- overlapping allocations assigned to the same storage without a legal alias/partition explanation;
- reuse while an earlier owner remains live;
- byte totals without resolved shape, dtype and multiplicity provenance;
- movement with missing source/destination boundaries;
- logical accesses mislabeled as measured physical transfers;
- UNKNOWN silently converted to zero;
- a claimed peak without its schedule/bound interpretation;
- evidence status stronger than the supporting provenance permits.

Lean may prove deterministic consistency of the declared records and derivation rules. It cannot prove that source code was lawfully obtained, that a runtime capture is representative, that cache behavior occurred, or that a physical measurement is truthful absent qualified evidence.

## 10. Relationship to the current VRT work package

PR #144 remains the VRT-specific, partial/inconclusive inventory and source-authorization scaffold. This source-independent model is a separate EIS contract. It supplies vocabulary and validation structure only; it does not populate VRT records, add source-derived VRT facts, or change the rights status.

The existing six-frame/64×64 diagnostic dimensions remain diagnostic-only. No extrapolation to full-resolution memory, production bandwidth, service capacity or performance is permitted.

## 11. Non-goals

This model does not choose a CPU/GPU/VLSI/VLPI implementation, memory technology, schedule, buffer depth, photonic topology, fab, PDK, market segment or product bin. It does not assert a performance or energy advantage. Those require separately approved workload requirements and evidence.

---
**End of draft contract.**
