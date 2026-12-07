# Exposure ledger

Every look at data or results before the seal, in order.

| When | What was run | Seeds touched | What was seen |
|---|---|---|---|
| 2026-12-02 | scripts/run_baseline.py dev-1, batch 100, n_train 10,000 | model seeds 1000, 1001, 1002 | all six test accuracies (results/baseline/dev-1/); multiclass logistic only 0.92 to 0.99, so batch 100 undertrains |
| 2026-12-02 | inline probe of batch size 10 and 32 on model seed 1000 (not saved to a file; numbers here) | model seed 1000 | batch 10: multiclass logistic 0.9861, OvA logistic linear 0.9251, OvA logistic piecewise linear 0.9852; batch 32: 0.9739, 0.9092, 0.9722. Batch 10 adopted |
| 2026-12-02 | scripts/run_baseline.py dev-2-batch10 via prt heavy, batch 10 (results/baseline/dev-2-batch10/, log results/baseline-dev-2.log) | model seeds 1000, 1001, 1002 | all six test accuracies; OvA logistic gaps (piecewise linear minus linear) 0.0601, 0.0037, 0.0037 |
| 2026-12-02 | discriminating-power calculation on those 3 gaps (numbers in PROTOCOL.md) | model seeds 1000 to 1002 | mean 0.0225, sd 0.0326; sets the cohort at 41 models |

Evaluation model seeds 2000 to 2040 have not been drawn, trained or looked at before the seal.
