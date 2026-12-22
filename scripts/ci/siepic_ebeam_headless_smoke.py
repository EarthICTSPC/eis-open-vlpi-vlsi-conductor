# Executed by KLayout's embedded Python via: klayout -b -r <this-file>
import importlib.util
import json
import os
import sys
import traceback

import pya

pdk_root = os.environ["SIEPIC_PDK_ROOT"]
tools_root = os.environ["SIEPIC_TOOLS_ROOT"]
tools_python = os.path.join(tools_root, "klayout_dot_config", "python")
technology_dir = os.path.join(pdk_root, "klayout", "EBeam")
technology_file = os.path.join(technology_dir, "EBeam.lyt")
layer_properties = os.path.join(technology_dir, "EBeam.lyp")
pdk_initializer = os.path.join(technology_dir, "pymacros", "__init__.py")

sys.path.insert(0, tools_python)
sys.path.insert(0, os.path.join(pdk_root, "klayout"))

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
    for required in (technology_file, layer_properties, pdk_initializer):
        if not os.path.isfile(required):
            raise RuntimeError("Required pinned PDK file missing: " + required)

    import SiEPIC
    result["checks"]["siepic_tools_import"] = {
        "status": "PASS",
        "version": SiEPIC.__version__,
        "python_path": tools_python,
    }

    # Capture the installed KLayout API before selecting a registration path.
    import subprocess
    klayout_version = subprocess.check_output(["klayout", "-v"], text=True).strip()
    technology_api = {
        "klayout_version": klayout_version,
        "technology_members": sorted(name for name in dir(pya.Technology) if not name.startswith("__")),
        "has_create_technology": hasattr(pya.Technology, "create_technology"),
        "has_load": hasattr(pya.Technology, "load"),
        "load_doc": getattr(pya.Technology.load, "__doc__", None),
        "create_technology_doc": getattr(getattr(pya.Technology, "create_technology", None), "__doc__", None),
    }
    result["checks"]["klayout_api_probe"] = technology_api
    print("EIS_KLAYOUT_TECHNOLOGY_API_PROBE=" + json.dumps(technology_api, sort_keys=True))

    # KLayout 0.28.16 exposes load() as an instance method and
    # create_technology(name) as the registration path. Register first, then
    # load the pinned technology definition into that registered object.
    if not hasattr(pya.Technology, "create_technology"):
        raise RuntimeError("Installed KLayout lacks Technology.create_technology")
    technology = pya.Technology.technology_by_name("EBeam")
    if technology is None:
        technology = pya.Technology.create_technology("EBeam")
    if technology is None:
        raise RuntimeError("Technology.create_technology returned no EBeam object")
    technology.load(technology_file)
    registered_technology = pya.Technology.technology_by_name("EBeam")
    if registered_technology is None:
        raise RuntimeError("EBeam technology registration failed")
    technology = registered_technology
    if technology.name != "EBeam":
        raise RuntimeError("Registered unexpected technology: " + technology.name)

    technology.default_base_path = technology_dir
    result["checks"]["ebeam_technology_import"] = {
        "status": "PASS",
        "technology": technology.name,
        "description": technology.description,
        "base_path": technology.default_base_path,
        "technology_file": technology_file,
        "layer_properties_present": os.path.isfile(layer_properties),
    }

    # Execute the PDK's actual autorun initializer explicitly. This invokes
    # SiEPIC.load_klayout_library and registers the pinned PCell libraries.
    spec = importlib.util.spec_from_file_location("eis_ebeam_pdk_autorun", pdk_initializer)
    if spec is None or spec.loader is None:
        raise RuntimeError("Could not create import spec for EBeam PDK initializer")
    pdk_module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = pdk_module
    spec.loader.exec_module(pdk_module)

    libraries = list(pya.Library.library_names())
    ebeam_libraries = sorted(name for name in libraries if name.startswith("EBeam"))
    if "EBeam" not in ebeam_libraries:
        raise RuntimeError("Primary EBeam PCell library was not registered; found: " + repr(ebeam_libraries))
    result["checks"]["ebeam_component_libraries"] = {
        "status": "PASS",
        "libraries": ebeam_libraries,
        "primary_library": "EBeam",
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
    reopened_layer = reopened.layer(pya.LayerInfo(1, 0))
    if reopened_top is None or reopened_top.shapes(reopened_layer).is_empty():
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
        stream.write("\\n")
