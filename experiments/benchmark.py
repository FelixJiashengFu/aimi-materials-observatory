"""Compare two frozen GP-Tc checkpoints with training-only baselines on identical queries."""

import json
import re
from itertools import combinations

import numpy as np
from common import ROOT, checkout, emit
from regression import FOUR, Regression
from scipy.spatial.distance import cdist
from scipy.special import ndtri
from structure import describe

LEVELS = [50, 68, 80, 90, 95, 99]
SEED = 20261231
DRAWS = 4000
FAMILY = ["Pt", "Au", "Pd", "Rh"]
FAMILY_FORMULAS = ["PtPb3Bi", "AuPb2.68Bi1.32", "PdPb2Bi2", "RhPb1.48Bi2.52"]


def fractions(formulas):
    """L1 distance in the element simplex. Explicit zero amounts get zero mass."""
    terms = re.compile(r"([A-Z][a-z]*)([0-9]+(?:\.[0-9]+)?|)")
    elements = sorted({e for s in formulas for e, _ in terms.findall(s)})
    index = {e: i for i, e in enumerate(elements)}
    table = np.zeros((len(formulas), len(elements)))
    for i, formula in enumerate(formulas):
        pairs = terms.findall(formula)
        if "".join(a + n for a, n in pairs) != formula:
            raise ValueError(formula)
        for element, count in pairs:
            table[i, index[element]] += float(count or 1)
    assert np.all(table.sum(1) > 0)
    return table / table.sum(1, keepdims=True)


def neighbors(distance, train_labels, k=5):
    # Include every tie at the boundary to make the result independent of row order.
    limit = np.partition(distance, k - 1, axis=0)[k - 1]
    chosen = distance <= limit + 1e-12
    return train_labels @ chosen / chosen.sum(0), chosen.sum(0)


def metrics(y, p, groups, sigma=None):
    err = np.abs(p - y)
    _, group = np.unique(groups, return_inverse=True)
    mae_group = np.bincount(group, weights=err) / np.bincount(group)
    out = {
        "mae_K": float(err.mean()),
        "macro_mae_K": float(mae_group.mean()),
        "median_abs_K": float(np.median(err)),
        "r2": float(1 - (err @ err) / np.sum((y - y.mean()) ** 2)),
    }
    if sigma is not None:
        out["intervals"] = {}
        for level in LEVELS:
            alpha = 1 - level / 100
            radius = ndtri(1 - alpha / 2) * sigma
            misses = np.maximum(err - radius, 0)
            out["intervals"][str(level)] = {
                "hits": int(np.count_nonzero(err <= radius)),
                "width_K": float(np.mean(2 * radius)),
                "score_K": float(np.mean(2 * radius + 2 * misses / alpha)),
            }
    return out


def paired(y, four, pairs, groups):
    diff = np.abs(y - pairs) - np.abs(y - four)
    _, group = np.unique(groups, return_inverse=True)
    n = np.bincount(group)
    totals = np.bincount(group, weights=diff)
    idx = np.random.default_rng(SEED).integers(len(n), size=(DRAWS, len(n)))
    draws = totals[idx].sum(axis=1) / n[idx].sum(axis=1)
    return {
        "delta_mae_K": float(diff.mean()),
        "delta_percentiles_K": np.quantile(draws, [0.025, 0.975]).tolist(),
        "pairs_lower_abs": int((diff < 0).sum()),
        "four_lower_abs": int((diff > 0).sum()),
        "ties": int((diff == 0).sum()),
    }


def archived(model, y, p):
    original = np.load(model.directory / "test_preds.npy", allow_pickle=False).ravel()
    assert original.shape == y.shape and np.isfinite(original).all()
    result = metrics(y, original, model.groups[model.test])
    for field, stat in [("r2", "test_r2"), ("mae_K", "test_mae")]:
        assert abs(result[field] - model.archive[stat]) < 1e-6
    delta = np.abs(original - p)
    return {
        "test_r2": model.archive["test_r2"],
        "test_mae_K": model.archive["test_mae"],
        "recovered": result,
        "prediction_delta_K": {
            "mean_abs": float(delta.mean()),
            "max_abs": float(delta.max()),
            "p95_abs": float(np.quantile(delta, 0.95)),
        },
    }


