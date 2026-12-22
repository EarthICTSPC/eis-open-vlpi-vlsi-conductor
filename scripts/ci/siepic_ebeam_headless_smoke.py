# Executed by KLayout's embedded Python via: klayout -b -r <this-file>
import json
import os
import sys
import traceback

import pya

pdk_root = os.environ["SIEPIC_PDK_ROOT"]
tools_root = os.environ["SIEPIC_TOOLS_ROOT"]
tools_python = os.path.join(tools_root, "klayout_dot_config", "python")
pdk_klayout = os.path.join(pdk_root, "klayout")

sys.path.insert(0, tools_python)
sys.path.insert(0, pdk_klayout)

result = {
    "schema": "EIS-SIEPIC-HEADLESS-SMOKE-001",
    "status": "INCONCLUSIVE",
    "checks": {},
    "source": {
        "pdk_commit": "41e203c440ffc8d6596623e7480e35294796545d",
        "tools_commit": "2fe876ae8748289b48db628aece3a6bd759de059",
    },
}

try:
    import SiEPIC
    result["checks"]["siepic_tools_import"] = {
        "status": "PASS",
        "version": SiEPIC.__version__,
    }

    import EBeam
    technology = pya.Technology.technology_by_name("EBeam")
    if technology is None:
        raise RuntimeError("EBeam technology was not registered")
    result["checks"]["ebeam_technology_import"] = {
        "status": "PASS",
        "technology": technology.name,
        "description": technology.description,
    }

    libraries = list(pya.Library.library_names())
    ebeam_libraries = sorted(name for name in libraries if name.startswith("EBeam"))
    if not ebeam_libraries:
        raise RuntimeError("No EBeam PCell library registered")
    result["checks"]["ebeam_component_libraries"] = {
        "status": "PASS",
        "libraries": ebeam_libraries,
    }

    layout = pya.Layout()
    layout.dbu = 0.001
    top = layout.create_cell("EIS_HEADLESS_ROUNDTRIP")
    layer = layout.layer(pya.LayerInfo(1, 0))
    top.shapes(layer).insert(pya.Box(0, 0, 1000, 1000))
    output_path = os.path.abspath("siepic-headless-smoke.gds")
    layout.write(output_path)

    reopened = pya.Layout()
    reopened.read(output_path)
    reopened_top = reopened.cell("EIS_HEADLESS_ROUNDTRIP")
    if reopened_top is None or reopened_top.shapes(reopened.layer(pya.LayerInfo(1, 0))).is_empty():
        raise RuntimeError("GDSII round-trip did not preserve the test cell geometry")
    result["checks"]["gdsii_roundtrip"] = {
        "status": "PASS",
        "file": output_path,
        "top_cell": reopened_top.name,
        "dbu": reopened.dbu,
    }

    result["status"] = "PASS"
except Exception as exc:
    result["status"] = "FAIL"
    result["error"] = repr(exc)
    result["traceback"] = traceback.format_exc()
    raise
finally:
    with open("siepic-headless-smoke.json", "w", encoding="utf-8") as stream:
        json.dump(result, stream, indent=2, sort_keys=True)
        stream.write("\n")
