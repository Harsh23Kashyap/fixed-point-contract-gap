# Paper selection

Checked 2026-12-01. Candidate pool: 19 arXiv records listing Alberto Sangiovanni-Vincentelli as an author since 2023 (export.arxiv.org query `au:"Sangiovanni-Vincentelli"`), plus 39 OpenAlex works for author A5088660554 dated 2023 or later. No paper was named or offered by the professor; his only reply on record does not mention one. The paper from the initial candidate list is therefore considered first, then the others.

Machine: Apple laptop, CPU only, free tools, no Docker. Gate items: authorship (he is listed, with a Berkeley affiliation), access (full text fetchable by script), artifact (code exists and its LICENSE file was read), data (public), compute fit (primary experiment in under an hour on CPU), scale (the effect still shows at that size).

Substance scores are my judgment from the full text where it was readable, and from the abstract otherwise: scientific value /30, centrality to his work /25, headroom for a local extension /20, scale invariance /15, application and fit /10.

## 1. Ensuring Strong Replaceability of Assume-guarantee Contract for Feedback Composition (initial candidate list candidate)

- Venue and year: MEMOCODE '25 proceedings, pages 47 to 56, 2025. DOI 10.1145/3742875.3754688.
- Authors: Sheng-Jung Yu, Alberto Sangiovanni-Vincentelli (last of 2). Both UC Berkeley per Crossref.
- Open access: OpenAlex marks it gold OA at https://doi.org/10.1145/3742875.3754688, but dl.acm.org returned HTTP 403 (bot check) to the script. No arXiv version found by title search.
- Code: none found. The abstract describes algorithms with an SMT-based encoding; no repository under pacti-org matches.
- Data: none needed.
- Gate: authorship pass; access fail by script; artifact fail; compute and scale not assessable without the text.
- Scores, from the abstract only: value 20, centrality 25, headroom 10, scale 10, fit 6. Total 71, provisional.

## 2. Contract Replaceability for Ensuring Independent Design using Assume-Guarantee Contracts

- Venue and year: MEMOCODE 2023. DOI 10.1145/3610579.3611088.
- Authors: Sheng-Jung Yu, Inigo Incer, Alberto Sangiovanni-Vincentelli (last of 3). UC Berkeley per OpenAlex.
- Open access: ACM hybrid OA; dl.acm.org blocks scripts. No arXiv version found.
- Code: none found. The abstract describes definitions and properties, not an experiment.
- Gate: authorship pass; access fail by script; artifact fail.
- Scores, from the abstract: value 18, centrality 23, headroom 8, scale 10, fit 5. Total 64.

## 3. Pacti: Scaling Assume-Guarantee Reasoning for System Analysis and Design (chosen)

- Venue and year: arXiv 2303.17751 v1, 31 Mar 2023. Journal version retitled "Pacti: Assume-Guarantee Contracts for Efficient Compositional Analysis and Design", ACM Transactions on Cyber-Physical Systems, 2025, DOI 10.1145/3704736.
- Authors: Incer, Badithela, Graebener, Mallozzi, Pandey, Yu, Benveniste, Caillaud, Murray, Sangiovanni-Vincentelli, Seshia. He is 10th of 11 on arXiv v1 with affiliation 1, "University of California, Berkeley, USA". OpenAlex lists him 11th of 12 on the journal version (Nicolas Rouquette added), affiliation UC Berkeley.
- Open access: https://arxiv.org/pdf/2303.17751v1 (22 pages). The journal version was not fetched (ACM bot check).
- Code: https://github.com/pacti-org/pacti, LICENSE file read: BSD 3-Clause, "Copyright (c) 2023, California Institute of Technology" at commit 8892ecb, the commit the case studies pin. Case-study code is in separate repositories (cs-digital-signal-processing, cs-vehicle-perception, cs-biocircuits, cs-multiagent-planning). Each declares `license = "BSD-3-Clause"` in pyproject.toml but ships no LICENSE file, so that code stays in private/ and the public study reimplements what it needs on top of the licensed library.
- Data: the signal processing case study needs none; word lengths and filter coefficients are stated in the paper.
- Gate: authorship pass; access pass (arXiv v1); artifact pass for the library, private-only for case-study scripts; data pass; compute fit pass (pure Python with numpy, sympy and scipy `linprog` at the pinned commit, no GPU; run time to be measured at the baseline stage); scale pass, because the published examples are already laptop-sized.
- Scores: value 22, centrality 18, headroom 17, scale 15, fit 9. Total 81.

