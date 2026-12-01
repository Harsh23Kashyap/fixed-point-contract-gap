# Claims

Every sentence and number meant for the site or the email, with its evidence label and the files that back it. claims.json holds the same entries with their display_values. C15 and C16 differ from numbers printed in the paper, so they belong in the methods and limits text and never in a headline (LOCAL_STATUS.json has sensitive_finding set).

## C1

Pacti's paper bounds the output error of fixed-point circuits by composing one contract per operation, and it attributes the bound's pessimism to worst cases that "might not occur at the same time" (page 18). This study measures how much of the gap between that bound and the true worst-case error comes from worst cases of different operations not coinciding, and how much from slack inside single operation contracts.

Label: locally frozen

Evidence: `PROTOCOL.md#Question`; `results/freeze.json#/files`

## C2

B_P is the bound Pacti composes from the paper's per-operation contracts, B_T is the sum of the exact maximum error of each operation on its own, and E is the exhaustive maximum error over every input triple, computed in exact integer arithmetic. The cross-operation share S is (B_T minus E) divided by (B_P minus E).

Label: locally frozen

Evidence: `PROTOCOL.md#Methods`; `PROTOCOL.md#Primary endpoint`

## C3

Across 320 of 320 primary configurations from 40 coefficient triples, the median cross-operation share is 0.229, with a 95 percent cluster-bootstrap interval of 0.169 to 0.287.

Label: clean rerun (also earned: actual local execution, separately implemented local validation)

Evidence: `results/extension/run-1/analysis.json#/cross_op_share/median`; `results/extension/run-1/analysis.json#/cross_op_share/ci95`; `results/extension/run-1/analysis.json#/cross_op_share/rows`; `results/extension/run-1/analysis.json#/cross_op_share/clusters`; `results/extension/run-1/analysis.json#/primary_with_gap`; `results/extension-validation.json#/recomputed/primary_endpoint`; `results/rerun.json#/matched`

## C4

The sealed target, an interval upper limit below 0.5, is met: most of the gap comes from inside single operations.

Label: clean rerun (also earned: actual local execution, separately implemented local validation)

Evidence: `results/extension/run-1/analysis.json#/verdict`; `results/extension-validation.json#/recomputed/verdict`; `PROTOCOL.md#Primary endpoint`

## C5

In 38 of 40 triples the median share is below 0.5 (exact two-sided sign test, p = 1.5e-9). The 2 triples above 0.5 are (27, 36, 11) at 0.511 and (10, 43, 43) at 0.594.

Label: clean rerun (also earned: actual local execution, separately implemented local validation)

Evidence: `results/extension/run-1/analysis.json#/sign_test`; `results/extension-validation.json#/recomputed/sign_test`; `results/extension/run-1/group-031.json`; `results/extension/run-1/group-036.json`; `results/extension-validation.json#/reported_number_review`

## C6

Negative control: in the 160 exact-adder configurations, whose adders drop no bits, B_T equals E exactly in 160 of 160, so the cross-operation share is 0 in each, as the protocol requires.

Label: clean rerun (also earned: actual local execution, separately implemented local validation)

Evidence: `results/extension/run-1/analysis.json#/exact_adders_rows`; `results/extension/run-1/analysis.json#/exact_adders_cross_share_zero`; `results/extension-validation.json#/recomputed/counts`; `results/extension-validation.json#/checks`

## C7

No bound fell below E in any of the 480 configurations, Pacti composition failed in 0 of 320 primary configurations, and Pacti's bounds equal the closed-form sums of the contract constants within 2.9e-16.

Label: clean rerun (also earned: actual local execution, separately implemented local validation)

Evidence: `results/extension/run-1/analysis.json#/unsound_rows`; `results/extension/run-1/analysis.json#/pacti_failure_fraction`; `results/extension/run-1/analysis.json#/primary_composed`; `results/extension/run-1/analysis.json#/max_abs_tool_slack_pacti`; `results/extension-validation.json#/recomputed/max_abs_bound_minus_closed_form`

## C8

Descriptive, with no test: the median lattice share is 0.172 (interval 0.132 to 0.254) and the median within-operation share is 0.505 (interval 0.435 to 0.575).

Label: clean rerun (also earned: actual local execution, separately implemented local validation)

Evidence: `results/extension/run-1/analysis.json#/secondary/lattice_share`; `results/extension/run-1/analysis.json#/secondary/within_op_share`

## C9

Per word-length setting, the median cross-operation share runs from 0.108 (6-bit inputs, 8-bit coefficients, adders that drop 1 bit) to 0.410 (6-bit inputs, 6-bit coefficients, adders that drop 2 bits).

Label: clean rerun (also earned: actual local execution, separately implemented local validation)

Evidence: `results/extension/run-1/analysis.json#/per_setting_median_cross_share`; `results/extension-validation.json#/recomputed/per_setting_median_S`

## C10

In 4 of 4 input and coefficient pairs, adders that drop 2 bits give a higher median cross-operation share than adders that drop 1 bit.

Label: clean rerun (also earned: actual local execution, separately implemented local validation)

Evidence: `results/extension/run-1/analysis.json#/per_setting_median_cross_share`

## C11

Single configurations range from a cross-operation share of 0 to 0.939.

Label: clean rerun (also earned: actual local execution, separately implemented local validation)

Evidence: `results/extension/run-1/group-000.json#/0/cross_op_share`; `results/extension/run-1/group-028.json#/2/cross_op_share`; `results/extension-validation.json#/reported_number_review`

## C12

