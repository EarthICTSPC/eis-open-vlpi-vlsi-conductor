# Tian 201 — PTC: Photonic Tensor Computing

**Level:** intermediate  
**Central question:** How can coherent optical interference implement useful tensor-like operations, and what does balanced detection actually compute?

## Learning objectives

1. Derive the balanced-detector cross term from complex optical fields.
2. Explain how query and key encodings can be compared through interference.
3. Separate an optical primitive from the full algorithm and its electronic control path.
4. Identify normalization, loss, noise, precision, and calibration obligations.
5. Distinguish paper-reported results from EIS mathematical reconstruction and new hypotheses.

## Primary research reference

Tian et al., *PhotoniX* **6**, 45 (2025), DOI: [10.1186/s43074-025-00182-7](https://doi.org/10.1186/s43074-025-00182-7).

Use the publication as the source for paper-reported device details and results. Cite the relevant page, figure, equation, or supplementary section for each extracted claim. This chapter's explanations and exercises are educational material; EIS reconstructions and formal results must be labeled separately.

## 1. The computational role of interference

For complex fields (A) and (B), an ideal two-output balanced-interference arrangement can be normalized so that the detector difference is proportional to

\[
Y = |A+B|^2 - |A-B|^2 = 4\,\mathrm{Re}(A B^*).
\]

A different coupler and detector convention can introduce a factor of two, a sign change, or a different phase rotation. EIS uses the explicit convention (Y=2R\,\mathrm{Re}(AB^*)) in the relevant reconstruction. The convention must be derived from the chosen scattering matrix and detector wiring, not selected after the fact.

This is the important computational idea: the optical system's physical superposition creates a cross term that depends jointly on the two encoded fields.

## 2. Query–key coupling

If a query vector and key vector are encoded into optical amplitudes, a collection of interference operations can produce quantities related to their inner products or similarity scores. This can be useful for attention-like or associative operations.

But an inner-product primitive is not, by itself, a complete attention implementation. A complete system must account for:
- encoding and normalization;
- optical fan-out and distribution;
- phase stability;
- accumulation and detection;
- score precision and dynamic range;
- selection, ranking, and routing;
- state storage and reconfiguration;
- electronic control and data movement.

## 3. From a primitive to a PTC architecture

The learning progression is:

1. Prove the ideal two-field identity.
2. Define a component-level scattering model.
3. Compose components into a network with explicit ports.
4. Define input encoding and output decoding.
5. State the tensor operation and its normalization.
6. Add non-idealities and uncertainty.
7. Compare the predicted operation with independent numerical tests.
8. Only then compare with physical measurements.

The network's semantics must be explicit. A diagram alone does not specify port order, phase convention, loss, or boundary conditions.

## 4. Reading the Tian reference

The Tian photonic-computing publication is a research reference for interference-based photonic tensor computing. When documenting it, cite the original article and extract each parameter or result into a source table with a page, figure, equation, or supplement locator.

EIS must keep these categories separate:
- what the paper explicitly reports;
- what EIS has transcribed or reconstructed;
- what has been proved in Lean;
- what has been simulated independently;
- what has been measured on an EIS artifact.

An EIS Lean theorem that reconstructs a balanced-interference identity is a formal result about the stated model. It is not an independent reproduction of the Tian device.

## 5. Precision and non-idealities

A useful PTC evaluation must address shot noise, relative-intensity noise, thermal noise, detector noise, quantization, drift, optical loss, phase error, and component variation. An ENOB figure is meaningful only with a specified measurement or model boundary, bandwidth, input distribution, calibration, and provenance.

Avoid reporting a single precision value without its conditions and evidence label.

## Study exercise

Starting from the selected 2×2 coupler scattering matrix:
- derive both output fields;
- calculate both output powers;
- subtract the powers;
- simplify the cross term;
- check total-power conservation;
- vary the relative phase and inspect the result.

Then change one ideal assumption at a time—loss, amplitude imbalance, phase error—and state the effect on the computed quantity.

## Evidence boundary

A mathematical identity, a formal proof, a simulation, and a measured PTC operation are different evidence classes. No performance, energy, precision, or scalability claim should move between those classes without an explicit validation step.
