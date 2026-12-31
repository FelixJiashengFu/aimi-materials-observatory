"""Inspect the frozen binary model. Use its 1,024 saved inducing inputs; compute only marginal probabilities."""

import hashlib
import json
import pickletools
import sys
import zipfile

import numpy as np
from common import checkout, emit
from scipy.linalg import cho_factor, cho_solve
from scipy.spatial.distance import cdist
from scipy.special import ndtr
from sklearn.metrics import confusion_matrix, roc_auc_score
from sklearn.model_selection import train_test_split


def predict(gp, pt, query_sym, *, crystals=None):
    """Return query scores and, if requested, the original held-out audit."""
    path = gp / "data/classification_data_3DSCnonsc_labeled.pkl"
    ck = gp / "src/GP_Models/Trained Models/Classifier_2odr_all-sym/model_state.pt"
    assert (
        hashlib.sha256(path.read_bytes()).hexdigest()
        == "ace863e7dbfd9d737972afc458abdf23b9cfab875d8bd5e57d760325f671a956"
    )
    assert (
        hashlib.sha256(ck.read_bytes()).hexdigest()
        == "2ba7b1a7b7b845395c89cf21c8502c387d1314968b2d59ac8eb49ba2658e2ca7"
    )
    sys.path.insert(0, str(gp / "src/GP_Models/sc_train_gp-main"))
    from utils.Histo_array_scaler import Histo_Array_Scaler

    x, y, s = [], [], []
    in_labels = False
    with path.open("rb") as f:
        for op, a, pos in pickletools.genops(f):
            if a == "label":
                in_labels = True
            elif a == "cif":
                in_labels = False
            elif in_labels and op.name == "BININT1":
                y.append(a)
            if isinstance(a, bytes):
                if len(a) == 6720:
                    x.append(a)
                if len(a) == 88:
                    s.append(a)
    assert len(x) == len(y) == len(s) == 5735
    h = np.frombuffer(b"".join(x), "<f8").reshape(-1, 21, 20, 2)
    sg = np.frombuffer(b"".join(s), "<f8").reshape(-1, 11)
    labels = np.array(y)
    tr, te = train_test_split(np.arange(len(y) - 2), test_size=0.2, random_state=2)
    assert pt.shape == (len(query_sym), 21, 20, 2) and query_sym.shape[1:] == (11,)
    assert np.allclose(pt[..., 0], h[0, ..., 0])
    sg = np.vstack([sg, query_sym])
    scaled = Histo_Array_Scaler().fit(h[tr]).transform(np.concatenate([h, pt]))
    features = np.c_[sg, scaled.reshape(len(sg), -1)].astype("<f4").astype(float)
    with zipfile.ZipFile(ck) as z:

        def raw(i):
            return np.frombuffer(z.read(f"model_state/data/{i}"), "<f4").astype(float)

        Z = raw(0).reshape(1024, 851)
        q = raw(2)
        C = np.tril(raw(3).reshape(1024, 1024))
        const = raw(4).item()
        w, ls, amp, scale = (np.logaddexp(0, raw(i)) for i in range(5, 9))
    X = features[np.r_[te, np.arange(len(y), len(sg))]]

    def projection(a):
        hist = a[:, 11:].reshape(-1, 21, 20, 2)
        b = hist[..., 0]
        f = hist[..., 1]
        assert np.all(f >= 0) and (f.sum(-1) > 0).all()
        cdf = np.cumsum(f / f.sum(-1, keepdims=True), -1)
        return (cdf[..., :-1] * np.diff(b, axis=2)), b

    P, bz = projection(Z)
    Q, bx = projection(X)
    assert np.all(bz == bz[0]) and np.all(bx == bx[0])
    gap = float(np.abs(bz[0] - bx[0]).max())

    def kernel(a, b, p, r):
        k = np.zeros((len(a), len(b)))
        for j in range(21):
            k += w[j] * np.exp(-cdist(p[:, j], r[:, j], "cityblock") / ls[j])
        return (
            k
            * amp
            * np.exp(-0.5 * cdist(a[:, :11] / scale, b[:, :11] / scale, "sqeuclidean"))
        )

    # If the checkpoint uses different bin midpoints, integrate CDFs on the merged grid.
    if gap > 0:
        a, b = [], []
        for j in range(21):
            grids = [bz[0, j], bx[0, j]]
            grid = np.unique(np.hstack(grids))
            for values, centers, result in zip([Z, X], grids, [a, b]):
                f = values[:, 11:].reshape(-1, 21, 20, 2)[:, j, :, 1]
                cdf = np.c_[
                    np.zeros(len(f)), np.cumsum(f / f.sum(-1, keepdims=True), axis=-1)
                ]
                result.append(
                    cdf[:, np.searchsorted(centers, grid[:-1], side="right")]
                    * np.diff(grid)
                )
        d = max(t.shape[1] for t in a)
        P, Q = [
            np.stack([np.pad(t, ((0, 0), (0, d - t.shape[1]))) for t in m], axis=1)
            for m in [a, b]
        ]
    K = kernel(Z, Z, P, P)
    B = kernel(Z, X, P, Q)
    K.flat[:: len(Z) + 1] += 1e-4
    A = cho_solve(cho_factor(K), B)
    mu = const + A.T @ (q - const)
    var = amp * w.sum() - (B * A).sum(axis=0) + ((C.T @ A) ** 2).sum(axis=0)
    assert var.min() > -1e-4
    prob = ndtr(mu / np.sqrt(1 + np.maximum(var, 0)))
    scores = prob[len(te) :]
    if crystals is None:
        return scores, None
    pt_result = [
        {"element": c["element"], "strain": c["strain"], "score": float(p)}
        for c, p in zip(crystals, scores)
    ]
    prob = prob[: len(te)]
    target = labels[te]

    def metrics(cut):
        tn, fp, fn, tp = (
            confusion_matrix(target, prob >= cut, labels=[0, 1]).ravel().tolist()
        )
        return {
            "cut": cut,
            "tn": tn,
            "fp": fp,
            "fn": fn,
            "tp": tp,
            "accuracy": (tp + tn) / len(te),
            "precision": tp / (tp + fp) if tp + fp else None,
            "recall": tp / (tp + fn),
            "specificity": tn / (tn + fp),
            "npv": tn / (tn + fn) if tn + fn else None,
        }

    from check_class import compare_class

    validation = compare_class(Z, X, q, C, const, w, ls, amp, scale, kernel, P, Q)
    return scores, {
        "upstream_check": validation,
        "pt": pt_result,
        "rows": len(y),
        "base": len(y) - 2,
        "positives": int(labels[:-2].sum()),
        "train": len(tr),
        "test": len(te),
        "inducing_input_max_delta": float(np.max(np.abs(Z - features[tr[:1024]]))),
        "midpoint_gap": gap,
        "auroc": roc_auc_score(target, prob),
        "brier": float(np.mean((prob - target) ** 2)),
        "thresholds": [metrics(c) for c in (0.25, 0.4, 0.5, 0.6, 0.7, 0.75, 0.8, 0.9)],
        "archive": json.loads(ck.with_name("performance.json").read_text()),
    }


if __name__ == "__main__":
    from structure import describe

    gp = checkout("GP-Tc")
    crystals = describe(gp)
    _, audit = predict(
        gp,
        np.array([c["classification"] for c in crystals]),
        np.array([c["s"] for c in crystals]),
        crystals=crystals,
    )
    emit(audit)
