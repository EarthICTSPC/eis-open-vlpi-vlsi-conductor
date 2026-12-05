"""Deterministic G3 calculations for the EIS operational energy contract.

Pure functions only. No network, clock, environment, or external factor lookup.
Unknown source values produce UNAVAILABLE results; malformed or incompatible
inputs raise CalculationError. All arithmetic uses Decimal.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal, InvalidOperation
from typing import Any, Iterable, Mapping, Sequence


CALCULATION_VERSION = "EIS-G3-0.1.0"
KWH_TO_J = Decimal("3600000")


class CalculationError(ValueError):
    """Raised when supplied inputs are invalid or semantically incompatible."""


@dataclass(frozen=True)
class MetricResult:
    status: str
    value: str | None
    unit: str
    formula: str
    input_refs: tuple[str, ...]
    reason: str | None = None
    calculation_version: str = CALCULATION_VERSION

    def as_dict(self) -> dict[str, Any]:
        return {
            "status": self.status,
            "value": self.value,
            "unit": self.unit,
            "formula": self.formula,
            "input_refs": list(self.input_refs),
            "reason": self.reason,
            "calculation_version": self.calculation_version,
        }


def _decimal(value: Any, label: str) -> Decimal:
    if isinstance(value, bool) or value is None:
        raise CalculationError(f"{label} must be a finite non-negative number")
    try:
        number = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise CalculationError(f"{label} must be a finite non-negative number") from None
    if not number.is_finite() or number < 0:
        raise CalculationError(f"{label} must be a finite non-negative number")
    return number


def _period_key(period: Mapping[str, Any]) -> tuple[str, str, str]:
    try:
        start = datetime.fromisoformat(str(period["start"]).replace("Z", "+00:00"))
        end = datetime.fromisoformat(str(period["end"]).replace("Z", "+00:00"))
        timezone = str(period["timezone"])
    except (KeyError, TypeError, ValueError):
        raise CalculationError("period must contain valid start, end, and timezone") from None
    if start.tzinfo is None or end.tzinfo is None or end <= start or not timezone:
        raise CalculationError("period must be timezone-aware and have end > start")
    return (start.isoformat(), end.isoformat(), timezone)


def _unavailable(unit: str, formula: str, refs: Iterable[str], reason: str) -> MetricResult:
    return MetricResult("UNAVAILABLE", None, unit, formula, tuple(refs), reason)


def aggregate_energy_kwh(
    energy_records: Sequence[Mapping[str, Any]],
    energy_record_refs: Sequence[str],
    *,
    facility_id: str,
    boundary: str,
    period: Mapping[str, Any],
) -> MetricResult:
    """Sum an explicit, non-duplicated set of energy records in kWh."""
    if not energy_record_refs:
        raise CalculationError("at least one energy record reference is required")
    if len(set(energy_record_refs)) != len(energy_record_refs):
        raise CalculationError("duplicate energy record references are forbidden")
    by_id = {str(item["energy_record_id"]): item for item in energy_records}
    if len(by_id) != len(energy_records):
        raise CalculationError("energy_record_id values must be unique")
    expected_period = _period_key(period)
    selected = []
    for ref in energy_record_refs:
        if ref not in by_id:
            raise CalculationError(f"unknown energy record reference: {ref}")
        item = by_id[ref]
        if item["facility_id"] != facility_id:
            raise CalculationError(f"facility mismatch for energy record: {ref}")
        if item["boundary"] != boundary:
            raise CalculationError(f"boundary mismatch for energy record: {ref}")
        if _period_key(item["period"]) != expected_period:
            raise CalculationError(f"reporting-period mismatch for energy record: {ref}")
        selected.append(item)

    categories = {item["category"] for item in selected}
    if "FACILITY_TOTAL" in categories and len(selected) > 1:
        raise CalculationError("FACILITY_TOTAL cannot be added to component/other records")
    if "IT_TOTAL" in categories and len(selected) > 1:
        raise CalculationError("IT_TOTAL cannot be added to component/other records")
    if any(item.get("energy_kwh") is None for item in selected):
        return _unavailable(
            "kWh", "sum(energy_kwh)", energy_record_refs,
            "one or more selected energy values are UNKNOWN/null",
        )
    total = sum((_decimal(item["energy_kwh"], "energy_kwh") for item in selected), Decimal("0"))
    return MetricResult("CALCULATED", str(total), "kWh", "sum(energy_kwh)", tuple(energy_record_refs))


def scope2_emissions_kgco2e(
    energy_records: Sequence[Mapping[str, Any]],
    energy_record_refs: Sequence[str],
    emission_factor: Mapping[str, Any],
    *,
    facility_id: str,
    boundary: str,
    period: Mapping[str, Any],
    accounting_basis: str,
) -> MetricResult:
    """Calculate one Scope 2 basis at a time; never combine location and market."""
    basis = emission_factor["basis"]
    allowed = {
        "LOCATION_BASED": {"LOCATION_BASED", "GRID_AVERAGE"},
        "MARKET_BASED": {"MARKET_BASED", "SUPPLIER_SPECIFIC", "CONTRACTUAL_INSTRUMENT"},
    }
    if accounting_basis not in allowed:
        raise CalculationError("accounting_basis must be LOCATION_BASED or MARKET_BASED")
    if basis not in allowed[accounting_basis]:
        raise CalculationError("emission-factor basis does not match requested Scope 2 view")
    if basis == "ILLUSTRATIVE_TEST_ONLY":
        # Test factors are usable only in explicitly illustrative fixtures, not real reports.
        raise CalculationError("illustrative-only factors cannot produce a reporting emissions result")
    energy = aggregate_energy_kwh(
        energy_records, energy_record_refs, facility_id=facility_id,
        boundary=boundary, period=period,
    )
    if energy.status == "UNAVAILABLE":
        return _unavailable(
            "kgCO2e", "energy_kwh * kgCO2e_per_kWh", energy_record_refs,
            energy.reason or "energy input unavailable",
        )
    energy_period = _period_key(period)
    factor_period = _period_key(emission_factor["valid_period"])
    # Require the factor validity window to contain the complete reporting interval.
    f_start = datetime.fromisoformat(factor_period[0])
    f_end = datetime.fromisoformat(factor_period[1])
    p_start = datetime.fromisoformat(energy_period[0])
    p_end = datetime.fromisoformat(energy_period[1])
    if f_start > p_start or f_end < p_end:
        raise CalculationError("emission factor is not valid for the complete reporting period")
    factor = _decimal(emission_factor["value_kgco2e_per_kwh"], "emission factor")
    result = Decimal(energy.value or "0") * factor
    return MetricResult(
        "CALCULATED", str(result), "kgCO2e",
        "sum(energy_kwh) * emission_factor_kgco2e_per_kwh",
        tuple(energy_record_refs) + (str(emission_factor["factor_id"]),),
    )


def direct_emissions_kgco2e(
    activity_value: Any,
    activity_unit: str,
    factor_kgco2e_per_unit: Any,
    factor_unit: str,
    *,
    record_ref: str,
) -> MetricResult:
    """Calculate a direct-emissions activity only when factor units match exactly.

    factor_unit must be written as 'kgCO2e per <activity_unit>'.
    """
    expected = f"kgCO2e per {activity_unit}"
    if factor_unit != expected:
        raise CalculationError(f"factor_unit must be exactly {expected!r}")
    activity = _decimal(activity_value, "activity_value")
    factor = _decimal(factor_kgco2e_per_unit, "emission factor")
    return MetricResult(
        "CALCULATED", str(activity * factor), "kgCO2e",
        "activity_value * emission_factor_kgco2e_per_unit", (record_ref,),
    )


def energy_per_accepted_unit_j(
    energy_records: Sequence[Mapping[str, Any]],
    energy_record_refs: Sequence[str],
    accepted_work_record: Mapping[str, Any],
    *,
    facility_id: str,
    boundary: str,
    period: Mapping[str, Any],
) -> MetricResult:
    """Return joules per accepted useful unit; zero accepted work is undefined."""
    energy = aggregate_energy_kwh(
        energy_records, energy_record_refs, facility_id=facility_id,
        boundary=boundary, period=period,
    )
    ref = str(accepted_work_record["accepted_work_record_id"])
    if _period_key(accepted_work_record["period"]) != _period_key(period):
        raise CalculationError("accepted-work reporting period does not match energy period")
    by_id = {str(item["energy_record_id"]): item for item in energy_records}
    workload_id = accepted_work_record.get("workload_id")
    for energy_ref in energy_record_refs:
        if by_id[energy_ref].get("workload_id") != workload_id or workload_id is None:
            raise CalculationError(
                f"energy record {energy_ref} must explicitly identify the accepted-work workload"
            )
    if energy.status == "UNAVAILABLE":
        return _unavailable(
            "J/accepted_unit", "energy_kwh * 3600000 / accepted_count",
            tuple(energy_record_refs) + (ref,), energy.reason or "energy unavailable",
        )
    accepted = accepted_work_record["accepted_count"]
    if isinstance(accepted, bool) or not isinstance(accepted, int) or accepted < 0:
        raise CalculationError("accepted_count must be a non-negative integer")
    if accepted == 0:
        return _unavailable(
            "J/accepted_unit", "energy_kwh * 3600000 / accepted_count",
            tuple(energy_record_refs) + (ref,), "accepted_count is zero; intensity is undefined",
        )
    joules = Decimal(energy.value or "0") * KWH_TO_J / Decimal(accepted)
    return MetricResult(
        "CALCULATED", str(joules), "J/accepted_unit",
        "energy_kwh * 3600000 / accepted_count",
        tuple(energy_record_refs) + (ref,),
    )


def eu_data_center_indicators(
    *,
    facility_energy_kwh: Any,
    it_energy_kwh: Any,
    water_input_m3: Any,
    waste_heat_reused_kwh: Any,
    renewable_energy_kwh: Any,
) -> dict[str, MetricResult]:
    """Calculate PUE/WUE/ERF/REF using only each indicator's required inputs.

    WUE uses MWh in its denominator; the other three indicators are ratios.
    Missing source values make only the dependent indicator unavailable.
    """
    all_refs = (
        "facility_energy_kwh", "it_energy_kwh", "water_input_m3",
        "waste_heat_reused_kwh", "renewable_energy_kwh",
    )

    def unavailable(name: str, unit: str, formula: str, missing: Sequence[str]) -> MetricResult:
        return _unavailable(
            unit, formula, all_refs,
            f"{name} unavailable; missing source values: {', '.join(missing)}",
        )

    results: dict[str, MetricResult] = {}
    facility = None if facility_energy_kwh is None else _decimal(facility_energy_kwh, "facility_energy_kwh")
    it = None if it_energy_kwh is None else _decimal(it_energy_kwh, "it_energy_kwh")
    water = None if water_input_m3 is None else _decimal(water_input_m3, "water_input_m3")
    reused = None if waste_heat_reused_kwh is None else _decimal(waste_heat_reused_kwh, "waste_heat_reused_kwh")
    renewable = None if renewable_energy_kwh is None else _decimal(renewable_energy_kwh, "renewable_energy_kwh")

    if facility is None or it is None:
        results["PUE"] = unavailable("PUE", "ratio", "E_DC_kWh / E_IT_kWh",
                                     [k for k, v in (("facility_energy_kwh", facility), ("it_energy_kwh", it)) if v is None])
    elif facility == 0 or it == 0:
        raise CalculationError("PUE energy denominators must be greater than zero")
    else:
        results["PUE"] = MetricResult("CALCULATED", str(facility / it), "ratio", "E_DC_kWh / E_IT_kWh", all_refs)

    if water is None or it is None:
        results["WUE"] = unavailable("WUE", "m3/MWh", "W_IN_m3 / E_IT_MWh",
                                     [k for k, v in (("water_input_m3", water), ("it_energy_kwh", it)) if v is None])
    elif it == 0:
        raise CalculationError("WUE IT-energy denominator must be greater than zero")
    else:
        results["WUE"] = MetricResult("CALCULATED", str(water / (it / Decimal("1000"))), "m3/MWh", "W_IN_m3 / E_IT_MWh", all_refs)

    if reused is None or facility is None:
        results["ERF"] = unavailable("ERF", "ratio", "E_REUSE_kWh / E_DC_kWh",
                                     [k for k, v in (("waste_heat_reused_kwh", reused), ("facility_energy_kwh", facility)) if v is None])
    elif facility == 0:
        raise CalculationError("ERF facility-energy denominator must be greater than zero")
    elif reused > facility:
        raise CalculationError("waste heat reused cannot exceed facility energy in this initial model")
    else:
        results["ERF"] = MetricResult("CALCULATED", str(reused / facility), "ratio", "E_REUSE_kWh / E_DC_kWh", all_refs)

    if renewable is None or facility is None:
        results["REF"] = unavailable("REF", "ratio", "E_RES_TOT_kWh / E_DC_kWh",
                                     [k for k, v in (("renewable_energy_kwh", renewable), ("facility_energy_kwh", facility)) if v is None])
    elif facility == 0:
        raise CalculationError("REF facility-energy denominator must be greater than zero")
    elif renewable > facility:
        raise CalculationError("renewable energy cannot exceed facility energy in this initial model")
    else:
        results["REF"] = MetricResult("CALCULATED", str(renewable / facility), "ratio", "E_RES_TOT_kWh / E_DC_kWh", all_refs)

    return results
