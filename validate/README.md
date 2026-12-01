# validate

- validate_extension.py: separately implemented validation of a sealed run. It imports the standard library and numpy only, nothing from src/, and recomputes E, B_T, the per-operation maxima, the closed-form bounds and the whole analysis from the raw group files, then checks the seal, receipts and planted corruptions. `environment/.venv/bin/python validate/validate_extension.py --run run-1 --out results/<new-name>.json` (about 27 s; it never overwrites an existing file).
- compare_rerun.py: compares a rerun with the first run under the "Rerun tolerance" rules of PROTOCOL.md. `environment/.venv/bin/python validate/compare_rerun.py --first run-1 --rerun run-2 --out results/<new-name>.json`.

Saved results: results/extension-validation.json, results/extension-run-2-validation.json and results/rerun.json.
