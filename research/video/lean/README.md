# EIS Video / Tian-inspired KKA Lean specification

Standalone Lean 4.36.0 / Mathlib v4.36.0 project.

## Scope

The first formal layer defines abstract complex fields as real/imaginary pairs, ideal intensity and the declared real Hermitian cross-term, balanced pairwise interference, a proved two-field intensity identity, finite aggregate cross-readout, separation of data and programmed-control epochs, and an architecture-neutral video contract with an explicit application-refinement evidence boundary.

It deliberately does not formalize VRT, REDS4, transformer attention, matrix multiplication, SoftMax, an exact Tian PTC topology, detector nonidealities or physical realization.

## Build

From this directory run lake update followed by lake build. The project pins Mathlib v4.36.0. A successful build must be recorded against the exact commit and toolchain. This PR does not claim a Lean build or CI pass.

## Next formal layers

1. Field encoding and phase/control transformation semantics.
2. General multi-field expansion and observability conventions.
3. Explicit detector/reference-plane and calibration assumptions.
4. Approximation/error contracts for tiled/local candidate families.
5. Application-specific video refinement theorem after workload and quality contract freeze.
6. Physical certificate boundary: abstract transfer function versus measured transfer envelope.
