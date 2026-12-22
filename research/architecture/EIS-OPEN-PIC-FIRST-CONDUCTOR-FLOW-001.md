# EIS-OPEN-PIC-FIRST-CONDUCTOR-FLOW-001

Status: proposed scenario contract; not yet CI validated.
Scope: first open Conductor-to-open-PDK-to-open-PIC vertical slice.
Exclusions: Tian PIC, PTC, KKA, Tian-derived physics lifting, VLPI lowering, proprietary process data, paid simulation, fabrication, tapeout and foundry release.

## Objective

Demonstrate that an informal intent can become a reviewable formal contract, lower through an open photonic design flow, be checked against an openly usable PDK, and emit a reproducible GDSII and/or OASIS artifact with evidence.

Scenario intent (verbatim): **use open CONDUCTOR to reproduce open PDK PIC**

Here, reproduce means construct a PIC design from a versioned, openly licensed reference specification and open PDK component definitions, then reproduce the same normalized design artifacts from the same pinned inputs. It does not mean cloning an arbitrary third-party PIC or claiming process portability.

## A–N scenario

| Stage | Actor | Input | Output / gate |
|---|---|---|---|
| A | Human + intent LLM | Informal intent | Captured intent, scope, exclusions and ambiguity list. Human approves interpretation. |
| B | Intent compiler | Approved intent | Typed requirements: function, ports, wavelength band, polarization, footprint, performance targets, interfaces, license/provenance and deliverables. Unknowns remain UNKNOWN. |
| C | Formalization LLM | Typed requirements | Candidate Lean 4 specification and requirement-to-definition trace. LLM output remains untrusted until reviewed and kernel-checked. |
| D | Lean worker + kernel | Candidate Lean source, pinned toolchain | Build result, theorem/definition inventory, no sorry or unapproved axioms, proof obligations and source hashes. Failure blocks lowering. |
| E | Conductor Lift | Accepted functional requirements | Technology-independent PIC graph: ports, components, connectivity, constraints, parameter ranges and invariants. |
| F | Open-PDK qualification | Candidate open PDK repository and license | PDK provenance, exact commit, license review, process stack, layer map, design rules, component models and tool compatibility. No PDK is silently selected. |
| G | Component-contract mapper | Functional graph + qualified PDK | Abstract-to-PDK cell/parameter mapping, with unsupported and approximate mappings explicit. |
| H | Topology/netlist lowering | Mapped component graph | Deterministic netlist, port map, connectivity checks, parameter closure and topology digest. |
| I | Layout lowering | Netlist + PDK geometry | Parameterized layout source and generated geometry; hierarchy and cell identity retained. |
| J | Physical verification | Layout + PDK rules | Headless DRC, connectivity/LVS-equivalent checks where supported, geometry checks and optional extraction. Tool and rule versions pinned. |
| K | Evidence qualification | All prior artifacts | Evidence ledger: PASS/FAIL/INCONCLUSIVE per check; source hashes, tool versions, logs, rule-deck identity and reproducibility status. |
| L | Layout serialization | Verified layout database | GDSII and/or OASIS serialization. Output is a design artifact, not proof of fabrication correctness. |
| M | Replay and custody | Pinned inputs, scripts, evidence and layout | Clean replay reproduces normalized netlist/layout digests and verdict IDs. Byte-identical GDS/OASIS is required only if serializer determinism is established; otherwise compare normalized geometry and record serializer variance. |
| N | Human acceptance | Complete evidence package | HOTL acceptance or rejection. No automatic tapeout, fab submission or release. |

## Center of Excellence and first PIC candidate

Future EIS designs begin with the [EIS Center of Excellence Index](EIS-CENTER-OF-EXCELLENCE-INDEX-001.md). The first functional PIC target is a passive 1550 nm-class SOI MZI: a splitter, two waveguide arms with a declared path-length offset, and a recombiner. The primary PDK candidate is SiEPIC EBeam PDK + SiEPIC-Tools, pinned to the public source revisions recorded in [EIS-OPEN-PDK-CANDIDATE-SURVEY-001](../fab/EIS-OPEN-PDK-CANDIDATE-SURVEY-001.md). Its source contains MIT license files, KLayout technology/layer files, a DRC macro and MZI GDS examples. Qualification remains OPEN pending a clean headless install/DRC/netlist smoke test and resolution of the published 60 nm/70 nm rule discrepancy. CORNERSTONE `cspdk.si220` is retained as a secondary candidate. This is not foundry qualification or fabrication approval.

