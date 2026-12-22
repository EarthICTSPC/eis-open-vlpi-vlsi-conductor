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

    # Instantiate the actual primary-library splitter and Waveguide PCell.
    # Keep all dimensions in microns at the DPath boundary; KLayout stores
    # resulting geometry in integer database units.
    layout = pya.Layout()
    layout.dbu = 0.001

    def create_library_cell(cell_name, library_name, params=None):
        if hasattr(layout, "create_cell2"):
            if params is None:
                return layout.create_cell2(cell_name, library_name)
            return layout.create_cell2(cell_name, library_name, params)
        if params is None:
            return layout.create_cell(cell_name, library_name)
        return layout.create_cell(cell_name, library_name, params)

    def text_shapes(cell):
        found = []
        for layer_index in layout.layer_indices():
            info = layout.get_info(layer_index)
            for shape in cell.shapes(layer_index).each():
                if shape.is_text():
                    txt = shape.text
                    found.append({
                        "text": txt.string,
                        "x_dbu": int(txt.trans.disp.x),
                        "y_dbu": int(txt.trans.disp.y),
                        "layer": {"layer": info.layer, "datatype": info.datatype, "name": info.name},
                    })
        return found

    y_cell = create_library_cell("ebeam_y_1550", "EBeam")
    if y_cell is None or y_cell.is_empty():
        raise RuntimeError("Could not instantiate EBeam.ebeam_y_1550")
    y_pins = [item for item in text_shapes(y_cell) if item["text"] in ("opt1", "opt2", "opt3")]
    y_pin_names = sorted(item["text"] for item in y_pins)
    if y_pin_names != ["opt1", "opt2", "opt3"]:
        raise RuntimeError("EBeam Y-branch optical pin contract mismatch: " + repr(y_pin_names))

    from SiEPIC.utils import load_Waveguides_by_Tech
    waveguide_types = load_Waveguides_by_Tech("EBeam")
    required_waveguide_type = "Strip TE 1550 nm, w=500 nm"
    available_waveguide_names = [item["name"] for item in waveguide_types]
    if required_waveguide_type not in available_waveguide_names:
        raise RuntimeError("Required MZI example waveguide type is missing: " + required_waveguide_type)

    # A minimal routed MZI fixture: two primary EBeam Y branches and two
    # Waveguide PCells. The route paths are derived from the instantiated Y
    # cell's own optical pin text coordinates, not guessed coordinates.
    top = layout.create_cell("EIS_PASSIVE_MZI_FIXTURE")
    y1 = top.insert(pya.CellInstArray(y_cell.cell_index(), pya.Trans(pya.Trans.R0, 0, 0)))
    separation_dbu = 200000
    y2 = top.insert(pya.CellInstArray(y_cell.cell_index(), pya.Trans(pya.Trans.R0, separation_dbu, 0)))

    def local_pin(name):
        matches = [item for item in y_pins if item["text"] == name]
        if len(matches) != 1:
            raise RuntimeError("Expected one Y-branch pin " + name + ", found " + str(len(matches)))
        return matches[0]

    def world_point(pin, dx):
        return pya.DPoint((pin["x_dbu"] + dx) * layout.dbu, pin["y_dbu"] * layout.dbu)

    route_pairs = (("opt2", "opt3"), ("opt3", "opt2"))
    waveguide_cells = []
    route_evidence = []
    for index, (left_name, right_name) in enumerate(route_pairs, start=1):
        left_pin = local_pin(left_name)
        right_pin = local_pin(right_name)
        start = world_point(left_pin, 0)
        finish = world_point(right_pin, separation_dbu)
        mid_x = (start.x + finish.x) / 2.0
        path_points = [start, pya.DPoint(mid_x, start.y), pya.DPoint(mid_x, finish.y), finish]
        path = pya.DPath(path_points, 0.5)
        wg_cell = create_library_cell(
            "Waveguide",
            "EBeam",
            {"waveguide_type": required_waveguide_type, "path": path},
        )
        if wg_cell is None or wg_cell.is_empty():
            raise RuntimeError("Could not instantiate EBeam.Waveguide arm " + str(index))
        waveguide_cells.append(wg_cell)
        top.insert(pya.CellInstArray(wg_cell.cell_index(), pya.Trans()))
        wg_pins = [item for item in text_shapes(wg_cell) if item["text"] in ("pin1", "pin2")]
        wg_pin_names = sorted(item["text"] for item in wg_pins)
        if wg_pin_names != ["pin1", "pin2"]:
            raise RuntimeError("Waveguide arm " + str(index) + " pin contract mismatch: " + repr(wg_pin_names))
        wg_pin_map = {item["text"]: item for item in wg_pins}
        expected_pin1 = (round(start.x / layout.dbu), round(start.y / layout.dbu))
        expected_pin2 = (round(finish.x / layout.dbu), round(finish.y / layout.dbu))
        actual_pin1 = (wg_pin_map["pin1"]["x_dbu"], wg_pin_map["pin1"]["y_dbu"])
        actual_pin2 = (wg_pin_map["pin2"]["x_dbu"], wg_pin_map["pin2"]["y_dbu"])
        if actual_pin1 != expected_pin1 or actual_pin2 != expected_pin2:
            raise RuntimeError(
                "Waveguide arm " + str(index) + " endpoint mismatch: expected "
                + repr((expected_pin1, expected_pin2)) + ", got " + repr((actual_pin1, actual_pin2))
            )
        route_evidence.append({
            "arm": index,
            "connects": [left_name, right_name],
            "path_um": [[round(point.x, 6), round(point.y, 6)] for point in path_points],
            "waveguide_cell": wg_cell.name,
            "waveguide_pins": wg_pins,
            "bbox_dbu": {
                "left": wg_cell.bbox().left,
                "bottom": wg_cell.bbox().bottom,
                "right": wg_cell.bbox().right,
                "top": wg_cell.bbox().top,
            },
        })

    expected_graph = {
        "components": [
            {"instance": "splitter_left", "library": "EBeam", "cell": "ebeam_y_1550"},
            {"instance": "splitter_right", "library": "EBeam", "cell": "ebeam_y_1550"},
            {"instance": "upper_arm", "library": "EBeam", "cell": "Waveguide"},
            {"instance": "lower_arm", "library": "EBeam", "cell": "Waveguide"},
        ],
        "connections": [
            ["splitter_left.opt2", "upper_arm.pin1"],
            ["upper_arm.pin2", "splitter_right.opt3"],
            ["splitter_left.opt3", "lower_arm.pin1"],
            ["lower_arm.pin2", "splitter_right.opt2"],
        ],
        "note": "Expected abstract connectivity contract; not a SiEPIC-extracted netlist or optical transfer proof.",
    }
    result["checks"]["mzi_component_instantiation"] = {
        "status": "PASS",
        "splitter": {
            "library": "EBeam",
            "cell": y_cell.name,
            "bbox_dbu": {
                "left": y_cell.bbox().left,
                "bottom": y_cell.bbox().bottom,
                "right": y_cell.bbox().right,
                "top": y_cell.bbox().top,
            },
            "optical_pins": y_pins,
        },
        "waveguide": {
            "library": "EBeam",
            "cell": "Waveguide",
            "waveguide_type": required_waveguide_type,
            "available_type_count": len(available_waveguide_names),
            "arms": route_evidence,
        },
        "fixture_top_cell": top.name,
        "expected_graph": expected_graph,
    }

    output_path = os.path.abspath("siepic-headless-smoke.gds")
    layout.write(output_path)

    reopened = pya.Layout()
    reopened.read(output_path)
    reopened_top = reopened.cell("EIS_PASSIVE_MZI_FIXTURE")
    reopened_instance_count = sum(1 for _ in reopened_top.each_inst()) if reopened_top is not None else 0
    if reopened_top is None or reopened_instance_count != 4:
        raise RuntimeError("MZI GDSII round-trip did not preserve two Y branches and two waveguide instances")
    result["checks"]["gdsii_roundtrip"] = {
        "status": "PASS",
        "file": output_path,
        "top_cell": reopened_top.name,
        "instance_count": reopened_instance_count,
        "dbu": reopened.dbu,
    }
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
        stream.write("\n")
