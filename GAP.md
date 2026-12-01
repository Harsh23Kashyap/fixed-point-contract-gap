# Gap: fixed-point error bounds in Pacti, case study 5.4

Paper: Incer et al., "Pacti: Scaling Assume-Guarantee Reasoning for System Analysis and Design", arXiv 2303.17751v1, Section 5.4, pages 16 to 18. Code: Pacti at commit 8892ecb (BSD 3-Clause) and the case-study notebook `dsp_wl.ipynb` at commit 4241952 (no LICENSE file, read in private only).

## Demonstrated

- Each fixed-point operation gets an assume-guarantee contract (equations 5 and 6): the assumption rules out overflow, and the guarantee bounds the output error by the propagated input error plus a worst-case truncation constant, and bounds the output value.
- On a two-adder circuit (Fig. 5a), composition with unbounded inputs fails, which the paper reads as a possible overflow in x3. With bounded inputs the composed contract gives x5a ≤ 5.8125 and x5e ≤ 0.1875 (page 18).
- Quotient plus refinement checks pick the word length x3n = 6 for an output error below 0.1 (page 18).
- On a 3-tap weighted moving average (Fig. 5b, coefficients 0.2, 0.6, 0.2), the composed bound is reported as 0.769 against 0.688 from "the enumeration of all input combinations". The paper calls the bound pessimistic "because each contract considers the worst-case scenario, which might not occur at the same time" (page 18).
- Data: none; the inputs are all values of unsigned fixed-point words. Assumptions: unsigned values, truncation toward zero, no overflow, inputs without error. The filter's word lengths are not stated in the paper; the released notebook uses (6, 0) for every signal.

## Reproducible here

- All of 5.4 runs on a laptop CPU: Pacti 8892ecb is pure Python with scipy `linprog`, and the largest enumeration in the paper's setting is 64^3 = 262,144 input triples.
- The released notebook's saved outputs agree with the paper on 5.8125, 0.1875 and x3n = 6, but print 0.0769 and 0.06875 for the filter, one tenth of the paper's 0.769 and 0.688. Its enumeration loops over `itertools.combinations(range(64), 3)`, which visits 41,664 of the 262,144 triples (15.9 percent), all strictly increasing. The true maximum over all inputs has not been reported anywhere I found.
- The contract generators sit in the unlicensed notebook, so this package reimplements them from the paper's equations on top of the licensed library, and checks the reimplementation against the saved outputs.

## Weakness

- The paper names one mechanism for the pessimism (worst cases of different contracts not coinciding) and does not measure it. In the paper's own filter every tap has its own free input and the adders drop no fractional bits, so the per-tap errors add up independently and their worst cases can always coincide. If that holds, the whole gap in the paper's example comes from slack inside each multiplier contract, not from the stated mechanism.
- Two kinds of slack inside one multiplier contract are visible on paper. First, the truncation constant 2^-zf minus 2^-(xf+cf) assumes every residual is reachable, but the product of an input with a fixed coefficient m·2^-cf only reaches residuals that are multiples of gcd(m, 2^s)·2^-(xf+cf), where s is the number of dropped bits. Second, the coefficient-error term is largest at the largest input, while the residual peaks at other inputs.
- The enumeration that the paper uses as ground truth covers 15.9 percent of the input space, so the reported "actual" error is a lower estimate.
- Smaller issues recorded in READ_COVERAGE.json: x4 ≤ 0.03125 in the text against 0.0625 in the code; x1 written as 0 ≤ x1a ≤ 7.75 although (5, 2) tops out at 3.875; a sign slip between the notebook markdown and code for the ideal addition width.

## Prior work

- Interval and affine arithmetic bound fixed-point errors with the same per-operation worst-case structure; Fang, Rutenbar and Chen (ICCAD 2003) compare such bounds with a simulated maximum from 10^6 random inputs, not an exhaustive one. My reading, not a run: for a feed-forward filter with independent inputs, affine arithmetic should give the same bound as the closed form used here, because each error source gets its own noise symbol and nothing cancels.
- Volkova, Hilaire and Lauter (IEEE TC 2019) give rigorous worst-case error bounds for fixed-point LTI filters in state-space form. De Dinechin et al. (ARITH 2019 preprint on constant multipliers) split a real-constant multiplier's error into a coefficient part and a product-rounding part and add their bounds by the triangle inequality, the same split as the Pacti contract.
- That a product with a constant has fixed trailing bits is elementary arithmetic; the same preprint notes that tables for integer constants hold zero low bits. I found no work that measures how much of a compositional contract bound's pessimism it explains. None of the 32 works citing the Pacti journal version in OpenAlex (checked 2026-12-01) is about fixed-point error by title. Searches and links are in IDEAS.md.

## Outcomes

- Useful: the decomposition of the gap into lattice slack, within-operation coincidence slack and cross-operation slack is computed exactly on a sealed cohort, and the cross-operation share is resolved against 0.5 (the point where the paper's mechanism would explain half the gap) with a 95 percent interval that excludes it. Either direction is a result.
- Tie: the median cross-operation share lies within 0.40 to 0.60 and its interval stays inside that band; the two kinds of slack then matter about equally.
- Failure: any computed bound falls below the exhaustive maximum (an unsound contract or a simulator bug), Pacti composition fails on more than 10 percent of cohort configurations, or the interval is too wide to say any of the above. Each of these is reported as found, with no rerun on a changed cohort.
