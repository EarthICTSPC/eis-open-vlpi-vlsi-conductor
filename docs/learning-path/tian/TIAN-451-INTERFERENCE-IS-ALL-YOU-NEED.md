# Tian 451 — Interference Is All You Need?

**Level:** advanced bridge topic  
**Central question:** How far can interference serve as a computational primitive, and where do control, memory, nonlinearity, and selection remain necessary?

The question mark matters. “Interference is all you need” is a provocative research thesis, not a theorem or a claim that every operation in a modern inference system can be performed by passive linear optics.

## 1. What interference gives us

Coherent superposition creates cross terms. With a suitable encoding and readout, these terms can express useful bilinear relationships, including inner-product-like quantities. Optical propagation and carefully composed interferometers can implement structured linear transformations.

This can move some computation into the physical behavior of the optical substrate rather than performing every multiply and accumulation electronically.

## 2. What interference does not automatically give us

Interference alone does not automatically provide:
- arbitrary nonlinear activation;
- stable memory or persistent state;
- exact digital comparison;
- top-k selection and control flow;
- data-dependent reconfiguration at zero cost;
- lossless fan-out;
- unlimited precision;
- free optical sources, detectors, packaging, or electronic control.

These functions may be implemented through hybrid photonic/electronic systems, nonlinear optical elements, time multiplexing, or other architectures. Each choice has physical and energy consequences.

## 3. The amplitude–phase question

A useful device is not necessarily the smallest device. The design objective should be the useful transfer characteristic under system constraints: amplitude response, phase response, loss, bandwidth, tuning power, stability, footprint, and manufacturability.

EIS's research hypothesis is that an intentionally engineered SOI component may offer a more useful amplitude–phase relationship for a target operation than a minimum-area MZI. This needs a controlled design-space exploration and evidence from simulation and, ultimately, measurement.

## 4. A disciplined way to test the thesis

For each candidate operation:
1. State the mathematical function required by the workload.
2. Identify the optical field transformation that could implement it.
3. Identify the readout and state boundary.
4. Account for normalization, loss, noise, and dynamic range.
5. Identify any required nonlinearity, memory, selection, or feedback.
6. Compare optical, electronic, and hybrid implementations at the same system boundary.
7. Measure useful accepted work per joule.

The right comparison is not “optics versus electronics” in the abstract. It is a complete implementation of the same workload with the same quality, throughput, latency, and accounting boundaries.

## 5. Discussion prompts

- Which operations are naturally bilinear and therefore good candidates for interference?
- Where does a system need a nonlinearity or discrete decision?
- Can selection be performed without converting the entire similarity state into electronic data?
- What is the cost of maintaining phase coherence across a large system?
- Which amplitude–phase transfer function best serves the end-to-end workload?

## Evidence boundary

This chapter is a conceptual and experimental agenda. It does not assert that interference replaces all nonlinear, memory, or control functions in AI inference.
