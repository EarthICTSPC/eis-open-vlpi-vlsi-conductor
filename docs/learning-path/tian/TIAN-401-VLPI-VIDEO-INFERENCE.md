# Tian 401 — VLPI Video Inference

**Level:** advanced  
**Central question:** What changes when photonic similarity and selection primitives are composed into a temporally extended video-inference workload?

## Learning objectives

1. Translate a video workload into explicit tensor, frame, state, and latency requirements.
2. Distinguish per-frame error from accumulated sequence error.
3. Understand why correlated and independent error models have different bounds.
4. Identify the full path from optical similarity to selection and useful inference.
5. Define evidence gates before claiming video quality, energy, or carbon benefit.

## 1. From image inference to temporal inference

Video inference is not simply image inference repeated many times. A video workload introduces temporal dependencies, frame selection, motion and scene continuity, state retention, and sequence-level quality requirements. The system must specify whether frames are processed independently, in blocks, or with shared state.

A workload manifest should identify the dataset and version, frame sampling, resolution, tokenization or feature extraction, model/task, quality metric, acceptance threshold, and repeatability conditions.

## 2. Error accumulation

Suppose each frame contributes an error bounded by (epsilon). Under a simplified independent-error model, a root-sum-square bound may scale like (sqrt{T}\epsilon). Under a worst-case correlated accumulation model, the bound can scale like (T\epsilon). These are different assumptions, not interchangeable formulas.

For a sequence of (T) frames and a sequence-level error budget (delta), a conservative correlated model requires a per-frame bound no greater than (delta/T), subject to the exact contract definition. The error metric, normalization, and aggregation operator must be stated.

A quality threshold of 1 does not automatically make a 16-frame sequence admissible. The per-frame tolerance must be derived from the selected temporal model.

## 3. KKA and the inference path

EIS investigates KKA-style photonic similarity operations as part of a broader inference path. A credible end-to-end workload must define:
- query/key/value representations and their dynamic/static status;
- optical encoding and reconfiguration;
- similarity computation;
- score accumulation and precision;
- ranking, top-k or other selection;
- routing and subsequent computation;
- frame-to-frame state and temporal policy;
- electronic I/O, memory, and control overhead.

The boundary of the measured system must include the energy and latency costs required to deliver the stated inference result—not only the optical core.

## 4. Acceptance and evidence

A video-inference claim needs, at minimum:
- a fixed workload and dataset version;
- a reproducible baseline;
- a defined quality metric and threshold;
- an explicit temporal error model;
- numerical tests and adversarial cases;
- identified implementation and tool versions;
- energy measurement boundary and calibration;
- uncertainty and repeatability;
- evidence tied to the actual artifact.

An energy comparison must use consistent units and boundaries. A pJ-per-operation estimate cannot be compared directly with a grid carbon-intensity value in g/kWh without the required unit conversion, workload accounting, and location/time-specific electricity factor. Carbon reduction is not established by an energy inequality alone.

## 5. Research questions

- Which computation remains optical, and which crosses an electronic state boundary?
- Can the optical representation persist across frames?
- How much reconfiguration is required for dynamic inputs versus dynamic weights?
- What precision is required at each stage?
- How do loss and noise compound across the full path?
- What is the useful accepted work per joule, including control and data movement?

## Study exercise

Define a 16-frame toy workload. Choose an explicit sequence-level error budget and compare the independent and correlated accumulation assumptions. Build a deterministic test that rejects a sequence when any stated bound is violated. Do not label the result as video inference performance; it is a contract and test exercise.

## Evidence boundary

This chapter defines an evaluation framework and EIS research questions. It does not claim that EIS has demonstrated 16-frame video inference, a particular ENOB, a quality score, or an energy/carbon reduction.
