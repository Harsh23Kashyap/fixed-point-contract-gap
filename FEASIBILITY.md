# Feasibility

Checked 2026-12-01 on the Apple laptop (arm64, macOS 26.7.3), CPU only, no credentials in the run environment.

## Tools and versions

| Item | Version | Source |
|---|---|---|
| Python | 3.11.15 | Homebrew `/opt/homebrew/bin/python3.11`; Pacti 8892ecb requires < 3.12 |
| uv | 0.11.31 | Homebrew |
| Pacti | commit 8892ecb72ee70215571be350850f15cfe3674fa0 (version string 1.0.0a0) | git source in `environment/uv.lock`; BSD 3-Clause |
| numpy, scipy, sympy, matplotlib, pytest | 1.25.2, 1.11.2, 1.12, 3.7.2, 7.4.2 | PyPI wheels pinned in `environment/uv.lock`; chosen from around the commit date because the case study pins only Pacti |
| Transitive | 21 packages in the lock, including mpmath 1.4.1 | uv resolution; mpmath 1.4.1 prints two DeprecationWarnings under sympy 1.12, with no effect on results seen so far |

## Install commands actually used

```
cd environment
export UV_CACHE_DIR=<workspace>/cache/uv
uv lock --python /opt/homebrew/bin/python3.11        # 14.4 s, resolved 21 packages
uv sync --frozen --python /opt/homebrew/bin/python3.11   # 60.6 s, built Pacti from git, 19 packages installed
```

Pacti builds with its declared backend (pdm-pep517); the repository has no setup.py or install hooks. The installed `pacti` package files are identical to the 8892ecb tree (`diff -r` against the private worktree, 2026-12-01).

## Pinned inputs

| Input | Identity |
|---|---|
| Paper | arXiv 2303.17751v1, sha256 cfe70e95b6220067f1a25cbbaa00b19aaaa24c78f71d68723d18173c09a9d84f |
| Lockfile | `environment/uv.lock`, sha256 fd608bebadaa1ab7d79d6b75c559da584577d392ff05e368ca87d9054713ad89 |
| Project file | `environment/pyproject.toml`, sha256 c98177322c8e3bb6916e85034251ccf3c9f923d84f01698c2856160c9255d02a |
| Case-study notebook | cs-digital-signal-processing commit 4241952f2bbe29f01d2c45d320a0ce1f276cf893, read in `private/` only; nothing copied |
| Data | none; inputs are all words of each fixed-point format |

## Preflight results

- Imports and a two-buffer composition run in the locked environment.
- `pytest tests`: 86 passed in 9.4 s on the sealed code (log `results/dev/pytest-preseal-2.log`), including an independent pure-Fraction simulator that agrees exactly with the vectorized one on three small filters, and runner tests for the seal check and the overwrite guard.
- Baseline (`scripts/run_baseline.py`): exit 0, 2.16 s; matches every released number (BASELINE_FIDELITY.md).
- Development run (`scripts/run_study.py --slice dev`): 73 configurations in 47.3 s wall time (run-1; run-2 and run-3 gave identical rows in 34.8 s and 51.8 s); Pacti took 0.41 s per configuration on average for its two compositions (largest 0.63 s), enumeration at most 2 ms; no composition failed.
- Projection for the evaluation cohort, 480 configurations in 40 worker calls: roughly 5 to 8 minutes of CPU, scaled from the development run. Inputs are capped at 6 bits, so each configuration enumerates at most 64^3 = 262,144 triples, about 2 MB per int64 array (arithmetic, not a memory measurement).
- Disk: `environment/.venv` 255 MB, `private/` 51 MB, `results/` 176 KB, inside the 3 GB package limit.

## Limits

- The study needs no network after the lock is built; building it fetches Pacti from GitHub and wheels from PyPI.
- Only unsigned truncation, 3 taps and inputs of at most 6 bits are in scope. Longer filters need a different exact-maximum method (IDEAS.md, idea 5).