## 4. Context-Aided Variable Elimination for Requirement Engineering

- Venue and year: arXiv 2305.17596 v1, 2023.
- Authors: Incer, Benveniste, Murray, Sangiovanni-Vincentelli, Seshia. He is 4th of 5, "EECS, UC Berkeley" in the PDF.
- Open access: arXiv PDF, 9 pages.
- Code: the procedures are implemented in Pacti (BSD 3-Clause); no paper-specific script is linked.
- Gate: authorship, access, artifact and compute pass. Its evaluation, Table I, reports execution times in seconds, which makes it a wall-clock timing study.
- Scores: value 20, centrality 17, headroom 12, scale 8, fit 7. Total 64.

## 5. 3D Environment Modeling for Falsification and Beyond with Scenic 3.0

- Venue and year: CAV 2023 tool paper (LNCS), arXiv 2307.03325 v1.
- Authors: Vin, Kashiwa, Rhea, Fremont, Kim, Dreossi, Ghosh, Yue, Sangiovanni-Vincentelli, Seshia. He is 9th of 10, UC Berkeley.
- Open access: arXiv PDF, 13 pages; Springer hybrid OA.
- Code: https://github.com/BerkeleyLearnVerify/Scenic, LICENSE file read: BSD 3-Clause, copyright 2019 to 2026, holders including Sangiovanni-Vincentelli.
- Gate: authorship, access, artifact pass. The falsification case study runs in the Webots simulator (named 3 times in the text), a heavy GUI application, so compute fit is partial.
- Scores: value 22, centrality 14, headroom 14, scale 9, fit 7. Total 66.

## 6. ScenicRules: An Autonomous Driving Benchmark with Multi-Objective Specifications and Abstract Scenarios

- Venue and year: IEEE IV 2026, arXiv 2602.16073 v2.
- Authors: Chang, Beyazit, Sangiovanni-Vincentelli, Wongpiromsarn, Seshia. He is 3rd of 5, berkeley.edu address in the PDF.
- Code: https://github.com/BerkeleyLearnVerify/ScenicRules, LICENSE file read: BSD 3-Clause, "Copyright (c) 2026, BerkeleyLearnVerify".
- Gate: authorship, access, artifact pass. The text names CARLA 6 times and MetaDrive 5 times; CARLA expects a GPU, so compute fit is partial.
- Scores: value 20, centrality 13, headroom 14, scale 10, fit 7. Total 64.

## 7. Equivariant Ensembles and Regularization for Reinforcement Learning in Map-based Path Planning

- Venue and year: IROS 2024, arXiv 2403.12856 v3.
- Authors: Theile, Cao, Caccamo, Sangiovanni-Vincentelli. He is last of 4, UC Berkeley EECS in the PDF.
- Code: https://github.com/theilem/uavSim, LICENSE file read: BSD 3-Clause, "Copyright (c) 2023, Mirco Theile and Harald Bayerlein".
- Gate: compute fail. The paper reports training times of 24 hours for the Baseline and Augment agents and 60 hours for the others on an Nvidia A100 GPU.
- Scores: value 20, centrality 12, headroom 14, scale 5, fit 6. Total 57.

## 8. Beating Backdoor Attack at Its Own Game

- Venue and year: ICCV 2023, arXiv 2307.15539 v4.
- Authors: Min Liu, Alberto Sangiovanni-Vincentelli, Xiangyu Yue. He is 2nd of 3, UC Berkeley.
- Code: https://github.com/minliu01/non-adversarial_backdoor. LICENSE returned HTTP 404 on the `main` branch and on the older default branch name, so the code would be private-only.
- Data: CIFAR-10 and Tiny-ImageNet with ResNet-18 models.
- Gate: license fail; compute weak, since image-classifier training on CPU takes hours.
- Scores: value 21, centrality 8, headroom 14, scale 6, fit 5. Total 54.