## Formal contract boundary

The formal specification must describe observable design intent and invariants, not merely restate the prompt. At minimum define required external ports and directions; allowed component kinds and parameter domains; graph connectivity and dangling-port rules; required signal paths and prohibited connections; explicit process/layer assumptions; technology-independent geometric constraints; performance requirements only where a model and evidence method exist; and artifact identity/reproducibility conditions.

Candidate Lean 4 skeleton (not yet a proof of physical correctness):

```lean
namespace EIS.OpenPIC

inductive PortDirection | input | output | bidirectional
deriving DecidableEq, Repr

structure Port where
  name : String
  direction : PortDirection
deriving Repr

structure Component where
  id : String
  kind : String
  ports : List Port
deriving Repr

structure Edge where
  sourceComponent : String
  sourcePort : String
  targetComponent : String
  targetPort : String
deriving Repr

structure FunctionalPIC where
  components : List Component
  edges : List Edge
  requiredExternalPorts : List Port

def componentIdsUnique (pic : FunctionalPIC) : Prop :=
  (pic.components.map Component.id).Nodup

def hasNoSelfLoop (pic : FunctionalPIC) : Prop :=
  ∀ e ∈ pic.edges, e.sourceComponent ≠ e.targetComponent

structure PICContract where
  design : FunctionalPIC
  idsUnique : componentIdsUnique design
  noSelfLoop : hasNoSelfLoop design

end EIS.OpenPIC
```

This is a design sketch, not a validated Lean file. The final formalization must use actual Lean syntax and prove port existence, type-compatible connectivity, reachability, optical behavior, layout legality and PDK correctness as explicit obligations. Do not add axioms or sorry to make the gate green.

## Conductor authority model

- LLM proposes interpretation, Lean source, mappings and layout code.
- Lean kernel checks Lean proofs; it does not certify physical layout or optical performance.
- PDK/tool workers execute pinned, declared open tools and produce raw evidence.
- Conductor validates provenance, binds evidence to exact inputs, derives ACCEPT / REJECT / INCONCLUSIVE and records replayable verdicts.
- HOTL approves interpretation, PDK qualification, exceptions and final milestone acceptance.

A worker-provided PASS is never authoritative. Missing, stale, mismatched or incomplete evidence is INCONCLUSIVE or REJECT under frozen policy.

## First PIC selection gate

Do not pick a PIC architecture or PDK by intuition. First survey open PDKs for available cells, license, layer stack, design rules and model coverage. Then select a modest, fully checkable PIC that exercises the complete flow without depending on Tian/KKA. Record why it is representative.

## Acceptance criteria

1. Intent and interpretation are human-approved and versioned.
2. Lean specification builds under a pinned toolchain; proof inventory has no sorry and no unapproved axioms.
3. Every formal requirement maps to a checked obligation or is explicitly UNKNOWN / OUT OF SCOPE.
4. PDK identity, license and source commit are recorded and approved.
5. Abstract-to-PDK mapping is total for required components; unsupported mappings fail closed.
6. Netlist and layout are generated from pinned inputs.
7. Headless physical checks run against pinned PDK rules; unsupported checks are explicitly INCONCLUSIVE.
8. GDSII and/or OASIS files are emitted and hashed.
9. Clean replay reproduces normalized design identity and verdict IDs.
10. HOTL accepts the evidence package. No fab/tapeout authorization is implied.

## Explicit non-claims

A generated GDS/OASIS file alone does not prove optical function, foundry compatibility, yield, performance, energy efficiency, DRC correctness under an unqualified rule deck, or permission to fabricate. This milestone is an open digital design-flow demonstration only.
