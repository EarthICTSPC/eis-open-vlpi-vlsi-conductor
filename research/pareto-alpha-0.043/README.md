# EIS Pareto Alpha 0.043 — three-view framework

**Status:** DRAFT / SYNTHETIC PHYSICAL BASELINE ONLY / ECONOMIC AND PRODUCTIVITY DATA UNKNOWN  
**Parent baseline:** Alpha 0.042 commit `911bc4a2e4ae859921dbd13cb6bcd6e8ab05acb3`

## Purpose

Produce three linked but separately interpretable views:

1. **Physical engineering Pareto** — power, settling, insertion loss, area and thermal-crosstalk proxy.
2. **Manufacturing and lifecycle economics** — upfront entry/NRE, cost per good packaged PIC, lifecycle OPEX and lifecycle cost per accepted useful operation.
3. **Design productivity** — human effort, LLM/tool/compute cost, iteration/rework, and cost per independently accepted engineering deliverable.

Do not collapse the views into a single weighted score. A combined decision view may be produced only when all required inputs have traceable values or explicit uncertainty ranges.

## View 1 — physical engineering

The Alpha 0.042 synthetic constrained sweep is the initial input. Preserve it byte-for-byte. Its parameters and outputs are ASSUMED_SYNTHETIC, not real PDK values.

Baseline constraints from Alpha 0.042 remain provisional synthetic teaching assumptions. Show:
- all candidates;
- feasible candidates;
- nondominated points in selected 2D projections;
- the full five-objective nondominated set separately;
- parameter coordinates (length, gap, heater width) on hover/export or companion CSV.

Do not call a 2D projection the full five-objective frontier.

## View 2 — manufacturing and lifecycle economics

Use `economic_inputs.csv`. Missing values are UNKNOWN, never zero. Keep these dimensions separate:
- customer upfront entry/NRE;
- recurring manufacturing cost per good packaged PIC;
- lifecycle operating cost per accepted useful operation;
- optional fab-owner/process CAPEX context (not conflated with customer price).

No real-PDK economic Pareto point may be plotted until the relevant design, process, yield, packaging, test, access and cost inputs are comparable. Until then display evidence completeness and unknowns, not fabricated coordinates.

## View 3 — design productivity

Use `design_productivity_inputs.csv`. Record:
- human engineering/review/correction hours;
- LLM, EDA, compute and other tool costs;
- elapsed time and iteration/rework counts;
- accepted and independently reproduced deliverables;
- baseline workflow and comparison method.

Measure cost per accepted deliverable and cost per independently verified deliverable. Token count is not a productivity measure. Do not attribute all productivity gains to LLMs without a stated baseline and controlled comparison.

## Combined decision view

Only combine physical, economic and productivity evidence after:
1. definitions and system boundaries are aligned;
2. units and provenance are validated;
3. missing values and uncertainty are retained;
4. double-counting is checked;
5. human review approves the scenario assumptions.

The final metric may include lifecycle cost per accepted useful operation, but design engineering cost should be separately visible (and optionally amortized across product volume).

## Evidence classes

Use: `SOURCE_REPORTED`, `PDK_REPORTED`, `MEASURED`, `DERIVED`, `SIMULATED`, `ASSUMED_SYNTHETIC`, `UNKNOWN`.

Every numeric datum must include source/commit, locator, units, conditions, version/date and reviewer status. Do not use a numeric placeholder for unknown.

## Reproduction

Start from the pinned Alpha 0.042 parent commit and reuse its exact physical sweep files. New economic and productivity files are schemas only until source-backed or measured data is entered. No paid PDK, simulation, procurement, foundry engagement or fabrication is authorized.
