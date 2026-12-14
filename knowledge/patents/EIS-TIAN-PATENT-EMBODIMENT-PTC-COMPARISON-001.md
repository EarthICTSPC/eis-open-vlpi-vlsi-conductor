# EIS-TIAN-PATENT-EMBODIMENT-PTC-COMPARISON-001

**Status:** Source-grounded technical comparison; not a legal claim chart or freedom-to-operate opinion.  
**Research date:** 2026-12-14  
**Repository track:** `arch/eis-video-spatiotemporal-photonic-operator-001`  
**Primary patent:** CN112232504B, “A photonic neural network”  
**Paper:** Tian et al., *PhotoniX* 6, 45 (2025), DOI 10.1186/s43074-025-00182-7.

## 1. Purpose and decision

This record compares the technical embodiments disclosed and claimed in CN112232504B with what the 2025 PTC paper says was implemented and experimentally evaluated. It is intended to prevent two errors:

1. collapsing a patent's disclosed embodiment space into the single PTC prototype; and
2. treating a patent disclosure as evidence that a particular device was fabricated, qualified, or used in the PTC.

**Decision:** CN112232504B is technically relevant to amplitude–phase-coupled photonic nonlinear processing, but the available evidence does not establish that the PTC is a direct implementation of every embodiment or that all patent embodiments were fabricated. The patent's independent claim 1 describes a functional combination; dependent claims 2–14 add particular modulation and readout implementations. The paper reports its own MZI-based PTC architecture and experiments. A one-to-one legal or physical correspondence is not established here.

## 2. Sources and evidence levels

### Patent source

- CN112232504B, “A photonic neural network”: https://patents.google.com/patent/CN112232504B/en
- Bibliographic data: application CN202010956262.0A; priority/application date 11 September 2020; B grant publication 21 June 2024; assignee listed as United Microelectronics Center Co Ltd.
- Relevant patent source locations (Google Patents translated English text):
  - Abstract and high-level system: paragraphs/lines 83–108 in the source view.
  - Modulator embodiments and alternatives: description around lines 188–268.
  - Matrix calculation and projection/interference: around lines 270–291.
  - Cascading/recurrent arrangements: around lines 401–424.
  - Claims 1–14: around lines 448–474.
- Treat translated claim text as a research aid. Any legal claim construction requires the authoritative Chinese grant, prosecution file, and qualified counsel.

### PTC paper

- Ye Tian et al., “Photonic transformer chip: interference is all you need,” *PhotoniX* 6, article 45 (published 31 October 2025): https://link.springer.com/article/10.1186/s43074-025-00182-7
- Relevant paper sections:
  - Interference equation and KKA framing: article lines 98–123.
  - PTC phase-shifter implementation and experimental characterization: lines 124–143.
  - MNIST/ViT mapping: lines 144–157.
  - PTC experimental accuracy and prototype scaling discussion: lines 174–198.

Evidence tags in this document:
- **SOURCE_REPORTED:** explicitly stated by the patent or paper.
- **DERIVED:** a constrained interpretation of cited source material.
- **UNKNOWN:** source evidence does not establish the relationship or implementation.
- **NOT DEMONSTRATED:** not reported as experimentally demonstrated in the cited PTC work.

## 3. Patent claim structure — engineering summary, not legal construction

### Independent claim 1

The translated claim describes a photonic neural network containing:
1. an optical modulation unit that maps the input signal to optical real amplitude while introducing a nonlinear correspondence between real amplitude and optical phase;
2. a photonic matrix-calculation unit that performs matrix multiplication and nonlinear transformation together;
3. a projection-calculation unit that uses optical interference to extract the real part of the resulting complex optical amplitude; and
4. a light-receiving unit that recovers the processed signal.

The claim further specifies a projection/interference unit with a signal arm and a reference-light arm.

### Dependent claim groups

- Claims 2–3: nonlinear transformation related to phase change/phase-shifter coefficient and modulator chirp.
- Claims 4–5: MZI/interference modulation embodiment with phase shifter(s).
- Claims 6–7: microring-resonator modulation embodiment with phase shifter(s).
- Claims 8–10: semiconductor optical amplifier (SOA) modulation embodiment and phase-bias options.
- Claims 11–14: photodetection with high-pass extraction and/or balanced detection.

The detailed description additionally discusses optical arrays, parallel modulator structures, combinations of MZI/microring/SOA alternatives, matrix networks built from MZI/MMI/directional-coupler/photonic-crystal/microring elements, and cascaded/recurrent arrangements. These disclosed alternatives must not be confused with a statement that all were built.

## 4. Embodiment-to-PTC correspondence matrix

