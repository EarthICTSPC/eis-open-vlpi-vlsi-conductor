from __future__ import annotations

import argparse
import hashlib
import json
import platform
import sys
from pathlib import Path
from importlib.metadata import version

import gdsfactory as gf
import numpy as np

from gds_fdtd.layout.gdsfactory import from_gdsfactory
from gds_fdtd.solvers import get_solver
from gds_fdtd.spec import SimulationSpec
from gds_fdtd.smatrix import SMatrix
from gds_fdtd.technology import Technology

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "evidence"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser(description="Run one independently tracked local BeamZ mesh evaluation.")
    parser.add_argument("--mesh", type=int, required=True, choices=(6, 8, 10))
    mesh = parser.parse_args().mesh

    evaluation_path = ROOT / "evaluation.json"
    tech_path = ROOT / "technology.yaml"
    evaluation = json.loads(evaluation_path.read_text())
    if mesh not in evaluation["execution"]["mesh_settings"]:
        raise ValueError(f"Mesh {mesh} is not declared in evaluation.json")

    mesh_dir = OUT / f"mesh_{mesh}"
    mesh_dir.mkdir(parents=True, exist_ok=True)
    print(f"[mesh {mesh}] Loading technology and constructing geometry", flush=True)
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

    print(f"[mesh {mesh}] Validating solver configuration", flush=True)
    validation = solver.validate()
    if validation:
        raise RuntimeError(f"BeamZ validate() failed at mesh {mesh}: {validation}")

    print(f"[mesh {mesh}] Building simulation", flush=True)
    built = solver.build()
    print(f"[mesh {mesh}] Estimating local CPU workload", flush=True)
    estimate = solver.estimate()

    print(f"[mesh {mesh}] Starting local BeamZ CPU FDTD run", flush=True)
    smatrix = solver.run()
    print(f"[mesh {mesh}] Solver returned; checking S-matrix type", flush=True)
    if not isinstance(smatrix, SMatrix):
        raise TypeError(f"Expected gds_fdtd.SMatrix, got {type(smatrix)!r}")

    smatrix_path = mesh_dir / f"beamz_mesh_{mesh}.npz"
    print(f"[mesh {mesh}] Saving S-matrix", flush=True)
    smatrix.to_npz(str(smatrix_path))
    print(f"[mesh {mesh}] Reopening and verifying S-matrix", flush=True)
    reopened = SMatrix.from_npz(str(smatrix_path))
    if reopened.port_names != smatrix.port_names or not np.allclose(
        reopened.s, smatrix.s, equal_nan=True
    ):
        raise RuntimeError(f"S-matrix NPZ round-trip failed at mesh {mesh}")

    in_port, out_port = smatrix.port_names[0], smatrix.port_names[1]
    s11 = complex(smatrix.sel(out=in_port, in_=in_port)[0])
    s21 = complex(smatrix.sel(out=out_port, in_=in_port)[0])
    record = {
        "schema": "eis.photonic.beamz-mesh-result.v1",
        "mesh_setting": mesh,
        "status": "MESH_RUN_COMPLETED",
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
        "smatrix_file": smatrix_path.name,
        "smatrix_sha256": sha256(smatrix_path),
        "smatrix_roundtrip_verified": True,
        "input_hashes": {
            "evaluation_json_sha256": sha256(evaluation_path),
            "technology_yaml_sha256": sha256(tech_path),
        },
        "runtime": {
            "python": sys.version,
            "platform": platform.platform(),
            "gds_fdtd": version("gds-fdtd"),
            "beamz": version("beamz"),
            "gdsfactory": version("gdsfactory"),
            "jax": version("jax"),
            "numpy": version("numpy"),
        },
        "resource_accounting": {
            "engine": "BeamZ",
            "execution": "local CPU",
            "flexcredits": 0,
            "cloud_submissions": 0,
            "commercial_license": False,
        },
        "evidence_class": "SIMULATED_LOCAL_BEAMZ",
    }
    record_path = mesh_dir / f"mesh_{mesh}.json"
    record_path.write_text(json.dumps(record, indent=2) + "\n")
    print(f"[mesh {mesh}] Evidence complete: {record_path}", flush=True)


if __name__ == "__main__":
    main()
