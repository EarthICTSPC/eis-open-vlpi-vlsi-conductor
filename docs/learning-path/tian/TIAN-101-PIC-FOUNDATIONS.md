# Tian 101 — Photonic Integrated-Circuit Foundations

**Level:** introductory  
**Central question:** What physical structures manipulate light on a chip, and how do their amplitude and phase responses become useful computational signals?

## Learning objectives

By the end of this chapter, a reader should be able to:

1. Explain the roles of a substrate, waveguide, optical mode, coupler, phase shifter, interferometer, and detector.
2. Distinguish optical power, field amplitude, and phase.
3. Describe why silicon-on-insulator (SOI) is a useful platform for integrated photonics.
4. Explain the function of a Mach–Zehnder interferometer (MZI).
5. Identify loss, imbalance, fabrication variation, thermal drift, and detector response as system-level concerns.

## 1. A PIC is a physical information-processing substrate

A photonic integrated circuit (PIC) guides and transforms optical fields through patterned materials and optical components. A PIC is not simply an electronic circuit with wires replaced by light pipes: coherent optical fields carry amplitude and phase, and their superposition can implement useful transformations.

For a complex field amplitude (a), optical power is proportional to (|a|^2), subject to the chosen normalization and mode definition. Two fields can interfere; their relative phase matters.

## 2. SOI and waveguides

Silicon-on-insulator provides a high-index silicon device layer over a lower-index buried oxide. The index contrast enables compact guided modes and dense integration. The actual mode, propagation loss, bend behavior, polarization response, and coupling depend on geometry, wavelength, process, and layout.

EIS working strategy is SOI-first. That is a programme choice, not a claim that SOI is universally superior to every other photonic platform. Silicon nitride can be useful for lower-loss routing and interconnect comparisons; platform selection must follow the target function and measured process capability.

## 3. Couplers and phase shifters

A directional or multimode-interference (MMI) coupler distributes an input optical field among output ports. An ideal balanced coupler has a defined amplitude split and phase relation. Real devices exhibit insertion loss, imbalance, wavelength dependence, polarization dependence, and fabrication sensitivity.

A phase shifter changes the relative phase between optical paths. Thermal, carrier-based, and other tuning mechanisms have different speed, power, loss, and process trade-offs.

## 4. The MZI

An MZI combines two couplers with a phase-controlled path difference. Its output depends on the relative phase accumulated between arms. This makes the MZI a controllable amplitude-transfer element, but the transfer characteristic is not described by geometry alone: phase, loss, imbalance, drive conditions, and calibration matter.

For EIS, a key research question is whether a deliberately engineered SOI component can provide a more useful joint amplitude–phase transfer characteristic than simply minimizing MZI area. This is a hypothesis to investigate, not an established result.

## 5. Detection

A photodetector converts optical power into an electrical signal. Balanced detection subtracts two detector outputs and can isolate an interference cross term while rejecting some common-mode contributions. The exact sign and scaling depend on port conventions, detector orientation, responsivity, and normalization. Never silently exchange the real and imaginary cross terms.

## 6. Practical engineering checklist

For every candidate component, record:

- technology and PDK identity (including version and permitted-use boundary);
- wavelength band and polarization assumptions;
- geometry and port definitions;
- field normalization and phase convention;
- insertion loss and imbalance;
- amplitude–phase transfer characteristic;
- tuning mechanism, range, speed, and energy;
- thermal and electrical interfaces;
- simulation setup and solver version;
- measurement setup, calibration, and uncertainty, when available.

## Study exercise

For an ideal balanced coupler, write the complex field transfer matrix, verify power conservation, and calculate output intensities for two coherent inputs. Repeat with a relative phase offset. State which conclusions follow from the ideal model and which require a physical model or measurement.

## Evidence boundary

This chapter is an educational introduction and EIS research framing. It does not specify a foundry-qualified design, provide a complete PDK, or claim a measured EIS component. Source-specific numerical parameters belong in a cited source record, not in an unattributed tutorial.
