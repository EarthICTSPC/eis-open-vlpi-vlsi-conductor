# G3 deterministic calculation engine — implementation note

**Status:** Initial executable increment; review required.  
**Calculation version:** `EIS-G3-0.1.0`  
**Parent contract:** `EIS-OPERATIONAL-ENERGY-CO2E-REPORTING-001` draft v0.1.0

## Scope

The G3 module is a pure Python calculation layer. It does not fetch emission factors,
infer missing measurements, determine legal applicability, allocate facility energy,
or create a regulatory filing. It accepts explicit source records and explicit
references, validates semantic compatibility, and emits deterministic Decimal results.

Implemented in this increment:

1. Explicit-reference energy aggregation with facility, boundary, and exact-period checks.
2. Scope 2 electricity emissions for one accounting basis per calculation.
3. Scope 1 direct-activity arithmetic with exact declared unit matching.
4. Joules per accepted useful unit.
5. EU data-center PUE, WUE, ERF, and REF calculations from explicit source quantities.

## Result semantics

- `CALCULATED`: every required input was present and passed validation.
- `UNAVAILABLE`: a required source value is null/unknown, or accepted work is zero.
- Invalid references, duplicate references, incompatible boundaries/periods, invalid
  factors, or invalid units raise `CalculationError`; they do not produce a number.

All arithmetic uses Python `Decimal` constructed from the source's string form.
Results are serialized as decimal strings. The module has no network, clock,
randomness, or environment-dependent behavior.

## Non-double-counting rules

- Every aggregation names its source energy record IDs explicitly.
- Duplicate IDs in a requested aggregation are rejected.
- `FACILITY_TOTAL` or `IT_TOTAL` cannot be added to other records in the same sum.
- Location-based and market-based Scope 2 are separate calls; the factor basis must
  match the requested view.
- The calculation requires one declared facility, energy boundary, and reporting period.

## Formulas and units

- Scope 2: `sum(energy_kwh) * kgCO2e_per_kWh`
- Scope 1: `activity_value * kgCO2e_per_activity_unit`; factor unit must be
  exactly `kgCO2e per <activity_unit>`.
- Workload intensity: `energy_kwh * 3,600,000 / accepted_count` = J/accepted unit.
- PUE: `E_DC_kWh / E_IT_kWh`
- WUE: `W_IN_m3 / E_IT_MWh`
- ERF: `E_REUSE_kWh / E_DC_kWh`
- REF: `E_RES_TOT_kWh / E_DC_kWh`

The EU indicators have independent input dependencies: PUE needs facility and IT energy;
WUE needs water input and IT energy; ERF needs reused heat and facility energy; REF needs
renewable energy and facility energy. A missing input makes only its dependent indicator
unavailable. The current model also applies simple upper-bound checks to recovered heat
and renewable energy.
Those checks are conservative prototype guards, not a substitute for the regulation's
full Annex I/II definitions and national reporting instructions.

## Known-answer fixtures

The unit tests use synthetic values only. Expected results include:
- 1,200 kWh × 0.4 kgCO2e/kWh = 480 kgCO2e;
- 10 L × 2.5 kgCO2e/L = 25 kgCO2e;
- 100 kWh / 100 accepted units = 3,600,000 J/accepted unit;
- PUE 2, WUE 5 m3/MWh, ERF 0.1, REF 0.2.

These are arithmetic fixtures, not actual EIS measurements, emission factors,
regulatory submissions, or photonic performance claims.

## Explicit exclusions / next review gates

- No time-series interval integration or meter allocation.
- No factor geography selection, market-instrument quality assessment, residual-mix logic,
  or Scope 3.
- No uncertainty propagation.
- No full EU Annex I/II national reporting adapter.
- No facility/workload energy apportionment.
- No proof that the current schema captures every calculation input with adequate units.
- No claim of compliance or assurance readiness.

Before v0.2: independent review of formula semantics, factor-basis mapping, period
validity, EU indicator definitions/units, and schema-to-engine mapping. Any disputed
formula is to be marked unresolved rather than silently encoded.