def family_metrics(pred, reference):
    # Only the three follow-ups enter this ranking. Pt is retained as the original anchor.
    p, y = pred[1:], reference[1:]
    signs = [
        np.sign((p[i] - p[j]) * (y[i] - y[j])) for i, j in combinations(range(3), 2)
    ]
    return {
        "values_K": dict(zip(FAMILY, pred.tolist())),
        "followup_mae_K": float(np.abs(p - y).mean()),
        "followup_span_K": float(np.ptp(p)),
        "concordant": signs.count(1),
        "discordant": signs.count(-1),
        "ties": signs.count(0),
    }


def order_probabilities(mean, cov):
    """Integrate all six cones of a trivariate normal via two sequential differences."""
    from itertools import permutations

    from scipy.integrate import quad
    from scipy.special import ndtr

    keys = ("Au", "Pd", "Rh")
    probabilities = {}
    for i, j, k in permutations(range(3)):
        D = -np.diff(np.eye(3)[[i, j, k]], axis=0)
        sub = D @ cov @ D.T
        sd = np.sqrt(np.diag(sub))
        z = D @ mean / sd
        rho = sub[0, 1] / np.prod(sd)
        assert abs(rho) < 1

        def integrand(x, z=z, rho=rho):
            return (
                np.exp(-x * x / 2)
                / np.sqrt(2 * np.pi)
                * ndtr((z[1] + rho * x) / np.sqrt(1 - rho**2))
            )

        probability, error = quad(integrand, -z[0], np.inf, epsabs=1e-12, epsrel=1e-12)
        assert error < 1e-9 and 0 <= probability <= min(ndtr(z))
        probabilities[">".join(keys[u] for u in (i, j, k))] = float(probability)
    assert abs(sum(probabilities.values()) - 1) < 1e-10
    return probabilities


def pair_probabilities(model, hist, sym, cross, pred):
    """Use the joint posterior. A shared training set generally correlates new queries."""
    from scipy.linalg import solve_triangular
    from scipy.special import ndtr

    r = model.projection(hist)
    v = solve_triangular(model.L, cross, lower=True)
    latent = model.covariance(r, sym, r, sym) - v.T @ v
    assert np.linalg.eigvalsh(latent).min() > 0
    keys = ["Au", "Pd", "Rh"]
    eye = np.eye(4)
    # Rows are Au - Pd, Pd - Rh, Au - Rh, all in the measured direction.
    D = np.array([eye[1] - eye[2], eye[2] - eye[3], eye[1] - eye[3]])
    delta = D @ pred
    results = {}
    for kind, cov in (("latent", latent), ("observation", latent + model.noise * eye)):
        pair_cov = D @ cov @ D.T
        scale = np.sqrt(np.diag(pair_cov))
        z = delta / scale
        rho = pair_cov[0, 1] / (scale[0] * scale[1])
        assert abs(rho) < 1
        orders = order_probabilities(pred[1:], cov[1:, 1:])
        results[kind] = {
            "order": keys,
            "covariance_K2": cov[1:, 1:].tolist(),
            "pairs": {
                pair: {
                    "delta_K": float(d),
                    "sd_delta_K": float(s),
                    "p_positive": float(ndtr(t)),
                }
                for pair, d, s, t in zip(["Au-Pd", "Pd-Rh", "Au-Rh"], delta, scale, z)
            },
            "contrast_correlation": float(rho),
            "p_Au_gt_Pd_gt_Rh": orders["Au>Pd>Rh"],
            "order_probabilities": orders,
        }
    return results


