# EIS-TIAN-SOURCE-TRACEABILITY-INITIAL-REVIEW-001

**Status:** DRAFT — SOURCE EXAMINATION IN PROGRESS  
**Parent gate:** EIS-TIAN-SOURCE-TO-LEAN-TRACEABILITY-001  
**Review date:** 2027-01-01  
**Decision:** INCONCLUSIVE — source locators identified; binary preservation, independent review, Lean audit and reproduction remain open.

## 1. Publisher sources inspected

Primary paper: Tian et al., *PhotoniX* 6, 45 (2025), DOI: 10.1186/s43074-025-00182-7. Version of record:
https://link.springer.com/article/10.1186/s43074-025-00182-7

Supplementary Information PDF:
https://static-content.springer.com/esm/art:10.1186/s43074-025-00182-7/MediaObjects/43074_2025_182_MOESM1_ESM.pdf

The publisher's article and supplement text were inspected through the publisher-hosted extraction. The exact PDF binaries have NOT yet been committed to this repository or assigned verified SHA-256 digests. This is source discovery and locator work, not completed preservation.

## 2. Primary-paper equation locators

### Eq. (1): optical interference

Publisher article, main-text Eq. (1), lines 72–77:

a □ b = |a|² + |b|² + 2 Re(ab*) ≃ Re(ab*)

The article says the intensity-superposition terms can be eliminated by balanced photon detection. The formalization must distinguish:

1. the full two-field intensity expression;
2. the balanced-detector difference and its common-mode/DC cancellation;
3. the cross-term-only abstraction.

EIS's crossTerm = 2 Re(a · conj(b)) is not automatically identical to every quantity denoted by the paper's □. The scaling, coupler convention, detector wiring and normalization must be derived.

### Eq. (2): KKA attention

Publisher article, main-text Eq. (2), lines 88–95:

softmax(QᵀK/√d)V ∼ (Q_kkaᵀ □ K_kka) □ V_kka

The paper defines Q/K/V constructions using W_q-kka □ X, W_k-kka □ X and W_v-kka □ X. The approximation symbol and the existence of corresponding learned weights are material. Do not strengthen this to an unconditional identity.

### Eq. (3): amplitude–phase-coupled example

Publisher article, main-text Eq. (3), lines 106–114. The worked example combines pure-phase-modulated A₁ with amplitude–phase-coupled B₁. The text gives |B₁| = cos(ϕ + ϕ_ini) and internal phase-shifter relation ϕ_b = 2ϕ, with non-zero initial phase offsets attributed to fabrication imperfection.

This is not identical by default to the EIS zero-offset one-arm function. Preserve which operand is coupled, the phase-shifter drive relation, and the non-zero initial offsets.

### Optical Q/K/V pipeline

Publisher article, lines 115–116: the authors describe sequentially feeding W_q and X column-by-column, summing balanced-detected interference outputs to calculate Q = W_q □ X, similarly K and V, then Qᵀ □ K and (Qᵀ □ K) □ V.

### Demonstrated workload boundary

Publisher article, lines 117–138: the software evaluation uses a two-head ViT/MNIST task; the PTC demonstration uses two heads of size 10×5. The paper also compares standard matrix-multiplication / SoftMax attention on the same PTC. These workload and embodiment details must accompany any formal or system-level claims.

## 3. Supplementary-information locators

### SI-1, PDF pages 1–3, Eqs. (S1)–(S4)

- S1 gives conventional self-attention using ordinary matrix multiplication and SoftMax.
- S2/S3 specify MZI-encoded input and weight optical fields.
- S4 gives the MMI/BPD output expression.
- SI-1 describes one output port as performing an element-wise product in one clock cycle; ten output ports provide parallel dot-product capability; matrix-vector outputs are accumulated digitally.
- The ten-port example loads 11 operands (10 weight operands and one input operand), with time-division multiplexing and digital summation.

This is not evidence of a second KKA operator called ×. It describes conventional multiplication and a linear product embodiment.

### SI-2, PDF pages 4–6, Eqs. (S5)–(S10)

The RFF derivation uses conventional multiplication in feature-map expressions and develops conditions on the KKA amplitude/phase distributions. The authors state that if the relevant phase distributions are suitably approximated by normal distributions, KKA could learn/approximate SoftMax with affordable accuracy. This is a distribution-dependent approximation argument, not a theorem that arbitrary KKA encodings equal normalized SoftMax.

### SI-3 and SI-4, PDF pages 6–11

