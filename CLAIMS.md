# Claims

Every sentence and number that may appear on the site or in the email. Evidence pointers are relative to the package root; claims.json holds the same list with display values.

## C1

Over 41 independently drawn true models, one-vs-all logistic over the piecewise linear class beat one-vs-all logistic over linear scores by a mean test accuracy gap of 0.0118 (95 percent bootstrap interval 0.0076 to 0.0167).

- Label: actual local execution
- Evidence: results/extension/eval-1/results.json#/summary/k_models; results/extension/eval-1/results.json#/summary/mean_gap; results/extension/eval-1/results.json#/summary/ci95_bootstrap

## C2

The sealed target was a lower bound above 0.01, so the target was missed and the verdict is inconclusive.

- Label: locally frozen
- Evidence: PROTOCOL.md#Primary endpoint; results/extension-run.json#/primary/target_met; results/extension/eval-1/results.json#/summary/verdict

## C3

The gap is positive on 38 of 41 models and above 0.01 on 18 of 41; the median gap is 0.0045 and the largest 0.0771.

- Label: actual local execution
- Evidence: results/extension/eval-1/results.json#/summary/models_gap_positive; results/extension-validation.json#/recomputed/models_gap_above_0.01; results/extension-validation.json#/recomputed/median_gap; results/extension-validation.json#/recomputed/max_gap

## C4

Figure 1 of the paper reports 0.886 against 0.986 on one true model, a gap of about 0.10; none of our 41 draws reached a gap that large.

- Label: actual local execution
- Evidence: SOURCES.md; SELECTION.md; results/extension-validation.json#/recomputed/max_gap

## C5

Mean test accuracy over the 41 models was 0.9793 for the control (linear scores) and 0.9910 for the piecewise linear class.

- Label: actual local execution
- Evidence: results/extension/eval-1/results.json#/rows (mean of acc_lin and acc_spwlin over 41 rows)

## C6

On 41 of 41 models the treatment arm's argmax agreed with the argmax of its linear layer on every test point, as Corollary 4 predicts.

- Label: actual local execution
- Evidence: results/extension/eval-1/results.json#/summary/corollary4_agreement_min; results/extension-validation.json#/recomputed/models_corollary4_one

## C7

Over init seeds 0, 1 and 2 on the first 10 models, the treatment arm's accuracy spread had median 0.00025 and max 0.0007.

- Label: actual local execution
- Evidence: results/extension/eval-1/results.json#/summary/init_spread_spwlin_median; results/extension/eval-1/results.json#/summary/init_spread_spwlin_max

## C8

On 3 development models the one-vs-all gap of at least 0.02 held on 1 of 3 (0.0601, 0.0037, 0.0037), outside the pre-stated tolerance of 2 of 3.

- Label: actual local execution
- Evidence: BASELINE_FIDELITY.md#Verdict; results/baseline/dev-2-batch10/results.json

## C9

An independent validator recomputed every reported number: 26 of 26 checks passed and 6 of 6 planted corruptions were rejected.

- Label: separately implemented local validation
- Evidence: results/extension-validation.json#/passed; results/extension-validation.json#/checks; results/extension-validation.json#/corruption_tests

## C10

A clean rerun of 3 of 41 models matched exactly on 12 of 12 compared fields; the other 38 models have not been rerun.

- Label: clean rerun
- Evidence: results/rerun.json#/matched; results/rerun.json#/models_rerun; results/rerun.json#/compared

## C11

The study covers one setting, d = 2 and n = 4 with 10,000 training and 10,000 test points; the Figure 3 sample-size sweep and the d = 100 setting are unrun.

- Label: unrun
- Evidence: PROTOCOL.md#Validation scope; PROTOCOL.md#Unrun
