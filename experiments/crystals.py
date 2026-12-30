"""Run two real implementations and an independent CDF calculation on the same input."""

import json
import re
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import torch
from common import checkout, emit
from pymatgen.core import Lattice, Structure

graph = checkout("GraphletDatabase")
gp = checkout("GP-Tc")
sys.path[:0] = [str(graph / "src"), str(gp / "src/GP_Models/sc_train_gp-main")]
from graphlet_core import (
    build_compact_feature_payload_from_cif,
    derive_dynamic_bin_centers,
    histogram_compact_feature_payload,
)
from graphlet_emd import exponential_kernel_from_emd, pairwise_material_emd_vectors
from kernels.new_sg_featurization_sg_emd_kernel import SgEMDKernelV2

torch.set_num_threads(1)
torch.manual_seed(17)


def diamond(a, element="Si"):
    return Structure.from_spacegroup(227, Lattice.cubic(a), [element], [[0, 0, 0]])


original = diamond(5.43)
translated = original.copy()
translated.translate_sites(range(len(original)), [0.13, 0.27, 0.31])
cells = {
    "Si": original,
    "Si_shift": translated,
    "Si_2x": original * [2, 1, 1],
    "Si_5.45": diamond(5.45),
    "Si_5.65": diamond(5.65),
    "Ge": diamond(5.66, "Ge"),
    "NaCl": Structure.from_spacegroup(
        225, Lattice.cubic(5.64), ["Na", "Cl"], [[0, 0, 0], [0.5, 0.5, 0.5]]
    ),
    "MgO": Structure.from_spacegroup(
        225, Lattice.cubic(4.21), ["Mg", "O"], [[0, 0, 0], [0.5, 0.5, 0.5]]
    ),
}
reference = ["Si", "Ge", "NaCl", "MgO"]
with TemporaryDirectory() as d:
    raw = {}
    for k, st in cells.items():
        f = Path(d) / (k + ".cif")
        st.to(filename=str(f), fmt="cif")
        raw[k] = build_compact_feature_payload_from_cif(str(f))
        (Path(d) / (k + ".json")).write_text(json.dumps(raw[k]))
    source = [str(Path(d) / (k + ".json")) for k in reference]
    resolution = {}
    for b in (10, 20, 40):
        spec = derive_dynamic_bin_centers(source, num_bins=b)
        material = [
            histogram_compact_feature_payload(r0, spec, strict=True)
            for r0 in raw.values()
        ]
        v0 = np.array([h["hist_array"] for h in material], dtype=float)
        i0 = material[0]["hist_names"].index("bond_len_2_ord")
        dv = pairwise_material_emd_vectors(v0, v0).numpy()
        resolution[str(b)] = {
            mat: {
                "bond_length_W1_A": float(dv[0, j, i0]),
                "changed": int((dv[0, j] > 1e-7).sum()),
                "edge_fraction": float(
                    v0[j, i0, [0, -1], 1].sum() / v0[j, i0, :, 1].sum()
                ),
            }
            for j, mat in enumerate(cells)
        }
    bins = derive_dynamic_bin_centers(source)
    hist = [
        histogram_compact_feature_payload(r, bins, strict=True) for r in raw.values()
    ]

names = hist[0]["hist_names"]
arr = np.array([h["hist_array"] for h in hist], dtype=np.float64)
assert arr.shape == (8, 79, 20, 2)
assert (arr[..., 1] >= 0).all() and (arr[..., 1].sum(-1) > 0).all()
assert np.array_equal(arr[..., 0], np.broadcast_to(arr[0, ..., 0], arr[..., 0].shape))
D = pairwise_material_emd_vectors(arr, arr).numpy()
mass = arr[..., 1] / arr[..., 1].sum(-1, keepdims=True)
cdf = mass.cumsum(-1)
width = np.diff(arr[0, ..., 0], axis=-1)
d2 = (np.abs(cdf[:, None, :, :-1] - cdf[None, :, :, :-1]) * width).sum(-1)
cdf_err = float(np.max(np.abs(D - d2)))
assert cdf_err < 1e-5
gp_map = re.findall(
    r"^\| \d+ \| `([^`]+)`", (gp / "FEATURE_INDEX_MAPPING.md").read_text(), re.MULTILINE
)[:67]
ids = [13, 18, 26, 30]
four = [gp_map[i] for i in ids]
sel = [names.index(name) for name in four]
assert set(gp_map) <= set(names)
ls = torch.tensor([1.0, 10.0, 5.0, 0.25], dtype=torch.float64)
w = torch.tensor([1.0, 0.5, 0.25, 0.75], dtype=torch.float64)
x = torch.tensor(arr[:, sel], dtype=torch.float64)
k = SgEMDKernelV2(n_sg=0, n_histogram=4, data_shape=tuple(x.shape[1:])).double()
k.weights = w
k.lengthscales = ls
with torch.no_grad():
    kgp = k.forward(x.flatten(1), x.flatten(1)).numpy()
    kgd = exponential_kernel_from_emd(
        D[:, :, sel], lengthscales=ls, weights=w, histograms_last=True
    ).numpy()
kernel_err = float(np.max(np.abs(kgp - kgd)))
assert kernel_err < 1e-5
assert np.allclose(kgp.diagonal(), 2.5)
dist = {}
for j, mat in enumerate(cells):
    idx = np.flatnonzero(D[0, j] > 1e-7)
    dist[mat] = {
        "changed_vs_Si": len(idx),
        "max_channel_W1": float(D[0, j].max()),
        "W1_selected": D[0, j, sel].tolist(),
        "kernel_vs_Si": float(kgp[0, j]),
    }
assert dist["Si_shift"]["changed_vs_Si"] == dist["Si_2x"]["changed_vs_Si"] == 0
emit(
    {
        "resolution": resolution,
        "cells": list(cells),
        "reference": reference,
        "shape": list(arr.shape),
        "channels": names,
        "extra": sorted(set(names) - set(gp_map)),
        "gp_indices": ids,
        "selected": four,
        "local_indices": sel,
        "collision_at_numeric_indices": [names[i] for i in ids],
        "lengthscales": ls.tolist(),
        "weights": w.tolist(),
        "symmetry_kernel": False,
        "cdf_max_abs": cdf_err,
        "kernel_max_abs": kernel_err,
        "kernel": kgp.tolist(),
        "by_crystal": dist,
    }
)
