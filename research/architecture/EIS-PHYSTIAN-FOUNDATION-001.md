# EIS-PHYSTIAN-FOUNDATION-001

**Status:** DESIGN AUDIT — NOT BUILD-QUALIFIED  
**Date:** 2026-12-21  
**Repository:** `EarthICTSPC/eis-open-vlpi-vlsi-conductor`  
**Foundation repository:** `EarthICTSPC/physlib`  
**Foundation snapshot audited:** `9b3ba298d858c3d65053fbd8ce5ed0a5e31e4f72`  
**Lean toolchain:** `leanprover/lean4:v4.36.0`

## 1. Decision

Adopt a three-layer architecture:

1. **Reusable mathematical physics:** EIS's pinned Physlib fork, with upstreamable general results kept independent of EIS device choices.
2. **EIS embodiment mathematics:** a standalone `PhysTian` project for complex optical amplitudes, interference, causal-response hypotheses, device transfer models, RFF/KKA investigations, and engineering budgets.
3. **EIS Conductor:** the authority and evidence layer for artifact custody, independent verification, deterministic verdicts, and HOTL progression.

The first implementation must not assume that a video workload maps to Tian's KKA architecture, that KKA is equivalent to SoftMax, or that the paper's reported precision is a theorem. The PhysTian project is an investigation and verification boundary, not an endorsement of those claims.

Do not make an upstream Physlib contribution or a Physlib master update a prerequisite for beginning the isolated EIS project. Pin the dependency and keep any later upstream contribution separate.

## 2. Audited repository and package facts

The audited Physlib repository snapshot is commit:

`9b3ba298d858c3d65053fbd8ce5ed0a5e31e4f72`

At that snapshot:

- `lean-toolchain` is `leanprover/lean4:v4.36.0`.
- The Lake package name in `lakefile.toml` is `Physlib`.
- The package requires Mathlib from `https://github.com/leanprover-community/mathlib4.git`, revision `v4.36.0`.
- Lake declares library targets `Physlib`, `PhyslibAlpha`, and `QuantumInfo`.
- The repository's top-level `PhyslibAlpha.lean` aggregates a broad collection of Alpha modules; a downstream project should import narrow modules rather than the aggregate unless a concrete need is demonstrated.
- The repository's README describes PhyslibAlpha as the lower-review-bar development area and Physlib as the curated core. Any upstream contribution should follow that separation and the upstream maintainers' review process.

The exact dependency revision for the first PhysTian prototype is therefore the audited commit above, not a moving branch name. Recheck and intentionally update it only through a reviewed dependency-pin change.

## 3. Relevant source inventory

The following source paths and Git blob identifiers were inspected at the audited snapshot. These identifiers are Git blob SHA-1 values; they are not SHA-256 evidence digests.

| Area | Source | Git blob SHA-1 | Finding |
|---|---|---|---|
| Optics | `Physlib/Optics/Basic.lean` | `03ae094a4bcdcd5603eff58279ef139a69b19878` | Explicitly a placeholder; not a general optical-response library. |
| Optics | `Physlib/Optics/Frequency.lean` | `ff949d0bc96ad1a8f0533e80514796a0b9527144` | Defines dimensioned nonnegative frequency. |
| Optics | `Physlib/Optics/Wavelength.lean` | `9988ae969c111037a1625dd48ce17357648ed9ce` | Defines dimensioned wavelength, frequency conversion, and unit-scaling results. |
| Fourier | `PhyslibAlpha/Mathematics/Fourier/Integral.lean` | `2402f44a73f34b4b81b3fdfb25608973263c4f74` | Fourier integral identities, inverse-integral derivative results, and decay hypotheses. |
| Fourier | `PhyslibAlpha/Mathematics/Fourier/Inversion.lean` | `63b12f6130a471079f9471c97ee6180f24cff67f` | Fourier inversion for Schwartz functions on the real line. |
| Fourier | `PhyslibAlpha/Mathematics/Fourier/SchwartzDecay.lean` | `9a6b056fdc363af623cba0bf69508e1377d44606` | Integrability bound for Fourier transforms of Schwartz functions. |
| Fourier | `PhyslibAlpha/Mathematics/Fourier/LinearChange.lean` | `645992420a18238a320a24e6579066d6d0b7e21c` | Fourier transform behavior under linear changes of variables. |
| Electromagnetism | `PhyslibAlpha/Electromagnetism/BoxChargeConservation.lean` | `cbb712dfc4d52f9c8eb16e5cadce0a5dd2352610` | Uses Maxwell equations and divergence/integral results for charge conservation. |
| Condensed matter | `PhyslibAlpha/CondensedMatter/Bloch/Algebraic.lean` | `a82d804e23333890d8689303b712ca6b6832df13` | Existing Bloch/representation foundations; not itself a material-specific optical-response model. |

