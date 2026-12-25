# Derivative examples: luna-cpp's runs

luna-cpp's hand-written tangents and adjoints of its finite-volume step doing work: gradients, sensitivity maps and inverse problems.
The same examples run in LUNA (JAX), in `code_checks/autodiff_sod_theta/luna/`. Write-up: luna-cpp `research_notes/autodiff_examples_2026-11-23.md`
(branch `autodiff-examples`). **Regression only, not external.**

## sod_theta_cpp_minmod.npz

astronomix's shock-tube sensitivity setup (Storcks, Thuerey & Buck 2026, arXiv:2607.18176, sec. 5.2):
- the tube: [0, 1], N = 200, γ = 5/3, outflow walls, θ = (ρL, PL, uL, ρR, PR, uR) = (1, 1, 0, 0.125, 0.1, 0);
- the steps: 250 fixed steps of 8e-4 to t = 0.2, J = ½∫(ρ² + v² + P²) dx;
- the scheme: luna-cpp `FiniteVolume<1>` static, MUSCL-Hancock, minmod, HLLC, FP64.

The run:
- luna-cpp a41dfad–0a085a8 (branch autodiff-examples), voronoi-cpp 7da61fb (then the submodule pin);
- `src/examples/sod_theta.cpp` driven by `scripts/examples/sod_theta.py`;
- Raven, one A100, SLURM 32907815 (FD sweep, inversion) and 32908436 (the noisy map), 2026-11-23.

Keys:
- **The gradient:**
  - `J`, `g_adjoint` (dJ/dθ, one adjoint run), `g_tangent` (six tangent runs);
  - `ms_forward_tape`, `ms_adjoint`, `ms_six_tangents`.
- **Finite differences:** `hs`, `fd_central`, `fd_onesided` (‖g − g_FD‖/‖g‖, the closer one-sided difference per parameter).
- **The final state and the sensitivity map:**
  - `x`, `rho`, `u`, `P` (the final state);
  - `dJdU0` (N × 3: dJ/dU0 per unit length at Sod);
  - `map_checks` (cell, variable, ours, central, +h, −h differences);
  - `J_noisy`, `dJdU0_noisy`, `map_checks_noisy` (the same at Sod + 1e-3 sin(2.3 i + v)(|U0| + 1)).
- **The inverse problem** (θ from the final density, L-BFGS-B):
  - `starts`, `finals`, `gradients`, `nits`;
  - `histories` (start × evaluation × (L, θ));
  - `inversion_wall_s`.
