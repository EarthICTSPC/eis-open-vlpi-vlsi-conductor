# EIS-TIAN-SOURCE-TO-LEAN-TRACEABILITY-001

**Status:** DRAFT — RESEARCH / FORMALIZATION GATE  
**Decision state:** NOT YET ACCEPTED  
**Scope:** Published Tian photonic-transformer mathematics → EIS source claims → mathematical definitions → Lean declarations → reproducible evidence  
**Out of scope:** Physical validation, foundry qualification, performance claims, energy claims, and selection of a production topology.

## 1. Purpose

Establish a source-auditable path from Tian's published mathematics to EIS Lean formalization. The gate exists because an EIS software encoding is not automatically Tian's optical operator. A successful Lean build proves properties of the declarations that were compiled; it does not establish that those declarations faithfully represent the paper, supplement, patent, or fabricated device.

The governing rule is:

> No EIS theorem may be described as a theorem about Tian's operator until the source-to-definition mapping, assumptions, and operator semantics have been independently examined.

G0 is a software experiment on one EIS encoding. Its recall failure is evidence about that encoding and workload, not a refutation of Tian's published mathematics. G1-ENC is a separate software experiment and must not be used to silently redefine the source operator.

## 2. Source corpus and provenance

The initial source corpus is:

1. **Primary paper:** “Photonic transformer chip: interference is all you need,” *PhotoniX* (2025), DOI: [10.1186/s43074-025-00182-7](https://doi.org/10.1186/s43074-025-00182-7).
2. **Supplementary information:** the supplement distributed with the paper. Preserve the exact downloaded file, edition, page numbering, and cryptographic digest in the evidence manifest before treating extracted equations as authoritative.
3. **Patents:** relevant Tian / affiliated-institution patent publications, to be identified by exact publication number, title, jurisdiction, inventor list, publication date, and stable source URL. Patent claims and embodiments must remain separate from paper claims. **Patent corpus discovery is OPEN; do not invent or infer patent identifiers.**
4. **Existing EIS formalization:** PhysLibAlpha, PhysTianLib, TianKKA, and EIS Lean files. Record exact repository, commit, path, declaration name, Lean version, dependencies, and source digest for every audited artifact.

For every source item, record:
- stable identifier and bibliographic metadata;
- exact file bytes and SHA-256 digest;
- source URL / repository URL and retrieval date;
- page, section, equation, figure, or patent claim locator;
- extraction method and any OCR / transcription uncertainty;
- reviewer and review status.

A web page or OCR transcription is a navigation aid, not a substitute for the preserved source artifact.

## 3. Required traceability chain

Each mathematical claim must have a complete, bidirectional chain:

`SOURCE_LOCATOR → SOURCE_CLAIM → EIS_FORMAL_SPEC → LEAN_DECLARATION → BUILD_EVIDENCE`

Every link must be explicit. A Lean theorem without a source claim is an EIS-derived theorem, not a Tian-source theorem. A source claim without a Lean declaration remains unformalized. If a source is ambiguous, the associated formalization must retain that ambiguity as `UNKNOWN` or a clearly named EIS interpretation.

### Claim record (required fields)

- `claim_id` — stable EIS identifier;
- `source_id`, `source_digest`, `locator`;
- `source_text_or_equation` — faithful transcription, with notation preserved;
- `interpretation` — plain-language reading, explicitly marked as interpretation;
- `formal_statement` — mathematical statement proposed for Lean;
- `lean_module`, `declaration`, `commit`;
- `assumptions` — complete list, each separately identified;
- `status` — `SOURCE_REPORTED`, `ASSUMED`, `DERIVED`, `UNKNOWN`, or `MEASURED`;
- `proof_status` — `PROVED_KERNEL`, `AXIOMATIZED_ASSUMED`, `SORRY_OR_OPEN`, `BLOCKED`, or `NOT_RUN`;
- `evidence` — exact build command, toolchain, dependency revisions, logs, and digest;
- `review` — independent reviewer, disposition, objections, and unresolved items.

## 4. Mandatory mathematical obligations

### O1 — Source fidelity and notation

Create a source-to-claim inventory for the paper and supplement. Transcribe the equations governing:
- optical field representation and phase conventions;
- the first optical operation used to form the query/key interaction;
- the second operation used to combine the score and value;
- modulation / encoding functions and drive relationships;
- detector/readout and any normalization or scaling;
- the role of Q, K, and V projections and their optical/electronic boundary.

Do not silently repair, simplify, normalize, or reinterpret source notation. Record every EIS normalization or convention as an EIS choice unless the source explicitly states it. The paper's main-text `□` operation and the supplement's linear `×` notation must be separately transcribed and reconciled by evidence, not by naming convention.

### O2 — Interference and balanced-detection foundation

Formalize the complex-field identity:

`|A+B|² = |A|² + |B|² + 2 Re(A B*)`.

Then formalize balanced detection only under explicit detector and phase assumptions. The EIS convention

`crossTerm(A,B) = 2 Re(A · conj(B))`

is an EIS mathematical definition whose relation to the paper's detector output must be traced to the source. Responsivity, reference phase, arm loss, detector sign, and any common-mode cancellation assumptions must be explicit parameters or hypotheses.

Do not state that a particular reference phase (including −90°) is universal unless the source and the declared field convention entail it. State the convention and prove the sign / quadrature result under that convention.

### O3 — Preserve the two source-defined KKA forward-pass candidates

The main paper and supplementary SI-13 contain a material discrepancy. Main-text Eq. (2) writes optical interference `□` at both attention stages: `(Q_kkaᵀ □ K_kka) □ V_kka`. Supplement SI-13, Algorithm 3, step 13 uses `□` to compute scores, but step 14 writes the weighted sum as `Z = α × V`. The algorithm does not visibly define `α` as a SoftMax output in that KKA forward path.

Preserve two source-faithful candidate specifications as distinct typed objects:

- **Candidate A — main-text KKA:** interference at both stages, exactly as Eq. (2) states.
- **Candidate B — SI-13 KKA pseudocode:** interference for score computation, then `α × V` for the weighted sum, with `α` and its semantics unresolved.

Do not select, merge, or silently repair either candidate. The source authors' intended relationship is `UNKNOWN` until independently resolved. Also distinguish these from ordinary multiplication in SI-1 conventional self-attention and the SI-2 RFF derivation, and from the pure-amplitude MZI/BPD linear-product embodiment.

For every candidate operator, record:
- input types and tensor / vector shapes;
- complex versus real domain;
- summation and indexing convention;
- phase and amplitude dependence;
- scaling, masking, normalization, and output type;
- source locator and whether it is source-stated, inferred, or EIS-introduced.

Any equivalence theorem must state sufficient conditions and prove them. In particular, do not assume `α` is SoftMax, a normalized attention map, or a detector reading that is re-encoded as light unless the source establishes that semantics. No unconditional equivalence is permitted.

### O4 — Encoding and modulation hierarchy

Keep these cases distinct:

1. pure-phase encoding;
2. amplitude–phase-coupled encoding, including the paper's stated one-arm example where supported by the exact source locator;
3. independent amplitude and phase control in an ideal mathematical model;
4. a physical modulator / heater drive law, including calibration and reachable range.

The EIS one-arm function `f(φ) = cos(φ) · exp(iφ)` is an EIS formalization candidate and must not be labelled the complete Tian operator unless source traceability establishes that identity.

An ideal reachability theorem does not prove that a physical heater or modulator reaches every ideal point. A fixed scalar-to-complex mapping whose amplitude and phase both depend on the same scalar is generally a one-dimensional image; it must not be described as independent amplitude/phase control or full unit-disc reachability without proof.

Physical drive coefficients, phase range, clipping, calibration, thermal coupling, and device tolerances remain symbolic or `UNKNOWN` until supported by a source or measurement.

### O5 — Physical boundary and epistemic separation

The Lean development must distinguish:
- ideal mathematical identities;
- source-reported device structure and behaviour;
- EIS modelling assumptions;
- simulation results;
- measured physical quantities;
- unverified physical hypotheses.

Unknown drive laws, calibration behaviour, noise, drift, detector nonlinearity, fabrication variation, loss, and thermal effects must not be hidden inside ideal definitions. Do not infer physical accuracy from a kernel proof or a software benchmark.

## 5. Initial source-to-Lean traceability matrix

This is the required starting matrix. Exact source locators and digests must be completed from the preserved paper / supplement artifacts; the entries below are not a substitute for that inspection.

| Claim ID | Source claim / question | EIS formal target | Initial state |
|---|---|---|---|
| `TIAN-SRC-001` | Complex-field superposition and intensity identity | Complex field / norm-square identity | SOURCE-REPORTED; formal audit required |
| `TIAN-SRC-002` | Balanced detection and interference cross-term | Detector model with explicit responsivity, phase, and arm assumptions | EIS model; source mapping required |
| `TIAN-SRC-003` | Main-text optical `□` operation | Distinct optical operator type and definition | SOURCE LOCATOR / exact semantics OPEN |
| `TIAN-SRC-004` | SI-13 Algorithm 3, steps 13–14: `□` score computation followed by `α × V` weighted sum | Separate SI-13 KKA candidate; `α` unresolved | SOURCE CONFLICT IDENTIFIED; semantics OPEN |
| `TIAN-SRC-005` | Relationship between main-text Eq. (2) two-`□` path and SI-13 Algorithm 3 `□`-then-`×` path | Preserve two candidate KKA specifications; reconcile only with source evidence | UNKNOWN; independent review required |
| `TIAN-SRC-006` | Paper's pure-phase / coupled-modulation example | Explicit encoding functions and drive relation | Source transcription required |
| `TIAN-SRC-007` | MZI phase-shifter count and modulation capabilities | Ideal component model, separate from physical drive model | SOURCE-REPORTED; physical mapping OPEN |
| `TIAN-SRC-008` | Q/K/V projection location and optical computation path | Typed Q/K/V pipeline with embodiment annotations | SOURCE-REPORTED; exact path audit required |
| `TIAN-SRC-009` | Readout, scaling, and normalization | Explicit detector/output map | UNKNOWN until source reconciled |
| `TIAN-SRC-010` | RoPE / positional encoding claims | Separate source-stated and proposed extension models | Paper / supplement distinction required |
| `TIAN-SRC-011` | Device parameters and physical operating conditions | Symbolic parameters or measured-data interface | No unsupported numerical assumptions |

## 6. Lean module boundaries

Proposed ownership (confirm against actual repository structure before implementation):

- **PhysLibAlpha:** reusable mathematical / physical foundations (complex numbers, field algebra, generic identities, general physical relations).
- **PhysTianLib:** Tian-specific source-faithful equations, encoding definitions, detector models, and explicit assumptions.
- **TianKKA:** higher-level KKA / attention constructions assembled from PhysTianLib definitions.
- **EIS Conductor evidence:** source manifest, declaration map, build evidence, independent review records, and machine-verifiable gate status.

Do not duplicate generic foundations in PhysTianLib merely to avoid importing PhysLibAlpha. Do not put Tian-specific interpretations into PhysLibAlpha.

Before changing Lean code, inspect the current pinned module graph and compile status. Preserve existing Lean 4.35 + Mathlib and Lean 4.36 no-Mathlib environments as separate compatibility targets unless a separately approved migration decision says otherwise.

## 7. Work packages and independent examination

- **WP1 — Source curator:** preserve paper and supplement artifacts; identify exact equations, pages, figures, and patent publications; produce source manifest and digest list.
- **WP2 — Mathematical examiner:** independently transcribe and interpret the operators; identify ambiguities, counterexamples, missing hypotheses, and notation conflicts. No implementation authority.
- **WP3 — Lean formalizer:** implement only definitions and theorems with approved claim records; keep source-faithful definitions separate from EIS extensions.
- **WP4 — Adversarial reviewer:** challenge phase conventions, detector signs, operator typing, tensor dimensions, normalization, and any claimed equivalence.
- **WP5 — Reproduction examiner:** reproduce pinned builds, declaration inventory, axiom / `sorry` audit, and source-to-declaration mapping from a clean checkout.

Independent reviewers must identify what they personally checked versus what they merely read. No reviewer may self-issue the Conductor machine verdict.

## 8. Acceptance criteria

The gate may be marked ACCEPT only when all of the following are satisfied:

1. Paper and supplement artifacts are preserved with verified digests and exact source locators.
2. Every in-scope source equation / claim is represented in the traceability matrix, including unresolved ambiguities.
3. Main-text Eq. (2) and SI-13 Algorithm 3 are preserved as distinct KKA forward-pass candidates; the undefined `α` is not silently interpreted.
4. Interference and balanced-detection results have explicit phase, responsivity, arm, and detector assumptions.
5. Pure-phase, coupled amplitude/phase, ideal independent control, and physical drive models are not conflated.
6. Every source-faithful Lean declaration maps to a claim record and pinned commit.
7. A clean independent reproduction records toolchain, dependencies, build output, declaration inventory, and axiom / `sorry` audit.
8. Independent mathematical and source reviewers have recorded dispositions; all material objections are resolved or explicitly left as blockers.
9. No physical, performance, energy, or fabrication claim is inferred solely from formal proof or software results.

**REJECT** if the proposed formalization contradicts an unambiguous source statement or relies on an invalid equivalence.  
**INCONCLUSIVE** if source ambiguity, missing artifacts, unverified dependencies, or incomplete reproduction prevents a sound decision.

## 9. Explicit non-claims

Passing this gate does not establish:
- that the EIS G0 encoding is Tian's encoding;
- that Tian's KKA solves general SoftMax attention or recall tasks;
- that the published device supports arbitrary LLM-scale workloads;
- physical heater reachability, calibration accuracy, noise tolerance, or fabrication yield;
- a throughput, area, TOPS/W, or energy advantage;
- foundry readiness or production qualification.

G0 remains **FAIL** for its predeclared software acceptance criteria. That verdict is preserved. This gate neither changes nor reinterprets it.

## 10. Immediate next actions

1. Preserve and digest the paper and supplement source files; complete the exact equation / figure / page locators.
2. Locate the relevant Tian patent publications and add them only after bibliographic identity is verified.
3. Produce the first reviewed traceability records for the interference identity, detector cross-term, optical `□`, and linear `×`.
4. Audit current Lean declarations against those records without modifying theorem semantics.
5. Dispatch independent source, mathematical, adversarial, and reproduction reviews.
6. Only then authorize narrowly scoped Lean changes for missing definitions or proofs.

**Current gate verdict: INCONCLUSIVE / NOT RUN.** This is a research specification, not evidence that the obligations have been completed.


## Source-discrepancy update (2027-01-01)

Publisher PDF page-image inspection confirms SI-13 Algorithm 3, step 14: `Z = α × V`, following step 13's `ComputeScores = Q □ Kᵀ`. Main-text Eq. (2) instead uses `□` for the second stage. This is a source conflict, not merely ordinary multiplication elsewhere in the supplement. Preserve both candidates. The meaning of `α` and the intended relationship between the two descriptions remain UNKNOWN. See `docs/research/EIS-TIAN-SOURCE-TRACEABILITY-INITIAL-REVIEW-001.md` and `docs/specialists/assignments/EIS-TIAN-OPTICAL-OPERATOR-INDEPENDENT-REVIEW-001.md`.
