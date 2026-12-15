# EIS-OPTICAL-TEMPORAL-ALIGNMENT-CONTRACT-001

**Status:** Draft research contract; requirements and evidence plan, not a qualified device specification.**Namespace decision:** A-token IDs and B-token IDs use separate namespaces because they are distinct typed operand streams; equal numeric IDs across A and B are permitted and do not identify the same token.  
**Scope:** Physical temporal alignment of paired optical operands at a photonic compute/readout boundary.  
**Related logical contract:** `EIS-ASYNC-VLPI-VLSI-INTERFACE-001` (Lean model in `research/dataflow/lean/EISAsyncVLPIVLSI/Protocol.lean`).  
**Authority boundary:** This contract does not select a PIC topology, assert a Tian implementation detail not recovered from source, or establish a numerical timing tolerance.

## 1. Purpose

Define the physical conditions under which two logically matched operands, A and B, produce the intended interference/readout result. The logical protocol establishes which tokens belong to one operation. This contract addresses whether the corresponding optical fields are physically aligned well enough for the detector and downstream electronics to measure that operation.

Logical identity and physical alignment are separate obligations:

- **Logical:** A and B carry the same complete operation key, including configuration epoch.
- **Physical:** the launched fields, their propagation paths, modulation, phase evolution, and detector integration are compatible within an experimentally established operating envelope.

A matching operation key is necessary for correct pairing but is not evidence of optical arrival-time alignment.

## 2A. Tian source-recovery baseline (bounded)

The published PhotoniX article and its PDF provide the following source-reported facts relevant to this contract:

| Item | Source-reported detail | EIS interpretation / limit |
|---|---|---|
| PIC phase shifters | 11 MZI cells; each has one external and two internal thermal phase shifters; TiN heaters are reported as 200 µm × 2 µm, 12 Ω/sq | Configuration elements are thermal. The article does not give a settling-time distribution or a per-epoch calibration-validity interval. |
| Interference components | Each MZI uses one 1×2 and one 2×2 MMI as 50/50 splitters | Does not disclose a complete per-path length/skew table for the broadcast network. |
| Thermal environment | TEC/thermistor feedback stabilizes chip temperature at 25 ± 0.2 °C | Temperature stabilization is reported; this is not a measurement of A/B arrival skew or phase drift under all operating conditions. |
| High-speed demonstration | The text says an external LiNbO₃ modulator drives light at 5 Gbaud; the figure caption describes the eye-diagram signal as 5 GHz | Preserve this wording discrepancy. Do not silently equate symbol rate and clock frequency. |
| High-speed optical distribution | The modulated light is injected into the PTC and broadcast to all Aᵢ and Bᵢ ports to emulate high-speed modulated inputs | This demonstrates a high-speed modulated waveform through the chip/broadcast structure. It does not, by itself, document independently driven A and B data streams with a measured relative-skew sweep. |
| High-speed readout | PD photoelectric conversion followed by a high-speed oscilloscope eye diagram | The article does not state a detector bandwidth, numerical integration window, A/B timing budget, or path-delay tolerance in the cited passage. |
| Passive prototype BPD | The article says the passive prototype's balanced detection is implemented by paired power meters at two grating couplers; integrated balanced photodiodes are described as a practical active implementation | Do not attribute an integrated BPD measurement to the passive prototype. |

These facts support a two-plane *modeling distinction*: thermal phase shifters program/configure the interference state, while an external electro-optic modulator supplies the cited high-speed waveform for the eye-diagram experiment. They do **not** establish the settling time, maximum reconfiguration rate, fixed-configuration throughput limit, or a numerical optical alignment envelope.

The article's statement that phase shifters may support frequent long-term updates is not a measured settling-time specification. Likewise, the 5 Gbaud/5 GHz passage is not a timing-closure report. EIS should describe the “clock tyranny is relocated” proposition as a useful architectural hypothesis: configuration changes have a settling/calibration constraint, while fixed-configuration operation has data-modulation, broadcast-skew, propagation, and detector constraints. Which one dominates depends on the device and workload and remains to be measured.

**Source:** Tian et al., “Photonic transformer chip: interference is all you need,” *PhotoniX* 6, 45 (2025), DOI 10.1186/s43074-025-00182-7. See the article's hardware architecture, experimental measurements, high-speed setup, and chip-fabrication/package sections.

