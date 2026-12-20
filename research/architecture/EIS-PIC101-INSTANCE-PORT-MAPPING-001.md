# EIS-PIC101-INSTANCE-PORT-MAPPING-001

**Status:** DESIGN MAPPING PROPOSED — NOT ACCEPTED  
**Parent gate:** PIC101 Gate 3B port-semantics verification  
**Scope:** Static, design-only mapping of the pinned four-port TE adiabatic coupler candidate to the abstract passive MZI intent.  
**Excluded:** No PCell execution, KLayout/SiEPIC runtime, layout or GDS/OASIS generation, netlist extraction, DRC/LVS, compact-model execution, optical simulation, paid compute, foundry access, fabrication, or measurement.

## 1. Inputs and evidence boundary

This mapping uses:

- EBeam PDK commit `363fbb52eefa8669100499ab531d3fe7befc4867`;
- fixed cell `klayout/EBeam/gds/EBeam/ebeam_adiabatic_te1550.gds`, Git blob SHA-1 `5c1e37b1951853f77f78a97135f7c28e4ce6c835`;
- the static port-coordinate and PinRec correlation documented in `EIS-PIC101-PORT-SEMANTICS-VERIFICATION-001.md`;
- abstract component and edge identifiers in `formal/EIS/PIC101/MZIIntent.lean`.

The four candidate ports are geometrically grouped as:

| Pin | Side / vertical position | Outward geometric direction |
|---|---|---|
| `opt1` | left / upper | −X |
| `opt2` | left / lower | −X |
| `opt3` | right / upper | +X |
| `opt4` | right / lower | +X |

The outward vector is the SiEPIC connectivity convention, not intrinsic optical input/output semantics. Signal flow below is an instance-level circuit choice.

## 2. Proposed instance mapping

Both instances are shown at the identity orientation (0° rotation, no mirror) in a common abstract coordinate frame. This is a logical mapping proposal only; no physical placement or routing is implied.

### 2.1 Splitter instance `U_SPLIT`

| Physical candidate pin | Abstract graph endpoint | Proposed circuit role | Signal-flow interpretation |
|---|---|---|---|
| `opt1` | `C_SPLIT.P_S_IN` | driven input | external input boundary `C_IN.P_IN` → splitter |
| `opt3` | `C_SPLIT.P_S_A` | arm A output | splitter → `C_ARM_A.P_A_IN` |
| `opt4` | `C_SPLIT.P_S_B` | arm B output | splitter → `C_ARM_B.P_B_IN` |
| `opt2` | **no current abstract endpoint** | unused fourth port | open/terminated/connected status is unresolved |

### 2.2 Recombiner instance `U_COMBINE`

| Physical candidate pin | Abstract graph endpoint | Proposed circuit role | Signal-flow interpretation |
|---|---|---|---|
| `opt1` | `C_COMBINE.P_C_A` | arm A input | `C_ARM_A.P_A_OUT` → recombiner |
| `opt2` | `C_COMBINE.P_C_B` | arm B input | `C_ARM_B.P_B_OUT` → recombiner |
| `opt3` | `C_COMBINE.P_C_OUT` | selected output | recombiner → `C_OUT.P_OUT` |
| `opt4` | **no current abstract endpoint** | unused fourth port | open/terminated/connected status is unresolved |

The table deliberately does not assign an intrinsic input/output property to any PDK pin. The proposed roles follow the selected circuit connections.

## 3. Abstract edge cross-check

The six declared Lean connections correspond to the proposed connected pins as follows:

