#!/usr/bin/env python3
import hashlib
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parent
raw = (ROOT / 'benchmark.json').read_bytes()
contract = json.loads(raw)
assert contract['schema'] == 'eis.photonic.solver-comparison.v1'
assert contract['experiment'] == 'EIS-MEEP-TIDY3D-SOI-WAVEGUIDE-001'
assert contract['status'] == 'CONTRACT_FROZEN_NOT_YET_SIMULATED'
scope = contract['scope']
assert scope['core']['width_um'] == 0.50
assert scope['core']['height_um'] == 0.22
assert scope['wavelength_um'] == 1.55
assert contract['materials']['evidence_class'] == 'ASSUMED_CONTROLLED_BENCHMARK_INPUT'
assert contract['simulation_policy']['solver_a'] == 'Meep'
assert contract['simulation_policy']['solver_b'] == 'Tidy3D'
assert contract['simulation_policy']['solver_class'] == '3D_FDTD'
assert contract['resource_gates']['maximum_flexcredits_without_new_approval'] == 0
assert contract['resource_gates']['tidy3d_cloud_submission'] == 'BLOCKED_PENDING_EXPLICIT_FLEXCREDIT_BUDGET'
assert contract['resource_gates']['feedback_submission'] is False
assert contract['resource_gates']['foundry_pdk_access'] is False
assert contract['provisional_comparison_thresholds']['status'] == 'PROVISIONAL_NOT_QUALIFICATION_LIMITS'
print('EIS_CONTRACT_VALIDATION=PASS')
print('EIS_EXPERIMENT=' + contract['experiment'])
print('EIS_CONTRACT_SHA256=' + hashlib.sha256(raw).hexdigest())
print('EIS_TIDY3D_CLOUD_SUBMISSION=BLOCKED')
print('EIS_FLEXCREDITS_BUDGET=0')
