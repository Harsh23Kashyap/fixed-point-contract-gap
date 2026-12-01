# Findings

Study of "Pacti: Scaling Assume-Guarantee Reasoning for System Analysis and Design" (arXiv 2303.17751v1), Section 5.4, fixed-point error bounds. The question is how much of the gap between Pacti's composed error bound and the true worst-case error comes from worst cases of different operations not coinciding, which is the paper's stated explanation (page 18), and how much from slack inside single operation contracts.

Definitions, fixed in PROTOCOL.md before the run. B_P is the bound Pacti composes from the paper's per-operation contracts. B_L is the same composition with each multiplier's truncation constant tightened to the product lattice. B_T is the sum of the exact maximum error of each operation on its own, using only that operation's formats, input bounds and coefficient. E is the exhaustive maximum error over every input triple, in exact integer arithmetic. The cross-operation share is S = (B_T minus E) / (B_P minus E).

Cohort: 40 coefficient triples from a seeded rule sealed before any evaluation configuration was computed. Each triple is crossed with 8 primary word-length settings, whose adders drop 1 or 2 bits, and 4 exact-adder settings, 480 configurations in all.

Evidence labels used below: locally frozen, actual local execution, separately implemented local validation, clean rerun.

## Primary result

Label: clean rerun (also earned: actual local execution, separately implemented local validation).

H1 is supported. Over 320 of 320 primary configurations (40 triples by 8 settings, all composed by Pacti and all with a gap), the median cross-operation share S is 0.229, with a 95 percent cluster-bootstrap interval of 0.169 to 0.287 (10,000 resamples over triples, width 0.119). The sealed target, an upper limit below 0.5, is met. In this filter family most of the gap sits inside single operation contracts, and worst cases of different operations failing to coincide account for a median 0.229 of it.

Sign test, supporting: in 38 of 40 triples the triple's median S is below 0.5 and in 2 it is above, (27, 36, 11) at 0.511 and (10, 43, 43) at 0.594. Exact two-sided p = 1.5e-9.

## Control, beside the primary result

Label: clean rerun (also earned: actual local execution, separately implemented local validation).

Negative control: in the 160 exact-adder configurations, whose adders drop no bits, B_T equals E exactly in 160 of 160, so S is 0 in each, as the protocol requires.

The paper's own filter (coefficients 0.2, 0.6 and 0.2, every signal 6 bits with no integer bits) also has adders that drop no bits. Its gap of 167/20480 = 0.008154296875 splits into 21.0 percent lattice slack, 79.0 percent within-operation slack and 0 cross-operation slack (actual local execution, development slice).

Soundness counts: unsound rows 0 of 480; Pacti composition failures 0 of 320 primary configurations; the largest difference between Pacti's bounds and the closed-form sums of the contract constants is 2.9e-16.

## Secondary results (descriptive, no test)

- Median lattice share 0.172 (interval 0.132 to 0.254) and median within-operation share 0.505 (interval 0.435 to 0.575), over the same 320 configurations. Medians of shares need not add up to 1.
- Median S per word-length setting, 40 configurations each:

| Input bits | Coefficient bits | Adder bits (bits dropped) | Median S |
|---|---|---|---|
| 5 | 6 | 5 (2) | 0.356 |
| 5 | 6 | 6 (1) | 0.209 |
| 5 | 8 | 5 (2) | 0.314 |
| 5 | 8 | 6 (1) | 0.143 |
| 6 | 6 | 6 (2) | 0.410 |
| 6 | 6 | 7 (1) | 0.209 |
| 6 | 8 | 6 (2) | 0.239 |
| 6 | 8 | 7 (1) | 0.108 |

- In 4 of 4 input and coefficient pairs, adders that drop 2 bits give a higher median S than adders that drop 1 bit.
- Single configurations range from S = 0 to S = 0.939.

## Baseline and setup differences from the paper

Label: actual local execution, development slice.

An independent reimplementation of the paper's contracts, written from its equations rather than copied from the unlicensed notebook and composed by Pacti at commit 8892ecb, reproduces every saved number of the released case-study notebook: x5a ≤ 5.8125, x5e ≤ 0.1875 and word length x3n = 6 for the two-adder circuit, and a filter bound of 315/4096 = 0.076904296875. The filter's exhaustive maximum error over all 262,144 input triples is 11/160 = 0.06875, the same value the notebook's loop reaches over 41,664 increasing triples (15.9 percent of the inputs).

Three setup differences from the paper's text:

1. The paper does not state the filter's word lengths. With the notebook's setting (6 bits, no integer bits, for every signal) the bound and the exhaustive maximum are 0.0769 and 0.06875. The paper prints 0.769 and 0.688, about ten times these values. This is read here as a lost decimal place, an inference: the authors have not been asked and the journal version was not checked.
2. The two-adder bound x5a ≤ 5.8125 needs the notebook's input bound x4 ≤ 0.0625. The paper's text gives x4 ≤ 0.03125, which yields x5a ≤ 5.78125. Word length x3n = 6 under both.
3. The paper's filter and the sealed cohort differ in their adders. The paper's adders drop no bits, so its cross-operation share is 0 by construction. The cohort's adders drop 1 or 2 bits, and there the median share is 0.229.

