"""A fixed-cell diagnostic on the published PtPb3Bi refinement, not a phase stability calculation."""

import json
import sys

import numpy as np
from ase import Atoms
from common import ROOT, checkout, emit

repo = checkout("nequix")
sys.path.insert(0, str(repo))
from nequix.calculator import NequixCalculator

p = json.loads((ROOT / "evidence/ptpb3bi.json").read_text())


def reference():
    return Atoms(
        [t["element"] for t in p["sites"]],
        scaled_positions=[t["frac"] for t in p["sites"]],
        cell=[p["a_A"], p["a_A"], p["c_A"]],
        pbc=True,
    )


results = {}
for name in ("nequix-mp-1", "nequix-mp-1-pft", "nequix-mp-1-pft-no-cotrain"):
    calc = NequixCalculator(
        model_path=repo / "models" / (name + ".nqx"), backend="jax", use_kernel=False
    )
    atoms = reference()
    atoms.calc = calc
    energy = atoms.get_potential_energy()
    forces = atoms.get_forces()
    norm = np.linalg.norm(forces, axis=1)
    moved = reference()
    moved.translate([0.17, 0.23, -0.41])
    moved.calc = calc
    check = float(np.abs(moved.get_forces() - forces).max())
    assert check < 1e-3 and np.linalg.norm(forces.sum(axis=0)) < 1e-3
    results[name] = {
        "energy_eV_atom": float(energy / len(atoms)),
        "max_force_eV_A": float(norm.max()),
        "rms_force_eV_A": float(np.sqrt((norm**2).mean())),
        "by_element": {
            s: float(norm[np.array(atoms.get_chemical_symbols()) == s].max())
            for s in ("Pt", "Pb", "Bi")
        },
        "force_shift_max_eV_A": check,
        "net_force_eV_A": float(np.linalg.norm(forces.sum(axis=0))),
    }
emit(results)