At this snapshot, `PhyslibAlpha/Optics` does not exist. The presence of Fourier, Maxwell, and condensed-matter modules must not be represented as proof that Kramers–Kronig relations, a silicon carrier-depletion response, or a Tian device model have already been formalized.

### 3.1 Existing branch-only EIS interference work

A separate, open and unmerged Physlib PR #2 was inspected after the master-snapshot audit:

- PR: https://github.com/EarthICTSPC/physlib/pull/2
- Head commit: `7e4745113db191c688200864dfb8a13695aca89a`
- Source: `PhyslibAlpha/Optics/Interference.lean`
- Source Git blob SHA-1: `4d322a2e1f6c25e10e9796db9712c83986d170dd`
- Workflow: `.github/workflows/lean4-optics-ci.yml`
- Workflow Git blob SHA-1: `9355a9ef0471a114f6e6ef57dfe0a3ee96dc80ef`

The branch defines `Optics.opticalCrossTerm a b := (a * star b).re` and proves three bounded declarations:

1. `normSq_add_eq_normSq_add_normSq_add_two_mul_crossTerm`
2. `opticalCrossTerm_comm`
3. `abs_opticalCrossTerm_le_norm_mul_norm`

PR #2 records hosted CI run #10 as SUCCESS for that exact head commit, Lean 4.36.0 and Mathlib v4.36.0. Its reported exact axiom dependency contract is `propext`, `Classical.choice`, and `Quot.sound` for each of the three declarations; the workflow also rejects `sorryAx`. Evidence: https://github.com/EarthICTSPC/physlib/actions/runs/46899572487

This is useful P1 candidate work and should be reused rather than duplicated. It is still branch-only and PR #2 remains open/unmerged. The result is limited to the three named algebraic declarations and the CI checks at the pinned commit; it does not establish a detector model, material response, Kramers–Kronig relation, KKA computation, or physical performance. The exact source and workflow must be reviewed before this work is incorporated into the dependency baseline.

This inventory is intentionally narrow. It records candidate reuse points, not a complete dependency/API audit of every imported Mathlib declaration.

## 4. Architecture and ownership boundary

### 4.1 Reusable Physlib layer

Candidate general-purpose contributions, subject to upstream review:

- Dimensioned frequency and wavelength.
- General complex-valued wave and field mathematics.
- Fourier-transform conventions and reusable transform results.
- General causal linear-response mathematics, once its assumptions and theorem statement are made precise.
- General interference identities that do not encode a particular PIC topology.

Do not add Tian-specific device matrices, foundry parameters, PDK identifiers, loss budgets, or EIS acceptance policies to the general Physlib layer.

### 4.2 EIS PhysTian layer

PhysTian owns EIS-specific formalization and contracts:

- Complex amplitude and phase conventions.
- Optical field combination and detector observables.
- Ideal and non-ideal transfer-matrix models for explicitly named device abstractions.
- MZI and coupler composition under declared assumptions.
- Candidate KKA and random Fourier feature (RFF) mathematical derivations, including error bounds only when fully stated and proved.
- Workload-to-embodiment interfaces without assuming a specific workload-to-Tian mapping.
- Optical loss, precision, calibration, and energy-budget composition as declared-input contracts.
- Evidence classifications and source provenance for engineering parameters.

The first project should be small and import only the Physlib modules actually needed. The initial import list must be established by a compiling prototype; this audit does not certify that a proposed import graph builds.

