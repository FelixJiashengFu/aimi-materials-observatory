"""Exploratory post-hoc evaluation. Neither clipping nor a coverage guarantee under shift."""

import numpy as np
from scipy.special import ndtri
from sklearn.model_selection import GroupShuffleSplit


def evaluate(err, sigma, groups, pred):
    high = pred > 10
    history = {m: [] for m in ["gaussian", "constant", "scaled", "by_band"]}
    splits = GroupShuffleSplit(n_splits=100, train_size=0.5, random_state=20261230)
    for cal, ev in splits.split(err, groups=groups):
        assert not set(groups[cal]) & set(groups[ev])

        def quantile(a):
            i = int(np.ceil((len(a) + 1) * 0.95)) - 1
            return np.sort(a)[i]

        radii = {
            "gaussian": ndtri(0.975) * sigma[ev],
            "constant": np.full(len(ev), quantile(err[cal])),
            "scaled": quantile(err[cal] / sigma[cal]) * sigma[ev],
            "by_band": np.where(
                high[ev], quantile(err[cal[high[cal]]]), quantile(err[cal[~high[cal]]])
            ),
        }
        for key, radius in radii.items():
            diff = np.maximum(err[ev] - radius, 0)
            hit = err[ev] <= radius
            history[key].append(
                [
                    np.mean(hit),
                    2 * np.mean(radius),
                    np.mean(2 * radius + 40 * diff),
                    np.mean(hit[high[ev]]),
                    np.mean(hit[~high[ev]]),
                ]
            )
    metrics = [
        "coverage",
        "mean_full_width_K",
        "mean_interval_score_K",
        "above_10_coverage",
        "at_most_10_coverage",
    ]
    return {
        key: {
            m: np.quantile(np.array(a)[:, j], [0.1, 0.5, 0.9]).tolist()
            for j, m in enumerate(metrics)
        }
        for key, a in history.items()
    }


def cluster_range(err, sigma, groups):
    _uniq, inv = np.unique(groups, return_inverse=True)
    n = np.bincount(inv)
    hits = np.bincount(inv, weights=(err <= ndtri(0.975) * sigma))
    mae = np.bincount(inv, weights=err)
    rng = np.random.default_rng(20261230)
    i = rng.integers(len(n), size=(4000, len(n)))

    def pct(values):
        return np.quantile(
            values[i].sum(axis=1) / n[i].sum(axis=1), [0.025, 0.975]
        ).tolist()

    return {"group_resamples": 4000, "coverage95": pct(hits), "mae_K": pct(mae)}
