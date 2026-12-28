# G0 Independent Review Reconciliation 001

**Contract:** EIS-OPTICAL-NONLINEARITY-CONTRACTS-001  
**Revision:** 0.1  
**Review input:** DeepSeek report supplied by the EIS human author, reviewing G0 supplement commit ce5dce19e7b29c0931dee2bab62f46effb0ab1cb.  
**Status:** Partial source review incorporated; G0 remains INCOMPLETE.  
**Evidence note:** The DeepSeek findings below are attributed to its supplied report. This EIS execution did not independently retrieve/hash SI-2 or the WO formula-image PDF.

## 1. Review disposition

| Source | Equation review | Claim review | Current disposition |
|---|---|---|---|
| S1 — WO2022016918A1 | Internal algebra PASS; exact match to primary PDF INCONCLUSIVE | INCONCLUSIVE; claims text unavailable to reviewer | CHANGES_REQUIRED |
| S2 — Stanford WO2019217836A1 family | Eqs. (4)–(9) PASS per reviewer | INCONCLUSIVE; claims text unavailable to reviewer | Equations accepted provisionally; claims open |
| S3 — Tian et al. 2025 KKA | Main paper Eqs. (1)/(2) and SI-2 reported PASS | N/A | SI-2 review item closed provisionally |

This is a technical source-review record, not a legal opinion on novelty, validity, infringement or freedom to operate. It is not Lean typecheck evidence.

## 2. S1 correction — complex-phasor convention

The port-1 field derived from the transcribed matrix is:

\[
E_{\rm out1}=i e^{i\theta/2}\left(
e^{i\varphi}\sin(\theta/2)E_{\rm sig}
+e^{i\varphi_0}\cos(\theta/2)E_{\rm ref}
\right).
\]

For general complex phasors, expansion gives:

\[
I_{\rm out1}=
\sin^2(\theta/2)|E_{\rm sig}|^2+
\cos^2(\theta/2)|E_{\rm ref}|^2+
\sin\theta\,\operatorname{Re}\!\left(
e^{i(\varphi-\varphi_0)}E_{\rm sig}E_{\rm ref}^{*}
\right).
\]

The compact expression

\[
\sin\theta\cos(\varphi-\varphi_0)
\sqrt{I_{\rm sig}I_{\rm ref}}
\]

is valid only when \(E_{\rm sig}\) and \(E_{\rm ref}\) are real, nonnegative amplitudes and their phases are represented in \(\varphi,\varphi_0\), or under an equivalent explicit phase-absorption convention. The source transcription must state that convention; the general complex expression should remain the Lean-safe formulation until the original PDF notation is checked.

The reviewer independently expanded the transcribed field and found the cross term above. It also reported the matrix columns are orthonormal and the global prefactor has unit modulus. This establishes internal consistency of the transcription, not exact correspondence to the inaccessible formula image in the WO PDF.

**Status:** internal algebra PASS; exact publication transcription INCONCLUSIVE; phase-convention clarification REQUIRED and recorded here.

## 3. S2 — Stanford family

DeepSeek reports verifying Eqs. (4)–(9) against US20210116781A1 description paragraphs [0037]–[0043]:
- Eq. (4) phase shift with bias and conditioned O/E voltage;
- Eq. (5) MZI transmission;
- Eq. (6) general activation;
- Eq. (7) bias phase;
- Eq. (8) identity conditioner \(H(V_G)=V_G\) and neglected O/E saturation;
- Eq. (9) \(g_\phi=\pi\alpha G\mathcal R/V_\pi\).

The responsivity symbol is \(\mathcal R\), despite the HTML rendering reportedly dropping the glyph. The reviewer did not retrieve the claims text; independent/dependent claim classifications remain INCONCLUSIVE.

**Status:** equation transcription PASS as reviewer-reported; claim matrix OPEN.

## 4. S3 — Tian KKA and SI-2

