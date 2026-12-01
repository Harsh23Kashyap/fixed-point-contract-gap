# Baseline fidelity

Sections Reported, Ours and Tolerance were written at 12:03 on 2026-12-01 (file time), before any baseline code existed or ran. The Verdict was added at 12:13 after the run.

## Reported

From arXiv 2303.17751v1, Section 5.4, page 18, with Fig. 5 on page 16:

1. Two adders (Fig. 5a, word lengths x1 (5, 2), x2 (5, 3), x3 (5, 3), x4 (7, 3), x5 (6, 3)), inputs without error. Composing the input contracts with the two adder contracts fails when inputs are unbounded; the paper reads this as a possible overflow in x3.
2. With x1 ≤ 2, x2 ≤ 3.75 and x4 ≤ 0.03125, the composed contract is (True, x5a ≤ 5.8125 ∧ x5e ≤ 0.1875).
3. For a top-level contract with output error below 0.1, quotient by the input contracts and refinement checks over x3 widths give x3n = 6.
4. 3-tap weighted moving average (Fig. 5b), coefficients 0.2, 0.6, 0.2: contract bound "0.769", "enumeration of all input combinations" "0.688". Word lengths not stated.

Saved outputs of the released notebook (`dsp_wl.ipynb` at commit 4241952), used as a second reference: x5a ≤ 5.812 printed with 4 significant digits, x5e ≤ 0.1875, x3n = 6, input bound x4 ≤ 0.0625, filter word lengths (6, 0) everywhere, add_out2_e ≤ 0.0769 and an enumerated maximum of 0.06874999999999998 over `itertools.combinations(range(64), 3)`.

## Ours

- Contract generators reimplemented in `src/fxp_contracts.py` from the paper's equations (5) and (6) and its multiplication formula, not copied from the unlicensed notebook. Composition, quotient and refinement are Pacti's own, at the commit the case study pins (8892ecb).
- Python 3.11.15, numpy 1.25.2, scipy 1.11.2, sympy 1.12, pinned in `environment/uv.lock`. The case study pins only Pacti, so the other versions are my choice from around the commit date (September 2023); scipy's LP solver could differ from what the authors ran.
- Two-adder input bound on x4: run with 0.0625 (notebook) and with 0.03125 (paper text).
- Filter: (6, 0) for every signal as in the notebook; coefficients truncated toward zero to 6 fractional bits (0.1875, 0.59375, 0.1875); unsigned truncation everywhere.
- Bounds are read from Pacti's term objects as floats, not from the 4-digit printout. The simulator works in exact integer arithmetic, with the ideal output as an exact rational.
- Enumeration twice: the notebook's 41,664 increasing triples (released-output replay) and all 64^3 = 262,144 triples.

## Tolerance

- Items 1 and 3: exact (composition must fail with unbounded inputs; x3n must be 6).
- Item 2: x5a and x5e within 1e-9 of 5.8125 and 0.1875 (dyadic values; Pacti solves float LPs). With x4 ≤ 0.03125 the x5a bound should be 5.78125, which would show which input bound the paper used.
- Item 4 against the notebook: the composed bound within 1e-9 of 0.076904296875, the sum of the contract constants (3 × (2^-6 minus 2^-12) plus (63/64) × (0.0125 + 0.00625 + 0.0125)); the replayed 41,664-triple maximum within 1e-12 of 0.06875.
- Item 4 against the paper: no tuning toward 0.769 or 0.688. If ours matches the notebook and is one tenth of the paper, the verdict records a factor-of-10 discrepancy and reads it, as an inference, as a decimal slip in the paper; any other ratio is investigated before the seal.
- Exhaustive maximum: no reported value. It must be at least the replayed 0.06875 and at most the composed bound; otherwise the reimplementation is wrong and the seal waits.

## Verdict

Run: `scripts/run_baseline.py` at 12:08 on 2026-12-01, one worker call, exit 0, 2.16 s, receipt `results/dev/baseline/receipt-baseline.json.gz`, summary `results/dev/baseline/baseline.json`. Label: actual local execution, development slice only.

| Item | Reported | Ours | Within tolerance |
|---|---|---|---|
| Unbounded inputs | composition fails | fails: "Could not eliminate variables ['p2_a', 'p2_e', 'p5_a', 'p5_e'] by refining the assumptions [p2_a <= 4.125]", the same message as the notebook | yes |
| x5a, x5e with x4 ≤ 0.0625 | 5.8125, 0.1875 | 5.8125, 0.1875 | yes |
| x5a, x5e with x4 ≤ 0.03125 | (paper text) | 5.78125, 0.1875 | not the paper's 5.8125 |
| x3n | 6 | 6 for both x4 bounds (width 5 fails, 6 refines) | yes |
| Filter bound | paper 0.769, notebook 0.0769 | 0.076904296875 = 315/4096, equal to the closed form | yes against the notebook; one tenth of the paper |
| Enumeration, notebook loop (41,664 triples) | paper 0.688, notebook 0.06875 | 11/160 = 0.06875 | yes against the notebook; one tenth of the paper |
| Enumeration, all 262,144 triples | not reported | 11/160 = 0.06875, at inputs (53/64, 37/64, 53/64); smallest error 0 | between 0.06875 and the bound, as required |

Decisions:
- The reimplementation matches the released code on every number, so it is accepted as the baseline.
- The paper's filter numbers are 9.9994 and 10.007 times ours. Both fit one decimal place lost when rounding to three digits (0.0769 to 0.769, 0.0688 to 0.688). This reading is an inference; the authors have not been asked, and the journal version was not checked.
- The paper's x4 ≤ 0.03125 does not reproduce its own x5a ≤ 5.8125; 0.0625 does. The notebook's value is the one used.
- The notebook's partial loop happens to reach the true maximum. Each 0.2 tap peaks at 3 of 64 input words (53, 58, 63) and the 0.6 tap at 6 of 64 (37 to 62 in steps of 5), so a strictly increasing triple such as (53, 57, 58)/64 attains it; the 15.9 percent coverage did not change the reported "actual" error in this case.
- Gap decomposition for the paper filter (exact): gap 167/20480 = 0.008154296875, of which the lattice constant accounts for 7/4096 (21.0 percent), coincidence inside each multiplier for 79.0 percent, and cross-operation non-coincidence for 0. The sum of per-tap maxima (1/40 + 3/160 + 1/40 = 11/160) equals the exhaustive maximum, as predicted for a filter whose adders drop no bits.
