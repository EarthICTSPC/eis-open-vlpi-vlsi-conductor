# EIS-OPTICAL-CONNECTIVITY-EQUIVALENCE-001

**Status:** Discovery gate implemented; logical-to-physical equivalence is intentionally BLOCKED pending physical endpoint identity.

## Purpose

Determine whether the current generic gdsfactory MZI GDS exposes enough independently inspectable physical information to compare its optical connectivity with the eight declared Lean logical edges.

This is a discovery/diagnostic milestone, not a connectivity pass. A green CI result means the diagnostic accurately identified available evidence and blockers; it does not mean optical connectivity equivalence passed.

## Known starting evidence

The preceding KLayout report for candidate `EIS-GENERIC-MZI-CANDIDATE-001` records 7 cells, 1 layer, and 6 shapes. The current KLayout inspector did not extract text labels, port locations, or hierarchy connectivity. The gdsfactory candidate builder records only a port count (7), not named physical port coordinates in a separately verifiable mapping artifact.

The Lean fixture declares 8 directed logical edges among `$top`, `splitter`, `upper_arm`, `lower_arm`, `phase_shifter`, and `combiner`. A count of top-level GDS ports cannot establish those internal endpoint identities.

## Diagnostic gate

- Reopen the exact GDS in KLayout.
- Enumerate all cells, instances, layers, shapes, and text labels.
- Record physical endpoint labels found in the GDS; do not infer labels from geometry.
- Compare available physical labels against the required logical endpoint set.
- Emit `BLOCKED_INSUFFICIENT_PHYSICAL_ENDPOINT_IDENTITY` unless an explicit endpoint mapping is supplied and independently supported.
- CI validates the diagnostic report and its GDS hash. It must not label this outcome as connectivity equivalence.

## Required next engineering change

If the current monolithic MZI GDS lacks internal endpoint identity, replace or augment the candidate representation with explicitly instantiated splitter, upper arm, lower arm, phase shifter, and combiner components. Export stable endpoint labels/ports into GDS, with a separate mapping manifest linking each logical endpoint to a physical label and location. Then independently verify label existence, endpoint-to-geometry attachment, connected components, and exact eight-edge graph equality.

## Claim boundaries

No optical-performance simulation, DRC/LVS, bend-radius/spacing qualification, Tian reconstruction, foundry qualification, PhotonForge comparison, cloud solver, paid service, or FlexCredits use.


## Decomposed candidate implementation

The follow-on candidate is built by `build_decomposed_mzi.py` as five explicit child cells: splitter, upper arm, lower arm, phase-shifter placeholder, and combiner. It places 16 stable GDS text labels corresponding to the 16 logical endpoint identities and creates eight optical-layer geometric links.

`physical_endpoint_mapping.json` declares the exact eight expected directed edges. `verify_connectivity_klayout.py` independently reads the GDS, extracts labels from the label layer, merges the optical geometry region, and checks that both endpoint labels for every expected edge lie on the same merged optical region. Missing labels or disconnected geometry fail the KLayout step. The Python report test then checks the eight-edge result and the GDS hash.

**Important model boundary:** the splitter/combiner bodies and phase-shifter body are geometric placeholders. This gate checks explicit endpoint identity and geometric continuity only. It does not validate MMI optical behavior, phase shifting, optical performance, or foundry rules. A green CI result must be reported as geometric connectivity evidence, not optical-device qualification.
