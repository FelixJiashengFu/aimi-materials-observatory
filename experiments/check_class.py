"""Compare the unwhitened probit equations on a reduced inducing set to the original class."""

import numpy as np
from scipy.special import ndtr


def compare_class(Z, X, q, C, const, w, ls, amp, scale, kernel, P, Q):
    import gpytorch
    import torch
    from models.class_emd_gp_w_sg import EmdSgGpClassificationModel

    torch.set_num_threads(1)
    torch.manual_seed(8)
    m, n = 64, 20
    t = lambda x: torch.as_tensor(x, dtype=torch.float64)
    model = EmdSgGpClassificationModel(t(Z[:m]), n_batches_emd_kernel=None).double()
    likelihood = gpytorch.likelihoods.BernoulliLikelihood().double()
    with torch.no_grad():
        model.mean_module.constant = t(const)
        cov = model.covar_module
        cov.weights = t(w)
        cov.lengthscales = t(ls)
        cov.sg_kernel.outputscale = t(amp[0])
        cov.sg_kernel.base_kernel.lengthscale = t(scale)
        strategy = model.variational_strategy
        strategy.variational_params_initialized.fill_(1)
        strategy._variational_distribution.variational_mean.copy_(t(q[:m]))
        strategy._variational_distribution.chol_variational_covar.copy_(t(C[:m, :m]))
        strategy.jitter_val = 1e-4
        model.eval()
        likelihood.eval()
        u = likelihood(model(t(X[:n]))).mean.numpy()
    K = kernel(Z[:m], Z[:m], P[:m], P[:m]) + np.eye(m) * 1e-4
    B = kernel(Z[:m], X[:n], P[:m], Q[:n])
    A = np.linalg.solve(K, B)
    mu = const + A.T @ (q[:m] - const)
    var = amp * w.sum() - (A * B).sum(axis=0) + ((C[:m, :m].T @ A) ** 2).sum(axis=0)
    delta = float(np.abs(u - ndtr(mu / np.sqrt(1 + var))).max())
    assert delta < 1e-5, delta
    return {"inducing": m, "query": n, "max_probability_delta": delta}
