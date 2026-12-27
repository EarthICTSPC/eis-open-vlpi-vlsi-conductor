# EIS Photonics 401 — Photonic Computation and Evidence

**Level:** advanced  
**Central question:** How can a verified photonic circuit perform a bounded computational operation, and how do we know the result is useful?

## Prerequisites

EIS Photonics 101, 201, and 301; linear algebra, programming, and introductory machine-learning concepts.

## Learning objectives

A learner completing this module should be able to express a photonic operation as a mathematical transformation; connect a physical circuit model to an independent digital reference; define accuracy, error, precision, and workload acceptance; identify complete electronic/photonic boundaries; distinguish convolution, attention, and tensor operations; and create reproducible evidence without replacing unknowns with zero.

## Module sequence

### 401.1 — Transfer function to computation
Linear and complex-valued transformations; optical fields versus detected intensities; input encoding, output decoding, normalization, calibration; optical primitive versus complete workload.

**Exercise:** Define a two-channel phase-controlled operation using the MZI model and specify its digital reference.

### 401.2 — Workload and quality contract
Input distribution/test-vector identity; output semantics and tolerance; task-appropriate quality metrics; accepted useful work versus raw operation count; failure conditions and quality gates.

**Exercise:** Build a test set and compare model outputs against the independent reference.

### 401.3 — Non-idealities and system boundary
Optical loss/imbalance, phase error/drift, detector responsivity/noise/bandwidth, electrical drive/control, calibration/data movement, thermal and packaging constraints.

**Exercise:** Add one non-ideality at a time and report its impact without confusing model assumptions with measured behavior.

### 401.4 — Energy and evidence
Define measurement window and accepted-result count. Account for electrical drive, E/O, optical source/distribution, optical device, O/E, readout, control, thermal hold, calibration, and data movement. Preserve unknown terms as unknown. Compare energy only when workload, quality gate, boundary, and measurement conditions match.

**Exercise:** Produce a boundary diagram and energy ledger. If a required term is unknown, energy per accepted result remains unavailable.

### 401.5 — Research architectures
Study MZI meshes, micro-ring meshes and photonic convolution, photonic attention including KKA, RFF optical attention, hybrid photonic/electronic Transformers, video restoration, and video-frame processing. These are distinct architecture/workload combinations. A paper title, patent claim, simulation, or benchmark mention is not proof of a measured end-to-end system.

## Required evidence

Workload/quality contract; test-vector manifest; independent digital reference; photonic model and versioned configuration; reproducible results and error analysis; system-boundary diagram; power/energy ledger with unknowns explicit; limitations and evidence status.

## Assessment

A pass requires a reproducible computational comparison, explicit quality gate, and complete accounting boundary. Withhold energy-efficiency conclusions if any required power term, measurement window, accepted-result count, or quality result is unknown.

Use [EIS-PHOTONICS-MZI-PROJECT-001](EIS-PHOTONICS-MZI-PROJECT-001.md) as the canonical project contract.