## 2. Explicit non-claims

This draft does not claim that:
- Tian's published prototype has a documented worst-case timing-closure methodology;
- a common electrical source guarantees equal optical path delay or acceptable relative phase;
- a reported 5 Gbaud symbol rate is automatically identical to a 5 GHz clock;
- thermo-optic configuration elements settle on every data-symbol interval;
- the optical core is asynchronous in the formal sense merely because it is not described as a conventional synchronous digital pipeline;
- any numerical skew, jitter, phase, bandwidth, settling, or integration-window limit has been established for EIS.

The source-reported operating conditions and device details must be recovered and tagged before they are used as EIS requirements.

## 3. Timing domains to keep separate

1. **Configuration plane:** programming, heater/phase-shifter settling, calibration, drift compensation, and configuration-epoch changes. The worst-case constraint is relocated, not abolished: reconfiguration is gated by configuration settling and calibration validity; fixed-configuration data operation is constrained by modulation, broadcast skew, propagation, and detector/readout response. The exact dominant limit is device- and operating-point-specific and must be measured or recovered from source.
2. **Electrical data plane:** token presentation, DAC/driver timing, modulator drive, launch reference, and any electrical clock or framing.
3. **Optical propagation plane:** path delay, path-to-path skew, dispersion, wavelength dependence, phase evolution, and coherence.
4. **Detection plane:** photodetector/BPD response, integration window, TIA bandwidth and settling, sampling aperture, ADC timing, and downstream accumulation.
5. **System plane:** buffering, synchronization between electronic lanes, backpressure, retries, and association of detector results with operation keys.

Do not collapse these into one generic “clock.” In particular, slow configuration settling and per-symbol data modulation are different constraints.

## 4. Required quantities and evidence

For each tested configuration and operating point, record the following where applicable:

| Quantity | Definition / evidence required |
|---|---|
| A/B launch reference | Electrical or optical reference event used to define each operand's launch time |
| A/B arrival time | Measured or validated estimate at the relevant interference/readout plane |
| Relative delay | Δt = t_B,arrival - t_A,arrival, with sign convention fixed; derive from measured/design path-length difference ΔL and group velocity where that approximation is valid || Path-length difference | ΔL between corresponding A/B optical paths at defined reference planes; record path definition, wavelength, group index/group velocity, and uncertainty |
| Broadcast skew | Distribution of relative arrival offsets across all relevant fanout branches |
| Modulator response | Drive-to-optical response, bandwidth, transition behavior, and measured timing uncertainty |
| Jitter | Source, driver, modulator, and sampling contributions, reported separately and in combination where justified |
| Optical phase | Relative phase, phase stability/drift, and dependence on configuration and environmental conditions |
| Optical path characteristics | Path lengths or calibrated delays, loss, dispersion, wavelength and temperature dependence |
| Detector response | BPD/photodetector impulse or frequency response, integration behavior, and usable bandwidth |
| Electronic readout | TIA/ADC bandwidth, sampling aperture, clock relationship, and calibration |
| Configuration settling | Time and stability criteria after a configuration change; distinguish from data-symbol timing |
| Operating context | Symbol rate, modulation format, wavelength, temperature, optical power, detector settings, and configuration epoch |

Each datum must carry provenance: `SOURCE_REPORTED`, `MEASURED`, `SIMULATED`, `DERIVED`, `ASSUMED`, or `UNKNOWN`. Preserve instrument, calibration, uncertainty, and raw-data references for measurements.

## 5. Functional alignment criterion

The relevant acceptance envelope must be derived from the measured detector/readout response, not imported from digital setup/hold conventions.

For the real-part interference convention used by EIS, use the response model as a hypothesis to test:

\[
Y(\Delta t,\Delta\phi)
= 2R\,\operatorname{Re}\!\left(
A(t)B^*(t+\Delta t)e^{i\Delta\phi}
\right).
\]

The equation identifies variables to characterize; it does not supply an EIS tolerance or prove that a particular detector integrates this exact expression. Confirm the applicable detector and integration model from source and measurement. Retain the established EIS convention `Y = 2R Re(AB*)`; do not silently substitute an imaginary cross-term.

