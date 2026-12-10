"""Positive and adversarial tests for component-port identity semantics."""
import copy
from pathlib import Path
from component_port_semantics import load_json, validate

ROOT=Path(__file__).resolve().parent
mapping=load_json(ROOT/"physical_endpoint_mapping.json")
manifest=load_json(ROOT/"component_port_manifest.json")

assert validate(mapping,manifest)==[], validate(mapping,manifest)

# Adversarial 1: swap splitter arm identities by moving arm_1 to arm_2's port.
bad=copy.deepcopy(manifest)
splitter=next(x for x in bad["instances"] if x["instance"]=="splitter")
next(p for p in splitter["ports"] if p["name"]=="arm_1")["center_um"]=[30,2]
assert any("source endpoint does not match" in e for e in validate(mapping,bad))

# Adversarial 2: move a component port away from the mapped corridor.
bad=copy.deepcopy(manifest)
upper=next(x for x in bad["instances"] if x["instance"]=="upper_arm")
next(p for p in upper["ports"] if p["name"]=="in")["center_um"]=[41,6]
assert any("source endpoint does not match" in e for e in validate(mapping,bad))

# Adversarial 3: disconnect the mapped corridor endpoint from its declared port.
bad_mapping=copy.deepcopy(mapping)
bad_mapping["expected_edges"][2]["end_um"]=[71,6]
assert any("target endpoint does not match" in e for e in validate(bad_mapping,manifest))

# Adversarial 4: reverse a port's declared outward normal.
bad=copy.deepcopy(manifest)
upper=next(x for x in bad["instances"] if x["instance"]=="upper_arm")
next(p for p in upper["ports"] if p["name"]=="in")["orientation_deg"]=0
assert any("orientation inconsistent" in e for e in validate(mapping,bad))

print("COMPONENT_PORT_SEMANTICS_POSITIVE_AND_NEGATIVE_TESTS_PASS")
