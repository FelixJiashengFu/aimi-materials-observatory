"""Recompute the Pd aggregates from portable tables without NumPy, models or network."""

import json
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

from common import ROOT, emit
from pd_cell import load_cell

MODELS = ("gp4", "gp21", "classifier")
BLOCKS = ("both", "hist_only", "sym_only")
CUT = 0.75


def tables(directory=ROOT / "evidence"):
    cell, orbits = load_cell()
    gp = json.loads((directory / "pd-predictions.json").read_text())
    e = json.loads((directory / "pd-energy.json").read_text())
    assert cell["geometry_sha256"] == gp["geometry_sha256"] == e["geometry_sha256"]
    assert [mask for mask, _ in gp["representatives"]] == list(orbits)
    assert [row[:2] for row in e["rows"]] == [[m, len(o)] for m, o in orbits.items()]
    assert gp["layout"][3:] == [
        f"{model}_{part}" for model in MODELS for part in BLOCKS
    ]
    reps = {m: rep for rep, orbit in orbits.items() for m in orbit}
    index = dict(gp["representatives"])
    by_mask = {m: gp["exceptions"].get(str(m), index[rep]) for m, rep in reps.items()}
    assert len(by_mask) == cell["n_assignments"]
    assert all(m in by_mask for m in gp["original_draws"])
    for profile in gp["profiles"]:
        for i, name in enumerate(MODELS):
            rows = gp["models"][name]["input_ids"]
            assert len(rows) == len(gp["models"][name]["predictions"])
            a, b, c = (rows[j] for j in profile[3 + i * 3 : 6 + i * 3])
            assert a == [b[0], c[1]] and b[1] == c[0] == 0
    return cell, gp, e, orbits, by_mask


def describe(values):
    return {
        "min": min(values),
        "median": statistics.median(values),
        "max": max(values),
        "mean": statistics.mean(values),
    }


