# Ideas

## Candidates

1. Seed sweep over true models: repeat the Figure 1 comparison (one-vs-all logistic over linear scores versus over the shared piecewise linear class) over many independently drawn true models and report the distribution of the paired gap. Cheap, and it tests the main weakness (one draw).
2. Initialization sweep: for fixed true models, train the non-convex piecewise linear objective from several initializations and report the spread of test accuracy. Tests footnote 7 directly.
3. Geometry predictor: relate the per-model gap to how many classes border two or more others inside the disk, which is the condition under which one-vs-rest is not linearly separable.
4. Sample-size sweep with repetitions: redo Figure 3 left with error bars over models. Larger cost; not at quick depth.
5. The d = 100, n = 10 setting of Figure 3 right with a few models. Larger cost; not at quick depth.

## Novelty check

Not searched (quick depth). The closest paper already met in the reading is the chosen paper itself (Zhang and Agarwal, NeurIPS 2020, https://proceedings.neurips.cc/paper_files/paper/2020/hash/c4c28b367e14df88993ad475dedf6b77-Abstract.html), which reports one true model and one initialization; Long and Servedio (ICML 2013) is cited there for the theory, not read here.

## Chosen hypothesis

Candidate 1, with candidate 2 as a secondary measure. Mechanism: one-vs-all over linear scores fails when a class cannot be cut from the rest by one line; the min-over-pairwise-differences layer removes that restriction while keeping a linear argmax. Most random 4-class models on the disk have at least one such class, so the hypothesis is that the paired gap (piecewise linear minus linear, one-vs-all logistic, 10,000 training points) is positive on average over random true models, with a 95 percent interval above 0.01. Outcomes that can be told apart: interval above 0.01 (typical effect), interval inside plus or minus 0.01 (tie), interval below minus 0.01 (reversal). Mechanism check: on the evaluation models, the linear one-vs-all errors should fall mostly in classes with two or more neighbours inside the disk.
