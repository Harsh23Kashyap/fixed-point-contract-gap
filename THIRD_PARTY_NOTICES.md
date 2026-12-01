# Third-party notices

## Shipped in the website build (website/dist)

- Overpass and Overpass Mono fonts, SIL Open Font License 1.1, from the Fontsource packages @fontsource/overpass 5.3.0 and @fontsource/overpass-mono 5.3.0. The latin 400 and 600 font files are bundled in website/dist/assets.

## Used to design and review the site, not copied into it

- Unslop by Damir Sokolovsky (https://x.com/heydamir, https://heydamir.design/unslop), licensed CC BY 4.0, read at commit 620163e: SKILL.md and references/signs.md guided the visual direction and the screenshot review in website/UNSLOP_REVIEW.md. No Unslop text, code or images are part of the site.

## Build tools (not shipped)

- Vite 7.3.8, MIT License.
- TypeScript 5.9.3, Apache License 2.0.

## Study environment (not shipped in the site)

- Pacti, BSD-3-Clause, installed from git at commit 8892ecb (environment/uv.lock). The case-study repositories have no license file, so no code from them is copied; the contracts were reimplemented from the paper's equations.
- numpy 1.25.2 (BSD-3-Clause), scipy 1.11.2 (BSD-style license) and sympy 1.12 (New BSD License), as their package metadata states; installed from environment/uv.lock, not copied.
