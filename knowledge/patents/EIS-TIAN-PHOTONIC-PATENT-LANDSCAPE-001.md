# EIS-TIAN-PHOTONIC-PATENT-LANDSCAPE-001

**Status:** Initial source-checked research register; not a legal opinion or freedom-to-operate analysis.  
**Research date:** 2026-12-14  
**Owner/context:** Earth ICT, SPC (EIS), Photonic Knowledge Base / VLPI Digital Twin.  
**Related work:** EIS-TIAN-VIDEO-OPERAND-DATAFLOW-001; provisional EIS research label “Tian PTV”.

## 1. Purpose

Preserve patent and publication evidence so future EIS contributors and LLM assistants can distinguish:
1. the published Photonic Transformer Chip (PTC) demonstration;
2. earlier optical matrix/interference and photonic-neural-network patent disclosures;
3. digital signal modulation patents;
4. later RFF/attention-related patent leads;
5. EIS's own proposed video-VLPI research direction.

This register is a technical research aid. Patent scope is determined by the claims as granted in each jurisdiction, prosecution history, and applicable law—not by title, abstract, family resemblance, or this summary. No freedom-to-operate conclusion is made.

## 2. Key distinction: paper versus patents

The paper “Photonic transformer chip: interference is all you need” is a 2025 research publication, not a patent title:

- Ye Tian et al., *PhotoniX* 6, article 45 (published 31 October 2025), DOI 10.1186/s43074-025-00182-7.
- Publisher page: https://link.springer.com/article/10.1186/s43074-025-00182-7

The paper proposes Kramers–Kronig attention (KKA), describes runtime-programmable interference with amplitude–phase-coupled optical fields, and reports a fabricated silicon PTC prototype. Its experimentally described PTC is a particular 10×1 processing-unit array. Its ViT demonstration is on MNIST: a 28×28 image is patchified into 49 flattened 4×4 patches, projected to 10 dimensions, and the position-encoded representation is mapped to 10×10 to align with the prototype. Do not treat that demonstration topology as a universal VLPI size or a video tensor mapping.

The paper itself distinguishes two dynamic operands from conventional weight-stationary photonic dataflow. For its PTC, A_i(t) streams are independently modulated across M paths while B(t) is broadcast to those paths; time-integrated interference yields a term based on Re(A_i(t)B_i*(t)). This is relevant technical context, not proof that every related patent claims this exact PTC/KKA embodiment.

## 3. US patents identified

### 3.1 US 12,530,425 B2 — Computing with optical signal

- US grant: **US12530425B2**
- US application: **17/894,996**
- Prior publication: **US20220405350A1**, published 22 December 2022
- Grant/publication date: **20 January 2026**
- Inventors listed: Ye Tian, Yang Zhao, Shengping Liu, Wei Wang, Qiang Li, Junbo Feng, Jin Guo
- Assignee listed: United Microelectronics Center Co., Ltd.
- Priority: CN 202010520124.8, 9 June 2020
- PCT: PCT/CN2020/128358; WO2021248810A1, published 16 December 2021
- Chinese family member: CN112232503A / CN112232503B
- Links:
  - US publication: https://patents.google.com/patent/US20220405350A1/en
  - US grant: https://patents.google.com/patent/US12530425B2/en
  - USPTO Gazette grant entry: https://patentsgazette.uspto.gov/week03/OG/html/1542-3/US12530425-20260120.html
  - WO publication: https://patents.google.com/patent/WO2021248810A1/en
  - CN grant: https://patents.google.com/patent/CN112232503B/en

**Technical summary:** the claims and disclosure concern a computing apparatus/system using a matrix-calculation unit with a unitary transmission matrix and an optically coupled real-part-obtaining unit. The disclosure includes optical interference/reference-light embodiments and balanced detection, and describes use of MZI, MMI, directional coupler, photonic crystal, and microring elements in various embodiments. The US grant is a continuation of the PCT application identified above.

**Interpretation limit:** this is a foundational optical matrix/real-part extraction patent family. It is not titled “interference is all you need,” and the reviewed grant record does not by itself establish that the patent claims the 2025 KKA algorithm or the complete PTC system.

### 3.2 US 12,387,095 B2 — A digital signal modulation method for a photon artificial intelligence computing chip

