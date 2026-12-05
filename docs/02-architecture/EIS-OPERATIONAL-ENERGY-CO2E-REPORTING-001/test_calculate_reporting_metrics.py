"""Known-answer and adversarial tests for the G3 calculation engine."""
import unittest

from calculate_reporting_metrics import (
    CalculationError, aggregate_energy_kwh, direct_emissions_kgco2e,
    energy_per_accepted_unit_j, eu_data_center_indicators,
    scope2_emissions_kgco2e,
)

PERIOD = {
    "start": "2026-01-01T00:00:00+00:00",
    "end": "2027-01-01T00:00:00+00:00",
    "timezone": "UTC",
}
ENERGY = [
    {"energy_record_id": "e-fac", "facility_id": "dc-1", "period": PERIOD,
     "category": "FACILITY_TOTAL", "energy_kwh": 1200, "boundary": "FACILITY"},
    {"energy_record_id": "e-it", "facility_id": "dc-1", "period": PERIOD,
     "category": "IT_TOTAL", "energy_kwh": 600, "boundary": "IT_EQUIPMENT"},
    {"energy_record_id": "e-host", "facility_id": "dc-1", "period": PERIOD,
     "category": "HOST_CPU", "energy_kwh": 100, "boundary": "ALLOCATED_SYSTEM", "workload_id": "vision-v1"},
]
FACTOR = {
    "factor_id": "ef-grid", "basis": "LOCATION_BASED",
    "value_kgco2e_per_kwh": "0.4",
    "valid_period": PERIOD,
}
ACCEPTED = {
    "accepted_work_record_id": "aw-1", "workload_id": "vision-v1", "period": PERIOD,
    "accepted_count": 100,
}


class G3KnownAnswerTests(unittest.TestCase):
    def test_facility_energy_aggregation(self):
        result = aggregate_energy_kwh(
            ENERGY, ["e-fac"], facility_id="dc-1",
            boundary="FACILITY", period=PERIOD,
        )
        self.assertEqual(result.status, "CALCULATED")
        self.assertEqual(result.value, "1200")

    def test_scope2_location_based(self):
        result = scope2_emissions_kgco2e(
            ENERGY, ["e-fac"], FACTOR, facility_id="dc-1",
            boundary="FACILITY", period=PERIOD,
            accounting_basis="LOCATION_BASED",
        )
        self.assertEqual(result.value, "480.0")

    def test_scope2_market_factor_cannot_be_used_as_location(self):
        factor = dict(FACTOR, basis="MARKET_BASED")
        with self.assertRaises(CalculationError):
            scope2_emissions_kgco2e(
                ENERGY, ["e-fac"], factor, facility_id="dc-1",
                boundary="FACILITY", period=PERIOD,
                accounting_basis="LOCATION_BASED",
            )

    def test_direct_emissions(self):
        result = direct_emissions_kgco2e(
            "10", "L", "2.5", "kgCO2e per L", record_ref="fuel-1",
        )
        self.assertEqual(result.value, "25.0")

    def test_direct_emissions_rejects_unit_mismatch(self):
        with self.assertRaises(CalculationError):
            direct_emissions_kgco2e(
                10, "L", 2.5, "kgCO2e per kg", record_ref="fuel-1",
            )

    def test_energy_per_accepted_unit(self):
        result = energy_per_accepted_unit_j(
            ENERGY, ["e-host"], ACCEPTED, facility_id="dc-1",
            boundary="ALLOCATED_SYSTEM", period=PERIOD,
        )
        self.assertEqual(result.value, "3600000")

    def test_zero_accepted_work_is_unavailable_not_zero(self):
        accepted = dict(ACCEPTED, accepted_count=0)
        result = energy_per_accepted_unit_j(
            ENERGY, ["e-host"], accepted, facility_id="dc-1",
            boundary="ALLOCATED_SYSTEM", period=PERIOD,
        )
        self.assertEqual(result.status, "UNAVAILABLE")
        self.assertIsNone(result.value)

    def test_null_energy_is_unavailable_not_zero(self):
        rows = [dict(ENERGY[0], energy_kwh=None)]
        result = aggregate_energy_kwh(
            rows, ["e-fac"], facility_id="dc-1",
            boundary="FACILITY", period=PERIOD,
        )
        self.assertEqual(result.status, "UNAVAILABLE")
        self.assertIsNone(result.value)

    def test_duplicate_refs_rejected(self):
        with self.assertRaises(CalculationError):
            aggregate_energy_kwh(
                ENERGY, ["e-fac", "e-fac"], facility_id="dc-1",
                boundary="FACILITY", period=PERIOD,
            )

    def test_total_cannot_be_added_to_other_records(self):
        rows = ENERGY + [dict(ENERGY[2], energy_record_id="e-other", category="OTHER")]
        with self.assertRaises(CalculationError):
            aggregate_energy_kwh(
                rows, ["e-fac", "e-other"], facility_id="dc-1",
                boundary="FACILITY", period=PERIOD,
            )

    def test_period_mismatch_rejected(self):
        wrong_period = dict(PERIOD, start="2026-02-01T00:00:00+00:00")
        with self.assertRaises(CalculationError):
            aggregate_energy_kwh(
                ENERGY, ["e-fac"], facility_id="dc-1",
                boundary="FACILITY", period=wrong_period,
            )

    def test_eu_indicators_known_answers(self):
        results = eu_data_center_indicators(
            facility_energy_kwh="1200000", it_energy_kwh="600000",
            water_input_m3="3000", waste_heat_reused_kwh="120000",
            renewable_energy_kwh="240000",
        )
        self.assertEqual(results["PUE"].value, "2")
        self.assertEqual(results["WUE"].value, "5")
        self.assertEqual(results["ERF"].value, "0.1")
        self.assertEqual(results["REF"].value, "0.2")

    def test_eu_missing_water_is_unavailable(self):
        results = eu_data_center_indicators(
            facility_energy_kwh=1200, it_energy_kwh=600,
            water_input_m3=None, waste_heat_reused_kwh=120,
            renewable_energy_kwh=240,
        )
        self.assertEqual(results["WUE"].status, "UNAVAILABLE")
        self.assertIsNone(results["WUE"].value)
        self.assertEqual(results["PUE"].status, "CALCULATED")
        self.assertEqual(results["ERF"].status, "CALCULATED")
        self.assertEqual(results["REF"].status, "CALCULATED")

    def test_workload_energy_requires_explicit_workload_link(self):
        rows = [dict(ENERGY[2], workload_id=None)]
        with self.assertRaises(CalculationError):
            energy_per_accepted_unit_j(
                rows, ["e-host"], ACCEPTED, facility_id="dc-1",
                boundary="ALLOCATED_SYSTEM", period=PERIOD,
            )

    def test_eu_zero_denominator_rejected(self):
        with self.assertRaises(CalculationError):
            eu_data_center_indicators(
                facility_energy_kwh=0, it_energy_kwh=600,
                water_input_m3=1, waste_heat_reused_kwh=0,
                renewable_energy_kwh=0,
            )


if __name__ == "__main__":
    unittest.main()
