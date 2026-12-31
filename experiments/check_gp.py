"""Cross-check the full algebra against GP-Tc on a small nontrivial subset."""

import sys

import gpytorch
import numpy as np
import torch


def compare(gp, h, s, y, train, test, kernel, noise, mean, weights, ls, signal, ard):
    sys.path.insert(0, str(gp / "src/GP_Models/sc_train_gp-main"))
    from models.new_sg_featurization_sg_emd_exact_gp import SgEmdExactGPModelV2
    from utils.Histo_array_scaler import Histo_Array_Scaler

    torch.set_num_threads(1)
    torch.manual_seed(8)
    scale = Histo_Array_Scaler().fit(h[train])
    tr = train[:96]
    te = test[:24]
    rows = np.r_[tr, te]
    X = torch.tensor(
        np.c_[s[rows], scale.transform(h[rows]).reshape(len(rows), -1)],
        dtype=torch.float64,
    )
    Y = torch.tensor(y[tr], dtype=torch.float64)
    model = SgEmdExactGPModelV2(
        X[: len(tr)],
        Y,
        gpytorch.likelihoods.GaussianLikelihood(),
        n_sg=11,
        map_saas_tau=None,
        n_histogram=h.shape[1],
        data_shape=h.shape[1:],
    ).double()
    with torch.no_grad():
        model.likelihood.noise = torch.tensor(noise, dtype=torch.float64)
        model.mean_module.constant = torch.tensor(mean, dtype=torch.float64)
        cov = model.covar_module
        cov.weights = torch.tensor(weights)
        cov.lengthscales = torch.tensor(ls)
        cov.sg_kernel.outputscale = torch.tensor(signal, dtype=torch.float64)
        cov.sg_kernel.base_kernel.lengthscale = torch.tensor(ard)
        model.eval()
        model.likelihood.eval()
        C = cov(X).to_dense().numpy()
        Cref = kernel(rows, rows)
        post = model.likelihood(model(X[len(tr) :]))
        mu = post.mean.numpy()
        sd = post.stddev.numpy()
    A = kernel(tr, tr) + noise * np.eye(len(tr))
    B = kernel(tr, te)
    mu_ref = mean + B.T @ np.linalg.solve(A, y[tr] - mean)
    sd_ref = np.sqrt(
        np.diag(kernel(te, te)) + noise - (B * np.linalg.solve(A, B)).sum(0)
    )
    errors = [
        float(np.max(np.abs(a - b))) for a, b in [(C, Cref), (mu, mu_ref), (sd, sd_ref)]
    ]
    assert max(errors) < 1e-5, errors
    return {
        "training": len(tr),
        "query": len(te),
        "max_kernel": errors[0],
        "max_mean_K": errors[1],
        "max_sigma_K": errors[2],
    }
