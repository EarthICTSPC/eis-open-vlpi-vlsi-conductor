# G0 Source Recovery and KKA Terminology Addendum 002

**Contract:** EIS-OPTICAL-NONLINEARITY-CONTRACTS-001  
**Revision:** 0.2  
**Date:** 2026-12-28  
**Status:** Primary S1 formula pages recovered and inspected; published S1/S2 claims text reviewed; G0 remains INCOMPLETE pending independent human/technical review and remaining custody tasks.

## 1. Scope and evidence distinction

This addendum records a direct inspection in this EIS session of:
- the original WO2022016918A1 publication PDF, printed pages 7–8;
- the published claims text for WO2022016918A1;
- the published claims text for the Stanford WO2019217836A1 family;
- the Tian et al. 2025 KKA article text concerning SoftMax omission, amplitude/phase coupling, detector readout, phase-programming precision, and the analog interface.

This is a source reconciliation, not a legal opinion, not independent review by a second human, and not Lean verification. The patent translations displayed by Google Patents are machine-rendered English translations of the published Chinese source; claim interpretation must ultimately be checked against the authoritative publication and relevant jurisdictional prosecution record.

## 2. S1 — WO2022016918A1 original formula pages

**Primary PDF:** https://patentimages.storage.googleapis.com/72/90/7c/f708c25ea18fa3/WO2022016918A1.pdf  
**Publication page:** https://patents.google.com/patent/WO2022016918A1/en  
**Inspected locations:** printed page 7 (PDF page index 8), printed page 8 (PDF page index 9).

### 2.1 Matrix and field outputs — printed page 7

The original printed page 7 shows:

\[
M_{\rm MZI}=i e^{i\theta/2}
\begin{bmatrix}
e^{i\varphi}\sin(\theta/2)&\cos(\theta/2)\\
e^{i\varphi}\cos(\theta/2)&-\sin(\theta/2)
\end{bmatrix}.
\]

The input vector is \([E_{\rm sig},\ E_{\rm ref}e^{i\varphi_0}]^T\). Thus:

\[
\begin{bmatrix}E_{\rm out1}\\E_{\rm out2}\end{bmatrix}
=i e^{i\theta/2}
\begin{bmatrix}
e^{i\varphi}\sin(\theta/2)&\cos(\theta/2)\\
e^{i\varphi}\cos(\theta/2)&-\sin(\theta/2)
\end{bmatrix}
\begin{bmatrix}E_{\rm sig}\\E_{\rm ref}e^{i\varphi_0}\end{bmatrix}.
\]

Equivalently:

\[
E_{\rm out1}=i e^{i\theta/2}
\left(e^{i\varphi}\sin(\theta/2)E_{\rm sig}
+e^{i\varphi_0}\cos(\theta/2)E_{\rm ref}\right),
\]

\[
E_{\rm out2}=i e^{i\theta/2}
\left(e^{i\varphi}\cos(\theta/2)E_{\rm sig}
-e^{i\varphi_0}\sin(\theta/2)E_{\rm ref}\right).
\]

**Transcription disposition:** the matrix, global phase, row/port order, column/input order, and phase placement in the earlier G0 supplement match the original printed page 7. The previous status “exact publication transcription INCONCLUSIVE” is superseded by “direct source visual match PASS” for this displayed embodiment.

### 2.2 Port-1 intensity — printed page 8

The original printed page 8 gives:

\[
\begin{aligned}
I_{\rm out1}
&=|E_{\rm out1}|^2\\
&=\sin^2(\theta/2)I_{\rm sig}
+\sin\theta\cos(\varphi-\varphi_0)\sqrt{I_{\rm sig}}\sqrt{I_{\rm ref}}
+\cos^2(\theta/2)I_{\rm ref}.
\end{aligned}
\]

Here \(I_{\rm sig}=|E_{\rm sig}|^2\), \(I_{\rm ref}=|E_{\rm ref}|^2\), and the printed page identifies the asterisk as complex conjugation.

For unrestricted complex phasors, the equivalent safe expansion is:

