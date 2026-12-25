# numerical-reference-solutions (formerly `luna-reference-solutions`)

Cite: [`CITATION.cff`](CITATION.cff) — Zenodo concept DOI [`10.5281/zenodo.23876670`](https://doi.org/10.5281/zenodo.23876670) (resolves across all releases, preserving citation continuity across the `luna-reference-solutions` -> `numerical-reference-solutions` rename; v1.0 is [`10.5281/zenodo.23876671`](https://doi.org/10.5281/zenodo.23876671)). Codes: [LUNA](https://github.com/Ulli1991/LUNA) (DOI [`10.5281/zenodo.23874689`](https://doi.org/10.5281/zenodo.23874689)), `luna-cpp`, and `rumi-cpp`.

Reference solutions for numerical astrophysics test suites — hydrodynamics, self-gravity, microphysics, and collisionless / collisional N-body dynamics. The repository collects what
LUNA's, `luna-cpp`'s, and `rumi-cpp`'s tests are checked against, each file with its sha256, source code and version, how it was produced, the
tests that read it and its licence terms in MANIFEST.json. Provided are: AthenaK runs from LUNA's initial
conditions at high resolution (PPMX/RK4 and PLM), reduced to the tests' metrics, for shock tubes (Shu-Osher,
Titarev-Toro, Woodward-Colella), 2D Riemann problems and the Liska-Wendroff implosion, Kelvin-Helmholtz (McNally
et al. 2012), Rayleigh-Taylor and Richtmyer-Meshkov instabilities, the Gresho vortex, sound and Jeans waves, an
isothermal atmosphere, Taylor-Green and the Evrard collapse; Arepo and mini-RAMSES runs of comoving expansion and
top-hat collapse, and Arepo white-dwarf models and one-zone nuclear burns; AMReX Microphysics outputs (Helmholtz
equation of state, aprox13 rates and right-hand side, screening, neutrino losses, helium burning, Chapman-Jouguet
detonations); pseudo-spectral Taylor-Green runs and published Brachet et al. (1983) data; Pencil Code curves
digitised from McNally et al. (2012); JAX-AMR parity outputs; a subset of the Timmes-Swesty Helmholtz table;
high-precision N-body trajectories, ensembles, and radial profiles (`nbody/`); and
LUNA's / `luna-cpp`'s / `rumi-cpp`'s own high-resolution outputs, which serve as regression references only.

References are laid out by problem, in eight groups: `<group>/<problem>/<source-code>/<file>` (N-body: `nbody/<problem>/<source-code>/<file>`). Until 2026-12 the layout was by code (`<source-code>/<problem>/<file>`); every entry of `MANIFEST.json` keeps that path as `legacy_path`, so a consumer that still asks for an old path can be served by one lookup. LUNA itself holds code only; its tests and tools find this repository through
`luna.reference_data.reference_path("<rel-path>")`, which checks every file's sha256 against
`MANIFEST.json` and fails (never skips) when the repository or a file is missing or altered.

Where LUNA looks: `$NUMERICAL_REFERENCE_SOLUTIONS`, else `$LUNA_REFERENCE_SOLUTIONS`, else a sibling checkout `../numerical-reference-solutions` (falling back to `../luna-reference-solutions`) next to the
LUNA repository, else `~/numerical-reference-solutions` (falling back to `~/luna-reference-solutions`).

## Layout

    <group>/<problem>/<source-code>/<file>
    codes/<source-code>/README.md           # provenance that covers all of one code's runs
    legacy_paths.json                       # the path each file had under the old layout

    hydro_1d/      sound_wave, sound_wave_advected, entropy_wave, simple_wave, toro, single_shock, la14379, leblanc, einfeldt,
                   noh_planar, shu_osher, titarev_toro, woodward_colella, super_tube (the v2 tube), super_tube_stages, super_tube_v1
    hydro_2d/      lw_smooth_advection, yee_vortex, gresho_vortex, isothermal_atmosphere, kh_mcnally, kt_riemann, lw_implosion,
                   rayleigh_taylor, richtmyer_meshkov
    hydro_3d/      sound_wave_3d, vortex_3d, sedov_3d, taylor_green
    gravity/       jeans_wave, evrard_periodic, cosmo_comoving
    microphysics/  helmholtz_eos, aprox13_rhs, nuclear_rates, screen5, sneut5, helium_burn, detonation_cj, burn_grid
    stellar/       wd_detonation_1d
    nbody/         figure8, pythagorean_3body, octupole_ekl_triple
    code_checks/   grid_bits, grid_verify, amr_parity_2d, autodiff_sod_theta, stellar_golden, luna_wd_validation
                   (code-against-code and frozen outputs, not reference solutions)

