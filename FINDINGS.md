# Findings: is the one-vs-all gap of Zhang and Agarwal (NeurIPS 2020) typical over random true models?

Paper: Mingyuan Zhang and Shivani Agarwal, "Bayes consistency vs. H-consistency", NeurIPS 2020. Setting: Section 5.1, d = 2, n = 4. No code was released, so both arms are our own NumPy and PyTorch CPU reimplementation from the paper's text.

## Primary result (actual local execution, locally frozen protocol)

Over 41 independently drawn true models (model seeds 2000 to 2040, fixed before the run), one-vs-all logistic over the shared piecewise linear class beat one-vs-all logistic over linear scores by a mean paired test accuracy gap of 0.0118. The 95 percent bootstrap interval is 0.0076 to 0.0167 (10,000 resamples of models).

The sealed target was a lower bound above 0.01, the precision floor. The lower bound is 0.0076, so the target was missed and the verdict is inconclusive. We do not read this as support for a gap above 0.01, and we do not read it as a tie.

- The gap is positive on 38 of 41 models, zero on 1 of 41 and negative on 2 of 41 (the two negatives are 0.0010 and 0.0005).
- It is above 0.01 on 18 of 41 models. The median gap is 0.0045, the largest 0.0771, the standard deviation 0.0153.
- Figure 1 of the paper reports 0.886 against 0.986 on one true model, a gap of about 0.10. None of our 41 draws reached a gap that large; the largest was 0.0771.

## Control beside it

The control arm is one-vs-all logistic over linear scores: same data, parameter count, optimizer, schedule, batch size and init seed. Mean test accuracy over the 41 models:

- control (linear scores): 0.9793, range 0.9118 to 0.9996
- treatment (piecewise linear class): 0.9910, range 0.9611 to 0.9998

## Secondary measures

- Corollary 4 check: on 41 of 41 models the treatment arm's argmax over the piecewise linear scores agreed with the argmax over its linear layer on every test point (agreement 1.0). This matches what Corollary 4 of the paper predicts.
- Initialization spread of the treatment arm over init seeds 0, 1 and 2, on the first 10 models: median 0.00025, max 0.0007. That spread is smaller than the gap, so the choice of one initialization does not drive the result.
- Descriptive only, no inference: on average 0.576 of control-arm errors fell in classes that border two or more classes inside the input disk.

## What failed

- Baseline fidelity. On 3 development models (seeds 1000 to 1002), the consistent methods reached 0.98 to 0.99 on 3 of 3, near the paper's about 0.99. The one-vs-all gap of at least 0.02 held on 1 of 3 only (0.0601, 0.0037, 0.0037). The pre-stated tolerance needed 2 of 3, so the baseline is outside tolerance on gap size. We did not tune further to force the gap.
- A first baseline pass at batch size 100 undertrained (multiclass logistic 0.9185 on development model 1000) and is kept as a failed attempt.
- The extension took 2,740 s, against a 28 minute estimate, on a shared CPU.

## Checks on the numbers

- Separately implemented local validation: an independent script that imports no producer code recomputed the mean gap, the bootstrap interval (exact match), the counts and the verdict. 26 of 26 checks passed, and 6 of 6 planted corruptions were rejected.
- Clean rerun: 3 of 41 models (seeds 2000, 2001 and 2040) were rerun in a clean process and matched exactly on 12 of 12 compared fields per model, timing excluded. The other 38 of 41 models have not been rerun, so the clean rerun label covers those 3 rows only.

## Limits

- One setting: d = 2, n = 4, 10,000 training and 10,000 test points, noise-free labels. The sample-size curve of Figure 3, the d = 100 setting, hinge losses and the real-data table are not tested.
- Batch size (10) and initialization are not stated in the paper. We chose them on the development slice, so our training differs from the authors' in ways we cannot check.
- The paper's theorems are proved, not estimated. This study says nothing against them. It asks only how large the Figure 1 gap is on a typical draw of the paper's own synthetic construction, Here the gap is positive on 38 of 41 draws and smaller than 0.10 on all 41.

## Unrun

- Clean rerun of the remaining 38 models, about 43 minutes: `cd <workspace>/toolkit && env PYTHONDONTWRITEBYTECODE=1 python3 -m prt heavy -- ./environment/.venv/bin/python -B ./rerun/rerun_subset.py clean-2 2002 2003 2004 2005 2006 2007 2008 2009 2010 2011 2012 2013 2014 2015 2016 2017 2018 2019 2020 2021 2022 2023 2024 2025 2026 2027 2028 2029 2030 2031 2032 2033 2034 2035 2036 2037 2038 2039`
- The Figure 3 sample-size sweep and the d = 100, n = 10 setting (not attempted at quick depth).
- A novelty search for later work repeating this experiment (not searched).
