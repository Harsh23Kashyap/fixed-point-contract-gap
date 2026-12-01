# Substance

## What an expert learns

In 3-tap unsigned truncating filters whose adders drop 1 or 2 bits, worst cases of different operations failing to coincide explain a median 0.229 of the gap between Pacti's composed error bound and the exhaustive maximum (95 percent interval 0.169 to 0.287 over 40 coefficient triples), so most of the pessimism sits inside single operation contracts, and in the paper's own filter, whose adders drop no bits, that cross-operation share is 0.

## Strongest objection

The paper says each contract "considers the worst-case scenario, which might not occur at the same time" (page 18). That sentence can also cover the two worst-case terms inside one multiplier contract: the coefficient error is largest at the largest input, while the truncation residual peaks at other inputs. Under that reading the within-operation share (median 0.505) is non-coincidence too, the only part outside the paper's explanation is the lattice share (median 0.172), and the result says where the non-coincidence sits, mostly inside single operations, rather than contradicting the explanation. PROTOCOL.md fixed the cross-operation reading before the run, and S does not depend on how the rest of the gap is split between lattice and within-operation slack, but the paper's wording does not settle which reading the authors meant.

A narrower objection: the cohort covers only 3 taps, unsigned truncation and inputs of at most 6 bits, and B_T is the tightest bound only among per-operation contracts with a constant error term. Contracts that track relations between operations were not tried.

## Auditor verdict

Accept (stage 17, 2026-12-01). The result has its denominator (320 of 320 primary configurations, 40 triples), a negative control that behaves as the protocol requires (160 of 160), a frozen protocol, a separately written validator over all 480 configurations and a clean rerun with 0 differences. The strongest objection above limits how the result reads against the paper's sentence; it does not make the measurement thin. Re-checked after the stage 15 site fix: the verdict stays accept, because the fix and the one new site display defect change no claim or result. Re-checked again after the fmt() fix in website/src/draw.ts: still accept, because that fix is display only. Details in AUDIT.md.