| Patent embodiment / feature | Patent disclosure or claim | PTC paper evidence | Relationship | Video-VLPI relevance | EIS evidence still required |
|---|---|---|---|---|---|
| Amplitude–phase-coupled optical modulation | Claim 1; claims 2–3; description attributes nonlinear amplitude/phase relationship to modulator chirp | PTC intentionally uses amplitude–phase coupling in optical fields; paper describes KKR and demonstrates input-dependent interference nonlinearity | **Conceptual overlap: SOURCE_REPORTED.** Exact patent-to-PTC embodiment identity: UNKNOWN | Candidate mechanism for combining a feature-dependent nonlinear transfer with interference | Measure complex field transfer versus electrical drive, wavelength, temperature, frequency and bias; fit amplitude and phase jointly; characterize drift and crosstalk |
| MZI/interference modulator | Claims 4–5; description includes 1×1 MZI-style optical interference unit and phase-shifter adjustment | Fabricated PTC contains MZI units with EPS, IPS-1 and IPS-2; thermal phase shifters; paper experimentally characterizes the coupling | **Strong component-level correspondence: SOURCE_REPORTED.** Do not infer identical circuit layout or claim coverage | Plausible SOI implementation path; allows programmable amplitude/phase response | Recover exact PTC schematic/layout dimensions and port map; independently design candidate SOI cell; measure transfer and insertion loss |
| Microring-resonator modulator | Claims 6–7; ring and straight waveguide with phase shifter(s); patent gives a simulated example | PTC description identifies MZIs as its modulation units; no microring implementation identified for this PTC prototype | **Patent alternative; PTC use NOT DEMONSTRATED** | Could offer compact resonant modulation, but brings wavelength/thermal sensitivity and tuning constraints | Separate design study: Q, FSR, extinction, thermal tuning, bandwidth, wavelength tolerance, process variation, energy and stabilization |
| SOA modulator | Claims 8–10; SOA receives light and signal, with optional phase shifter | No SOA-based PTC modulator reported in the cited paper | **Patent alternative; PTC use NOT DEMONSTRATED** | Possible gain/nonlinear transfer element, but likely changes noise, power and integration assumptions | Measure gain, phase, saturation, noise figure, bandwidth, electrical power, thermal load and SOI integration feasibility |
| Matrix-calculation network | Claim 1; description discusses cascaded optical interference elements and combinations including MZI/MMI/directional coupler/photonic crystal/microring | PTC uses an array of MZI-based KKA cells and reports a 10×1 processing-unit prototype | **Functional overlap; topology equivalence UNKNOWN** | Candidate matrix/feature mixing stage after a selected workload block is traced | Obtain complete port-level netlist, dimensions, loss budget, calibration model, fanout and routing constraints |
| Projection / real-part extraction by interference | Claim 1; reference-light arm; claims 11–14 cover receiver alternatives | PTC uses balanced-detection outputs; passive prototype uses paired power meters at grating couplers as a proxy for practical integrated balanced photodiodes | **Functional correspondence: SOURCE_REPORTED.** Exact optical network identity UNKNOWN | Central to readout and numeric interface between optical computation and VLSI | Establish detector equation, sign convention, DC cancellation, responsivity, bandwidth, common-mode rejection, TIA/ADC and calibration |
| High-pass receiver | Claim 11 and claim 12 | Paper describes balanced detection for PTC; it does not establish that the PTC used the patent's high-pass receiver embodiment | **Patent alternative; PTC use NOT DEMONSTRATED** | Possible electronic readout path, but it changes noise and bandwidth accounting | Test actual receiver chain and compare high-pass versus balanced detection at matched bandwidth/noise |
| Balanced detection | Claims 13–14 | PTC passive demonstration probes both grating-coupler outputs with a pair of power meters; paper states practical active PTC could use integrated balanced photodiodes | **Readout concept overlaps; implementation distinction matters** | Likely relevant to a practical PIC/VLSI interface | Full BPD/TIA/ADC implementation, mismatch, offset, common-mode rejection, detector energy and data precision |
| Cascaded neural-network units | Description discusses multiple cascaded units and output-to-input connection | PTC paper discusses a transformer/KKA computation flow; does not demonstrate the full patent's generic cascade embodiments as a general video pipeline | **Patent disclosure; PTC correspondence partial/UNKNOWN** | Could support multi-stage optical processing if each stage's transfer and readout are validated | Stage-by-stage error, loss, regeneration, buffering, phase reference, thermal and electronic-control budgets |
| Recurrent / feedback arrangements | Description includes output routing/recurrent configurations | No recurrent video-processing implementation established by the PTC paper | **Patent disclosure; PTC use NOT DEMONSTRATED** | Potentially relevant to temporal state or recurrent video models, but feedback stability and latency are major unknowns | Define state representation, loop delay, stability, noise accumulation, synchronization and complete-system energy |

## 5. Important paper-specific facts that must remain separate

The PTC paper reports:
- a 10×1 KKA processing-cell array;
- MZI cells with one external and two internal phase shifters;
- thermal phase-shifter tuning and calibration;
- a passive demonstration in which two grating-coupler outputs are measured with paired power meters to emulate balanced detection;
- 5 GHz time-clock operation and 0.45 TOPS / approximately 7 TOPS/W for the reported prototype;
- experimental KKA-ViT inference on MNIST, with 94% accuracy on the reported 100 interference samples;
- a ViT input mapping based on 28×28 MNIST images, 49 flattened 4×4 patches, 10-dimensional projection and a 10×10 representation aligned to the 10×1 prototype.

