# EIS-PIC101-PORT-SEMANTICS-VERIFICATION-001

**Status:** PORT-SEMANTICS VERIFICATION PASS (PINNED SOURCE CONVENTION + STATIC GDS)  
**Scope:** Read-only source and GDS metadata correlation for the fixed TE adiabatic coupler cell.  
**Excluded:** No KLayout/SiEPIC runtime, PCell execution, layout instantiation, netlist extraction, DRC/LVS, compact-model execution, simulation, paid compute, foundry access, fabrication, or measurement.

## 1. Pinned artifacts

### EBeam PDK

- Repository: `SiEPIC/SiEPIC_EBeam_PDK`
- Commit: `363fbb52eefa8669100499ab531d3fe7befc4867`
- GDS: `klayout/EBeam/gds/EBeam/ebeam_adiabatic_te1550.gds`
- GDS Git blob SHA-1: `5c1e37b1951853f77f78a97135f7c28e4ce6c835`
- GDS byte count: 5,072
- Layer properties: `klayout/EBeam/EBeam.lyp`
- Layer-properties Git blob SHA-1: `fb9aea587da28c5cb8bab5a3f66b2c06e97483ea`
- Technology descriptor: `klayout/EBeam/EBeam.lyt`
- Technology descriptor Git blob SHA-1: `6b9a305ccbe333ef84c6b121991ce5f9273337be`

### SiEPIC-Tools conventions

- Repository: `SiEPIC/SiEPIC-Tools`
- Pinned commit recorded by the prior source audit: `2fe876ae8748289b48db628ae3ce6a3bd759de059`
- Relevant pinned source locations:
  - `klayout_dot_config/python/SiEPIC/core.py`
  - `klayout_dot_config/python/SiEPIC/extend.py`
  - `Documentation/Developers/Handbook.md`
- Pinned source search excerpts identify:
  - optical Pin as a two-point path whose vector indicates the direction out of the component;
  - `Pin.rotation = angle_vector(pts[1] - pts[0])`;
  - optical pin classification based on a path on the technology PinRec layer.
- The GitHub content fetch endpoint did not resolve the recorded SiEPIC-Tools commit in this inspection session. The pinned code-search excerpts are retained as source pointers, but their file blob SHA-1 values were not independently retrieved here. This is a provenance limitation, not a reason to substitute current-branch source.

## 2. Layer/type correlation

The pinned EBeam layer-properties file maps:

- `PinRec` to GDS layer 1, datatype 10;
- `DevRec` to GDS layer 68, datatype 0.

The GDS contains all four `opt1`..`opt4` text labels with texttype 10 on layer 1, and four corresponding short PATH elements on layer 1, datatype 10. Thus the four optical pin paths are on the PDK's PinRec layer. The DevRec boundary is on layer 68, datatype 0.

This is a static layer-map and shape observation. No SiEPIC parser or runtime was executed.

## 3. Port-direction derivation

SiEPIC's documented convention is that an optical pin path's vector gives the direction out of the component. The pinned core source excerpt defines the direction vector as:

`pts[1] - pts[0]`

The two-point GDS PATH coordinate order was extracted directly from the file:

| Pin | First point (DBU) | Second point (DBU) | Vector | Outward direction |
|---|---:|---:|---:|---|
| opt1 | (150, 1500) | (50, 1500) | (−100, 0) | −X |
| opt2 | (150, −1500) | (50, −1500) | (−100, 0) | −X |
| opt3 | (195850, 1500) | (195950, 1500) | (+100, 0) | +X |
| opt4 | (195850, −1500) | (195950, −1500) | (+100, 0) | +X |

Therefore:

- `opt1`: left/top port, outward normal −X.
- `opt2`: left/bottom port, outward normal −X.
- `opt3`: right/top port, outward normal +X.
- `opt4`: right/bottom port, outward normal +X.

The labels and coordinates are consistent with two optical ports on each side of a four-port 2×2 coupler.

**Important:** SiEPIC's path direction is a geometric connectivity direction out of the component. It is not an optical signal-flow designation. The component metadata does not establish intrinsic `input` versus `output` roles. A connected circuit determines signal-flow roles. Do not label `opt1/opt2` as inputs or `opt3/opt4` as outputs as an intrinsic component property.

## 4. PIC101 abstract mapping

For the abstract PIC101 graph, the defensible port grouping is:

- left-side pair: `opt1`, `opt2`;
- right-side pair: `opt3`, `opt4`;
- upper/lower ordering: `opt1/opt3` are upper; `opt2/opt4` are lower.

This supplies a four-port geometric interface for a candidate 2×2 coupler. It does not by itself determine which side is used as the driven side in a particular splitter or recombiner instance. That is an instance-level circuit connection choice.

## 5. Gate decision

**Gate 3A — fixed GDS metadata extraction: PASS (limited).**

**Gate 3B — optical pin type, port labels, geometric grouping, and outward direction convention: PASS (limited to the cited PDK/SiEPIC metadata contract).**

**Gate 3C — PIC101 instance-level connection, orientation, and full physical PDK qualification: NOT ACCEPTED / DEFERRED.**

The `ebeam_adiabatic_te1550` cell is now a source-correlated four-optical-port candidate with two ports on each side. It is not a qualified PIC101 splitter/recombiner implementation.

## 6. Unresolved properties

Still unverified:

- optical scattering matrix and coupling ratio;
- TE modal behavior over wavelength and process variation;
- insertion loss, excess loss, return loss, bandwidth and phase response;
- exact optical port mode/normalization and compact-model equivalence;
- layout-to-netlist extraction and graph equivalence;
- DRC/LVS and process compatibility.

The `3dB` component name and documentation description are not treated as a measured or independently reproduced 3-dB result.

## 7. Next gate

The next design-only step is an explicit PIC101 instance-port mapping table for the splitter and recombiner, including instance transforms, abstract edge endpoints, pin names, and connection direction. Check the mapping against the Lean graph contract and JSON intent without generating a layout.

If the design later requires KLayout instantiation, PCell execution, DRC/LVS, or simulation, stop and request a separate explicit gate authorization first.

## 8. Evidence boundary

This is a read-only metadata and source-convention correlation. It is not optical-performance evidence, PDK qualification, DRC/LVS, manufacturability assessment, foundry acceptance, fabrication authorization, or measurement.
