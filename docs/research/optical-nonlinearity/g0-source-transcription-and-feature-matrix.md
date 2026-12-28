# G0 Source Transcription and Source-to-Feature Matrix

**Contract:** EIS-OPTICAL-NONLINEARITY-CONTRACTS-001  
**Revision:** G0 supplement 0.1  
**Status:** Source transcriptions prepared; partial independent LLM review recorded; G0 remains INCOMPLETE.  
**No Lean implementation or legal conclusion is made by this document.**

## 1. Source register and identity

| ID | Publication | Priority | Publication date | Listed inventors / authors | Applicant / assignee |
|---|---|---:|---:|---|---|
| S1 | WO2022016918A1, *All-optical non-linear activation function implementation method and device for optical neural network* | 2020-07-20 | 2022-01-27 | Li Qiang; Tian Ye; Liu Shengping; Zhao Yang; Wang Wei | United Microelectronics Center Co., Ltd. |
| S2 | WO2019217836A1; US20210116781A1; US11460753B2, *Systems and methods for activation functions for photonic neural networks* | 2018-05-10 | WO: 2019-11-14; US A1: 2021-04-22; US B2: 2022-10-04 | Tyler William Hughes; Momchil Minkov; Ian Williamson; Shanhui Fan | The Board of Trustees of the Leland Stanford Junior University |
| S3 | Tian et al., *Photonic transformer chip: interference is all you need*, PhotoniX 6, article 45 | N/A | 2025-10-31 | Ye Tian et al. | Academic research publication |

S1 and S2 are distinct patent families. S2's US A1 and B2 publications belong to the WO2019217836A1 family. S3 is a research paper, not a patent claim set.

## 2. S1 — WO2022016918A1: coherent-reference interference activation

**Primary publication:** https://patents.google.com/patent/WO2022016918A1/en  
**PDF:** https://patentimages.storage.googleapis.com/72/90/7c/f708c25ea18fa3/WO2022016918A1.pdf  
**Source locations:** PDF printed pages 7–8; English publication detailed-description text around the MZI embodiment; claims 1–10.

### 2.1 Source transcription

The disclosed 2×2 MZI activation embodiment gives the transfer matrix:

\[
M_{\rm MZI}
=i e^{i\theta/2}
\begin{bmatrix}
e^{i\varphi}\sin(\theta/2) & \cos(\theta/2)\\
e^{i\varphi}\cos(\theta/2) & -\sin(\theta/2)
\end{bmatrix}.
\]

The input vector is:

\[
\begin{bmatrix}E_{\rm sig}\\E_{\rm ref}e^{i\varphi_0}\end{bmatrix},
\]

where \(E_{\rm sig}\) is the signal field, \(E_{\rm ref}\) is the coherent reference-field amplitude, and \(\varphi_0\) is the relative signal/reference phase parameter in the patent's expression.

**Amplitude/phase convention for the compact intensity form:** for the compact cosine expression transcribed below, \(E_{\rm sig}\) and \(E_{\rm ref}\) are taken as real, nonnegative amplitudes; relative phases are carried in \(\varphi\) and \(\varphi_0\). For general complex phasors, use the explicit conjugate-safe expression in the independent-review reconciliation addendum; that is the preferred Lean-safe formulation. The two output fields are:

\[
E_{\rm out1}
=i e^{i\theta/2}\left(
e^{i\varphi}\sin(\theta/2)E_{\rm sig}
+e^{i\varphi_0}\cos(\theta/2)E_{\rm ref}
\right),
\]

\[
E_{\rm out2}
=i e^{i\theta/2}\left(
e^{i\varphi}\cos(\theta/2)E_{\rm sig}
-e^{i\varphi_0}\sin(\theta/2)E_{\rm ref}
\right).
\]

The patent's output-intensity expression for port 1 is:

\[
\begin{aligned}
I_{\rm out1}
&=|E_{\rm out1}|^2\\
&=\sin^2(\theta/2)I_{\rm sig}
+\sin\theta\cos(\varphi-\varphi_0)\sqrt{I_{\rm sig}}\sqrt{I_{\rm ref}}
+\cos^2(\theta/2)I_{\rm ref},
\end{aligned}
\]

with \(I_{\rm sig}=|E_{\rm sig}|^2\), \(I_{\rm ref}=|E_{\rm ref}|^2\). The conjugate operation is used in the derivation of the intensity.

**Port/order convention:** the first matrix column multiplies \(E_{\rm sig}\), the second multiplies \(E_{\rm ref}e^{i\varphi_0}\); output rows are port 1 and port 2. The global phase factor \(i e^{i\theta/2}\) has unit magnitude and therefore cancels in output intensity.

### 2.2 Important mathematical interpretation