The article's larger 512×512 and 4096×4096 discussion is a scaling projection, not a demonstrated device. The reported MNIST result is not a video benchmark. Do not use it as evidence of video inference, temporal memory, optical frame buffering, or a complete video-system energy advantage.

## 6. Implications for EIS Tian PTV

The patent broadens the *candidate mechanism space*; it does not select an EIS architecture.

For EIS:
1. Keep the MZI amplitude–phase-coupled cell as the first directly paper-grounded comparison point.
2. Keep microring and SOA as separate patent-disclosed candidate embodiments, not presumed upgrades or fabricated Tian devices.
3. Treat projection/readout as a first-class design choice. Preserve the optical field/interference equation and detector convention; do not silently exchange real and imaginary cross-terms.
4. Keep the PTC's A/B dynamic-operand schedule distinct from the patent's generic input-array → matrix/nonlinearity → projection flow. They may be mathematically related, but exact port-by-port equivalence has not been shown.
5. Do not map video frames, patches, channels, tokens, heads or temporal slots directly to physical paths without a model-derived schedule.
6. Trace one real VSR model block before selecting any optical embodiment. Video-frame time and optical/electrical symbol time must remain separate.
7. Compare the full system, including laser, drivers/DAC, modulation, thermal tuning, splitting/fanout, propagation loss, detector/TIA/ADC, buffering, electronic accumulation and host/VLSI work.

### Candidate video use / evidence gates

| Candidate use | Why it is plausible | What is not yet known | Gate |
|---|---|---|---|
| Per-frame feature projection | Optical matrix operations may accelerate a dense projection in a traced model block | Actual tensor shapes, reuse, precision, data movement, optical mapping | G1 electronic trace → G2 schedule |
| Cross-frame feature interaction | KKA supports two dynamic operands in the PTC paper; video models can contain temporal interactions | Whether selected VSR block has an operation that maps faithfully to the interference operator | G1 graph trace; G2 operand schedule |
| Nonlinear feature transform fused with projection | Patent describes amplitude–phase-coupled nonlinearity plus matrix operation | Transfer-function usefulness, programmability, numerical approximation error, device repeatability | Device transfer characterization and numerical tests |
| Temporal/recurrent processing | Patent describes cascade/recurrent variants | Stable state, temporal memory, loop delay, synchronization and error accumulation | Separate architecture hypothesis; not assumed |
| Readout and electronic handoff | Patent and paper both discuss optical interference readout | Practical integrated receiver, ADC precision, throughput, energy and latency | G3 complete E/O/O/E accounting |

## 7. Required next experiment (no paid photonic simulation yet)

**G1: electronic workload trace for one exact VSR model block.**

Before choosing MZI versus microring versus SOA:
- freeze the exact model repository, commit, checkpoint and hashes;
- freeze benchmark dataset, sequence IDs, preprocessing, scale factor and evaluation protocol;
- trace one temporal interaction or feature-projection block;
- record exact tensor names, shapes, dtype, operation, source location, data dependencies and reduction axes;
- export one machine-readable operator trace and representative operand tensors;
- identify which operands are both runtime-dynamic, which are parameters, and which values are reused;
- retain an electronic reference output for numerical comparison.

Then G2 derives candidate A/B schedules from the actual computation. G3 accounts for optical/electrical energy, latency, loss, buffering, precision and task quality. Only after those gates should EIS decide whether a small Tidy3D/PhotonForge device study is justified.

No architecture is selected here. No paid Tidy3D/FlexCompute run is authorized by this record.

## 8. Explicit non-claims

This comparison does not establish:
- that CN112232504B's every embodiment was fabricated;
- that the PTC implements every limitation or dependent embodiment of CN112232504B;
- that the patent and paper have identical circuit topologies or claim scope;
- that a patent grants EIS freedom to operate;
- that microring or SOA variants outperform the PTC MZI implementation;
- that any embodiment is suitable for video inference without model tracing and device evidence;
- that PTC's 10×1 architecture should determine EIS path count.

## 9. Sources

- CN112232504B: https://patents.google.com/patent/CN112232504B/en
- PTC paper: https://link.springer.com/article/10.1186/s43074-025-00182-7
- Related optical real-part extraction family WO2021248810A1 / US12530425B2 is separately recorded in [EIS-TIAN-PHOTONIC-PATENT-LANDSCAPE-001.md](EIS-TIAN-PHOTONIC-PATENT-LANDSCAPE-001.md).

**Current decision:** patent embodiments are now indexed against PTC evidence. Next is G1 electronic workload tracing—not device selection, Lean architecture formalization, or paid photonic simulation.
