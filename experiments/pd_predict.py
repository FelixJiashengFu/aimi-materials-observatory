"""Cross histograms and symmetry features without retraining. The first row is mixed Pd."""

import json
import sys
import warnings
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import orderings
from classifier import predict
from common import ROOT, checkout
from pd_cell import load_cell
from pymatgen.core import Structure
from regression import FOUR, Regression
from structure import read_bins

ORIGIN_SHIFT = [0.137, 0.183, 0.231]


def boundary_control(cell, upstream):
    """Change only how a site is compared to its transformed periodic image."""
    missed = []
    raw = orderings.site_vector(cell, misses=missed)
    np.testing.assert_array_equal(raw, upstream)
    nearest = orderings.site_vector(cell, wrap=True)
    translated = cell.copy()
    translated.translate_sites(
        range(len(cell)), ORIGIN_SHIFT, frac_coords=True, to_unit_cell=True
    )
    # Re-run the upstream rule in an origin away from the cell boundary.
    with (
        TemporaryDirectory() as directory,
        warnings.catch_warnings(record=True) as caught,
    ):
        warnings.simplefilter("always", UserWarning)
        warnings.filterwarnings(
            "ignore", message="gcd is deprecated.*", category=FutureWarning
        )
        cif = Path(directory) / "translated.cif"
        translated.to(filename=str(cif), fmt="cif")
        other_origin = orderings.symmetry.from_cif(str(cif), symprec=orderings.TOLS[0])[
            "feature_values"
        ]
        if caught:
            raise ValueError([str(w.message) for w in caught])
    np.testing.assert_array_equal(orderings.site_vector(translated), other_origin)
    np.testing.assert_array_equal(nearest, other_origin)
    return nearest, {
        "missed_operations": len(missed),
        "example": missed[0] if missed else None,
        "upstream": raw.tolist(),
        "nearest": nearest.tolist(),
        "translated": other_origin.tolist(),
    }


def read_features(gp, path, energy):
    with np.load(path, allow_pickle=False) as f:
        assert (
            f["geometry"].item()
            == energy["geometry_sha256"]
            == orderings.digest(orderings.parent())
        )
        assert f["tolerances"].tolist() == list(orderings.TOLS)
        assert f["masks"].tolist() == [0] + orderings.assignments()
        hist, sym, groups = f["hist"], f["sym"], f["groups"]
    assert hist.shape == (orderings.N + 1, 2, 21, 20)
    assert sym.shape == (orderings.N + 1, 11) and np.isfinite(sym).all()
    assert groups.shape == (orderings.N + 1, 3)
    assert (hist.sum(-1) > 0).all()
    assert np.all(hist.sum(-1) == hist.sum(-1)[:, :1, :1])
    orderings.initialize(gp)
    extra, notices, defaults = [], [], []
    boundary, periodic = [], []
    initial_ids = {m: i for i, m in enumerate([0] + orderings.assignments())}
    for key in energy["models"]:
        for row in energy["relaxations"][key]:
            original = orderings.ordered(orderings.pd, row["mask"])
            relaxed = Structure(
                original.lattice,
                original.species,
                row["fractional"],
                validate_proximity=True,
            )
            note = {}
            extra.append(orderings.featurize(relaxed, relaxed_audit=note))
            group, raw, h = extra[-1]
            preserved = note.pop("cell")
            corrected, measurements = boundary_control(preserved, raw)
            np.testing.assert_array_equal(
                orderings.site_vector(original, wrap=True),
                sym[initial_ids[row["mask"]]],
            )
            periodic.append((group, corrected, h))
            boundary.append({"checkpoint": key, "mask": row["mask"], **measurements})
            if note:
                defaults.append(note.pop("default_inputs"))
                notices.append({"checkpoint": key, "mask": row["mask"], **note})
    extra_groups, extra_sym, extra_hist = zip(*(extra + defaults + periodic))
    return (
        np.concatenate([hist, extra_hist]),
        np.vstack([sym, extra_sym]),
        np.vstack([groups, extra_groups]),
        notices,
        boundary,
    )


def unique_inputs(counts, symmetry):
    """Identical byte strings share a solve. Equal rounded predictions need not share inputs."""
    h_id, counts_at = {}, []
    s_id, sym_at = {}, []

    def lookup(row, seen, columns):
        key = row.tobytes()
        if key not in seen:
            seen[key] = len(columns)
            columns.append(row)
        return seen[key]

    h = [lookup(row, h_id, counts_at) for row in counts]
    s = [lookup(row, s_id, sym_at) for row in symmetry]
    pairs = {}
    index = []
    for i, j in zip(h, s):
        index.append(
            [pairs.setdefault(pair, len(pairs)) for pair in [(i, j), (i, 0), (0, j)]]
        )
    return (
        np.array([counts_at[i] for i, j in pairs]),
        np.array([sym_at[j] for i, j in pairs]),
        np.array(index),
        list(pairs),
    )


