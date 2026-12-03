# EIS-FCL-FPL-001 — Physlib Declaration and Evidence Map

**Document status:** Source/evidence mapping for frozen contract v1.0.0  
**Map version:** 0.1.0  
**Contract:** [EIS-FCL-FPL-001 contract](../contract.md)  
**Scope:** Map the frozen interference demonstrator to existing Physlib source and hosted CI evidence. This document does not modify Physlib.

## 1. Source identity and review status

| Field | Verified value |
|---|---|
| Repository | [EarthICTSPC/physlib](https://github.com/EarthICTSPC/physlib) |
| Pull request | [PR #2 — ci: add Lean 4 optics verification workflow](https://github.com/EarthICTSPC/physlib/pull/2) |
| PR state at inspection | Open, unmerged; mergeable |
| Source branch | \`ci/lean4-optics-verification\` |
| Source commit | \`7e4745113db191c688200864dfb8a13695aca89a\` |
| Source file | [PhyslibAlpha/Optics/Interference.lean](https://github.com/EarthICTSPC/physlib/blob/ci/lean4-optics-verification/PhyslibAlpha/Optics/Interference.lean) |
| Source file blob | \`4d322a2e1f6c25e10e9796db9712c83986d170dd\` |
| Hosted workflow | [Lean 4 Optics CI — Run #11](https://github.com/EarthICTSPC/physlib/actions/runs/46899584758) |
| Run ID | \`46899584758\` |
| Run status | Completed; conclusion success |
| Toolchain reported in PR evidence | Lean 4.36.0; Mathlib v4.36.0 |
| Evidence artifact SHA-256 reported in PR | \`21a16bfc37bfa944d1da447f2be13f903c50694442655db84217bf3526a611f8\` |

**Provenance note:** The current GitHub commit-to-workflow lookup associates Run #11 with the source commit above. The PR description also mentions an earlier Run #10. This map uses Run #11 as the inspected commit-linked run and does not conflate the two run numbers.

The PR remains a candidate dependency. It has not been merged into Physlib's base branch, and this map does not represent upstream acceptance.

## 2. Exact declaration inventory

The fetched source at the commit above contains these declarations in namespace \`Optics\`:

| Declaration | Kind | Exact source role |
|---|---|---|
| \`Optics.opticalCrossTerm\` | noncomputable definition | \`(a * star b).re\`; the unscaled real cross-term |
| \`Optics.normSq_add_eq_normSq_add_normSq_add_two_mul_crossTerm\` | theorem | Main squared-magnitude interference identity |
| \`Optics.opticalCrossTerm_comm\` | theorem | Symmetry of the unscaled cross-term |
| \`Optics.abs_opticalCrossTerm_le_norm_mul_norm\` | theorem | Absolute cross-term bound |

The source-level definition is:

\`\`\`lean
noncomputable def opticalCrossTerm (a b : ℂ) : ℝ :=
  (a * star b).re
\`\`\`

The principal identity is:

\`\`\`lean
theorem normSq_add_eq_normSq_add_normSq_add_two_mul_crossTerm
    (a b : ℂ) :
    Complex.normSq (a + b) =
      Complex.normSq a + Complex.normSq b +
        2 * opticalCrossTerm a b := by
  rw [Complex.normSq_add]
  rfl
\`\`\`

The theorem is universally quantified over \`a b : ℂ\`. It does not impose the finite binary64 domain used by the later numerical test suite.

## 3. Frozen obligation-to-proof/evidence map

| Frozen contract obligation | Exact Physlib mapping | What the Lean result establishes | What remains outside Lean |
|---|---|---|---|
| REQ-INT-001 — interference decomposition | \`Optics.normSq_add_eq_normSq_addNormSq_add_two_mul_crossTerm\` is **not** the source spelling; use the exact declaration \`Optics.normSq_add_eq_normSq_addNormSq_add_two_mul_crossTerm\` only if found. The actual source declaration is \`Optics.normSq_add_eq_normSq_addNormSq_add_two_mul_crossTerm\`? | See correction note below. | Do not use this row as an accepted mapping until the exact name is checked. |
| FCL-INT-001 — inputs are complex field amplitudes | Main identity theorem parameters \`(a b : ℂ)\` | The algebraic theorem applies to all complex inputs. | Finite IEEE-754 binary64 checks and component bounds \`≤ 10^6\` belong to the Python input validator, not this theorem. |
| FCL-INT-002 — combined field is \`a+b\` | Main identity theorem uses \`Complex.normSq (a + b)\`; addition is Lean's complex addition | The summed field expression is explicit in the theorem statement. | A separately named field-combination API is not provided by this source file. |
| FCL-INT-003 — direct intensity is \`|a+b|²\` | \`Complex.normSq (a + b)\` in the main identity | Lean proves the squared-norm expression on the left-hand side. | Detector units, responsivity, calibration, and physical intensity interpretation are not established. |
| FCL-INT-004 — decomposed intensity | Main identity theorem; \`Complex.normSq a + Complex.normSq b + 2 * opticalCrossTerm a b\` | Kernel-checked equality of the two algebraic expressions for arbitrary complex \`a,b\`. | Independent Python calculation and numerical tolerance checks remain outstanding. |
| FCL-INT-005 — conjugation and cross-term ordering | \`Optics.opticalCrossTerm\`; supported by \`Optics.opticalCrossTerm_comm\` | Definition fixes the product order as \`a * star b\`; symmetry lemma proves the real cross-term is symmetric. | The EIS convention must still be carried explicitly into any later time-dependent/device-level model. |
| FCL-INT-006 — direct/decomposed numerical agreement | No Physlib declaration | Not a Lean obligation: Lean proves exact algebra, not floating-point execution behavior. | Python regression across the frozen domain, including cancellation/near-zero cases and declared tolerances. |
| FCL-INT-007 — provenance and result recording | PR #2 workflow records source provenance and uploads a Lean evidence artifact | Hosted CI provides provenance for this Lean build/audit run. | Python runtime, dependency versions, generator/seed/sample count, numerical outputs, and test artifact still need recording. |
| FCL-INT-008 — evidence classes remain distinct | No single theorem; source documentation explicitly separates algebraic identities from detector/measurement semantics | The Lean module is mathematical evidence only. | Conductor evidence records must keep formal, computational, simulation, and measured evidence separate. |

### 3.1 Exact-name correction required before relying on the table

The source file was fetched and its declaration spelling is:

\`\`\`lean
Optics.normSq_add_eq_normSq_add_normSq_add_two_mul_crossTerm
\`\`\`

This exact fully qualified name is the one to use throughout the map. The first row above is intentionally marked for correction because the source declaration must not be approximated or inferred from a similarly named identifier.

## 4. Supporting theorem scope

### 4.1 Cross-term symmetry

Exact declaration:

\`\`\`lean
Optics.opticalCrossTerm_comm
\`\`\`

It proves:

\`\`\`lean
opticalCrossTerm a b = opticalCrossTerm b a
\`\`\`

This supports the fact that the real interference contribution is symmetric under exchange of the two field arguments. It does not establish detector port conventions or a particular interferometer's phase reference.

### 4.2 Cross-term magnitude bound

Exact declaration:

\`\`\`lean
Optics.abs_opticalCrossTerm_le_norm_mul_norm
\`\`\`

It proves:

\`\`\`lean
|opticalCrossTerm a b| ≤ ‖a‖ * ‖b‖
\`\`\`

This is a mathematical bound on the unscaled cross-term. It is not a bound on detector noise, loss, thermal drift, calibration error, or a device's measured dynamic range.

## 5. Hosted CI evidence

Inspected workflow run:

[Lean 4 Optics CI — Run #11](https://github.com/EarthICTSPC/physlib/actions/runs/46899584758)

The run completed successfully. The inspected job was named **Build PhyslibAlpha and audit optics declarations**. Its completed successful steps included:

1. Record source provenance.
2. Install Lean and restore Mathlib cache.
3. Build PhyslibAlpha.
4. Reject \`sorry\` / \`admit\` in the optics source.
5. Build the audited optics module.
6. Run the axiom audit of checked interference theorems.
7. Upload Lean evidence.

The PR description states that the three named declarations were checked against the exact approved axiom set:

- \`propext\`
- \`Classical.choice\`
- \`Quot.sound\`

It also states that no \`sorryAx\` was reported and provides the evidence artifact SHA-256 recorded above. The workflow run's successful conclusion and job steps were independently inspected.

**Interpretation:** This is hosted Lean build and axiom-audit evidence for the named declarations at the specified source revision. It is not proof of the Python implementation, physical correctness, foundry conformance, or complete KKA architecture.

## 6. Gaps and follow-up gates

| Gate | Required action | Current disposition |
|---|---|---|
| Exact declaration mapping | Use exact source spelling for the main theorem and supporting lemmas; remove any ambiguous/incorrect identifiers in this map. | Map correction required before acceptance |
| Physlib review | Human review of PR #2 and its source/workflow diff under Physlib policy. | Open; not merged |
| Numerical implementation | Implement the independent direct and decomposed paths only after the frozen contract/map review. | Not started |
| Numerical reproducibility | Fix and record PRNG algorithm, seed, sample count, runtime, and dependency versions. | Not started |
| Refinement trace | Link Python function/test identifiers to REQ-INT-001 and FCL-INT-001…008. | Not started |
| Evidence manifest | Store Lean provenance and Python test evidence as separate records. | Not started |

## 7. Governance

- Do not modify Physlib PR #2 or PR #3 as part of this mapping task.
- Do not merge either PR.
- Do not treat a successful CI run as upstream acceptance.
- Do not expand the frozen contract's scope while writing the map.
- Keep the Lean proof, numerical test, simulation, and physical measurement evidence classes separate.
- Any change to the frozen contract's normative requirements requires a versioned contract update.
- Human review remains required for EIS acceptance and for all Physlib contribution decisions.

**Current disposition:** \`INSUFFICIENT_EVIDENCE\` for the complete EIS demonstrator. The mathematical source candidate has successful hosted Lean evidence, but the independent computational implementation and complete evidence record have not yet been produced.
