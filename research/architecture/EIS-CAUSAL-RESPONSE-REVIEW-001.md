# EIS-CAUSAL-RESPONSE-REVIEW-001

**Status:** REVIEW FINDINGS — CONTRACT NOT YET ACCEPTED  
**Date:** 2026-12-21  
**Parent:** EIS-CAUSAL-RESPONSE-CONTRACT-001 / PR #158  
**Branch:** `research/eis-phystian-foundation-001`  
**Scope:** Mathematical consistency and pinned Mathlib API inventory; no theorem implementation

## 1. Review disposition

The current scalar LTI contract is a coherent deliberately strong baseline. The Fourier convention, half-plane choice, and candidate Kramers–Kronig signs are mutually consistent. The assumptions are sufficient in principle for a clean first result, provided the boundary-value and principal-value arguments are made explicit.

**Disposition: conditionally sound as a review draft; not accepted as an implementation-ready theorem contract.**

No Lean declaration, proof, Physlib source change, or material/device response model is authorized by this review.

## 2. Independent convention and sign check

The normative transform is

\[
\chi(\xi)=\int_0^\infty e^{-2\pi i\xi t}h(t)\,dt.
\]

For complex \(z=\xi+i\upsilon\), the exponential has magnitude

\[
|e^{-2\pi izt}|=e^{2\pi\upsilon t}.
\]

For \(t\geq0\), this decays when \(\upsilon<0\). Thus the causal extension is in the **lower** half-plane, as stated in the contract.

For the lower-half-plane contour, positive orientation around the lower domain is clockwise. Applying Cauchy's formula with that orientation gives the real-axis boundary identity in the form

\[
\chi(\xi)=\frac{i}{\pi}\operatorname{PV}
\int_{-\infty}^{\infty}\frac{\chi(\eta)}{\eta-\xi}\,d\eta,
\]

provided the contour-at-infinity contribution vanishes and the boundary limiting operation is justified. Writing \(\chi=u+iv\), and separating real and imaginary parts, gives

\[
u(\xi)=-\frac{1}{\pi}\operatorname{PV}
\int_{-\infty}^{\infty}\frac{v(\eta)}{\eta-\xi}\,d\eta,
\qquad
v(\xi)=+\frac{1}{\pi}\operatorname{PV}
\int_{-\infty}^{\infty}\frac{u(\eta)}{\eta-\xi}\,d\eta.
\]

**Finding:** the contract's candidate signs are correct for its stated negative-exponent transform and lower-half-plane convention. They would not be safe to transplant into a positive-exponent / upper-half-plane convention.

This derivation is a mathematical review, not a Lean proof. In particular, the boundary identity above still depends on a rigorous limiting argument around the real-axis singularity.

## 3. Strength and consequences of the Schwartz-plus-causality baseline

The assumptions \(h\in\mathcal S(\mathbb R)\) and \(h(t)=0\) for \(t<0\) imply that every derivative of \(h\) vanishes at zero: each derivative is continuous, and it is identically zero on the open negative half-line.

For \(\operatorname{Im}z\leq0\), the exponential factor has magnitude at most one. Repeated integration by parts on \([0,\infty)\), with the zero boundary terms at \(t=0\), gives for nonzero \(z\)

\[
\widetilde\chi(z)
=\left(\frac{1}{2\pi iz}\right)^N
\int_0^\infty e^{-2\pi izt}h^{(N)}(t)\,dt
\]

, hence

\[
|\widetilde\chi(z)|
\leq \frac{\|h^{(N)}\|_{L^1(0,\infty)}}{(2\pi|z|)^N}.
\]

This supplies uniform algebraic decay throughout the closed lower half-plane, away from the origin, for every fixed positive integer \(N\). It is stronger than merely proving decay on the real axis and is the useful estimate for eliminating a large lower contour.

The extension is holomorphic in the open lower half-plane by differentiation under the integral on compact subsets, where the exponential gives uniform domination for the required derivatives. The real-axis transform is the ordinary Fourier transform of the Schwartz function.

**Contract refinement recommended:** state the uniform lower-half-plane estimate as a separate lemma obligation, rather than relying on the phrase “rapidly decaying boundary response.” Also specify that the holomorphic extension is defined by the one-sided Laplace/Fourier integral, and that the boundary value is established separately.

## 4. Boundary-value and principal-value gap

The displayed K–K equations are not obtained from Fourier inversion alone. The proof still needs a theorem that justifies all of the following:

