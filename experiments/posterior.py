"""Independent float64 posterior from a fixed GP-Tc checkpoint. No training or pickle execution."""

import hashlib
import json
import pickletools
import re
import zipfile

import numpy as np
from common import checkout, emit
from scipy.linalg import cho_solve, cholesky, solve_triangular
from scipy.spatial.distance import cdist
from scipy.special import ndtri
from sklearn.model_selection import train_test_split

gp = checkout("GP-Tc")
data = gp / "data/regression_data_histogram&symmetry.pkl"
checkpoint = gp / "src/GP_Models/Trained Models/Regressor_4-2odr_all-sym/model_state.pt"


def verify(path, expected):
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError("Requires the exact archived bytes in the specified revision")


verify(data, "928842b90531968a21e6a4ea3a71dd09b654483415e5c7c5d57cba814b380fcd")
verify(checkpoint, "91b2a66499d72f9d82c42631daa836405e018b1c4ac3f52a759d8f929c07ff1e")
idx = [13, 18, 26, 30]


def read_arrays():
    # Inspect literal data only. This reader intentionally supports exactly one pinned file.
    section = None
    t, s, formula, names = [], [], [], []
    with data.open("rb") as f:
        for op, v, _ in pickletools.genops(f):
            if isinstance(v, bytes):
                if len(v) == 92728000:
                    h = np.frombuffer(v, "<f8").reshape(4325, 67, 20, 2)[:, idx].copy()
                elif section == "Tc" and len(v) == 8:
                    t.append(v)
                elif section == "symmetry_features" and len(v) == 88:
                    s.append(v)
            if "UNICODE" in op.name:
                if v in [
                    "Tc",
                    "symmetry_features",
                    "symmetry_feature_names",
                    "formula",
                    "histogram_feat_names",
                    "class",
                ]:
                    section = v
                elif section == "formula":
                    formula.append(v)
                elif section == "histogram_feat_names":
                    names.append(v)
    assert len(s) == len(t) == len(formula) == 4325
    assert [names[j] for j in idx] == [
        "EA_abs_2_ord",
        "AtomicWeight_mean_2_ord",
        "Column_mean_2_ord",
        "bond_len_2_ord",
    ]
    return (
        h,
        np.frombuffer(b"".join(s), "<f8").reshape(-1, 11),
        np.frombuffer(b"".join(t), "<f8"),
        formula,
    )


h, s, y, formula = read_arrays()
with zipfile.ZipFile(checkpoint) as z:
    assert z.read("model_state/byteorder") == b"little"

    def param(i):
        return np.frombuffer(z.read(f"model_state/data/{i}"), "<f4").astype(float)

    def positive(i):
        return np.logaddexp(0, param(i))

    noise = (positive(0) + param(1)).item()
    mean = param(3).item()
    weights, ls, signal, ard = positive(4), positive(5), positive(6).item(), positive(7)

train, test = train_test_split(np.arange(len(y)), test_size=0.2, random_state=2)
assert (h[..., 1] >= 0).all() and (h[..., 1].sum(-1) > 0).all()
assert np.all(h[..., 0] == h[0, ..., 0])
centers = h[0, ..., 0]
mass = h[..., 1]
counts = mass[train].sum(0)
mu = (centers * counts).sum(-1) / counts.sum(-1)
sd = np.sqrt((((centers - mu[:, None]) ** 2) * counts).sum(-1) / counts.sum(-1))
# One-dimensional EMD = weighted L1 distance between cumulative masses.
cdf = np.cumsum(mass / mass.sum(-1, keepdims=True), axis=-1)[..., :-1]
r = cdf * np.diff(centers, axis=1)[None, :, :] / sd[None, :, None]
from structure import describe

crystals = describe(gp)
pt = np.array([c["regression"] for c in crystals])
assert np.allclose(pt[..., 0], centers)
ptm = pt[..., 1]
ptcdf = np.cumsum(ptm / ptm.sum(-1, keepdims=True), axis=-1)[..., :-1]
r = np.concatenate(
    [r, ptcdf * np.diff(centers, axis=1)[None, :, :] / sd[None, :, None]]
)
s = np.vstack([s, [c["s"] for c in crystals]])


def kernel(a, b):
    k = np.zeros((len(a), len(b)))
    for j in range(4):
        dij = cdist(r[a, j], r[b, j], "cityblock")
        k += weights[j] * np.exp(-dij / ls[j])
    return k * signal * np.exp(-0.5 * cdist(s[a] / ard, s[b] / ard, "sqeuclidean"))


K = kernel(train, train)
K.flat[:: len(train) + 1] += noise
L = cholesky(K, lower=True, check_finite=True)
del K
alpha = cho_solve((L, True), y[train] - mean)
cross = kernel(train, test)
pred = mean + cross.T @ alpha
v = solve_triangular(L, cross, lower=True)
sigma = np.sqrt(signal * weights.sum() + noise - (v * v).sum(axis=0))
assert np.isfinite(sigma).all()
truth = y[test]
err = np.abs(pred - truth)
assert all(re.fullmatch(r"(?:[A-Z][a-z]*[0-9.]*)+", a) for a in formula)
groups = np.array(
    ["-".join(sorted(set(re.findall("[A-Z][a-z]*", a)))) for a in formula]
)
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
metrics = json.loads(checkpoint.with_name("performance_stats.json").read_text())
from calibration import cluster_range, evaluate
from check_gp import compare

check = compare(gp, h, s, y, train, test, kernel, noise, mean, weights, ls, signal, ard)
pilot = evaluate(err, sigma, groups[test], pred)
limits = cluster_range(err, sigma, groups[test])
assert abs(report["all"]["r2"] - metrics["test_r2"]) < 0.001
assert abs(report["all"]["mae_K"] - metrics["test_mae"]) < 0.05
B = kernel(train, np.arange(len(y), len(r)))
z = solve_triangular(L, B, lower=True)
m = mean + B.T @ alpha
u = np.sqrt(signal * weights.sum() + noise - (z * z).sum(0))
pt_result = [
    {
        "space_group": c["sg"],
        "prior_share": float(1 - (z[:, i] @ z[:, i]) / (signal * weights.sum())),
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
        "prior_sigma_obs": float(np.sqrt(signal * weights.sum() + noise)),
        "upstream_check": check,
        "exploratory": pilot,
        "cluster_bootstrap": limits,
        "shape": list(h.shape),
        "train": len(train),
        "test": len(test),
        "n_systems": len(set(groups)),
        "seed": 2,
        "noise_variance": noise,
        "constant_mean": mean,
        "weights": weights.tolist(),
        "lengths": ls.tolist(),
        "signal": signal,
        "ard": ard.tolist(),
        "scale": sd.tolist(),
        "report": report,
        "archive": metrics,
        "formula_overlap": len(
            set(np.array(formula)[test]) & set(np.array(formula)[train])
        ),
        "levels": levels,
        "quantiles": {
            "p05": float(np.quantile(pred, 0.05)),
            "p95": float(np.quantile(pred, 0.95)),
        },
    }
)
