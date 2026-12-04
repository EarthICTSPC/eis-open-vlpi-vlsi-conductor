# EIS-FCL-FPL-001 — Physlib Declaration and Evidence Map

**Document status:** Source/evidence mapping for frozen contract v1.0.0  
**Map version:** 0.3.0  
**Contract:** [EIS-FCL-FPL-001 contract](../contract.md)  
**Scope:** Map the frozen interference demonstrator to existing Physlib source and hosted CI evidence. This document does not modify Physlib. Exact declaration names and source expressions below were rechecked against the immutable source commit and blob recorded in Section 1.

## 1. Source identity and review status

| Field | Verified value |
|---|---|
| Repository | [EarthICTSPC/physlib](https://github.com/EarthICTSPC/physlib) |
| Pull request | [PR #2 — ci: add Lean 4 optics verification workflow](https://github.com/EarthICTSPC/physlib/pull/2) |
| PR state at inspection | Open, unmerged; mergeable |
| Source branch | `ci/lean4-optics-verification` |
| Source commit | `7e4745113db191c688200864dfb8a13695aca89a` |
| Source file | [PhyslibAlpha/Optics/Interference.lean](https://github.com/EarthICTSPC/physlib/blob/ci/lean4-optics-verification/PhyslibAlpha/Optics/Interference.lean) |
| Source file blob | `4d322a2e1f6c25e10e9796db9712c83986d170dd` |
| Hosted workflow | [Lean 4 Optics CI — Run #11](https://github.com/EarthICTSPC/physlib/actions/runs/46899584758) |
| Run ID | `46899584758` |
| Run status | Completed; conclusion success |
| Toolchain reported in PR evidence | Lean 4.36.0; Mathlib v4.36.0 |
| Evidence artifact SHA-256 reported in PR | `21a16bfc37bfa944d1da447f2be13f903c50694442655db84217bf3526a611f8` |

**Provenance note:** The current GitHub commit-to-workflow lookup associates Run #11 with the source commit above. The PR description also mentions an earlier Run #10. This map uses Run #11 as the inspected commit-linked run and does not conflate the two run numbers.

The PR remains a candidate dependency. It has not been merged into Physlib's base branch, and this map does not represent upstream acceptance.

## 2. Exact declaration inventory

The fetched source at the commit above contains these declarations in namespace `Optics`:

| Declaration | Kind | Exact source role |
|---|---|---|
| `Optics.opticalCrossTerm` | noncomputable definition | `(a * star b).re`; the unscaled real cross-term |
| `Optics.normSq_add_eq_normSq_add_normSq_add_two_mul_crossTerm` | theorem | Main squared-magnitude interference identity |
| `Optics.opticalCrossTerm_comm` | theorem | Symmetry of the unscaled cross-term |
| `Optics.abs_opticalCrossTerm_le_norm_mul_norm` | theorem | Absolute cross-term bound |

The source-level definition is:

```lean
noncomputable def opticalCrossTerm (a b : ℂ) : ℝ :=
  (a * star b).re
```

The principal identity is:

```lean
theorem normSq_add_eq_normSq_add_normSq_add_two_mul_crossTerm
    (a b : ℂ) :
    Complex.normSq (a + b) =
      Complex.normSq a + Complex.normSq b +
        2 * opticalCrossTerm a b := by
  rw [Complex.normSq_add]
  rfl
```

The theorem is universally quantified over `a b : ℂ`. It does not impose the finite binary64 domain used by the later numerical test suite.

## 3. Frozen obligation-to-proof/evidence map

| Frozen contract obligation | Exact Physlib mapping | What the Lean result establishes | What remains outside Lean |
|---|---|---|---|
| REQ-INT-001 — interference decomposition | `Optics.normSq_add_eq_normSq_add_normSq_add_two_mul_crossTerm` | Kernel-checked equality between the combined squared magnitude and the sum of the two squared magnitudes plus twice the real cross-term, for arbitrary complex inputs. | Numerical implementation and physical-device behavior are outside this theorem. |
| FCL-INT-001 — inputs are complex field amplitudes | Main identity theorem parameters `(a b : ℂ)` | The algebraic theorem applies to all complex inputs. | Finite IEEE-754 binary64 checks and component bounds `≤ 10^6` belong to the Python input validator, not this theorem. |
| FCL-INT-002 — combined field is `a+b` | Main identity theorem uses `Complex.normSq (a + b)`; addition is Lean's complex addition | The summed field expression is explicit in the theorem statement. | A separately named field-combination API is not provided by this source file. |
| FCL-INT-003 — direct intensity is `|a+b|²` | `Complex.normSq (a + b)` in the main identity | Lean proves the squared-norm expression on the left-hand side. | Detector units, responsivity, calibration, and physical intensity interpretation are not established. |
| FCL-INT-004 — decomposed intensity | Main identity theorem; `Complex.normSq a + Complex.normSq b + 2 * opticalCrossTerm a b` | Kernel-checked equality of the two algebraic expressions for arbitrary complex `a,b`. | Independent Python calculation and numerical tolerance checks remain outstanding. |
| FCL-INT-005 — conjugation and cross-term ordering | `Optics.opticalCrossTerm`; supported by `Optics.opticalCrossTerm_comm` | Definition fixes the product order as `a * star b`; symmetry lemma proves the real cross-term is symmetric. | The EIS convention must still be carried explicitly into any later time-dependent/device-level model. |
| FCL-INT-006 — direct/decomposed numerical agreement | No Physlib declaration | Not a Lean obligation: Lean proves exact algebra, not floating-point execution behavior. | Python regression across the frozen domain, including cancellation/near-zero cases and declared tolerances. |
| FCL-INT-007 — provenance and result recording | PR #2 workflow records source provenance and uploads a Lean evidence artifact | Hosted CI provides provenance for this Lean build/audit run. | Python runtime, dependency versions, generator/seed/sample count, numerical outputs, and test artifact still need recording. |
| FCL-INT-008 — evidence classes remain distinct | No single theorem; source documentation explicitly separates algebraic identities from detector/measurement semantics | The Lean module is mathematical evidence only. | Conductor evidence records must keep formal, computational, simulation, and measured evidence separate. |

## 4. Supporting theorem scope

### 4.1 Cross-term symmetry

Exact declaration:

```lean
Optics.opticalCrossTerm_comm
```

It proves:

```lean
opticalCrossTerm a b = opticalCrossTerm b a
```

This supports the fact that the real interference contribution is symmetric under exchange of the two field arguments. It does not establish detector port conventions or a particular interferometer's phase reference.

### 4.2 Cross-term magnitude bound

Exact declaration:

```lean
Optics.abs_opticalCrossTerm_le_norm_mul_norm
```

It proves:

```lean
|opticalCrossTerm a b| ≤ ‖a‖ * ‖b‖
```

This is a mathematical bound on the unscaled cross-term. It is not a bound on detector noise, loss, thermal drift, calibration error, or a device's measured dynamic range.

## 5. Hosted CI evidence

Inspected workflow run:

[Lean 4 Optics CI — Run #11](https://github.com/EarthICTSPC/physlib/actions/runs/46899584758)

The run completed successfully. The inspected job was named **Build PhyslibAlpha and audit optics declarations**. Its completed successful steps included:

1. Record source provenance.
2. Install Lean and restore Mathlib cache.
3. Build PhyslibAlpha.
4. Reject `sorry` / `admit` in the optics source.
5. Build the audited optics module.
6. Run the axiom audit of checked interference theorems.
7. Upload Lean evidence.

The PR description states that the three named declarations were checked against the exact approved axiom set:

- `propext`
- `Classical.choice`
- `Quot.sound`

It also states that no `sorryAx` was reported and provides the evidence artifact SHA-256 recorded above. The workflow run's successful conclusion and job steps were independently inspected.

**Interpretation:** This is hosted Lean build and axiom-audit evidence for the named declarations at the specified source revision. It is not proof of the Python implementation, physical correctness, foundry conformance, or complete KKA architecture.

## 6. Gaps and follow-up gates

| Gate | Required action | Current disposition |
|---|---|---|
| Exact declaration mapping | Recheck every fully qualified declaration against the fetched source at the pinned commit and blob. | Verified: all four names and source expressions match |
| Physlib review | Human review of PR #2 and its source/workflow diff under Physlib policy. | Open; not merged |
| Numerical implementation | Independent direct and decomposed Python paths, domain validation, compensated binary64 products, and 13 deterministic edge/regression cases are implemented in `verification/eis_fcl_fpl_001/`. | Hosted Python reference Run #47349007656 passed 10,013 / 10,013 cases; all 10 unit tests passed. |
| Numerical reproducibility | SplitMix64, seed `0xE15FC1F1001`, 10,000 samples, CPython 3.14.4, standard-library-only dependencies, and source hashes are recorded in the JSON evidence artifact. | Recorded in Run #47349007656 artifact. |
| Refinement trace | Function and test identifiers are mapped to every FCL obligation in Section 9. | Mapped; human review pending. |
| Evidence manifest | Lean provenance remains in the Physlib map; Python per-case computational evidence is a separate uploaded JSON artifact. | Python artifact uploaded; human review pending. |

## 7. Governance

- Do not modify Physlib PR #2 or PR #3 as part of this mapping task.
- Do not merge either PR.
- Do not treat a successful CI run as upstream acceptance.
- Do not expand the frozen contract's scope while writing the map.
- Keep the Lean proof, numerical test, simulation, and physical measurement evidence classes separate.
- Any change to the frozen contract's normative requirements requires a versioned contract update.
- Human review remains required for EIS acceptance and for all Physlib contribution decisions.

**Current disposition:** `INSUFFICIENT_EVIDENCE` for the complete EIS demonstrator. Exact source declaration mapping is verified at the pinned source revision, and the hosted Lean workflow is successful. The independent computational reference has passed its recorded finite test suite. Human review and acceptance of the mapped source and evidence remain outstanding.


## 8. Independent Python reference evidence

The independent reference is implemented in:

- `verification/eis_fcl_fpl_001/interference_reference.py`
- `verification/eis_fcl_fpl_001/run_reference.py`
- `tests/eis_fcl_fpl_001/test_interference_reference.py`

The direct path evaluates the combined field and its squared magnitude. The decomposed path separately evaluates both squared magnitudes and the real conjugate cross-term. Both use Dekker two-product residuals and `math.fsum` to reduce cancellation-related rounding loss. The frozen absolute and relative tolerances were not changed.

The first ordinary-product run exposed two near-cancellation failures among 10,000 randomized samples. Both input pairs were retained as explicit regression vectors. The compensated revision then passed all 10,013 cases (13 deterministic edge/regression cases plus 10,000 SplitMix64 cases; 10 unit tests).

| Evidence field | Value |
|---|---|
| Workflow | [EIS-FCL-FPL-001 Python Reference — Run #47349007656](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/actions/runs/47349007656) |
| Workflow head commit | `5c01c9c2da1816d0d91e7eedbc63cb2b68227af2` |
| Workflow result | Completed; success |
| Test result | 10,013 passed; 0 failed |
| Runtime | CPython 3.14.4 |
| PRNG | SplitMix64; seed `0xE15FC1F1001`; 10,000 pairs |
| Dependencies | Python standard library only |
| Evidence class | Computational |
| Artifact | [Downloadable workflow artifact](https://github.com/EarthICTSPC/eis-open-vlpi-vlsi-conductor/actions/runs/47349007656/artifacts/15848187164) |
| Artifact SHA-256 digest | `d493e9f27319a51e74497b2c9a8d323a87f2fbcabf046cf36305eb9443df671e` |

The JSON artifact records all 10,013 input pairs, direct/decomposed outputs, absolute and relative errors, tolerance limits, per-case results, source SHA-256 values, runtime, PRNG parameters, and the evidence boundary.

**Evidence boundary:** This is computational evidence for the recorded finite test set. It is separate from the Lean proof evidence. No physical simulation, experimental measurement, detector/MZI qualification, or foundry qualification was performed. The overall EIS disposition remains `INSUFFICIENT_EVIDENCE` pending human review and acceptance of the mapped source and evidence.


## 9. Python function/test refinement trace

| Contract obligation | Implementation / test identifiers | Evidence produced |
|---|---|---|
| FCL-INT-001 — input domain | `_validate_field`; `test_rejects_non_finite_components`; `test_rejects_components_outside_domain`; `test_generator_values_stay_in_domain` | Finite-component and ±10^6 component-bound enforcement across edge and randomized inputs. |
| FCL-INT-002 — combined field | `direct_intensity` (combined real/imaginary components); `test_direct_and_decomposed_routes_are_separately_callable` | Direct path forms the complex sum componentwise. |
| FCL-INT-003 — direct intensity | `direct_intensity`; `compare`; `test_contract_edge_cases` | Direct squared-magnitude output and finiteness checks. |
| FCL-INT-004 — decomposition | `decomposed_intensity`; `test_contract_edge_cases`; `test_fixed_randomized_domain` | Separate squared magnitudes plus twice the real conjugate cross-term. |
| FCL-INT-005 — conjugation/order | `decomposed_intensity`; `test_cross_term_argument_exchange_symmetry`; `test_contract_edge_cases` | Explicit real cross-term formula and argument-exchange symmetry regression. |
| FCL-INT-006 — numerical agreement | `compare`; `test_contract_edge_cases`; `test_fixed_randomized_domain`; cancellation regression vectors | Absolute/relative tolerance checked per input pair; zero-reference relative error is null. |
| FCL-INT-007 — provenance | `case_record`; `build_evidence`; `sha256_file`; CI evidence artifact | Inputs, outputs, errors, tolerances, runtime, PRNG, source hashes, and workflow revision are recorded. |
| FCL-INT-008 — evidence-class separation | `build_evidence` → `evidence_class` and `evidence_boundary` fields | Report is labeled computational and explicitly disclaims proof, simulation, measurement, and qualification. |

The trace connects the frozen engineering constraints to executable implementation and tests. It does not convert Python tests into Lean proof obligations or establish physical behavior.