SI-3, Eqs. (S11)–(S12), describes heater/output-power fitting and voltage-to-phase transfer functions. These are measured/fitted chip-specific models, not universal constants.

SI-4, Eq. (S13) and Table S1, introduces fitted parameters and a residual term to account for fabrication imperfection, programming non-ideality and thermal crosstalk. Keep this non-ideal calibrated model distinct from ideal mathematics.

### SI-5, PDF pages 11–13, Eqs. (S14)–(S15)

RoPE is presented as a proposed optical extension / suggested flow, not as the demonstrated core PTC workload in the main experiment.

## 4. Critical notation correction: □ versus ×

**Correction after inspecting SI-13, Algorithm 3, page 28 image:** there is a genuine source discrepancy in the KKA forward pass. The main paper's Eq. (2) writes both the score operation and the value-combination operation with optical interference symbol □: (Q_kkaᵀ □ K_kka) □ V_kka. The supplement's SI-13 Algorithm 3 uses □ to compute the scores at step 13, but at step 14 writes the weighted sum as Z = α × V. The KKA forward pseudocode does not define α as a SoftMax output in that step. This is materially different from the ordinary multiplication occurrences in SI-1 and SI-2.

The source distinction is therefore:

1. □ is explicitly defined in main-text Eq. (1) as the optical interference expression and is used in main-text Eqs. (2) and (3).
2. SI-13 Algorithm 3, step 14, specifies a × weighted-sum operation after the □ score computation. Its α input and semantics are not explained in that algorithm. This conflicts with the main-text Eq. (2) second □.
3. Ordinary multiplication also appears independently in conventional self-attention, the RFF derivation, and the linear MZI/BPD multiplication embodiment. Those occurrences must not be conflated with the SI-13 second-step ×.
4. The paper's PTC can implement a linear product under particular modulation settings. The main paper says that when both signals are purely amplitude-modulated, time-integrated interference corresponds to matrix-vector products. KKA intentionally uses amplitude–phase coupling to introduce a nonlinear response.

EIS must preserve at least two source-faithful candidate KKA forward-pass specifications: (A) main-text Eq. (2), with □ at both steps; (B) SI-13 Algorithm 3, with □ for scores and × for the weighted sum, including an explicit unresolved α. The authors' intended relation between these paths is UNKNOWN. Formalize both as distinct typed candidates; do not select, merge, or silently repair either. The independent reviewer must determine whether SI-13 is an algorithmic inconsistency, a distinct approximation / control path, or a notation / transcription issue.

## 5. Patent-family leads — relevance review pending

The following US publications have inventor Ye Tian and United Microelectronics Center Co., Ltd. as assignee/original assignee. They are verified patent-family leads for the broader photonic-computing lineage, but are NOT yet established as patents specifically disclosing the 2025 PTC/KKA architecture.

### US 2022/0405350 A1 — Computing with optical signal

- Published: 22 December 2022
- Application: 17/894,996
- Inventors: Ye Tian, Yang Zhao, Shengping Liu, Wei Wang, Qiang Li, Junbo Feng, Jin Guo
- Original assignee: United Microelectronics Center Co., Ltd.
- Later grant: US 12,530,425 B2, 20 January 2026
- Record: https://patents.google.com/patent/US20220405350A1/en

The published abstract/description concerns optical matrix processing using a transmission matrix, complex optical amplitude and a real-part obtaining unit. Its precise relationship to the PTC/KKA paper remains to be examined claim-by-claim.

### US 2022/0405565 A1 — A digital signal modulation method for a photon artificial intelligence computing chip

- Published: 22 December 2022
- Application: 17/774,488
- Inventors: Ye Tian, Yang Zhao, Wei Wang, Shengping Liu, Qiang Li, Junbo Feng, Jin Guo, Jianzhong Han
- Original assignee: United Microelectronics Center Co., Ltd.
- Later grant: US 12,387,095 B2, 12 August 2025
- Record: https://patents.google.com/patent/US20220405565A1/en

The publication concerns timing-coded digital electrical signals, optical modulation and a receiver chain. Its precise relationship to the PTC/KKA paper remains to be examined claim-by-claim.

These are related prior patent disclosures, not proof that the patent families cover the later KKA paper, PTC chip, or any EIS implementation. A worldwide family search and official-register verification remain open. This is technical source mapping, not a freedom-to-operate opinion.

## 6. First independent review questions

