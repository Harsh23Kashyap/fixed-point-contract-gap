# Ideas

Written 2026-12-01 before any baseline or development run. Symbols: B_P is the Pacti composed bound with the paper's contracts, E the exhaustive maximum error over every input word, B_T the sum of exact per-operation maxima (each operation enumerated over its own input grid only), B_L the Pacti bound with a lattice-aware truncation constant in each multiplier contract.

## Candidates

1. Exhaustive ground truth for the paper's filter. Enumerate all 262,144 input triples instead of the notebook's 41,664 increasing ones, and read the composed bound exactly from Pacti's term objects. Needed by every other idea; on its own it is a correction, not an extension.
2. Decompose the pessimism (chosen). Split the gap B_P minus E into lattice slack (B_P minus B_L), within-operation coincidence slack (B_L minus B_T) and cross-operation slack (B_T minus E). Only the last is the mechanism the paper names. Measure the shares on a sealed cohort of 3-tap filters whose adders drop fractional bits, the setting where cross-operation effects can exist at all.
3. Lattice-aware multiplier contract. Replace the truncation constant 2^-pf minus 2^-(xf+cf) by 2^-pf minus g·2^-(xf+cf), where g = gcd(m, 2^s) for the integer coefficient numerator m and s dropped bits. The contract stays polyhedral, uses only information the original contract already has, and should stay sound. Measured inside idea 2 as a secondary endpoint, the share of the gap it closes.
4. Pessimism and word-length choice. Redo the paper's quotient and refinement search for x3 with exact per-operation maxima in place of the worst-case constants and ask whether a shorter word length meets the 0.1 specification. This tests whether the pessimism costs bits, which is the paper's stated use. Not chosen: in the two-adder example the inputs are free and the adders exact, so the answer follows from arithmetic rather than measurement.
5. Longer filters. Track how the gap grows with 5 and 7 taps. Not chosen: exhaustive maxima beyond 3 taps need a dynamic program over partial sums, more new code than this box allows, and a bug there would contaminate the ground truth.
6. Rounding instead of truncation. Two-sided errors need absolute values, which polyhedral contracts express only by splitting into two contracts per operation. Not chosen: it changes the paper's method rather than testing its claim.
7. Tool slack. Compare B_P from Pacti with the closed-form sum of the contract constants to see whether Pacti's variable elimination loses or gains anything. Kept as a secondary check inside idea 2.

## Novelty check

Searched on 2026-12-01 for about 6 minutes: OpenAlex citing works of the Pacti journal version (record W4404482918, which merges the arXiv version; 32 citing works, https://api.openalex.org/works?filter=cites:W4404482918), an OpenAlex keyword search for contract-based fixed-point word length, and three web searches on exact worst-case FIR error, affine arithmetic pessimism, and constant-multiplier truncation error. None of the 32 citing works is about fixed-point arithmetic by title; the authors' later works in the list ("Some Algebraic Aspects of Assume-Guarantee Reasoning", "Computing GR(1) Assume-Guarantee Contracts") are theory and temporal logic. Closest work found:

- Fang, Rutenbar and Chen, "Fast, accurate static analysis for fixed-point finite-precision effects in DSP designs", ICCAD 2003, https://www.cs.york.ac.uk/rts/docs/SIGDA-Compendium-1994-2004/papers/2003/iccad03/pdffiles/04c_1.pdf. Affine-arithmetic hard bounds against a maximum over 10^6 random inputs for FIR, WHT and IDCT kernels; reports that hard bounds loosen as kernels grow. No exhaustive maximum and no split of the slack by source.
- Volkova, Hilaire and Lauter, "Arithmetic Approaches for Rigorous Design of Reliable Fixed-Point LTI Filters", IEEE Transactions on Computers 2019, https://doi.org/10.1109/tc.2019.2950658. Rigorous worst-case error bounds for state-space filters through the worst-case peak gain; a different, non-compositional analysis.
- Hilaire, Ouzia and Lopez, "Optimal Word-Length Allocation for the Fixed-Point Implementation of Linear Filters and Controllers", ARITH 2019, https://doi.org/10.1109/arith.2019.00040. Word-length optimization from an error bound; the bound is taken as given, its tightness is not measured.
- De Dinechin et al., "Table-Based versus Shift-And-Add constant multipliers for FPGAs", ARITH 2019 preprint, http://martin-kumm.de/preprints/2019_ARITH_Dinechin.pdf. Splits a real-constant multiplier's error into coefficient and product parts bounded by the triangle inequality, the same split as the Pacti contract, and notes zero low bits in tables for integer constants.
- "On the Systematic Creation of Faithfully Rounded Commutative Truncated Booth Multipliers", arXiv 2404.14069, https://arxiv.org/html/2404.14069. Proves when truncated-multiplier error bounds are attained, for variable operands; constant operands are not treated.
- Ménard, Rocher and Sentieys, "Analytical Fixed-Point Accuracy Evaluation in Linear Time-Invariant Systems", IEEE TCAS-I 2008, https://doi.org/10.1109/tcsi.2008.923279. Noise power rather than worst case, so a different error metric.

Verdict: the parts are known (worst-case per-operation bounds, exhaustive checks, the trailing-bit structure of constant products). What I did not find is a measurement of where a compositional contract bound loses tightness, or a test of the paper's own explanation. Ideas 2 and 3 are framed as that measurement, with B_T as the strongest per-operation comparator, not as a new bounding method.

## Chosen hypothesis

Mechanism. A contract bound adds one worst case per operation. It is loose for two different reasons: a single operation's worst case is not reachable (lattice and coincidence slack inside the operation), or reachable worst cases of different operations cannot happen on the same input (the paper's explanation). The second needs operations that share inputs or a truncating adder whose residual depends on its operands' low bits. The first exists in every multiplier whose coefficient has trailing zeros or whose coefficient error and residual peak at different inputs.

H1: in 3-tap direct-form filters with unsigned truncating arithmetic and adders that drop fractional bits, most of the gap comes from inside single operations, so the cross-operation share S = (B_T minus E) / (B_P minus E) has a median below 0.5.

How the outcomes differ:
- The 95 percent cluster-bootstrap interval for the median of S lies below 0.5: H1 holds; tightening per-operation contracts can recover most of the gap without giving up composition.
- The interval lies above 0.5: the paper's explanation holds for this family, and per-operation tightening cannot remove most of the pessimism.
- The interval lies inside 0.40 to 0.60: a tie, both sources matter about equally.
- Otherwise: inconclusive at this cohort size.

Deterministic side prediction, checked on the development slice before the seal: when no adder drops fractional bits, as in the paper's own filter, S = 0 exactly because the per-tap errors are separable, and B_P minus B_L equals the sum over multipliers of (g minus 1)·2^-(xf+cf).
