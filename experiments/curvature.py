"""Compare one Cartesian force derivative with the energy Hessian, in two distinct source trees."""

import hashlib
import sys

import numpy as np
from ase.build import bulk
from common import checkout, emit

key = sys.argv[2]
root = checkout(key)
sys.path.insert(0, str(root))
from nequix.calculator import NequixCalculator
from nequix.data import dict_to_graphstuple, preprocess_graph
from nequix.pft.hessian import hessian_linearized

results = {}
for model in ("nequix-mp-1", "nequix-mp-1-pft", "nequix-mp-1-pft-no-cotrain"):
    weights = checkout("nequix") / "models" / (model + ".nqx")
    atoms = bulk("Si", "diamond", a=5.43)
    calc = NequixCalculator(model_path=weights, backend="jax", use_kernel=False)
    atoms.calc = calc
    e0 = float(atoms.get_potential_energy())
    f0 = float(np.max(np.abs(atoms.get_forces())))
    if key == "nequix":
        graph = dict_to_graphstuple(
            preprocess_graph(atoms, calc.atom_indices, calc.cutoff, False)
        )
        H = np.asarray(hessian_linearized(calc.model, graph))
    else:
        H = calc.get_hessian(atoms)
    assert H.shape == (2, 2, 3, 3)
    ad = float(H[0, 0, 0, 0])
    drift = float(np.abs(H.sum(axis=1)).max())
    x0 = atoms.positions[0, 0]
    curve = []
    for step in (0.001, 0.002, 0.005, 0.01, 0.02, 0.04):

        def force(dx, atoms=atoms, x0=x0):
            atoms.positions[0, 0] = x0 + dx
            return float(atoms.get_forces()[0, 0])

        minus, plus = force(-step), force(step)
        fd = (minus - plus) / (2 * step)
        curve.append(
            {
                "h_A": step,
                "Fminus": minus,
                "Fplus": plus,
                "fd": fd,
                "abs_delta": abs(fd - ad),
            }
        )
    assert abs(curve[2]["fd"] - ad) < 0.02 and drift < 0.001
    results[model] = {
        "weights_sha256": hashlib.sha256(weights.read_bytes()).hexdigest(),
        "energy_eV_cell": e0,
        "max_force_component_eV_A": f0,
        "ad_eV_A2": ad,
        "translation_residual_eV_A2": drift,
        "steps": curve,
    }
emit(
    {
        "code": key,
        "weights": "nequix",
        "crystal": "diamond Si, primitive, two atoms, a = 5.43 A, fixed cell",
        "component": "H[0,0,x,x], eV/A^2",
        "models": results,
    }
)
