# website

Static site for this study, built with Vite and TypeScript. Design notes are in UI-SPEC.md and UNSLOP_REVIEW.md.

```
npm ci
npm run build     # build/project_data.py writes public/data.json from validated results, then vite build writes dist/
npm run check     # build/check_projection.py compares dist/data.json with claims.json and results/
npm run preview   # serves dist/ on 127.0.0.1
```

SITE_BASE sets the base path (default `./`). tools/check_export.py checks a case-bench export against the saved results; run it from the package folder: `python3 website/tools/check_export.py qa/exports/study-008-triple-30-16-35-comparison.json`.

node_modules/ and dist/ are build products, rebuilt from package-lock.json.
