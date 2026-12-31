"""Independent standard-library checks for the two interactive studies."""

import json
import math
import statistics
import sys
from collections import Counter
from itertools import permutations
from pathlib import Path

base = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(base / "experiments"))
from pd_summary import MODELS, summarize, tables


def read(key):
    return json.loads((base / "evidence" / (key + ".json")).read_text())


def equal(a, b, tol=1e-9):
    assert math.isclose(a, b, rel_tol=tol, abs_tol=tol), (a, b)


def verify_ranking(key, model, family):
    values = family["values_K"]
    for kind, d in model["contrasts"].items():
        order = d["order"]
        assert order == ["Au", "Pd", "Rh"]
        probs = d["order_probabilities"]
        assert set(probs) == {">".join(p) for p in permutations(order)}
        assert all(0 <= v <= 1 for v in probs.values())
        equal(sum(probs.values()), 1)
        equal(probs["Au>Pd>Rh"], d["p_Au_gt_Pd_gt_Rh"])
        cov = d["covariance_K2"]
        for i, material in enumerate(order):
            assert cov[i][i] > 0
            if kind == "observation":
                equal(math.sqrt(cov[i][i]), model["family_sigma_obs_K"][material])
            for j in range(3):
                equal(cov[i][j], cov[j][i])
        for pair, info in d["pairs"].items():
            left, right = pair.split("-")
            i, j = order.index(left), order.index(right)
            delta = values[left] - values[right]
            sd = math.sqrt(cov[i][i] + cov[j][j] - 2 * cov[i][j])
            p = statistics.NormalDist().cdf(delta / sd)
            equal(info["delta_K"], delta)
            equal(info["sd_delta_K"], sd)
            equal(info["p_positive"], p)
            equal(sum(v for k, v in probs.items() if k.index(left) < k.index(right)), p)
    assert family["concordant"] == (1 if key == "gp4" else 3)


def verify_benchmark():
    b = read("benchmark")
    g = read("gp")
    assert b["measured_K"] == g["experimental_K"]
    for row in read("family-conditions")["records"]:
        assert row["Tc_K"] == b["measured_K"][row["element"]]
        equal(
            round(row["Hc2_parallel_kOe"] / row["Hc2_perpendicular_kOe"], 1),
            row["anisotropy_reported"],
        )
    for key, checkpoint in b["checkpoints"].items():
        verify_ranking(key, checkpoint, b["family"][key])
        assert len(checkpoint["indices"]) == int(key[2:])
        stats = checkpoint["archive"]
        for src, field in [("test_r2", "r2"), ("test_mae_K", "mae_K")]:
            assert abs(stats[src] - stats["recovered"][field]) < 1e-6
        for name in ["max_mean_K", "max_kernel", "max_sigma_K"]:
            assert checkpoint["upstream_check"][name] < 1e-6
    for key, f in b["family"].items():
        y = b["measured_K"]
        pred = f["values_K"]
        errors = [abs(pred[k] - y[k]) for k in ("Au", "Pd", "Rh")]
        equal(statistics.mean(errors), f["followup_mae_K"])
        assert sum(f[n] for n in ("concordant", "discordant", "ties")) == 3
    assert (b["groups"]["all"]["n"], b["groups"]["all"]["systems"]) == (865, 557)
    assert len(b["groups"]) == 7
    for group in b["groups"].values():
        n = group["n"]
        d = group["paired_21_minus_4"]
        assert d["pairs_lower_abs"] + d["four_lower_abs"] + d["ties"] == n
        m = group["metrics"]
        assert set(m) == {
            "median",
            "mean4",
            "mean21",
            "composition5",
            "kernel5",
            "gp4",
            "gp21",
        }
        equal(m["gp21"]["mae_K"] - m["gp4"]["mae_K"], d["delta_mae_K"])
        for k in ("gp4", "gp21"):
            intervals = m[k]["intervals"]
            hits = [intervals[str(level)]["hits"] for level in (50, 68, 80, 90, 95, 99)]
            assert 0 <= hits[0] <= hits[-1] <= n and hits == sorted(hits)
            for level, row in intervals.items():
                assert row["score_K"] >= row["width_K"] > 0
    all_rows = b["groups"]["all"]["metrics"]
    equal(all_rows["gp4"]["mae_K"], g["report"]["all"]["mae_K"])
    for key, count in [("gp4", 621), ("gp21", 708)]:
        assert all_rows[key]["intervals"]["95"]["hits"] == count
    for a, c in [("seen", "unseen"), ("low4", "high4"), ("low21", "high21")]:
        groups = [b["groups"][s] for s in (a, c)]
        assert sum(x["n"] for x in groups) == 865
        for m, aggregate in all_rows.items():
            equal(
                sum(x["metrics"][m]["mae_K"] * x["n"] for x in groups) / 865,
                aggregate["mae_K"],
            )
            for level, interval in aggregate.get("intervals", {}).items():
                parts = [x["metrics"][m]["intervals"][level] for x in groups]
                assert sum(v["hits"] for v in parts) == interval["hits"]
                for field in ("width_K", "score_K"):
                    equal(
                        sum(gp["n"] * part[field] for gp, part in zip(groups, parts))
                        / 865,
                        interval[field],
                    )


