# Paper selection

Depth: express. Two candidates were shortlisted from the publications page (https://shivaniagarwal.net/publications/, checked 2026-12-02) and the first one that passed the feasibility gate was taken. No wider survey was done.

## Candidate 1: Efficient PAC learning for realizable-statistic models via convex surrogates

- Venue and year: NeurIPS 2025.
- Authors: Shivani Agarwal (sole author), University of Pennsylvania, as printed on the PDF.
- Open-access PDF: https://shivaniagarwal.net/wp-content/uploads/2025/11/neurips25-rsm-7.pdf (38 pages).
- Code: none. The paper checklist states "The paper does not include experiments" and "The paper does not include experiments requiring code."
- Data: none.
- Feasibility gate:
  - Authorship: pass.
  - Access: pass (author-hosted PDF).
  - Artifact: fail. There is no reported experiment to reproduce; any run would be a new authored diagnostic of a sample complexity bound, not a reproduction.
  - Data: not applicable.
  - Compute fit: likely fine, but nothing to compare against.
  - Scale: not applicable.
- Gate result: fail (no primary experiment). Substance was not scored.

<!-- slopscan-ignore: ai-vocab (verbatim paper title) -->
## Candidate 2: Bayes consistency vs. H-consistency: the interplay between surrogate loss functions and the scoring function class

- Venue and year: NeurIPS 2020 (spotlight, per the publications page).
- Authors: Mingyuan Zhang and Shivani Agarwal, both University of Pennsylvania (PDF header; OpenAlex lists the same two authors and affiliation). Agarwal is last author; Zhang is a PhD student she advised (https://shivaniagarwal.net/students/).
- Open-access PDF: https://shivaniagarwal.net/wp-content/uploads/2024/09/neurips20-bayes-vs-h-consistency.pdf (13 pages, main text plus appendix). Proceedings page: https://proceedings.neurips.cc/paper_files/paper/2020/hash/c4c28b367e14df88993ad475dedf6b77-Abstract.html
- Code: no release is linked from the paper or the publications page, so there is no LICENSE file to read. The method is a two-layer computation (n linear scores, then a min over pairwise differences) trained with AdamW, which is a short reimplementation in PyTorch or NumPy (both pip, BSD-style licenses).
- Data: the primary experiment (Section 5.1) uses synthetic data generated from a stated procedure, so there is no data license issue. The real-data table (Section 5.2) uses UCI and LIBSVM sets and is secondary.
- Feasibility gate:
  - Authorship: pass.
  - Access: pass.
  - Artifact: partial. No code, but the setup in Section 5.1 and footnote 8 (50 epochs, learning rate 0.01 halved every 5 epochs, AdamW, zero weight decay) is enough to reimplement.
  - Data: pass (synthetic, regenerated locally).
  - Compute fit: pass. The d = 2, n = 4 setting trains linear models on at most 30,000 points with a 10,000-point test set; six algorithms over a sample-size sweep should take a few minutes on a laptop CPU. Estimated at under 15 minutes per full run, so under 30 minutes with the clean rerun. Not measured yet.
  - Scale: pass. The effect (one-vs-all logistic over linear scores plateaus near 0.89 accuracy while the shared piecewise linear class reaches about 0.99, Figure 1 and Figure 3 left) is visible at the paper's own small scale; no downscaling is needed for the d = 2 case.
- Gate result: pass.
- Substance scores:
  - Scientific value: 24 of 30. It resolves a stated conflict between calibration and realizable H-consistency (Long and Servedio, ICML 2013) with a constructive fix.
  - Centrality: 22 of 25. Calibrated surrogates and consistency are the core of her multiclass work.
  - Headroom: 14 of 20. The paper reports one random initialization and notes the non-convex objective; seed variation and the d = 100 case are open checks.
  - Scale invariance: 13 of 15. The claim is about a 2D synthetic model, so the local run matches the paper's scale.
  - Application and fit: 7 of 10. CPU, NumPy or PyTorch, synthetic data.
  - Total: 80 of 100.

## Chosen paper

<!-- slopscan-ignore: ai-vocab (verbatim paper title) -->
Chosen paper: Candidate 2, "Bayes consistency vs. H-consistency: the interplay between surrogate loss functions and the scoring function class" (Zhang and Agarwal, NeurIPS 2020). It is the first of the two shortlisted papers that passes the gate. Candidate 1 has no experiment to reproduce. The reproduced result is Section 5.1, d = 2 and n = 4: accuracy against sample size for the six algorithms in Figure 3 (left), with the single-run accuracies 0.886 and 0.986 quoted in the Figure 1 caption.