One directory per problem; under it one directory per code that ran it. A new run goes in `<group>/<problem>/<your-code>/`.
Example: `hydro_1d/woodward_colella/athenak/` and `hydro_1d/woodward_colella/luna/`;
`hydro_1d/super_tube/{arepo,gizmo,luna,luna-cpp}/` with the initial cells for other codes in `hydro_1d/super_tube/ic/`.
luna-cpp's 1D ladder (formerly one directory, `ladder_1d`) is filed under the problem each run belongs to.

**Every npz must hold the git hash of the code it was run with** (a scalar key named `commit`, `git_rev`, `provenance` or
`version`). `./make_manifest.sh --check` refuses a new npz without one. 19 older files do not carry one; they are listed as
`KNOWN_WITHOUT_COMMIT` in `make_manifest.py`, and that list must not grow.

The source-code directories found under the problems:

| source-code directory | what | external? |
|---|---|---|
| `athenak/` | AthenaK runs from LUNA's ICs, reduced with LUNA's test metrics (`codes/athenak/README.md` has the full provenance) | external code |
| `arepo/` | Arepo: A16 comoving cross-check (public Arepo); WD models A/A2/B and the burn grid (Arepo2_WD branch); luna-cpp's super-hard 1D tube (developers' master e6227faf, `hydro_1d/super_tube_v1/arepo/README.md`) | external code |
| `gizmo/` | GIZMO (github.com/pfhopkins/gizmo, gpu_kokkos_unified 7fe8985): luna-cpp's super-hard 1D tube with MFM and MFV (`hydro_1d/super_tube_v1/gizmo/README.md`) | external code |
| `ramses/` | mini-ramses: A16 comoving cross-check | external code |
| `microphysics/` | AMReX-Astro Microphysics 99b9b47 outputs (Helmholtz EOS, burns, CJ detonation, aprox13 RHS, screen5, sneut5, rates) | external code |
| `pencil/` | McNally, Lyra & Passy (2012) Pencil Code curves, digitised from the paper's figures | external (published) |
| `spectral/` | pseudo-spectral Taylor-Green runs (euler3d, the LUNA author's spectral code) | independent code |
| `tables/` | input table subsets (Timmes-Swesty Helmholtz table, the nodes the references touch) | external table |
| `jaxamr/` | JA4S/JAX-AMR 2D prolong/restrict parity outputs | external code |
| `luna/` | **LUNA's own high-resolution / frozen outputs: regression only, not external.** A pass against these says LUNA did not change, not that it is right (`hydro_2d/yee_vortex/luna/README.md` for the Yee vortex data) | LUNA |
| `luna-cpp/` | luna-cpp (the Voronoi moving-mesh hydro) final states: Sedov 3D, vortex and sound waves 3D, KH 2D, the 1D ladder, the super-hard 1D tube v2 (with its initial cells for other codes), the derivative examples (`code_checks/autodiff_sod_theta/luna-cpp/`, with LUNA's runs in `code_checks/autodiff_sod_theta/luna/`): regression only, not external | luna-cpp |
| `nbody/` | Collisionless & collisional N-body references (`nbody/<problem>/<source-code>/*.npz` from `ketju`, `mstar`, `scipy` DOP853, `rebound`, and `rumi-cpp` regression baselines) | external + rumi-cpp |

### N-body schema (`nbody/`)

Entries under `nbody/<problem>/<source_code>/*.npz` carry optional `"domain"` (`"hydro"` | `"nbody"`, set to `"nbody"` for `nbody/*`) and `"kind"` (`"trajectory"` | `"ensemble"` | `"profile_1d"`) fields in `MANIFEST.json` (existing hydro entries omit both fields so `MANIFEST.json` stays byte-for-byte compatible):

- **`"trajectory"`** (deterministic orbits, e.g. Kepler two-body, figure-8 three-body, Sitnikov, short-Lyapunov regularized runs): `.npz` must contain `t`, `masses`, `pos`, `vel`, `energy` (plus `provenance`).
- **`"ensemble"`** (chaotic N-body problems beyond a few Lyapunov times, e.g. Pythagorean three-body ensembles, core-collapse cluster ensembles): `.npz` must contain summary quantile arrays (e.g. `q16`/`q50`/`q84` or `*_q16`/`*_q50`/`*_q84` / `*_quantiles`).
- **`"profile_1d"`** (equilibrium or relaxed phase-space profiles, e.g. Plummer / Hernquist / King radial profiles): `.npz` must contain `r` alongside profile arrays (`rho`, `sigma2`, enclosed mass, etc.).

## Provenance and licences

`MANIFEST.json` lists every file: path, sha256, size, source code + version/commit, how it was produced
(script, SLURM job where known), problem, the LUNA tests/tools that read it, and a licence / redistribution
note **per file**. The repository is licensed CC-BY-4.0 (`LICENSE`; cite it via `CITATION.cff`); where a
file's note in MANIFEST.json gives other terms (third-party data, published figures, other codes' tables), those
take precedence. Notes that say `unknown` mark terms not yet established. Most npz files also carry their own provenance keys
(`provenance`, `git_rev`, `readme`, `arepo_commit`, ...).

Data files are byte-identical to the originals (copied from LUNA `tests/data/` at 2763e7f, from
`/ptmp/uli/jax-hydro/luna_tests/wd_research/`, `phase0/` and `a15_ext/lit/` on Raven, 2026-10-30); only
`codes/athenak/README.md` had its `tests/data/...` paths rewritten to this layout. `hydro_2d/yee_vortex/luna/` was made here after v1.0, from runs of
2026-11-05; its end states are FP64 runs stored as float32 (`hydro_2d/yee_vortex/luna/README.md`). `code_checks/grid_bits/luna/`, `hydro_3d/sedov_3d/luna/` and
`hydro_3d/sound_wave_3d/luna/` (2026-11-19) are LUNA's fixed-grid step and final states in FP64 for luna-cpp's fixed-grid mode (luna-cpp branch
`fixed-grid`, `scripts/luna_grid_bits.py` and `scripts/luna_grid_refs.py`): a few steps from a state given by an exact formula, against
which luna-cpp's grid gives the same bits; Sedov 3D at 128³ to 1e4 yr; luna-cpp's 3D sound wave at amplitudes 1e-3 and 1e-6, nx 64 and 128 (the nx 256 states, 2 x 42 MB, are not stored; their sha256 is in the manifest's provenance).
`code_checks/grid_verify/luna/` and `code_checks/grid_verify/luna-cpp/` (2026-12-02) are the 128³ agreement states of luna-cpp's fixed-grid verification against
LUNA (luna-cpp `scripts/grid_verify_a100.sh`): Sedov 3D (minmod, MC) and the 3D sound wave (MC, periodic) after 100 FP64 steps from
LUNA's initial state; LUNA's states, and luna-cpp's default (FMA) build, which agrees to rounding. luna-cpp's bit-exact build gives
LUNA's bits (sha256 in the npz), so it is not stored; cases with the same bits (floors, reflective walls) are named in the npz.

## Changing a file

Add or replace the file, extend the matching rule in `make_manifest.py` (an unmatched file or an invalid `nbody/` `.npz` schema stops the generator),
run `./make_manifest.sh` (portable across macOS and Linux; `./make_manifest.sh --check` verifies `MANIFEST.json` without writing), and commit both. A LUNA test then fails on the sha256 until the manifest and `reference-solutions.lock` are updated.

## Gaps

`GAPS.md`: per validation problem, which reference exists (exact, external, literature, LUNA-self, none) and what is missing to gate it against an independent code.

## Not here

Chemistry golden values and DVODE trajectories (`$LUNA_DATA/chemistry/chemistry_*_golden.npz`,
`chemistry_cie_trajectories.npz`, `energy_table_abhe0079_every25.npz`) exist only on Viper; the net17
trajectories (`net17*_trajectories.npz`, ~20 MB each) are on Raven's `$LUNA_DATA` but not moved yet.
