# Pareto Alpha 0.042 — Community experiment protocol

**Purpose:** make the mock frontier a versioned, reviewable engineering question.  
**Evidence class:** ASSUMED_SYNTHETIC unless a contribution explicitly supplies traceable external evidence.

## Contribution rule

A contribution must change one clearly identified item at a time where practical:
- a model equation;
- a parameter value or parameter family;
- a design-space variable or range;
- a feasibility constraint;
- an objective definition;
- a source/evidence record.

Do not silently change multiple assumptions and attribute the resulting frontier movement to one cause.

## Required proposal record

Every experiment proposal should include:
1. contributor and date;
2. exact file/field/equation being changed;
3. old value/equation and proposed value/equation;
4. reason for the change;
5. evidence class and source locator, if any;
6. expected effect and falsifiable check;
7. exact command and environment needed to reproduce;
8. before/after candidate, feasible and nondominated counts;
9. interpretation boundary and known limitations.

## Execution and review loop

1. Fork or branch from the current reviewed baseline.
2. Preserve the previous fixture and output files; do not overwrite historical experiment snapshots.
3. Make the smallest practical change and update the script/fixture.
4. Rerun both `sweep.py` and `sweep_constrained.py`.
5. Check that generated CSVs are reproducible from the committed scripts and JSON.
6. Review feasibility counts, frontier movement and sensitivity—not merely whether a preferred platform gains points.
7. Ask an independent reviewer to reproduce and challenge the model.
8. Merge only after EIS human review and explicit authorization.

## Evidence promotion

Synthetic values stay synthetic. A sourced value must include the exact document/version/page or repository commit and the measured/reported context. A sourced value does not become measured simply because it appears in a PDK file. Record whether it is source-reported, PDK-reported, simulated, measured, derived or assumed.

Do not combine synthetic and sourced values into a single unlabelled parameter set. Do not infer fabrication yield, reliability, real process superiority, or energy savings from this alpha.

## What the community can improve

- thermal engineers: replace invented thermal-resistance and time-constant scalings with documented reduced-order models;
- photonic designers: define phase, amplitude, insertion-loss and readout observables;
- process engineers: provide traceable heater stack, geometry and process-window information;
- control engineers: add heater resistance, driver voltage/current, calibration and control overhead;
- verification specialists: check units, monotonicity, corner cases and independent reproducibility.

**EIS principle:** every frontier revision must be attributable to a model or requirement change, and every claim must retain its evidence class.
