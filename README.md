# Where the slack in a composed fixed-point error bound comes from

An independent study of "Pacti: Scaling Assume-Guarantee Reasoning for System Analysis and Design" (Incer et al., arXiv 2303.17751v1, 2023; ACM Transactions on Cyber-Physical Systems, 2025, DOI 10.1145/3704736); not affiliated with or endorsed by its authors.

Built by Harsh Kashyap.

## The question

Section 5.4 of the paper composes per-operation contracts in Pacti to bound the output error of fixed-point filters, and explains why the bound sits above the true worst case: each contract takes its own worst case, and those worst cases "might not occur at the same time" (page 18). This study measures how much of that gap comes from worst cases of different operations not coinciding, and how much from slack inside single operation contracts.

Per configuration: B_P is the bound Pacti composes from the paper's contracts, B_T is the sum of each operation's own exact maximum error, and E is the exhaustive maximum error over every input triple, computed in exact integer arithmetic. The cross-operation share is S = (B_T minus E) / (B_P minus E). The hypothesis H1, sealed before the evaluation cohort existed, was that the median S is below 0.5.

## The finding

- Primary result: over 320 of 320 primary configurations (40 seeded coefficient triples by 8 word-length settings whose adders drop 1 or 2 bits), the median cross-operation share is 0.229, with a 95 percent cluster-bootstrap interval of 0.169 to 0.287. The target, an upper limit below 0.5, is met. Most of the gap comes from slack inside single operation contracts.
- Negative control: in the 160 exact-adder configurations, where no cross-operation slack can exist, B_T equals E in 160 of 160, so S is 0 in each.
- Sign test: 38 of 40 triple medians are below 0.5 and 2 are above; exact two-sided p = 1.5e-9.
- Soundness: 0 of 480 configurations were unsound (B_P or B_L below E minus 1e-9, or B_T below E), and Pacti composed 320 of 320 primary configurations.
- Limit: only 3-tap unsigned truncating filters with 5- or 6-bit inputs and 6- or 8-bit coefficients were tested.

## What was reproduced, extended and built

- Reproduced: a reimplementation of the paper's contracts, written from its equations and composed by Pacti at commit 8892ecb, reproduces every saved number in the released case-study notebook. FINDINGS.md lists three setup differences from the paper's text.
- Extended and measured: the gap decomposition above, on a cohort sealed in PROTOCOL.md before it was generated (results/freeze.json).
- Built: a static site (website/) with a case bench. You pick a triple and a word-length setting and read its bounds, per-operation maxima and gap split; you can compare two settings and export a case as JSON, which website/tools/check_export.py checks against the saved results.

## Evidence labels

- locally frozen: PROTOCOL.md, code, tests and lockfile sealed at 12:21:54 on 2026-12-01 (11 files).
- actual local execution: one sealed run, 40 of 40 worker calls exit 0, 480 configurations.
- separately implemented local validation: validate/validate_extension.py, which imports nothing from src/, recomputed E, B_T and the analysis in 480 of 480 configurations, passed 32 of 32 checks and rejected 15 of 15 planted corruptions.
- clean rerun: a fresh environment from environment/uv.lock matched the first run with 0 differences over 25,565 compared values.
- locally QA checked: the site passed 40 of 40 QA checks on its third run.

## How to run it

Python 3.11 and uv are needed for the study environment; Node and npm for the site. Commands run from this folder.

```
cd environment && uv sync --frozen --python python3.11 && cd ..
env -i PATH=/usr/bin:/bin MPLCONFIGDIR=environment/.mplconfig environment/.venv/bin/python -m pytest -q -p no:cacheprovider tests
environment/.venv/bin/python validate/validate_extension.py --run run-1 --out results/my-validation.json
environment/.venv/bin/python scripts/run_study.py --slice eval --run run-3
environment/.venv/bin/python validate/compare_rerun.py --first run-1 --rerun run-3 --out results/my-rerun.json
```

The validator refuses to overwrite an existing output file, and the runner refuses an existing run directory, so pick new names. The runner and the runner tests import integrity helpers from the professor-research toolkit at ../../toolkit, or at the path in PRT_TOOLKIT, and stop if the seal does not match. A full evaluation run took 216 s on a laptop CPU.

Site:

```
cd website
npm ci
npm run build
npm run check
npm run preview
```

`npm run preview` serves website/dist on 127.0.0.1. Set SITE_BASE to the path the host serves the site under before building (default `./`).

## Limits

- Only 3-tap direct-form filters with unsigned truncating arithmetic, no integer bits, 5- or 6-bit inputs and 6- or 8-bit coefficients.
- B_T is the tightest bound only among per-operation contracts with a constant error term; contracts that track relations between operations were not tried.
- The paper's phrase "might not occur at the same time" can also cover the two worst-case terms inside one multiplier contract. Under that reading only the lattice share (median 0.172) falls outside the paper's explanation.
- The validator checks Pacti's bounds against closed-form sums, not a second Pacti composition, and it was written by an agent from the same model family as the study code.
- The freeze is a local sha256 seal, not a public pre-registration.

## Licenses and credits

Our code, results and site text are under the MIT License (LICENSE). Pacti is BSD-3-Clause and is installed, not copied. The case-study notebooks carry no license file, so nothing from them is included. Fonts, build tools and design credits are in THIRD_PARTY_NOTICES.md; data sources and licenses are in DATA_AND_LICENSES.md.
