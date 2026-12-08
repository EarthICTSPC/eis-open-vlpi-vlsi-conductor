from __future__ import annotations

import hashlib
import json
import platform
import sys
from pathlib import Path

import gdsfactory as gf
import numpy as np
import yaml
from importlib.metadata import version

from gds_fdtd.layout.gdsfactory import from_gdsfactory
from gds_fdtd.solvers import get_solver
from gds_fdtd.spec import SimulationSpec
from gds_fdtd.smatrix import SMatrix
from gds_fdtd.technology import Technology

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "evidence"
OUT.mkdir(parents=True, exist_ok=True)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def main() -> None:
    evaluation = json.loads((ROOT / "evaluation.json").read_text())
    tech_path = ROOT / "technology.yaml"
    tech = Technology.from_yaml(tech_path)

    # Explicit layer and dimensions avoid dependence on a foundry PDK.
    gf.gpdk.PDK.activate()
    gf_component = gf.components.straight(
        length=3.0,
        cross_section=gf.cross_section.strip(width=0.5, layer=(1, 0)),
    )
    component = from_gdsfactory(gf_component, tech)
    component.name = "eis_idealized_soi_straight_500x220"

    ports = [p.name for p in component.ports]
    if len(ports) != 2:
        raise RuntimeError(f"Expected two waveguide ports; got {ports}")

    records = []
    matrices: dict[int, SMatrix] = {}
    for mesh in evaluation["execution"]["mesh_settings"]:
        spec = SimulationSpec(
            wavelength_start=evaluation["execution"]["wavelength_start_um"],
            wavelength_end=evaluation["execution"]["wavelength_end_um"],
            wavelength_points=evaluation["execution"]["wavelength_points"],
            mesh=mesh,
            z_min=-1.0,
            z_max=1.11,
            buffer=0.8,
        )
        solver = get_solver("beamz")(component, technology=tech, spec=spec)

        validation = solver.validate()
        if validation:
            raise RuntimeError(f"BeamZ validate() failed at mesh {mesh}: {validation}")

        built = solver.build()
        estimate = solver.estimate()
        smatrix = solver.run()  # Local BeamZ CPU execution; no cloud or paid service.
        if not isinstance(smatrix, SMatrix):
            raise TypeError(f"Expected gds_fdtd.SMatrix, got {type(smatrix)!r}")

        path = OUT / f"beamz_mesh_{mesh}.npz"
        smatrix.to_npz(str(path))
        # Verify serialization by reopening the exact artifact.
        reopened = SMatrix.from_npz(str(path))
        if reopened.port_names != smatrix.port_names or not np.allclose(
            reopened.s, smatrix.s, equal_nan=True
        ):
            raise RuntimeError(f"S-matrix NPZ round-trip failed at mesh {mesh}")

        in_port, out_port = smatrix.port_names[0], smatrix.port_names[1]
        s11 = complex(smatrix.sel(out=in_port, in_=in_port)[0])
        s21 = complex(smatrix.sel(out=out_port, in_=in_port)[0])
        record = {
            "mesh_setting": mesh,
            "build_summary": str(getattr(built, "summary", built)),
            "estimate": str(estimate),
            "port_names": smatrix.port_names,
            "input_port": in_port,
            "output_port": out_port,
            "S11_real": s11.real,
            "S11_imag": s11.imag,
            "S11_power": abs(s11) ** 2,
            "S21_real": s21.real,
            "S21_imag": s21.imag,
            "S21_power": abs(s21) ** 2,
            "S21_magnitude_db": float(smatrix.magnitude_db(out=out_port, in_=in_port)[0]),
            "smatrix_file": path.name,
            "smatrix_sha256": sha256(path),
            "evidence_class": "SIMULATED_LOCAL_BEAMZ",
        }
        records.append(record)
        matrices[mesh] = smatrix

    for previous, current in zip(records, records[1:]):
        previous_db = previous["S21_magnitude_db"]
        current_db = current["S21_magnitude_db"]
        current["successive_S21_delta_db"] = abs(current_db - previous_db)
        current["compared_to_mesh_setting"] = previous["mesh_setting"]

    summary = {
        "schema": "eis.photonic.beamz-evaluation-results.v1",
        "experiment": evaluation["experiment"],
        "status": "LOCAL_BEAMZ_RUN_COMPLETED",
        "runtime": {
            "python": sys.version,
            "platform": platform.platform(),
            "gds_fdtd": version("gds-fdtd"),
            "beamz": version("beamz"),
            "gdsfactory": version("gdsfactory"),
            "jax": version("jax"),
            "numpy": version("numpy"),
        },
        "inputs": {
            "evaluation_json_sha256": sha256(ROOT / "evaluation.json"),
            "technology_yaml_sha256": sha256(tech_path),
            "material_evidence_class": evaluation["materials"]["evidence_class"],
            "device": evaluation["device"],
        },
        "execution": evaluation["execution"],
        "results": records,
        "interpretation": (
            "Mesh changes are reported as numerical evidence only. "
            "No qualification threshold, foundry model, or cross-solver equivalence is asserted."
        ),
        "resource_accounting": {
            "engine": "BeamZ",
            "execution": "local CPU",
            "flexcredits": 0,
            "cloud_submissions": 0,
            "commercial_license": False,
        },
    }
    summary_path = OUT / "summary.json"
    summary_path.write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