| Lean connection | Candidate instance pin pair | Direction of proposed signal flow |
|---|---|---|
| `P_IN → P_S_IN` | `C_IN.P_IN → U_SPLIT.opt1` | input boundary → splitter |
| `P_S_A → P_A_IN` | `U_SPLIT.opt3 → C_ARM_A.P_A_IN` | splitter → arm A |
| `P_S_B → P_B_IN` | `U_SPLIT.opt4 → C_ARM_B.P_B_IN` | splitter → arm B |
| `P_A_OUT → P_C_A` | `C_ARM_A.P_A_OUT → U_COMBINE.opt1` | arm A → recombiner |
| `P_B_OUT → P_C_B` | `C_ARM_B.P_B_OUT → U_COMBINE.opt2` | arm B → recombiner |
| `P_C_OUT → P_OUT` | `U_COMBINE.opt3 → C_OUT.P_OUT` | recombiner → output boundary |

This is a one-to-one correspondence for the six abstract inter-component connections. It is not a complete four-port instance contract: each physical coupler has one remaining port, and the current Lean `Intent` has no representation for those two unused ports or their boundary conditions.

## 4. Transform and orientation constraints

The identity transforms above are a convenient abstract convention, not a layout instruction. If a future instance is rotated or mirrored, the pin coordinates and outward vectors must be transformed together. A connection is admissible only when the two placed pin geometries are coincident within a separately specified tolerance and their outward vectors oppose one another. This document does not set a physical tolerance or claim that any pair is geometrically connected.

A future machine-readable transform record should include, per instance:

- instance identifier and pinned cell identity;
- rotation and mirror state;
- translation in an explicitly declared unit and coordinate frame;
- transformed pin coordinate and outward vector for each pin;
- abstract endpoint or explicit unconnected-port disposition;
- connection partner and geometric compatibility result.

No such physical transform record is accepted by this design-only gate.

## 5. Contract mismatch and required resolution

**The four-port candidate does not yet map completely to the current three-port abstract coupler interface.** The current Lean fixture models three ports on each coupler: one input and two outputs for the splitter, and two inputs and one output for the recombiner. The PDK candidate exposes four optical pins in both instances.

Before claiming a complete instance mapping, the architecture must choose and formalize the disposition of the unused fourth port on each coupler. Permissible options to investigate include an explicit unconnected/open boundary, an explicit termination component, or a topology that uses the fourth port. Do not silently drop the port or infer that an open port is optically benign.

The Lean model should then represent all four candidate ports and the selected disposition, with uniqueness, ownership, endpoint, and connection checks. The JSON intent (once its canonical path/schema is identified) must encode the same instance IDs, pin bindings, transforms, and unused-port disposition. A consistency checker must compare JSON declarations to the Lean fixture; textual similarity alone is not proof.

## 6. Gate decision

- **Static four-pin geometric grouping:** PASS, inherited from Gate 3B and limited to the pinned GDS metadata.
- **Six abstract edge-to-pin pairings:** PROPOSED / DESIGN-CONSISTENT.
- **Complete physical instance mapping:** NOT ACCEPTED.
- **Fourth-port boundary condition:** UNKNOWN / UNRESOLVED.
- **Transform realization, geometric connectivity, netlist equivalence:** NOT TESTED.
- **Optical function and performance:** NOT ESTABLISHED.

No claim is made that the candidate cell is a qualified 3-dB splitter/recombiner, that its compact model matches its layout, or that this mapping is process-compatible.

## 7. Next acceptance gate

The next gate is a **fourth-port disposition and formal-interface revision**:

1. Select an explicit disposition for `U_SPLIT.opt2` and `U_COMBINE.opt4`, without assuming open-port harmlessness.
2. Revise the architecture-neutral PIC101 intent and Lean model to account for all four pins per instance and the chosen disposition.
3. Add positive and negative fixtures for missing, duplicated, mis-bound, and improperly disposed ports.
4. Establish JSON-to-Lean consistency using the canonical JSON path and schema.
5. Re-run the isolated Lean and static consistency CI only.

Only after that gate passes should any separate request be considered for headless layout instantiation. No layout, PCell, DRC/LVS, simulation, paid compute, foundry, fabrication, or measurement activity is authorized by this document.