For fixed \(\varphi,\theta,E_{\rm ref},\varphi_0\), the complex output-field map from \(E_{\rm sig}\) to \(E_{\rm out1}\) is **affine** (a signal-dependent term plus a fixed coherent-reference offset), not a nonlinear complex-field map in the ordinary sense. The joint two-input map is linear in the pair of complex input fields for fixed phase settings. The output intensity, however, contains the signal/reference cross term and is nonlinear as a function of signal amplitude/intensity when the reference and phase settings are held fixed.

Therefore the future Lean contract must distinguish:
- the linear 2×2 field transfer;
- the affine single-signal-field map when the reference is fixed;
- the intensity response including the coherent cross term;
- any subsequent detector/re-encoding operation.

Do not use merely “not complex-linear” as a proof of a nonlinear optical-field transfer: an affine offset is not sufficient evidence of nonlinear dependence. Formalize the actual observable and the intended input variable.

### 2.3 Claims versus embodiments

| Feature | Claim status | Description/embodiment status |
|---|---|---|
| Signal field plus coherent reference field | Claim 1 method; claim 8 device | Core disclosed architecture |
| First phase-shifting module acting on at least one field | Claims 1, 3, 8, 9 | One or two phase shifters described |
| Optical interference module | Claims 1, 8 | Core disclosed architecture |
| MZI with first and second beam splitters and second phase-shifting module | Dependent claims 4 and 9 | Specific MZI embodiment |
| Third beam splitter alternative | Dependent claims 5 and 10 | Alternative interference-module embodiment |
| Adjust relative phase, reference intensity, phase-shifter parameters | Dependent claim 6 | Reconfigurability described |
| Continuous fixed-intensity coherent reference | Dependent claim 7 | A particular reference-source embodiment |
| Directional coupler or MMI implementation | Not independently required by the broad independent method claim | Described as possible beam-splitter implementations |
| Thermo-optic, electro-optic, or phase-change phase shifter | Not an independent-claim limitation | Optional technology examples |
| Wavelength-division multiplexing | Not an independent-claim limitation | Described multi-wavelength use |
| Detector driving a next layer | Not a required limitation of claim 1 | Optional downstream integration |

Claim 1 is the independent method claim. Claim 8 is the independent device claim. Claims 2–7 and 9–10 add dependent limitations. This table is a technical claim-feature map, not a legal claim construction.

## 3. S2 — Stanford WO2019217836A1 family: tapped O/E/O activation

**PCT publication:** https://patents.google.com/patent/WO2019217836A1/en  
**US application publication:** https://patents.google.com/patent/US20210116781A1/en  
**US grant:** https://patents.google.com/patent/US11460753B2/en  
**Source locations:** US20210116781A1 detailed description paragraphs [0037]–[0043], equations (4)–(9); claims 1–8.

### 3.1 General pathway and equations

The disclosed pathway taps a fraction of the optical input, converts the tapped power to an electrical signal, optionally conditions/amplifies that signal, and uses it to phase-modulate the delayed remaining optical field through an interferometer.

Using the patent's symbols, the O/E current and voltage are described as:

\[
I_{\rm pd}=\mathcal R\,\alpha |z|^2,
\qquad
V_G=G\,\mathcal R\,\alpha |z|^2,
\]

where \(\mathcal R\) is photodetector responsivity, \(\alpha\) is the tapped fraction, and \(G\) is the electrical gain convention used in the specification.

The phase shift in Eq. (4) is:

\[
\Delta\phi
=\frac{\pi}{V_\pi}
\left[V_b+H\!\left(G\mathcal R\alpha|z|^2\right)\right].
\]

The MZI transmission in Eq. (5) is:

\[
t_{\rm MZI}
=j\exp\!\left(-j\frac{\Delta\phi}{2}\right)
\cos\!\left(\frac{\Delta\phi}{2}\right).
\]

The general activation form in Eq. (6) is:

\[
f(z)=j\sqrt{1-\alpha}\,
\exp\!\left[-\frac{j}{2}
\left(\phi_b+\pi\frac{H(G\mathcal R\alpha|z|^2)}{V_\pi}\right)\right]
\cos\!\left[\frac{1}{2}
\left(\phi_b+\pi\frac{H(G\mathcal R\alpha|z|^2)}{V_\pi}\right)\right]z,
\]

with Eq. (7):

\[
\phi_b=\pi\frac{V_b}{V_\pi}.
\]

### 3.2 Simplified Eq. (8) and phase gain Eq. (9)

The publication explicitly states the simplification \(H(V_G)=V_G\), i.e. no additional nonlinear signal conditioning is applied. Under this simplification, and neglecting saturation effects in the O/E conversion stage, Eq. (8) is:

\[
f(z)=j\sqrt{1-\alpha}\,
\exp\!\left[-j\left(\frac{g_\phi|z|^2}{2}+\frac{\phi_b}{2}\right)\right]
\cos\!\left(\frac{g_\phi|z|^2}{2}+\frac{\phi_b}{2}\right)z.
\]

