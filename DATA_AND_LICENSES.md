# Data and licenses

## Data

- No external dataset is used. Every input is generated: the filter configurations come from the seeded cohort rule in PROTOCOL.md (random.Random(20261201), coefficients 7 to 90), and every error value is computed in exact integer arithmetic.
- Results in results/ were produced by the code in this package on 2026-12-01.
- The paper, arXiv 2303.17751v1, was read from arXiv. Its PDF is not redistributed; only its sha256 is recorded in PROTOCOL.md.

## Our code and outputs

- Code in src/, scripts/, tests/, validate/ and website/, the results and the site text: MIT License (LICENSE), copyright 2026 Harsh Kashyap.

## Dependencies

| Component | License | How it is used |
|---|---|---|
| Pacti, git commit 8892ecb | BSD-3-Clause | installed into environment/.venv from environment/uv.lock; not copied |
| numpy 1.25.2 | BSD-3-Clause (package metadata) | installed, not copied |
| scipy 1.11.2 | BSD-style license text (package metadata) | installed, not copied |
| sympy 1.12 | New BSD License (package metadata) | installed, not copied |
| Overpass and Overpass Mono via Fontsource 5.3.0 | SIL Open Font License 1.1 | font files bundled in website/dist/assets |
| Vite 7.3.8 | MIT | build tool, not shipped |
| TypeScript 5.9.3 | Apache License 2.0 | build tool, not shipped |

## Not included

- The Pacti case-study repositories, including the digital signal processing notebook, have no LICENSE file. They were read only, and no code or text from them is in this package; the contracts were reimplemented from the paper's equations.

Notices for shipped and credited material are in THIRD_PARTY_NOTICES.md.
