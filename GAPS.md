# Gap analysis: which validation problem has which reference (`numerical-reference-solutions`, formerly `luna-reference-solutions`)

> **Repository scope & Zenodo continuity:** This repository is transitioning from `luna-reference-solutions` to `numerical-reference-solutions` under the persistent Zenodo concept DOI [`10.5281/zenodo.23876670`](https://doi.org/10.5281/zenodo.23876670) (v1.0: `10.5281/zenodo.23876671`). Existing hydrodynamics/microphysics paths (`<problem>/<source-code>/<file>`) remain unchanged; collisionless and collisional N-body references live under `nbody/<problem>/<source-code>/<file>` with `"domain": "nbody"` and `"kind"` in `{"trajectory", "ensemble", "profile_1d"}`.

Phase B (2026-10-30): A5, A9, A10, A11 (config 3), Shu-Osher and Titarev-Toro now gate against AthenaK in LUNA's tests
(`tests/_athenak.py`); their LUNA-self references remain as labelled regressions.

Kinds: **exact** = analytic/exact solution computed in LUNA's test code; **external** = another code's output stored
here; **literature** = published numbers/curves; **LUNA-self** = LUNA's own high-resolution or frozen output
(`luna/`, regression only); **none**. "To make it an external gate" says what is missing for the test to be gated
against an independent code. Sources: LUNA `docs/TEST_PLAN.md`, `docs/WORKPLAN_A.md` (IDs A1..A19), `tests/`.
Paths are relative to this repository.

## Hard hydro (group A)

| ID | problem | gated reference in LUNA | external reference here | missing for an external gate |
|---|---|---|---|---|
| A1 | linear sound wave | exact | `hydro_1d/sound_wave/athenak/` (PLM, PPMX, 32..1024) | nothing (exact is the gate; AthenaK is context) |
| A2 | AMR seam pair | exact | none | AthenaK AMR `amr_linwave` run not done |
| A3 | LW smooth advection | exact | `hydro_2d/lw_smooth_advection/athenak/` | nothing (context) |
| A4 | Gresho static/moving | exact | `hydro_2d/gresho_vortex/athenak/` | nothing (context) |
| A5 | McNally KH | literature (Pencil curves `hydro_2d/kh_mcnally/pencil/`) + **external** field (AthenaK PPMX 4096^2, `hydro_2d/kh_mcnally/athenak/a5_ppmx_rk4_4096.npz`; LUNA van Leer within 5 % of AthenaK PLM, 3-4 % above it in V_y); LUNA-self field kept as regression | `hydro_2d/kh_mcnally/athenak/` | nothing (an AthenaK PLM run at CFL 0.8 would say whether the V_y gap is LUNA's larger time step) |
| A6 | isothermal atmosphere | exact | `hydro_2d/isothermal_atmosphere/athenak/` | nothing (context) |
| A7 | Jeans wave | exact | `gravity/jeans_wave/athenak/` | nothing (context); CFL-0.4 variant (`luna_tests/a07_a08_ak/cfl04/`) not taken |
| A8 | Evrard energy | budget (self-consistency) | `gravity/evrard_periodic/athenak/` | Arepo/Gadget Evrard not run; energy gate is a budget, no external curve gated |
| A9 | Woodward-Colella / odd-even | **external** (AthenaK PPMX 16384, `hydro_1d/woodward_colella/athenak/a9_ppmx_rk4_16384.npz`; van Leer vs AthenaK PLM matched); LUNA-self kept as regression | `hydro_1d/woodward_colella/athenak/` (PLM/PPMX/PPM4 1D 16384) | AthenaK PLM per-N fields not stored (the matched bound uses a triangle upper bound) |
| A10 | LW implosion | **external** at t = 0.045 (AthenaK PPMX 6400^2 no-FMA; van Leer vs AthenaK PLM matched); late time (t = 2.5) LUNA-self, regression only | `hydro_2d/lw_implosion/athenak/` | no converged late-time reference in either code |
| A11 | Kurganov-Tadmor 3, 6 | exact 1D wall strips; config 3 outside the core **external** (AthenaK PPMX 8192^2; van Leer vs AthenaK PLM matched); cores and config 6 LUNA-self, regression only | `hydro_2d/kt_riemann/athenak/` (PPMX 8192^2) | config 6: AthenaK PPMX rolls the slip lines up (4096 vs 8192 L1 0.044), no external laminar reference; cores do not converge in either code |
| A12 | Kamm-Timmes Sedov | closed | none | not planned |
| A13 | Rayleigh-Taylor | exact (linear growth) | `hydro_2d/rayleigh_taylor/athenak/` | nothing (context) |
| A14 | Richtmyer-Meshkov | exact (linear) | `hydro_2d/richtmyer_meshkov/athenak/` (printed by the GPU test) | nothing (context) |
| A15 | Taylor-Green inviscid / Re_eff | spectral (`hydro_3d/taylor_green/spectral/`, `hydro_3d/taylor_green/spectral/`) | `hydro_3d/taylor_green/athenak/` (K(t), Re_eff), `hydro_3d/taylor_green/spectral/` | Re 3200 spectral reference open; AthenaK raw 13 GB in `luna_tests/a15_ext/ak` not reduced beyond 256^3 |
| A16 | comoving adiabatic expansion, top-hat | exact | `gravity/cosmo_comoving/arepo/`, `gravity/cosmo_comoving/ramses/` | printed, never gated (both codes miss the gamma-7/5 term) |
| A17 | Keplerian disc | exact (steady state) | none | AthenaK pgen (point mass) not written; GIZMO IC exists (`luna_tests/lit_a17/ic_gizmo`), no GIZMO run |
| A18 | Guderley surrogate | exact (self-similar alpha) | none | AthenaK not run |
| A19 | Iliev 1 / M1 front | open | none | Iliev et al. 2006 comparison-code curves not digitised; AthenaK radiation is not M1 |

Other hydro tests: Sod/shock tubes, Riemann, Sedov, Noh (planar, multi-D), LeBlanc, Einfeldt, carbuncle, vortex,
Galilean, low Mach, well-balanced, la14379: **exact** (in LUNA's code); no external code stored, none needed for the gate.

| problem | gated reference | external reference here | missing |
|---|---|---|---|
| Shu-Osher | **external** (AthenaK PPMX 16384, `hydro_1d/shu_osher/athenak/`; van Leer vs AthenaK PLM matched); LUNA-self kept as regression | `hydro_1d/shu_osher/athenak/` (PPMX 16384 + 8192, PPMX/PLM 256..2048) | nothing |
| Titarev-Toro | **external** (AthenaK PPMX 65536, `hydro_1d/titarev_toro/athenak/`; van Leer vs AthenaK PLM matched); LUNA-self kept as regression | `hydro_1d/titarev_toro/athenak/` (PPMX 65536 + 32768, PPMX/PLM 1024..8192) | nothing |
| Yee vortex | exact (the initial state; `tests/test_hydro_accuracy_yee.py`), with a periodic-image floor | none (`hydro_2d/yee_vortex/luna/` is LUNA-self: per-limiter norms, 2D fields at 512^2, sound-wave control on the same settings; regression only, no test reads it) | AthenaK run from LUNA's ICs not done (PLM and PPMX, as for the Gresho vortex, `hydro_2d/gresho_vortex/athenak/`); the exact solution stays the gate, AthenaK would be context |
| Agertz blob / KH / RT mixing | regression only (self-bounded) | none | AthenaK blob runs exist raw (`luna_tests/blob/ak`, 203 GB, `.hst` histories); reduce the cloud-mass histories |
| site pages (sod, sedov, kh, rm, rt, a10) | - | partly (`athenak/*` for rm, rt, a10, kh) | `luna_tests/site/ak/` (22 GB raw) not reduced |

## Gravity and cosmology

| problem | gated reference | external | missing |
|---|---|---|---|
| Maclaurin spheroid, polytrope pulsation, Jeans | exact | none | none needed |
| Evrard collapse energy | budget | `gravity/evrard_periodic/athenak/` (A8) | Arepo/Gadget Evrard energy curve not run |
| DM growth, hydro-coupled cosmology, MUSIC blocks | exact (linear growth) / self-consistency | none | no Arepo/RAMSES cosmological box stored (Arepo `cosmo_l9_dmo` snapshot only referenced by a plot script) |

## Nuclear, EOS, white dwarfs

| problem | gated reference | external here | missing |
|---|---|---|---|
| Helmholtz EOS | external | `microphysics/helmholtz_eos/microphysics/`, `microphysics/helmholtz_eos/tables/` | Helmholtz table redistribution terms unknown |
| aprox13 rates, RHS, screen5, sneut5 | external | `microphysics/nuclear_rates/microphysics/`, `aprox13_rhs/`, `screen5/`, `sneut5/` | none |
| He burn, CJ detonation | external | `microphysics/helium_burn/microphysics/`, `detonation_cj/` | none |
| one-zone burn grid | none in LUNA | `microphysics/burn_grid/arepo/` (13 and 55 species) | no LUNA test reads it yet (port of Arepo `burn_grid` planned) |
| 1D WD detonation (models A, A2) | none in LUNA | `stellar/wd_detonation_1d/arepo/model_A/`, `stellar/wd_detonation_1d/arepo/model_A2/`, initial star `stellar/wd_detonation_1d/luna/` | LUNA WD pilot stalled (cold surface cell); no test; Arepo2_WD licence unknown |
| stellar runner | LUNA-self (`code_checks/stellar_golden/luna/stellar_golden.npz`) | none | regression only by design |

## Chemistry (all references outside this repository)

| problem | gated reference | where | missing |
|---|---|---|---|
| net5 / gow17 / sympy golden | chemcool-derived golden values | `$LUNA_DATA/chemistry/chemistry_net5_golden.npz` | **Viper only**; not on Raven, not here |
| net17 golden, fixed | DVODE golden | `chemistry_net17_golden.npz`, `chemistry_net17_fixed_golden.npz` | **Viper only** |
| net17 full trajectories | DVODE rtol 1e-8 | `net17_trajectories.npz`, `net17_fixed_trajectories.npz`, `net17_tight_trajectories.npz` (Raven `$LUNA_DATA`, 20.7-21.3 MB each) | not moved: above the ~20 MB per-file limit; decide (reduce or accept size) |
| CIE cooling | golden + trajectories | `chemistry_cie_golden.npz`, `chemistry_cie_trajectories.npz` | **Viper only** (`cie_trajectories_raw.npz` 8 MB on Raven is the raw input) |
| chemistry EOS (abhe 0.079) | table | `energy_table_abhe0079_every25.npz` | **Viper only** |

The chemistry tests read these through `luna.chemistry.tables.data_path` ($LUNA_DATA), which raises when a file is
missing; they are not yet routed through `luna.reference_data`.

## Radiation

| problem | gated reference | external | missing |
|---|---|---|---|
| M1 / M2 transport, ionisation, sources | exact / self-consistency | none | Iliev et al. 2006 comparison curves (A19) not stored; M2 learned-closure weights live in LUNA (`src/luna/radiation/*.npz`, model parameters, not a reference) |
| ionisation front (Iliev 1) | open | none | see A19 |

## N-body dynamics (`nbody/`, for `rumi-cpp` and LUNA collisionless/collisional tests)

Schema enforced by `make_manifest.py` (`./make_manifest.sh --check`): `nbody/<problem>/<source_code>/*.npz` with `"domain": "nbody"` and `"kind"` in `{"trajectory", "ensemble", "profile_1d"}` (`trajectory` requires `t`, `masses`, `pos`, `vel`, `energy`; `ensemble` requires summary quantile keys; `profile_1d` requires `r`).

| problem | kind | gated reference | external reference here | missing for an external gate |
|---|---|---|---|---|
| Kepler two-body (eccentric e = 0..0.999) | `trajectory` | analytic Kepler solver | none yet (`nbody/kepler/scipy/` optional sanity) | analytic is exact; high-e regularized `ketju`/`mstar` trajectory optional |
| Chenciner-Montgomery figure-8 three-body | `trajectory` | self-convergence | none yet | generate `nbody/figure8/scipy/` (DOP853 `rtol=1e-13`) and/or `mstar/nbody/figure8/` |
| Sitnikov / hierarchical triple | `trajectory` | open | none yet | generate `nbody/sitnikov/scipy/` and `nbody/hierarchical_triple/ketju/` |
| Pythagorean three-body (Burrau 1913; Szebehely & Peters 1967) | `trajectory` (t < t_Lyap) + `ensemble` (post-escape) | open | none yet | regularized `ketju`/`mstar` trajectory + perturbed ensemble quantiles (`q16`, `q50`, `q84`) |
| Plummer / Hernquist equilibrium spheres | `profile_1d` | analytic profiles | none yet | `nbody/plummer/rumi-cpp/` + `rebound`/`gadget` relaxed radial profiles |
| Cold collapse / core-collapse N-body cluster | `ensemble` | open | none yet | ensemble quantile time series (`r_lagr` / binding energy quantiles) from `mstar` / `ketju` / `rumi-cpp` |

## Not taken (exist, but superseded or raw)

- `luna_tests/a07_a08_ak/a8_*_64.npz`, `prelim/`, `cfl04/`: earlier/variant AthenaK A7/A8 reductions, superseded by `gravity/jeans_wave/athenak/`, `gravity/evrard_periodic/athenak/`.
- `luna_tests/athenak/rt/rt_ppmx_rk4_256_partial.npz`: partial, superseded by `hydro_2d/rayleigh_taylor/athenak/rt_ppmx_rk4_512.npz`.
- `luna_tests/phase0/tg_pack_*.npz`: pack-tolerance variants of `hydro_3d/taylor_green/spectral/tg_spectral_N128.npz`.
- `wd_research/arepo_refs/superseded_subsampled_table/`, `wd_research/wd_ic/wd_1p0_co_arepo_shells.npz` (Arepo-example shell construction, unclear provenance).
- `luna_tests/*/luna*.npz`: LUNA run outputs for docs/plots, not references.
