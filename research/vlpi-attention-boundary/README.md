# EIS-VLPI-ATTENTION-BOUNDARY-MATRIX-001 v0.2.0

Evidence-aware boundary matrix for conventional electronic attention versus the Tian PTC KKA prototype.

## Source-pinned first fixture

`tian-ptc-source-pinned.json` records the Tian et al. PhotoniX 2025 prototype topology. The paper describes ten separately modulated A_i signals plus one modulated B signal broadcast to ten interference ports, and balanced detection of the outputs. The resulting 11 input-stream and 10 output-channel counts are DERIVED from that topology; they are not electrical power measurements or an EIS workload mapping.

Primary source: Tian et al., *Photonic transformer chip: interference is all you need*, PhotoniX 6, 45 (2025), DOI 10.1186/s43074-025-00182-7. See Fig. 1d, “Principle and hardware architecture,” and “Experimental measurements.” Full source register: `tian-ptc-source-register.json`.

## Evidence rules

- Every numeric count/value carries `SOURCE_REPORTED`, `MEASURED`, `DERIVED`, `ASSUMED`, or `UNKNOWN`, plus a source pin and derivation where applicable.
- UNKNOWN values must be null. A numeric zero is not a substitute for missing evidence.
- The single-block KKA `n_mid_oe_eo=0` is a scope-limited DERIVED topology count: no intermediate O/E-to-E/O hop is described within the single KKA block. It does not generalize to cascaded blocks.
- Final balanced detection remains an O/E output. Detector/TIA/ADC energy remains UNKNOWN.
- The conventional electronic reference is deliberately unmapped until an identical workload and system boundary are frozen.
- Both graphs contain the same power categories: electronic, E/O, optical, O/E, control, thermal hold, lock loop, calibration, and data movement. Unknown power remains null.
- Energy per accepted result is emitted only when all power terms are known, the measurement window is pinned, accepted-results count is known, and the quality gate is PASS.
- A matched boundary scope is mandatory. IO symmetry checks category presence, not equality of architecture-specific counts.
- `mixed_mock` inputs cannot be labeled a `RefinementEvidencePackage`.

## Accuracy and usefulness

The paper reports 94% MNIST inference accuracy for its KKA-ViT demonstration and comparison against an ideal KKA model. That is not an EIS workload equivalence gate and does not establish equivalence to a matched electronic baseline. `accepted_results` therefore remains UNKNOWN and `quality_gate_status` is `NOT_ASSESSED`.

## Inactive sweep parameters

The v0.3.1 feasible-volume sweep does not wire `softmax_share_range` into its equations and does not include an active MDM crosstalk/PP_XT predicate. The boundary output marks these as metadata-only/not-wired; it does not claim they constrain feasibility. A future predicate must specify SNR/BER or another acceptance threshold and have tests before it can affect feasibility.

## Run

    python -m unittest -v
    python eis_attention_boundary.py --input-json tian-ptc-source-pinned.json --output boundary-sidecar.json --executed-in-ci

This artifact is topology/source accounting, not a measured energy model, PDK result, workload equivalence result, or EIS acceptance.
