#!/usr/bin/env python3
"""Read-only import/version smoke test. Does not create or modify any layout."""
from importlib.metadata import version
from pathlib import Path
import os
import sys

tools_root = Path(os.environ["SIEPIC_TOOLS_ROOT"]).resolve()
pdk_root = Path(os.environ["SIEPIC_EBEAM_PDK_ROOT"]).resolve()

# The pinned SiEPIC-Tools source provides the KLayout Python package.
sys.path.insert(0, str(tools_root / "klayout_dot_config" / "python"))

import klayout
import klayout.db as kdb
import pya
import SiEPIC
import siepic_ebeam_pdk

klayout_version = version("klayout")
siepic_version = version("SiEPIC")
pdk_version = version("siepic_ebeam_pdk")

def version_tuple(value):
    return tuple(int(part) for part in value.split(".")[:3])

assert version_tuple(klayout_version) >= (0, 29, 0), klayout_version
assert siepic_version == "0.5.31", siepic_version
assert pdk_version == "0.4.53", pdk_version

technology = pdk_root / "klayout" / "EBeam" / "EBeam.lyt"
if not technology.is_file():
    # Some source revisions keep the technology one directory below klayout.
    matches = list((pdk_root / "klayout").rglob("EBeam.lyt"))
    assert len(matches) == 1, f"Expected one EBeam.lyt, found {len(matches)}"
    technology = matches[0]

print("HEADLESS_SIEPIC_IMPORT_SMOKE=PASS")
print(f"KLAYOUT_PYPI_VERSION={klayout_version}")
print(f"KLAYOUT_DB_MODULE={kdb.__file__}")
print(f"PYA_MODULE={pya.__file__}")
print(f"SIEPIC_TOOLS_VERSION={siepic_version}")
print(f"SIEPIC_EBEAM_PDK_VERSION={pdk_version}")
print(f"EBEAM_TECHNOLOGY_DESCRIPTOR={technology}")
print("LAYOUT_CREATED=false")
print("DRC_LVS_RUN=false")
print("SIMULATION_RUN=false")