def summarize(directory=ROOT / "evidence"):
    cell, gp, energy, orbits, by_mask = tables(directory)
    masks = sorted(by_mask)
    profiles = gp["profiles"]

    def value(profile_id, model, block=0):
        idx = profiles[profile_id][3 + 3 * MODELS.index(model) + block]
        return gp["models"][model]["predictions"][idx]

    sg = [profiles[by_mask[m]][:3] for m in masks]
    out = {
        "geometry_sha256": cell["geometry_sha256"],
        "assignments": len(masks),
        "orbits": len(orbits),
        "different_profile_from_representative": len(gp["exceptions"]),
        "space_groups": dict(sorted(Counter(str(s[0]) for s in sg).items())),
        "sg_changed_at_other_tolerances": sum(len(set(s)) != 1 for s in sg),
        "cutoff_inclusive": CUT,
        "model": {},
        "relaxation": {},
    }
    for k, model in enumerate(MODELS):
        mixed = value(gp["mixed"], model)
        result = {"mixed": mixed}
        for j, block in enumerate(BLOCKS):
            index = [profiles[by_mask[m]][3 + 3 * k + j] for m in masks]
            values = [value(by_mask[m], model, j) for m in masks]
            summary = describe(values)
            summary["distinct_inputs"] = len(set(index))
            summary["min_mask"] = masks[values.index(min(values))]
            summary["max_mask"] = masks[values.index(max(values))]
            if model == "classifier":
                summary["passes"] = sum(v >= CUT for v in values)
                summary["passes_one_per_orbit"] = sum(
                    value(by_mask[m], model, j) >= CUT for m in orbits
                )
            result[block] = summary
        if model == "classifier":
            result["crossings_when_restoring_symmetry"] = sum(
                (value(i, model) >= CUT) != (value(i, model, 1) >= CUT)
                for i in by_mask.values()
            )
        result["mean_abs_interaction"] = statistics.mean(
            abs(value(i, model) - value(i, model, 1) - value(i, model, 2) + mixed)
            for i in by_mask.values()
        )
        out["model"][model] = result

    # Find two independent orbit representatives with identical input to ALL three GP models.
    classes = defaultdict(list)
    for row in energy["rows"]:
        p = profiles[by_mask[row[0]]]
        classes[tuple(p[i] for i in [3, 6, 9])].append(row)
    out["joint_input_classes_among_reps"] = len(classes)
    out["largest_joint_class"] = max(map(len, classes.values()))
    comparisons = []
    for members in classes.values():
        if len(members) >= 2:
            lo, hi = min(members, key=lambda r: r[2]), max(members, key=lambda r: r[2])
            comparisons.append((hi[2] - lo[2], lo, hi))
    _, lo, hi = max(comparisons)
    out["largest_mp1_contrast_same_gp_inputs"] = {
        "masks": [lo[0], hi[0]],
        "delta_meV_atom": [round(b - a, 6) for a, b in zip(lo[2:5], hi[2:5])],
        "predictions": {model: value(by_mask[lo[0]], model) for model in MODELS},
    }
    for model in energy["models"]:
        trials = energy["relaxations"][model]
        ids = gp["relaxed_profiles"][model]
        assert len(ids) == len(trials) == 14
        assert [t["mask"] for t in trials[:12]] == gp["original_draws"]
        assert [t["mask"] for t in trials[12:]] == [
            m for m in orbits if len(orbits[m]) == 1
        ]
        assert all(
            t["converged"] == (t["end_max_force_eV_A"] < energy["fmax_eV_A"])
            for t in trials
        )
        valid = [(by_mask[t["mask"]], i) for t, i in zip(trials, ids) if t["converged"]]
        record = {"n": len(trials), "converged": len(valid)}
        if valid:
            record.update(
                {
                    "delta_meV_atom": describe(
                        [t["delta_meV_atom"] for t in trials if t["converged"]]
                    ),
                    "max_end_force_eV_A": max(
                        t["end_max_force_eV_A"] for t in trials if t["converged"]
                    ),
                    "max_displacement_A": max(
                        t["max_displacement_A"] for t in trials if t["converged"]
                    ),
                    "abs_shift_K": {
                        key: describe(
                            [abs(value(a, key) - value(b, key)) for a, b in valid]
                        )
                        for key in MODELS[:2]
                    },
                    "cut_crossings": sum(
                        (value(a, "classifier") >= CUT)
                        != (value(b, "classifier") >= CUT)
                        for a, b in valid
                    ),
                    "sg_changed": sum(
                        profiles[a][0] != profiles[b][0] for a, b in valid
                    ),
                    "sg_sensitive": sum(
                        len(set(profiles[b][:3])) > 1 for a, b in valid
                    ),
                }
            )
        periodic = gp["periodic_profiles"][model]
        assert len(periodic) == len(ids)
        triples = [
            (by_mask[row["mask"]], direct, wrapped)
            for row, direct, wrapped in zip(trials, ids, periodic)
            if row["converged"]
        ]
        for _, direct, wrapped in triples:
            assert profiles[direct][4::3] == profiles[wrapped][4::3]
        if triples:
            record["periodic_control"] = {
                "abs_shift_K": {
                    key: describe(
                        [abs(value(a, key) - value(w, key)) for a, _, w in triples]
                    )
                    for key in MODELS[:2]
                },
                "cut_crossings": sum(
                    (value(a, "classifier") >= CUT) != (value(w, "classifier") >= CUT)
                    for a, _, w in triples
                ),
                "upstream_symmetry_changed": sum(
                    profiles[a][5] != profiles[i][5] for a, i, _ in triples
                ),
                "wrapped_symmetry_changed": sum(
                    profiles[a][5] != profiles[w][5] for a, _, w in triples
                ),
            }
        out["relaxation"][model] = record
    return out


if __name__ == "__main__":
    emit(summarize(Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "evidence"))
