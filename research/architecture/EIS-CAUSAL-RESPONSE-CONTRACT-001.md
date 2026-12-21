# EIS-CAUSAL-RESPONSE-CONTRACT-001

**Status:** REVIEW DRAFT — NO LEAN THEOREM AUTHORIZED  
**Date:** 2026-12-21  
**Parent:** EIS-PHYSTIAN-FOUNDATION-001 / PR #158  
**Scope:** Scalar, linear, time-invariant causal response; strong sufficient-function-class baseline

## 1. Purpose and decision boundary

This contract fixes a mathematically explicit starting point for causal response and the associated unsubtracted Kramers–Kronig (K–K) dispersion relations. It is a review artifact, not a proof and not a material or device model.

The initial contract deliberately chooses a strong, tractable function class. It does not claim to be the most general physically useful class. Generalization to distributions, instantaneous feedthrough, nonzero high-frequency limits, real-axis poles, matrix-valued response, or nonlinear/time-varying systems requires separate contracts.

**No K–K theorem is to be added to Lean until these definitions, the transform convention, assumptions, and sign equations have been reviewed and the exact Mathlib/Physlib APIs have been audited.**

## 2. Mathematical object and assumptions

The baseline response is a real-valued impulse-response kernel h : ℝ → ℝ. It represents a scalar linear time-invariant system through convolution, when defined:

y(t) = (h * x)(t) = ∫ h(τ) x(t − τ) dτ.

Assumptions:

- **CR-1 — Schwartz regularity:** h is a Schwartz function on ℝ.
- **CR-2 — Causality:** h(t) = 0 for every t < 0; equivalently, supp(h) ⊆ [0,∞).
- **CR-3 — Reality:** h(t) is real-valued. This is the real-system assumption and yields Hermitian symmetry of the frequency response.
- **CR-4 — No singular feedthrough:** h is an ordinary Schwartz function, not a distribution containing a Dirac delta or its derivatives. Instantaneous feedthrough is excluded.

CR-1 and CR-2 are intentionally stronger than bare causality. Smoothness across t = 0 and vanishing for t < 0 force all derivatives at zero to vanish. This gives a clean rapid-decay setting for the first theorem. It is not asserted to cover every physical impulse response.

## 3. Fourier convention — normative

Use the Mathlib/Physlib Fourier convention:

𝓕h(ξ) = ∫_{−∞}^{∞} exp(−2πiξt) h(t) dt.

Here ξ is **cyclic frequency** (cycles per unit time), not angular frequency. Since h(t) = 0 for t < 0:

χ(ξ) = 𝓕h(ξ) = ∫₀∞ exp(−2πiξt) h(t) dt.

Angular frequency is ω = 2πξ. If angular frequency is used later, rewrite the exponent as exp(−iωt), and change the variable and measure consistently. Do not mix a cycles-per-second variable with an angular-frequency exponent.

### 3.1 Analytic extension and half-plane

For complex z with Im(z) < 0, define:

χ̃(z) = ∫₀∞ exp(−2πizt) h(t) dt.

For t ≥ 0, the exponential magnitude is exp(2π Im(z)t), which decays when Im(z) < 0. Under CR-1 and CR-2, this is the intended lower-half-plane holomorphic extension; its boundary value on the real axis is χ(ξ).

**Half-plane decision:** with the negative-exponent forward transform and support in nonnegative time, analyticity is in the **lower** half-plane. A switch to the positive-exponent convention switches the half-plane and changes the displayed sign convention.

## 4. Boundary symmetry

Under CR-3:

χ(−ξ) = conjugate(χ(ξ)).

Consequently, Re χ is even and Im χ is odd. These are consequences of the real-valued time-domain kernel, not independent assumptions. They should be separate lemmas in a later formalization so the role of CR-3 remains visible.

## 5. Unsubtracted dispersion relations and sign

For the lower-half-plane analytic extension and the Fourier convention in §3, the candidate unsubtracted relations are:

Re χ(ξ) = −(1/π) PV ∫₋∞∞ Im χ(η)/(η − ξ) dη

Im χ(ξ) = +(1/π) PV ∫₋∞∞ Re χ(η)/(η − ξ) dη

PV is the Cauchy principal value:

PV ∫₋∞∞ g(η)/(η − ξ) dη
= lim ε↓0 [ ∫₋∞^{ξ−ε} g(η)/(η−ξ) dη + ∫_{ξ+ε}∞ g(η)/(η−ξ) dη ],

provided the limit exists.

The minus sign in the real-part equation and plus sign in the imaginary-part equation are paired with the **lower-half-plane** convention above. They must not be copied from an upper-half-plane convention without re-derivation.

