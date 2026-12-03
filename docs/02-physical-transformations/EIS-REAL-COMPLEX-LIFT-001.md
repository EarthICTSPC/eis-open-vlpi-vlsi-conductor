# EIS-REAL-COMPLEX-LIFT-001

**Earth ICT, SPC (EIS)**  
**Artifact:** Formal contract specification — real matrix to complex unitary lift  
**Status:** specified — Lean source drafted in PhyslibAlpha; machine build and independent review pending  
**Version:** 0.1.0  
**Date:** 2026-12-02  
**Lineage:** [EIS-PHOTONIC-LINEAGE-001](../00-overview/EIS-PHOTONIC-LINEAGE-001.md)

## 1. Purpose

Specify a mathematically precise construction that embeds the action of a real square matrix into the real part of a complex unitary transformation, with an explicit normalization factor.

This is the first EIS formalization target arising from the real-matrix/complex-unitary patent family and the 2021 real-part MZI publication.

It does **not** specify KKA, optical-interference attention, a particular foundry process, or a physically qualified MZI mesh.

## 2. Contract summary

Given a real square matrix M in R^(n×n), choose a real singular-value decomposition

M = U Σ Vᵀ,

where U,V are in O(n) and

Σ = diag(σ₁,…,σₙ), with σᵢ ≥ 0.

Choose a real scale α > 0 satisfying

α ≥ maxᵢ σᵢ = ||M||₂.

Define

rᵢ = σᵢ/α,  sᵢ = sqrt(1 − rᵢ²),  dᵢ = rᵢ + i sᵢ,

and

D = diag(d₁,…,dₙ),  M_C = U D Vᵀ.

Then:

1. D is diagonal unitary.
2. M_C is unitary.
3. For every real vector x in Rⁿ,

**M x = α Re(M_C x).**

The scale α is part of the contract and must not be silently dropped.

**Construction note:** This document specifies one explicit sufficient completion: the imaginary component is chosen as the nonnegative square root needed to make every diagonal entry have unit modulus. It is an EIS mathematical contract derived from the unitary-lift concept, not a claim that this exact parameterization reproduces every embodiment or every implementation detail in the patent.

## 3. Domains and types

| Symbol | Type | Contract meaning |
|---|---|---|
| n | positive natural number | Matrix dimension. |
| M | R^(n×n) | Target real matrix. |
| U,V | R^(n×n) | Orthogonal SVD factors. |
| Σ | R^(n×n) | Nonnegative diagonal singular-value matrix. |
| α | positive real | Normalization scale, at least the largest singular value. |
| D | C^(n×n) | Constructed diagonal unitary matrix. |
| M_C | C^(n×n) | Lifted unitary matrix. |
| x | Rⁿ | Real input vector. |

The initial contract is deliberately square-matrix and real-input only. Rectangular maps, complex-valued inputs, batched tensors, and affine offsets require separate generalizations.

## 4. Preconditions

**P1 — Real target.** M has real entries.

**P2 — Square target.** M is n×n.

**P3 — SVD existence.** There exist real orthogonal U,V and nonnegative diagonal Σ such that M=UΣVᵀ.

**P4 — Positive normalization.** α>0.

**P5 — Singular-value bound.** For every i, 0≤σᵢ≤α.

**P6 — Real input.** The recovery identity is asserted for x in Rⁿ, embedded in Cⁿ with zero imaginary part.

No claim is made that an arbitrary optical input encoding automatically satisfies P6. That is an implementation-interface obligation.

## 5. Construction and proof obligations

For each singular value define rᵢ=σᵢ/α. Since 0≤rᵢ≤1, the nonnegative real square root exists:

sᵢ=sqrt(1−rᵢ²).

Thus

|dᵢ|²=(rᵢ+i sᵢ)(rᵢ−i sᵢ)=rᵢ²+sᵢ²=1.

Therefore D*D=I. Because U and V are real orthogonal, they are also unitary over C. Hence

M_C* M_C
= V D* U* U D Vᵀ
= V D*D Vᵀ
= I.

For real x, Vᵀx is real. Consequently,

Re(M_C x)
= Re(U D Vᵀx)
= U Re(D) Vᵀx
= U (Σ/α) Vᵀx
= Mx/α.

Multiplication by α gives the required recovery identity.

## 6. Required formal lemmas

| ID | Required result | Mathematical statement |
|---|---|---|
| L1 | diagonal_lift_entry_is_unit | rᵢ²+sᵢ²=1. |
| L2 | diagonal_lift_is_unitary | D*D=I. |
| L3 | real_orthogonal_is_unitary | Real orthogonal U,V are unitary over C. |
| L4 | lifted_matrix_is_unitary | M_C* M_C=I. |
| L5 | real_part_lifted_action | Re(M_C x)=Mx/α for real x. |
| L6 | scaled_real_part_recovers_target | α Re(M_C x)=Mx. |

A Lean implementation may choose different declaration names to fit PhysLib conventions. The semantic obligations above must remain intact.

## 7. Boundary cases

The implementation and tests must explicitly cover:

