# EIS PDK Discovery Agent 001 — Contract v0.1

**Status:** experimental public-source discovery milestone. Target: triangulate public SOI PDK evidence against Tian/CUMEC CSiP-180AL data supplied through an authorized NDA workflow.

## Triangulation and evidence discipline
1. Target: Tian paper, supplementary information, author-provided data and CUMEC/foundry PDK/design rules.
2. Comparators: CORNERSTONE (UK), SiEPIC EBeam/openEBL and later public SOI platforms.
3. Independent context: papers, process-control/metrology records and reproducible measurements.
Every extracted field retains source identity, revision/hash, exact file/key/page locator, units, conditions, geometry, mode, wavelength, temperature, measurement/simulation status, uncertainty, license and applicability. Conflicts remain explicit.

## NDA boundary
- Public CI fetches public repositories only. No NDA source is fetched by this job.
- NDA documents, process decks, GDS, cross-sections and material tables must stay in an access-controlled private environment with audit trail and authorized personnel.
- Do not commit NDA content, upload it to public Actions artifacts/logs, or publish derived confidential values without written permission.
- Public exports may contain only cleared information; confidential sources can be represented by redacted identifiers and approved derived comparisons.

## Current executable capability
- Fetch exact pinned Git commits and verify checkout identity.
- Inventory license files and YAML/JSON files.
- Extract key-name candidate fields with source file SHA256 and key path.
- Label all values `SOURCE_REPORTED_CANDIDATE` and `COMPARATOR_ONLY_PENDING_REVIEW`.
- Hard-disable promotion into Tian target parameters.

## Coupled VLPI–VLSI co-design
Represent both search spaces in one candidate. Photonic variables: topology, waveguide cross-section/width/etch, bend radius, MMI geometry, splitter/combiner response, phase-shifter geometry, path lengths, wavelength/mode and calibration degrees of freedom.
Electrical variables: driver architecture, voltage/current, DAC resolution/update rate, heater resistance/power, pad/bump topology, metal layers/widths, routing, parasitics, shared returns, sensing/ADC, control logic, calibration memory and scheduling.
Coupled variables: thermal resistance/capacitance, heater coupling, optical/electrical crosstalk, package/IO, process variation, yield, area and power delivery.
Use multi-objective optimization: energy per useful operation, sustained throughput, latency, precision/error, die area, control/thermal overhead, robustness, calibration burden, yield and manufacturability. Report Pareto fronts; do not invent scalar weights. Enforce foundry rules, electrical reliability, optical tolerances, thermal limits, package interfaces and area/power budgets. Unknown constraints remain blocking or explicit assumptions.

## F2 acceptance
1. Pinned public sources fetch and verify.
2. Inventory and candidate report are reproducible.
3. Every candidate has repository, commit, file, file hash and key path.
4. Tests establish no comparator candidate enters the Tian target register.
5. Failed applicability checks are findings, not silently repaired.
6. Source-backed Tian waveguide model remains disabled until complete applicable parameters are reviewed.
7. No paid solver or FlexCredits.

## Explicit non-claims
The agent does not yet validate all vendor schemas, prove physical correctness, qualify a foundry process, perform EM simulation, optimize a chip or establish measured energy efficiency. Its first milestone is traceable discovery.\n## F2 public-ingestion acceptance extension (v0.2)\n\nThe generated report acceptance test now verifies:\n- Every catalog source appears at the exact pinned repository URL and 40-character commit.\n- Candidate inventory is non-empty and each field carries source ID, repository, commit, file, SHA256, key path, evidence class and comparator-only applicability.\n- Every candidate has `target_process_assignment: null`.\n- Every candidate has a Tian comparison status; the status histogram accounts for every candidate.\n- The report explicitly states no comparator promotion and no NDA source access.\n- Parse errors, if any, are counted and surfaced rather than silently dropped.\n\nCI acceptance is a reproducible public-source inventory and honest comparison report. It is not a requirement that open-PDK values match Tian. A mismatch, absent field, incompatible unit or unresolvable source is a valid engineering result.\n\nLatest agent limitation: field discovery remains key-name heuristic. Semantic mapping, source applicability, process normalization, PCell/compact-model semantics and NDA evidence ingestion remain later milestones.\n