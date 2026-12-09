# EIS-LOGICAL-TO-PHYSICAL-001

**Status:** Experiment scaffold created; execution not yet demonstrated.  
**Architecture contract:** [EIS-PHYSICAL-LAYOUT-OPTIMIZER-001](../../docs/architecture/EIS-PHYSICAL-LAYOUT-OPTIMIZER-001.md)

## Objective

Demonstrate a small, headless logical-to-physical path for one generic MZI:

Lean 4 logical netlist → backend-neutral constraints → gdsfactory candidate → GDS export/reopen → independent KLayout inspection → evidence report.

This is an EIS-generated candidate. It is not a reproduction of the Tian et al. chip.

## Scope

- One 1×2 splitter, two arms, one phase shifter, one 2×2 combiner.
- Explicit typed optical ports and connections.
- Lean 4 logical well-formedness checks.
- Minimal backend-neutral constraint lowering.
- gdsfactory as the first executable backend.
- KLayout as independent inspection.
- PhotonForge API comparison is bounded and informational; it does not gate the gdsfactory baseline.
- Nazca evaluation is deferred until after the baseline.

## Files

- `logical_netlist.yaml`: declared topology and typed connections.
- `constraints.yaml`: initial technology/constraint profile; all provisional numeric values are explicitly marked ASSUMED.
- Implementation and CI are added only against the frozen architecture contract.

## Acceptance checklist

- [ ] Lean 4 typechecks the logical netlist model.
- [ ] Logical port/connectivity invariants pass.
- [ ] Constraint lowering produces a deterministic backend-neutral document.
- [ ] gdsfactory creates a candidate and exports GDS.
- [ ] Independent reopen succeeds.
- [ ] KLayout inspection/connectivity comparison is recorded; unsupported checks remain UNKNOWN.
- [ ] Evidence report includes versions, hashes, assumptions, violations, metrics, and runtime.
- [ ] No cloud solver, FlexCredits, paid service, foundry PDK, or GUI dependency.

## Resource policy

Local/offline only. No Tidy3D cloud execution, FDTD, paid API, FlexCredits, foundry PDK, or fabrication qualification is authorized by this experiment.
