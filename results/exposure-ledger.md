# Exposure ledger

What any agent saw before the seal. The evaluation cohort is the 40 coefficient triples drawn by `study.evaluation_cohort()` with seed 20261201; before the seal no code generated, listed or evaluated them.

| Time (2026-12-01, IST) | What was looked at | Slice | Outcome seen |
|---|---|---|---|
| 11:50 to 12:05 | Paper section 5.4, notebook saved outputs, reading notes (stages 1 to 3) | paper filter | reported and saved numbers only |
| 12:06 | Smoke test: Pacti composition of the paper filter | paper filter | B_P = 0.076904296875, value bound 0.95361328125 |
| 12:08 | `scripts/run_baseline.py`: two-adder example, word-length search, paper filter (bounds, all 262,144 triples, notebook loop) | paper examples | every number in BASELINE_FIDELITY.md Verdict |
| 12:09 | `scripts/run_study.py --slice dev`: paper filter plus 6 development triples (seed 7: 0.13/0.35/0.12, 0.15/0.14/0.46, 0.17/0.29/0.26, 0.34/0.11/0.18, 0.36/0.36/0.08, 0.40/0.43/0.07) times 12 word-length settings, 73 configurations | development | per-configuration bounds and shares; median cross-operation share 0.14 over 48 primary rows |
| 12:11 | `pytest tests`: synthetic 3- and 4-bit filters, the paper filter, verdict rules on made-up shares; evaluation-rule test run with the development seed substituted | synthetic and paper | pass or fail only |
| 12:13 | Per-tap error of the 0.2 and 0.6 taps of the paper filter at each of 64 input words | paper filter | where each tap peaks |
| 12:16 | `scripts/run_study.py --slice dev --run run-2` with the final analysis code (negative-control rule and per-setting medians added at 12:15) | development | identical rows to run-1 apart from timings; exact-adder control 24 of 24 |
| 12:21 | `scripts/run_study.py --slice dev --run run-3` after routing library prints in the workers to stderr (12:20, also applied to `run_baseline.py`, whose 12:08 result came from the version before that edit) | development | identical rows to run-1 apart from timings |
| 12:21:54 | Seal written (`results/freeze.json`, 11 files); gates reading, baseline and freeze run at 12:22, all PASS | none | none |

Decisions taken after seeing development outcomes: none changed the hypothesis, endpoint or cohort. The change at 12:15 made the negative control a failure condition in the verdict function, as PROTOCOL.md already described it, and added a descriptive table; it does not depend on any development value. The hypothesis, endpoint, margins and cohort rule were written in IDEAS.md at 12:03 and in `src/study.py` at 12:07, before the first development run at 12:09.