The same equations hold in angular frequency after consistently substituting ω = 2πξ and Ω = 2πη and transforming the integration variable and denominator together.

## 6. Why the baseline is unsubtracted

CR-1 and CR-2 provide a rapidly decaying boundary response and exclude an instantaneous delta contribution. The intended baseline therefore has χ(ξ) → 0 as |ξ| → ∞ along the real axis, with the regularity needed for the principal-value expressions.

This decay condition is part of the chosen sufficient theorem contract; it must not be dropped while retaining an unsubtracted conclusion.

### 6.1 Explicitly excluded extensions

The following cases are outside this baseline and require a later contract:

- **Instantaneous feedthrough:** a term a δ(t) contributes a constant a to the frequency response and is not an ordinary Schwartz kernel.
- **Nonzero high-frequency asymptote:** subtract the asymptotic constant, or use a justified higher-order subtraction. The number and form of subtractions must be explicit.
- **Real-axis poles or lossless modes:** require a specified distributional or contour-indentation treatment and residue terms; do not silently use the regular principal-value formula.
- **Slowly decaying or nonsmooth kernels:** require a different function space and a separate proof of boundary values, convergence, and principal-value existence.
- **Matrix/tensor-valued response:** requires a componentwise or operator-valued contract, including domain and boundedness assumptions.
- **Nonlinear or time-varying response:** is not represented by this scalar LTI convolution contract.

## 7. Candidate theorem decomposition — not Lean declarations

Keep the formalization in distinct obligations:

1. **Causal transform extension:** CR-1 and CR-2 imply χ̃ is well-defined and holomorphic for Im(z) < 0, with real-axis boundary value 𝓕h.
2. **Reality symmetry:** CR-3 implies χ(−ξ) = conjugate(χ(ξ)).
3. **Boundary regularity and decay:** establish the boundary regularity and decay needed for the contour argument and principal-value limits.
4. **Lower-half-plane Cauchy boundary identity:** derive the sign-sensitive boundary formula for the selected orientation.
5. **K–K pair:** obtain the two equations in §5 from the boundary identity.

Do not collapse these into one theorem with hidden analytic assumptions. The K–K pair depends on the analytic extension and boundary-limit theorem, not merely on Fourier inversion.

## 8. Negative fixtures and assumption-removal tests

Before theorem acceptance, add mathematical counterexamples or negative fixtures that demonstrate why the hypotheses are present:

| Fixture | Deliberate change | Required observation |
|---|---|---|
| noncausal_two_sided_kernel | Use a real two-sided Schwartz kernel with nonzero support at negative time, e.g. h(t) = exp(−t²). | Causality is absent. Its Fourier transform is entire, but it grows in imaginary directions, so the lower-semicircle decay needed by this causal contour argument does not follow. |
| complex_kernel_without_reality | Drop CR-3 while retaining a causal complex kernel. | Do not infer Hermitian symmetry or even/odd real/imaginary parity. |
| instantaneous_delta_feedthrough | Add a δ(t) term. | The ordinary Schwartz-function contract no longer applies; the response has a constant feedthrough term and requires a distribution/subtraction extension. |
| nondecaying_response | Drop the required high-frequency decay. | Do not accept the unsubtracted relation without a separate convergence/subtraction argument. |
| real_axis_pole | Introduce a lossless real-axis pole. | Ordinary boundary PV handling is insufficient without a declared residue/distribution convention. |
| wrong_half_plane_sign | Pair the negative-exponent transform with an upper-half-plane sign formula. | The convention/sign consistency check must fail. |

A negative fixture is not a proof of the corresponding general theorem. It guards against silently weakening the contract.

## 9. Physlib / Mathlib source audit required before P3

The pinned Physlib PR #2 branch provides the three existing complex interference identities. It does not provide a causal-response or K–K theorem.

The inspected Physlib sources provide useful starting points:

- PhyslibAlpha/Mathematics/Fourier/Inversion.lean: Fourier inversion for Schwartz functions on the line.
- PhyslibAlpha/Mathematics/Fourier/Integral.lean: Fourier integral and derivative/integrability results.
- PhyslibAlpha/Mathematics/Fourier/SchwartzDecay.lean: an integrability bound for Fourier transforms of Schwartz functions.
- PhyslibAlpha/Optics/Interference.lean: existing optical cross-term identities.

These are not, by themselves, a K–K proof. The current audit has **not** identified and verified exact reusable APIs for:
- complex differentiability/holomorphic extension on a half-plane;
- Cauchy integral theorem/formula on a half-disk or equivalent contour domain;
- boundary limits and the Sokhotski–Plemelj formula;
- existence and algebraic properties of the required principal-value integrals;
- the decay estimate needed to eliminate the semicircle contribution.

