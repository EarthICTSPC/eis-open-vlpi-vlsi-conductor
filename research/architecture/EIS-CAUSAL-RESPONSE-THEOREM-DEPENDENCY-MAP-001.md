# EIS-CAUSAL-RESPONSE-THEOREM-DEPENDENCY-MAP-001

**Status:** DESIGN REVIEW — NO LEAN THEOREM AUTHORIZED  
**Date:** 2026-12-21  
**Parent:** EIS-CAUSAL-RESPONSE-CONTRACT-001 / PR #158  
**Pinned baseline:** Lean 4.36.0; Mathlib fc4f59e577feb1a4956671bc04ac18aaaf8cd842; PhyslibAlpha branch commit 7e4745113db191c688200864dfb8a13695aca89a (Physlib PR #2, open/unmerged).

## 1. Executive decision

1. **Keep the Schwartz-plus-causality baseline for the first theorem.** It is deliberately much narrower than the full physical class, but it aligns with the existing Mathlib Fourier-on-Schwartz foundation and supplies the regularity and decay needed for a clean first proof.
2. Add a **non-vacuity witness** to the contract:
   [
   h(t)=\begin{cases}e^{-1/t-t},&t>0,\\0,&t\leq0.\end{cases}
   ]
   It is nonzero, real, smooth across zero, causal, and rapidly decaying with all derivatives. A later Lean proof should establish the exact Schwartz obligations rather than treating this prose description as evidence.
3. **Do not yet select convolution as the implementation route.** Claude's convolution derivation is mathematically plausible and independently reproduces the signs. But the required Fourier transform of sgn as a tempered distribution, product-to-convolution theorem, and PV convolution identity have not been found in the pinned Mathlib/Physlib source. Those may be a larger dependency surface than the contour route.
4. **Use the contour route as the current leading candidate, not an approved implementation.** Pinned Mathlib has Cauchy–Goursat and Cauchy integral foundations. The remaining lower-half-plane reduction, contour limits, indentation/PV lemma and local estimates are still work. Audit the convolution route in parallel at API-inventory level before freezing the route.
5. **Do not weaken the baseline to weighted L1 for P3.** The condition h ∈ L1, t h ∈ L1 can give a continuously differentiable boundary transform, but it does not by itself supply the rapid frequency decay or an immediately convergent symmetric tail for the unsubtracted PV integral. A weighted L1 contract needs additional hypotheses and a separate proof.

No theorem declarations, theorem skeletons, source changes, or proof implementation are authorized by this map.

## 2. Mathematical route common core

Let h ∈ S(R,R) and assume h(t)=0 for t<0. Define
[
\chi(\xi)=\int_{\mathbb R}e^{-2\pi i\xi t}h(t)\,dt.
]
The convention fixes lower-half-plane analyticity for the one-sided extension and the K–K signs:
[
\operatorname{Re}\chi(\xi)=-\frac1\pi\operatorname{PV}
\int_{\mathbb R}\frac{\operatorname{Im}\chi(\eta)}{\eta-\xi}\,d\eta,
\quad
\operatorname{Im}\chi(\xi)=+\frac1\pi\operatorname{PV}
\int_{\mathbb R}\frac{\operatorname{Re}\chi(\eta)}{\eta-\xi}\,d\eta.
]

Claude's sign check is consistent with the contour review and the test kernel e^{-t} 1_{t≥0}. That test kernel is useful for numerical/sign diagnostics, but **is not a member of the Schwartz baseline** because it jumps at zero. It must not be presented as a witness for the first theorem.

## 3. Obligation classification

Legend: **EXISTING** = exact reusable pinned declaration identified at source level; **LOCAL** = expected to be a small later PhysTian theorem/definition built from existing APIs; **NEW / AUDIT** = no exact reusable pinned API established; **ROUTE-DEPENDENT** = required only by one proof route.

| ID | Obligation | Classification | Evidence / gap |
|---|---|---|---|
| D-01 | Represent h as a real Schwartz function | EXISTING | Mathlib SchwartzMap and FourierTransform infrastructure. |
| D-02 | Express causality as h(t)=0 for t<0 / support in [0,∞) | LOCAL | Define a small predicate over the chosen SchwartzMap coercion; do not duplicate Schwartz structure. |
| D-03 | Establish h^(n)(0)=0 from smoothness and negative-half-line vanishing | LOCAL | Derive by continuity of iterated derivatives and equality to zero on the open negative half-line. |
| D-04 | Establish all derivatives of h are integrable and obtain polynomially weighted integrability | EXISTING foundation + LOCAL specialization | Schwartz decay/integrability APIs exist; exact coercion and derivative lemma need selection in the implementation environment. |
| D-05 | Identify the real-axis transform with Mathlib 𝓕 h and show it is Schwartz | EXISTING | Mathlib Analysis/Distribution/SchwartzSpace/Fourier.lean exposes Fourier transform on Schwartz space. |
| D-06 | Boundary transform differentiability / smoothness | EXISTING | Mathlib Analysis/Fourier/FourierTransformDeriv.lean contains Fourier-integral derivative and smoothness results; exact one-dimensional specialization must be selected. |
| D-07 | Hermitian symmetry χ(-ξ)=conj(χ(ξ)) | LOCAL | Use real-valuedness and the Fourier integral; split real/imag parity as derived corollaries. |
| D-08 | Uniform lower-half-plane decay of the one-sided extension | LOCAL | Repeated integration by parts, zero boundary derivatives at 0, and h^(N) ∈ L1. No exact one-sided complex-half-plane lemma identified. |
| D-09 | Holomorphicity of the one-sided extension on Im z<0 | LOCAL | Differentiate under the integral on compact subsets using weighted integrability. Exact complex differentiability/dominated-parametric-integral proof to be mapped. |
| D-10 | Agreement of lower-half-plane extension boundary with real-axis Fourier transform | LOCAL | Dominated convergence as Im z approaches 0 from below; use h ∈ L1. |
| D-11 | Define symmetric Cauchy PV at ξ | LOCAL | A small local predicate/limit definition is likely enough. Do not claim a standard Mathlib PV API until exact declaration is found. |
| D-12 | Prove PV exists for the K–K integrands | LOCAL | Since χ is Schwartz on the real axis, split χ(η)=χ(ξ)+(χ(η)-χ(ξ)) near ξ; the difference quotient is locally bounded, the constant term cancels symmetrically, and Schwartz decay controls tails. |
| D-13 | Lower-half-plane Cauchy boundary identity | NEW / AUDIT | Needs a contour construction or equivalent Hilbert-transform/distribution identity. No exact Plemelj theorem verified. |
| D-14 | Vanishing large-contour contribution | LOCAL, contour route | D-08 with N>1 bounds the semicircle term. The estimate must be formalized. |
| D-15 | Small-indentation half-residue and orientation | LOCAL, contour route | Prove the lower indentation orientation and limit; do not hide the sign in an upper-half-plane theorem. |
| D-16 | Fourier transform of sgn as a tempered distribution | NEW / AUDIT, convolution route | No exact pinned Mathlib/Physlib theorem identified. Required identity is F(sgn)=PV(1/(π i ξ)) under this convention. |
| D-17 | Product-to-convolution theorem involving a tempered distribution and Schwartz transform | NEW / AUDIT, convolution route | Need exact distribution-space convolution/multiplication theorem and normalization. Not established by Schwartz Fourier inversion. |
| D-18 | Derive K–K Hilbert-transform identity from D-16/D-17 | LOCAL only after D-16/D-17 | Must prove distributional convolution equals the stated symmetric PV pointwise for Schwartz χ. |
| D-19 | Separate complex identity into real and imaginary equations | LOCAL | Algebraic decomposition after D-13 or D-18. |
| D-20 | Non-vacuity witness h(t)=e^{-1/t-t} for t>0, zero otherwise | LOCAL | Prove smooth flat extension, nonzero, real, causal, and Schwartz. It is not a physical response claim. |
| D-21 | Sign-flipped false mutants | LOCAL | Use a non-vacuity witness or independent diagnostic fixture; theorem-level contradiction needs a proved counterexample, not only a numerical test. |
| D-22 | Weakened-hypothesis negative statement | LOCAL / DESIGN | A merely continuous causal kernel does not automatically support the claimed smooth boundary/PV proof. Phrase as “not justified by this contract,” not universal impossibility. |

## 4. Existing pinned Fourier and complex-analysis foundation

### 4.1 Mathlib Fourier-on-Schwartz

Pinned source: Mathlib/Analysis/Distribution/SchwartzSpace/Fourier.lean.

Verified source-level declarations include:
- SchwartzMap.fourierTransformCLM
- SchwartzMap.fourier_coe
- SchwartzMap.fourierTransformCLM_apply
- SchwartzMap.fderivCLM_fourier_eq
- SchwartzMap.fourier_fderivCLM_eq
- Fourier bilinear and Plancherel identities.

This provides the transform on Schwartz space and its Schwartz-space structure. It does not itself establish the causal half-plane extension or K–K.

### 4.2 PhyslibAlpha Fourier modules

Pinned PhyslibAlpha PR #2 branch:
- PhyslibAlpha/Mathematics/Fourier/Inversion.lean — pointwise Fourier inversion for Schwartz functions, including integral_char_smul_fourier, integral_char_mul_fourier, and integrability of the inversion integrand.
- PhyslibAlpha/Mathematics/Fourier/Integral.lean — Fourier-integral differentiability and decay estimates for Fourier integrals; imports Mathlib Fourier derivative foundations.
- PhyslibAlpha/Mathematics/Fourier/SchwartzDecay.lean — L1 bound for Fourier transforms of Schwartz functions.

These are useful for D-04 through D-06 and general Fourier foundations. They do not supply D-13 or D-16 through D-18.

### 4.3 Pinned Mathlib complex Cauchy foundation

Pinned source: Mathlib/Analysis/Complex/CauchyIntegral.lean.

Verified relevant declarations include:
- Complex.integral_boundary_rect_eq_zero_of_differentiable_on_off_countable
- Complex.integral_boundary_unbounded_rect_eq_zero_of_differentiable_on_off_countable
- Complex.tendsto_integral_boundary_unbounded_rect_one_side_atTop_nhds_sum_other_two_sides
- Complex.two_pi_I_inv_smul_circleIntegral_sub_inv_smul_of_differentiable_on_off_countable

The unbounded-rectangle theorem is stated for the positive-imaginary unbounded direction. The first route needs a proved lower-half-plane reflection/conjugation reduction and a checked orientation. The circle Cauchy formula is not a Plemelj theorem. This is a strong foundation for D-13 through D-15, not a completed proof.

## 5. Route comparison

### Route A — lower-half-plane contour

1. Define the one-sided extension.
2. Prove holomorphicity and uniform lower-half-plane decay.
3. Apply the pinned Cauchy–Goursat foundation after proving the reflection/orientation reduction.
4. Establish the boundary limit and small-indentation term.
5. Prove symmetric PV existence and split into real/imaginary parts.

**Advantages:** pinned Cauchy APIs exist; route mirrors the contract's current analytic-extension structure; sign and half-plane remain explicit.

**Risks:** lower-half-plane reduction is not directly supplied; boundary/PV limit is still a local proof; contour geometry and improper-integral limits may be proof-intensive.

### Route B — Fourier/distribution convolution

For causal h, sgn(t)h(t)=h(t) (including t=0, since the smooth causal Schwartz kernel is flat there). Under the negative-exponent convention, the distributional Fourier transform of sgn is
[
\mathcal F(\operatorname{sgn})=\operatorname{PV}\frac{1}{\pi i\xi}.
]
Taking Fourier transforms of the product would yield a Hilbert-transform/PV identity, from which the same K–K pair follows.

**Advantages:** may avoid constructing a half-plane holomorphic extension and a semicircle/indentation contour; provides an elegant real-line derivation.

**Risks:** requires a tempered-distribution Fourier transform of the sign function, a product-to-convolution theorem with the exact normalization, and a pointwise identification of the distributional convolution with the contract's symmetric PV. None of these exact APIs has been verified in the pinned source. Existing Schwartz Fourier inversion is not a substitute.

### Route decision

**Provisional lead: Route A (contour), with Route B retained as a parallel API audit.** This is not a claim that Route A is shorter in Lean. It is the route with the more clearly identified pinned mathematical foundation today. Change the decision only if the Route B audit identifies exact reusable distribution APIs and a shorter fully specified dependency chain.

## 6. Function-class decision

Retain Schwartz for the first theorem. It is much smaller than the class of physical impulse responses, and the canonical relaxation kernel e^{-t} 1_{t≥0} is excluded because of its jump at zero. This limitation must be prominent in the contract and any abstract/paper claim.

Do not silently generalize to weighted L1. The conditions h ∈ L1 and t h ∈ L1 give useful boundary differentiability, but do not alone settle tail convergence of the unsubtracted PV transform. A future weaker-class contract should state exact additional decay, Hardy-space, or Lp assumptions and prove the corresponding boundary theorem.

### Non-vacuity witness

Use h₀(t)=e^{-1/t-t} for t>0 and zero otherwise. The extension is flat at zero; the exponential tail and derivatives decay rapidly at positive infinity. The formal witness should establish:
- h₀ is not identically zero;
- real-valuedness;
- causality;
- smoothness and Schwartz decay;
- nonzero transform at a chosen point, e.g. χ(0)=∫₀∞h₀(t)dt>0.

This witness prevents the signature module from accepting a vacuous zero-only interpretation. It does not prove that the baseline covers discontinuous physical relaxation responses.

## 7. Next source-audit tasks

Before P2 acceptance / P3 theorem proposal:

1. Inspect pinned Mathlib and Physlib source for exact Fourier transform of sgn in tempered distributions.
2. Inspect for distributional convolution, multiplication by a Schwartz function, and product-to-convolution Fourier identities; record exact signatures and normalization.
3. If absent, record Route B as requiring new general-purpose library work; do not begin it in PhysTian without separate design review.
4. For Route A, map exact lower-half-plane reflection, contour side limits, indentation, and PV existence lemmas to pinned declarations or small local obligations.
5. Convert the table in §3 into a dependency DAG with proof inputs/outputs and an explicit acceptance test for each obligation.
6. Obtain independent mathematical review of the final route and function-class statement.

## 8. Non-authorization and status

This document is an API/dependency map only. It does not authorize theorem declarations or theorem skeletons; Physlib/PhyslibAlpha or PhysTian source implementation; weakening or changing the function-class contract; material/device-specific response modeling; simulation, paid compute, external data acquisition, foundry engagement, layout, DRC/LVS, fabrication, or measurement.

**Decision:** Schwartz baseline retained; contour route is the provisional lead; convolution route remains an API-audit candidate. Overall causal-response contract acceptance remains OPEN.