1. What exact quantity is a □ b in Eq. (1): total intensity, an output-port intensity, a balanced difference, or an abstract operator whose output is subsequently read out?
2. What normalization, coupler matrix, port signs and detector arrangement derive the cross-term reduction from the full intensity expression?
3. In Eq. (3), which operand carries amplitude–phase coupling, which phase shifter drives it, and how do the non-zero initial phases enter the formal statement?
4. How do the pure-amplitude MZI/BPD multiplication embodiment (SI-1) and amplitude–phase-coupled KKA embodiment relate? Under what exact hypotheses does the former reduce to conventional product?
5. In Eq. (2), what are the tensor dimensions, contraction axes, scaling and approximation semantics? Which are source-stated and which require reconstruction?
6. Does SI-2 establish normalized SoftMax equivalence, or only an approximation under feature-distribution assumptions? Formalize the latter without strengthening it.

## 7. Execution status

| Work | Status |
|---|---|
| Publisher paper identified and inspected | COMPLETE — text extraction |
| Supplementary PDF identified and inspected | COMPLETE — text extraction |
| Exact paper/supplement binaries preserved in repo | NOT DONE |
| SHA-256 digests of exact source binaries | NOT DONE |
| Equation / section locators | IDENTIFIED — independent validation pending |
| Related Ye Tian patent publications | TWO IDENTIFIED — claim mapping pending |
| Worldwide patent-family search | OPEN |
| Optical □ / balanced readout / linear multiplication review | INITIAL SOURCE EXAMINATION ONLY |
| Current Lean declaration audit | NOT RUN |
| Independent pinned Lean reproduction | NOT RUN |
| Lean changes | NONE |
| Gate verdict | INCONCLUSIVE / NOT RUN |

No Lean theorem semantics have been changed. No independent reviewer has yet issued a review. No physical, energy, performance or fabrication claims are established by this source examination.


## 8. Source conflict added after page-image inspection — SI-13 Algorithm 3

The first text-only source review missed a material KKA pseudocode discrepancy. The publisher PDF page image for SI-13, Algorithm 3, page 28 (PDF page index 27), has now been inspected.

- Main-paper Eq. (2): the KKA expression uses optical interference for both stages: (Qᵀ □ K) □ V.
- Supplement SI-13 Algorithm 3, step 13: ComputeScores = Q □ Kᵀ.
- Supplement SI-13 Algorithm 3, step 14: Z = α × V, with the stated batch-matrix shapes.
- The SI-13 KKA forward algorithm does not define α as SoftMax or provide a clear definition for α in that step.

This confirms the discrepancy reported in the earlier EIS Lean audit. The SI-13 second-step × is not merely a conventional multiplication symbol appearing in the standard-attention algorithm; it is used specifically in the KKA forward algorithm after □-based score computation.

The correct EIS treatment is to preserve two source-faithful candidate specifications:

A. **Main-text path:** interference at both stages, as written in Eq. (2).  
B. **SI-13 path:** interference for score computation, then α × V for the weighted sum, with α unresolved.

Do not assume A and B are equivalent. Do not infer α = SoftMax, a normalized attention map, or a detector-to-field conversion unless supported by an exact source statement. Do not infer that the SI-13 × is a typo. The source authors' intended semantics remain UNKNOWN.

### Updated reviewer questions

1. Compare main-text Eq. (2) against SI-13 Algorithm 3 steps 13–14. Are the operand orientations and shapes compatible?
2. What is α in SI-13 step 14? Where is it defined in the supplement, training code, or elsewhere in the paper?
3. Does the SI-13 path implement a distinct hybrid / linear weighted-sum path, or is it intended to describe the same KKA operation as Eq. (2)?
4. If α is a detector score, what physical or mathematical map turns it into a multiplier? If it is already a weight matrix, what normalization and source evidence establish that?
5. What minimal pair of Lean specifications preserves both candidates without assuming their equivalence?

**Status update:** source discrepancy CONFIRMED from the publisher PDF page image; author intent UNRESOLVED; no Lean changes authorized.


## 9. Existing Lean evidence inventory — prior report, not independently rerun

A prior Claude-authored EIS Lean audit, dated 31 December 2026, is available in the Library as EIS-TIAN-LEAN-PARALLEL-SEMANTICS-AUDIT-001. It explicitly says it was not independently reviewed. The EIS-REPRO-001 README also records expected results from an author-run clean-room rehearsal. These are useful evidence leads, but they are not a substitute for examining the exact source bundles and independently reproducing the builds.

### 9.1 Prior declaration map (SOURCE-REPORTED)

