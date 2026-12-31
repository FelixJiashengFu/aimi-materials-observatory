"""Directly featurize every 8:8 ordering of the fixed Pd cell, including symmetry mates."""

import argparse
import hashlib
import json
import sys
import warnings
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations
from math import comb
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from common import checkout
from pymatgen.core import Structure
from pymatgen.symmetry.analyzer import SpacegroupAnalyzer
from structure import read_bins, relatives

TOLS = (1e-5, 1e-3, 1e-2)
N = comb(16, 8)


def parent():
    cell = dict(relatives())["Pd"]
    assert cell.is_valid() and tuple(cell.pbc) == (True, True, True)
    assert cell.composition.as_dict() == {"Pd": 4, "Pb": 8, "Bi": 8}
    assert [j for j, site in enumerate(cell) if not site.is_ordered] == list(range(16))
    assert all(site.species.as_dict() == {"Pb": 0.5, "Bi": 0.5} for site in cell[:16])
    return cell


def assignments():
    return sorted(
        sum(1 << i for i in positions) for positions in combinations(range(16), 8)
    )


def permutations(cell):
    """Each row maps old site index to new. Factor out operations with identical action."""
    symmetry = SpacegroupAnalyzer(cell, symprec=TOLS[0], angle_tolerance=5)
    ops = symmetry.get_symmetry_operations()
    assert symmetry.get_space_group_number() == 136 and len(ops) == 16
    result = set()
    for op in ops:
        coords = op.operate_multi(cell.frac_coords)
        dist = cell.lattice.get_all_distances(coords, cell.frac_coords)
        mapping = dist.argmin(axis=1)
        assert dist.min(axis=1).max() < 1e-7
        assert sorted(mapping[:16]) == list(range(16))
        assert sorted(mapping[16:]) == list(range(16, 20))
        result.add(tuple(map(int, mapping[:16])))
    return sorted(result)


def ordered(cell, mask):
    sample = cell.copy()
    if mask:
        assert 0 < mask < 65536 and mask.bit_count() == 8
        for i in range(16):
            sample.replace(i, "Bi" if mask >> i & 1 else "Pb")
        assert sample.is_ordered and sample.composition == cell.composition
    return sample


def initialize(gp):
    global pd, grids, radii, attrs, symmetry
    sys.path.insert(0, str(gp / "src"))
    from SplitGraphletSymmetryProcessor import SymmetryFeatureExtractor

    pd = parent()
    cfg = gp / "config"
    grids = [
        read_bins(cfg / f"bin_centers_{key}.pkl")
        for key in ("regression", "classification")
    ]
    assert grids[0][0] == grids[1][0] and all(
        n.endswith("_2_ord") for n in grids[0][0][10:31]
    )
    radii = json.loads((cfg / "atomic_radii.json").read_text())
    attrs = json.loads((cfg / "Filtered_atomic_features.json").read_text())
    symmetry = SymmetryFeatureExtractor(str(cfg / "Space_group.xls"), "Sheet3")


def features(mask):
    return featurize(ordered(pd, mask))


def featurize(cell, *, relaxed_audit=None):
    from pymatgen.io.cif import CifParser

    groups = [
        SpacegroupAnalyzer(cell, symprec=t, angle_tolerance=5).get_space_group_number()
        for t in TOLS
    ]
    with TemporaryDirectory() as d, warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", UserWarning)
        warnings.filterwarnings(
            "ignore", message="gcd is deprecated.*", category=FutureWarning
        )
        file = Path(d) / "pd.cif"
        cell.to(filename=str(file), fmt="cif")
        sym = symmetry.from_cif(str(file), symprec=TOLS[0])["feature_values"]
        loaded = Structure.from_file(file)
        assert loaded.composition == cell.composition
        assert np.allclose(loaded.lattice.abc, cell.lattice.abc, rtol=0, atol=1e-7)
        distances = cell.lattice.get_all_distances(cell.frac_coords, loaded.frac_coords)
        delta = float(distances.min(axis=1).max())
        if relaxed_audit is not None:
            np.testing.assert_array_equal(site_vector(loaded), sym)
        if relaxed_audit is not None and delta >= 1e-7:
            # Rounding near 1/3 or 2/3 can move a fitted coordinate. Compare the actual
            # model inputs, retaining the warning even when both encodings agree.
            messages = sorted({str(w.message) for w in caught})
            if not messages or not all(
                "rounded to ideal values" in m for m in messages
            ):
                raise ValueError(messages)
            caught.clear()
            parser = CifParser(file, frac_tolerance=0)
            exact = parser.parse_structures(primitive=False, on_error="raise")[0]
            assert not parser.warnings and exact.composition == cell.composition
            full = cell.lattice.get_all_distances(cell.frac_coords, exact.frac_coords)
            assert full.min(axis=1).max() < 1e-7
            assert all(
                site.species == exact[i].species
                for site, i in zip(cell, full.argmin(axis=1))
            )
            default_groups = [
                SpacegroupAnalyzer(
                    loaded, symprec=t, angle_tolerance=5
                ).get_space_group_number()
                for t in TOLS
            ]
            exact_groups = [
                SpacegroupAnalyzer(
                    exact, symprec=t, angle_tolerance=5
                ).get_space_group_number()
                for t in TOLS
            ]
            assert exact_groups == groups
            default_hist = pair_counts(loaded)
            exact_hist = pair_counts(exact)
            exact_sym = site_vector(exact)
            relaxed_audit.update(
                max_shift_A=delta,
                warnings=messages,
                histograms_equal=bool(np.array_equal(exact_hist, default_hist)),
                symmetry_equal=bool(np.array_equal(exact_sym, sym)),
                default_inputs=(default_groups, sym, default_hist),
            )
            if caught:
                raise ValueError([str(w.message) for w in caught])
            relaxed_audit["cell"] = exact
            return exact_groups, exact_sym, exact_hist
        else:
            assert delta < 1e-7
        assert all(
            site.species == loaded[i].species
            for site, i in zip(cell, distances.argmin(axis=1))
        )
        if caught:
            raise ValueError([str(w.message) for w in caught])
    if relaxed_audit is not None:
        relaxed_audit["cell"] = loaded
    return groups, sym, pair_counts(loaded)


