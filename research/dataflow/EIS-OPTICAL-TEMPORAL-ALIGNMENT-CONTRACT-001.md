# EIS-OPTICAL-TEMPORAL-ALIGNMENT-CONTRACT-001

**Status:** Draft research contract; requirements and evidence plan, not a qualified device specification.  
**Scope:** Physical temporal alignment of paired optical operands at a photonic compute/readout boundary.  
**Related logical contract:** `EIS-ASYNC-VLPI-VLSI-INTERFACE-001` (Lean model in `research/dataflow/lean/EISAsyncVLPIVLSI/Protocol.lean`).  
**Authority boundary:** This contract does not select a PIC topology, assert a Tian implementation detail not recovered from source, or establish a numerical timing tolerance.

## 1. Purpose

Define the physical conditions under which two logically matched operands, A and B, produce the intended interference/readout result. The logical protocol establishes which tokens belong to one operation. This contract addresses whether the corresponding optical fields are physically aligned well enough for the detector and downstream electronics to measure that operation.

Logical identity and physical alignment are separate obligations:

- **Logical:** A and B carry the same complete operation key, including configuration epoch.
- **Physical:** the launched fields, their propagation paths, modulation, phase evolution, and detector integration are compatible within an experimentally established operating envelope.

A matching operation key is necessary for correct pairing but is not evidence of optical arrival-time alignment.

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

1. **Configuration plane:** programming, heater/phase-shifter settling, calibration, drift compensation, and configuration-epoch changes.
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
| Relative delay | Δt = t_B,arrival - t_A,arrival, with sign convention fixed |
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
- how Δt and Δφ affect that error;
- the detector integration/sampling conditions;
- uncertainty and repeatability;
- calibration and recalibration conditions;
- failure behavior outside the envelope.

No numerical envelope is assigned in this draft.

## 6. Experimental sequence

1. Recover source-level details for the specific Tian experiment or EIS candidate: modulation, framing, optical path/fanout, detector, integration, and calibration.
2. Establish the measurement reference planes and a traceable timing/phase calibration.
3. Characterize configuration settling separately from data modulation.
4. Measure the detector/readout response while sweeping relative delay and relative phase over a declared test domain.
5. Repeat across relevant paths, fanout branches, wavelengths, temperatures, optical powers, and configurations as justified by the candidate.
6. Quantify uncertainty, repeatability, drift, and calibration lifetime.
7. Produce an alignment envelope with raw data, analysis scripts, instrument metadata, and provenance.
8. Only then define the interface-level physical acceptance condition that the electronic scheduler must satisfy.

Paid simulation or fabrication is not authorized by this document. Any simulation proposal remains subject to source recovery, evidence review, and explicit accounting gates.

## 7. Relationship to the Lean protocol

The Lean protocol currently models abstract A/B tokens, complete operation keys, finite ingress queues, pair acceptance, completion, and lifecycle accounting. Its theorems are logical properties of that abstract model.

The next refinement boundary is an explicit interface obligation connecting an accepted operation to a physical launch/readout record. The logical model must not pretend to prove analog timing. Conversely, a measured alignment envelope does not prove that the controller paired the correct tokens or configuration epoch.

A future refinement may carry a characterized alignment-profile identifier and configuration epoch with each operation. The profile's numeric limits remain externally evidenced parameters; they must not be invented as Lean constants before measurement and review.

## 8. Exit criteria

This contract may advance from draft only when:
- source-reported conditions are separated from EIS assumptions;
- measurement reference planes and sign conventions are explicit;
- the detector/readout model is supported by source or measurement;
- an alignment envelope is reproducible and includes uncertainty;
- operating-domain and calibration limits are stated;
- the logical-to-physical interface obligation is reviewed without conflating proof and measurement.

## 9. Current status

- Logical token identity conservation: implementation in progress in the separate Lean protocol project; CI result required before claiming proof.
- Physical temporal alignment: contract drafted; no numeric tolerance or physical result claimed.
- Tian source recovery: required before assigning Tian-specific numerical requirements.
- Topology selection: none.
- Physical qualification: none.
