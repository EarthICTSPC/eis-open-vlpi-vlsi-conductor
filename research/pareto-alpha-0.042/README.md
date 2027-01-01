# EIS Pareto Alpha 0.042 — Mock PDK Sweep

**Status:** EXECUTED SYNTHETIC EXPLORATION / NOT PHYSICAL EVIDENCE  
**Parent:** PR #198 (heater Pareto framework)  
**Related:** PR #199 (SOI versus SiN comparison), PR #200 (model evidence readiness)

## Purpose

Create a deliberately synthetic, parameterized PDK-like fixture and exercise a multi-objective sweep. This is intended to test the EIS learning workflow, expose trade-offs, and invite community improvement of model assumptions. It is not a CORNERSTONE or SiEPIC extraction and makes no claim about real silicon or SiN performance.

## Fixture

Two fictional platform records are supplied in `mock_pdk_0.042.json`: `MOCK-SOI-001` and `MOCK-SIN-001`. Every material, thermal, optical and crosstalk parameter is labelled `ASSUMED_SYNTHETIC`. Values are intentionally illustrative and must not be cited as measured, literature-reported, PDK-reported, or foundry-qualified values.

The sweep varies:
- interaction length: 0.5–3.5 mm;
- heater-to-waveguide spacing: 1–4 µm;
- heater width: 2–8 µm.

This gives 343 design points per mock platform, 686 total.

## Objectives

All five objectives are minimized independently:
1. idealized steady-state (P_\pi);
2. proxy settling time (4.6 thermal time constants);
3. modeled insertion loss;
4. geometric area proxy;
5. dimensionless crosstalk proxy.

The equations and their limitations are recorded in the mock PDK JSON. In particular, the thermal resistance and time-constant scalings are invented simple functions, not validated heat-flow solutions. The insertion-loss and crosstalk models are proxies. No weighted score is used.

## Reproduction

Run with Python 3 and the standard library:

```bash
python3 sweep.py
```

The script writes `sweep_all.csv` and `pareto_frontier.csv`. Input fixture, script and outputs should be versioned together.

## Interpretation boundary

A nondominated point here means only that no other point dominates it under these five toy equations and the chosen discrete sweep grid. It does not establish a physically realizable design, a real SOI/SiN comparison, or a process improvement.

The mock result is useful for:
- testing Pareto-frontier code and data schemas;
- seeing how changing assumed parameters changes the frontier;
- identifying which parameters deserve real PDK sourcing or measurement;
- creating community exercises in model improvement and sensitivity analysis.

It is not useful for selecting a foundry process or claiming a power, speed, loss, accuracy, yield or fabrication advantage.

## Next learning loop

1. Invite independent reviewers to challenge the equations and parameter ranges.
2. Replace one synthetic parameter family at a time with pinned source evidence.
3. Keep synthetic and sourced values in separate records.
4. Add uncertainty/corner sweeps only when the distributions and correlations are justified.
5. Recompute the frontier after each reviewed model revision and preserve old results.

**EIS rule:** a beautiful frontier from invented assumptions is a teaching instrument, not engineering evidence.
