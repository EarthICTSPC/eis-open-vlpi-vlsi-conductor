# EIS-VLPI-ATTENTION-GRAPH-INDEPENDENT-REVIEW-001 v0.1.0

**Review target:** PR #175, head `691e5d2a68e6f398c280b7be00682cd30b18a3ec`  
**Disposition:** CHANGES_REQUIRED before any channel count is admitted to energy equations.

## Source basis

Ye Tian et al., “Photonic transformer chip: interference is all you need,” *PhotoniX* 6, article 45 (2025), DOI 10.1186/s43074-025-00182-7.

Reviewed passages: “Principle and hardware architecture” (Fig. 1d); “Chip fabrication and package”; “Experimental measurements”; “System setup for high-speed processing”; description of full KKA sequence Q, K, V, Qᵀ ◻ K and (Qᵀ ◻ K) ◻ V.

## Findings

### F-01 — HIGH: optical streams are not E/O conversion channels

PR #175 sets `n_eo_input=11` and interprets the ten A_i streams plus one B stream as eleven E/O modulation inputs. Fig. 1d supports a count of eleven optical signal streams before B broadcast, not eleven independent electrical drivers, DACs or E/O modulator devices.

The source describes materially different configurations:
- Fig. 1d conceptual flow: M separately modulated A_i paths plus one B(t) path broadcast to M ports.
- Bench measurement: a multi-channel voltage source drives MZI thermal phase shifters to generate time-varying input and weight signals.
- High-speed setup: one LiNbO3 modulator generates a modulated optical signal that is injected and broadcast to A_i and B_i ports.

**Required:** split optical stream counts, B broadcast destinations, E/O modulator device count, and electrical drive channel count. Keep hardware counts configuration-specific and UNKNOWN unless the source explicitly enumerates them. Do not use 11 as an E/O channel count.

### F-02 — HIGH: intermediate O/E-to-E/O zero is not established

The fixture assigns `n_mid_oe_eo=0` because no intermediate conversion hop is described in the single-primitive passage. Absence of description is not evidence of zero conversion across the complete KKA attention flow. The paper describes sequential Q/K/V, Qᵀ ◻ K and (Qᵀ ◻ K) ◻ V operations, including sequential feeding and balanced-detected summation.

**Required:** replace the numeric zero with a scope-specific status such as `NOT_SHOWN_IN_SOURCE` for the primitive. For the full attention block, keep intermediate conversion counts UNKNOWN until all inter-stage edges are traced. Zero is allowed only after an explicit complete optical dataflow trace.

### F-03 — HIGH: primitive graph is mislabeled as a complete attention block

The fixture boundary scope says “one attention block,” while the pinned counts describe one interference primitive. The full KKA flow includes Q/K/V formation, Qᵀ ◻ K, application to V, head partitioning and recombination.

**Required:** separate `INTERFERENCE_PRIMITIVE`, `KKA_ATTENTION_BLOCK`, and `SYSTEM_BOUNDARY` graphs. Do not compare a primitive to a complete conventional attention block.

### F-04 — MEDIUM: logical output channels are not physical detector counts

Ten logical outputs is plausible for M=10, but the paper describes balanced detection using grating-coupler pairs and a multi-channel optical power meter; high-speed evaluation uses a photodiode conversion module.

**Required:** distinguish logical differential output channels, optical output ports, grating-coupler pairs, photodiode elements, receiver channels and ADC/oscilloscope channels. Do not infer physical detector multiplicity from ten logical outputs.

### F-05 — MEDIUM: `io_symmetry_checked` overstates its test

After exact energy-key validation, the code sets this flag by checking only whether E/O and O/E keys exist. It does not establish matched system boundaries, endpoints, channel semantics or included/excluded hardware.

**Required:** rename to `required_power_categories_present`; separately validate boundary endpoints and included subsystems (laser, drivers, modulators, detectors, TIA, ADC, thermal and control). Until then use `boundary_equivalence_status=NOT_ASSESSED`.

### F-06 — MEDIUM: CI execution provenance is caller-asserted

The `--executed-in-ci` argument allows any caller to set `executed_in_ci=true`. This is not authenticated CI provenance.

**Required:** rename to `ci_execution_requested` or remove. Produce a separate workflow receipt containing run ID, commit SHA and artifact digest.

### F-07 — LOW: strengthen evidence typing

Require derivation text for DERIVED values; integer types for counts; finite values (reject NaN/infinity); and finite nonnegative time/power. Separate topology counts from physical electrical quantities.

## What passes

- UNKNOWN values remain null.
- Unknown energy prevents total power and energy/result calculation.
- Quality gate blocks energy/result unless PASS and accepted-result count is positive.
- SoftMax omission is not equated with absence of nonlinearity.
- Conventional reference is not fabricated.
- Projected scaling is distinguished from prototype measurement.
- Unknown costs are not injected into the legacy sweep.

## Required next graph artifacts

Create:
- `tian_ptc_interference_primitive.json`
- `tian_ptc_kka_attention_flow.json`
- configuration register for conceptual Fig. 1d, bench phase-shifter measurement, and LiNbO3 high-speed setup.

Represent typed nodes and directed edges. Each edge must identify signal domain (electrical/optical/mixed), representation (amplitude/phase/intensity/detected electrical), and whether E/O or O/E conversion is explicitly evidenced. Unknown edges remain UNKNOWN, not zero.

The conventional baseline must be a complete, matched attention-block graph before energy comparison.

## Disposition

**CHANGES_REQUIRED.** PR #175 is a useful evidence-aware accounting scaffold, but its current `11 E/O inputs`, `10 O/E outputs`, and `0 intermediate O/E-to-E/O` must not be used as electrical conversion counts in feasible-volume equations.

This is a source-based independent review, not physical measurement, foundry validation, formal proof or EIS acceptance. PR #175 remains draft/unmerged.