## What failed

- No decision rule fired. Rules 1 to 3 (an unsound bound, a missed negative control, Pacti failing on more than 10 percent of primary configurations) did not trigger. The precision floor in rule 4 was cleared: the interval exists, 0 of 320 composed primary configurations lack a gap, and all 40 triples are non-tied in the sign test. The result is not inconclusive.
- Two numbers printed in the paper did not reproduce under the released notebook's setup: the filter's 0.769 and 0.688, and x5a ≤ 5.8125 with x4 ≤ 0.03125 (setup differences 1 and 2 above).
- The interval came out wider than projected: 0.119, against 0.106 projected from the 6 development triples. The target held anyway.
- A reporting slip, caught by the validator: the stage 9 note gave the interval width as 0.118. The recomputed width is 0.1187, which rounds to 0.119.
- PROTOCOL.md does not fix the order in which the bootstrap draws triples. The recorded interval reproduces within 1e-12 only with triples in sorted order; in cohort order the same seed gives 0.168 to 0.295. The verdict is the same under both orders.

## How each label was earned

- Locally frozen: PROTOCOL.md, the runner, the library code, the tests and the lockfile were sealed at 12:21:54 on 2026-12-01 (11 files, results/freeze.json). The evaluation cohort was generated only after the seal. Seal checks passed before and after both runs.
- Actual local execution: one sealed run, 40 of 40 worker calls with exit code 0, 480 configurations, 216.1 s of wall time on a laptop CPU.
- Separately implemented local validation: validate/validate_extension.py imports the standard library and numpy and nothing from src/. It regenerated the 40 triples from the sealed rule and recomputed E, B_T, the per-operation maxima and both closed forms from first principles in 480 of 480 configurations, then the decomposition, the median, the interval, the sign test and the verdict. It passed 32 of 32 checks on the first run and 31 of 31 on the rerun, and rejected 15 of 15 planted corruptions on each.
- Clean rerun: a fresh environment built from environment/uv.lock (19 of 19 packages equal to the first environment's list), code directories read-only, no bytecode cache. The rerun matched with 0 differences over 480 configuration rows and 25,565 compared values under the protocol's rerun tolerance.

Exact commands are recorded in results/extension-run.json and results/rerun.json.

## Limits

- Only 3-tap direct-form filters with unsigned truncating arithmetic, no integer bits, 5- or 6-bit inputs and 6- or 8-bit coefficients were tested. Signed or rounding arithmetic, longer filters, other filter structures and wider inputs were not.
- B_T is the tightest bound only among per-operation contracts with a constant error term. Contracts that track relations between operations were not tried.
- The paper's phrase "might not occur at the same time" can also cover the two worst-case terms inside one multiplier contract. Under that reading the within-operation share (median 0.505) is non-coincidence too, and only the lattice share (median 0.172) falls outside the paper's explanation. PROTOCOL.md fixed the cross-operation reading before the run, but the paper's wording does not settle which reading the authors meant.
- The validator checked B_P and B_L against closed-form sums of the contract constants, not by a second Pacti composition. It did not read the paper PDF (it checked the PDF's hash). It was written by an agent from the same model family as the study code, so it is not independent replication.
- The case study pins only Pacti. Python 3.11.15, numpy 1.25.2, scipy 1.11.2 and sympy 1.12 are our choice from around the commit date, so scipy's LP solver could differ from the one the authors ran. In these runs Pacti's bounds equal the closed forms within 2.9e-16.
- Rule 2 of the decision rule (exact equality in the negative control) was added at 12:15, after the first development run at 12:09. It has no free parameter.
- The freeze is a local sha256 seal, not a public pre-registration.
- This package studies the Pacti paper, not the MEMOCODE '25 paper (Yu and Sangiovanni-Vincentelli) named in the initial candidate list. That paper failed access by script (ACM bot check) and has no released code.
- Timing is descriptive and was not compared between runs. The rerun took 14 to 31 s per group against about 5.5 s in the first run, because it imported without a bytecode cache.

## Unrun

- Interval and affine arithmetic tools on the same filters. The protocol expects them to reduce to the closed-form sum that B_P already matches, for this feed-forward filter with independent inputs; that expectation was never tested. No command for it exists in the package.
- A second Pacti composition inside the validator, as a check of B_P and B_L that does not rely on the closed forms. Not implemented.
- The journal version (ACM Transactions on Cyber-Physical Systems, 2025, DOI 10.1145/3704736) was not fetched because of the ACM bot check, so whether it keeps 0.769 and 0.688 is unknown. No scripted route exists.
- Asking the authors about the factor of ten and the x4 bound. Held: sensitive_finding is set in LOCAL_STATUS.json, and Harsh decides whether to raise it privately first.
- Signed or rounding arithmetic, more than 3 taps and inputs over 6 bits are outside the sealed scope. Testing them needs an AMENDMENT file and a new run directory (`--run run-<n>`), and no such run was made.
- The auditor's verdict in SUBSTANCE.md, which a later stage writes.
