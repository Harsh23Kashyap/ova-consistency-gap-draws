# Feasibility

## Machine

Apple M4 Pro laptop, CPU only, 30 GB free disk at the time of setup (2026-12-02).

## Tools and install commands used

- uv 0.11.31 (Homebrew), managing CPython 3.12.13.
- `cd environment && uv lock && uv sync` with pyproject.toml pinning numpy 2.2.6, torch 2.8.0 and pytest 8.4.2. The wheels came from the shared uv cache.
- Lockfile: environment/uv.lock, sha256 46ba1138df7279d475a4c7759a638d324af36abd2ee30c2ecbe8bafca36104f9. pyproject.toml sha256 731c521e487352b0f3da0d794b5bc7f64e9fdf33bdb9438e9dedc0437d382163.
- No npm packages and no release binaries are used.

## Pinned inputs

- Paper PDF, private/papers/neurips20-bayes-vs-h-consistency.pdf, sha256 854cdd98e90490253e60b8d11ff6bd01b9acc9ccd8697cc4ca40c21a105dbc9b.
- No upstream code. Data are synthetic and regenerated from seeds by src/core.py.

## Preflight

- `.venv/bin/python -c "import torch, numpy"` printed 2.8.0 and 2.2.6.
- `.venv/bin/python -m pytest ../tests -q`: 6 passed (actual local execution, 2026-12-02).
- Measured training times, batch 10, 10,000 points, model seed 1000: multiclass logistic 35.6 s, Crammer-Singer 21.8 s, one-vs-all logistic over linear scores 8.2 s, one-vs-all hinge over linear scores 8.6 s. Times for the piecewise linear class are in the baseline log.
- The first development pass used batch 100 and undertrained (multiclass logistic 0.9185 on model seed 1000). Batch 10 was adopted after a probe; both are in results/exposure-ledger.md.
