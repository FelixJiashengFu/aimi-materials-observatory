"""Independent float64 posterior from a fixed GP-Tc checkpoint. No training or pickle execution."""

import numpy as np
from calibration import cluster_range, evaluate
from common import checkout, emit
from regression import Regression
from scipy.special import ndtri
from structure import describe

gp = checkout("GP-Tc")
model = Regression(gp, 4)
train, test, groups = model.train, model.test, model.groups
mean = model.mean
pred, sigma, _ = model.posterior(model.kernel(train, test))
truth = model.y[test]
err = np.abs(pred - truth)
seen = np.isin(groups[test], groups[train])
levels = [0.5, 0.68, 0.8, 0.9, 0.95, 0.99]


def summary(mask):
    sel = truth[mask]
    return {
        "n": int(mask.sum()),
        "systems": len(set(groups[test][mask])),
        "mean_label_K": float(sel.mean()),
        "mae_K": float(err[mask].mean()),
        "median_abs_K": float(np.median(err[mask])),
        "r2": float(1 - np.sum(err[mask] ** 2) / np.sum((sel - sel.mean()) ** 2)),
        "mean_sigma_K": float(sigma[mask].mean()),
        "coverage_counts": {
            str(round(100 * p)): int(
                np.count_nonzero(err[mask] <= ndtri((1 + p) / 2) * sigma[mask])
            )
            for p in levels
        },
    }


report = {
    "prediction_above_10K": summary(pred > 10),
    "prediction_at_most_10K": summary(pred <= 10),
    "all": summary(np.ones(len(test), bool)),
    "seen": summary(seen),
    "unseen": summary(~seen),
}
metrics = model.archive
check = model.validate()
pilot = evaluate(err, sigma, groups[test], pred)
limits = cluster_range(err, sigma, groups[test])
assert abs(report["all"]["r2"] - metrics["test_r2"]) < 0.001
assert abs(report["all"]["mae_K"] - metrics["test_mae"]) < 0.05
crystals = describe(gp)
pt = np.array([c["regression"] for c in crystals])
m, u, shares = model.predict(pt, np.array([c["s"] for c in crystals]))
pt_result = [
    {
        "space_group": c["sg"],
        "prior_share": float(shares[i]),
        "element": c["element"],
        "strain": c["strain"],
        "mean_K": float(a),
        "sigma_obs_K": float(b),
        "weight_sum": int(c["regression"][0, :, 1].sum()),
    }
    for i, (a, b, c) in enumerate(zip(m, u, crystals))
]
measurements = {"Pt": 2.98, "Au": 4.9, "Pd": 4.2, "Rh": 3.4}
averages = {row["element"]: row["mean_K"] for row in pt_result if row["strain"] == 0}


def family(keys):
    truth = np.array([measurements[k] for k in keys])
    prediction = np.array([averages[k] for k in keys])
    return {
        "elements": keys,
        "span_K": float(np.ptp(prediction)),
        "measured_span_K": float(np.ptp(truth)),
        "gp_mae_K": float(np.abs(truth - prediction).mean()),
        "constant_mae_K": float(np.abs(truth - mean).mean()),
    }


emit(
    {
        "experimental_K": measurements,
        "family": family(["Au", "Pd", "Rh"]),
        "pt": pt_result,
        "prior_sigma_obs": float(np.sqrt(model.prior + model.noise)),
        "upstream_check": check,
        "exploratory": pilot,
        "cluster_bootstrap": limits,
        "shape": list(model.h.shape),
        "train": len(train),
        "test": len(test),
        "n_systems": len(set(groups)),
        "seed": 2,
        "noise_variance": model.noise,
        "constant_mean": mean,
        "weights": model.weights.tolist(),
        "lengths": model.ls.tolist(),
        "signal": model.signal,
        "ard": model.ard.tolist(),
        "scale": model.sd.tolist(),
        "report": report,
        "archive": metrics,
        "formula_overlap": len(
            set(np.array(model.formula)[test]) & set(np.array(model.formula)[train])
        ),
        "levels": levels,
        "quantiles": {
            "p05": float(np.quantile(pred, 0.05)),
            "p95": float(np.quantile(pred, 0.95)),
        },
    }
)