def run(gp):
    measured = json.loads((ROOT / "evidence/gp.json").read_text())["experimental_K"]
    reference = np.array([measured[k] for k in FAMILY])
    cells = {
        row["element"]: row
        for row in describe(gp, all_pairs=True)
        if row["strain"] == 0
    }
    hist = np.array([cells[x]["regression"] for x in FAMILY])
    sym = np.array([cells[x]["s"] for x in FAMILY])
    results = {
        "split_seed": 2,
        "resampling_seed": SEED,
        "resamples": DRAWS,
        "measured_K": measured,
        "checkpoints": {},
        "groups": {},
        "family": {},
    }
    predictions, deviations, novel = {}, {}, {}
    for width in (4, 21):
        key = f"gp{width}"
        model = Regression(gp, width)
        tr, te = model.train, model.test
        y = model.y[te]
        if width == 4:
            ids = model.groups[te]
            seen = np.isin(ids, model.groups[tr])
            comp = fractions(model.formula + FAMILY_FORMULAS)
            distances = cdist(
                comp[tr],
                comp[np.r_[te, np.arange(len(model.y), len(comp))]],
                "cityblock",
            )
            control, counts = neighbors(distances, model.y[tr])
            results["composition_ties_over_five"] = int((counts[: len(te)] > 5).sum())
            results["composition_nearest_L1"] = dict(
                zip(FAMILY, distances[:, -4:].min(0).tolist())
            )
            predictions["composition5"], novel["composition5"] = (
                control[:-4],
                control[-4:],
            )
            predictions["median"] = np.full(len(te), np.median(model.y[tr]))
            novel["median"] = np.full(4, predictions["median"][0])
            fixed = (tr, te, ids, y)
            del distances
        else:
            for a, b in zip(fixed, (tr, te, model.groups[te], y)):
                np.testing.assert_array_equal(a, b)
        cross = model.kernel(tr, te)
        predictions[key], deviations[key], _ = model.posterior(cross)
        family_input = hist[:, np.array(FOUR) - 10] if width == 4 else hist
        family_cross = model.covariance(
            model.r[tr], model.s[tr], model.projection(family_input), sym
        )
        novel[key], uncertainty, share = model.posterior(family_cross)
        if width == 4:
            predictions["kernel5"], _ = neighbors(1 - cross / model.prior, model.y[tr])
            novel["kernel5"], _ = neighbors(1 - family_cross / model.prior, model.y[tr])
        predictions[f"mean{width}"] = np.full(len(te), model.mean)
        novel[f"mean{width}"] = np.full(4, model.mean)
        results["checkpoints"][key] = {
            "path": model.directory.name,
            "indices": model.indices,
            "constant_K": model.mean,
            "upstream_check": model.validate(),
            "archive": archived(model, y, predictions[key]),
            "family_sigma_obs_K": dict(zip(FAMILY, uncertainty.tolist())),
            "family_prior_share": dict(zip(FAMILY, share.tolist())),
            "contrasts": pair_probabilities(
                model, family_input, sym, family_cross, novel[key]
            ),
        }
        del model, cross

    for key, p in novel.items():
        results["family"][key] = family_metrics(p, reference)

    strata = {
        "all": np.ones(len(te), dtype=bool),
        "seen": seen,
        "unseen": ~seen,
        "low4": predictions["gp4"] <= 10,
        "high4": predictions["gp4"] > 10,
        "low21": predictions["gp21"] <= 10,
        "high21": predictions["gp21"] > 10,
    }
    for label, mask in strata.items():
        part = {
            "n": int(mask.sum()),
            "systems": len(set(ids[mask])),
            "paired_21_minus_4": paired(
                y[mask], predictions["gp4"][mask], predictions["gp21"][mask], ids[mask]
            ),
            "metrics": {},
        }
        for key, p in predictions.items():
            sd = deviations[key][mask] if key in deviations else None
            part["metrics"][key] = metrics(y[mask], p[mask], ids[mask], sd)
        results["groups"][label] = part
    return results


if __name__ == "__main__":
    emit(run(checkout("GP-Tc")))
