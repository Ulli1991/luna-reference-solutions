#!/usr/bin/env python3
"""Regenerate or check MANIFEST.json portably on macOS and Linux (stdlib only)."""
from __future__ import annotations

import argparse
import fnmatch
import hashlib
import json
import os
import re
import sys
import zipfile
from pathlib import Path

AK_LIC = (
    "AthenaK is BSD-3-Clause; these are the LUNA author's own AthenaK runs, reduced; "
    "no third-party data terms known"
)
AK_VER = (
    "AthenaK 886dd2a + branch luna_ic (6f269fe4, c0d1427d, c52f88f0), binary build_gpu_lunaic "
    "sha256 e40b2abd...877b; per-run commits, binary, SLURM job, node and GPU in the npz key "
    "'provenance'; see codes/athenak/README.md"
)
AK_VER_MG = (
    "AthenaK branch luna_ic_mg 7f1c7989 (upstream c5a0d7f9 + luna_ic), binary build_gpu_lunaic_mg "
    "sha256 fd151e3a...97f2 (self-gravity); see codes/athenak/README.md and the npz key 'provenance'"
)
AK_HOW = (
    "AthenaK runs from LUNA's ICs (pgen luna_ic, LUNA tools/athenak/), reduced with LUNA's test "
    "metrics by LUNA tools/athenak_refs.py reduce; Raven A100, FP64, HLLC"
)
AK_TOOLS = "tools/athenak_refs.py;tools/athenak_summary.py"
AK_HOW_TUBE = (
    "AthenaK runs from LUNA's test ICs (pgen luna_ic; LUNA tools/athenak_refs.py prep so/tt), "
    "the tests' N run 2026-10-15 for the site pages (luna_tests/site/ak), the PPMX reference and "
    "its half-N run 2026-10-30 (luna_tests/phase_b/ak, SLURM 31699054-31699056); reduced by LUNA "
    "tools/athenak_refs.py reduce so/tt (final rho per N, L1/L2 against the PPMX reference and "
    "LUNA's MC 2^16); Raven A100, FP64, HLLC, CFL 0.4, dfloor = pfloor = 1e-8"
)
LUNA_LIC = "LUNA's own output (BSD-3-Clause, as LUNA)"
MP_VER = "AMReX-Astro/Microphysics@99b9b47cdb6d0d459deefeacdd4d78639bbd5f93 (key 'source' in the JSON)"
MP_HOW = (
    "compiled and run outside LUNA from Microphysics sources "
    "(LUNA tools/helmholtz_reference.py and the 'source'/'inputs' keys in the JSON)"
)
MP_LIC = "Microphysics is BSD-3-Clause; the underlying Timmes routines / rate fits: terms unknown"
WD_LIC = (
    "CC-BY-4.0: the LUNA author's own runs with the non-public Arepo2_WD branch, outputs only "
    "(no source code; its Config.sh and param.txt are not published); cite Arepo (Springel 2010) "
    "and the white-dwarf branch"
)
WD_VER = (
    "Arepo branch Arepo2_WD def96e2ab9d59d3f37acea81f5829b4e45b7cec9 "
    "(npz key arepo_commit; configuration on request, npz key configuration_note)"
)

LCPP_VER = "luna-cpp branch hydro-once 1811898 (HLLC with fewer divisions), voronoi-cpp 6ead543; npz key 'provenance'"
LCPP_HOW = (
    "luna-cpp final run states (npz keys 'run', 'provenance'); jobs and setup in luna-cpp "
    "docs/measurements.md, 'Faces once by the owner, R14 and cheaper fluxes'; Raven A100"
)
LCPP_LIC = "luna-cpp's own output (BSD-3-Clause, as luna-cpp)"

TUBE_HOW = (
    "luna-cpp's super-hard 1D tube (luna-cpp research_notes/super_tube_2026-11-10.md, "
    "scripts/problems_1d.py main 2d08e1e: exact cell averages on N equal-volume cells), N 4096 "
    "and 32768, states at t = 0.1 and 2; driver /raven/u/uli/luna-cpp-tube-codes/scripts "
    "(tube_codes.py, run_one.sh); Raven CPU (Xeon 8360Y, gcc 14, OpenMPI 4); walls, settings, "
    "Config.sh, param.txt, SLURM jobs and wall times per file in the npz key 'provenance'; "
    "L1 per stage in keys l1_<stage> (luna-cpp scripts/super_tube.py's norm)"
)
ATUBE_VER = (
    "Arepo (V. Springel), developers' repository git@bitbucket.org:volkerspringel/arepo.git, "
    "master e6227fafc3eac20a0cab07222ae0de6e8118d12c, unmodified (the version of the "
    "arepo-1d-tests outputs), 1D Voronoi mesh (ONEDIMS), exact Riemann solver, CourantFac 0.4 "
    "with TREE_BASED_TIMESTEPS, FORCE_EQUAL_TIMESTEPS, ENLARGE_DYNAMIC_RANGE_IN_TIME; "
    "mirrored line for the reflecting wall"
)
ATUBE_LIC = (
    "CC-BY-4.0 for these outputs: the LUNA author's own runs, outputs only (no source code); "
    "Arepo itself is GPL-3.0 (Springel 2010; Weinberger, Springel and Pakmor 2020), run from the "
    "developers' repository (bitbucket volkerspringel/arepo, master e6227faf); cite Arepo"
)
GTUBE_VER = (
    "GIZMO (P. F. Hopkins), github.com/pfhopkins/gizmo, default branch gpu_kokkos_unified "
    "7fe89853c117e1ad817ef20cfc0e71e8b731d16d (2026-11-17), unmodified, Kokkos 4.6.01 OpenMP "
    "backend on CPU; BOX_SPATIAL_DIMENSION=1, MFM or MFV, CourantFac 0.2, FORCE_EQUAL_TIMESTEPS; "
    "reflecting wall as the mirror plane of the line and its mirror image, open wall replaced by "
    "an ambient pad (npz key 'provenance')"
)
GTUBE_LIC = (
    "CC-BY-4.0 for these outputs: the LUNA author's own runs, outputs only (no source code); "
    "GIZMO itself is GPL-3.0 (github.com/pfhopkins/gizmo); cite Hopkins (2015, MNRAS 450, 53)"
)

NBODY_DOMAINS = {"hydro", "nbody"}
NBODY_KINDS = {"trajectory", "ensemble", "profile_1d"}
TRAJECTORY_REQUIRED_KEYS = {"t", "masses", "pos", "vel", "energy"}
ENSEMBLE_QUANTILE_HINTS = ("q16", "q50", "q84", "median", "quantiles", "p16", "p50", "p84")
PROFILE_1D_REQUIRED_KEYS = {"r"}

EXCLUDED_ROOT_FILES = {
    "MANIFEST.json",
    "make_manifest.sh",
    "make_manifest.py",
    "README.md",
    "GAPS.md",
    "LICENSE",
    "CITATION.cff",
}


class ManifestError(RuntimeError):
    """Raised when provenance rules or archive schemas are violated."""