In the paper's own filter (coefficients 0.2, 0.6 and 0.2, every signal 6 bits with no integer bits), the gap of 167/20480 = 0.008154296875 splits into 21.0 percent lattice slack, 79.0 percent within-operation slack and 0 cross-operation slack. Its adders drop no bits, so it behaves like the negative control.

Label: actual local execution

Evidence: `results/dev/baseline/baseline.json#/result/filter/closed_form`; `results/dev/baseline/baseline.json#/result/filter/closed_form_lattice`; `results/dev/baseline/baseline.json#/result/filter/b_tap`; `results/dev/baseline/baseline.json#/result/filter/exhaustive/max_error`; `BASELINE_FIDELITY.md#Verdict`

## C13

An independent reimplementation of the paper's contracts, composed by Pacti at commit 8892ecb, reproduces every saved number of the released case-study notebook: x5a ≤ 5.8125, x5e ≤ 0.1875 and word length x3n = 6 for the two-adder circuit, and a filter bound of 315/4096 = 0.076904296875.

Label: actual local execution

Evidence: `results/dev/baseline/baseline.json#/result/two_adder_p4_0.0625`; `results/dev/baseline/baseline.json#/result/filter/b_pacti`; `results/dev/baseline/baseline.json#/result/filter/closed_form`; `BASELINE_FIDELITY.md#Verdict`

## C14

The filter's exhaustive maximum error over all 262,144 input triples is 11/160 = 0.06875, the same value the notebook's loop reaches over 41,664 increasing triples (15.9 percent of the inputs).

Label: actual local execution

Evidence: `results/dev/baseline/baseline.json#/result/filter/exhaustive`; `results/dev/baseline/baseline.json#/result/filter/notebook_replay`; `BASELINE_FIDELITY.md#Verdict`

## C15

The paper does not state the filter's word lengths. With the notebook's setting the bound and the exhaustive maximum are 0.0769 and 0.06875; the paper prints 0.769 and 0.688, about ten times these values, which is read here as a lost decimal place, an inference the authors have not confirmed.

Label: actual local execution

Evidence: `results/dev/baseline/baseline.json#/result/filter/b_pacti`; `results/dev/baseline/baseline.json#/result/filter/exhaustive_float`; `BASELINE_FIDELITY.md#Reported`; `BASELINE_FIDELITY.md#Verdict`

## C16

The two-adder bound x5a ≤ 5.8125 needs the notebook's input bound x4 ≤ 0.0625; the paper's text gives x4 ≤ 0.03125, which yields x5a ≤ 5.78125. Word length x3n = 6 under both.

Label: actual local execution

Evidence: `results/dev/baseline/baseline.json#/result/two_adder_p4_0.0625/x5a_bound`; `results/dev/baseline/baseline.json#/result/two_adder_p4_0.03125/x5a_bound`; `results/dev/baseline/baseline.json#/result/two_adder_p4_0.03125/word_length_x3n`

## C17

The 40 triples come from a seeded rule fixed in a local seal before any evaluation configuration was computed. Each triple is crossed with 8 primary word-length settings and 4 exact-adder settings, 480 configurations in all.

Label: locally frozen

Evidence: `results/freeze.json#/files`; `PROTOCOL.md#Evaluation cohort`; `results/exposure-ledger.md`; `results/extension-validation.json#/checks`

## C18

A separately written validator, which does not import the study code, recomputed E, B_T and both closed forms from first principles in 480 of 480 configurations, passed 32 of 32 checks on the first run and 31 of 31 on the rerun, and rejected 15 of 15 planted corruptions on each.

Label: separately implemented local validation

Evidence: `results/extension-validation.json#/passed`; `results/extension-validation.json#/checks`; `results/extension-validation.json#/corruption_tests`; `results/extension-validation.json#/recomputed/configurations_recomputed_from_first_principles`; `results/extension-run-2-validation.json#/checks`; `results/extension-run-2-validation.json#/corruption_tests`

## C19

A clean rerun in a fresh environment built from the lockfile matched the first run, with 0 differences over 480 configuration rows and 25,565 compared values.

Label: clean rerun

Evidence: `results/rerun.json#/matched`; `results/rerun.json#/difference_count`; `results/rerun.json#/compared_counts`

## C20

The interval moves at the third decimal with the order in which the bootstrap draws triples: 0.169 to 0.287 in sorted order, as recorded, and 0.168 to 0.295 in cohort order. The protocol does not fix the order, and the verdict is the same in both.

Label: separately implemented local validation

Evidence: `results/extension-validation.json#/recomputed/primary_endpoint_ci95`; `results/extension-validation.json#/recomputed/ci_variants_matching_within_1e-12`

## C21

The sealed run took 216.1 s of wall time on a laptop CPU for 480 configurations. Timing is descriptive and was not compared between runs.

Label: actual local execution

Evidence: `results/extension/run-1/analysis.json#/wall_seconds`; `results/extension-run.json#/started`; `results/extension-run.json#/finished`

## C22

Only 3-tap direct-form filters with unsigned truncating arithmetic, no integer bits, 5- or 6-bit inputs and 6- or 8-bit coefficients were tested; signed or rounding arithmetic, longer filters and wider inputs were not.

Label: locally frozen

Evidence: `PROTOCOL.md#Evaluation cohort`; `PROTOCOL.md#Validation scope`

## C23

The validator checked Pacti's bounds against closed-form sums of the contract constants, not by a second Pacti composition, and it was written by an agent from the same model family as the study code, so it is not independent replication.

Label: separately implemented local validation

Evidence: `results/extension-validation.json#/not_recomputed`; `results/extension-validation.json#/validator`

## C24

The freeze is a local sha256 seal, not a public pre-registration.

Label: locally frozen

Evidence: `results/freeze.json`; `PROTOCOL.md#Status at registration`
