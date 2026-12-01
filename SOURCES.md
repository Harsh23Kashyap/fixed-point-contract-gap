# Sources

All fetched on 2026-12-01 by script unless noted. Local copies sit under `private/scout/` and `private/src-clone/`.

## Profile

| Source | URL | Version | License | Used for |
|---|---|---|---|---|
| EECS faculty page | https://www2.eecs.berkeley.edu/Faculty/Homepages/sangiovanni-vicentelli.html | fetched 2026-12-01 | university web page | title, contact block, research areas, biography |
| Personal homepage | https://people.eecs.berkeley.edu/~alberto/title.html | footer "Last updated 09/27/2014" | university web page | older email form, chair wording |
| Research interests page | https://people.eecs.berkeley.edu/~alberto/research.html | dated 09/27/2014 | university web page | check of the workbook's research-area text |
| Students page | https://people.eecs.berkeley.edu/~alberto/students.html | undated | university web page | checked for instructions to people who want to join the group (none) |
| EECS graduate admissions FAQ | https://eecs.berkeley.edu/academics/graduate/faq-3/ | HTTP 403 to the script | not read | none |
| Workbook row 202 (BER-09) and tracker record | local tracker files, read only | 2026-11-30 | private | Harsh's records for the mismatch notes |

## Candidate search

| Source | URL | Version | License | Used for |
|---|---|---|---|---|
| arXiv API | https://export.arxiv.org/api/query?search_query=au:%22Sangiovanni-Vincentelli%22 | 56 records, 19 dated 2023 or later | metadata | candidate list, versions, comments |
| OpenAlex works | https://api.openalex.org/works?filter=author.id:A5088660554,from_publication_date:2023-01-01 | 39 works | CC0 metadata | candidate list, affiliations, author positions, OA status |
| OpenAlex DOI records | https://api.openalex.org/works/doi:10.1145/3742875.3754688 and the two other MEMOCODE DOIs | fetched 2026-12-01 | CC0 metadata | abstracts of the three MEMOCODE papers |
| Crossref | https://api.crossref.org/works/10.1145/3742875.3754688 | fetched 2026-12-01 | metadata | venue, pages and affiliations of the workbook paper |
| ACM Digital Library | https://dl.acm.org/doi/pdf/10.1145/3742875.3754688 | HTTP 403 bot check | not read | access test only |
| arXiv PDFs | 2305.17596v1, 2307.03325v1, 2308.01672v2, 2301.11461v2, 2403.12856v3, 2412.04327v1, 2602.16073v2, 2307.15539v4, 2309.08875v1 at https://arxiv.org/pdf/<id> | versions as listed | arXiv licenses per paper | affiliations, code links, compute and data notes for SELECTION.md |
| GitHub organization page | https://github.com/orgs/pacti-org/repositories | fetched 2026-12-01 | web page | list of Pacti case-study repositories |
| Pacti website | https://www.pacti.org/ | fetched 2026-12-01 | web page | case-study index, citation DOI |
| LICENSE files | raw.githubusercontent.com paths for BerkeleyLearnVerify/Scenic, theilem/uavSim, BerkeleyLearnVerify/ScenicRules (all BSD 3-Clause), minliu01/non-adversarial_backdoor (HTTP 404) | default branches on 2026-12-01 | as stated | license gate in SELECTION.md |

## Chosen paper and code

| Source | URL | Version | License | Used for |
|---|---|---|---|---|
| Pacti paper | https://arxiv.org/pdf/2303.17751v1 | arXiv v1, sha256 cfe70e95b6220067f1a25cbbaa00b19aaaa24c78f71d68723d18173c09a9d84f, 22 pages | arXiv non-exclusive distribution license 1.0 (http://arxiv.org/licenses/nonexclusive-distrib/1.0/), read from the abstract page | full read; method, case studies, reported numbers |
| Pacti journal version | https://doi.org/10.1145/3704736 | ACM TCPS 2025 | not fetched | cited only; differences are an open question |
| Pacti library | https://github.com/pacti-org/pacti | commit 8892ecb72ee70215571be350850f15cfe3674fa0 (2023-09-02), pinned by the case study | BSD 3-Clause, Copyright (c) 2023 California Institute of Technology | code read for compose, quotient, refines and variable elimination |
| Pacti library, current | https://github.com/pacti-org/pacti | commit 72dece07032d40d0bb2b65ca7f39096ab37a1f84 (2026-11-13), tags 0.1.0 to 0.4.0 | BSD 3-Clause, Copyright (c) 2024 University of Michigan and (c) 2023-2024 California Institute of Technology | install instructions and license; not the version reproduced |
| DSP case study | https://github.com/pacti-org/cs-digital-signal-processing | commit 4241952f2bbe29f01d2c45d320a0ce1f276cf893 (2025-06-26) | no LICENSE file; pyproject.toml declares BSD-3-Clause; kept private | notebook dsp_wl.ipynb and tool.py read in full, saved outputs compared with the paper |
| Other case studies | https://github.com/pacti-org/cs-vehicle-perception (a9dcb5e5117700148a2cb6fa12e6dfcc5c211cbf), cs-biocircuits (2d26b787b923f8d0b1abe1d5fe4ae6509b2acfbf), cs-multiagent-planning (4a800ce0b1efce7bfc2e9c7f97e0257745206e19) | as listed | no LICENSE files; pyproject.toml declares BSD-3-Clause | license and size check only |