### 4.3 Conductor layer

Conductor remains separate from physics definitions. It governs:

- Immutable source and artifact identity.
- Task, attempt, and dependency pinning.
- Independent Lean/build and other tool verification.
- Evidence classification and ledger custody.
- Deterministic machine verdicts.
- Separate HOTL authorization for consequential progression.

A theorem can establish a mathematical consequence of its assumptions. It cannot certify that an assumed material parameter, optical loss, device geometry, or measured performance value is physically correct.

## 5. Kramers–Kronig formalization boundary

Do not begin by asserting a material-specific Kramers–Kronig theorem. First freeze the mathematical contract.

The candidate theorem must explicitly state:

1. The time-domain response function and the meaning of causality (including the support convention).
2. The Fourier-transform sign and normalization convention.
3. The complex-frequency domain and the half-plane in which analyticity is asserted.
4. The regularity, decay, integrability, or distributional hypotheses required by the chosen theorem.
5. The asymptotic/subtraction conditions, including whether an unsubtracted or subtracted relation is intended.
6. The treatment of poles, singularities, boundary values, and principal-value integrals.
7. The exact real/imaginary-part relation and its sign under the selected convention.

The project should separate:
- a general causal-response theorem;
- a theorem deriving the dispersion relation under its explicit analytic hypotheses; and
- a material/device model supplying a response function and separately evidenced parameters.

Do not encode a silicon carrier-depletion model as if it followed from causality alone. Do not assume an existing Fourier inversion theorem automatically supplies the Hilbert-transform or boundary-value results required by Kramers–Kronig. A source/API audit of the exact needed Mathlib results is still required.

## 6. Interference convention

Preserve the EIS detector convention:

`Y = 2R\,\operatorname{Re}(A B^*)`

where the definitions of `A`, `B`, and `R`, and the detector normalization, must be made explicit in the Lean contract.

The first PhysTian mathematical fixture should reuse the PR #2 interference identities after review, and extend them only where the detector convention requires it. It should distinguish:
- coherent field addition;
- the squared-magnitude expansion;
- the cross term and its conjugation convention;
- the balanced-detector difference observable; and
- any assumptions about responsivity, gain, offsets, and ideal balance.

Do not silently replace the real cross term with an imaginary one, or change the conjugation order without deriving the equivalence under the chosen definitions.

The first theorem should be an algebraic identity over complex amplitudes, not a claim about a fabricated detector or a measured responsivity.

## 7. RFF/KKA claim discipline

Maintain three independent claim tracks:

1. **RFF approximation theorem:** a mathematically stated approximation problem, distribution, assumptions, error metric, probability statement, and bound.
2. **KKA computational derivation:** a derivation of the candidate computation from the declared optical model and detector observable.
3. **Empirical precision evidence:** a paper- or EIS-specific experimental result with its exact workload, sample count, measurement/estimation method, and boundary.

The Tian paper's reported approximately 8.3-bit precision characterization is not, by itself, a Lean-proved RFF approximation bound, a general SoftMax-equivalence theorem, or a scale-up guarantee. Do not name a PhysTian theorem `kka_rff_bound` until the exact statement and proof obligations are defined. Do not use “approximates SoftMax” as a theorem statement unless the compared functions, domain, norm, and error bound are explicit.

## 8. Proposed project layout

This is a target layout, not a claim that these files already exist or compile:

```text
PhysTian/
├── lakefile.toml
├── lean-toolchain
├── PhysTian.lean
├── PhysTian/
│   ├── Foundations/
│   │   └── PhyslibImports.lean
│   ├── Response/
│   │   ├── CausalResponse.lean
│   │   └── KramersKronig.lean
│   ├── Fields/
│   │   ├── ComplexAmplitude.lean
│   │   └── Interference.lean
│   ├── Devices/
│   │   ├── TransferMatrix.lean
│   │   ├── MZI.lean
│   │   ├── DirectionalCoupler.lean
│   │   └── BalancedDetector.lean
│   ├── Algorithms/
│   │   ├── RFF.lean
│   │   ├── KKA.lean
│   │   └── ApproximationBounds.lean
│   ├── Budgets/
│   │   ├── OpticalLoss.lean
│   │   └── ErrorComposition.lean
│   └── Contracts/
│       ├── Workload.lean
│       ├── Embodiment.lean
│       └── Evidence.lean
└── Tests/
    ├── Positive/
    └── Negative/
```

