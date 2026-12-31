"""Orbit bookkeeping for the fixed 20-site Pd cell. Reading the archive needs only Python."""

import json
from collections import Counter
from math import comb

from common import ROOT, emit


def images(mask, permutations):
    return {
        sum((mask >> i & 1) << j for i, j in enumerate(row)) for row in permutations
    }


def orbit_map(permutations):
    identity = tuple(range(16))
    group = set(map(tuple, permutations))
    assert identity in group and len(group) == len(permutations)
    for p in group:
        assert sorted(p) == list(identity)
        for q in group:
            assert tuple(p[j] for j in q) in group
    orbits = {}
    unassigned = {m for m in range(65536) if m.bit_count() == 8}
    while unassigned:
        mask = min(unassigned)
        mates = images(mask, group)
        assert mates <= unassigned and len(group) % len(mates) == 0
        orbits[mask] = sorted(mates)
        unassigned -= mates
    assert sum(map(len, orbits.values())) == comb(16, 8)
    return orbits


def load_cell():
    cell = json.loads((ROOT / "evidence/pd-cell.json").read_text())
    orbits = orbit_map(cell["permutations"])
    assert len(orbits) == cell["n_orbits"]
    return cell, orbits


def build():
    from importlib.metadata import version

    from orderings import TOLS, assignments, digest, parent, permutations
    from pymatgen.symmetry.analyzer import SpacegroupAnalyzer

    pd = parent()
    perms = permutations(pd)
    orbits = orbit_map(perms)
    # Independent orbit count by the average number of fixed assignments.
    masks = assignments()
    fixed = [sum(m in images(m, [p]) for m in masks) for p in perms]
    assert sum(fixed) == len(perms) * len(orbits)
    assert all(
        SpacegroupAnalyzer(pd, symprec=t, angle_tolerance=5).get_space_group_number()
        == 136
        for t in TOLS
    )
    return {
        "source": "https://arxiv.org/abs/2606.26258v1",
        "tables": ["S1", "S2"],
        "geometry_sha256": digest(pd),
        "versions": {key: version(key) for key in ["pymatgen", "spglib"]},
        "stoichiometry": "Pd4Pb8Bi8",
        "pbc": [True] * 3,
        "lattice_A": pd.lattice.abc,
        "angles_deg": pd.lattice.angles,
        "axis_order": "a,b,c",
        "fractional": pd.frac_coords.round(8).tolist(),
        "sites": "0..15 mixed Pb/Bi, 16..19 Pd. In an ordered cell bit i set means site i is Bi.",
        "space_group": 136,
        "symprec_A": TOLS,
        "angle_tolerance_deg": 5,
        "operations": 16,
        "permutations": perms,
        "fixed_assignments": fixed,
        "n_assignments": len(masks),
        "n_orbits": len(orbits),
        "orbit_size_counts": dict(sorted(Counter(map(len, orbits.values())).items())),
    }


if __name__ == "__main__":
    emit(build())
