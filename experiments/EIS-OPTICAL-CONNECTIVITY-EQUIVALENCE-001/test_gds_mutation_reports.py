"""Ensure KLayout reports reject actual GDS port-marker and port-label mutations."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
BUILD=ROOT/"build"
for name in ["marker","label"]:
    report=json.loads((BUILD/f"mutation_{name}_report.json").read_text())
    assert report["status"]=="OPTICAL_GEOMETRIC_CONNECTIVITY_OR_GDS_COMPONENT_PORT_BINDING_FAIL"
    binding=report["gds_component_binding"]
    assert not binding["passed"]
    assert binding["port_errors"], (name,binding)
print("ACTUAL_GDS_COMPONENT_PORT_MUTATIONS_REJECTED")
