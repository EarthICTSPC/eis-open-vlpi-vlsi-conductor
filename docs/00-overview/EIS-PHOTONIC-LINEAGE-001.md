# EIS-PHOTONIC-LINEAGE-001

**Earth ICT, SPC (EIS)**  
**Artifact:** Scientific and patent lineage register  
**Status:** specified — source register assembled; human source review pending  
**Version:** 0.1.0  
**Date:** 2026-12-02

## 1. Purpose

This record preserves a traceable chronology connecting three distinct contributions in the Ye Tian photonic-computing publication and patent record:

1. Real-valued matrix computation represented through a complex unitary optical transformation and real-part extraction.
2. Kramers–Kronig activation (KKA), using amplitude–phase coupling as a nonlinear computational mechanism.
3. Photonic-transformer attention built around optical interference.

These contributions are related, but are not interchangeable claims. EIS will formalize them as separate contracts and compose them only after assumptions and interfaces are explicit.

This is a technical research record, not a legal opinion, patentability analysis, freedom-to-operate opinion, or conclusion about inventorship or ownership.

## 2. Chronology

| Date | Record | What it establishes | Boundary |
|---|---|---|---|
| 2018 | Tian et al., AIP Advances 8, 035105, DOI [10.1063/1.5006433](https://doi.org/10.1063/1.5006433) | Lists Ye Tian, contact address tianye-man@163.com, and an affiliation with the Photonic Research Group, Department of Information Technology, Ghent University–imec. | The paper concerns a Bi2S3 interfacial memristor. It is evidence of an affiliation and author contact, not a Ghent degree, KKR thesis, or the later photonic-computing inventions. |
| 2019-12-31 priority; 2020-05-26 publication | CN111198593A, “Hyper-threading photon computing structure” | An early patent publication from the same reported inventor cluster, including 田野 (Ye Tian) and collaborators. | Related early patent history; do not infer it contains the later SVD/complex-unitary construction. |
| 2020-06-09 priority | Chinese application 202010520124.8 | Priority date stated in the later U.S. patent record for the real-matrix/complex-unitary optical-computing family. | Priority date is not public disclosure date. Legal priority support requires review of the priority application itself. |
| 2021-01-15 publication | CN112232503A, “Computing device, computing method, and computing system” | Public Chinese application describing a unitary complex optical transform derived from a real target matrix, followed by a real-part obtaining unit. | Claim language is not proof that every embodiment was experimentally implemented. |
| 2021-12-16 publication | WO2021248810A1, PCT/CN2020/128358 | PCT publication of the same patent family. | International publication does not itself grant a worldwide patent right. |
| 2021-12-22 online publication | Tian et al., “Scalable and compact photonic neural chip with low learning-capability-loss,” Nanophotonics 11(2), 329–344, DOI [10.1515/nanoph-2021-0521](https://doi.org/10.1515/nanoph-2021-0521) | Reports a photonic matrix architecture using the real part of one nonuniversal unitary MZI mesh to represent a real-valued matrix; reports an experimental 4×4 photonic neural chip. The author list matches the seven named inventors in the patent family. | This is a publication-level experimental report for the stated 4×4 demonstration, not proof of arbitrary-size scalability or EIS implementation. |
| 2022-12-22 publication | US20220405350A1, “Computing with optical signal” | U.S. publication of application 17/894,996, a continuation in the PCT family. | Application publication, not yet the later grant. |
| 2023-06-28 first publication | Tian et al., “Photonic Neural Networks with Kramers–Kronig Activation,” Advanced Photonics Research 4, 2300062, DOI [10.1002/adpr.202300062](https://doi.org/10.1002/adpr.202300062) | Proposes KKA based on the amplitude–phase relationship of modulated light and discusses its use as a photonic neural-network activation. | KKA is distinct from SVD/unitary lifting. |
| 2025-10-31 publication | Tian et al., “Photonic transformer chip: interference is all you need,” PhotoniX 6, 45, DOI [10.1186/s43074-025-00182-7](https://doi.org/10.1186/s43074-025-00182-7) | Describes attention based on runtime-programmable optical interference and reports a fabricated silicon photonic transformer chip. | Does not establish that all transformer computation or all system overhead is optical. |
| 2026-01-20 grant | US12530425B2, “Computing with optical signal” | U.S. patent grant corresponding to the continuation application; the official USPTO Gazette identifies inventors, assignee, filing, priority claim, and core claim. | No assessment here of validity, enforceability, infringement, or freedom to operate. |

## 3. Identity linkage and confidence

The 2018 AIP Advances paper lists Ye Tian with contact address tianye-man@163.com and a Ghent University–imec affiliation. The 2023 KKA paper lists corresponding author Ye Tian with the same email and ORCID 0000-0002-7359-3324. The 2021 photonic neural-chip paper lists the same ORCID and the same seven-person author team named in the 2020 patent family.

**Research assessment: high confidence** that the Ye Tian author in the 2021/2023 papers and the Ye Tian named in the patent family are the same researcher/inventor, based on combined author-team, ORCID, email, and chronology evidence.

This is a research identity-linkage assessment, not a formal legal identity determination. The 2018 record supports a Ghent affiliation, not a claim that Ye Tian earned a degree there or wrote a dissertation on Kramers–Kronig relations.

## 4. Three distinct technical contributions

### 4.1 Real-to-complex unitary representation

For a real square matrix M, the patent family describes a singular-value decomposition and construction of a complex unitary matrix whose real action can represent the target real matrix after real-part extraction and any stated normalization.

First EIS formalization target: **EIS-REAL-COMPLEX-LIFT-001**.

### 4.2 Kramers–Kronig activation

The 2023 KKA paper treats amplitude–phase coupling associated with the Kramers–Kronig relationship as a nonlinear activation mechanism. Physical response, operating regime, causality assumptions, and calibration model must be specified separately from the abstract matrix lift.

Candidate follow-on: **EIS-KKA-ACTIVATION-001**.

### 4.3 Interference-based photonic transformer

The 2025 PTC paper elevates optical interference, including a real cross-term of the form Re(ab*), to a computational primitive for attention. Its composition with KKA is a separate architectural contract.

Candidate follow-on: **EIS-PTC-COMPOSITION-001**.

## 5. EIS formalization sequence

| Order | EIS contract | Scope |
|---:|---|---|
| 1 | EIS-REAL-COMPLEX-LIFT-001 | SVD-based real matrix to complex unitary construction and normalized real-part recovery. |
| 2 | EIS-UNITARY-REALPART-001 | Abstract real-part extraction identity, input-domain assumptions, scale, and output semantics. |
| 3 | EIS-PSEUDOREAL-MZI-001 | Conditions under which an MZI network realizes the required unitary transformation. |
| 4 | EIS-KKR-CAUSAL-001 | Frequency-domain Kramers–Kronig relations with explicit causality, analyticity, and regularity assumptions. |
| 5 | EIS-KKA-ACTIVATION-001 | Physical amplitude–phase coupling and activation transfer contract. |
| 6 | EIS-PTC-COMPOSITION-001 | Composition of interference primitives into a stated attention architecture. |

## 6. Evidence and open obligations

The lineage register distinguishes patent disclosure, publication, experimental report, EIS formal specification, EIS computational verification, and EIS physical evidence.

No source in this chronology is evidence that EIS has fabricated or measured an implementation of the real-to-complex lift.

Open obligations:

1. Obtain and review the full Chinese priority application 202010520124.8 and its prosecution/family records.
2. Preserve exact claim numbers and paragraph references in a future legal-review copy.
3. Verify the full text and supporting information of the 2021, 2023, and 2025 papers.
4. Record corrections, errata, or updated versions.
5. Have patent counsel assess priority, claim scope, disclosure consequences, and freedom to operate.

## 7. Source register

1. [USPTO Official Gazette — US 12,530,425 B2 (20 January 2026)](https://patentsgazette.uspto.gov/week03/OG/html/1542-3/US12530425-20260120.html). Primary official grant record and claim excerpt.
2. [US20220405350A1 — Computing with optical signal](https://patents.google.com/patent/US20220405350A1/en). Patent-family text and publication record; use official records for legal reliance.
3. [CN112232503A — Computing device, computing method, and computing system](https://patents.google.com/patent/CN112232503A/en). Chinese application publication record; confirm against official CNIPA file.
4. [WO2021248810A1 — PCT publication](https://patents.google.com/patent/WO2021248810A1/en). PCT family record.
5. [Tian et al. (2021), Nanophotonics, DOI 10.1515/nanoph-2021-0521](https://doi.org/10.1515/nanoph-2021-0521). Experimental real-part MZI architecture paper.
6. [Tian et al. (2023), Advanced Photonics Research, DOI 10.1002/adpr.202300062](https://doi.org/10.1002/adpr.202300062). KKA activation paper.
7. [Tian et al. (2025), PhotoniX, DOI 10.1186/s43074-025-00182-7](https://doi.org/10.1186/s43074-025-00182-7). Photonic transformer chip paper.
8. [Tian et al. (2018), AIP Advances, DOI 10.1063/1.5006433](https://doi.org/10.1063/1.5006433). Ghent-affiliation/contact cross-reference only; unrelated memristor subject.
9. [CN111198593A — Hyper-threading photon computing structure](https://patents.google.com/patent/CN111198593A/en). Related early patent record; not assumed to disclose the later SVD lift.

## 8. Governance

This record is a research index and technical lineage document. Before external legal reliance or any new enabling public disclosure, EIS should obtain appropriate patent counsel review. Human review of source metadata, technical interpretation, and final publication remains required.

---

**Earth ICT, SPC (EIS)**  
*Open physical-computing infrastructure for an Earth-first ICT future.*
