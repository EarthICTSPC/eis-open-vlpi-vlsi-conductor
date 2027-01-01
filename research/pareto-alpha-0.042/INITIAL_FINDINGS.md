# Pareto Alpha 0.042 — Initial synthetic sweep findings

**Evidence class:** ASSUMED_SYNTHETIC only  
**Interpretation:** algorithm/workflow diagnostic, not physical evidence

## Sweep size

- MOCK-SOI-001: 343 grid points; 343 nondominated under the five selected toy objectives.
- MOCK-SIN-001: 343 grid points; 343 nondominated under the five selected toy objectives.
- Total: 686 grid points; 686 classified nondominated.

## What this means

The current toy equations create a trade-off along nearly every design variable:
- increasing interaction length lowers idealized (P_\pi), while increasing propagation loss and the area proxy;
- increasing heater-waveguide spacing lowers the invented optical-heater penalty and crosstalk proxy, while increasing thermal resistance and settling time;
- increasing heater width improves the invented thermal coupling/power and settling proxies, while increasing the area proxy and, away from the nominal width, the loss penalty.

Consequently, the five-objective dominance test cannot eliminate any grid point. **This is not evidence that every design is equally good.** It means the current synthetic model and unconstrained grid are too permissive to produce a selective frontier.

## Correct next model improvement

Before interpreting a “sweet spot,” introduce explicit, workload-derived hard constraints (for example, maximum insertion loss, maximum settling time, allowed footprint, phase range and crosstalk tolerance) and improve the thermal/optical proxy equations. Do not invent those limits and present them as real product requirements: mark provisional teaching limits as synthetic and keep them separate from later application-approved constraints.

Then:
1. recompute feasibility;
2. report INFEASIBLE and INCONCLUSIVE points separately;
3. compute the nondominated set only among feasible points;
4. perform sensitivity sweeps on each assumed parameter;
5. show how the frontier changes when assumptions change.

## Important caution

The reported numerical ranges in `sweep_all.csv` and `pareto_frontier.csv` are generated entirely from invented alpha parameters. They are not estimates of CORNERSTONE SOI/SiN, SiEPIC, or any real process. They must not be used to recommend a fabrication change.

**Learning result:** the workflow runs, but the first frontier is non-selective. The next task is model/constraint refinement, not crowning a winner.
