"""Sealed extension run: paired gap over independently drawn true models (PROTOCOL.md).

Checks the seal first and refuses to overwrite an existing run directory.
Usage: python scripts/run_extension.py <run-id>
"""
import json
import os
import sys
import time

import numpy as np
import torch

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, PKG)
from prt_local import check_seal, open_new  # noqa: E402
from src import core  # noqa: E402

EVAL_MODEL_SEEDS = list(range(2000, 2041))
INIT_SWEEP_MODELS = 10
N_TRAIN, N_TEST = 10000, 10000
INIT_SEEDS_SPWLIN = (0, 1, 2)
PRIMARY = ("ova_logistic_lin", "ova_logistic_spwlin")


def mechanism(model, xte, yte, pred):
    """Share of linear one-vs-all errors whose true class borders two or more classes in the disk, and that classes' mass."""
    mass, sandwiched = core.sandwiched_mass(model, xte)
    err = pred != yte
    in_sand = np.isin(yte, sandwiched)
    share = float((err & in_sand).sum() / err.sum()) if err.sum() else None
    return {"sandwiched": [int(c) for c in sandwiched], "sandwiched_mass": mass, "error_share_sandwiched": share,
            "n_errors": int(err.sum())}


def run_model(ms, sweep_inits):
    model = core.true_model(ms)
    xtr, ytr = core.sample(model, N_TRAIN, ms * 10 + 1)
    xte, yte = core.sample(model, N_TEST, ms * 10 + 2)
    row = {"model_seed": ms}
    t0 = time.time()
    lin = core.train(PRIMARY[0], xtr, ytr, init_seed=0)
    acc_lin, pred_lin = core.accuracy(PRIMARY[0], lin, xte, yte)
    row["acc_lin"] = acc_lin
    row["acc_spwlin_by_init"] = {}
    for s in (INIT_SEEDS_SPWLIN if sweep_inits else INIT_SEEDS_SPWLIN[:1]):
        m = core.train(PRIMARY[1], xtr, ytr, init_seed=s)
        acc, pred = core.accuracy(PRIMARY[1], m, xte, yte)
        row["acc_spwlin_by_init"][str(s)] = acc
        if s == 0:
            with torch.no_grad():
                layer1 = m(torch.from_numpy(xte)).argmax(dim=1).numpy()
            row["corollary4_agreement"] = float((layer1 == pred).mean())
    row["acc_spwlin"] = row["acc_spwlin_by_init"]["0"]
    row["gap"] = row["acc_spwlin"] - acc_lin
    row["mechanism"] = mechanism(model, xte, yte, pred_lin)
    row["seconds"] = round(time.time() - t0, 2)
    return row


def summarize(rows):
    gaps = np.array([r["gap"] for r in rows])
    k = len(gaps)
    mean, sd = float(gaps.mean()), float(gaps.std(ddof=1)) if k > 1 else 0.0
    rng = np.random.default_rng(12345)
    boot = np.array([rng.choice(gaps, k, replace=True).mean() for _ in range(10000)])
    lo, hi = float(np.percentile(boot, 2.5)), float(np.percentile(boot, 97.5))
    if lo > 0.01:
        verdict = "supported: interval above 0.01"
    elif lo >= -0.01 and hi <= 0.01:
        verdict = "tie: interval inside plus or minus 0.01"
    elif hi < -0.01:
        verdict = "reversed: interval below minus 0.01"
    else:
        verdict = "inconclusive"
    spread = [max(r["acc_spwlin_by_init"].values()) - min(r["acc_spwlin_by_init"].values()) for r in rows
              if len(r["acc_spwlin_by_init"]) > 1] or [0.0]
    shares = [r["mechanism"]["error_share_sandwiched"] for r in rows if r["mechanism"]["error_share_sandwiched"] is not None]
    masses = [r["mechanism"]["sandwiched_mass"] for r in rows if r["mechanism"]["error_share_sandwiched"] is not None]
    return {"k_models": k, "mean_gap": mean, "sd_gap": sd, "ci95_bootstrap": [lo, hi], "verdict": verdict,
            "models_gap_positive": int((gaps > 0).sum()),
            "init_spread_spwlin_median": float(np.median(spread)), "init_spread_spwlin_max": float(max(spread)),
            "corollary4_agreement_min": min((r["corollary4_agreement"] for r in rows if "corollary4_agreement" in r), default=None),
            "mechanism_error_share_sandwiched_mean": float(np.mean(shares)) if shares else None,
            "mechanism_sandwiched_mass_mean": float(np.mean(masses)) if masses else None}


def main():
    run_id = sys.argv[1]
    changed = check_seal(PKG)
    if changed:
        sys.exit(f"seal check failed: {changed}")
    out_dir = os.path.join(PKG, "results", "extension", run_id)
    os.makedirs(out_dir, exist_ok=False)
    rows = []
    with open_new(os.path.join(out_dir, "progress.jsonl")) as prog:
        for i, ms in enumerate(EVAL_MODEL_SEEDS):
            row = run_model(ms, sweep_inits=i < INIT_SWEEP_MODELS)
            rows.append(row)
            prog.write(json.dumps(row) + "\n")
            prog.flush()
    with open_new(os.path.join(out_dir, "results.json")) as f:
        json.dump({"rows": rows, "summary": summarize(rows)}, f, indent=1)


if __name__ == "__main__":
    main()