Eq. (9) defines:

\[
g_\phi=\frac{\pi\alpha G\mathcal R}{V_\pi}.
\]

The PDF glyph for photodetector responsivity is \(\mathcal R\). The equation and symbol must be checked against the PDF, not reconstructed solely from HTML text extraction.

**Parameter map:**
- \(z\): input optical modal amplitude.
- \(\alpha\): fraction of input optical power tapped into the O/E branch; the remaining field amplitude carries the factor \(\sqrt{1-\alpha}\).
- \(\mathcal R\): photodetector responsivity.
- \(G\): O/E electrical gain.
- \(V_b\): electrical bias voltage.
- \(V_\pi\): phase-modulator voltage required for a \(\pi\) phase shift.
- \(H\): optional nonlinear electrical signal conditioner.
- \(\phi_b=\pi V_b/V_\pi\): phase contribution from bias.
- \(g_\phi\): phase gain per input optical power under the simplified linear-conditioner model.

**Simplifications/exclusions in Eq. (8):**
1. Input optical power is normalized as \(|z|^2\).
2. The electrical conditioner is the identity: \(H(V_G)=V_G\).
3. Saturating effects in the photodetector/amplifier O/E stage are neglected.
4. The equation represents an ideal transfer function; delay matching, finite bandwidth, noise, quantization and device nonidealities are not thereby proved absent.
5. The optical tap causes the explicit remaining-field amplitude factor \(\sqrt{1-\alpha}\).

### 3.3 Claims versus embodiments

| Feature | Claim status | Description/embodiment status |
|---|---|---|
| Directional coupler splits optical input into O/E branch and delayed optical branch | Independent claim 1 | Core claimed circuit topology |
| O/E conversion drives phase shifter on delayed signal | Independent claim 1 | Core claimed functional relation |
| Nonlinear signal conditioner | Independent claim 1 | Dependent claim 2 specifies nonlinear voltage transformation |
| Static bias voltage | Dependent claim 3 | Optional embodiment |
| Phase shifter embedded in interferometer | Dependent claim 4 | Optional embodiment |
| MZI | Dependent claim 5 | Specific interferometer embodiment |
| Photodetector | Dependent claim 6 | Specific O/E implementation |
| Signal amplifier | Dependent claim 7 | Specific O/E implementation |
| Semiconductor optical amplifier | Dependent claim 8 | Specific amplifier embodiment |
| Eq. (8) compact closed-form response | Not separately recited as an independent claim limitation | Simplified mathematical embodiment with \(H(V_G)=V_G\) and neglected saturation |

The independent claim is a circuit claim. The exact Eq. (8) transfer function is a disclosed model/embodiment, not a replacement for the claim language. This table is a technical claim-feature map, not a legal claim construction.

## 4. S3 — Tian et al. 2025 KKA: research-paper feature map

**Paper:** https://link.springer.com/article/10.1186/s43074-025-00182-7  
**Publication date:** 2025-10-31  
**Source locations:** Eq. (1), Eq. (2), KKA principle/hardware architecture discussion, and supplementary material SI-2 (not yet retrieved in this work).

The paper's scalar interference expression is:

\[
a\square b=|a|^2+|b|^2+2\operatorname{Re}(ab^*).
\]

It describes balanced photodetection as a means to remove the constant intensity-superposition terms and retain the interference cross term. Keep the convention explicit: the full cross term is \(2\operatorname{Re}(ab^*)\); the paper's simplified proportional expression omits the factor 2 when writing a proportionality to \(\operatorname{Re}(ab^*)\).

The attention relation in Eq. (2) is:

\[
\operatorname{SoftMax}(Q^T K/\sqrt d)V
\sim
(Q_{\rm KKA}^T\square K_{\rm KKA})\square V_{\rm KKA}.
\]

The paper says the **sum of optical interference outputs** can serve as an effective non-bias approximation to SoftMax from the perspective of RFF theory. It does not establish a generic row-wise normalization replacement. Exact tensor operator semantics, the supplementary SI-2 derivation, and the shape/encoding interpretation remain open for EIS.

| Feature | Source status | EIS interpretation boundary |
|---|---|---|
| Full coherent intensity plus cross term | Paper Eq. (1) | Mathematical scalar identity |
| Balanced photodetection isolates signed cross term | Paper discussion around Eq. (1) | Detector architecture/measurement convention; factor-of-two must be explicit |
| Amplitude/phase coupling associated with KKR | Paper introduction and KKA principle | Physical field-generation relation still needs a device-specific model |
| Optical interference as MAC-like operation | Paper Eq. (2) and hardware discussion | Does not settle exact tensor axes, reductions or data encoding |
| RFF-inspired approximation to SoftMax by summed interference outputs | Paper main text; refers to SI-2 | Exact derivation and error bound not yet transcribed; SI-2 remains outstanding |
| KKA prototype and scale projections | Paper experimental/scaling sections | Source-reported research claims, not EIS measurements |

