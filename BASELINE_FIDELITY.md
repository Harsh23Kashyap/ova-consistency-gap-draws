# Baseline fidelity

## Reported

Zhang and Agarwal, NeurIPS 2020, Section 5.1, first synthetic data set (d = 2, n = 4, x uniform on a disk of radius 0.5 centred at (0.3, -0.1), biases (0.2, 0.1, -0.1, -0.2), unit-norm Gaussian class weights).

- Figure 1 caption, 10,000 training points: one-vs-all logistic over linear scores reaches test accuracy 0.886; one-vs-all logistic over the shared piecewise linear class reaches 0.986.
- Figure 3 left, read from the plot (approximate): at 10^4 samples the two one-vs-all surrogates over linear scores sit near 0.88 to 0.89, and multiclass logistic, Crammer-Singer and the two one-vs-all surrogates over the piecewise linear class sit near 0.99.
- One true model, one random initialization, no error bars.

## Ours

- No code or outputs are released, so this is a reimplementation (PyTorch 2.8.0 CPU, src/core.py), not a released-output replay.
- The paper's true-model seed is not given, so its exact model cannot be regenerated. We draw development true models from seeds 1000, 1001 and 1002 with the stated construction. A different draw changes the class geometry, so the 0.886 figure is not expected to match number for number.
- Batch size 100 (unstated in the paper). Initialization is PyTorch's default for nn.Linear with init seed 0. Optimizer, epochs and schedule follow footnote 8.
- Training size 10,000 (the Figure 1 setting), test size 10,000. No sample-size sweep at quick depth.
- Development slice only: model seeds 1000 to 1002. Evaluation seeds are fixed in PROTOCOL.md and are not touched before the seal.

## Tolerance

Stated before running. The baseline counts as reproducing the reported ordering if, on at least 2 of 3 development models:

1. one-vs-all logistic over the piecewise linear class is at least 0.97, and multiclass logistic and Crammer-Singer are at least 0.97 (paper: about 0.99);
2. one-vs-all logistic over the piecewise linear class beats one-vs-all logistic over linear scores by at least 0.02.

A model on which every class is separable from the rest by one line (no class with two neighbours inside the disk) is expected to show no gap; such a model counts toward criterion 1 only and is reported, not dropped. Absolute agreement with 0.886 is not required, for the seed reason above.

## Verdict

Filled after the run (actual local execution, 2026-12-02, results/baseline/dev-2-batch10/results.json; the batch 100 pass in results/baseline/dev-1/ is kept as a failed attempt).

Test accuracy, 10,000 training and 10,000 test points, init seed 0, batch 10:

| Model seed | MC logistic | Crammer-Singer | OvA logistic, linear | OvA hinge, linear | OvA logistic, piecewise linear | OvA hinge, piecewise linear |
|---|---|---|---|---|---|---|
| 1000 | 0.9861 | 0.9859 | 0.9251 | 0.8948 | 0.9852 | 0.9879 |
| 1001 | 0.9839 | 0.9824 | 0.9794 | 0.9810 | 0.9831 | 0.9822 |
| 1002 | 0.9917 | 0.9895 | 0.9879 | 0.9877 | 0.9916 | 0.9905 |

- Criterion 1 (multiclass logistic, Crammer-Singer and OvA logistic over the piecewise linear class all at least 0.97): met on 3 of 3 models.
- Criterion 2 (OvA logistic gap at least 0.02): met on 1 of 3 models (gap 0.0601 on seed 1000; 0.0037 on seeds 1001 and 1002).
- The stated tolerance needed both criteria on 2 of 3 models, so the baseline is outside tolerance on criterion 2. The geometry exemption did not apply: the classes-with-two-neighbours measure flagged 99 to 100 percent of disk mass on all 3 models, so it does not separate the models and is kept only as a descriptive measure.

Discrepancy decision: the training pipeline reproduces the paper's level for the consistent methods (0.98 to 0.99 against the reported about 0.99) and the reported ordering (piecewise linear at least as good as linear for OvA logistic) holds on 3 of 3 models, but the size of the gap depends on the true model drawn: one draw gives a gap of the reported kind (0.060 against 0.100 in Figure 1), two give almost none. We do not tune further to force the gap. This draw dependence is the question the sealed extension measures over 41 fresh models.