The acceptance envelope must state:
- the operating domain over which the result is valid;
- the allowed error metric and reference result;
- how ΔL (and its derived Δt) and Δφ affect that error;
- the detector integration/sampling conditions;
- uncertainty and repeatability;
- calibration and recalibration conditions;
- failure behavior outside the envelope.

No numerical envelope is assigned in this draft.

## 6. Experimental sequence

1. Recover any remaining source-level details for the specific Tian experiment or EIS candidate: exact high-speed waveform/framing, independent A/B drive conditions (if any), optical path/fanout lengths, detector response, integration, and calibration. The article-level facts in §2A are not a substitute for supplementary/raw setup data.
2. Establish the measurement reference planes and a traceable timing/phase calibration.
3. Characterize configuration settling separately from data modulation.
4. Recover or design the relevant path-length differences first, then characterize detector/readout response as a function of ΔL and Δφ over a declared test domain. Convert ΔL to Δt using the appropriate group velocity (Δt ≈ ΔL/v_g only within the validated propagation model); include dispersion and wavelength dependence where material.
5. Repeat across relevant paths, fanout branches, wavelengths, temperatures, optical powers, and configurations as justified by the candidate.
6. Quantify uncertainty, repeatability, drift, and calibration lifetime.
7. Produce an alignment envelope with raw data, analysis scripts, instrument metadata, and provenance.
8. Only then define the interface-level physical acceptance condition that the electronic scheduler must satisfy.

Paid simulation or fabrication is not authorized by this document. Any simulation proposal remains subject to source recovery, evidence review, and explicit accounting gates.

## 7. Relationship to the Lean protocol

The Lean protocol currently models abstract A/B tokens, complete operation keys, finite ingress queues, pair acceptance, completion, and lifecycle accounting. Its theorems are logical properties of that abstract model.

The next refinement boundary is an explicit interface obligation connecting an accepted operation to a physical launch/readout record. The logical model must not pretend to prove analog timing. Conversely, a measured alignment envelope does not prove that the controller paired the correct tokens or configuration epoch.

A future refinement should make `configEpoch` an index into an immutable calibration registry. A calibration record should identify the epoch, programmed phase/weight settings (or their versioned digest), alignment-envelope profile, calibration/provenance record, operating domain, and validity/recalibration conditions. The envelope should include maximum relative delay, phase-error bound, jitter bound, and detector integration/readout conditions, each with explicit units and uncertainty. Do not store free-form numeric values without units, reference planes, and provenance.The bridge obligation is conditional: the logical protocol proves that an accepted A/B pair has one complete key and one `configEpoch`; an independently evidenced calibration record for that epoch supplies the physical alignment assumptions. A future refinement theorem may state that, *assuming* the calibration record is valid and the physical alignment predicate holds for the operation, the readout is attributable to that operation. Lean can prove the key/epoch linkage and conditional implication structure; it cannot prove the measured physical antecedent. Do not introduce a theorem with `sorry` and present it as a completed bridge proof.For a video workload, the allowed computational error must be allocated at the operation/system level and checked against the declared VSR evaluation protocol (including PSNR/SSIM and any separately reported perceptual metric). Do not infer a direct conversion from local optical ΔY error to PSNR/SSIM without propagating the error through the reconstruction pipeline and evaluating the benchmark.

## 8. Exit criteria

This contract may advance from draft only when:
- source-reported conditions are separated from EIS assumptions;
- measurement reference planes and sign conventions are explicit;
- the detector/readout model is supported by source or measurement;
- an alignment envelope is reproducible and includes uncertainty;
- operating-domain and calibration limits are stated;
- the logical-to-physical interface obligation is reviewed without conflating proof and measurement.

## 9. Current status

- Logical token identity conservation: implementation in progress in the separate Lean protocol project; CI result required before claiming proof. A/B ID namespaces are independent because the token types are distinct.
- Physical temporal alignment: contract drafted; no numeric tolerance or physical result claimed.
- Tian source recovery: article-level baseline recorded in §2A; path lengths, broadcast skew, detector bandwidth/integration, independent A/B high-speed drive, and thermal settling remain unresolved.
- Topology selection: none.
- Physical qualification: none.
