# The one-vs-all gap of "Bayes consistency vs. H-consistency" over 41 random true models

This project reimplements one synthetic experiment from Mingyuan Zhang and Shivani Agarwal, "Bayes consistency vs. H-consistency", NeurIPS 2020 (Section 5.1, d = 2 inputs, n = 4 classes), and then measures it over many random true models instead of one. No code was released with the paper, so both arms are our own NumPy and PyTorch CPU code written from the paper's text.

- [Live study and interactive explorer](https://harsh23kashyap.github.io/ova-consistency-gap-draws/)
- [GitHub repository](https://github.com/Harsh23Kashyap/ova-consistency-gap-draws)

## Question

Figure 1 of the paper shows one-vs-all logistic at 0.886 test accuracy over linear scores and 0.986 over a piecewise linear class, on one true model: a gap of about 0.10. How large is that gap over 41 independently drawn true models of the same construction?

## Finding

- Over 41 true models (seeds 2000 to 2040, fixed before the run), the piecewise linear class beat the linear-score control by a mean paired test accuracy gap of 0.0118, 95 percent bootstrap interval 0.0076 to 0.0167.
- Control (linear scores) mean accuracy 0.9793; treatment (piecewise linear class) 0.9910.
- The gap is positive on 38 of 41 models and above 0.01 on 18 of 41. Median 0.0045, largest 0.0771. None of the 41 reached the 0.10 of Figure 1.
- The sealed target, a lower bound above 0.01, was missed. The verdict is inconclusive.
- Limit: the paper does not state batch size or initialization. We chose batch 10 on 3 development models, and there the paper's gap of at least 0.02 appeared on 1 of 3, so our training may differ from the authors'.

Details and every number's source: FINDINGS.md, CLAIMS.md, claims.json.

## What was reproduced, extended and built

- Reproduced: the Section 5.1 setup, d = 2, n = 4, 10,000 training and 10,000 test points. The consistent methods reached 0.98 to 0.99 on 3 of 3 development models, near the paper's about 0.99.
- Extended and measured: the same comparison over 41 true models, with an initialization sweep (seeds 0, 1, 2 on 10 models) and a Corollary 4 agreement check (1.0 on 41 of 41).
- Application: a static site (website/) with a bench for the 41 models, a two-model comparison, an export and one chart of the 41 sorted gaps.

## How to run

From this folder, with uv installed:

    cd environment && uv sync && cd ..
    environment/.venv/bin/python -m pytest tests -q
    environment/.venv/bin/python scripts/run_extension.py <new-run-id>
    python3 validate/validate_extension.py
    environment/.venv/bin/python -B rerun/rerun_subset.py <new-name> 2000 2001 2040

The extension run took 2,740 s on a shared laptop CPU. The validator and the rerun comparison write with exclusive create and refuse to overwrite earlier results. Runners need the project toolkit two folders above (prt_local.py).

Site:

    cd website && npm ci && npm run build && npm run check
    npm run preview

## Evidence labels

The primary result is `actual local execution` under a `locally frozen` protocol. The numbers were recomputed by `separately implemented local validation` (26 of 26 checks, 6 of 6 planted corruptions rejected). A `clean rerun` covers 3 of 41 models (exact match on 12 of 12 fields); the other 38 are `unrun` for the rerun. The site is `locally QA checked` (39 of 39 checks) and `awaiting deployment`.

## Limits

- One setting only. The Figure 3 sample-size sweep, the d = 100 setting, hinge losses and the real-data table are not tested.
- The theorems of the paper are proved, not estimated. This study does not test them.
- The clean rerun covers 3 of 41 models.

## Licenses and credits

Our code is MIT (LICENSE). Third-party tools and the design checklist are credited in THIRD_PARTY_NOTICES.md; data and paper use in DATA_AND_LICENSES.md.

Harsh Kashyap conducted this independent study. It has no affiliation with or endorsement from the paper’s authors or the University of Pennsylvania.