| Source claim / formal obligation | Reported Lean declaration or module | Reported status | Traceability gap now exposed |
|---|---|---|---|
| Full field intensity expansion | PhysTianLib: interference_expansion; EISKKA: Scalar.lean / totalIntensity_eq_norms_add_cross | PROVED_KERNEL, per prior report | Need map exact statement to main Eq. (1) and distinguish total intensity from □ readout abstraction |
| Symmetry, conjugation, phase cases, zero input, bound | EISKKA Scalar.lean | PROVED_KERNEL, per prior report | Need source mapping for each theorem; no source-specific claim unless directly supported |
| Readout Y = 2R Re(A conj(B)) | PhysTianLib: tian_reads_re | PROVED_KERNEL in ideal model, per prior report | Must derive from actual coupler / port / detector convention and map to Eq. (1), not assume universal normalization |
| Three ideal phase-shifter reachability | PhysTianLib MR1 | PROVED_KERNEL, per prior report | Ideal reachability only; separate from physical heater transfer law |
| Conditional error bounds | PhysTianLib: accepted_meets | PROVED_KERNEL with limits as assumptions, per prior report | Source provenance of thresholds and exact measured-vs-assumed status required |
| Score/value reassociation | TianKKA probe: plain_reassociates, reassociates_iff, one_arm_escapes | PROVED_KERNEL, per prior report | These are EIS mathematical results for named encodings; they do not settle whether source Eq. (2) or SI-13 is the intended second stage |
| Scheduling / shared operand | TianKKA probe: conflictFree_iff, termBySlot_valid, shared_operand | PROVED_KERNEL, per prior report | Netlist and resource mapping remain separate obligations |
| Full KKA attention | Prior audit | BLOCKED | Now explicitly blocked on source conflict: main-text Eq. (2) uses □ for second step; SI-13 Alg. 3 step 14 uses α × V |

### 9.2 Reported source identities and build counts

EIS-REPRO-001 README records these frozen local snapshot identities:

- PhysTianLib: commit 2eda8972b5b06790202ff7e6e69b4ea1324df21e, 59 files.
- TianKKA: commit 952c6e0d4ff8adb756dfb499f10307c1f8054a3b.
- EISKKA repaired snapshot: commit 477e1c79bda984c3f5a3622a2dc6753124ae8639; upstream as-committed root 4b40046e011dad44a475b601d898f8df9d2de2bb; repair 95ec9d382ab5ebbe856b5dca0058ef26c705636a.

The README reports expected clean-room results of:
- PhysTianLib: 2,273 declarations, 1,201 theorems.
- TianKKA: 557 declarations, 219 theorems.
- EISKKA: 653 declarations, 199 theorems; 49 prior theorem statements, with three differences classified as renames only (undoubled crossTerm → reCross).

The separate Claude audit reports a 245-declaration / 131-theorem Lean 4.36.0 no-Mathlib local audit for its Tian parallel-semantics probe, zero sorry, no new axioms, and acceptance by leanchecker and nanoda. These counts refer to different source packages / scopes and must not be merged.

### 9.3 Material source / semantic risks to carry into the new audit

- The prior audit reports a silent factor-of-two mismatch: EISKKA Bench001A used crossTerm = Re(ab*) while Scalar.lean used 2Re(ab*). This must be resolved by naming total intensity, unscaled cross term, and detector output separately.
- The prior audit describes a “P” path from supplement Algorithm 3 using α × V and a “□” path from main Eq. (2). SI-13 page-image inspection now confirms the notation difference and shows α explicitly in step 14, but the semantics of α remain unresolved.
- Prior proofs of one-arm encoding escape and reassociation are not source-fidelity proofs. They establish statements about EIS's formal encoding assumptions.
- The older EISKKA branch audit reports multiple packaging/build failures as committed. Do not promote those files to a passing status merely because the repaired snapshot builds.

### 9.4 Current audit disposition

**SOURCE-REPORTED:** prior Lean theorem inventory, build counts, local proof statuses and package identities above.  
**NOT INDEPENDENTLY REPRODUCED IN THIS execution:** exact source bundle checkout, declaration inventory, proof replay, axiom audit and nanoda replay.  
**BLOCKED:** raw source bundles and EIS-REPRO-001 archive are not available in the current repository branch or Library retrieval result; the PR #196 workflow is still gated on adding the exact archive at reproduction/EIS-REPRO-001/repro-001.zip.  
**No theorem semantics changed.** The source discrepancy requires the next Lean audit to map both candidate KKA paths separately.
