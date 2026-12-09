# Tian PTC source audit — EIS-TIAN-PTC-PCELL-001

**Audit status:** source review completed for the main article and its 38-page Supporting Information. This audit updates the evidence boundary; it does not claim a physical layout reconstruction.

## Primary sources

1. Tian et al., “Photonic transformer chip: interference is all you need,” *PhotoniX* 6, 45 (2025), DOI: https://doi.org/10.1186/s43074-025-00182-7.
2. Supporting Information, Springer Nature: https://static-content.springer.com/esm/art:10.1186%2Fs43074-025-00182-7/MediaObjects/43074_2025_182_MOESM1_ESM.pdf.

## Confirmed source-reported facts

| Item | Source-reported evidence | Evidence boundary |
|---|---|---|
| Platform | SOI waveguide cross-section 450 nm × 220 nm | Does not establish a foundry layer map or PDK |
| Array | 11 MZIs, 33 phase shifters | Confirms device/control counts, not GDS placement |
| MZI controls | One external and two internal phase shifters per MZI | Exact heater offsets and routing remain unknown |
| Optical channels | Ten output channels; shared B-side operand is broadcast to the A-side channels | Functional architecture, not full chip port coordinates |
| MMI | One 1×2 and one 2×2 MMI used as 50:50 splitter/combiner | Exact MMI geometry is not specified in the source text reviewed |
| Heaters | TiN, 200 µm × 2 µm × 120 nm; 12 Ω/sq reported in main article | Heater geometry and layer mapping not reconstructed |
| Electrical traces | 15 µm trace width reported | Pad layout, ground routing, and metal stack not reconstructed |
| Thermal condition | 25 ± 0.2 °C during experimental measurements | Experimental condition, not a PDK design rule |

## What the supporting information adds

- SI-1 describes the computing core as an MMI, 1×N split tree, MZI, MMI and balanced photodetection path. It reports 11 MZIs / 33 phase shifters and describes ten output ports.
- SI-3 reports measured heater resistance around 1 kΩ and typical thermal phase-shift efficiency around 20 mW. These are additional measured/characterized quantities, not layout dimensions.
- SI-4 discusses calibration and thermal crosstalk. Its fitting parameters are characterization data and must not be mistaken for geometric design rules.

## Explicitly unresolved

- MMI body dimensions, access widths, taper lengths, gaps, and exact internal geometry.
- Exact waveguide route, bend radii, arm lengths, and optical port coordinates.
- Physical location and orientation of EPS / IPS-1 / IPS-2 and heater-to-waveguide offsets.
- Heater, contact, pad, ground, and metal-layer geometry.
- Foundry layer map, design rules, and process corners.
- Complete routed 10×1 chip interconnect graph and port map.

## Engineering disposition

1. Preserve the current generic-PDK PCell as a **research scaffold**.
2. Keep the 450 nm width as a derived parameter from the reported 450 nm core width; do not call the generic PDK layer assignment a foundry mapping.
3. Keep heater polygons and electrical routing out of GDS until authoritative placement and layer evidence exists.
4. Do not create guessed MMI dimensions or infer a full netlist from the functional block diagram.
5. Next implementation gate: add structural CI checks for the 10-channel / 11-MZI logical topology and validate connectivity only when a source-grounded port map exists.
6. Keep FDTD, cloud execution, FlexCredits, and foundry qualification outside this gate.

## Acceptance conclusion

**Source audit: PASS for the documented logical architecture and known material/device parameters.**

**Physical reconstruction: NOT ACCEPTED / INCOMPLETE.** The source package reviewed does not establish enough exact geometry to claim a dimensionally faithful Tian PTC GDS.
