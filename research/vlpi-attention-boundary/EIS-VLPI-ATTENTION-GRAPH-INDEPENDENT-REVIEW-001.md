# EIS-VLPI-ATTENTION-GRAPH-INDEPENDENT-REVIEW-001

Version: 0.1.0  
Review target: PR #175, head `691e5d2a68e6f398c280b7be00682cd30b18a3ec`  
Review scope: topology mapping and evidence semantics only  
Disposition: **CHANGES_REQUIRED — DO NOT USE CHANNEL COUNTS IN FEASIBLE-VOLUME ENERGY EQUATIONS YET**

## 1. Executive finding

PR #175 is directionally correct to preserve unknown power values and withhold energy-per-accepted-result. However, the source-pinned fixture currently conflates optical signal-stream counts with electrical-to-optical conversion channel counts, and it treats an incompletely described intermediate path as a derived zero.

The current fixture is not yet a source-validated electrical boundary graph. It is a partial optical signal-flow sketch for one KKA interference primitive.

## 2. Source basis

Primary source: Ye Tian et al., “Photonic transformer chip: interference is all you need,” *PhotoniX* 6, article 45 (2025), DOI 10.1186/s43074-025-00182-7.

Reviewed source passages:
- “Principle and hardware architecture,” Fig. 1d: externally coupled light is split; the left portion is split into M paths and modulated separately to generate A_i(t); the right portion is modulated as B(t), then broadcast to M ports; the time-integrated Re(A_i(t)B_i*(t)) signals produce outputs.
- “Chip fabrication and package”: 11 MZI cells; each MZI has one external and two internal thermal phase shifters; output light is coupled out via grating-coupler pairs and balanced photon detection (BPD) is described.
- “Experimental measurements”: C-band tunable laser; multi-channel voltage source drives phase shifters to generate time-varying input and weight signals; output signals are balanced-detected by a multi-channel optical power meter coupled with grating-coupler pairs.
- “System setup for high-speed processing”: a LiNbO3 modulator is used to modulate light at 5 Gbaud; the modulated light is injected into the PTC and broadcast to all A_i and B_i ports; output is converted by a photoelectric conversion module (photodiode) and observed on an oscilloscope.

These passages describe different operating/measurement configurations. They must not be collapsed into one E/O channel count.

## 3. Findings

### F-01 — HIGH: optical streams are not E/O conversion channels

Current fixture:
- `n_eo_input = 11`
- unit: “modulated optical input streams”
- interpretation: “eleven E/O modulation inputs”

The source describes ten A_i optical field streams and one B optical field stream, with B broadcast to M ports. This establishes an optical signal-flow count, not by itself the number of independent electrical drivers, DACs, LiNbO3 modulators, or electrical-to-optical conversion channels at the system boundary.

The high-speed setup explicitly uses a LiNbO3 modulator whose output is broadcast to all A_i and B_i ports. The bench measurement setup instead uses a voltage source and MZI thermal phase shifters to generate the time-varying signals. Thus, depending on which configuration is modeled, the E/O front end differs materially.

**Required correction:** split the count into distinct typed quantities:
- `n_optical_signal_streams_A` (M)
- `n_optical_signal_streams_B` (1 before broadcast; M branch destinations)
- `n_eo_modulator_devices` (configuration-specific; UNKNOWN unless explicitly counted)
- `n_eo_electrical_drive_channels` (configuration-specific; UNKNOWN unless pinned)
- `n_optical_broadcast_destinations_B` (M)
- configuration identifier: `FIG1D_CONCEPTUAL`, `BENCH_PHASE_SHIFTER_MEASUREMENT`, or `HIGH_SPEED_LINBO3_MODULATOR`

Do not label 11 as 11 E/O conversion channels. Keep the 11 optical streams as a separately named DERIVED topology count.

### F-02 — HIGH: zero intermediate O/E-to-E/O events is not established

Current fixture assigns `n_mid_oe_eo = 0` because no intermediate conversion hop is described in the single-block paper passage.

Absence of a described hop in a paper section is not affirmative evidence that the full implementation has zero such events. The paper's full KKA path sequentially calculates Q, K, V, Qᵀ ◻ K, and (Qᵀ ◻ K) ◻ V, and describes feeding elements sequentially to the PTC and summing balanced-detected outputs. A single interference primitive does not establish the conversion boundary across the entire attention computation.

**Required correction:** for the primitive-only graph, use a scope-specific field such as `intermediate_conversion_path_status = NOT_SHOWN_IN_SOURCE`; do not encode a numerical zero. For a complete KKA attention-block graph, keep intermediate O/E and E/O counts UNKNOWN until the complete execution schedule and dataflow are mapped. A zero is allowed only after every inter-stage edge is explicitly traced and shown to remain optical.

### F-03 — HIGH: primitive scope is mislabeled as an attention-block scope

