# tests

- test_fxp.py: formats and constants against the paper's examples, the lattice bound, the exhaustive maximum against a second simulation, the paper filter and two-adder numbers, and the decomposition (parts add up; a separable filter has no cross-operation slack).
- test_runner.py: the seeded triple draw and its exclusions, grid sizes, verdict rules (a missed negative control or an unsound row is a failure), and the runner's refusals (overwrite, broken seal, existing run or run record); needs the toolkit at ../../toolkit or PRT_TOOLKIT.

Run from the package folder:

```
env -i PATH=/usr/bin:/bin MPLCONFIGDIR=environment/.mplconfig environment/.venv/bin/python -m pytest -q -p no:cacheprovider tests
```

Last local result: 86 passed.