\[
I_{\rm out1}
=\sin^2(\theta/2)|E_{\rm sig}|^2
+\cos^2(\theta/2)|E_{\rm ref}|^2
+\sin\theta\,\operatorname{Re}
\left(e^{i(\varphi-\varphi_0)}E_{\rm sig}E_{\rm ref}^{*}\right).
\]

The patent's compact cosine expression follows when the signal and reference amplitudes are represented as real nonnegative magnitudes and their relative phase is carried by \(\varphi-\varphi_0\). The general complex-phasor expression is the preferred formal base; the compact expression should be derived under explicit phase-convention hypotheses.

**Mathematical boundary:** for fixed phase settings and fixed reference, the output field is affine in the signal field. The output intensity contains the signal/reference interference cross term and is nonlinear as a function of signal amplitude/intensity. Do not call the fixed-reference field map itself a nonlinear complex-field map.

### 2.3 S1 published claims text

The published claims section is available in the Google Patents rendering (claims 1–10; source text translated from Chinese):
https://patents.google.com/patent/WO2022016918A1/en

Technical claim-feature classification from the published claims text:
- Claim 1: independent method claim; coherent signal and reference fields, first phase-shifting module, optical interference module, nonlinear optical output.
- Claims 2–7: dependent method claims; claim 3 specifies one or two first phase shifters; claim 4 specifies an MZI with first/second beam splitters and second phase-shifting module; claim 5 provides a third-beam-splitter alternative; claim 6 recites adjustment of phase difference/reference intensity/phase-shifter parameters; claim 7 recites a fixed-intensity continuous coherent reference.
- Claim 8: independent device claim; first phase-shifting module plus optical interference module.
- Claims 9–10: dependent device claims specifying MZI/second phase-shifting module and third-beam-splitter alternatives.

The detailed-description examples of directional couplers/MMIs, thermo-optic/electro-optic/phase-change devices, WDM operation, and optional detector/re-encoding are not automatically limitations of independent claims 1 or 8.

**S1 claim-text disposition:** published claims text located and mapped at a technical level. This is not legal claim construction.

## 3. S2 — Stanford WO2019217836A1 published claims

**PCT publication:** https://patents.google.com/patent/WO2019217836A1/en  
**US application publication:** https://patents.google.com/patent/US20210116781A1/en  
**US grant:** https://patents.google.com/patent/US11460753B2/en

The published WO claims text identifies:
- Claim 1 as the independent optical activation circuit claim, including a directional coupler, O/E conversion circuit, time-delay element, nonlinear signal conditioner, and phase shifter. The coupler routes a first portion to O/E conversion and a second portion to the delay; the O/E electrical signal activates the phase shifter on the delayed optical signal.
- Claim 2: nonlinear transformation of the voltage by the nonlinear signal conditioner.
- Claim 3: static bias voltage.
- Claim 4: phase shifter embedded in an interferometer.
- Claim 5: MZI.
- Claim 6: photodetector implementation of O/E conversion.
- Claim 7: signal amplifier.
- Claim 8: semiconductor optical amplifier.

This confirms the prior technical claim-feature map's essential distinction: Stanford's independent claim is an O/E/O feedback-style activation circuit, not a purely all-optical coherent-reference interference primitive. The compact Eq. (8) model remains a specification embodiment with an identity conditioner and neglected saturation, not an independent-claim limitation.

**S2 claim-text disposition:** published claims text located and mapped at a technical level. The equation review Eqs. (4)–(9) remains attributed to the previously supplied DeepSeek review report; this addendum does not claim a fresh PDF glyph-by-glyph verification of those equations.

## 4. S3 — KKA wording correction from human feedback

The human feedback from Dr. Ted G. Lewis is adopted as a terminology correction, subject to preserving the distinction between his interpretation and the paper's own wording.

The Tian paper states that KKA omits the explicit SoftMax operation and describes interference as approximating the SoftMax operation from the perspective of RFF theory. It also describes the sum of optical interference outputs as an effective non-bias approximation. See:
https://link.springer.com/article/10.1186/s43074-025-00182-7

Preferred EIS wording:

> KKA does not compute conventional SoftMax. It produces interference-derived, phase-dependent nonlinear logit-like scores and uses them in an alternative attention computation without the conventional exponential-and-row-normalization SoftMax stage. The paper argues that the amplitude/phase-coupling nonlinearity and summed interference outputs can provide an effective approximation to SoftMax's contribution to attention learning.