Do not create empty modules merely to match the proposed tree. Add a module only when it has a concrete, reviewed contract and useful content.

## 9. Initial dependency proposal

Candidate Lake dependency declaration:

```toml
name = "PhysTian"

[[require]]
name = "Physlib"
git = "https://github.com/EarthICTSPC/physlib.git"
rev = "9b3ba298d858c3d65053fbd8ce5ed0a5e31e4f72"

[[lean_lib]]
name = "PhysTian"
```

This proposal is consistent with the audited package name and revision fields, but has not been built as a downstream project. Before accepting it, verify the generated `lake-manifest.json`, transitive Mathlib revision, and exact imported module availability. Preserve the repository's Lean 4.36.0 toolchain. Do not use a floating branch or tag for the dependency pin.

## 10. Acceptance sequence

| Gate | Deliverable | Acceptance evidence | Explicitly not established |
|---|---|---|---|
| P0 | Dependency/provenance freeze | Exact Physlib commit, Lean toolchain, Lake manifest, import inventory, source hashes | Build success or theorem validity |
| P1 | Complex amplitude and interference | Compiling Lean module; positive and negative fixtures; axiom report; convention tests | Device performance or detector calibration |
| P2 | Causal-response contract | Reviewed definitions and explicit assumptions; theorem statement; counterexample/negative fixtures for omitted hypotheses | Material-specific model validity |
| P3 | Kramers–Kronig theorem | Kernel-checked proof under stated assumptions and pinned transform convention | Empirical silicon response |
| P4 | Device transfer models | Compositional algebraic proofs under ideal/non-ideal model assumptions | PDK layout equivalence or physical performance |
| P5 | RFF/KKA investigation | Separate derivation and approximation theorem with quantified error; empirical comparison kept separate | SoftMax equivalence unless proved |
| P6 | Engineering evidence contracts | Typed parameters, units, boundaries, evidence classes, source custody, budget composition | Truth of unmeasured physical inputs |

For P1 and later, the build must include positive and negative fixtures, deterministic CI, theorem axiom reporting, and explicit rejection of `sorryAx`. Source text scans are supplementary lint, not proof of theorem correctness.

## 11. Required P0 follow-up before implementation

1. Confirm the exact Physlib commit remains the intended EIS fork baseline and record the full source revision in the new PhysTian manifest.
2. Review and reconcile the existing branch-only interference work from Physlib PR #2; do not assume that work is part of the audited `master` snapshot or treat the open PR as merged.
3. Resolve exact reusable imports and APIs for complex numbers, Fourier transforms, integrals, distributions, and any Hilbert-transform or analytic-function results.
4. Record which required results are in Physlib, PhyslibAlpha, or Mathlib, and whether any are experimental or branch-only.
5. Create the smallest downstream Lake project and compile a dependency-only import smoke test.
6. Only then add the first complex-amplitude/interference definitions and fixtures.

## 12. Scope and non-authorization

This document is a source-based design audit and proposed engineering sequence only.

It does not authorize or claim:
- PhysTian implementation or CI qualification;
- changes to the Physlib fork or an upstream Physlib contribution;
- paid compute, simulation, external data acquisition, or foundry engagement;
- PDK execution, layout generation, DRC/LVS, fabrication, tape-out, or measurement;
- a mapping from video workloads or VRT to Tian KKA;
- SoftMax equivalence, a general 8.3-bit guarantee, or measured EIS performance.

**Current result:** P0 source inventory is partially completed, and P1 has a relevant branch-only candidate with a recorded CI pass (Physlib PR #2, not merged). P0 is not accepted until the outstanding dependency/import audit and downstream dependency-only build are complete; P1 is not accepted for PhysTian until the branch-only source is reconciled and imported by a downstream project.