def scores(gp, hist, sym, name):
    classifier = name == "classifier"
    kind = "classification" if classifier else "regression"
    _, centers = read_bins(gp / "config" / f"bin_centers_{kind}.pkl")
    indices = np.array(FOUR) if name == "gp4" else np.arange(10, 31)
    counts = hist[:, int(classifier)][:, indices - 10]
    h, s, idx, inputs = unique_inputs(counts, sym)
    print(
        name, len(h), "unique queries including controls", file=sys.stderr, flush=True
    )
    histograms = np.stack([np.broadcast_to(centers[indices], h.shape), h], axis=-1)
    if classifier:
        values, _ = predict(gp, histograms, s)
    else:
        model = Regression(gp, len(indices))
        values = np.concatenate(
            [
                model.predict(histograms[i : i + 256], s[i : i + 256])[0]
                for i in range(0, len(h), 256)
            ]
        )
    assert len(inputs) == len(values) and np.isfinite(values).all()
    return {"input_ids": inputs, "predictions": values.tolist()}, idx


def run(gp, path, energy):
    cell, orbits = load_cell()
    assert cell["geometry_sha256"] == energy["geometry_sha256"]
    hist, sym, sg, notices, boundary = read_features(gp, path, energy)
    models, ids = {}, []
    for name in ["gp4", "gp21", "classifier"]:
        model, idx = scores(gp, hist, sym, name)
        models[name] = model
        ids.append(idx)
    # A profile is a group number and three predictions for each feature intervention.
    # The first member of every triple changes both blocks, then H alone, then S alone.
    profiles = {}
    labels = []
    for row in np.column_stack([sg, *ids]).tolist():
        labels.append(profiles.setdefault(tuple(row), len(profiles)))
    profiles = list(profiles)
    assigned = dict(zip(orderings.assignments(), labels[1 : orderings.N + 1]))
    exceptions = {
        str(m): assigned[m]
        for rep, mates in orbits.items()
        for m in mates
        if assigned[m] != assigned[rep]
    }
    start = orderings.N + 1
    relaxed = {}
    for key in energy["models"]:
        n = len(energy["relaxations"][key])
        relaxed[key] = labels[start : start + n]
        start += n
    for note in notices:
        note["default_profile"] = labels[start]
        ref = energy["relaxations"][note["checkpoint"]]
        position = next(i for i, row in enumerate(ref) if row["mask"] == note["mask"])
        note["preserved_profile"] = relaxed[note["checkpoint"]][position]
        start += 1
    periodic = {}
    for key in energy["models"]:
        n = len(energy["relaxations"][key])
        periodic[key] = labels[start : start + n]
        start += n
    assert start == len(labels)

    seed = np.random.default_rng(20261230)
    previous = [
        sum(1 << int(i) for i in seed.choice(16, 8, replace=False)) for _ in range(12)
    ]
    for name, field, model, column in [
        ("gp", "mean_K", "gp4", 3),
        ("classification", "score", "classifier", 9),
    ]:
        archive = json.loads((ROOT / f"evidence/{name}.json").read_text())
        ref = [
            r[field]
            for r in archive["pt"]
            if r["element"] == "Pd" or r["element"].startswith("Pd_ordered_")
        ]
        actual = [
            models[model]["predictions"][profiles[i][column]]
            for i in [labels[0]] + [assigned[m] for m in previous]
        ]
        np.testing.assert_allclose(actual, ref, atol=1e-9, rtol=0)
    return {
        "geometry_sha256": cell["geometry_sha256"],
        "roundtrip": notices,
        "layout": ["sg_1e-5", "sg_1e-3", "sg_1e-2"]
        + [
            model + "_" + part
            for model in models
            for part in ["both", "hist_only", "sym_only"]
        ],
        "models": models,
        "profiles": profiles,
        "mixed": labels[0],
        "representatives": [[m, assigned[m]] for m in orbits],
        "exceptions": exceptions,
        "original_draws": previous,
        "relaxed_profiles": relaxed,
        "periodic_profiles": periodic,
        "boundary_audit": {"origin_shift_fractional": ORIGIN_SHIFT, "rows": boundary},
    }


if __name__ == "__main__":
    energy = json.loads(Path(sys.argv[3]).read_text())
    results = run(checkout("GP-Tc"), Path(sys.argv[2]), energy)
    print(json.dumps(results, allow_nan=False, separators=(",", ":")))
