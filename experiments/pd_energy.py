"""Fixed-cell Nequix diagnostics on Pd4Pb8Bi8. No comparison to other phases or DFT."""

import hashlib
import json
import sys
from itertools import combinations

import numpy as np
from ase import Atoms
from ase.optimize import BFGS
from common import ROOT, checkout
from pd_cell import load_cell
from scipy.stats import spearmanr

MODELS = ("nequix-mp-1", "nequix-mp-1-pft", "nequix-mp-1-pft-no-cotrain")
FMAX = 0.015
STEPS = 120


def atoms_at(cell, mask, calc):
    symbols = ["Bi" if mask >> i & 1 else "Pb" for i in range(16)] + ["Pd"] * 4
    assert symbols.count("Bi") == symbols.count("Pb") == 8
    return Atoms(
        symbols,
        scaled_positions=cell["fractional"],
        cell=cell["lattice_A"],
        pbc=cell["pbc"],
        calculator=calc,
    )


def single(atoms):
    energy = float(atoms.get_potential_energy() / len(atoms))
    forces = atoms.get_forces()
    force = float(np.linalg.norm(forces, axis=1).max())
    assert np.isfinite(energy) and np.linalg.norm(forces.sum(axis=0)) < 1e-3
    return energy, force


def relax(cell, mask, calc):
    atoms = atoms_at(cell, mask, calc)
    initial = atoms.positions.copy()
    e0, f0 = single(atoms)
    opt = BFGS(atoms, logfile=None, maxstep=0.10)
    success = opt.run(fmax=FMAX, steps=STEPS)
    e1, f1 = single(atoms)
    assert np.allclose(atoms.cell.lengths(), cell["lattice_A"])
    assert bool(success) == (f1 < FMAX)
    return {
        "mask": mask,
        "steps": opt.nsteps,
        "converged": bool(success),
        "start_max_force_eV_A": f0,
        "end_max_force_eV_A": f1,
        "delta_meV_atom": (e1 - e0) * 1000,
        "max_displacement_A": float(
            np.linalg.norm(atoms.positions - initial, axis=1).max()
        ),
        "fractional": atoms.get_scaled_positions().round(9).tolist(),
    }


def main(repo):
    sys.path.insert(0, str(repo))
    from nequix.calculator import NequixCalculator

    cell, orbits = load_cell()
    recorded = json.loads((ROOT / "evidence/nequix.json").read_text())["models"]
    reps = list(orbits)
    seed = 20261230
    rng = np.random.default_rng(seed)
    probes = [
        sum(1 << int(i) for i in rng.choice(16, 8, replace=False)) for _ in range(12)
    ]
    special = [m for m in reps if len(orbits[m]) == 1]
    assert len(set(probes + special)) == 14
    report = {
        "geometry_sha256": cell["geometry_sha256"],
        "models": MODELS,
        "checks": {},
        "seed": seed,
        "fmax_eV_A": FMAX,
        "max_steps": STEPS,
        "relaxations": {},
        "columns": [
            "mask",
            "multiplicity",
            "MP1_meV_atom",
            "PFT_meV_atom",
            "solo_meV_atom",
            "MP1_force_eV_A",
            "PFT_force_eV_A",
            "solo_force_eV_A",
        ],
    }
    values = []
    for name in MODELS:
        path = repo / "models" / (name + ".nqx")
        sha = hashlib.sha256(path.read_bytes()).hexdigest()
        assert sha == recorded[name]["weights_sha256"]
        calc = NequixCalculator(model_path=path, backend="jax", use_kernel=False)
        batch = []
        deviations = []
        for i, mask in enumerate(reps):
            atoms = atoms_at(cell, mask, calc)
            energy, force = single(atoms)
            batch.append((energy, force))
            if i % 100 == 0 and len(orbits[mask]) > 1:
                same = atoms_at(cell, orbits[mask][-1], calc)
                other, other_force = single(same)
                deviations.append(
                    (abs(energy - other) * 1000, abs(force - other_force))
                )
            if i % 250 == 0:
                print(name, i, "/", len(reps), file=sys.stderr, flush=True)
        energies, forces = np.array(batch).T
        spread = 1000 * (energies - energies.min())
        delta_e, delta_f = np.max(deviations, axis=0)
        assert delta_e < 0.01 and delta_f < 1e-3
        report["checks"][name] = {
            "weights_sha256": sha,
            "min_eV_atom": float(energies.min()),
            "spread_meV_atom": float(spread.max()),
            "lowest_mask": reps[int(energies.argmin())],
            "highest_mask": reps[int(energies.argmax())],
            "symmetry_pairs": len(deviations),
            "max_mate_delta_meV_atom": float(delta_e),
            "max_mate_force_norm_delta_eV_A": float(delta_f),
        }
        values.append((spread, forces))
        print(name, "14 fixed-cell relaxations", file=sys.stderr, flush=True)
        report["relaxations"][name] = [relax(cell, m, calc) for m in probes + special]

    report["spearman_by_orbit"] = {
        f"{i + 1}_vs_{j + 1}": float(spearmanr(values[i][0], values[j][0]).statistic)
        for i, j in combinations(range(len(values)), 2)
    }
    report["rows"] = [
        [m, len(orbits[m])] + [round(float(v[j][i]), 6) for j in (0, 1) for v in values]
        for i, m in enumerate(reps)
    ]
    return report


if __name__ == "__main__":
    print(json.dumps(main(checkout("nequix")), allow_nan=False, separators=(",", ":")))
