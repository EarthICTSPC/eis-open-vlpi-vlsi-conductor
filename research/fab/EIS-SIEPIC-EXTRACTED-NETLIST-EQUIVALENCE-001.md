# EIS-SIEPIC-EXTRACTED-NETLIST-EQUIVALENCE-001

Status: SOURCE API IDENTIFIED; runtime implementation and equivalence remain OPEN.
Parent: EIS-OPEN-PIC-MZI-COMPONENT-IDENTITY-001.
Pinned SiEPIC-Tools: `2fe876ae8748289b48db628aece3a6bd759de059`.
Pinned EBeam PDK: `41e203c440ffc8d6596623e7480e35294796545d`.
KLayout baseline: 0.28.16.

## Source-grounded API finding

At the pinned SiEPIC-Tools revision:

- `klayout_dot_config/python/SiEPIC/extend.py` defines `identify_nets(self, verbose=False)`.
- `identify_nets` calls `self.find_components()` and `self.find_pins()`, selects optical pins, then identifies a connection only when component bounding boxes overlap/touch, the two optical pin centres are exactly equal, and their rotations differ by 180 degrees.
- It returns `(nets, components)`. Each component carries source cell/instance identity, library/component information, transform, polygon and pin objects; each net carries a pin list and net index.
- `find_components` uses the technology DevRec layer and component pin metadata. `find_pins` requires the technology PinRec and FbrTgt layers and recognizes optical pins from PinRec paths with associated text.
- `SiEPIC/netlist.py::export_spice` calls `topcell.spice_netlist_export`, which calls `identify_nets` but also searches for laser/detector or opt-in analyzer definitions and trims the netlist. That higher-level export path is not the correct minimal API for a passive geometry/connectivity equivalence gate: it can require analyzer/opt-in setup and is oriented to SPICE/INTERCONNECT export.

Therefore the first candidate extraction path is the pinned `topcell.identify_nets(verbose=True)`, preserving raw returned component and net data. Do not call `export_spice` as a shortcut and do not treat generated SPICE text as a direct graph oracle.

## Important limitations to test, not assume away

1. The source comments describe `find_components` as limited for hierarchy; it traverses DevRec shapes recursively but does not provide a fully general instance-level hierarchy model. Confirm how the actual four PCell instances are represented.
2. Net detection is based on exact pin-centre equality and opposite orientation, not a general geometric connectivity solver. The test must report this as the extractor's semantics.
3. The current fixture creates a top cell with two Y-branch and two Waveguide instances. Its expected graph is separately authored. The extraction output must be derived from the reopened generated GDS, not the in-memory expected graph or route-pair variables.
4. SiEPIC's returned component indexes and net indexes may depend on traversal order. Normalize by stable cell/library/transform/pin identity and canonicalized endpoint pairs; never use list order as identity.
5. The selected MZI has no laser/detector. Avoid the analyzer-dependent SPICE export route.
6. The extractor output is untrusted evidence. A PASS comparison is a test result, not a Conductor MachineVerdictRecord or EIS ACCEPT.

## Required implementation sequence

1. Write the generated GDS and compute/record its SHA-256.
2. Reopen that exact GDS in a fresh `pya.Layout`, bind the pinned EBeam technology, and select `EIS_PASSIVE_MZI_FIXTURE`.
3. Invoke `identify_nets(verbose=True)` on the reopened top cell.
4. Serialize raw extractor output without discarding component identity, pin name/type, transformed pin centre/rotation, net membership, source cell identity and tool/source versions.
5. Normalize to a stable graph:
   - components keyed by stable identity from library, basic cell name and top-level transform/instance evidence;
   - ports keyed by component identity plus exact pin name;
   - nets represented as sorted endpoint sets;
   - preserve ambiguous or duplicate identities as errors, not guessed mappings.
6. Compare normalized extracted graph with the independently authored EIS expected graph.
7. Include extraction errors, empty components/nets, duplicate pins, duplicate identities and unsupported hierarchy as explicit fail-closed outcomes.
8. Bind the evidence to the exact GDS digest and pinned source commits.

## Negative fixture matrix

| Fixture | Mutation | Required result |
|---|---|---|
| Missing pin | Remove one optical PinRec path/text pair from a component | FAIL: missing/invalid pin |
| Disconnected arm | Move one Waveguide endpoint away from its intended splitter port | FAIL: missing expected connection |
| Swapped port | Alter endpoint orientation/port pairing so the wrong named ports meet | FAIL: normalized graph mismatch |
| Artifact hash mismatch | Change GDS after evidence hash is recorded, or supply a different GDS | FAIL: digest mismatch |
| Empty/malformed extraction | Return no components/nets or malformed serialized data | FAIL: invalid extraction evidence |
| Ambiguous identity | Duplicate same cell/transform identity without stable instance distinction | INCONCLUSIVE or FAIL; never guess |

Negative fixtures must mutate generated GDS/layout evidence and rerun the extractor. They must not merely edit the expected graph or post-process the raw extractor output to simulate failure.

## Evidence contract

Proposed output should contain:
- schema identifier and schema version;
- source commits and KLayout/SiEPIC versions;
- input GDS path and SHA-256;
- raw component records and raw net records;
- normalized component, port and connection graph;
- expected graph and canonical comparison digest;
- positive/negative fixture ID;
- deterministic status and reason codes;
- extractor stdout/stderr and exception details when applicable.

No field named `accepted`, `approved`, or `machine_verdict` should be emitted by this extractor. It supplies evidence only.

## Current disposition

Source inspection identifies a plausible headless extraction API. Runtime compatibility, serialization details, normalization, expected-graph equivalence and all negative fixtures remain OPEN. Do not claim extracted-netlist equivalence until a new CI run and its uploaded artifacts are independently inspected.

PR #161 remains draft and unmerged. No MCP adoption, merge, design approval, release, fabrication or tapeout authority is granted.