## 9. Learning to Generate All Feasible Actions

- Venue and year: IEEE Access 2024, arXiv 2301.11461 v2.
- Authors: Theile, Bernardini, Trumpp, Piazza, Caccamo, Sangiovanni-Vincentelli. He is last of 6, with his address in the PDF.
- Code: no repository link in the arXiv v2 text.
- Gate: artifact fail; compute fail (grasping agents trained "approximately 48 hours per agent on a single NVIDIA 40GB A100 GPU").
- Scores: value 18, centrality 10, headroom 12, scale 6, fit 5. Total 51.

## 10. Floorplet: Performance-aware Floorplan Framework for Chiplet Integration

- Venue and year: IEEE TCAD 2023, arXiv 2308.01672 v2.
- Authors: Chen, Li, Zhuang, Zheng, Liang, Ho, Yu, Sangiovanni-Vincentelli. He is last of 8, UC Berkeley.
- Code: no repository link in the arXiv v2 text. The flow uses gem5 and Chipyard, both compile-from-source toolchains.
- Gate: artifact fail; toolchain fail.
- Scores: value 19, centrality 12, headroom 12, scale 7, fit 4. Total 54.

## Not screened in detail

Within the 45-minute box these were seen only by title and author list, plus the OpenAlex abstract for the first: Contract-based Component Selection Using Behaviors (MEMOCODE '25, Yu and Sangiovanni-Vincentelli, same ACM access block as candidate 1, abstract reports a UAV propulsion design experiment); Action Mapping for Reinforcement Learning in Continuous Environments with Constraints (arXiv 2412.04327, no code link in the text, hardware listed as a 64-core Threadripper and an RTX 4090); Some Algebraic Aspects of Assume-Guarantee Reasoning (arXiv 2309.08875, theory); ScenicNL (arXiv 2405.03709); Draft-and-Prune (arXiv 2603.17233); Combining Large Language Models and Gradient-Free Optimization for Automatic Control Policy Synthesis (arXiv 2510.00373); Selective Retrieval Routing for Multi-Violation Knowledge Graph Repair (arXiv 2611.07342); Continuous World Coverage Path Planning for Fixed-Wing UAVs using Deep Reinforcement Learning (arXiv 2505.08382); Defense against Joint Poison and Evasion Attacks: A Case Study of DERMS (arXiv 2405.02989); Learning to Recharge: UAV Coverage Path Planning through Deep Reinforcement Learning (arXiv 2309.03157); From Electronic Design Automation to Building Design Automation: Challenges and Opportunities (arXiv 2305.06380); A Grammar for the Representation of Unmanned Aerial Vehicles with 3D Topologies (arXiv 2302.13980).

## Why the winner won

Pacti is the only candidate that passes every gate item: a licensed library installable with pip, CPU-only examples at the size the paper used, and an open full text. It is also in his main line of work, assume-guarantee contracts, which runs through candidates 1, 2 and 4 as well.

The component to reproduce is case study 5.4, fixed-point error bounds for signal processing pipelines. It reports exact numbers that can be checked: two adders with output bounds x5a ≤ 5.8125 and x5e ≤ 0.1875, a word length x3n = 6 found by quotient and refinement, and a 3-tap moving-average filter whose contract bound is "0.769" against "0.688" from enumerating all inputs. There is room to extend it: the paper calls the bound pessimistic and does not measure how the gap behaves as filters change.

A first check of the released notebook output shows add_out2_e ≤ 0.0769 and an enumerated 0.06875, one tenth of the paper's figures. That discrepancy is recorded for the reading stage and is not yet explained.

initial candidate list candidate 1 scores high on centrality (two authors, he is senior) but fails access by script and has no code, so this budget cannot reproduce it from evidence. It can still be cited in outreach as his recent two-author work with Sheng-Jung Yu.
