# EIS-CAUSAL-RESPONSE-API-AUDIT-001

**Status:** API inventory completed; convolution route NOT ACCEPTED as a lower-dependency replacement  
**Date:** 2026-12-21  
**Parent:** EIS-PHYSTIAN-FOUNDATION-001 / PR #158  
**Scope:** Read-only source/API audit against the exact P0-resolved dependency revisions  
**Implementation status:** No theorem declarations, proof skeletons, source changes, or CI workflow changes

## 1. Decision summary

The pinned dependencies provide a useful Fourier foundation for Schwartz functions and tempered distributions, plus ordinary function/Schwartz-function convolution. The inspected APIs do **not** provide the three missing bridges needed by the proposed Fourier/distribution proof of Kramers–Kronig:

1. a verified Fourier-transform identity for the sign function as a tempered distribution, with the principal-value kernel and the exact (2\pi) normalization;
2. a convolution/product theorem at the tempered-distribution level sufficient to turn that identity into the Hilbert-transform relation for the response;
3. a pointwise theorem identifying the resulting distribution with the symmetric Cauchy principal-value integral under the contract's boundary regularity assumptions.

No matching declaration was identified in the audited pinned files. This is a scoped source audit, not a claim that no such theorem could exist anywhere in all Mathlib dependencies.

**Disposition:** Route B (Fourier/distribution/convolution) is not presently demonstrated to be a smaller proof-dependency route. It introduces at least three substantial local/API obligations. Keep the lower-half-plane contour route as the provisional lead; do not freeze it until the Cauchy boundary and lower-half-plane reflection obligations are separately reviewed. The route comparison remains OPEN.

## 2. Exact dependency identity

The P0 evidence manifest for PR #158 resolved:

- Lean: `leanprover/lean4:v4.36.0`
- Physlib: `EarthICTSPC/physlib` commit `7e4745113db191c688200864dfb8a13695aca89a` (branch-only PR #2 head; unmerged)
- Mathlib: `leanprover-community/mathlib4` commit `fc4f59e577feb1a4956671bc04ac18aaaf8cd842`

The source files below were fetched at those exact commits. The hashes shown are Git blob SHA-1 identifiers, not SHA-256 content attestations.

## 3. Reusable pinned APIs

### 3.1 Fourier transform on Schwartz functions

Source: Mathlib `Mathlib/Analysis/Distribution/SchwartzSpace/Fourier.lean`  
Blob: `0f6a2d48712d42fe715df32aa67c32748f919777`

Verified declarations include:

- `SchwartzMap.fourierTransformCLM`: continuous linear Fourier transform on Schwartz space.
- `SchwartzMap.fourier_coe` and `SchwartzMap.fourierTransformCLM_apply`: compatibility with the function-level Fourier transform.
- `SchwartzMap.fderivCLM_fourier_eq` and `SchwartzMap.fourier_fderivCLM_eq`: differentiation/multiplication identities.
- Fourier inversion and self-adjointness/Plancherel results in the same module.

These support the boundary transform of a Schwartz kernel and its smoothness/decay. They do not establish the Hilbert-transform multiplier or a principal-value identity.

### 3.2 Tempered distributions and their Fourier transform

Source: Mathlib `Mathlib/Analysis/Distribution/TemperedDistribution.lean`  
Blob: `e14d3f5d12b2c19d44d73d3c00c21334deec3922`

Verified declarations include:

- `TemperedDistribution E F`: continuous linear maps from Schwartz test functions to the target space, with pointwise-convergence topology.
- `MeasureTheory.Measure.toTemperedDistribution`: embedding of a measure with temperate growth.
- `Function.HasTemperateGrowth.toTemperedDistribution`: embedding of a function with temperate growth.
- `TemperedDistribution.fourierTransformCLM` (via the Fourier instance) and `TemperedDistribution.fourier_apply`: distributional Fourier transform defined by dual action on the Fourier transform of test functions.
- `TemperedDistribution.fourier_toTemperedDistributionCLM_eq`: compatibility between the Schwartz-function and distributional Fourier transforms.

This gives a plausible representation for bounded functions such as a sign function as tempered distributions, subject to discharging the relevant temperate-growth instance. It does **not** provide the transform of that distribution as a principal-value kernel.

### 3.3 Ordinary convolution and Fourier product identity

Source: Mathlib `Mathlib/Analysis/Convolution.lean`  
Blob: `043abea83c7d15e7bc66e424fe3725e70bd1bcf0`

The file defines `MeasureTheory.convolution` for functions under integrability/existence conditions. It is not a convolution operation on arbitrary tempered distributions.

Source: Mathlib `Mathlib/Analysis/Fourier/Convolution.lean`  
Blob: `42c3878ff7e224ddff3abf1f83c1c465084a10cc`

Verified declarations include:

- `Real.fourier_bilin_convolution_eq`
- `Real.fourier_smul_convolution_eq`
- `Real.fourier_mul_convolution_eq`
- `SchwartzMap.convolution`
- `SchwartzMap.fourier_convolution`
- `SchwartzMap.convolution_apply`

The function-level theorem requires integrability of the two functions. The SchwartzMap version constructs convolution within Schwartz space. Neither is the distributional convolution/product theorem required for the proposed sign-kernel route.

## 4. Physlib APIs already available

All sources below are from Physlib commit `7e4745113db191c688200864dfb8a13695aca89a`.

| Source | Blob SHA-1 | Verified useful declarations | Relevance / limit |
|---|---|---|---|
| `PhyslibAlpha/Mathematics/Fourier/Inversion.lean` | `63b12f6130a471079f9471c97ee6180f24cff67f` | `SchwartzMap.integral_char_smul_fourier`, `integral_char_mul_fourier`, `integrable_char_mul_fourier` | Pointwise inversion and integrability for Schwartz transforms; not PV or Hilbert transform. |
| `PhyslibAlpha/Mathematics/Fourier/Integral.lean` | `2402f44a73f34b4b81b3fdfb25608973263c4f74` | Fourier-integral derivative, decay and smoothness lemmas | Useful analytic estimates; no sign-distribution transform or Plemelj theorem. |
| `PhyslibAlpha/Mathematics/Fourier/SchwartzDecay.lean` | `9a6b056fdc363af623cba0bf69508e1377d44606` | `SchwartzMap.exists_integral_norm_fourier_le` | L¹ bound for Fourier transforms; does not settle the singular PV kernel. |
| `PhyslibAlpha/Mathematics/Distribution/SchwartzPointwise.lean` | `db54ed340d4269cfa8559e1cd2b6e6cd1a01b1d1` | `SchwartzMap.norm_le_rpow_neg_mul`, `exists_norm_le_rpow_neg` | Explicit polynomial decay for Schwartz functions; not a PV/distribution convolution API. |

The existing `PhyslibAlpha/Optics/Interference.lean` remains unrelated to causal response except as a separate, already-importable optical algebra foundation.

## 5. Missing obligations for the distribution/convolution route

| ID | Obligation | Audit result | Required new work if Route B is pursued |
|---|---|---|---|
| B-01 | Embed `sgn` as a tempered distribution | Foundation exists; exact instance/application not yet compiled in PhysTian | Establish the temperate-growth witness and embedding. |
| B-02 | Fourier transform of `sgn` equals the correctly normalized PV kernel | No matching declaration found in audited pinned Fourier/tempered-distribution files | Define the PV distribution and prove the transform identity with the pinned negative-exponent convention and exact (2\pi) factor. |
| B-03 | Distributional convolution or equivalent multiplier action | No convolution operation for general tempered distributions found in audited files | Define only the narrowly needed operation, or formulate a test-function duality argument avoiding general convolution. Prove continuity/well-definedness. |
| B-04 | Product-to-convolution identity at distribution level | Function and Schwartz-function variants exist; required distribution-level version not found | Prove the exact restricted identity for the response class and test functions. |
| B-05 | Distributional Hilbert-transform result implies pointwise PV integral | No matching PV boundary/identification API found in audited files | Prove symmetric truncation convergence, local subtraction around the singularity, tail convergence, and equality to the distributional pairing. |
| B-06 | Sign and normalization consistency | Function Fourier convention verified; distributional sign-kernel formula absent | Add an independent analytic derivation and normalization test before formal proof. |

### Important scope distinction

The fact that `TemperedDistribution` has a Fourier transform does not mean Mathlib has a ready-made Fourier transform for `sgn`, a Hilbert-transform operator, or the required PV formula. Likewise, a function-level convolution theorem cannot be silently lifted to a convolution of arbitrary distributions.

A possible restricted route could avoid defining general distribution convolution by proving the desired identity directly against Schwartz test functions. That would still require the sign-kernel PV identity, Fubini/interchange justifications, and a pointwise PV identification. It is not yet shown to be lower cost than the contour route.

## 6. Route comparison

| Proof obligation | Lower-half-plane contour route | Fourier/distribution route |
|---|---|---|
| Transform convention / reality symmetry | Existing Fourier foundations + local lemmas | Existing Fourier foundations + local lemmas |
| Rapid decay / tail control | Existing Schwartz estimates + local contour estimate | Existing Schwartz estimates + PV tail proof |
| Main analytic bridge | Pinned Cauchy–Goursat/Cauchy APIs identified; lower-half-plane reflection, contour limits and indentation remain local | No sign-transform/PV theorem or distribution convolution bridge identified |
| Singular boundary term | Local indentation and symmetric PV proof | Local definition and distribution-to-pointwise PV identification |
| Main unresolved dependency | Lower-half-plane Cauchy boundary identity | Sign transform + distribution product/convolution + pointwise PV identification |

**Provisional choice:** retain Route A (contour) as the lead, but not accepted as implementation-ready. Route B is not rejected mathematically; it is rejected as a currently evidenced claim of a smaller dependency set.

## 7. Acceptance decision

- **API inventory for Route B:** COMPLETE for the specifically audited pinned source files.
- **Reusable Fourier foundation:** PASS.
- **Tempered-distribution representation and Fourier transform foundation:** PASS.
- **Sign-function Fourier/PV identity:** NOT FOUND in audited sources; local/API gap.
- **Distributional convolution/product bridge:** NOT FOUND in audited sources; local/API gap.
- **Pointwise PV identification:** NOT FOUND in audited sources; local/API gap.
- **Route B as lower-dependency route:** NOT ACCEPTED.
- **Overall causal-response theorem route:** OPEN; no theorem authorization.

The source audit should be revisited only if a concrete declaration/path is supplied or a broader exact-revision search identifies an applicable API. Any new theorem or definition requires a separate implementation proposal and explicit authorization.

## 8. Non-authorization and exclusions

This was a read-only source inspection. It did not modify Physlib or Mathlib, add Lean declarations, build a proof, add tests, or change CI. No external data, paid compute, simulation, PDK execution, layout generation, DRC/LVS, foundry engagement, fabrication, or measurement was performed or authorized.

PR #158 remains draft and unmerged. No merge is requested.