def site_vector(cell, wrap=False, misses=None):
    """Recompute the pinned extractor's average on a structure read without idealization."""
    import spglib

    operations = SpacegroupAnalyzer(
        cell, symprec=TOLS[0], angle_tolerance=5
    ).get_symmetry_operations()
    vectors = []
    for xyz in cell.frac_coords % 1:
        rotations = []
        for op in operations:
            target = op.operate(xyz) % 1
            nearest = target - np.rint(target - xyz)
            direct = np.allclose(target, xyz, atol=TOLS[0])
            periodic = np.allclose(nearest, xyz, atol=TOLS[0])
            if misses is not None and periodic and not direct:
                misses.append((xyz.tolist(), target.tolist()))
            if periodic if wrap else direct:
                rotations.append(op.rotation_matrix.round().astype(int))
        symbol = spglib.get_pointgroup(rotations)[0]
        vectors.append(symmetry._pg_feature_map.get(symbol, [0.0] * 11))
    return np.mean(vectors, axis=0)


def pair_counts(loaded):
    from PYGraphlets import Create_Graphlets, Graphlet_AnalyzerFixedBins2D

    graph = Create_Graphlets(loaded.get_primitive_structure(), radii)
    # Both checkpoints use only order-two features. Leave all other channels untouched.
    graph.Get_2_site_graphlets()
    graph.get_features(attrs)
    hist = []
    for names, bins in grids:
        analyzer = Graphlet_AnalyzerFixedBins2D(
            [graph], bin_centers_2d=bins[10:31], feature_names=names[10:31], max_order=2
        )
        counts = analyzer.get_histogram_features()[1][0, :, :, 1]
        total = counts.sum(-1)
        assert total[0] > 0 and (total == total[0]).all()
        assert np.array_equal(counts, counts.astype(np.uint16))
        hist.append(counts.astype(np.uint16))
    return hist


def digest(cell):
    data = np.round(np.r_[cell.lattice.matrix, cell.frac_coords], 8)
    return hashlib.sha256(data.astype("<f8").tobytes()).hexdigest()


def generate(gp, output, workers):
    masks = [0] + assignments()
    groups = np.empty((N + 1, len(TOLS)), dtype=np.int16)
    sym = np.empty((N + 1, 11))
    hist = np.empty((N + 1, 2, 21, 20), dtype=np.uint16)
    with ProcessPoolExecutor(workers, initializer=initialize, initargs=(gp,)) as pool:
        for i, row in enumerate(pool.map(features, masks, chunksize=8)):
            groups[i], sym[i], hist[i] = row
            if i % 256 == 0 or i == N:
                print(f"{i}/{N} assignments", file=sys.stderr, flush=True)
    assert np.isfinite(sym).all()
    with output.open("xb") as stream:
        np.savez_compressed(
            stream,
            masks=np.array(masks, dtype=np.uint16),
            groups=groups,
            sym=sym,
            hist=hist,
            geometry=digest(parent()),
            tolerances=TOLS,
        )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("inputs", type=Path)
    cli.add_argument("output", type=Path)
    cli.add_argument("--workers", type=int, default=1)
    args = cli.parse_args()
    if args.output.exists():
        cli.error("Choose a new file for the feature archive.")
    generate(checkout("GP-Tc"), args.output, args.workers)