def _match(path: str, pattern: str) -> bool:
    """Bash `case` glob match (`*` matches across `/`)."""
    return fnmatch.fnmatchcase(path, pattern)


def _strip_prefix(text: str, prefix: str) -> str:
    return text.removeprefix(prefix)


def _strip_suffix(text: str, suffix: str) -> str:
    return text.removesuffix(suffix)


def _gizmo_scheme(basename: str) -> str:
    if basename.startswith("gizmo_mfm"):
        return "MFM"
    if basename.startswith("gizmo_mfv"):
        return "MFV"
    return ""


_COMMIT_KEY = re.compile(r"commit|git_rev|provenance|version")
_COMMIT_HASH = re.compile(r"(?<![0-9a-f])[0-9a-f]{7,40}(?![0-9a-f])")

# npz files added before the rule "every run holds the git hash of the code it was run with" that do not
# carry one. Do not add to this list: a new file without a hash is refused.
KNOWN_WITHOUT_COMMIT: frozenset[str] = frozenset({
    "autodiff_examples/luna-cpp/sod_theta_cpp_minmod.npz",
    "autodiff_examples/luna/sod_theta_luna_minmod.npz",
    "cosmo_a16_xcheck/arepo/arepo.npz",
    "cosmo_a16_xcheck/ramses/ramses.npz",
    "nbody/octupole_ekl_triple/mstar/octupole_ekl_flip.npz",
    "nbody/pythagorean_3body/mstar/pythagorean_t20.npz",
    "stellar/luna/stellar_golden.npz",
    "stellar/luna/stellar_golden_v2.npz",
    "super_tube_v2/luna-cpp/ic/super_tube_v2_ic_32768.npz",
    "super_tube_v2/luna-cpp/ic/super_tube_v2_ic_4096.npz",
    "super_tube_v2/luna-cpp/ic/super_tube_v2_m0_ic_32768.npz",
    "super_tube_v2/luna-cpp/ic/super_tube_v2_m0_ic_4096.npz",
    "wd_initial_model/luna/wd_1p0_co_B_profile.npz",
    "wd_validation/luna/detonation_hydro_co_cpu.128.npz",
    "wd_validation/luna/detonation_hydro_co_cpu.256.npz",
    "wd_validation/luna/detonation_hydro_co_cpu.512.npz",
    "wd_validation/luna/detonation_hydro_he_cpu.128.npz",
    "wd_validation/luna/detonation_hydro_he_cpu.256.npz",
    "wd_validation/luna/detonation_hydro_he_cpu.64.npz",
})


def npz_has_commit(file_path: Path) -> bool:
    """True if a scalar key named like commit / git_rev / provenance / version holds a git hash (7-40 hex digits).

    A text check only: it cannot tell that the hash is the right one, or that every code involved is named."""
    with zipfile.ZipFile(file_path) as zf:
        for name in zf.namelist():
            if not _COMMIT_KEY.search(name.removesuffix(".npy")):
                continue
            raw = zf.read(name)
            if len(raw) > 1 << 20:
                continue
            for text in (raw.decode("latin-1"), raw.decode("utf-32-le", errors="ignore") if len(raw) % 4 == 0 else "",
                         raw[len(raw) % 4:].decode("utf-32-le", errors="ignore")):
                if _COMMIT_HASH.search(text):
                    return True
    return False


def npz_keys(file_path: Path) -> set[str]:
    """Extract array keys from a .npz archive using stdlib zipfile."""
    try:
        with zipfile.ZipFile(file_path, "r") as zf:
            names = zf.namelist()
    except zipfile.BadZipFile as exc:
        raise ManifestError(f"{file_path}: invalid .npz zip archive ({exc})") from exc
    return {
        name.removesuffix(".npy")
        for name in names
        if not name.endswith("/")
    }


def infer_nbody_kind(basename: str, keys: set[str]) -> str:
    """Infer N-body dataset kind (`trajectory`, `ensemble`, or `profile_1d`) and validate keys."""
    lower = basename.lower()
    if "ensemble" in lower or any(k in keys for k in ENSEMBLE_QUANTILE_HINTS) or any(
        k.endswith(("_q16", "_q50", "_q84", "_p16", "_p50", "_p84", "_quantiles")) for k in keys
    ):
        kind = "ensemble"
    elif "profile" in lower or ("r" in keys and not TRAJECTORY_REQUIRED_KEYS.issubset(keys)):
        kind = "profile_1d"
    else:
        kind = "trajectory"
    validate_nbody_npz_keys(basename, kind, keys)
    return kind


def validate_nbody_npz_keys(label: str, kind: str, keys: set[str]) -> None:
    """Validate N-body .npz array keys according to dataset kind."""
    if kind not in NBODY_KINDS:
        raise ManifestError(f"{label}: invalid kind {kind!r} (expected one of {sorted(NBODY_KINDS)})")
    if kind == "trajectory":
        missing = sorted(TRAJECTORY_REQUIRED_KEYS - keys)
        if missing:
            raise ManifestError(
                f"{label}: N-body trajectory .npz missing required keys {missing} (found {sorted(keys)})"
            )
    elif kind == "ensemble":
        has_quantiles = any(k in keys for k in ENSEMBLE_QUANTILE_HINTS) or any(
            k.endswith(("_q16", "_q50", "_q84", "_p16", "_p50", "_p84", "_quantiles")) for k in keys
        )
        if not has_quantiles:
            raise ManifestError(
                f"{label}: N-body ensemble .npz must contain summary quantile keys "
                f"(e.g. q16/q50/q84 or *_quantiles; found {sorted(keys)})"
            )
    elif kind == "profile_1d":
        missing = sorted(PROFILE_1D_REQUIRED_KEYS - keys)
        if missing:
            raise ManifestError(
                f"{label}: N-body profile_1d .npz missing required keys {missing} (found {sorted(keys)})"
            )


