"""Reconstruct the post-synthesis refinement from Lesser et al., arXiv:2510.07373v3, Tables S6, S7, S9."""

import json
import pickletools
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from common import emit
from pymatgen.core import Lattice, Structure
from pymatgen.symmetry.analyzer import SpacegroupAnalyzer


def structure(strain=0):
    return Structure.from_spacegroup(
        136,
        Lattice.tetragonal(11.4557 * (1 + strain), 4.0836 * (1 + strain)),
        ["Pt", "Pb", "Pb", "Bi"],
        [
            [0.58675, 0.58675, 0],
            [0.39768, 0.60232, 0.5],
            [0.50243, 0.82996, 0],
            [0.70728, 0.70728, -0.5],
        ],
    )


def relatives():
    """Average occupancies, Verbitsky et al. arXiv:2606.26258, Tables S1 and S2."""
    rows = {
        "Au": (
            11.5012,
            4.297,
            0.33,
            [
                (0.29152, 0.70848, -0.5),
                (0.39232, 0.39232, 0),
                (-0.00116, 0.33415, 0),
                (0.08592, 0.08592, 0),
            ],
        ),
        "Pd": (
            11.4966,
            4.09250,
            0.50,
            [
                (0.29257, 0.70743, -0.5),
                (0.60030, 0.60030, 0.5),
                (0.49914, 0.82961, 0),
                (0.41267, 0.58733, 0),
            ],
        ),
        "Rh": (
            11.57429,
            3.95324,
            0.63,
            [
                (0.29303, 0.70697, 0.5),
                (0.40290, 0.40290, -0.5),
                (0.49567, 0.82601, 0),
                (0.41278, 0.58722, 0),
            ],
        ),
    }
    for m, (a, c, x, sites) in rows.items():
        st = Structure.from_spacegroup(
            136, Lattice.tetragonal(a, c), [{"Pb": 1 - x, "Bi": x}] * 3 + [m], sites
        )
        assert len(st) == 20 and abs(st.composition["Bi"] - x * 16) < 1e-6
        yield m, st
    ni = Structure.from_spacegroup(
        62,
        Lattice.orthorhombic(8.87104, 4.04709, 11.47988),
        [{"Pb": 0.4, "Bi": 0.6}] * 3 + ["Ni"],
        [
            (0.08654, -0.25, 0.68074),
            (0.21046, 0.75, 0.39692),
            (0.38324, 0.25, 0.59912),
            (0.08745, 0.25, 0.52078),
        ],
    )
    assert len(ni) == 16 and ni.get_space_group_info()[1] == 62
    yield "Ni", ni


def read_bins(p):
    seq = list(pickletools.genops(p.read_bytes()))
    blocks = [a for op, a, _ in seq if isinstance(a, bytes) and len(a) == 160]
    names = [a for op, a, _ in seq if "UNICODE" in op.name and a.endswith("_ord")]
    assert len(names) == len(blocks) == 67
    return names, np.frombuffer(b"".join(blocks), "<f8").reshape(-1, 20)


def describe(gp, all_pairs=False):
    sys.path.insert(0, str(gp / "src"))
    from PYGraphlets import Create_Graphlets, Graphlet_AnalyzerFixedBins2D
    from SplitGraphletSymmetryProcessor import SymmetryFeatureExtractor

    config = gp / "config"
    radii = json.loads((config / "atomic_radii.json").read_text())
    attrs = json.loads((config / "Filtered_atomic_features.json").read_text())
    sym = SymmetryFeatureExtractor(str(config / "Space_group.xls"), "Sheet3")
    grids = {
        k: read_bins(config / f"bin_centers_{k}.pkl")
        for k in ["regression", "classification"]
    }
    assert grids["regression"][0] == grids["classification"][0]
    rows = []
    entries = [
        ("Pt", e, structure(e)) for e in [-0.02, -0.01, -0.005, 0, 0.005, 0.01, 0.02]
    ]
    entries.extend((m, 0, cell) for m, cell in relatives())
    # Fixed-site counterfactuals, not refinements. One configuration per random draw.
    pd = next(st for m, st in relatives() if m == "Pd")
    rng = np.random.default_rng(20261230)
    pool = [i for i, site in enumerate(pd) if not site.is_ordered]
    assert len(pool) == 16
    for j in range(12):
        sample = pd.copy()
        bi = set(rng.choice(pool, 8, replace=False))
        for i in pool:
            sample.replace(i, "Bi" if i in bi else "Pb")
        assert sample.is_ordered and sample.composition["Bi"] == 8
        entries.append((f"Pd_ordered_{j + 1:02}", 0, sample))
    for element, strain, st in entries:
        with TemporaryDirectory() as d:
            f = Path(d) / "pt.cif"
            st.to(filename=str(f), fmt="cif")
            sf = sym.from_cif(str(f))["feature_values"]
            G = Create_Graphlets(
                Structure.from_file(f).get_primitive_structure(), radii
            )
            G.Get_1_site_graphlets()
            G.Get_2_site_graphlets()
            G.Get_3_site_graphlets()
            G.get_features(attrs)
            a = {
                "element": element,
                "strain": strain,
                "s": sf,
                "sg": SpacegroupAnalyzer(st, symprec=1e-5).get_space_group_number(),
            }
            for key, (names, bins) in grids.items():
                analyzer = Graphlet_AnalyzerFixedBins2D(
                    [G], bin_centers_2d=bins, feature_names=names, max_order=3
                )
                hist = analyzer.get_histogram_features()[1][0]
                a[key] = (
                    hist[[13, 18, 26, 30]]
                    if key == "regression" and not all_pairs
                    else hist[10:31]
                )
            rows.append(a)
    return rows


if __name__ == "__main__":
    st = structure()
    group = SpacegroupAnalyzer(st, symprec=1e-5)
    adjacent = sorted(st.get_neighbors(st[0], 3.1), key=lambda n: n.nn_distance)
    assert (
        len(st) == 20 and group.get_space_group_number() == 136 and len(adjacent) == 9
    )
    distances = [float(n.nn_distance) for n in adjacent]
    assert np.allclose(
        distances, [2.8109, 2.8252, 2.8252, 2.9488, 2.9488] + [2.9819] * 4, atol=0.0015
    )
    brute = []
    from itertools import product

    for offset in product(range(-1, 2), repeat=3):
        for site in st:
            delta = (site.frac_coords - st[0].frac_coords + offset) * [
                11.4557,
                11.4557,
                4.0836,
            ]
            distance = float(np.linalg.norm(delta))
            if 1e-6 < distance <= 3.1:
                brute.append(distance)
    assert np.allclose(sorted(brute), distances, atol=1e-9, rtol=0)
    emit(
        {
            "periodic_images_checked": 27,
            "cutoff_A": 3.1,
            "printed_Pt_Pb2_multiplicity": 1,
            "source": "https://arxiv.org/abs/2510.07373v3",
            "tables": ["S6", "S7", "S9"],
            "temperature_K": 293.15,
            "a_A": 11.4557,
            "c_A": 4.0836,
            "volume_A3": st.volume,
            "group": group.get_space_group_symbol(),
            "number": 136,
            "sites": [
                {"element": s.species_string, "frac": s.frac_coords.tolist()}
                for s in st
            ],
            "central_Pt_cart": st[0].coords.tolist(),
            "neighbors": [
                {
                    "element": n.species_string,
                    "d_A": float(n.nn_distance),
                    "displacement_A": (n.coords - st[0].coords).tolist(),
                }
                for n in adjacent
            ],
        }
    )