- **Zero singular value:** rᵢ=0, sᵢ=1, dᵢ=i.
- **Maximum singular value:** rᵢ=1, sᵢ=0, dᵢ=1.
- **Rank-deficient matrix:** zero singular values are permitted.
- **Zero target matrix:** any positive α is admissible; the lifted matrix remains unitary while the recovered real action is zero.
- **Repeated singular values:** SVD factors need not be unique; the theorem must hold for any valid SVD witness.
- **Sign/phase choice:** this contract fixes sᵢ≥0. The negative square-root branch is a possible alternative construction, not part of this version.

## 8. Non-claims and prohibited inference

This contract does not prove:

1. that a specific MZI mesh can realize every M_C under a given topology;
2. that a proposed mesh is nonuniversal, sparse, low-loss, or O(n log n) in components;
3. that optical detectors directly return Re(z) without a specified reference, balanced-detection, calibration, and normalization model;
4. that the physical output has the correct scale, sign, phase reference, or dynamic range;
5. any tolerance, noise, drift, thermal, fabrication, yield, or error bound;
6. Kramers–Kronig causality or KKA activation behavior;
7. attention, Softmax removal, transformer accuracy, or system-level energy savings.

The mathematical postcondition is not a physical measurement.

## 9. Physical interface obligations

A later physical-realization contract must identify and verify:

- optical encoding of the real input vector x;
- the unitary transfer matrix actually realized by the photonic network;
- phase reference and sign convention;
- optical implementation of the real-part operation;
- detector responsivity and balanced-detection/reference normalization;
- scale factor α and where it is applied;
- insertion loss, crosstalk, finite extinction, phase error, amplitude error, and drift;
- measured transfer-matrix reconstruction and uncertainty;
- acceptance tolerances tied to a declared workload.

These are separate physical and measurement obligations. They must not be assumed from L1–L6.

## 10. Lean reference implementation

An initial Lean4 implementation is being developed in the EIS PhyslibAlpha branch:

- [PhyslibAlpha/Optics/RealComplexLift.lean](https://github.com/EarthICTSPC/physlib/blob/eis/real-complex-lift-001/PhyslibAlpha/Optics/RealComplexLift.lean)
- [PhyslibAlpha umbrella import](https://github.com/EarthICTSPC/physlib/blob/eis/real-complex-lift-001/PhyslibAlpha.lean)

The current module formalizes the scalar unit-circle completion, diagonal unitarity, and componentwise real-part recovery. It records an explicit SVD witness structure without proving SVD existence. The branch has not yet been built by Lean CI; these declarations remain an implementation draft until a clean build and review succeed.

## 11. Evidence plan

| Stage | Evidence | Status at this revision |
|---|---|---|
| Mathematical specification | This document, with explicit assumptions and postconditions | specified |
| Lean proof | Machine-checked proof of L1–L6 under declared Mathlib/PhysLib toolchain | pending |
| Python known-answer tests | Independent numerical checks on small matrices and edge cases | pending |
| Numerical conditioning | Sensitivity of sᵢ=sqrt(1−rᵢ²) near rᵢ=1 | pending |
| MZI synthesis | Architecture-specific decomposition/synthesis and constraints | pending |
| Physics simulation | Transfer, loss, phase, and detector model under identified assumptions | pending |
| Physical measurement | Measured transfer and real-part recovery on an identified fabricated artifact | pending |

No evidence state may be promoted merely because a Lean build or numerical test passes.

## 12. Recommended Lean decomposition

Implement in small proof units, with definitions separated from physical interpretation:

1. Define a real normalized singular-value vector r and prove 0≤rᵢ≤1.
2. Define sᵢ=sqrt(1−rᵢ²) and prove rᵢ²+sᵢ²=1.
3. Define diagonal D and prove unitarity.
4. Lift real orthogonal matrices to complex unitary matrices.
5. Define M_C=UDVᵀ and prove unitarity.
6. Prove the real-part action for real x.
7. Compose the scale factor and prove recovery of Mx.

Keep the SVD as an explicit witness or assumption in the first formal layer. Do not bury SVD existence, normalization, or input-realness inside an opaque helper definition.

## 13. Relationship to later contracts

- **EIS-UNITARY-REALPART-001** will isolate real-part extraction and its physical measurement interface.
- **EIS-PSEUDOREAL-MZI-001** will specify when and how a physical MZI architecture realizes the lifted unitary.
- **EIS-KKR-CAUSAL-001** and **EIS-KKA-ACTIVATION-001** will formalize a different physical mechanism.
- **EIS-PTC-COMPOSITION-001** will specify composition into attention.

## 14. Primary references

1. [US Patent 12,530,425 B2, “Computing with optical signal” (issued 20 January 2026)](https://patentsgazette.uspto.gov/week03/OG/html/1542-3/US12530425-20260120.html).
2. [US20220405350A1, “Computing with optical signal”](https://patents.google.com/patent/US20220405350A1/en).
3. [WO2021248810A1, PCT/CN2020/128358](https://patents.google.com/patent/WO2021248810A1/en).
4. [Tian et al. (2021), “Scalable and compact photonic neural chip with low learning-capability-loss,” DOI 10.1515/nanoph-2021-0521](https://doi.org/10.1515/nanoph-2021-0521).

---

**Earth ICT, SPC (EIS)**  
*Formal authority before physical qualification.*