def _nbody_meta(rel_path: str, full_path: Path) -> dict[str, object]:
    """Provenance and schema validation for `nbody/<source_code>/<problem>/<file>`."""
    parts = rel_path.split("/")
    if len(parts) < 3:
        raise ManifestError(
            f"nbody path {rel_path!r} must follow nbody/<source_code>/<problem>/<file> "
            f"(or nbody/<source_code>/README.md)"
        )
    source_code = parts[1]
    basename = parts[-1]

    lic_map = {
        "ketju": "CC-BY-4.0 for reduced reference outputs; cite Rantala et al. (2017, ApJ 840, 53; KETJU)",
        "mstar": "CC-BY-4.0 for reduced reference outputs; cite Rantala et al. (2020, MNRAS 492, 4131; MSTAR)",
        "scipy": "CC-BY-4.0 (SciPy DOP853 reference integration; SciPy is BSD-3-Clause)",
        "dop853": "CC-BY-4.0 (SciPy DOP853 reference integration; SciPy is BSD-3-Clause)",
        "rumi-cpp": "rumi-cpp's own output (BSD-3-Clause, as rumi-cpp)",
        "rebound": "CC-BY-4.0 for reduced reference outputs; REBOUND is GPL-3.0 (Rein & Liu 2012, A&A 537, A128)",
    }
    licence = lic_map.get(
        source_code,
        f"CC-BY-4.0 for reference outputs from {source_code} (see file provenance)",
    )

    if len(parts) == 3 and basename == "README.md":
        return {
            "source_code": source_code,
            "version": "see file",
            "produced_by": f"hand-written provenance of nbody/{source_code}/",
            "problem": f"all {source_code} N-body problems",
            "used_by": ["rumi-cpp", "LUNA N-body validation"],
            "licence": licence,
            "domain": "nbody",
        }

    if len(parts) < 4:
        raise ManifestError(
            f"nbody path {rel_path!r} must follow nbody/<source_code>/<problem>/<file>"
        )

    problem = "/".join(parts[2:-1])
    if basename == "README.md":
        return {
            "source_code": source_code,
            "version": "see file",
            "produced_by": f"hand-written provenance of nbody/{source_code}/{problem}/",
            "problem": problem,
            "used_by": ["rumi-cpp", "LUNA N-body validation"],
            "licence": licence,
            "domain": "nbody",
        }

    version_note = f"{source_code} (exact version, integrator tolerances, and commit in npz key 'provenance')"
    produced_by = f"{source_code} high-precision N-body reference for {problem} (details in npz key 'provenance')"
    used_by = ["rumi-cpp", "LUNA N-body validation"]

    extra: dict[str, object] = {"domain": "nbody"}
    if basename.endswith(".npz"):
        keys = npz_keys(full_path)
        extra["kind"] = infer_nbody_kind(basename, keys)

    return {
        "source_code": source_code,
        "version": version_note,
        "produced_by": produced_by,
        "problem": problem,
        "used_by": used_by,
        "licence": licence,
        **extra,
    }


HYDRO_CODES = {
    "arepo", "athenak", "gizmo", "jaxamr", "luna", "luna-cpp", "microphysics", "pencil", "ramses", "spectral", "tables",
}


def legacy_path(rel_path: str) -> str:
    """The path a file had before the repository was laid out by problem (schema 1).

    Now:    <problem>/<source-code>/<file>, nbody/<problem>/<source-code>/<file>, codes/<source-code>/README.md
    Before: <source-code>/<problem>/<file>, nbody/<source-code>/<problem>/<file>, [nbody/]<source-code>/README.md
    The provenance rules in meta() are written against the old paths, and consumers that still ask for an old
    path can be served through the manifest's legacy_path field."""
    parts = rel_path.split("/")
    if parts[0] == "codes" and len(parts) == 3:
        code = parts[1]
        return f"{code}/{parts[2]}" if code in HYDRO_CODES else f"nbody/{code}/{parts[2]}"
    if parts[0] == "nbody":
        if len(parts) < 4:
            raise ManifestError(f"nbody path {rel_path!r} must follow nbody/<problem>/<source_code>/<file>")
        return "/".join(["nbody", parts[2], parts[1]] + parts[3:])
    if len(parts) < 3:
        raise ManifestError(f"path {rel_path!r} must follow <problem>/<source_code>/<file>")
    if parts[1] not in HYDRO_CODES:
        raise ManifestError(f"{rel_path}: unknown source code directory {parts[1]!r}")
    return "/".join([parts[1], parts[0]] + parts[2:])