No patent independent/dependent claim categories apply to S3. Do not describe paper features as patent claims.

## 5. Cross-source feature matrix

| Technical feature | WO2022016918A1 | Stanford WO2019217836A1 family | Tian et al. 2025 KKA |
|---|---|---|---|
| Signal optical field | Yes; independent method/device claims | Yes; independent circuit claim | Yes; runtime optical fields |
| Coherent reference input | Yes; independent method claim 1 | Not the core claim topology | Interfering operand fields |
| Optical tap to electrical path | Not required by independent claim | Yes; independent circuit claim | Not the defining KKA attention path |
| Electrical conditioning/bias | Not required by independent claim | Conditioner in claim 1; bias dependent claim 3 | Not the defining KKA scalar mechanism |
| Delayed optical path | Not required by independent claim | Yes; independent circuit claim | Not specified as the KKA mathematical principle |
| MZI | Dependent embodiment | Dependent claim 5 | Prototype uses MZI array |
| Interference cross term | In output intensity equation | MZI intensity modulation | Eq. (1), balanced detection |
| Reconfigurable phase parameters | Dependent claim/description | Bias and modulator parameters in description | Programmable phase shifters in hardware |
| RFF/SoftMax approximation | No | No | Yes, paper Eq. (2)/main text; SI-2 outstanding |
| Mathematical object to formalize first | 2×2 field transfer plus output intensity | O/E/O transfer chain plus Eq. (8) special case | Interference scalar plus field-generation/coupling and RFF/tensor composition |

## 6. Independent-review packet

The supplied DeepSeek review accepted the source-attribution correction, rejected monotonicity as a Kramers–Kronig surrogate, rejected deriving KKA nonlinearity from the bilinear cross-term alone, and corrected the SoftMax/RFF framing. That is useful design review. It does **not** by itself constitute an independent transcription review of the equations and claim matrix in this supplement.

Reviewer instructions:
1. Independently open the primary WO2022016918A1 PDF, printed pages 7–8, and recalculate the matrix-vector multiplication and output intensity. Report any sign, phase, port-order or factor errors.
2. Independently open the US20210116781A1 PDF, printed page 4 (equations 4–9), and verify every symbol in Eq. (8)/(9), especially \(\mathcal R\), \(G\), \(\alpha\), \(V_\pi\), \(V_b\), and the identity-conditioner assumption.
3. Check the independent and dependent claim classification against the published claims, not only the detailed description.
4. Check the KKA Eq. (1)/(2) transcription against the paper and explicitly identify which details require SI-2.
5. Treat the source-feature matrix as a technical map only; do not offer a legal novelty, validity, infringement or FTO opinion.
6. Return PASS, CHANGES_REQUIRED, or INCONCLUSIVE for each section, with exact source locations and a corrected equation/table if needed.

**Reviewer status:** PENDING. No independent reviewer execution is claimed in this commit.

## 7. G0 status

- Source identities and family separation: **recorded and cross-checked against the publication records**.
- S1 transfer matrix and output intensity: **transcribed from the primary patent PDF; independent model recomputation PASS for internal algebra; reviewer exact formula-image comparison INCONCLUSIVE**.
- S2 Eqs. (4)–(9), parameters and simplifications: **transcribed from the primary US application PDF; independent symbol review pending**.
- S1/S2 claim-feature distinction: **mapped from published claims; independent review pending**.
- S3 Eq. (1)/(2) and KKA/RFF framing: **transcribed from the main paper; SI-2 not retrieved**.
- Independent reviewer: **DeepSeek independent model review received; partial scope only; exact source-access limits recorded in `g0-deepseek-independent-review-record-002.md`**.
- Lean namespaces/typechecking: **NOT STARTED**.
- Physical refinement, PDK mapping, layout, GDS/OASIS, measurement and tape-out: **NOT STARTED / NOT AUTHORIZED**.

G0 is **INCOMPLETE** until an independent reviewer checks the transcriptions and the KKA SI-2 dependency is either retrieved or explicitly accepted as an open item for a narrower G0 scope.


## 8. Independent model review record

DeepSeek independently reviewed the G0 source transcription and reconciliation addendum at commit `ce5dce19e7b29c0931dee2bab62f46effb0ab1cb`. Its report is preserved in `g0-deepseek-independent-review-record-002.md`. The review confirms S1 internal matrix algebra and the general complex-phasor intensity expansion, but did not independently retrieve the WO formula images or the published claims text. Its inability to retrieve those items is not a negation of the earlier EIS source inspection; it is an explicit limit on the independent review. G0 remains INCOMPLETE.
