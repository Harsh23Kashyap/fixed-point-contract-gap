# scripts

Runners. Run from the package folder with the study environment.

- run_baseline.py: the paper's two-adder example, word-length search and 3-tap filter on the development slice. `environment/.venv/bin/python scripts/run_baseline.py` writes results/dev/baseline/ once and refuses to run over existing outputs.
- run_study.py: the gap decomposition. `--slice dev` writes results/dev/power/<run>/; `--slice eval --run <name>` writes results/extension/<name>/ and refuses to start unless the seal in results/freeze.json matches.
- _guard.py: shared paths, the toolkit integrity helpers (from ../../toolkit or PRT_TOOLKIT) and a worker environment with no credentials.