1. The Cauchy integral over a contour below the real axis is valid for the analytic extension.
2. The large-contour contribution vanishes using the uniform estimate in §3.
3. The contour is brought to the real axis while avoiding the singular point \(\eta=\xi\).
4. The small indentation contributes the required half-residue term.
5. The remaining two-sided integral converges in the symmetric Cauchy principal-value sense.
6. The resulting complex identity can be separated into real and imaginary parts.

The contract currently defines the principal value by a symmetric deletion limit, which is appropriate. It should additionally make clear that this is a limit in \(\mathbb C\) (or separately in \(\mathbb R\) after decomposition), and that existence is a theorem obligation, not an assumption hidden in notation.

For this smooth, rapidly decaying boundary response, the local singularity can be isolated by writing
\[
\chi(\eta)=\chi(\xi)+(\chi(\eta)-\chi(\xi)).
\]
The difference quotient is locally bounded because the boundary transform is differentiable; the constant term is handled by the symmetric principal value. This is a promising route to a self-contained Plemelj-style boundary lemma, but it still needs a formal proof and exact integral API mapping.

## 5. Pinned Mathlib API inventory

The PhysTian P0 manifest pins Mathlib at
`fc4f59e577feb1a4956671bc04ac18aaaf8cd842`
and Lean 4.36.0.

### 5.1 Verified source-level entry point

At that exact Mathlib revision, `Mathlib/Analysis/Complex/CauchyIntegral.lean` exists. Its module documentation identifies these relevant declarations:

- `Complex.integral_boundary_rect_eq_zero_of_differentiable_on_off_countable`
- `Complex.integral_boundary_unbounded_rect_eq_zero_of_differentiable_on_off_countable`
- `Complex.tendsto_integral_boundary_unbounded_rect_one_side_atTop_nhds_sum_other_two_sides`
- `Complex.circleIntegral_sub_inv_smul_of_differentiable_on_off_countable`
- `Complex.two_pi_I_inv_smul_circleIntegral_sub_inv_smul_of_differentiable_on_off_countable`

The file provides Cauchy–Goursat and circle Cauchy-integral results, and an unbounded-rectangle result with decay and side-integrability hypotheses. These are real reusable analytic foundations, but the existence of these declarations does **not** itself establish the required lower-half-plane boundary/PV identity. A proof route must still be selected and the actual theorem signatures and hypotheses checked in Lean.

The module imports `Mathlib/Analysis/Calculus/ParametricIntervalIntegral`, `Mathlib/MeasureTheory/Integral/CircleIntegral`, and `Mathlib/MeasureTheory/Integral/IntegralEqImproper`, among others. This suggests a contour/rectangle route is available without assuming a prepackaged Plemelj theorem.

### 5.2 Still unverified / not located

The pinned source inspection has not established a reusable theorem implementing the exact Sokhotski–Plemelj boundary limit required here, nor a ready-made Cauchy principal-value integral abstraction matching the contract's symmetric deletion definition.

The following remain open API tasks:

- Exact signatures and usable hypotheses of the Cauchy boundary-rectangle and circle-integral declarations above.
- A formal construction of the lower-half-plane contour/indentation or an equivalent rectangle-and-limit proof.
- A principal-value definition and convergence lemma compatible with the symmetric deletion limit.
- A boundary differentiability theorem for \(\chi\) and an integral decomposition handling the local singularity.
- A formal uniform lower-half-plane decay bound derived from the Schwartz and support assumptions.
- A precise differentiation-under-the-integral / holomorphicity API route for the one-sided transform.

Do not invent theorem names or assume a Plemelj API exists. If the pinned Mathlib lacks a suitable abstraction, define a small local PV predicate and prove only the required lemmas, or propose a separately reviewed general-purpose Physlib addition.


### 5.3 Signature-level contour result inspected

The pinned source body was inspected, not just its module documentation. In namespace `Complex`, the unbounded-rectangle result has the following shape (with implicit section variables `f`, `x₁`, `x₂`, and `y`):

