# MSTAR Chain-Regularised N-body Reference Trajectories

- `pythagorean_3body/pythagorean_t20.npz`: Burrau (1913) / Szebehely & Peters (1967) planar `(3, 4, 5)` 3-body problem over `t in [0, 20]` (spanning the `t = 15.8299`, `r_min = 4.196e-4` near-collision), `gbs_relative_tolerance = 1e-13` (`max|dE/E0| = 1.27e-11`).
- `octupole_ekl_triple/octupole_ekl_flip.npz`: Naoz et al. (2011) / Li et al. (2014) hierarchical triple octupole EKL prograde-to-retrograde orbital flip (`m = [100, 5, 50]`, `a1 = 100, e1 = 0.80, a2 = 1400, e2 = 0.65, i0 = 15 deg` -> `min cos i = -0.9887`, `1 - e_max = 1.28e-04`), `gbs_relative_tolerance = 1e-12` (`max|dE/E0| = 1.70e-08`).