def meta(rel_path: str, root: Path) -> dict[str, object]:
    """Map a file's legacy path (see legacy_path) to its manifest provenance metadata."""
    p = legacy_path(rel_path)
    b = os.path.basename(p)

    if p.startswith("nbody/"):
        return _nbody_meta(p, root / rel_path)

    def row(code: str, ver: str, how: str, prob: str, used: str, lic: str) -> dict[str, object]:
        return {
            "source_code": code,
            "version": ver,
            "produced_by": how,
            "problem": prob,
            "used_by": used.split(";"),
            "licence": lic,
        }

    if p == "athenak/README.md":
        return row("athenak", "see file", "hand-written provenance of the AthenaK references (moved from LUNA tests/data/athenak/README.md)", "all athenak problems", AK_TOOLS, AK_LIC)
    if _match(p, "athenak/jeans_wave/*"):
        return row("athenak", AK_VER_MG, AK_HOW, "jeans_wave (A7)", AK_TOOLS, AK_LIC)
    if _match(p, "athenak/evrard/*"):
        return row("athenak", AK_VER_MG, AK_HOW, "evrard (A8)", f"tools/site_data.py;{AK_TOOLS}", AK_LIC)
    if _match(p, "athenak/richtmyer_meshkov/*"):
        return row("athenak", AK_VER, AK_HOW, "richtmyer_meshkov (A14)", f"tests/test_hydro_hard_richtmyer_meshkov.py;tools/site_data.py;{AK_TOOLS}", AK_LIC)
    if p == "athenak/taylor_green/tg_ppmx_rk4_reeff.npz":
        return row("athenak", "AthenaK c52f88f0 (binary build_gpu_lunaic), LUNA 61c23351; npz key provenance", "LUNA tools/athenak_refs.py reduce tg, SLURM 31083046 (luna_tests/phase0/report.md): Re_eff, D per N", "taylor_green (A15 Re_eff)", "none (tabulated in docs/TEST_PLAN.md)", AK_LIC)
    if _match(p, "athenak/taylor_green/*"):
        return row("athenak", AK_VER, AK_HOW, "taylor_green (A15)", f"tools/site_data.py;{AK_TOOLS}", AK_LIC)
    if _match(p, "athenak/mcnally_kh/*"):
        sub = os.path.dirname(_strip_prefix(p, "athenak/"))
        return row("athenak", AK_VER, AK_HOW, f"{sub} (A5)", f"tests/test_hydro_hard_mcnally_kh.py;tools/site_data.py;{AK_TOOLS}", AK_LIC)
    if _match(p, "athenak/woodward_colella/*"):
        return row("athenak", AK_VER, AK_HOW, "woodward_colella (A9)", f"tests/test_hydro_hard_woodward_colella.py;{AK_TOOLS}", AK_LIC)
    if _match(p, "athenak/lw_implosion/*"):
        return row("athenak", AK_VER, AK_HOW, "lw_implosion (A10)", f"tests/test_hydro_hard_implosion.py;{AK_TOOLS}", AK_LIC)
    if _match(p, "athenak/kt_riemann/*"):
        return row("athenak", AK_VER, AK_HOW, "kt_riemann (A11)", f"tests/test_hydro_hard_kt_riemann.py;{AK_TOOLS}", AK_LIC)
    if _match(p, "athenak/shu_osher/*"):
        return row("athenak", AK_VER, AK_HOW_TUBE, "shu_osher", "tests/test_hydro_hard_shu_osher.py;tools/athenak_refs.py", AK_LIC)
    if _match(p, "athenak/titarev_toro/*"):
        return row("athenak", AK_VER, AK_HOW_TUBE, "titarev_toro", "tests/test_hydro_hard_titarev_toro.py;tools/athenak_refs.py", AK_LIC)
    if _match(p, "athenak/*"):
        sub = os.path.dirname(_strip_prefix(p, "athenak/"))
        return row("athenak", AK_VER, AK_HOW, sub, AK_TOOLS, AK_LIC)
    if _match(p, "arepo/cosmo_a16_xcheck/*"):
        return row("arepo", "Arepo public 1fc135a (Raven, Intel 19.1.2, IMPI 2019.8, DOUBLEPRECISION=1); details in npz key 'readme'", "LUNA tools/a16_xcheck.py (ICs from LUNA's comoving tests, outputs reduced)", "cosmo_a16_xcheck (A16: comoving adiabatic expansion, top-hat)", "tests/test_cosmo_a16_xcheck.py;tools/a16_xcheck.py", "Arepo is GPL-3.0; data are the LUNA author's own runs; no third-party data terms known")
    if _match(p, "ramses/cosmo_a16_xcheck/*"):
        return row("ramses", "mini-ramses 55daaa5 (Raven, gfortran, MPI); details in npz key 'readme'", "LUNA tools/a16_xcheck.py (ICs from LUNA's comoving tests, outputs reduced)", "cosmo_a16_xcheck (A16)", "tests/test_cosmo_a16_xcheck.py;tools/a16_xcheck.py", "unknown (mini-ramses licence not checked); data are the LUNA author's own runs")
    if _match(p, "arepo/wd_model_A/*"):
        stem = _strip_prefix(_strip_suffix(b, ".npz"), "arepo_wd_A_")
        return row("arepo", WD_VER, "Arepo 1D-spherical WD runs from LUNA model A (ics_A.hdf5 built by wd_research/wd_ic/build_wd_ic_A.py), reduced to 1D profiles + global series; /ptmp/uli/jax-hydro/luna_tests/wd_research/arepo_runs", f"wd_detonation model A ({stem})", "none in LUNA yet (wd_research/luna_runs/compare.py)", WD_LIC)
    if _match(p, "arepo/wd_model_A2/*"):
        stem = _strip_prefix(_strip_suffix(b, ".npz"), "arepo_wd_A2_")
        return row("arepo", WD_VER, "Arepo 1D-spherical WD runs from LUNA model A2 (ics_A2.hdf5 built by wd_research/wd_ic/build_wd_ic_A2.py), reduced to 1D profiles + global series; /ptmp/uli/jax-hydro/luna_tests/wd_research/arepo_runs", f"wd_detonation model A2 ({stem})", "none in LUNA yet (wd_research/luna_runs/compare.py)", WD_LIC)
    if _match(p, "arepo/wd_model_B/*"):
        stem = _strip_prefix(_strip_suffix(b, ".npz"), "arepo_wd_B_")
        return row("arepo", WD_VER, "Arepo 1D-spherical WD runs from LUNA model B (ics_B.hdf5 built by wd_research/wd_ic/build_wd_ic_B.py from wd_coulomb/wd_ic_B/wd_1p0_co_B_profile.npz: A2 core, envelope T(rho) falling to the 1.9e6 K ambient so P_surface = P_ambient, smooth Coulomb), reduced to 1D profiles + global series; /ptmp/uli/jax-hydro/luna_tests/wd_research/arepo_runs", f"wd_detonation model B ({stem})", "none in LUNA yet (wd_research/luna_runs/compare.py)", WD_LIC)
    if p == "arepo/super_tube/README.md":
        return row("arepo", "see file", "hand-written provenance and comparison notes of arepo/super_tube/ and gizmo/super_tube/", "super_tube (luna-cpp's super-hard 1D tube)", "none in LUNA; luna-cpp comparison", ATUBE_LIC)
    if _match(p, "arepo/super_tube/*"):
        return row("arepo", ATUBE_VER, TUBE_HOW, "super_tube (luna-cpp's super-hard 1D tube)", "none in LUNA; luna-cpp comparison", ATUBE_LIC)
    if p == "gizmo/super_tube/README.md":
        return row("gizmo", "see file", "hand-written provenance of gizmo/super_tube/", "super_tube (luna-cpp's super-hard 1D tube)", "none in LUNA; luna-cpp comparison", GTUBE_LIC)
    if _match(p, "gizmo/super_tube/*/*"):
        branch_dir = os.path.basename(os.path.dirname(p))
        if branch_dir.endswith("_gpu"):
            branch_str = branch_dir[:-4] + " (A100, Kokkos CUDA)"
        else:
            branch_str = branch_dir
        scheme = _gizmo_scheme(b)
        return row("gizmo", f"GIZMO (P. F. Hopkins), github.com/pfhopkins/gizmo, branch {branch_str}, unmodified; commit and build per file in the npz keys branch, commit, provenance", f"{TUBE_HOW}; t = 0.1 only", f"super_tube (luna-cpp's super-hard 1D tube), {scheme}", "none in LUNA; luna-cpp comparison", GTUBE_LIC)
    if _match(p, "gizmo/super_tube/*"):
        scheme = _gizmo_scheme(b)
        return row("gizmo", GTUBE_VER, TUBE_HOW, f"super_tube (luna-cpp's super-hard 1D tube), {scheme}", "none in LUNA; luna-cpp comparison", GTUBE_LIC)
    if p == "gizmo/super_tube_v2/README.md":
        return row("gizmo", "see file", "hand-written provenance of gizmo/super_tube_v2/", "super_tube_v2 (luna-cpp's super-hard 1D tube v2, m0)", "none in LUNA; luna-cpp comparison", GTUBE_LIC)
    if _match(p, "gizmo/super_tube_v2/*/*"):
        branch_dir = os.path.basename(os.path.dirname(p))
        if branch_dir.endswith("_gpu"):
            branch_str = branch_dir[:-4] + " (A100, Kokkos CUDA)"
        else:
            branch_str = branch_dir
        scheme = _gizmo_scheme(b)
        return row("gizmo", f"GIZMO (P. F. Hopkins), github.com/pfhopkins/gizmo, branch {branch_str}, unmodified; commit and build per file in the npz keys branch, commit, provenance", "luna-cpp's super-hard tube v2 with stage M's stream replaced by the ambient gas (super-tube-v2-m0; scripts/problems_1d.py super2_initial at luna-cpp main), N 4096 and 32768, t = 0.1, mirror wall; driver /raven/u/uli/luna-cpp-tube-codes/scripts; npz key provenance", f"super_tube_v2 m0, {scheme}", "none in LUNA; luna-cpp comparison", GTUBE_LIC)
    if p == "arepo/super_tube_v2/README.md":
        return row("arepo", "see file", "hand-written provenance of arepo/super_tube_v2/", "super_tube_v2 (luna-cpp's super-hard 1D tube v2, m0)", "none in LUNA; luna-cpp comparison", ATUBE_LIC)
    if _match(p, "arepo/super_tube_v2/*"):
        return row("arepo", ATUBE_VER, "luna-cpp's super-hard tube v2 with stage M's stream replaced by the ambient gas (super-tube-v2-m0), N 4096 and 32768, t = 0.1; npz key provenance", "super_tube_v2 m0", "none in LUNA; luna-cpp comparison", ATUBE_LIC)
    if _match(p, "arepo/burn_grid/*"):
        stem = _strip_prefix(_strip_suffix(b, ".npz"), "arepo_")
        return row("arepo", WD_VER, f"Arepo examples nuclear_network/burn_grid one-zone grid (rho x T x dt x co/he/heco), released energy; {stem} species; jobs in wd_research/arepo_runs/job_burn*.out", "nuclear_burn_grid", "none in LUNA yet", WD_LIC)
    if _match(p, "luna/wd_validation/*"):
        return row("luna", "LUNA (moved from LUNA docs/validation at f06be95; per-file git_rev/inputs keys where present)", "LUNA CPU validation reports of the nuclear network, Helmholtz EOS, ZND/CJ detonations and the 1D stellar driver (LUNA tools/check_*.py)", "white-dwarf / Type Ia development (not on LUNA main)", "tools/nuclear_rhs_reference.py;submit/examples/detonation_raven.sbatch", LUNA_LIC)
    if _match(p, "luna/wd_initial_model/*"):
        model_label = {
            "wd_1p0_co.npz": "model A",
            "wd_1p0_co_A2.npz": "model A2",
            "wd_1p0_co_B.npz": "model B Arepo shells",
            "wd_1p0_co_B_profile.npz": "model B fine profile (wd_coulomb/wd_ic_B/build_wd_profile_B.py)",
        }.get(b, "")
        return row("luna", f"LUNA {model_label} (npz keys luna_commit 0a0ad4e1, eos_table_md5, label)", "wd_research/wd_ic/build_wd_ic*.py: isothermal 1.0 Msun C/O WD in HSE with LUNA's Helmholtz EOS; the shared initial star of the Arepo WD references", "wd_detonation initial model", "none in LUNA yet", LUNA_LIC)
    if _match(p, "microphysics/helmholtz_eos/*"):
        return row("microphysics", MP_VER, MP_HOW, "helmholtz_eos", "tests/test_reference_microphysics.py;tools/check_helmholtz.py;tools/make_helm_subset.py", MP_LIC)
    if _match(p, "microphysics/helium_burn/*"):
        return row("microphysics", MP_VER, MP_HOW, "helium_burn", "tests/test_reference_burn.py;tools/check_burn_trajectories.py", MP_LIC)
    if _match(p, "microphysics/detonation_cj/*"):
        return row("microphysics", MP_VER, MP_HOW, "detonation_cj", "tests/test_reference_microphysics.py;tests/test_reference_cj.py;tools/check_detonation_reference.py;tools/make_helm_subset.py", MP_LIC)
    if _match(p, "microphysics/*"):
        sub = os.path.dirname(_strip_prefix(p, "microphysics/"))
        return row("microphysics", MP_VER, MP_HOW, sub, "tests/test_aprox13.py", MP_LIC)
    if _match(p, "tables/helmholtz/*"):
        return row("tables", "Timmes & Swesty (2000) helm_table.dat sha256 c9a57c26...81a1 (npz key 'provenance')", "LUNA tools/make_helm_subset.py: the table nodes the Microphysics references touch (17929 kept)", "helmholtz_eos table subset", "tests/test_reference_microphysics.py;tests/test_reference_burn.py;tools/make_helm_subset.py", "unknown: Timmes-Swesty Helmholtz table, redistribution terms not confirmed (release plan B5)")
    if _match(p, "pencil/mcnally_kh/*"):
        return row("pencil", "McNally, Lyra & Passy 2012, ApJS 201, 18 (arXiv:1111.1764v2), Pencil Code 4096^2 reference curves; source PDF sha256 in the file header", "LUNA tools/mcnally_digitize.py: digitised from the arXiv figure PDF content stream", "mcnally_kh (A5)", "tests/test_hydro_hard_mcnally_kh.py;tools/site_data.py;tools/mcnally_digitize.py", "unknown: digitised from a published figure; cite McNally et al. 2012")
    if _match(p, "spectral/taylor_green/*"):
        return row("spectral", "euler3d (github.com/Ulli1991/euler_3d b104c2b); provenance string in npz key 'provenance'", "LUNA tools/tg_spectral_reference.py (SLURM 31078606, A100, FP64) packed by tools/tg_reference_pack.py", "taylor_green inviscid (A15)", "tests/test_hydro_hard_taylor_green.py;tests/test_hydro_hard_taylor_green_reynolds.py;tools/tg_reference_pack.py", "unknown: the LUNA author's own code (euler_3d), licence of that repository not stated")
    if _match(p, "spectral/taylor_green_viscous/*"):
        return row("spectral", "euler3d (euler_3d branch viscosity 3940684); provenance string in npz key 'provenance'", "LUNA tools/tg_viscous_reference.py run + pack, Re 25..1600 at 128^3", "taylor_green_viscous (A15 Re_eff)", "tests/test_hydro_hard_taylor_green_reynolds.py;tools/site_data.py;tools/athenak_refs.py;tools/tg_viscous_reference.py", "unknown: the LUNA author's own code (euler_3d), licence of that repository not stated")
    if _match(p, "spectral/taylor_green_brachet1983/*"):
        return row("spectral", "Brachet et al. 1983, J. Fluid Mech. 130, 411, fig. 7 (spectral DNS dissipation rate, Re 800/1600/3000)", "digitised from the paper figure (luna_tests/a15_ext/lit/digit2.py, fig7.png); plain text, peak eps and eps(t) rows", "taylor_green_viscous (A15, external literature check)", "none (A15 external check, luna_tests/a15_ext)", "unknown: digitised from a published figure; cite Brachet et al. 1983")
    if _match(p, "luna/grid_bits/*"):
        return row("luna", "LUNA 60cf8410f67ddb7c4ca4c28050665094b982dd66 (src clean), jax 0.10.1; npz keys meta_* (case, shape, limiter, riemann, boundary, steps, kernel, luna_commit, device)", "luna-cpp scripts/luna_grid_bits.py full (branch fixed-grid): LUNA's production step (integrators.create_muscl_hancock_modular_step: halo, Pallas divergence, U + dt dU; FP64, CFL 0.8, gamma 1.4, BOUNDARY 1) from a state given by an exact formula of the cell indices, each step with LUNA's dt; U_0 (on grids up to 2^20 cells), U_1, U_10, U_100 and the dts; one A100, Raven ravg1196, SLURM 32610243, 2026-11-19", "luna-cpp fixed-grid bit-for-bit check (LUNA's step, 1D 4096, 2D 128x192, 3D 32x48x64 MC and minmod) - regression only, not external", "none in LUNA; luna-cpp src/test/grid_test.cpp (given the case directories)", LUNA_LIC)
    if _match(p, "luna/sedov3d/*"):
        return row("luna", "LUNA 60cf8410f67ddb7c4ca4c28050665094b982dd66 (src clean), jax 0.10.1; npz key provenance", "luna-cpp scripts/luna_grid_refs.py sedov 128 (branch fixed-grid): LUNA's Sedov-Blast-3D with units (scripts/validation/runs/sedov3d_run.py: 1e51 erg in the central 2^3 cells, 50 pc box, BOUNDARY 1, gamma 5/3), 128^3, MUSCL-Hancock + HLLC + minmod (LIMITER 0, as that run), CFL 0.8, FP64, Pallas, to 1e4 yr; final conserved U; one A100, Raven ravg1196, SLURM 32610243, 2026-11-19", "sedov3d (fixed grid) - regression only, not external", "none in LUNA; luna-cpp hydro_sedov --grid", LUNA_LIC)
    if _match(p, "luna/sound3d/*"):
        return row("luna", "LUNA 60cf8410f67ddb7c4ca4c28050665094b982dd66 (src clean), jax 0.10.1; npz key provenance", "luna-cpp scripts/luna_grid_refs.py sound <nx> <amplitude> (branch fixed-grid): luna-cpp's 3D sound wave (src/hydro/problems_3d.hpp: right-going along x, gamma 1.4, [0,1) x [0,1/4)^2, nx x nx/4 x nx/4 cells, periodic, one period) as LUNA's user state, MUSCL-Hancock + HLLC + MC, CFL 0.8, FP64, Pallas; amplitudes 1e-3 and 1e-6, nx 64 and 128; final conserved U; the nx 256 runs (sound1e-3_256.npz sha256 880dfa2c0238cae5d9bc10e9d48a39fbda5a96f088c2e7830ad6d225d0533283, sound1e-6_256.npz sha256 04d4b878fc2f1b064fec4aac4e26a651cca07effd495c54ba452a9ba7426b97b, 41946028 B each) are not stored here (owner, 2026-12-02: size) - regenerate with luna-cpp scripts/luna_grid_refs_a100.sh; one A100, Raven ravg1196, SLURM 32610243, 2026-11-19", "sound3d (fixed grid, luna-cpp's wave) - regression only, not external", "none in LUNA; luna-cpp grid checks", LUNA_LIC)
    if _match(p, "luna/kt_riemann/*"):
        return row("luna", "LUNA 2dbf3d3b (npz key 'provenance': run line, SLURM 31109275, 4 A100)", "LUNA tools/kt_riemann.py, MC + HLLC 8192^2, block averages", "kt_riemann (A11) - regression only, not external", "tests/test_hydro_hard_kt_riemann.py;tools/kt_riemann.py;tools/athenak_summary.py", LUNA_LIC)
    if _match(p, "luna/lw_implosion/*"):
        return row("luna", "LUNA 06f5d98a (npz keys git_rev, slurm_job_id 31110659, date)", "LUNA tools/implosion_reference.py, MC + HLLC 6400^2", "lw_implosion (A10) - regression only, not external", "tests/test_hydro_hard_implosion.py;tools/implosion_reference.py;tools/athenak_summary.py", LUNA_LIC)
    if _match(p, "luna/mcnally_kh/*"):
        return row("luna", "LUNA ea8fe29 (npz keys git_rev, date, mesh, devices)", "LUNA tools/mcnally_kh_reference.py, MC + HLLC 4096^2", "mcnally_kh (A5) - regression only, not external", "tests/test_hydro_hard_mcnally_kh.py;tools/mcnally_kh_reference.py", LUNA_LIC)
    if _match(p, "luna/shu_osher/*"):
        return row("luna", "LUNA b7b0d35 (npz keys git_rev, date)", "LUNA tools/hydro_reference.py, HLLC-MC FP64 65536 cells", "shu_osher - regression only, not external", "tests/test_hydro_hard_shu_osher.py;tools/hydro_reference.py;tools/site_data.py", LUNA_LIC)
    if _match(p, "luna/titarev_toro/*"):
        return row("luna", "LUNA 8a78a8f (npz keys git_rev, date)", "LUNA tools/hydro_reference.py, HLLC-MC FP64 65536 cells", "titarev_toro - regression only, not external", "tests/test_hydro_hard_titarev_toro.py;tools/hydro_reference.py;tools/site_data.py", LUNA_LIC)
    if _match(p, "luna/woodward_colella/*"):
        return row("luna", "LUNA b7b0d35 (npz keys git_rev, date)", "LUNA tools/hydro_reference.py, HLLC-MC FP64 65536 cells", "woodward_colella (A9) - regression only, not external", "tests/test_hydro_hard_woodward_colella.py;tools/hydro_reference.py;tools/athenak_refs.py;tools/site_data.py;tools/athenak_summary.py", LUNA_LIC)
    if p == "luna/yee_vortex/README.md":
        return row("luna", "see file", "hand-written definition, norm recipe, caveats and provenance of luna/yee_vortex/", "yee_vortex - regression only, not external", "none in LUNA yet: tests/test_hydro_accuracy_yee.py gates on the exact solution and reads no file here", LUNA_LIC)
    if _match(p, "luna/yee_vortex/*"):
        return row("luna", "LUNA debcdae + the uncommitted Yee work later committed as 60cf841 (8 cases rerun from clean 60cf841 bitwise identical, SLURM 31920564); sound amp 1e-8 runs at clean 60cf841; npz keys git_rev, git_dirty, slurm_job_ids, provenance, driver_source", "scratch driver over luna.launch (npz key driver_source; LUNA scripts/validation/runs/yee_vortex_run.py config), PLM MUSCL-Hancock + HLLC, pallas kernel, FP64, one A100, Raven ravg1002, 2026-11-05", "yee_vortex - regression only, not external", "none in LUNA yet: tests/test_hydro_accuracy_yee.py gates on the exact solution and reads no file here", LUNA_LIC)
    if p == "luna/stellar/stellar_golden_v2.npz":
        return row("luna", "LUNA f9d9173 (branch golden-fix on wd-explosion 53f2990)", "regenerated on purpose by LUNA tests/test_stellar_golden.py __main__ through main.py, CPU-8 FP64 (Raven login node, 2026-10-30), after composition slopes became positivity-preserving (stellar_golden.npz from 07e1d08 encoded round-off-sign slope flattening; docs/STELLAR_1D.md)", "stellar 1D main-path golden - regression only, not external", "tests/test_stellar_golden.py (golden-fix)", LUNA_LIC)
    if _match(p, "luna/stellar/*"):
        return row("luna", "LUNA 07e1d08", "written by LUNA tests/test_stellar_golden.py __main__ (luna.stellar.run frozen output)", "stellar runner golden - regression only, not external", "tests/test_stellar_golden.py", LUNA_LIC)
    if p == "jaxamr/amr_parity_2d/parity_2d.npz":
        return row("jaxamr", "JA4S/JAX-AMR e8bbcf0e69e2f4a8f7b3c1dc1f8094d9beb7d98b (2026-07-14); npz key 'provenance'", "upstream src/jaxamr/amr.py interpolate_coarse_to_fine (l.289) and the restriction of interpolate_fine_to_coarse (l.303-305) on fixed inputs (default_rng(7)), jax 0.10.1 CPU FP64, Raven login node 2026-11-02", "amr_geometry 2D prolong/restrict parity", "tests/test_amr_geometry.py", "JAX-AMR is MIT (Copyright (c) 2025 Haocheng Wen, Faxuan Luo; LUNA src/luna/amr/LICENSE-JAX-AMR); outputs of its code on LUNA's inputs")
    if p == "luna/super_tube_v2/README.md":
        return row("luna", "see file", "hand-written definition and provenance of luna/super_tube_v2/", "super_tube_v2 (luna-cpp's super-hard 1D tube v2) - regression only, not external", "none in LUNA; luna-cpp scripts/super_tube_v2.py", LUNA_LIC)
    if _match(p, "luna/super_tube_v2/*"):
        return row("luna", "LUNA 60cf8410f67ddb7c4ca4c28050665094b982dd66 (main; uncommitted docs/history/CODE_NOTES.md only), jax 0.10.1; npz keys commit, git_dirty, backend, scheme, mirror", "luna-cpp scripts/luna_1d_run.py (luna-cpp super-tube-v2 d0fb9c1) <problem> <N> hllc t=<t> floor=1, MUSCL-Hancock + HLLC + MC, CFL 0.8, FP64, LUNA's positivity floors on (preserve_face_states, smallr = smallc = 1e-10); 2^20: Pallas kernel, one A100, SLURM 32530222 (2026-11-18), mirrored line of 2^21 cells, stored on 2^17 cells; others CPU XLA one thread; written by luna-cpp scripts/super_tube_v2.py npz", "super_tube_v2 (luna-cpp's super-hard 1D tube v2) - regression only, not external", "none in LUNA; luna-cpp scripts/super_tube_v2.py", LUNA_LIC)
    if p == "luna-cpp/super_tube_v2/README.md":
        return row("luna-cpp", "see file", "hand-written provenance of luna-cpp/super_tube_v2/", "super_tube_v2 (super-hard 1D tube v2)", "luna-cpp scripts/super_tube_v2.py", LCPP_LIC)
    if _match(p, "luna-cpp/super_tube_v2/ic/*"):
        return row("luna-cpp", "luna-cpp df7f5ca (branch super-tube-v2); npz keys problem, segments, extras", "luna-cpp scripts/super_tube_v2.py ic <N>: exact cell averages of problems_1d.super2_initial on N uniform cells", "super_tube_v2 initial cells (for AREPO, GIZMO)", "luna-cpp scripts/super_tube_v2.py", LCPP_LIC)
    if _match(p, "luna-cpp/super_tube_v2/*"):
        return row("luna-cpp", "luna-cpp df7f5ca (github.com/Ulli1991/luna-cpp, branch super-tube-v2), voronoi-cpp 6ead5430be348cb5b7084e1f77d5260ec53534ed (extern pin); npz keys commit, voronoi_cpp, build, backend, mesh, time_step", "luna-cpp src/bench/hydro_1d.cpp <problem> <N> --t-end=<t> [--moving], MUSCL-Hancock + HLLC + MC, FP64; OpenMP gcc 15 one core or CUDA one A100 (key backend); Raven 2026-11-18; written by luna-cpp scripts/super_tube_v2.py npz", "super_tube_v2 (super-hard 1D tube v2)", "luna-cpp scripts/super_tube_v2.py", LCPP_LIC)
    if _match(p, "luna/grid_verify/*"):
        return row("luna", "LUNA 60cf8410f67ddb7c4ca4c28050665094b982dd66 (src clean), jax 0.10.1; npz keys provenance, case, identical_cases, U_sha256", "luna-cpp scripts/luna_grid_time.py in scripts/grid_verify_a100.sh (branch grid-verify, from main 0fecec0), SLURM 33199326, ravg1002 A100: LUNA's production Pallas step, FP64, HLLC, CFL 0.8, 100 steps at 128^3 from LUNA's initial state; Sedov-Blast-3D with units (minmod or MC, BOUNDARY 1) and Soundwave-3D (MC, periodic); key U (5,128,128,128) after 100 steps", "grid_verify (luna-cpp fixed grid like-for-like verification, 128^3 agreement) - regression only, not external", "luna-cpp scripts/grid_verify_a100.sh;luna-cpp scripts/grid_compare.py", LUNA_LIC)
    if _match(p, "luna-cpp/grid_verify/*"):
        return row("luna-cpp", "luna-cpp main 0fecec0 + branch grid-verify edits, voronoi-cpp b72df839c5004a5db598a0ed6d08ff4163437022, gcc 14, CUDA 13.0; npz keys provenance, case, identical_cases, U_sha256, exact_build_U_sha256", "luna-cpp hydro_sedov --grid --kernel=cuda (default FMA build) in scripts/grid_verify_a100.sh, SLURM 33199326, ravg1002 A100: the same runs as luna/grid_verify/, agreeing with LUNA to rounding (2.1e-15 to 3.2e-15 of max abs U); the bit-exact build (-DLUNA_BIT_EXACT=ON) gives LUNA's bits (its sha256 in exact_build_U_sha256 equals luna/grid_verify U_sha256), so it is not stored", "grid_verify (luna-cpp fixed grid like-for-like verification, 128^3 agreement)", "luna-cpp scripts/grid_verify_a100.sh;luna-cpp scripts/grid_compare.py", LCPP_LIC)
    if p == "luna/stage_l/README.md":
        return row("luna", "see file", "hand-written definition and provenance of luna/stage_l/", "stage_l (stage L of luna-cpp's tube v2 alone) - regression only, not external", "none in LUNA; luna-cpp scripts/stage_l.py", LUNA_LIC)
    if _match(p, "luna/stage_l/*"):
        return row("luna", "LUNA 60cf8410f67ddb7c4ca4c28050665094b982dd66 (main; uncommitted docs/history/CODE_NOTES.md only), jax 0.10.1; npz keys commit, git_dirty, backend, scheme", "luna-cpp scripts/luna_1d_run.py (branch stage-l) stage-l-<k> <N> hllc t=4 floor=1, MUSCL-Hancock + HLLC + MC, CFL 0.8, FP64, positivity floors on, CPU XLA one thread (2026-11-19); written by luna-cpp scripts/stage_l.py npz", "stage_l (stage L of luna-cpp's tube v2 alone) - regression only, not external", "none in LUNA; luna-cpp scripts/stage_l.py", LUNA_LIC)
    if p == "luna-cpp/stage_l/README.md":
        return row("luna-cpp", "see file", "hand-written provenance of luna-cpp/stage_l/", "stage_l (stage L of the tube v2 alone)", "luna-cpp scripts/stage_l.py", LCPP_LIC)
    if _match(p, "luna-cpp/stage_l/*"):
        return row("luna-cpp", "luna-cpp branch stage-l (from main 283fee3), voronoi-cpp 1741a1ad3691b20080ba1ab81f75fb26fb72b424 (extern pin); npz keys commit, voronoi_cpp, backend, time_step", "luna-cpp src/bench/hydro_1d.cpp stage-l-<k> <N> --t-end=4 --times=... [--moving], MUSCL-Hancock + HLLC + MC, FP64; OpenMP gcc 15 one core or CUDA one A100 (key backend); Raven 2026-11-19; written by luna-cpp scripts/stage_l.py npz", "stage_l (stage L of the tube v2 alone)", "luna-cpp scripts/stage_l.py", LCPP_LIC)
    if p == "luna/autodiff_examples/README.md":
        return row("luna", "see file", "hand-written provenance of luna/autodiff_examples/", "autodiff_examples (derivative examples: Sod theta, KH twin)", "LUNA scripts/examples/autodiff (branch autodiff-examples)", LUNA_LIC)
    if _match(p, "luna/autodiff_examples/*"):
        return row("luna", "LUNA branch autodiff-examples (github.com/Ulli1991/LUNA) off main 60cf841, jax 0.10.1 CUDA, FP64; per file in README", "LUNA scripts/examples/autodiff/<example>.py on one A100 (Raven gpu1), jax.grad/jacfwd through the production step (XLA kernel); npz keys per example (README)", "autodiff_examples (derivative examples) - regression only, not external", "LUNA scripts/examples/autodiff/<example>.py", LUNA_LIC)
    if p == "luna-cpp/autodiff_examples/README.md":
        return row("luna-cpp", "see file", "hand-written provenance of luna-cpp/autodiff_examples/", "autodiff_examples (derivative examples: Sod theta, KH twin)", "luna-cpp scripts/examples (branch autodiff-examples)", LCPP_LIC)
    if _match(p, "luna-cpp/autodiff_examples/*"):
        return row("luna-cpp", "luna-cpp branch autodiff-examples (github.com/Ulli1991/luna-cpp); commits and voronoi-cpp per file in README", "luna-cpp src/examples (sod_theta, rollout) driven by scripts/examples/<example>.py, hand-written tangents and adjoints, FP64, one A100 (Raven gpu1)", "autodiff_examples (derivative examples) - regression only, not external", "luna-cpp scripts/examples/<example>.py", LCPP_LIC)
    if _match(p, "luna-cpp/*"):
        sub = os.path.dirname(_strip_prefix(p, "luna-cpp/"))
        return row("luna-cpp", LCPP_VER, LCPP_HOW, f"{sub} - luna-cpp regression only, not external", "none in LUNA (luna-cpp docs/measurements.md)", LCPP_LIC)

    raise ManifestError(f"NO PROVENANCE RULE for {p}")