Avoid:
- “KKA computes SoftMax optically.”
- “KKA's scores are identical to standard Q·K logits.”
- “KKA proves a universal row-normalized SoftMax replacement.”

Standard logits are dot-product scores; KKA's interference-derived scores additionally encode phase-dependent cross terms. “Nonlinear logit-like score” is the preferred descriptive term, not a claim that KKA outputs conventional logits.

## 5. ADC/DAC, ENOB, and analog-I/O boundary

The Tian paper supports a narrower statement than “ADC/DAC improvements improve ENOB”:

- The prototype uses a multi-channel voltage source to program thermal phase shifters.
- The authors state that calculation precision around 8 bits may be maintained when the multi-channel voltage source is replaced by less-accurate DACs used in optical-electrical co-packaged chiplets.
- The paper reports phase-programming accuracy analysis separately (including a phase-error-derived bit estimate).
- Its high-speed demonstration uses a LiNbO3 external modulator at 5 Gbaud; the optical outputs are photodetected and observed on a high-speed oscilloscope.
- The paper's scale-up discussion says modulation bandwidth is a limiting factor for throughput, while optical loss is a major scale-up constraint.

These statements do **not** establish measured ADC ENOB, DAC ENOB, or an experimentally measured transfer curve showing that improving a particular converter increases end-to-end ENOB. In particular, the less-accurate-DAC discussion concerns phase-shifter programming, not proof that all runtime analog data I/O has been eliminated or that an ADC ENOB improvement directly translates one-for-one into KKA accuracy.

EIS interpretation:
1. KKA removes the conventional explicit SoftMax stage from the described attention path.
2. KKA's all-interference architecture can avoid the repeated digital SoftMax and some conventional electronic attention processing.
3. It does not eliminate all optical-electrical interfaces: balanced photodetection/readout remains, and the demonstrated system uses external modulation and electrical phase programming.
4. Better DAC linearity/resolution, lower noise, lower jitter, higher bandwidth, better modulator response, better detector/TIA performance, and calibration may improve end-to-end precision or throughput—but each effect requires a typed error-budget model and measurements. ENOB is an ADC/DAC metric; it should not be used as a synonym for overall KKA numerical accuracy.
5. Do not state “limited only by analog I/O” as a universal result. The paper also identifies optical loss, phase-programming accuracy, modulation bandwidth, calibration/imperfections, and thermal crosstalk as relevant constraints.

The phrase “KKA eliminates O/E conversion” is too broad. A defensible claim is that KKA's attention mechanism avoids a conventional intermediate electronic SoftMax stage and is designed around optical interference, while still requiring electro-optic input/programming and photodetection/readout interfaces in the implemented system.

## 6. Updated G0 disposition

| Item | Status |
|---|---|
| S1 original matrix, page 7, visual match | PASS |
| S1 original field outputs, page 7, visual match | PASS |
| S1 original port-1 intensity, page 8, visual match | PASS |
| S1 phase-convention treatment for general complex phasors | Clarified; retain general expression as formal base |
| S1 published claims 1–10 located and mapped | PASS at technical mapping level |
| S2 published claims 1–8 located and mapped | PASS at technical mapping level |
| S2 Eqs. (4)–(9) | PASS per previously supplied DeepSeek report; fresh PDF glyph review still open |
| S3 main-paper KKA/SoftMax language | PASS; terminology correction adopted |
| SI-2 PDF hash and local EIS custody | OPEN |
| Independent second reviewer of this addendum | OPEN |
| Lean namespaces/typechecking | NOT STARTED |
| PDK mapping, layout, GDS/OASIS, DRC/LVS, measurement, tape-out | NOT STARTED / NOT AUTHORIZED |

**Overall G0 remains INCOMPLETE.** The specific S1 formula-page and both published-claims retrieval blockers are resolved for this source-review pass. Remaining closure items are independent review of this reconciliation, fresh source verification of S2 equation glyphs if required by the acceptance contract, and SI-2 evidence custody/hash or explicit human acceptance of that item as out of scope. No normative Lean work is authorized by this addendum.
