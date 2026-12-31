# EIS-TIAN-PHYSICS-TRANSCRIPTION-001

**Earth ICT, SPC (EIS)**  
**Version:** 0.1.0  
**Status:** ASSIGNED SPECIFICATION — execution not yet performed  
**Specialist role:** `eis.specialist.tian`  
**Qualification gate:** TS-G0 / TS-G1 / TS-G2 (bounded first task)  
**Related contract:** `EIS-KKA-OPERATOR-BOUNDARY-001`

## 1. Assignment

Determine, from pinned published sources, what physical and mathematical operation underlies the 2025 photonic transformer chip's amplitude–phase-coupled interference primitive. Transcribe a bounded set of equations and classify the physical principles without extending the sources or claiming complete attention equivalence.

This is the first qualification task for the Tian-specialist role. It is not evidence that a service has been deployed or qualified.

## 2. Pinned source packet

Use publisher/version-of-record sources. Record retrieval date, exact edition, relevant pages/equations, and SHA-256 for any downloaded source bytes retained by EIS. Do not redistribute supplementary material unless its licence/permissions permit it.

| ID | Source | Use | Custody status |
|---|---|---|---|
| TIAN-SRC-2025-MAIN | Tian et al., “Photonic transformer chip: interference is all you need,” PhotoniX 6, 45 (2025), DOI: `10.1186/s43074-025-00182-7`, version of record published 31 Oct 2025. https://doi.org/10.1186/s43074-025-00182-7 | Primary PTC/KKA source; especially Eqs. (1) and (2), the MZI-A1/B1 discussion, balanced detection, experiment and implementation description | Publisher open-access article; DOI and version-of-record pinned. Local byte hash not yet recorded. |
| TIAN-SRC-2025-SI | Supplementary material 1 linked from the 2025 Springer Nature article landing page | Source details behind the main article, including device/experimental and RFF derivations where present | Publisher advertises supplementary material. Access is to be checked at execution; download/hash/licence status NOT YET RECORDED. Do not assume unavailable or assume redistribution rights. |
| TIAN-SRC-2023-MAIN | Tian et al., “Photonic Neural Networks with Kramers–Kronig Activation,” Advanced Photonics Research 4 (2023), DOI: `10.1002/adpr.202300062`. https://doi.org/10.1002/adpr.202300062 | Prior KKA physical activation work; especially Eqs. (1)–(4), discussion of causal KKR and device-specific EAM model | Publisher open-access article; DOI pinned. Local byte hash not yet recorded. |
| TIAN-SRC-2023-SI | `adpr202300062-sup-0001-SuppData-S1.pdf`, linked from the 2023 Wiley article | Supporting derivations and experimental details relevant to the earlier KKA mechanism | Publisher lists a 1.7 MB supplement. Access is to be checked; download/hash/licence status NOT YET RECORDED. |

**Source handling rule:** If an SI file cannot be accessed, record `BLOCKED` with the publisher URL and retrieval evidence. Do not substitute a third-party copy or reconstruct missing contents from secondary descriptions. If SI is accessible, record its exact filename, publisher origin, byte count, SHA-256 and licence/permission status in the source manifest. A DOI pins the publication identity, not the bytes downloaded by a particular execution.

## 3. Bounded questions

1. Transcribe the 2025 Eq. (1) interference expression exactly and state what is omitted when the text reduces the expression to the real cross-term.
2. Derive the ideal balanced-detection difference only after stating the assumed two-port field and detector normalization. Identify the exact scale factor under those assumptions.
3. Transcribe the 2025 Eq. (2) attention-level expression, preserving the authors' approximation symbol and definitions of Q, K, V, and their KKA counterparts.
4. Explain the 2025 A1/B1 example: which field is phase-modulated, which is amplitude–phase-coupled in the described example, which internal phase shifter is varied, and what input-dependent term is identified.
5. Compare this with the 2023 KKA source: identify the EAM-based amplitude/phase relation and the role of causality/KKR. Do not generalize the EAM-specific Eq. (1)–(3) to all MZI, MRR or modulator implementations without evidence.
6. Classify each physical principle and architectural combination using the taxonomy in `EIS-TIAN-SPECIALIST-001`.
7. State what the sources do **not** establish about detector nonidealities, arbitrary-device transfer functions, exact SoftMax equivalence, or EIS's own implementation.

## 4. Required deliverables

The specialist must return:
- equation transcription with exact source/page/equation references;
- convention register (phasor/time convention, conjugation, phase, units and normalization);
- an assumption and UNKNOWN register;
- source-to-claim matrix;
- physics classification with justification and confidence;
- short derivation of the ideal balanced-detector expression under explicitly stated assumptions;
- distinction between `KKA_PHYSICAL_PRIMITIVE` and `KKA_ATTENTION_OPERATOR`;
- machine-readable artifact manifest with hashes for produced artifacts and source-byte hashes only where lawful bytes were actually obtained;
- execution identity (service/model/adapter/protocol versions), timestamps and tool transcript;
- limitations and suggested independent challenge cases.

No Lean formalization, PTC netlist reconstruction, KKA tensor reconstruction, layout generation, PDK selection or fabrication task is included in this first assignment.

## 5. Required epistemic labels

Every substantive statement must be tagged as one of:
`SOURCE_REPORTED`, `DERIVED`, `ASSUMED`, `UNKNOWN`, `INCONCLUSIVE`, or `BLOCKED`.

Do not report a claim as MEASURED by EIS merely because the paper reports a measurement. Use `SOURCE_REPORTED_MEASUREMENT` or cite the source's experimental result.

## 6. Independent examination

The independent examiner receives the same pinned source packet and assignment, but not the specialist's equation transcription or conclusions before completing an independent first pass.

The examiner must:
1. independently transcribe Eqs. (1) and (2) from the 2025 paper;
2. independently derive the ideal balanced-detector scale factor from the stated port convention;
3. compare the 2025 A1/B1 description with the source text/figure;
4. inspect the 2023 EAM/KKR equations and identify the scope of their assumptions;
5. challenge at least one tempting overclaim (e.g. exact SoftMax equivalence, universal quarter-point condition, or universal MZI transfer law);
6. record agreements, discrepancies, unresolved ambiguities and corrected artifacts.

The producer cannot act as the independent examiner for its own result. Conductor preserves both submissions and their hashes. Human governance decides whether the qualification gate advances.

## 7. Acceptance criteria

- Every equation matches the pinned source, including notation and approximation/equality symbols.
- Every derived expression states its field, splitter and detector assumptions.
- No missing SI content is invented or inferred.
- The 2023 KKA activation work is distinguished from the 2025 PTC attention architecture.
- Established physics is not mislabeled as newly discovered physics.
- Primitive-level evidence is not represented as proof of the complete attention operator.
- Independent transcription reproduces the source equations and either agrees with or explicitly resolves each derivation.
- All artifacts are attributable, hashed and replayable to the extent supported by the execution environment.

**Initial status:** ASSIGNMENT SPECIFIED; SPECIALIST EXECUTION NOT STARTED; INDEPENDENT EXAMINATION NOT STARTED; QUALIFICATION NOT GRANTED.

## 8. First execution order

1. Verify and preserve the source packet and lawful SI access.
2. Execute the bounded specialist transcription/classification.
3. Preserve the unedited producer artifacts.
4. Assign an independent examiner to reproduce from the same sources.
5. Reconcile discrepancies without overwriting the original submissions.
6. Submit the complete evidence bundle to Conductor for evidence-state review; do not self-accept.
