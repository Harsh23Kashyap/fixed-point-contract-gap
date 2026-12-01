# Environment setup on a fresh machine

Needs Python 3.11 (Pacti at the pinned commit refuses 3.12 and later), uv 0.11 or newer, and network access once, to fetch Pacti from GitHub and wheels from PyPI.

```
cd environment
uv sync --frozen --python python3.11
.venv/bin/python -c "import pacti, numpy, scipy, sympy; print(numpy.__version__, scipy.__version__, sympy.__version__)"
```

Expected output: `1.25.2 1.11.2 1.12`. `--frozen` installs exactly what `uv.lock` records and fails rather than re-resolving.

Run the tests from the package root:

```
env -i PATH=/usr/bin:/bin MPLCONFIGDIR=environment/.mplconfig environment/.venv/bin/python -m pytest -q -p no:cacheprovider tests
```

The runner tests import the integrity helpers from the professor-research toolkit, found at `../../toolkit` relative to the package or at the path in `PRT_TOOLKIT`. Without the toolkit the runners stop before doing anything.

Files here: `pyproject.toml` (direct pins), `uv.lock` (full lock, 21 packages, Pacti as a git source at commit 8892ecb72ee70215571be350850f15cfe3674fa0). `.venv/` and `.mplconfig/` are local build products and are not part of the package.
