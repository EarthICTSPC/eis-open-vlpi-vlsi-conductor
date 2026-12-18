# EIS Video / Tian-inspired KKA Lean specification

Standalone Lean 4.36.0 / Mathlib v4.36.0 project.

## Scope

The first formal layer defines abstract complex fields as real/imaginary pairs, ideal intensity and the declared real Hermitian cross-term, coherent addition, two-field and three-field interference identities, and a programmable unit phase transformation whose ideal intensity is invariant. It also defines finite aggregate cross-readout, separate data/control epochs, an architecture-neutral video contract, and an explicit application-refinement evidence boundary.

Detector and approximation boundaries are represented explicitly:
- `DetectorContract` records gain, offset, reference plane, calibration epoch and evidence identity. These are externally supported assumptions, not facts established by Lean.
- `DetectorObservation` records an ideal signal, noise, raw sample, declared noise bound and raw-signal model.
- `ScalarErrorCertificate` carries a nonnegative epsilon and a proof of the scalar absolute-error bound. The checker-facing theorem establishes only that the stored certificate satisfies its stated predicate; it does not validate the physical truth of the bound.

The module deliberately does not formalize VRT, REDS4, transformer attention, matrix multiplication, SoftMax, an exact Tian PTC topology, detector nonidealities or physical realization.

## Build

From this directory run `lake update` followed by `lake build`. The project pins Mathlib v4.36.0. A successful build must be recorded against the exact commit and toolchain. Do not infer compilation from source inspection.

The hosted workflow uses `lake-package-directory: research/video/lean` to select this nested Lake project.

## Next formal layers

1. Finite patch/neighborhood semantics and general multi-field expansion.
2. Programmable amplitude transformations with explicit gain/loss bounds.
3. Detector calibration/noise error propagation and reference-plane assumptions.
4. Interior equivalence and boundary-error certificates for tiled/local operators.
5. Error composition with explicit dependency/correlation assumptions.
6. Application-specific video refinement theorem after task, quality and service contract freeze.
7. Physical certificate boundary: abstract transfer function versus measured transfer envelope.