- US grant: **US12387095B2**
- US application: **17/774,488**
- Prior publication: **US20220405565A1**, published 22 December 2022
- Grant/publication date: **12 August 2025**
- Inventors listed: Ye Tian, Yang Zhao, Wei Wang, Shengping Liu, Qiang Li, Junbo Feng, Jin Guo, Jianzhong Han
- Assignee listed: United Microelectronics Center Co., Ltd.
- Priority: 5 November 2019
- US filing date: 22 July 2020
- Links:
  - US publication: https://patents.google.com/patent/US20220405565A1/en
  - US grant: https://patents.google.com/patent/US12387095B2/en

**Technical summary:** the disclosed method converts digital electrical data into optical modulation signals using sequential timing signals within a fixed period; the disclosure also describes PWM-based digital modulation, a transmitter/photonic chip/receiver system, and receiver elements including photodetector, amplifier, integrator, and ADC.

**Interpretation limit:** this is a digital-signal modulation patent in the photonic-AI-chip portfolio. It should not be described as a patent specifically claiming KKA or the PTC's two-dynamic-operand attention algorithm without a separate claim analysis.

## 4. Chinese patent disclosures identified

### 4.1 CN112232503A / CN112232503B — Computing device, computing method, and computing system

- Application: CN202010520124.8
- Priority/application date: 9 June 2020
- A publication: 15 January 2021
- B grant publication: 19 November 2021
- Inventors listed: Ye Tian, Yang Zhao, Shengping Liu, Wei Wang, Qiang Li, Junbo Feng, Jin Guo
- Assignee listed: United Microelectronics Center Co., Ltd.
- PCT family: WO2021248810A1
- US continuation: US17/894,996, now US12530425B2
- Link: https://patents.google.com/patent/CN112232503B/en

**Technical summary:** unitary optical matrix calculation followed by optical extraction of the real part of a complex amplitude. The disclosure includes multiple embodiments and optional component choices. It is the Chinese priority family corresponding to the US12530425B2 continuation.

### 4.2 CN112232504A / CN112232504B — A photonic neural network

- Application: CN202010956262.0
- Priority/application date: 11 September 2020
- A publication: 15 January 2021
- B grant publication: 21 June 2024
- Inventors listed: Ye Tian, Qiang Li, Yang Zhao, Wei Wang, Shengping Liu
- Assignee listed: United Microelectronics Center Co., Ltd.
- Link: https://patents.google.com/patent/CN112232504B/en

**Technical summary:** the abstract and description disclose an optical modulation unit that introduces a nonlinear relationship between real optical amplitude and phase; a photonic matrix-calculation unit performs matrix multiplication together with nonlinear transformation; and a projection/interference unit extracts the real part of the complex amplitude. The detailed description discusses several possible modulation implementations, including MZI/interference, microring, and semiconductor optical amplifier embodiments, and discusses balanced detection/high-pass readout and cascaded/recurrent arrangements.

**Interpretation limit:** this is particularly relevant to amplitude–phase-coupled optical nonlinear processing, but it remains a Chinese patent grant. Do not imply a corresponding US grant unless a family member is independently identified.

### 4.3 CN110956259A / CN110956259B — Photon neural network training method based on forward propagation

- Application: CN201911158372.6
- Priority/application date: 22 November 2019
- A publication: 3 April 2020
- B grant publication: 12 May 2023
- Inventors listed: Ye Tian, Yang Zhao, Wei Wang, Shengping Liu, Qiang Li, Junbo Feng, Jin Guo, Jianzhong Han
- Assignee listed: United Microelectronics Center Co., Ltd.
- Link: https://patents.google.com/patent/CN110956259B/en

**Technical summary:** photonic neural-network training using forward propagation. This is related portfolio context; do not assume it is the direct legal basis for KKA or the PTC prototype.

## 5. Additional patent leads requiring verification

These were supplied as research leads and are not yet promoted to verified family relationships in this register.

### 5.1 CN120671752A — “Acceleration system and method for random Fourier feature learning algorithm”

