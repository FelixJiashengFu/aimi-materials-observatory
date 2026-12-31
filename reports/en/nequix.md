# Nequix | Do accurate forces imply accurate phonons?

[简体中文](../zh/nequix.md) · **English** · [Interactive report](https://felixjiashengfu.github.io/aimi-materials-observatory/en/nequix.html) · [Overview](../../README.en.md)

> At a lattice constant of 5.43 Å, three checkpoints give nearly zero forces in an ideal Si primitive cell. Their curvature along one coordinate ranges from 11.6232 to 13.2239 eV/Å². Test first derivatives, second derivatives and downstream properties separately when choosing weights.

## 01 Separate the fork from its parent

The [AI‑MI fork e997361](https://github.com/ai-materials-institute/nequix/tree/e997361234f7707e316904057fa1f77a36d2a4fa) and [original repository df1c588](https://github.com/atomicarchitects/nequix/tree/df1c5888cd30d6aab057ffd2d862a4728d3353df) share ancestor `a2fa3d0`. The [commit comparison](https://github.com/atomicarchitects/nequix/compare/df1c5888cd30d6aab057ffd2d862a4728d3353df...ai-materials-institute:e997361234f7707e316904057fa1f77a36d2a4fa) finds five commits exclusive to the fork and 60 exclusive to its parent. A recent feature on the parent branch need not be present in the screenshot's fork.

The fork's [MCP server](https://github.com/ai-materials-institute/nequix/blob/e997361234f7707e316904057fa1f77a36d2a4fa/mcp/server.py#L266-L391) accepts CIF paths or text and exposes model availability and status. The [result fields](https://github.com/ai-materials-institute/nequix/blob/e997361234f7707e316904057fa1f77a36d2a4fa/mcp/server.py#L168-L205) include total energy in eV, forces in eV/Å and Voigt stress in eV/Å³. We ran the Python calculator directly without deploying the server.

The fork includes a [lower-level Hessian function](https://github.com/ai-materials-institute/nequix/blob/e997361234f7707e316904057fa1f77a36d2a4fa/nequix/pft/hessian.py#L7-L31). The parent also exposes a JAX-only `get_hessian` method on its [ASE calculator](https://github.com/atomicarchitects/nequix/blob/df1c5888cd30d6aab057ffd2d862a4728d3353df/nequix/calculator.py#L220-L231). We loaded identical checkpoint bytes from the fork into each code tree so that comparing software did not also change the fitted model.

## 02 Forces from a scalar energy

The [original paper](https://arxiv.org/abs/2508.16067v2) reports about 700,000 parameters and 100 A100 GPU-hours of training. Two GPUs for 50 hours each give 100 GPU-hours. These are training resources, separate from the CPU inference evaluated here.

The [MP‑1 configuration](https://github.com/ai-materials-institute/nequix/blob/e997361234f7707e316904057fa1f77a36d2a4fa/configs/nequix-mp-1.yml#L110-L122) uses four layers, maximum angular momentum 3, eight radial basis functions and a 6 Å cutoff. The hidden representation is `128x0e + 64x1o + 32x2e + 32x3o`. A degree ℓ has 2ℓ+1 components, giving 128+192+160+224=704 scalar components. The e and o labels indicate inversion parity.

The [node energy path](https://github.com/ai-materials-institute/nequix/blob/e997361234f7707e316904057fa1f77a36d2a4fa/nequix/model.py#L372-L425) encodes atomic species, uses spherical harmonics for directions and a Bessel basis with smooth cutoff for radii, then aggregates equivariant messages to obtain scalar atomic contributions. Total energy is invariant to rigid translation and rotation. Forces rotate with the system.

$$
E=\sum_i E_i,\qquad F_{i\alpha}=-\partial_{i\alpha} E,\qquad
H_{i\alpha,j\beta}=-\frac{\partial F_{i\alpha}}{\partial R_{j\beta}}.
$$

The [implementation](https://github.com/ai-materials-institute/nequix/blob/e997361234f7707e316904057fa1f77a36d2a4fa/nequix/model.py#L427-L496) differentiates with respect to strain for stress as well. Add c(x−x₀)² to any potential. At x₀ its energy and force are unchanged but its curvature increases by 2c. A single energy and force evaluation at equilibrium cannot detect the difference.

## 03 What phonon fine-tuning adds

The [ICML 2026 paper](https://proceedings.mlr.press/v306/koker26a.html) matches the energy Hessian to second-order force constants from finite-displacement DFT. A supercell of N atoms has a 3N × 3N Hessian with 9N² entries. Choose a coordinate j uniformly and evaluate one column with a Hessian-vector product.

$$
He_j=\left.\frac{d}{dt}\nabla E(R+t e_j)\right|_{t=0},\qquad
L_H(j)=\frac{1}{3N}\sum_i\left|(He_j)_i-(H^{\mathrm{ref}}e_j)_i\right|.
$$

The expectation over uniformly sampled columns is the full elementwise matrix MAE. See the [column sampler](https://github.com/ai-materials-institute/nequix/blob/e997361234f7707e316904057fa1f77a36d2a4fa/nequix/pft/data.py#L8-L51) and [JVP and loss](https://github.com/ai-materials-institute/nequix/blob/e997361234f7707e316904057fa1f77a36d2a4fa/nequix/pft/train.py#L73-L127). Masks exclude padded nodes. Co-training interleaves upstream energy, force and stress examples to mitigate forgetting.

| Checkpoint | Max frequency MAE / K | Entropy MAE / J mol⁻¹ K⁻¹ | Free energy MAE / kJ mol⁻¹ | Heat capacity MAE / J mol⁻¹ K⁻¹ | Stability F1 |
|---|---:|---:|---:|---:|---:|
| Nequix MP | 24 | 32 | 12 | 6 | 0.751 |
| MP PFT with co-training | 12 | 14 | 5 | 3 | 0.748 |
| MP PFT without co-training | 10 | 11 | 4 | 2 | 0.301 |

These values appear in Tables 1 and 4 of the cited paper. The first four metrics use held-out MDR Phonon structures. The last is a separate Matbench Discovery task. Frequency is expressed in temperature-equivalent units, unrelated to a superconducting transition. The authors' average improvement of about 55% concerns a set of phonon-related errors. Dropping co-training lowers those errors but compromises stability classification. A structure-screening pipeline needs both checks.

## 04 Two derivatives of silicon

The [experiment](../../experiments/curvature.py) fixes a two-atom diamond Si primitive cell and displaces the first atom along x. We used ASE and JAX, the bundled MP checkpoints and no specialized GPU kernels. All undisplaced maximum force components were below 10⁻⁵ eV/Å. With displacement h, the central difference is

$$
H_{0x,0x}\approx\frac{F_{0x}(-h)-F_{0x}(+h)}{2h}.
$$

At h=0.005 Å with the co-trained checkpoint the forces are +0.06531418 and −0.06531435 eV/Å. Divide their difference by 0.010 Å to get 13.06285 eV/Å². Missing the minus sign in the force definition reverses the inferred curvature.

| Weights | Autodiff | Force difference at 0.005 Å | Absolute gap, all in eV/Å² |
|---|---:|---:|---:|
| MP‑1 | 11.623220 | 11.623874 | 0.000654 |
| MP‑1 PFT | 13.062716 | 13.062853 | 0.000137 |
| MP‑1 PFT without co-training | 13.223904 | 13.224165 | 0.000261 |

The [fork](../../evidence/nequix.json) and [parent](../../evidence/nequix-parent.json) autodiff components differed by less than 0.000005 eV/Å². Steps were 0.001, 0.002, 0.005, 0.010, 0.020 and 0.040 Å. Cancellation at small steps and higher-order terms at large steps make nonmonotonic errors plausible.

The co-trained value is 12.38% higher than the base model for this component. We checked two derivatives of each fitted surface. Without an independent silicon DFT reference we cannot rank their absolute accuracy. The Hessian shape is (N,N,3,3). Transpose to (N,3,N,3) before flattening into a matrix.

## 05 A single-point check on the refinement

Using PtPb₃Bi from [Tables S6–S7](https://static-content.springer.com/esm/art%3A10.1038%2Fs41563-026-02819-9/MediaObjects/41563_2026_2819_MOESM1_ESM.pdf), we fixed the cell and all positions, took the Euclidean norm of each atomic force and reported its maximum and RMS over atoms. The [script](../../experiments/forces.py) and [outputs](../../evidence/forces.json) retain element-wise maxima.

| Weights | Maximum / eV Å⁻¹ | RMS / eV Å⁻¹ | Element at maximum |
|---|---:|---:|---|
| MP‑1 | 0.32684 | 0.18627 | Pb |
| MP‑1 PFT | 0.29521 | 0.15232 | Pb |
| Without co-training | 0.16057 | 0.10922 | Pb |

The largest component change under translation was below 4.49 × 10⁻⁶ eV/Å. Net force norms were below 2 × 10⁻⁷ eV/Å. Near-zero net force permits substantial residual forces on individual atoms. A room-temperature refinement need not minimize a near-zero-temperature potential. A smaller residual alone establishes neither model accuracy nor Tc.

## 06 What a phonon calculation still requires

Organize real-space force constants by lattice translation R, mass-weight them and take the Fourier transform to form the dynamical matrix at wavevector q.

$$
D_{ij}(q)=\frac{1}{\sqrt{M_iM_j}}\sum_R\Phi_{ij}(R)e^{i q\cdot R},\qquad
D(q)e_\nu=\omega_\nu^2e_\nu .
$$

One diagonal element omits mode coupling. A displacement in a small primitive cell repeats periodically. Check translational acoustic modes at Γ, the acoustic sum rule, supercell size, displacement amplitude and the full q path. Imaginary frequencies can depend on tolerance, relaxation and temperature. A [primitive-cell linear-response preprint](https://arxiv.org/abs/2610.23545) suggests a way to investigate supercell error. Its implementation should not be assumed in this fork.

Conventional electron–phonon superconductivity also requires electronic states near the Fermi surface and coupling matrix elements. The [orbital screening study](https://arxiv.org/abs/2608.02426) includes subsequent DFPT verification as a separate stage. Do not impose an exclusively phonon-mediated mechanism on unconventional systems.

## 07 A falsifiable next check

Start with DFT forces and displacements at one consistent level of theory. Compare the fixed PtPb₃Bi refinement with relaxed geometry to separate structural and potential errors. For mixed Au, Pd and Rh derivatives, construct explicit ordered configurations and record composition mismatches. If the checkpoints disagree on the softest mode or the element carrying the largest force, defer using them to discard candidates.

See the [environment and commands](../../experiments/README.md). We verified CPU forces, curvature and translation response. This study did not retrain PFT, compute a full phonon dispersion or electron–phonon coupling, or conduct a low-temperature experiment.

## 08 Three energy rankings at fixed composition

The [second study](../../experiments/pd_energy.py) evaluates 1,674 symmetry-distinct representatives of one Pd₄Pb₈Bi₈ cell. Each energy is relative to the minimum under the same checkpoint. The spans are 22.169, 18.767 and 25.278 meV/atom. Spearman correlation between MP‑1 and PFT is 0.799. Their minima occur at 11AF and 1E96, respectively. IDs follow the [cell record](../../evidence/pd-cell.json).

All three checkpoints also relax the same 14 starting cells with fixed lattice vectors and BFGS. All 42 runs reach a maximum atomic force below 0.015 eV/Å. This verifies only the stopping criterion. Relative energies vary by model. Long-range order, competing decomposition products and free energies remain untested. Inspect the [forces, energies and final coordinates](../../evidence/pd-energy.json) and the [matched structures](ordering.md).
