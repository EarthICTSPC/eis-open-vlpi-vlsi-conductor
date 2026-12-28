# EIS Optical Nonlinearity Contracts 001 — Source Register

**Status:** Draft; source identities and high-level descriptions recorded. Claim-level legal analysis is out of scope.

## S1 — Coherent-reference all-optical activation

**Publication:** WO2022016918A1  
**Title:** *All-optical non-linear activation function implementation method and device for optical neural network*  
**Application:** PCT/CN2021/087498  
**Priority date shown by Google Patents:** 2020-07-20  
**PCT filing:** 2021-04-15  
**Publication:** 2022-01-27  
**Inventors listed:** Li Qiang, Tian Ye, Liu Shengping, Zhao Yang, Wang Wei  
**Original assignee listed:** United Microelectronics Center Co., Ltd.  
**Source:** https://patents.google.com/patent/WO2022016918A1/en

### Source-supported technical description

The disclosure describes:
- a signal optical field to be processed;
- a coherent reference optical field;
- a first phase-shifting module acting on at least one of the signal and reference fields;
- an optical interference module;
- an MZI embodiment with beam splitters and a further phase-shifting module;
- output optical field(s) described as the nonlinear response;
- adjustment of relative phase, reference intensity and phase-shifter parameters;
- embodiments allowing the output to be detected or used in a subsequent optical neural-network layer.

The publication's detailed description includes a 2×2 MZI embodiment and discusses directional couplers or MMIs as beam-splitter implementations. The patent describes the computation as based on a linear optical calculation unit and interference; do not casually label it a material optical Kerr/χ(2) nonlinearity.

### Formalization boundary

Proposed target: `EIS.Nonlinear.PatentWO2022016918`.

Before Lean encoding, transcribe and independently verify:
1. the exact transfer matrix and port ordering in the English publication;
2. the phase-shifter placement and phase conventions;
3. the signal/reference input-field definitions and coherence assumptions;
4. which output port(s) are used;
5. the intensity expression and all normalization conventions;
6. the exact independent-claim limitations versus optional embodiments.

Do **not** substitute the Stanford Eq. (8) activation formula below. It is not the equation of this WO publication.

## S2 — Tapped O/E/O activation family

**PCT publication:** WO2019217836A1  
**Title:** *Systems and methods for activation functions for photonic neural networks*  
**Application:** PCT/US2019/031748  
**Priority date shown by Google Patents:** 2018-05-10  
**PCT filing:** 2019-05-10  
**Publication:** 2019-11-14  
**Inventors listed:** Tyler William Hughes, Momchil Minkov, Ian Williamson, Shanhui Fan  
**Original assignee listed:** Leland Stanford Junior University  
**Related US publication:** US20210116781A1 (2021-04-22)  
**US grant:** US11460753B2 (2022-10-04)  
**Sources:**
- https://patents.google.com/patent/WO2019217836A1/en
- https://patents.google.com/patent/US20210116781A1/en
- https://patents.google.com/patent/US11460753B2/en

### Source-supported technical description

The independent circuit claim describes a directional coupler, optical-to-electrical conversion circuit, time-delay element, nonlinear signal conditioner and phase shifter. A portion of the input optical signal is converted to an electrical signal; that signal activates the phase shifter for the delayed optical portion, with an interferometer embodiment.

The detailed description gives an intensity-dependent activation expression commonly referred to as Eq. (8), with a phase-gain parameter defined nearby. The proposed Lean expression in the initiating design note is to be treated as a **candidate transcription of this family's Eq. (8)** pending line-by-line comparison with the published text and symbol definitions.

### Formalization boundary

Proposed target: `EIS.Nonlinear.PatentWO2019217836`.

Keep the physical O/E/O pathway explicit. Do not rename this family "all-optical": its output is optical, but the activation mechanism uses an electrical pathway. Verify whether any simplified equation assumes normalized input power, linear photodetector response, a particular conditioner, or omitted saturation effects.

## S3 — Kramers–Kronig attention

**Paper:** Ye Tian et al., *Photonic transformer chip: interference is all you need*, PhotoniX 6, article 45 (2025).  
**DOI:** https://doi.org/10.1186/s43074-025-00182-7  
**Publication page:** https://link.springer.com/article/10.1186/s43074-025-00182-7

### Source-supported technical description

The paper defines a scalar interference relation involving full coherent intensity and its cross term. It describes balanced photodetection as a way to isolate a signed interference cross-term. It presents amplitude/phase coupling as central to the KKA approach and relates the attention approximation to random Fourier feature (RFF) theory.

### Formalization boundary

Proposed target: `EIS.Nonlinear.KKA`.

Keep distinct:
- full coherent intensity;
- balanced-detector signed cross term (including factor-of-two convention);
- field-generation/modulator amplitude-phase relation;
- Kramers–Kronig spectral relation and its assumptions;
- tensor operator, axes, broadcasting/reduction and attention approximation.

A monotone phase function alone is not a Kramers–Kronig relation. A scalar cross-term theorem alone does not prove that a device-generated input/output map is nonlinear. The composed field-generation-plus-interference map needs its own hypotheses and proof.

The KKA tensor contract and unresolved shape/encoding questions remain tracked separately in PR #187:
https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/pull/187

## Source status vocabulary

- `SOURCE_IDENTIFIED`: publication identity and stable URL recorded.
- `SOURCE_TRANSCRIBED`: relevant equation/claim copied with exact location and checked against the publication.
- `SOURCE_CROSS_CHECKED`: independent transcription or second-source check completed.
- `FORMALIZED`: Lean definition committed.
- `TYPECHECKED`: pinned Lean build/typecheck completed.
- `PROVED`: kernel-checked theorem with assumptions visible.
- `DEVICE_REFINED`: explicit formal-to-device refinement contract and evidence.
- `MEASURED`: calibrated physical measurement with provenance.

These statuses are not interchangeable. Patent publication or a paper is not proof of legal validity, implementation, or EIS device performance.
