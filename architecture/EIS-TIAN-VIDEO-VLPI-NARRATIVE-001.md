# EIS-TIAN-VIDEO-VLPI-NARRATIVE-001

**Status:** Living explanatory narrative; architecture exploration only.  
**Branch:** `arch/eis-video-spatiotemporal-photonic-operator-001`  
**Audience:** video/media standards participants, systems architects, photonics/VLSI engineers, researchers, and technically curious readers.

## The short story

Video inference is not simply a larger image-inference problem. A video workload contains structure across space, time, channels, scales, and patches. A useful architecture must preserve the relationships that matter to the task while delivering acceptable quality, latency, energy, and cost.

Earth ICT, SPC (EIS) is investigating whether a programmable photonic-computing architecture—described at the system level as **Video VLPI**—could perform selected parts of that work more efficiently than an electronic baseline.

The investigation starts from Tian and colleagues' published photonic tensor-computing work as a research reference. It does **not** assume that the published demonstration already performs video inference, nor that its device is an EIS design. The EIS question is what can be learned from that work, what must be redesigned, and what evidence would justify a video-oriented architecture.

Our aim is not to declare that light is automatically faster, cheaper, or more efficient. We want to discover which operations suit photonic execution, how optical and electronic subsystems should cooperate, and whether the complete system delivers more accepted useful work per joule.

## Why “Video VLPI” rather than simply “PIC”?

A **PIC** is a photonic integrated circuit: a physical chip containing optical components and waveguides. It is an important implementation layer.

**VLPI** is the broader programmable-inference architecture under exploration: workload representation, operator, optical computation, electronic control and conversion, resource allocation, and the evidence needed to establish useful behavior.

So **Tian Video VLPI** is a provisional name for an EIS research direction—not a claim that Tian's published PIC is already a video processor. We use “PIC” for the physical integrated circuit and “Video VLPI” for the proposed system-level architecture.

## Why video changes the problem

A video model may relate information across:
- **time:** frames, clips, temporal windows, and persistent state;
- **space:** pixels, patches, regions, and motion-related neighborhoods;
- **channels:** feature dimensions and learned representations;
- **scale:** local detail and wider context;
- **content:** sparse or changing interactions selected by the model.

Flattening these into a single token index can help software and mathematics, but it can hide the structure a physical architecture must implement. Adjacent indices are not necessarily neighbors in space or time. Distant indices may still need to interact because the model requires it.

The architecture must begin with a named workload and its actual interaction pattern—not with an assumed optical layout.

## The operator we are trying to understand

A general interaction-based workload can be written as:

