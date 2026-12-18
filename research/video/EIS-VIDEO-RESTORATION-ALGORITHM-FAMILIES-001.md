# EIS-VIDEO-RESTORATION-ALGORITHM-FAMILIES-001

**Status:** DRAFT / EIS-AUTHORED CANDIDATE DECOMPOSITIONS / NOT SELECTED  
**Version:** 0.1.0  
**Owner:** Earth ICT, SPC  
**Parent specification:** `EIS-VIDEO-PROBLEM-SPECIFICATION-001`

## 1. Purpose and boundary

Define two independently structured, EIS-authored algorithmic decomposition families as a first comparison surface for video restoration. They are mathematical design candidates, not trained models, measured implementations, or a selection of the final application task.

The current application contract does **not** freeze denoising, deblurring, super-resolution, or another restoration subtype. The formulations below use an observed input sequence and an estimated clean/output sequence as an abstract restoration framing. A task owner must later specify the corruption model, target semantics, reference data, quality predicates, and service profile.

No VRT source, REDS4 data, third-party checkpoint, or Tian topology is required or assumed.

## 2. Common abstract problem

Let the observed video be (X = (x_t)_{t=0}^{T-1}), with each frame a spatial signal over a declared pixel/channel domain (Omega). The candidate produces (hat{Y} = (hat{y}_t)).

The restoration contract must eventually define:
- input/output dimensions, color representation, bit depth, timestamps and alignment;
- the allowed transformation and preservation invariants;
- the corruption/degradation family and operating domain;
- spatial fidelity, perceptual quality, temporal consistency and task-specific acceptance predicates;
- service mode, throughput, latency distribution, concurrency and duty cycle;
- memory residency, data movement and complete-system energy boundary.

No numerical threshold or corruption distribution is assumed in this document.

## 3. Candidate A — Local spatiotemporal estimator

### 3.1 Decomposition

For a declared temporal radius (r_t) and spatial neighborhood (N(p)), compute an output estimate from a local space-time neighborhood:

[
\hat y_t(p) = \sum_{\tau=-r_t}^{r_t}\sum_{q\in N(p)}
w_{\tau,q}(p,c)\,x_{t+\tau}(p+q).
]

This expression is a family definition. The weight-generation rule (w), boundary handling, missing-frame behavior, color/channel treatment, and normalization remain to be specified for an instantiated algorithm.

### 3.2 Typed dataflow

- DYNAMIC_INPUT: observed frame samples and timestamps.
- STATIC_PARAMETER: declared neighborhood geometry and any fixed kernel coefficients.
- DYNAMIC_PARAMETER: weights if computed from current input/context.
- DYNAMIC_CONTROL: boundary mode, selected temporal support, runtime configuration.
- DERIVED_INTERMEDIATE: neighborhood gathers, weighted products, partial sums, normalized outputs.
- STATEFUL_CONTEXT: retained frames needed by the temporal support.
- UNKNOWN: exact storage layout, precision, reuse schedule and physical transfers until an implementation graph exists.

### 3.3 Candidate operator questions

- Can a weighted-sum or correlation-like suboperation be represented by coherent field encoding and balanced interference?
- Which operations require explicit electronic weight generation, normalization, nonlinear gating, boundary handling or accumulation?
- What operand update cadence follows from fixed versus input-dependent weights?
- What is the effect of finite field precision, loss, detector error and tile boundaries on accepted video quality?

No answer is presumed. Pairwise interference is not automatically a signed multiply-accumulate, and an optical observable must be derived from its exact encoding and readout contract.

## 4. Candidate B — Spatiotemporal patch transform and shrinkage

### 4.1 Decomposition

Extract overlapping spatiotemporal patches (P_j(X)), map each patch into a declared transform domain (T), apply a coefficientwise or grouped shrinkage function (S_\lambda), transform back, and combine overlapping estimates:

[
\hat Y = \operatorname{Aggregate}_j\left[
T^{-1}\left(S_\lambda(T(P_j(X)))\right)
\right].
]

The transform, shrinkage function, grouping rule, overlap weights, normalization, and boundary behavior are deliberately parameters of the candidate family rather than fixed choices.

### 4.2 Typed dataflow

- DYNAMIC_INPUT: observed frame samples.
- STATIC_PARAMETER: patch geometry, transform definition, overlap pattern and fixed thresholds (if selected).
- DYNAMIC_PARAMETER: adaptive thresholds or grouping decisions, if input-dependent.
- DYNAMIC_CONTROL: patch traversal, group selection and aggregation schedule.
- DERIVED_INTERMEDIATE: patch buffers, transform coefficients, shrinkage outputs, inverse-transform patches and overlap accumulators.
- STATEFUL_CONTEXT: frame/patch overlap buffers and any cross-frame grouping context.
- UNKNOWN: exact transform factorization, memory reuse, precision, bandwidth and data movement until the graph is instantiated.

### 4.3 Candidate operator questions

- Can the chosen transform be decomposed into programmable linear mixing or interference feature maps?
- Where does the nonlinear shrinkage function execute, and what control/data transfer does it require?
- Does patch grouping create dynamic connectivity or expensive irregular movement?
- What error is introduced by finite precision, local truncation, overlap aggregation and calibration drift?

This family may contain linear transforms and nonlinear stages. A photonic candidate for one stage does not establish an efficient or correct end-to-end restoration system.

## 5. Comparison obligations

Compare A and B only after freezing the same task instance, input/output identity, quality predicates and service profile. The comparison record must include:

| Dimension | Required comparison |
|---|---|
| Application | Same restoration semantics and allowed output changes |
| Quality | Separate spatial, perceptual and temporal acceptance |
| Compute | Exact operator graph and arithmetic/precision |
| Dataflow | Tensor/value shapes, producers, consumers, lifetimes and update cadence |
| Memory | Working-set high-water mark, reuse, residency and transfers |
| Service | Accepted output rate, end-to-end/tail latency and concurrency |
| Energy | Same complete source-to-output boundary and uncertainty |
| KKA addressability | Exact mathematical suboperation, operand encoding, detector observable and electronic companions |
| Evidence | Source identity, hashes, method, artifact and provenance class |

Missing measurements remain UNKNOWN/INCONCLUSIVE. Do not infer performance from symbolic operation counts, a diagnostic crop, an abstract Lean theorem, or a paper-reported PTC efficiency figure.

## 6. Lean formalization path

The initial Lean module establishes abstract two-field interference and its three-field extension, unit phase-rotation intensity invariance, a detector calibration identity with explicit provenance fields, and a scalar approximation-certificate record.

Next formal obligations should be added in layers:
1. Define typed patch/neighborhood and finite aggregation semantics.
2. State local versus tiled operator equivalence on interior regions.
3. State boundary discrepancy and a component-level error certificate.
4. Compose certified local errors only under explicit assumptions (including dependence/correlation where relevant).
5. Connect a candidate output predicate to the application quality contract without pretending that numerical quality metrics are proved by algebra alone.

A certificate checker verifies its stated bound and assumptions. It does not establish the validity of a physical error budget or application threshold without independent evidence.

## 7. Decision status

- Candidate A: OPEN / NOT SELECTED.
- Candidate B: OPEN / NOT SELECTED.
- Restoration subtype: NOT FROZEN.
- Service profile: NOT FROZEN.
- Numerical quality and service thresholds: UNKNOWN.
- KKA mapping: NOT ESTABLISHED.
- Physical embodiment: NOT SELECTED.

**Non-authorization:** no third-party source inspection, dataset/checkpoint acquisition, workload execution, GPU, simulation, paid compute, foundry contact/access, physical measurement, tapeout or fab control.