The source/API inventory for those items is an explicit pre-theorem task. Do not infer that Fourier inversion supplies any of them.

## 10. Review questions and acceptance criteria

P2 contract review is accepted only when reviewers agree on:

1. The physical interpretation and scalar LTI scope of h.
2. CR-1 through CR-4, including the deliberate exclusion of instantaneous feedthrough.
3. The exact Mathlib Fourier convention and lower-half-plane analyticity result.
4. The sign of both dispersion equations, derived from the selected contour orientation.
5. The principal-value definition and sufficient regularity/convergence assumptions.
6. The separation between the baseline unsubtracted theorem and future subtracted/distributional extensions.
7. The negative fixtures and their expected failure classifications.
8. The exact Mathlib/Physlib APIs needed, or a documented gap if no suitable API exists.

After review, a separate implementation proposal may define a small Lean API and theorem-statement skeleton. No proof implementation should begin merely because the prose contract is present.

## 11. Scope and non-authorization

This document is a mathematical contract proposal only.

It does not define a silicon carrier-depletion model, material parameters, a Tian device transfer function, detector responsivity, a PDK model, or an EIS measurement boundary. It does not establish a KKA algorithm, SoftMax equivalence, RFF error bound, physical performance, or energy efficiency.

No Lean theorem, source implementation, Physlib change, simulation, paid compute, external data acquisition, foundry engagement, layout, DRC/LVS, fabrication, or measurement is included or authorized by this contract.

**Decision requested:** review the mathematical contract and its assumptions. Only after acceptance should the project proceed to exact API inventory and a separate Lean implementation proposal.


## 12. Review amendment — explicit decay and boundary obligations

**Added 2026-12-21; this amendment does not change the status to ACCEPTED.**

### 12.1 Uniform lower-half-plane decay obligation

Under CR-1 and CR-2, every derivative of (h) vanishes at zero because each derivative is continuous and is zero on the negative half-line. Repeated integration by parts in the one-sided transform therefore has no boundary terms at zero. For each positive integer (N) and each nonzero (z) with (operatorname{Im}z\leq0), the intended estimate is

\[
|\widetilde\chi(z)|
\leq \frac{\|h^{(N)}\|_{L^1(0,\infty)}}{(2\pi|z|)^N}.
\]

This is a uniform lower-half-plane estimate, not merely real-axis decay. The later proof must establish the integration-by-parts identity, integrability of each derivative, and the estimate in Lean. It is the proposed justification for eliminating the large lower-contour contribution and for the required vertical-side limits.

### 12.2 Holomorphic extension and boundary value are separate obligations

The later formalization must separately establish:
- convergence and complex differentiability of the one-sided transform on compact subsets of (operatorname{Im}z<0), including the domination needed for differentiation under the integral;
- agreement of the real-axis boundary value with the ordinary Fourier transform of the Schwartz kernel;
- differentiability/regularity of that boundary transform sufficient for the local principal-value argument.

Do not infer the boundary-value result solely from holomorphicity in the open half-plane.

### 12.3 Explicit boundary/PV proof obligation

The lower-half-plane contour argument must state how the contour approaches the real axis and how the singularity at (z=\xi) is bypassed. The proof must account for:
1. the vanishing large-contour contribution;
2. the small indentation contribution and its orientation-dependent half-residue;
3. convergence of the symmetric deletion limit defining PV;
4. separation into real and imaginary parts.

A candidate local argument is to isolate the singularity using the boundary regularity of (chi), writing (chi(\eta)=\chi(\xi)+(\chi(\eta)-\chi(\xi))) near (\xi). The difference quotient is then locally bounded; the constant term is handled by the symmetric principal value. This is a proof route to formalize, not an assumed theorem.

### 12.4 Pinned API status

The P0 manifest pins Mathlib revision `fc4f59e577feb1a4956671bc04ac18aaaf8cd842`. The source file `Mathlib/Analysis/Complex/CauchyIntegral.lean` contains relevant Cauchy–Goursat, unbounded-rectangle, and circle Cauchy-integral results. The unbounded-rectangle result is stated for positive-imaginary unboundedness; using it for this lower-half-plane contract requires a proved reflection/conjugation reduction. The circle formula is not a Plemelj/PV theorem.

No exact ready-made principal-value/Sokhotski–Plemelj API has yet been verified. The theorem dependency map must therefore classify the boundary/PV result as a local proof obligation unless further source inspection establishes an exact reusable API. Do not create theorem declarations until that map and this contract are reviewed.

**Review state remains REVIEW DRAFT — NO LEAN THEOREM AUTHORIZED.**
