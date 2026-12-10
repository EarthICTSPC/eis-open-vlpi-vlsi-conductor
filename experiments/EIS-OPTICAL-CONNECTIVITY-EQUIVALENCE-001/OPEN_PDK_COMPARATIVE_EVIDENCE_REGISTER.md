# Open-PDK Comparative Evidence Register

**Record:** EIS-OPEN-PDK-COMPARATIVE-EVIDENCE-001  
**Revision:** 0.1  
**Status:** INITIAL_PUBLIC_SOURCE_AUDIT

## Governing rule
These records are comparators, not Tian PDK parameters. A value may be numerically useful and still be inapplicable to CUMEC CSiP-180AL. Preserve source, exact locator, process identity, wavelength, polarization, geometry, evidence class and license. Never promote comparator values into the Tian target register.

## Candidate public sources

### 1. CORNERSTONE / University of Southampton (UK)
- Open PDK repository: https://github.com/cornerstone-uos/cornerstone-pdk
- Packaged PDK documentation: https://gdsfactory.github.io/cspdk/
- Official platform data: https://cornerstone.sotonfab.co.uk/mpw/technology-platforms/
- Public component library: https://cornerstone.sotonfab.co.uk/wp-content/uploads/2023/07/CORNERSTONE-SOI-Standard-Components-Library-Mar-2023.pdf

Publicly documented facts:
- The PDK exposes separate process variants, including 220 nm SOI (cspdk.si220), 340 nm SOI and materially different platforms.
- Its repository structure includes process overview, layer stack/material refractive-index data, cross-section definitions, example GDS and component metadata. This is a useful model for an EIS machine-readable PDK evidence package.
- The official 220 nm SOI platform page lists Si etch depths of 70, 120 and 220 nm; TE single-mode performance at 1.55 µm; rib propagation loss below 3 dB/cm and strip propagation loss below 4 dB/cm.
- These are CORNERSTONE values, not CUMEC/Tian values. Public performance limits are not a substitute for wavelength-resolved complex effective-index data or a complete cross-section.

Evidence classification:
- Process architecture / etch menu: SOURCE_REPORTED, comparator only.
- Propagation-loss limits: SOURCE_REPORTED, comparator only; not a measured value for a specific EIS geometry.
- Effective index, group index, sidewall roughness, exact cross-section dimensions and uncertainties: UNKNOWN until extracted from a versioned process-specific source.

### 2. SiEPIC EBeam PDK / openEBL
- PDK repository: https://github.com/SiEPIC/SiEPIC_EBeam_PDK
- openEBL process record: https://github.com/SiEPIC/openEBL-2026-05

Publicly documented facts:
- The SiEPIC EBeam repository provides a PDK/library for layout, verification and circuit simulation, including PCells, GDS library, scripts and fabrication documentation.
- The openEBL 2026-05 process description reports a 220 nm SOI wafer, a single full etch using negative resist (HSQ), and oxide cladding; the process record identifies Applied Nanotools as fabricator.
- This is a distinct fabrication flow from CORNERSTONE and must remain a separate process identity.
- The public process summary does not establish a Tian-compatible cross-section or wavelength-dependent optical constants.

Evidence classification:
- 220 nm SOI / full etch / oxide cladding: SOURCE_REPORTED, openEBL process comparator only.
- Tian applicability: UNKNOWN / not established.
- Optical parameters not specified in the cited process summary: UNKNOWN.

## Initial comparison conclusions
1. CORNERSTONE is the strongest first comparator because its public PDK documentation spans process variants, cross-sections, materials, components and circuit models.
2. SiEPIC EBeam/openEBL is a useful independent 220 nm SOI comparator, but its full-etch process identity must not be conflated with CORNERSTONE's multi-etch SOI offering or Tian's CSiP-180AL.
3. A nominally similar 220 nm silicon layer does not make two PDKs equivalent. Etch depth, slab geometry, BOX/cladding, sidewall profile, lithography, thermal stack, wavelength, polarization and foundry calibration matter.
4. Do not choose a best parameter by copying a public PDK. Candidate optimization requires a stated target process, design rules, objective function and validated optical model.

## Next source-acquisition actions
1. Pin exact repository commit/tag and license for every public PDK snapshot used.
2. Extract CORNERSTONE si220 layer stack, material tables, cross-sections, GDS examples, component models and measurement provenance.
3. Extract SiEPIC EBeam process files and distinguish explicit geometry/material fields from layout/model assumptions.
4. Seek Tian/CUMEC supplementary data, author-provided process information or foundry-approved PDK documentation for CSiP-180AL.
5. Keep a field-level applicability matrix: Tian_applicable, comparator_only, unknown or conflicting.
6. Enable the source-backed Tian waveguide transfer model only when a Tian-applicable parameter set exists.

## Proposed AI discovery agent
The agent should discover candidate public PDK repositories and primary documentation; pin source revisions and preserve raw source files or immutable URLs/hashes; parse YAML/JSON/XML/CSV and documentation tables into a normalized schema; attach exact source locators and units to every field; classify evidence and process identity; detect conflicts; compare geometries and process stacks without silently normalizing differences; propose candidate ranges and targeted experiments; and produce a reviewable report plus machine-readable diff.

The agent must never write inferred values into the Tian target register automatically. Its first success criterion is traceable discovery, not a green optical simulation. A failed applicability test is a useful result.

