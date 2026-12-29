# EIS-KKA-OPERATOR-BOUNDARY-001

**Earth ICT, SPC (EIS)**  
**Version:** 0.1.0  
**Status:** DRAFT — semantic boundary contract  
**Scope:** Tian-style KKA physical primitive and attention-level operator

## 1. Purpose

Prevent an ideal optical-device equation from being treated as proof of a complete attention algorithm. EIS separates two compositional levels:

- `KKA_PHYSICAL_PRIMITIVE`: a typed physical operation over optical fields and a detection boundary.
- `KKA_ATTENTION_OPERATOR`: an algorithmic composition that uses one or more physical primitives to form Q/K/V and attention outputs.

The distinction is semantic and evidential. It does not assert that either contract has been fully reconstructed, formally verified, or mapped to a foundry PDK.

## 2. Contract A — KKA_PHYSICAL_PRIMITIVE

### 2.1 Abstract inputs

At minimum, represent two coherent optical fields as complex-valued quantities:
`a, b : Complex`.

The source convention for phasors, time dependence, normalization, optical power units, polarization, wavelength and reference phase must be explicit in each implementation. Do not assume those conventions from the symbol names.

### 2.2 Ideal interference relation

For ideal coherent fields at the relevant combining/detection ports:

```text
I_plus(a,b) = |a|^2 + |b|^2 + 2 Re(a * conj(b))
I_minus(a,b) = |a|^2 + |b|^2 - 2 Re(a * conj(b))
I_plus - I_minus = 4 Re(a * conj(b))
```

The factor of four above follows from defining the two ideal outputs as the plus/minus combinations with equal normalization. An implementation may use a different splitter, detector or normalization convention; it must derive and state its own scale factor rather than silently reusing this one.

The useful interference term is proportional to `Re(a * conj(b))`. A balanced detector can reject the common intensity contribution in an ideal matched model. It does not make detector mismatch, offsets, noise, responsivity differences, finite common-mode rejection or optical path imbalance disappear.

### 2.3 Amplitude–phase coupling

The primitive may receive one or both fields from a modulator whose amplitude and phase are coupled. Record the transfer relation as a source- and device-specific function, for example:

```text
E(u, omega) = A(u, omega) * exp(i * phi(u, omega))
```

The coupling claim must identify:
- the physical device and modulation mechanism;
- the causal/dispersion assumptions under which Kramers–Kronig reasoning applies;
- measured or source-reported amplitude and phase transfer data;
- wavelength/frequency range, bias and operating range;
- calibration and uncertainty;
- whether the relation is a device model, a measured fit, or a general physical theorem.

Kramers–Kronig relations do not by themselves supply a particular fabricated device's voltage-to-field transfer function.

### 2.4 Required output

The primitive returns a detector-domain value with:
- a typed unit and normalization;
- the ideal cross-term expression;
- a nonideal detector model or an explicit IDEAL_ONLY limitation;
- uncertainty/noise/error terms where known;
- provenance for every physical parameter.

### 2.5 Primitive non-goals

This contract alone does not prove:
- a Q/K similarity matrix;
- an attention score normalization;
- a SoftMax equivalence;
- a value aggregation;
- a multi-head reduction;
- a transformer block's output;
- an energy or performance advantage.

## 3. Contract B — KKA_ATTENTION_OPERATOR

### 3.1 Algorithmic inputs and composition

The attention operator accepts versioned Q/K/V representations, their axes and dimensions, the operand-to-field encoding, and the chosen primitive implementation. It must define the complete composition, including:

1. construction/encoding of Q, K and V;
2. any projection or weight application;
3. head partitioning and axis conventions;
4. pairwise interference/score formation;
5. reductions and aggregation order;
6. value combination;
7. head concatenation or output projection;
8. output shape, units, normalization and interpretation.

Every intermediate tensor must have explicit shape, dtype/domain (real or complex), units and axis labels. A detector output is real-valued unless an explicit re-encoding step is specified; it cannot silently be treated as a complex optical field in a later primitive.

### 3.2 Approximation contract

If the operator is justified using random Fourier features (RFF), the contract must state:
- the exact kernel/function being approximated;
- the probability distribution and sampling assumptions;
- feature count and random seed or sample provenance;
- whether the claim is unbiasedness of an estimator, convergence in expectation, a high-probability bound, or an empirical observation;
- the error metric and tolerance;
- the domain and input distribution;
- any normalization and denominator behavior;
- the relation between the approximated kernel and the complete attention output.

Do not replace these obligations with a deterministic identity `KKA = SoftMax`. Do not infer exact standard row-normalized SoftMax equivalence from a source claim that KKA can approximate or replace the conventional SoftMax stage for a stated model/task.

### 3.3 Required output

The operator returns a fully typed attention result and a traceable composition graph. It must expose any approximation status and all unproven or source-unknown assumptions.

## 4. Composition rule

`KKA_ATTENTION_OPERATOR` may depend on `KKA_PHYSICAL_PRIMITIVE`, but proof of the primitive's ideal interference identity is not proof of the attention operator.

Evidence must be layered:

| Layer | Minimum evidence |
|---|---|
| Physical identity | Algebraic derivation under stated field/splitter conventions |
| Device coupling | Source trace and measured/modelled transfer relationship |
| Detector | Differential model and nonideal characterization |
| Primitive implementation | Reproduced field-to-detector test vectors |
| Attention composition | Source-faithful Q/K/V graph, axes, reductions and output |
| Approximation | RFF assumptions, statistical error contract and independent numerical tests |
| System | End-to-end workload, quality, latency, power and conversion-boundary evidence |

A PASS at one layer does not promote a later layer.

## 5. Authority and repository boundary

- CONDUCTOR assigns work, pins sources/contracts, preserves artifacts, verifies provenance and controls evidence state.
- LOWERER / CONCRETIZER consumes independently examined abstract contracts and maps them to technology-specific structures and constraints.
- The specialist is a producer, not its own examiner or acceptance authority.
- Human governance retains advancement and release authority.

This document is technology-independent. It does not select a PDK, foundry, topology, layout or fabrication process.

## 6. Initial status

Both contracts are **DRAFT / NOT FORMALLY VERIFIED**. The physical interference identity is an algebraic starting point; device transfer, detector nonidealities, complete PTC operator semantics and KKA attention semantics remain separate evidence obligations.
