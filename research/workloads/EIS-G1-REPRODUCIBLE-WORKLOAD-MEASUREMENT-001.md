# EIS-G1-REPRODUCIBLE-WORKLOAD-MEASUREMENT-001

- Version: 0.1
- Status: proposed execution protocol; not a measurement result
- Date: 2026-12-16
- Parent evidence ledger: `EIS-VIDEO-ICT-ENERGY-EVIDENCE-LEDGER-001`
- Machine-readable source registry: `research/evidence/EIS-G1-SOURCE-REGISTRY-001.json`

## 1. Purpose

Establish source custody and a reproducible workload measurement plan before ranking ICT applications or claiming an EIS photonic/hybrid advantage.

G1 has two deliverables:

1. **Source custody:** every quantitative or architectural claim used in prioritization has a stable source record, exact metric, unit, geography, reference year, functional unit, boundary, method, provenance status and limitation.
2. **Workload measurement plan:** every experimental workload has pinned inputs, model/code versions, runtime configuration, output-quality criteria, energy instrumentation boundary, repeat policy and raw-artifact manifest.

G1 completion does not establish KKA equivalence, device feasibility, energy savings, or physical qualification.

## 2. Evidence and custody rules

- Preserve source-reported, reproduced, measured, simulated, inferred and unresolved as distinct provenance states.
- Never promote a source-reported number to reproduced or measured merely because it has been transcribed.
- Preserve the source's geography, reference year, scenario, functional unit and system boundary.
- Never combine unlike units or boundaries into a single ranking without an explicit normalization model.
- Keep electricity (Wh), emissions (gCO2e), power (W), latency (s), throughput, quality and embodied impacts as separate measures.
- Report uncertainty and missing data; do not silently substitute zero.
- Store downloaded source bytes where licensing permits, with retrieval timestamp, URL, SHA-256 and page/table/figure locator. If redistribution is not permitted, store bibliographic metadata, locator, hash of the locally held copy and access notes.
- Dataset and checkpoint custody requires exact version, license, origin, byte count and SHA-256. Do not rely on mutable download URLs alone.
- Record software repository URL, immutable commit, environment lockfile/container digest, command line and hardware identifiers.
- Every run receives a unique run ID. Preserve raw telemetry and stdout/stderr; summaries must be regenerable from raw artifacts.

## 3. Common run record

Each workload run must capture:

| Field | Requirement |
|---|---|
| run_id | Unique immutable identifier |
| workload_id | Stable workload contract ID and version |
| dataset | Name, version, split, license, source URL, manifest SHA-256 |
| model | Architecture, immutable commit, checkpoint SHA-256, license |
| code | Repository, commit, dirty-tree status, patch hash |
| environment | OS, kernel, driver, runtime, libraries, container/lockfile digest |
| hardware | CPU, GPU/accelerator, memory, power cap, device count |
| input | Shape, resolution, frames/tokens, batch, precision, preprocessing |
| schedule | Warm-up, measured iterations, concurrency, batching, seed |
| quality | Metric names, reference data, exact evaluation implementation and result |
| energy | Instrument, sampling rate, calibration, scope, idle baseline, raw trace |
| timing | Start/stop definition, synchronization policy, raw latency distribution |
| boundary | Included/excluded components and conversion/memory/control overhead |
| artifacts | Raw logs, telemetry, outputs, hashes, manifest |
| status | SOURCE_REPORTED / REPRODUCED / MEASURED / SIMULATED / INFERRED / UNRESOLVED |
| limitations | Missing instrumentation, uncertainty, deviations and known confounders |

A result is not comparable unless workload, quality target, throughput/latency regime, hardware boundary and energy boundary are disclosed.

## 4. Workload-specific protocols

### 4.1 Video service-chain reference scenarios

**Purpose:** establish contextual service-chain accounting, not a direct photonic-compute target.

- Keep BBC, Netflix and Carbon Trust scenarios as separate source-specific cases.
- Use a one-viewing-hour functional unit only within each source's own assumptions.
- Preserve geography, device mix, network assumptions, electricity carbon intensity and allocation method.
- Separate data-centre, network, customer-premises equipment, screen/device and preparation stages.
- Report electricity and emissions separately. If a source reports emissions only, do not infer electricity without a disclosed grid-intensity and allocation model.
- Do not assign the full service-chain total to EIS-addressable compute.

**G1 output:** source-specific normalized case records plus an explicit cross-study comparability matrix. No blended “average streaming footprint” is permitted.

### 4.2 REDS4 / VRT video restoration

**Purpose:** reproducible model-level characterization of an attention-containing video restoration workload.

- Dataset: REDS4 test sequences; pin exact archive/version, expected sequence/frame inventory, license and per-file SHA-256.
- Model: official VRT repository at immutable commit; pin exact task/configuration and checkpoint hash.
- Input protocol: preserve official test protocol and report crop/tiling, padding, frame count, spatial dimensions, color space and precision.
- Quality: compute PSNR and SSIM using pinned evaluation code and report LPIPS only with pinned model/version and preprocessing.
- Runtime: separate warm-up from measured runs; record per-sequence and per-frame latency distributions.
- Energy: collect synchronized accelerator board energy/power telemetry where supported; record CPU, RAM and storage/network activity separately. If wall energy is measured, identify the instrument and sampling rate.
- Baseline: preserve an unmodified reference run before any optimization or KKA substitution.
- Repeat at least three measured runs after warm-up where practical; publish all runs, not only the best.
- A diagnostic crop or attention trace is a characterization artifact, not a full benchmark and not an energy result.

