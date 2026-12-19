# EIS-CONDUCTOR-PIC101-PILOT-INTENT-001

**Status:** Proposed pilot specification; no PDK imported, no design generated, no simulation or fabrication authorized.  
**Purpose:** Exercise Conductor on a conventional student-level photonic integrated circuit, independent of Tian/KKA and independent of EIS application hypotheses.

## 1. Intent

Use a small, documented SiEPIC-EBeam-PDK example as a neutral PIC 101 workload. The initial candidate is a **simple Mach–Zehnder interferometer (MZI) test structure**: two input/output grating couplers, splitter/combiner, two routed arms, and a deliberately specified path-length difference. This is a familiar passive PIC with enough structure to test ports, connectivity, routing, hierarchy, layout generation, verification, and handoff without introducing active tuning or transformer assumptions.

The SiEPIC EBeam PDK repository documents KLayout support, PCells including directional couplers and ring resonators, and sample MZI/ring layouts. Its openEBL example repository documents automated generation, manufacturing DRC, functional verification, and layout artifacts. The PDK is an educational/reference open PDK; a specific process run, current foundry rules, and fabrication permission are not implied by this pilot.

## 2. Proposed source baseline

- PDK: SiEPIC/SiEPIC_EBeam_PDK, pinned to an exact commit before use.
- Tools: KLayout 0.29+ and compatible pinned SiEPIC-Tools / SiEPIC-EBeam-PDK packages, subject to reproducible installation testing.
- Example inspiration: SiEPIC openEBL-2024-10 simple MZI Python example; inspect license and dependencies before reuse. Prefer a fresh, minimal EIS-authored intent and generation script over copying an entire student submission.
- Layout format: OASIS as a generated artifact; retain source script, PDK/toolchain manifest, and hashes.
- Execution: headless/scripted CI is the target; GUI may be used only for optional visual inspection, not as an unrecorded source of design state.

## 3. Workload intent (architecture-neutral)

The design request should state only:
- passive single-mode optical path at the PDK's documented nominal wavelength and polarization convention;
- one input and one output optical interface (or explicitly declared test access topology);
- splitter and recombiner topology;
- two arms with declared nominal path-length difference;
- routing and bend constraints taken from the pinned PDK/rule deck;
- port names, directions, layer/datatype conventions, and hierarchy expectations;
- required verification outputs and artifact provenance.

Do not hardcode a performance claim. Optical spectrum, extinction ratio, insertion loss, phase response, fabrication tolerance, and thermal behavior are outside the first pilot unless a later separately reviewed model and evidence source are specified.

## 4. Conductor stage gates

| Gate | Input | Expected artifact/evidence | Acceptance boundary |
|---|---|---|---|
| P0 — intent intake | PIC 101 prose + parameter file | immutable IntentRecord, parsed requirements, source references | No geometry yet |
| P1 — abstraction | topology, ports, path constraints | architecture-neutral PIC graph and explicit assumptions | Graph consistency only |
| P2 — formal contract | PIC graph and requirements | Lean 4 types/predicates for port uniqueness, connectivity, component/edge compatibility, path-constraint bookkeeping | Prove only stated logical properties; no physical manufacturability claim |
| P3 — PDK binding | pinned PDK + component catalog | component mapping, rule/version manifest, unresolved mapping report | No silent substitution; unknown component/rule blocks |
| P4 — lowering | accepted graph + binding | deterministic KLayout layout script and OASIS | Reproducible generation and artifact hashes |
| P5 — physical-rule checks | OASIS + pinned rule deck | DRC report, tool logs, rule-deck digest | Reported DRC status only; DRC clean is not LVS |
| P6 — functional checks | OASIS + extracted netlist/ports | connectivity/functional verification report | Port/netlist consistency only |
| P7 — dossier | all accepted artifacts | signed/hash-bound evidence bundle, limitations, provenance | HOTL review required before any promotion |
 
## 5. First pilot success criteria

1. Intent is machine-readable and versioned.
2. Conductor can reject an underspecified or contradictory intent rather than inventing parameters.
3. Lean obligations are explicit, small, and independently checked.
4. PDK and toolchain versions are pinned by immutable digests.
5. Layout generation is deterministic or all nondeterministic inputs are recorded.
6. DRC and functional verification are separate evidence classes.
7. A deliberately injected defect is detected by the appropriate checker.
8. A missing tool/dependency yields INCONCLUSIVE, not a pass.
9. The final dossier distinguishes SOURCE_REPORTED, DERIVED, SIMULATED, and MEASURED; no simulation or measurement claim without the corresponding artifact.
10. HOTL approval is separate from machine verdict.

## 6. Suggested defect injections

- disconnected waveguide / missing connection;
- duplicate or missing port identifier;
- unsupported component or missing PCell;
- geometry violating one pinned rule;
- wrong layer/datatype;
- altered PDK digest after layout generation;
- non-deterministic generator input omitted from manifest;
- absent DRC or functional-verification dependency.

Each defect should produce a reason-coded REJECT when positively detected; unavailable tools or missing evidence produce INCONCLUSIVE.

## 7. Explicit non-goals

- Not Tian KKA, not a PTC, not an EIS photonic architecture validation.
- No inference workload, AI model, SoftMax, attention, or energy-efficiency claim.
- No paid FDTD or circuit simulation in the initial shake-down.
- No foundry submission, openEBL submission, fabrication, tape-out, procurement, or measurement.
- No production Conductor gate integration until the synthetic trust-boundary and MachineVerdict contracts are independently reviewed and qualified.
- No claim that a successful student example establishes EIS process design rules or commercial manufacturability.

## 8. Review gates before execution

Before running even the first PDK generation job:
1. Review the PDK and example repository licenses and pin exact commits.
2. Confirm the intended PDK's process description and DRC rule-deck scope.
3. Build a reproducible, isolated toolchain manifest and check headless operation.
4. Approve the PIC intent and its formal contract.
5. Keep generated artifacts in a dedicated pilot branch/repository area, not in production design or fab handoff paths.

## 9. Source references

- SiEPIC EBeam PDK: https://github.com/SiEPIC/SiEPIC_EBeam_PDK
- SiEPIC-Tools: https://github.com/SiEPIC/SiEPIC-Tools
- SiEPIC openEBL-2024-10: https://github.com/SiEPIC/openEBL-2024-10
- Simple MZI example: https://github.com/SiEPIC/openEBL-2024-10/blob/main/submissions/KLayout%20Python/EBeam_LukasChrostowski_MZI.py
- SiEPIC PDK installation notes: https://github-wiki-see.page/m/SiEPIC/SiEPIC_EBeam_PDK/wiki/Installation-instructions

These references are discovery inputs, not pinned dependencies or permission to submit a design.
