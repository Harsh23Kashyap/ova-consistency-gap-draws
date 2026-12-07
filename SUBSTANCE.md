# Substance

## What an expert learns

In the paper's own d = 2, n = 4 synthetic construction, the piecewise linear class helps one-vs-all logistic on 38 of 41 random true models, but the typical gain is about 0.01 (mean 0.0118, median 0.0045), not the 0.10 of the single Figure 1 model.

## Strongest objection

Batch size and initialization are not stated in the paper, and we chose batch 10 on 3 development models where the baseline gap reached the reported kind on only 1 of 3; a different training setup could change how often the linear one-vs-all arm fails, so the small typical gap may reflect our setup rather than the construction.

## Auditor verdict

Accept. All 11 claims in claims.json trace to a results file, the validator record or a sealed document, and the numbers match on recomputation (mean gap 0.011756, interval 0.007551 to 0.016730, 38 of 41 positive, arm means 0.9793 and 0.9910). The result is a stated miss, not a thin one: 41 sealed draws, an independent validator (26 of 26 checks, 6 of 6 corruptions rejected) and an exact clean rerun on 3 of 41 models. The baseline fidelity miss (1 of 3 development models) is disclosed as the strongest objection.