Current `boundary_scope` says “one attention block from electrical input to electrical output,” but the source-pinned counts describe one 10x1 interference primitive. The complete KKA attention flow includes several sequential optical operations and head-wise processing.

**Required correction:** distinguish:
1. `INTERFERENCE_PRIMITIVE` — one A_i/B_i interference and time-integration stage;
2. `KKA_ATTENTION_BLOCK` — full Q/K/V formation, Qᵀ ◻ K, application to V, head partitioning/recombination, and all required intermediate dataflow;
3. `SYSTEM_BOUNDARY` — source input through final electrical output including drivers, laser, modulators, detectors, control, thermal stabilization and data movement.

Do not compare a primitive-level KKA graph with a complete conventional attention block.

### F-04 — MEDIUM: output-channel count needs detector topology semantics

The `n_oe_output=10` count is a plausible logical output count for M=10, but the source describes balanced photon detection using grating-coupler pairs and a multi-channel optical power meter; high-speed testing uses a photoelectric conversion module/photodiode.

**Required correction:** distinguish logical differential output channels, optical output ports, grating-coupler pairs, photodiode elements, receiver channels, and downstream ADC/oscilloscope channels. Keep physical detector/receiver multiplicity UNKNOWN unless the figure or methods explicitly enumerate it. Ten logical outputs must not silently become ten physical photodiodes or ten complete O/E chains.

### F-05 — MEDIUM: `io_symmetry_checked` is a misleading assertion

The implementation validates exact power-category key sets, then sets `io_symmetry_checked` by checking only whether `p_eo_w` and `p_oe_w` exist in both dictionaries. Since exact key-set validation has already passed, this flag is effectively guaranteed true. It does not establish matched system boundaries, matched channel definitions, or symmetric accounting.

**Required correction:** rename this to `required_power_categories_present`. Add separate, explicit checks for:
- same input/output system-boundary definitions;
- input and output functional endpoints;
- included/excluded laser, driver, modulator, detector, TIA, ADC, thermal and control subsystems;
- configuration-specific conversion devices and channel counts;
- no omitted or double-counted stage.

Until those checks exist, set `boundary_equivalence_status = NOT_ASSESSED`.

### F-06 — MEDIUM: CI provenance flag is caller asserted

The CLI option `--executed-in-ci` lets any caller set `executed_in_ci=true`. This records an invocation flag, not authenticated CI provenance.

**Required correction:** rename to `ci_execution_requested` or omit it from the artifact. Have the GitHub Actions workflow produce a separate run receipt containing workflow/run/commit identifiers and artifact digest. The Python program itself must not self-attest that it ran in CI.

### F-07 — LOW: evidence validator needs stronger typed constraints

Current validation requires a source_pin for every known value, but it does not require a derivation for DERIVED values, does not enforce non-empty quality-gate rationale, and uses generic floating-point values for integer counts and physical power values.

**Required correction:** validate DERIVED values require a derivation; enforce integer types for counts; reject NaN/infinity; require finite nonnegative power and time; require explicit source location identifiers; and use separate typed fields for topology counts and physical quantities.

## 4. What passes review

- UNKNOWN values are represented as null rather than numeric zero.
- Unknown energy terms prevent total power and energy-per-accepted-result calculation.
- Energy-per-accepted-result is withheld unless the quality gate is PASS and accepted-results count is positive.
- The fixture does not equate SoftMax omission with absence of nonlinearity.
- The conventional self-attention graph is not fabricated; it remains unmapped.
- The source register correctly warns against using projected 512x512 efficiency as a prototype measurement.
- The combined sweep does not inject unknown boundary costs into the legacy feasible-volume ratios.

## 5. Required graph revision before energy modeling

Create two distinct KKA graph fixtures from the same primary paper:
- `tian_ptc_interference_primitive.json`
- `tian_ptc_kka_attention_flow.json`

Also create a configuration register distinguishing the conceptual Fig. 1d modulation arrangement, the phase-shifter/voltage-source measurement setup, and the LiNbO3 high-speed test setup.

For each graph, enumerate typed nodes and directed edges. Each edge must state signal domain (electrical, optical, or mixed), representation (amplitude, phase, intensity, detected electrical), and whether an E/O or O/E conversion is explicitly evidenced. Unknown edges remain UNKNOWN; they are not inferred as zero.

The conventional baseline must be a complete, matched attention-block graph before any ratio or feasible-volume comparison is admitted.

## 6. Review disposition

**CHANGES_REQUIRED.** PR #175 is valuable as an evidence-aware accounting scaffold, but its current `11 E/O inputs`, `10 O/E outputs`, and `0 intermediate O/E-to-E/O` must not be used as electrical conversion counts in the feasible-volume equations.

This review is a source-based independent engineering review, not foundry validation, physical measurement, formal proof, or EIS acceptance. PR #175 remains draft/unmerged.