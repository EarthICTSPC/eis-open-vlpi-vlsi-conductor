# EIS-TIAN-ROPE-OPTICAL-001
## Research assignment: RoPE representation and optical implementation

**Status:** DRAFT / NOT DISPATCHED. Formal and architecture research only.

### Question
Can Rotary Position Embedding (RoPE) be represented and implemented using Tian-style MZI phase control or KKA operand preparation while preserving mathematical and model-level semantics?

### Terminology and evidence boundary
RoPE means Rotary Position Embedding. It applies position-dependent rotations to paired components of query and key vectors. The ideal pair transform is a 2D rotation; in complex notation it can be written z' = z exp(iθ). RoPE is a transformer positional-encoding method, not a photonic architecture.

The Tian 2025 paper mentions MZI-based RoPE as a possible extension. That is not evidence RoPE was implemented or experimentally demonstrated on the PTC.

### Work packages
1. Transcribe exact RoPE equations, position/frequency convention, pair ordering and scaling from an identified primary source.
2. Define real 2×2 rotation and complex-field representations, including sign and phase conventions.
3. Prove equivalence between representations for all valid inputs and positions.
4. Determine whether the rotation maps to MZI phase operation; distinguish phase rotation from arbitrary amplitude/phase operand preparation.
5. Trace the transform through Q/K construction and KKA attention; verify relative-position behaviour.
6. Model phase quantization, phase error, insertion loss, calibration and accumulated error. Keep parameters symbolic until supported PDK data exists.
7. Separate what Tian proposes from what EIS derives or demonstrates.

### Required outputs
- Source-transcription record with exact equations and citations.
- Lean definitions and proofs for rotation and representation equivalence.
- Optical mapping proposal with port/phase conventions and proof obligations.
- Error model and parameter provenance.
- Positive and adversarial test vectors.

### Acceptance criteria
- No invented Tian RoPE equation or undocumented phase convention.
- Proofs cover sign, ordering, inverse/conjugate conventions and dimensions.
- Relative-position behaviour is tested, not inferred from local rotation equivalence.
- Physical feasibility remains UNKNOWN until PDK/device evidence supports it.
- Proposal, simulation, formal proof and measurement remain distinct.
