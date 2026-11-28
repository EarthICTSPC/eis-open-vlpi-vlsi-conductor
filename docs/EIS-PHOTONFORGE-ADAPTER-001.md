# EIS-PHOTONFORGE-ADAPTER-001 — Direct Graph Adapter Contract

**Status:** Provisional adapter contract; based on observed PhotonForge 1.5.1 notebook probes  
**Work branch:** `eis-pf-lowering-001`  
**Evidence:** PROBE-004, PROBE-008, PROBE-009 (user-run FlexCompute notebook outputs)  
**Scope:** deterministic Python lowering of a small EIS semantic graph into a PhotonForge component graph

## 1. Decision

Use the explicit PhotonForge graph API as the verified construction path:

1. Construct child `Component` objects and their actual `Port` objects.
2. Attach the selected component model with `add_model()`.
3. Create `Reference` objects and add them to the parent `Component`.
4. Add internal virtual edges with `Component.add_virtual_connection(reference_a, port_a, reference_b, port_b)`.
5. Expose only declared external ports with `Component.add_port(reference[port], external_name)`.
6. Extract with `get_netlist(include_virtual_connections=True)`.

Do not use `component_from_netlist()` as the production lowering path until a future regression test demonstrates semantic equivalence. PROBE-009 showed it did not preserve the tested virtual edge or requested external-port mapping.

## 2. Evidence and limits

| Probe | Result | What it establishes |
|---|---|---|
| PROBE-004 | PASS | Child component ports/model, parent reference, and automatic reference-port exposure |
| PROBE-008 | PASS | Direct two-reference virtual connection; four explicit external ports; edge survives port exposure |
| PROBE-009 | Direct PASS; constructor FAIL | Normalized direct graph matches expected semantics; constructor path does not |

PROBE-009 direct graph contained the virtual edge:
`EIS_SPLITTER_A_009.out1 ↔ EIS_SPLITTER_B_009.in`
and external ports `A_IN`, `A_OUT`, `B_OUT`, `B_AUX`.

The constructor output contained zero virtual connections and a different set of external port mappings. This is an observed failure for this fixture, not a general claim that every constructor input fails or that PhotonForge has a confirmed product defect.

**Not established:** optical response, model correctness, waveguide routing, physical connectivity, SOI geometry, foundry PDK compatibility, EM verification, Tian SI-1 agreement, or fabrication readiness. Virtual connections are schematic graph relationships, not physical waveguides.

## 3. Lowering contract

The test fixture uses a deliberately small, versioned Python mapping named `EIS-PF-IR-TEST-001`. It is a test fixture, **not** the canonical EIS IR schema and does not supersede Lean authority.

Required semantic fields:

- `ir_id`: fixture identifier.
- `nodes`: unique node IDs, component kind, and placement origin.
- `edges`: unique endpoint pairs referring to node IDs and child-port names.
- `external_ports`: unique public names mapped to node IDs and child-port names.

Lowering must reject unknown node IDs, duplicate node IDs, duplicate external names, unsupported component kinds, missing ports, and invalid/self edges before accepting the graph.

Node IDs are EIS semantic identities. PhotonForge instance indices are implementation details and must never be persisted as EIS identities.

## 4. Normalized acceptance

Normalize the extracted PhotonForge graph by mapping each instance index to its referenced child component name. Compare:

- the exact set of child component identities;
- the exact external-port mapping `external_name → (component_identity, child_port, mode_count)`;
- the exact set of undirected virtual endpoint pairs, including mode count.

The acceptance fixture has two splitter nodes, four external ports, and one internal virtual edge. The graph must have no missing or extra declared nodes, external ports, or virtual edges.

The normalized graph representation is serialized with sorted keys and compact separators before SHA-256 hashing. This hash is a regression fingerprint for this fixture and tool/API environment; it is not a proof of optical or physical correctness.

## 5. Reproducibility record

Record at minimum:

- PhotonForge version;
- Python version and platform;
- fixture ID and canonical fixture hash;
- normalized graph and graph hash;
- expected and actual node/port/edge sets;
- test command and exit status.

The test does not install PhotonForge and must run only in an authorized environment where PhotonForge is already available. Do not upload proprietary PDKs, credentials, or restricted model files to public CI.

## 6. Next integration gate

After this fixture passes in the controlled PhotonForge 1.5.1 environment:

1. bind the test fixture to the actual canonical IR schema only after that schema is formally identified and version-pinned;
2. add independent pure-Python schema/semantic validation that does not require PhotonForge;
3. add provenance manifest generation;
4. keep optical-response and physical-validation gates separate.

No CI workflow or Lean authority changes are included in this work package.