Lead claims: 2025 Chinese publication/application; inventor list reportedly includes Ye Tian, Zimin Li, Yanjie Guo; applicant reportedly Yiyang Leiteng Leibo Tech Co., Ltd.; described as using optical interference for random Fourier feature kernel computation and discussing attention/Transformer extensions.

**Status:** NOT YET VERIFIED in this source-check pass. Need exact CN application/publication record, Chinese original title, inventor identity disambiguation, applicant, priority date, claims, and family/country status. Do not infer a US filing or grant from the absence of a search hit. Do not assume the named Ye Tian is the PhotoniX author without identity corroboration.

### 5.2 CN119937993A — “Programmable optoelectronic integrated system development platform”

Lead claims: applicant reportedly Nantong QiBo Tech. Co., Ltd.; possible relationship to an affiliation in the PTC paper.

**Status:** NOT YET VERIFIED in this source-check pass. Even if bibliographic identity is confirmed, an affiliation or applicant overlap does not establish that this patent claims KKA, PTC, or the same technical embodiments.

### 5.3 CN112232504B US counterpart

No corresponding US family member was identified in this limited search. Treat as **US counterpart not identified**, not as proof that no related US filing exists.

## 6. KKA/PTC US patent conclusion — carefully bounded

The review identified two US grants in the Ye Tian / United Microelectronics Center photonic-AI portfolio:
- US12530425B2, optical matrix calculation and real-part extraction;
- US12387095B2, digital signal modulation for a photon AI computing chip.

No US patent titled “Photonic transformer chip: interference is all you need” or “Kramers–Kronig attention” was identified in this search. This is a bounded search result, **not an exhaustive legal conclusion that no US patent claim could cover any KKA-related feature**. A reliable negative conclusion would require a broader patent search by inventor, assignee, CPC classifications, claim language, priority families, and prosecution records.

## 7. Relevance to EIS Tian PTV / VLPI

For EIS's provisional “Tian PTV” (Photonic Tensor Video) exploration:

- Treat the PTC paper's 10×1 prototype as one demonstrated implementation, not the maximum design space.
- Treat patent disclosures as a set of claimed and described embodiments, not proof that every embodiment was fabricated.
- Use patent figures/paragraphs to generate implementation hypotheses; then trace a real video model's tensors and operand schedule.
- Do not map six video frames to ten PTC paths, or equate frame count with modulator count.
- Separate legal claim scope from engineering design space. EIS needs counsel for any freedom-to-operate or infringement opinion.
- Preserve all evidence with canonical provenance labels: SOURCE_REPORTED, ASSUMED, DERIVED, FORMALLY_PROVED, SIMULATED, MEASURED, QUALIFIED; use UNKNOWN for unresolved identity or scope.

## 8. Next verification actions

1. Obtain official USPTO Patent Center file histories for US17/894,996 and US17/774,488; verify assignment and claim amendments.
2. Compare issued US claims with WO/CN family claims; note jurisdictional differences.
3. Read CN112232504B claims and figures alongside the PTC paper; create an embodiment-to-paper correspondence table, marking each relationship as confirmed, plausible, or unknown.
4. Verify CN120671752A and CN119937993A from the CNIPA publication records and establish inventor identity/family status.
5. Search for any additional KKA/PTC-specific US filings by inventor, assignee, cited patents, and claims—not merely exact title.
6. Link this register from the operand-dataflow record and Issue #116.

## 9. Source links

- Springer Nature paper: https://link.springer.com/article/10.1186/s43074-025-00182-7
- USPTO Official Gazette, US12530425B2: https://patentsgazette.uspto.gov/week03/OG/html/1542-3/US12530425-20260120.html
- US12530425B2 publication/family record: https://patents.google.com/patent/US20220405350A1/en
- US12387095B2 publication/family record: https://patents.google.com/patent/US20220405565A1/en
- WO2021248810A1: https://patents.google.com/patent/WO2021248810A1/en
- CN112232503B: https://patents.google.com/patent/CN112232503B/en
- CN112232504B: https://patents.google.com/patent/CN112232504B/en
- CN110956259B: https://patents.google.com/patent/CN110956259B/en

**Decision:** the two listed US grants are verified at the bibliographic level in this pass. Patent-claim scope and the additional Chinese leads remain subject to deeper claim/family verification. This record is an EIS research artifact, not legal advice.