\[
Y_q = \sum_{q' \in Q} K(q,q';\theta,X)\,X_{q'}.
\]

Here, \(q\) and \(q'\) identify output and input positions (potentially including time, space, channel, scale, and patch coordinates); \(X\) is the input representation; \(K\) is the interaction rule, potentially dependent on model parameters \(\theta\) and input content \(X\); and \(Y\) is the resulting representation.

This is a general operator description, not a claim that every video model has this exact form. A selected reference model must determine which interactions are required, which are dynamic, and which may be approximated without unacceptable task-quality loss.

Candidate interaction families include spatial neighborhoods, temporal windows, multiscale interactions, sparse/content-dependent coupling, broadcast/shared resources, and hybrids. None is selected in advance.

## Why both photonics and electronics matter

The question is not “optics or electronics?” A practical system will require both.

The photonic path may offer useful parallel linear transformations, interference-based operations, or broadcast patterns. The electronic path remains essential for control, data movement, memory, conversion, calibration, and system integration.

EIS is therefore studying **VLPI–VLSI co-design**:
1. define the mathematical operation and its dynamic inputs and parameters;
2. identify which part may map to optical computation;
3. define the electronic control and conversion interface;
4. account for loss, fan-out, noise, crosstalk, reconfiguration, routing, and thermal control;
5. compare the complete system against an electronic baseline.

A photonic component that looks efficient in isolation may not produce an efficient system after conversion, control, data movement, and error costs are included.

## Why Lean is part of the explanation

Lean 4 is being used as a formal specification and proof environment. It serves a different purpose from C.

C can express an algorithm or control a device. Lean can express mathematical assumptions and contracts, then ask its type checker to verify that a stated conclusion follows from them. This makes Lean useful for exposing hidden assumptions, checking types and dimensions, and keeping proof obligations explicit.

But a Lean theorem proves only what its formal statement says, under its stated hypotheses. It does not prove that the model describes a fabricated device, that a simulator matches reality, or that a system is energy-efficient in operation.

Our evidence labels are:
- **ASSUMED:** an explicit hypothesis or chosen model input;
- **SOURCE_REPORTED:** a result or parameter reported by a publication or other source;
- **DERIVED:** calculated from identified inputs;
- **FORMALLY_PROVED:** a theorem checked in the pinned Lean environment;
- **SIMULATED:** a result from a named computational model and solver;
- **MEASURED:** a result from an identified physical measurement;
- **QUALIFIED:** a result that passed stated acceptance criteria.

These labels are not interchangeable. A successful Lean build is evidence of compilation, not physical qualification.

## The journey so far

The work is separated into evidence-bearing stages:

1. **Learn from the published reference.** Recover what the Tian paper actually reports, distinguish reported results from projections, and do not fill missing device details by guesswork.
2. **Build a reproducible engineering environment.** Pin Lean and Mathlib versions and use GitHub Actions to record what compiles and what fails.
3. **Make the mathematical contract explicit.** Express candidate bounds and assumptions in Lean, then repair proofs without weakening theorem statements or hiding gaps.
4. **Recognize the limits of the first abstraction.** A natural-number block label is not a physical video tile. A bound on labels does not establish occupancy, locality, optical routing, or manufacturable layout.
5. **Open a separate video-architecture exploration.** Define workload coordinates and a general operator, list candidate interaction patterns, and create a cost/error ledger before choosing an architecture.
6. **Co-design optical and electronic interfaces.** After the workload is specified, define the interface transaction and map it to candidate hardware.
7. **Calibrate with simulation and measurement.** Recover missing source parameters first; gate paid simulations; distinguish predictions from measured behavior.
8. **Evaluate the complete system.** Compare accepted task quality, latency, energy, area, and operational CO₂e against a suitable electronic baseline.

This is an engineering journey, not a claim that all stages are complete.

## What is established—and what is not

### Established in the current repository work
- The pinned Lean/Mathlib project builds in GitHub Actions.
- The current end-to-end VLPI contract source still has compilation errors; its target compile is not green.
- The repository records the distinction between mathematical grouping and physical partitioning.
- A separate architecture branch contains an exploratory video-operator scaffold.
- Candidate physical costs and evidence requirements have been identified for later evaluation.

### Not yet established
- A selected video benchmark, model, or standards workload;
- a validated mapping from that workload to the proposed operator;
- a selected optical coupling architecture;
- a complete VLPI–VLSI interface specification;
- Tian device parameters not explicitly recovered from source material;
- physical loss, noise, crosstalk, thermal, latency, area, or energy results for an EIS implementation;
- any claim that Video VLPI outperforms an electronic baseline.

Unknowns remain **UNKNOWN** until evidence resolves them.

## What we need from the video and media community

The next conversation with standards and video-systems participants should start with workload semantics, not a photonics sales pitch.

We need to identify:
- the target task (for example, enhancement, restoration, interpolation, compression-related analysis, recognition, or generation);
- the relevant standard, profile, or public benchmark, if one applies;
- the model and quality metric;
- required frame rate, resolution, clip length, latency, and operating conditions;
- which temporal and spatial dependencies are essential and which may be approximated;
- acceptable quality/energy/latency trade-offs and reproducibility requirements.

A video codec standard, a video transport standard, and a video-inference benchmark are different things. We should not imply that one substitutes for another. The appropriate reference workload must be selected with the intended community.

## The next decision

Before formalizing a video-specific Lean contract or paying for large photonic simulations, select one representative video-inference workload and document its semantics, model, inputs, outputs, quality metric, and baseline.

Then derive the required interaction structure, compare candidate operator families, and only afterward decide what should be proven, simulated, fabricated, and measured.

**The story in one sentence:** EIS is moving from a published photonic-computing reference, through explicit mathematics and reproducible proof, toward a workload-defined Video VLPI architecture whose value must be demonstrated by complete-system evidence—not by analogy, simulation alone, or a successful compile.
