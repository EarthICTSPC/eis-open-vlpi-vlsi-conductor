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

The source inspection so far does NOT establish a second KKA operator called × that competes with the paper's □.

The source distinction is:

1. □ is explicitly defined in main-text Eq. (1) as the optical interference expression and is used in Eqs. (2) and (3) to define KKA.
2. Ordinary multiplication appears in the conventional attention equations, the RFF derivation, and the linear MZI/BPD multiplication embodiment.
3. The PTC can implement a linear product under particular modulation settings. The main paper says that when both signals are purely amplitude-modulated, time-integrated interference corresponds to matrix-vector products. KKA intentionally uses amplitude–phase coupling to introduce a nonlinear response.

Therefore EIS should formalize optical interference, balanced-detector readout, and conventional linear multiplication as separate typed mathematical objects. The bridge between them must be derived from explicit encoding, scattering/readout convention and modulation assumptions. Do not preserve a false “two source-defined KKA operators” narrative merely because earlier EIS shorthand used it.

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
