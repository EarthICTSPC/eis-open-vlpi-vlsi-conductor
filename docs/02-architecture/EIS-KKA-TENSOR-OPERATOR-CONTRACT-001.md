# EIS-KKA-TENSOR-OPERATOR-CONTRACT-001

**Status:** Draft candidate lifting; source implementation correspondence OPEN  
**Parent:** PR #186 (eis-kka-attention-contract-001)  
**Source:** Tian et al., PhotoniX 6, 45 (2025), DOI 10.1186/s43074-025-00182-7  
**Scope:** define and test one explicit tensor interpretation of the scalar interference operation; expose unresolved second-stage shape and encoding obligations.

## 1. Scalar meaning of □

The paper's Eq. 1 defines

\[a\square b=|a|^2+|b|^2+2\operatorname{Re}(ab^*).\]

The existing EIS scalar module fixes the Cartesian convention:
- full coherent intensity: I(a,b)=|a+b|²;
- balanced-detected signed component: X(a,b)=2 Re(a conjugate(b));
- identity: I(a,b)=|a|²+|b|²+X(a,b).

Thus □ is not itself merely multiplication and not merely Re(ab*). The scalar detector output retained in the ideal balanced-detection model is the signed cross term, including its factor of two. Actual detector offsets, responsivity, imbalance, noise and calibration remain physical parameters, not proved by this identity.

## 2. Candidate tensor lifting

The article says its differentiable PyTorch interference operator accepts scalars, vectors, matrices and higher-order tensors, and that optical interference outputs are summed. A natural **candidate** matrix-contraction interpretation is therefore:

\[(A\boxtimes B)_{ij}=\sum_{r=0}^{k-1}X(A_{ir},B_{rj}),\quad A\in\mathbb C^{m\times k},\ B\in\mathbb C^{k\times n}.\]

This is a signed real output tensor of shape m×n. It is not assumed to be the complete implementation of every occurrence of □ in Eq. 2. It is one explicit contraction semantics that can be checked against the authors' PyTorch operator and SI-2.

The Lean module EISKKA/TensorContract.lean defines full scalar intensity and balanced-detected scalar output as distinct names, the candidate shared-index contraction, a transpose/exchange symmetry theorem, and a typed first-head score candidate for Q/K matrices with sequence-by-feature shape 10×5.

## 3. Critical head-shape audit

The paper describes each Q, K and V head as 10×5. Under the candidate contraction above:

| Expression | Operand shapes | Candidate result |
|---|---:|---:|
| Qₕᵀ □ Kₕ | 5×10 and 10×5 | 5×5 |
| (Qₕᵀ □ Kₕ) □ Vₕ | 5×5 and 10×5 | **dimension mismatch** |
| (Qₕᵀ □ Kₕ) □ Vₕᵀ | 5×5 and 5×10 | 5×10 |

The final row is a possible shape-compatible convention, not a conclusion. It would require an explicit output orientation/transposition rule to recover the stated head layout. The source does not justify silently transposing V or changing the contraction axes.

This mismatch is an acceptance blocker, not a reason to choose the convenient convention.

## 4. Separate questions that must not be conflated

1. **Tensor semantics:** Is □ applied pairwise with broadcasting, by shared-index contraction and summation, or by another tensor rule in the authors' code?
2. **Intermediate representation:** Does a stage produce a real balanced-detector signal, a complex optical field, or a calibrated re-encoded field for the next interference stage?
3. **Axes:** What are the exact axis meanings and layouts for Q, K, V, Qᵀ□K and the second □?
4. **Head merge:** What transpose/reshape/concatenation rule maps two head outputs back to the reported combined output?
5. **Physical mapping:** Which MZI cells, input streams, detector ports and time-integrated measurements implement each tensor element and reduction?

A mathematical real-valued detector output cannot be fed into a later complex-field interference operation without specifying an encoding/transfer boundary. That boundary must be documented and verified; it cannot be hidden in a tensor convenience function.

## 5. Acceptance tests required before promotion

- Obtain the authors' SI-2 and the exact PyTorch interference-operator source, including broadcasting and reduction axes.
- Freeze a small synthetic tensor fixture with unequal dimensions (e.g. m=2, k=3, n=4) so transposition/broadcasting mistakes cannot hide behind square matrices.
- Compare an independent Python reference with the source operator on real, imaginary, phase-shifted, constructive, destructive and zero-valued inputs.
- Include tests distinguishing full intensity from balanced-detected cross term and verifying the factor-of-two sign convention.
- Reconcile the exact 10×5 head shapes through both □ stages and head merge.
- Record whether each intermediate is electrical real, optical complex, or digitally re-encoded, and specify the transformation.

## 6. CI isolation and inherited blocker

The existing full-library workflows currently fail in the parent PR #84 module EISKKA/PhysLeanBridge.lean (noncomputable cexp definition and unsolved matrix lemmas). Those failures are upstream of this tensor module and must not be attributed to it.

This PR adds an isolated Lean check that builds only EISKKA.Scalar and directly typechecks EISKKA/TensorContract.lean. The full repository build remains separately required before this module can be integrated into the normative EISKKA library.

## 7. Gate status

| Gate | Status |
|---|---|
| Scalar identity and factor-of-two convention | Existing formal contract |
| Candidate shared-index tensor lift | Implemented; CI pending |
| Candidate transpose symmetry | Implemented; CI pending |
| Exact PyTorch/SI-2 correspondence | OPEN |
| Second-stage head dimensions | BLOCKED by unresolved shape convention |
| Intermediate optical/electrical encoding | OPEN |
| Two-head merge and full Eq. 2 equivalence | NOT STARTED |
| Physical PTC refinement | NOT STARTED |

No GDS/OASIS, PDK mapping, netlist, layout, DRC/LVS, optical simulation, energy claim or fabrication artifact is part of this gate.