**G1 exit:** dataset and checkpoint custody verified; exact inference command reproducible; output quality and runtime capture reproducible; energy instrumentation availability documented. Missing GPU access leaves the workload UNRESOLVED, not passed.

### 4.3 Open LLM inference comparator

**Purpose:** establish a reproducible AI-inference comparator and distinguish prefill from decode.

- Select one open-weight model only after recording license, immutable model revision and checkpoint file hashes.
- Pin tokenizer, serving engine, quantization, precision, context length, prompt token count, output token count and sampling settings.
- Report prefill and decode separately, including time-to-first-token, inter-token latency and total request latency.
- Fix concurrency and batching for each comparison; also report utilization and queueing.
- Record GPU/accelerator energy telemetry and host CPU/RAM energy where measurable.
- Report energy per request, per input token and per output token with exact boundaries; do not mix these denominators.
- Keep model size, precision, batching and test-time compute regime explicit.

**G1 exit:** exact model and serving artifacts are pinned; deterministic workload generator and run manifest exist; instrumentation and boundary are declared. No universal Wh/query claim is accepted.

### 4.4 Text-to-video reference workload

**Purpose:** characterize a high-compute generative-video workload separately from video delivery and restoration.

- Reproduce the paper's named model/configuration only if weights, license, software and hardware requirements are available.
- Pin resolution, frame count, frame rate, denoising steps, prompt, seed, precision, scheduler and model revision.
- Record GPU, CPU and RAM energy independently, with synchronized timestamps and idle baseline.
- Report generated frame count and duration exactly; distinguish generated clip duration from wall-clock runtime.
- Preserve VAE, text encoder, attention, MLP, memory movement and host overhead in the operation inventory.
- If exact reproduction is infeasible, record the blocker and keep the published value SOURCE_REPORTED.

**G1 exit:** one fully specified generation run is reproducible with raw energy/timing traces, or the reproduction blocker is documented.

## 5. Energy accounting boundary

For each measured run, report the narrow accelerator boundary and the expanded system boundary separately.

**Narrow accelerator boundary** may include accelerator board energy only where the telemetry genuinely measures that scope.

**Expanded system boundary** should include, where measurable:

- accelerator(s), host CPU and memory;
- storage and network transfer attributable to the run;
- laser and optical source;
- optical coupling and distribution losses;
- electro-optic modulation and drivers;
- phase tuning/heaters and bias;
- photodetectors, TIAs and analog front ends;
- ADC/DAC and other electrical/optical conversions;
- clock, synchronization, calibration and control;
- memory/data movement and orchestration.

For a photonic candidate, report each component separately and the total. Unmeasured components remain explicitly unmeasured; do not assume they are zero. State whether idle power is included or subtracted and publish both gross and incremental energy when possible.

## 6. Workload-to-KKA mapping is a later gate

Do not assign a KKA-addressable percentage from model labels, attention-layer counts, FLOPs or source-reported device efficiency alone.

For each pinned workload, construct an operation inventory that distinguishes:

- dynamic runtime inputs;
- dynamic weights;
- masks and biases;
- static parameters;
- intermediate activations;
- attention score formation and normalization;
- value aggregation;
- MLPs, convolutions, warping, VAE and other non-attention work;
- data movement and memory traffic.

Only after this inventory may each operation be classified as PHOTONIC_CANDIDATE, ELECTRONIC_REQUIRED, HYBRID_CANDIDATE or UNRESOLVED, with mathematical mapping, numerical validation and interface schedule. SoftMax removal or replacement is not presumed.

## 7. G1 acceptance checklist

- [ ] Registry JSON parses and passes schema-level validation.
- [ ] Every source and claim has a unique stable ID.
- [ ] Every numeric claim has unit, geography, reference year, functional unit, boundary, method, provenance and limitations.
- [ ] Source URL/DOI and bibliographic identity are recorded.
- [ ] Claims that are not comparable are explicitly kept in separate scenarios.
- [ ] Dataset/model custody fields and SHA-256 requirements are defined.
- [ ] REDS4/VRT, LLM and text-to-video run protocols are executable in principle and identify required artifacts.
- [ ] Energy boundary and missing-component policy are explicit.
- [ ] CI validates registry structure without downloading data, accessing GPUs or spending credits.

G1 is accepted only when the source records are independently checked against the cited source documents and the required workload artifacts are available or their blockers are recorded. A green JSON validator alone is not G1 source verification.

## 8. Next sequence after G1

1. Independently verify each source locator and claim against the original publication/report.
2. Acquire and hash permitted source copies and pinned dataset/model artifacts.
3. Execute the REDS4/VRT baseline when a registered GPU environment is available.
4. Select and pin the open LLM comparator and serving harness.
5. Decide whether WAN2.1-T2V reproduction is feasible under compute, license and budget constraints.
6. Produce operation-level workload inventories.
7. Only then calculate EIS-addressable fractions and compare system energy at matched quality and service conditions.

No paid simulation, cloud GPU spend, dataset purchase or physical qualification is authorized by this protocol.