```lean
theorem integral_boundary_unbounded_rect_eq_zero_of_differentiable_on_off_countable
    (hcont : ContinuousOn f ([[x₁, x₂]] ×ℂ (Ici y)))
    (s : Set ℂ) (hs : s.Countable)
    (hdiff : ∀ x ∈ ((Ioo (min x₁ x₂) (max x₁ x₂)) ×ℂ (Ioi y)) \ s,
      DifferentiableAt ℂ f x)
    {C₁ : E}
    (hC₁ : Tendsto
      (fun m ↦ I • ∫ (t : ℝ) in y..m, f (x₁ + t * I))
      atTop (𝓝 C₁))
    {C₂ : E}
    (hC₂ : Tendsto
      (fun m ↦ I • ∫ (t : ℝ) in y..m, f (x₂ + t * I))
      atTop (𝓝 C₂))
    (htendsto :
      Tendsto f (comap im atTop ⊓ 𝓟 ([[x₁, x₂]] ×ℂ univ)) (𝓝 0)) :
    (∫ (t : ℝ) in x₁..x₂, f (t + y * I)) + C₂ - C₁ = 0
```

This result is explicitly for a rectangle unbounded toward positive imaginary infinity. It is not directly the lower-half-plane result needed by this contract. A reflection/conjugation reduction may make it reusable, but that reduction and its orientation signs must be proved rather than assumed. The result also assumes limits for the vertical sides; those side limits need to be discharged from the transform's decay estimate.

The source additionally contains the corresponding circle Cauchy formula. The inspected declaration is:

```lean
theorem two_pi_I_inv_smul_circleIntegral_sub_inv_smul_of_differentiable_on_off_countable
    {R : ℝ} {c w : ℂ} {f : ℂ → E} {s : Set ℂ}
    (hs : s.Countable) (hw : w ∈ ball c R)
    (hc : ContinuousOn f (closedBall c R))
    (hd : ∀ x ∈ ball c R \ s, DifferentiableAt ℂ f x) :
    ((2 * π * I : ℂ)⁻¹ • ∮ z in C(c, R), (z - w)⁻¹ • f z) = f w
```

That theorem is for a full circle and a point strictly inside the disk. It is a genuine Cauchy API, but it does not directly provide the half-plane boundary/PV formula. A contour decomposition or another local boundary argument is still needed.

**API conclusion:** a useful Cauchy–Goursat foundation exists at the pinned revision. The exact lower-half-plane contour construction and the Plemelj/PV limit remain local proof obligations unless a separate exact API is found. Do not describe the Cauchy APIs as a pre-existing K–K theorem.

## 6. Negative-fixture review

The existing negative fixtures are directionally appropriate, with these refinements:

- **Two-sided Gaussian:** \(h(t)=e^{-t^2}\) is a valid real Schwartz noncausal example. Its transform extends entire but does not satisfy the causal lower-half-plane decay argument; retain this as an assumption-removal diagnostic, not as a claim that no dispersion relation of any kind can hold.
- **Complex causal kernel:** dropping reality removes the Hermitian symmetry conclusion. Do not imply that causality/analyticity itself fails.
- **Delta feedthrough:** outside the ordinary Schwartz-function baseline; a distributional extension is needed. A constant response may be handled by a subtraction or feedthrough decomposition, but that is a different contract.
- **Nondecaying response and real-axis poles:** correctly classified as outside the baseline; their negative fixtures should not assert a universal failure of every possible subtracted or distributional K–K relation.
- **Wrong-half-plane sign:** retain as a convention regression test.

## 7. Required contract edits before acceptance

1. Add the uniform lower-half-plane decay lemma obligation and the integration-by-parts rationale from §3.
2. Add an explicit boundary/PV lemma obligation, including the local subtraction \(\chi(\eta)-\chi(\xi)\) and small-indentation contribution.
3. Clarify that the boundary transform is differentiable on the real axis and state which regularity result establishes it.
4. Keep the current signs unchanged.
5. Record the exact Mathlib source path and pinned revision; mark the listed Cauchy declarations as candidate APIs pending signature-level verification.
6. Keep distributional, subtracted, matrix-valued, and device-specific extensions separate.

## 8. Acceptance decision and next gate

**P2 causal-response contract review: NOT YET ACCEPTED.**

The convention and sign sub-gate passes. The function-class rationale is plausible and can be made explicit. The principal-value/boundary theorem and signature-level API mapping remain open.

Next gate, still before implementation:

- revise the contract to include the missing decay and boundary/PV obligations;
- inspect the exact pinned Cauchy theorem signatures and candidate interval-integral APIs;
- produce a small theorem-dependency map with each obligation classified as (a) existing pinned API, (b) short local lemma, or (c) new general-purpose library work;
- have the revised contract reviewed before authorizing any Lean theorem skeleton.

**Non-authorization:** no Lean implementation, Physlib source change, simulation, paid compute, material/device model, foundry activity, layout, DRC/LVS, fabrication, or measurement is included or authorized.
