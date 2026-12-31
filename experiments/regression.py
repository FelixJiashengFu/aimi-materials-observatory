"""Float64 posterior shared by the four-channel and 21-pair-channel audits."""

import hashlib
import json
import pickletools
import re
import zipfile

import numpy as np
from scipy.linalg import cho_solve, cholesky, solve_triangular
from scipy.spatial.distance import cdist
from sklearn.model_selection import train_test_split

FOUR = [13, 18, 26, 30]
PAIRS = list(range(10, 31))
WEIGHTS = {
    4: (
        "Regressor_4-2odr_all-sym",
        "91b2a66499d72f9d82c42631daa836405e018b1c4ac3f52a759d8f929c07ff1e",
    ),
    21: (
        "Regressor_all-2odr_all-sym",
        "a16150496b80337bc7cb45226571b93e7c91f4d562c1c556034c3db95ccfa1fd",
    ),
}


def verify(path, expected):
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError("Requires the exact archived bytes in the specified revision")


def read_arrays(data, idx):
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
    assert [names[j] for j in FOUR] == [
        "EA_abs_2_ord",
        "AtomicWeight_mean_2_ord",
        "Column_mean_2_ord",
        "bond_len_2_ord",
    ]
    assert len(names) == 67 and all(names[i].endswith("_2_ord") for i in PAIRS)
    return (
        h,
        np.frombuffer(b"".join(s), "<f8").reshape(-1, 11),
        np.frombuffer(b"".join(t), "<f8"),
        formula,
    )


class Regression:
    def __init__(self, gp, width):
        self.gp = gp
        name, checksum = WEIGHTS[width]
        data = gp / "data/regression_data_histogram&symmetry.pkl"
        checkpoint = gp / "src/GP_Models/Trained Models" / name / "model_state.pt"
        verify(data, "928842b90531968a21e6a4ea3a71dd09b654483415e5c7c5d57cba814b380fcd")
        verify(checkpoint, checksum)
        self.directory = checkpoint.parent
        self.archive = json.loads(
            checkpoint.with_name("performance_stats.json").read_text()
        )
        self.indices = FOUR if width == 4 else PAIRS
        h, s, y, formula = read_arrays(data, self.indices)
        with zipfile.ZipFile(checkpoint) as z:
            assert z.read("model_state/byteorder") == b"little"

            def param(i):
                return np.frombuffer(z.read(f"model_state/data/{i}"), "<f4").astype(
                    float
                )

            def positive(i):
                return np.logaddexp(0, param(i))

            noise = (positive(0) + param(1)).item()
            mean = param(3).item()
            weights, ls, signal, ard = (
                positive(4),
                positive(5),
                positive(6).item(),
                positive(7),
            )

        train, test = train_test_split(np.arange(len(y)), test_size=0.2, random_state=2)
        assert (h[..., 1] >= 0).all() and (h[..., 1].sum(-1) > 0).all()
        assert np.all(h[..., 0] == h[0, ..., 0])
        centers = h[0, ..., 0]
        mass = h[..., 1]
        counts = mass[train].sum(0)
        mu = (centers * counts).sum(-1) / counts.sum(-1)
        sd = np.sqrt((((centers - mu[:, None]) ** 2) * counts).sum(-1) / counts.sum(-1))
        assert len(weights) == len(ls) == width and len(ard) == 11
        assert np.all(sd > 0)
        self.noise, self.mean, self.weights = noise, mean, weights
        self.ls, self.signal, self.ard = ls, signal, ard
        self.centers, self.sd = centers, sd
        self.train, self.test = train, test
        self.h, self.s, self.y, self.formula = h, s, y, formula
        self.r = self.projection(h)
        self.prior = signal * weights.sum()
        assert all(re.fullmatch(r"(?:[A-Z][a-z]*[0-9.]*)+", a) for a in formula)
        self.groups = np.array(
            ["-".join(sorted(set(re.findall("[A-Z][a-z]*", a)))) for a in formula]
        )
        K = self.kernel(train, train)
        K.flat[:: len(train) + 1] += noise
        self.L = cholesky(K, lower=True, check_finite=True)
        self.alpha = cho_solve((self.L, True), y[train] - mean)

    def projection(self, h):
        assert np.allclose(h[..., 0], self.centers, atol=1e-12, rtol=0)
        mass = h[..., 1]
        assert (mass >= 0).all() and (mass.sum(-1) > 0).all()
        cdf = np.cumsum(mass / mass.sum(-1, keepdims=True), axis=-1)[..., :-1]
        return cdf * np.diff(self.centers, axis=1)[None, :, :] / self.sd[None, :, None]

    def covariance(self, ra, sa, rb, sb):
        k = np.zeros((len(ra), len(rb)))
        for j, (weight, length) in enumerate(zip(self.weights, self.ls)):
            dij = cdist(ra[:, j], rb[:, j], "cityblock")
            k += weight * np.exp(-dij / length)
        return (
            k
            * self.signal
            * np.exp(-0.5 * cdist(sa / self.ard, sb / self.ard, "sqeuclidean"))
        )

    def kernel(self, a, b):
        return self.covariance(self.r[a], self.s[a], self.r[b], self.s[b])

    def posterior(self, cross):
        pred = self.mean + cross.T @ self.alpha
        v = solve_triangular(self.L, cross, lower=True)
        reduction = (v * v).sum(axis=0)
        sigma = np.sqrt(self.prior + self.noise - reduction)
        assert np.isfinite(sigma).all() and (reduction <= self.prior + 1e-9).all()
        shares = np.array([1 - (col @ col) / self.prior for col in v.T])
        return pred, sigma, shares

    def predict(self, h, s):
        tr = self.train
        assert s.shape == (len(h), 11) and np.isfinite(s).all()
        cross = self.covariance(self.r[tr], self.s[tr], self.projection(h), s)
        return self.posterior(cross)

    def validate(self):
        from check_gp import compare

        return compare(
            self.gp,
            self.h,
            self.s,
            self.y,
            self.train,
            self.test,
            self.kernel,
            self.noise,
            self.mean,
            self.weights,
            self.ls,
            self.signal,
            self.ard,
        )
