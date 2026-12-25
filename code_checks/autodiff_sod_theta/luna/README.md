# Derivative examples: LUNA's runs

LUNA's JAX derivatives (jax.grad, jax.jacfwd) through its production step, on the examples luna-cpp runs with hand-written
tangents and adjoints (`code_checks/autodiff_sod_theta/luna-cpp/`). The examples are on LUNA branch `autodiff-examples` (off main 60cf841),
`scripts/examples/autodiff/`. **Regression only, not external.**

## sod_theta_luna_minmod.npz

The problem: astronomix's shock-tube sensitivity setup (Storcks, Thuerey & Buck 2026, arXiv:2607.18176, sec. 5.2), as in
`code_checks/autodiff_sod_theta/luna-cpp/README.md`.

The run:
- LUNA branch autodiff-examples 328bae4, `python -m scripts.examples.autodiff.sod_theta limiter=0`;
- the scheme: MUSCL-Hancock, minmod, HLLC, FP64, the XLA kernel, `allow_first_order_faces` (no face fell back);
- jax 0.10.1 (CUDA), one A100 (Raven), SLURM 32908436, 2026-11-23.

Keys:
- **The gradient:** `J`, `g_adjoint` (jax.grad), `g_tangent` (jax.jacfwd), `ms_forward`, `ms_grad`, `ms_jacfwd`, `peak_bytes`, `device`.
- **Finite differences:** `hs`, `fd_central`, `fd_onesided`.
- **The final state and the sensitivity map:** `x`, `rho`, `u`, `P`, `dJdU0`, `J_noisy`, `dJdU0_noisy` (per unit length).
- **The inverse problem:** `starts`, `finals`, `gradients`, `histories`, `inversion_wall_s`.