DeepSeek reports retrieving the main-paper PDF and SI-2 at:

https://static-content.springer.com/esm/art:10.1186/s43074-025-00182-7/MediaObjects/43074_2025_182_MOESM1_ESM.pdf

The supplied report transcribes:

- Main paper Eq. (1): \(a\square b=|a|^2+|b|^2+2\operatorname{Re}(ab^*)\), with balanced detection isolating a cross-term proportional to \(\operatorname{Re}(ab^*)\).
- Main paper Eq. (2): \(\operatorname{SoftMax}(Q^T K/\sqrt d)V\sim(Q_{\rm KKA}^T\square K_{\rm KKA})\square V_{\rm KKA}\).
- SI-2 Eq. (S5): a Gaussian random-feature expectation involving paired exponential features:
  \[
  \mathbb E_{\omega\sim\mathcal N(0,I_d)}
  \left[
  e^{\omega^Tq-\lVert q\rVert^2/2}
  e^{\omega^Tk-\lVert k\rVert^2/2}
  \right],
  \]
  with a finite-sample estimator using \(1/\sqrt m\) per feature factor (thus \(1/m\) for their product).
- SI-2 Eq. (S6): complex substitutions \(q\mapsto iq\), \(k\mapsto-ik\), followed by taking the real part.
- \(m\ll d\); Gaussian-like q/k distribution assumptions; Fig. S5 distributions centered near 0.6.
- No dimension reduction or low-rank approximation is introduced; the stated \(O(N^2)\) complexity remains.
- Main-paper text says the \(\sqrt d\) scaling becomes unnecessary in this KKA approximation; SI-2 Eq. (S5) correspondingly omits \(1/\sqrt d\).

**Interpretation constraint:** the “rational error” statement is statistical and distribution-dependent, not a deterministic universal error bound. Any future RFF approximation contract must type its probability/distribution assumptions, sampling procedure, approximation metric and statistical tolerance explicitly. It must not be silently recast as a row-wise normalization theorem.

**Status:** SI-2 retrieval/characterization CLOSED provisionally on the basis of the reviewer report. EIS has not yet recorded the SI-2 PDF hash or independently checked its page images; that provenance task remains open but does not block the source-review interpretation.

## 5. Updated G0 disposition

- S1 source identity: recorded.
- S1 internal matrix/output algebra: PASS.
- S1 exact matrix/sign/port-order match to primary PDF formula image: INCONCLUSIVE.
- S1 real-amplitude phase convention: clarified.
- S1 published claims classification: INCONCLUSIVE.
- S2 equations (4)–(9): PASS per independent reviewer report.
- S2 published claims classification: INCONCLUSIVE.
- S3 main-paper equations and SI-2 RFF framing: PASS per independent reviewer report.
- SI-2 open item: CLOSED provisionally; local file hash still unrecorded.
- Lean definitions/typechecking: NOT STARTED.
- Physical refinement, PDK mapping, layout, GDS/OASIS, measurement and tape-out: NOT STARTED / NOT AUTHORIZED.

**Overall G0: INCOMPLETE.** The remaining source blockers are the exact WO formula-image match and both patent claims-text checks. Do not start normative Lean formalization until those are resolved or the human author explicitly narrows and accepts the G0 exit scope.

## 6. Remaining source tasks

1. Obtain a readable primary WO2022016918A1 PDF or formula-image extraction for printed pages 7–8; verify matrix signs, phase factors, port order and exact symbols.
2. Retrieve and independently check the published claims text for WO2022016918A1 and WO2019217836A1 (or the corresponding US publication claims).
3. When SI-2 is placed in the EIS evidence workspace, record its SHA-256 and exact page mapping.
4. Reconcile any corrections in the source register and acceptance-gates document.
5. Only then seek human authorization to close G0 and begin separate Lean namespaces.

**Boundary:** no legal opinion, no Lean implementation, no PDK mapping, no GDS/OASIS and no tape-out action.