def sha256_file(path: Path) -> str:
    """Compute hex sha256 digest of a file."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def discover_files(root: Path) -> list[str]:
    """List repository data files sorted in C/ASCII byte order (`LC_ALL=C sort`)."""
    rels: list[str] = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [
            d
            for d in dirnames
            if d not in {".git", "__pycache__", ".pytest_cache", ".ruff_cache"}
        ]
        rel_dir = os.path.relpath(dirpath, root)
        for name in filenames:
            if name == ".DS_Store":
                continue
            if rel_dir == "." and name in EXCLUDED_ROOT_FILES:
                continue
            rel = name if rel_dir == "." else f"{rel_dir}/{name}"
            rel = rel.replace(os.sep, "/")
            rels.append(rel)
    rels.sort(key=lambda s: s.encode("utf-8"))
    return rels


def build_entry(rel_path: str, root: Path) -> dict[str, object]:
    """Build a single MANIFEST.json file entry preserving exact key order."""
    full_path = root / rel_path
    if rel_path.endswith(".npz") and not npz_has_commit(full_path) and rel_path not in KNOWN_WITHOUT_COMMIT:
        raise ManifestError(f"{rel_path}: no git hash of the code it was run with (keys commit / git_rev / provenance / version)")
    info = meta(rel_path, root)
    entry: dict[str, object] = {
        "path": rel_path,
        "legacy_path": legacy_path(rel_path),
        "sha256": sha256_file(full_path),
        "size": full_path.stat().st_size,
        "source_code": info["source_code"],
        "version": info["version"],
        "produced_by": info["produced_by"],
        "problem": info["problem"],
        "used_by": info["used_by"],
        "licence": info["licence"],
    }
    if "domain" in info:
        domain = info["domain"]
        if domain not in NBODY_DOMAINS:
            raise ManifestError(f"{rel_path}: invalid domain {domain!r}")
        entry["domain"] = domain
    if "kind" in info:
        kind = info["kind"]
        if kind not in NBODY_KINDS:
            raise ManifestError(f"{rel_path}: invalid kind {kind!r}")
        entry["kind"] = kind
    return entry


def format_manifest(entries: list[dict[str, object]]) -> str:
    """Format MANIFEST.json matching the exact historical indentation and key layout."""
    lines = [
        "{",
        ' "schema": 2,',
        ' "generator": "make_manifest.sh",',
        ' "files": [',
    ]
    for idx, entry in enumerate(entries):
        comma = "," if idx < len(entries) - 1 else ""
        lines.append("  " + json.dumps(entry, ensure_ascii=False) + comma)
    lines.append(" ]")
    lines.append("}")
    return "\n".join(lines) + "\n"


def generate_manifest_text(root: Path) -> tuple[str, int]:
    """Generate full MANIFEST.json text and file count for `root`."""
    files = discover_files(root)
    entries = [build_entry(rel, root) for rel in files]
    return format_manifest(entries), len(entries)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Regenerate or verify MANIFEST.json portably across macOS and Linux."
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Verify MANIFEST.json is byte-for-byte up to date and all files/schemas match.",
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parent,
        help="Repository root directory (defaults to script directory).",
    )
    args = parser.parse_args(argv)
    root = args.root.resolve()
    manifest_path = root / "MANIFEST.json"

    try:
        expected_text, count = generate_manifest_text(root)
    except ManifestError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    if args.check:
        if not manifest_path.is_file():
            print(f"ERROR: {manifest_path} does not exist", file=sys.stderr)
            return 1
        actual_text = manifest_path.read_bytes().decode("utf-8")
        if actual_text != expected_text:
            actual_lines = actual_text.splitlines()
            expected_lines = expected_text.splitlines()
            print(
                f"ERROR: {manifest_path} is out of date or differs from files on disk",
                file=sys.stderr,
            )
            for idx, (act, exp) in enumerate(zip(actual_lines, expected_lines), start=1):
                if act != exp:
                    print(f"  first difference at line {idx}:", file=sys.stderr)
                    print(f"    MANIFEST.json: {act[:160]}", file=sys.stderr)
                    print(f"    expected:      {exp[:160]}", file=sys.stderr)
                    break
            else:
                print(
                    f"  line count differs: MANIFEST.json has {len(actual_lines)}, expected {len(expected_lines)}",
                    file=sys.stderr,
                )
            return 1
        print(f"MANIFEST.json OK: {count} files verified")
        return 0

    manifest_path.write_bytes(expected_text.encode("utf-8"))
    print(f"MANIFEST.json: {count} files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