def verify_ordering():
    cell, d, energy, orbits, by_mask = tables()
    assert len(by_mask) == math.comb(16, 8) and len(orbits) == 1674
    assert len(cell["fractional"]) == 20
    assert Counter(map(len, orbits.values())) == {1: 2, 2: 10, 4: 112, 8: 1550}
    assert sum(cell["fixed_assignments"]) == len(orbits) * len(cell["permutations"])
    assert {k: len(v) for k, v in energy["relaxations"].items()} == dict.fromkeys(
        energy["models"], 14
    )
    for i, name in enumerate(energy["models"]):
        check = energy["checks"][name]
        assert (
            check["weights_sha256"] == read("nequix")["models"][name]["weights_sha256"]
        )
        assert check["max_mate_delta_meV_atom"] < 0.01
        rows = [r[2 + i] for r in energy["rows"]]
        assert min(rows) == 0 and all(math.isfinite(x) for x in rows)
        equal(max(rows), check["spread_meV_atom"], 1e-6)
        assert all(
            0 < t["steps"] <= energy["max_steps"] and len(t["fractional"]) == 20
            for t in energy["relaxations"][name]
        )
    for k, model in enumerate(MODELS):
        preds = d["models"][model]["predictions"]
        assert all(math.isfinite(x) for x in preds)
        if model == "classifier":
            assert all(0 <= x <= 1 for x in preds)

        def actual(pid, k=k, preds=preds):
            return preds[d["profiles"][pid][3 + 3 * k]]

        if model in ("gp4", "classifier"):
            ref = read("gp" if k == 0 else "classification")["pt"]
            recorded = [
                row["mean_K" if k == 0 else "score"]
                for row in ref
                if row["element"].startswith("Pd")
            ]
            assert len(recorded) == 13
            equal(actual(d["mixed"]), recorded[0])
            for m, p in zip(d["original_draws"], recorded[1:]):
                equal(actual(by_mask[m]), p)
        else:
            equal(
                actual(d["mixed"]),
                read("benchmark")["family"]["gp21"]["values_K"]["Pd"],
            )
    boundary = d["boundary_audit"]["rows"]
    assert len(boundary) == 42
    for n, rec in enumerate(boundary):
        name = energy["models"][n // 14]
        mask = energy["relaxations"][name][n % 14]["mask"]
        assert rec["checkpoint"] == name and rec["mask"] == mask
        assert rec["nearest"] == rec["translated"] and rec["nearest"] != rec["upstream"]
        assert rec["missed_operations"] > 0
        x, y = rec["example"]
        assert max(abs(a - b) for a, b in zip(x, y)) > 0.99
        assert max(abs(a - b - round(a - b)) for a, b in zip(x, y)) < 1e-5
        before = d["profiles"][by_mask[mask]]
        after = d["profiles"][d["relaxed_profiles"][name][n % 14]]
        periodic = d["profiles"][d["periodic_profiles"][name][n % 14]]
        assert before[:3] == after[:3] == periodic[:3]
        assert after[4::3] == periodic[4::3]
        assert before[5::3] == periodic[5::3] and before[5::3] != after[5::3]
    summary = read("pd-summary")
    assert summarize() == summary
    match = summary["largest_mp1_contrast_same_gp_inputs"]
    a, b = match["masks"]
    assert a != b and a in orbits and b in orbits
    assert d["profiles"][by_mask[a]][3:] == d["profiles"][by_mask[b]][3:]
    for r in d["roundtrip"]:
        assert r["warnings"] and r["max_shift_A"] < 1e-3
        a, b = [d["profiles"][r[k]] for k in ("default_profile", "preserved_profile")]
        if r["histograms_equal"]:
            assert a[4::3] == b[4::3]
        assert (a[5::3] == b[5::3]) == r["symmetry_equal"]
    print(
        f"{len(by_mask):,} assignments, {len(orbits):,} orbits, {len(energy['rows']) * 3:,} energies and 42 relaxation records."
    )


def verify_sources():
    from check_updates import snapshot

    file = max((base / "evidence").glob("updates-????-??-??.json"))
    state = read(file.stem)
    assert state["checked_utc"][:10] == file.stem[8:]
    checked = state["checks"]
    assert len(checked) == len({c["source"] for c in checked})
    assert {c["source"]: c["baseline"] for c in checked} == {
        s: t for s, t, _ in snapshot()
    }
    for c in checked:
        assert c["status"] == (
            "unknown"
            if "current" not in c
            else "same"
            if c["current"] == c["baseline"]
            else "review"
        )
    print(f"{len(checked)} source checks match the version registry.")


if __name__ == "__main__":
    verify_benchmark()
    verify_ordering()
    verify_sources()
