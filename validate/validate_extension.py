"""Independent validator for the sealed extension run eval-1.

Reads only raw outputs, results/freeze.json and the rules in PROTOCOL.md. Imports no producer module.
Usage: python3 validate/validate_extension.py   (writes results/extension-validation.json, refuses to overwrite)
"""
import copy
import hashlib
import json
import math
import os
import sys

import numpy as np

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
RUN = "results/extension/eval-1"
INPUTS = [f"{RUN}/results.json", f"{RUN}/progress.jsonl", "results/extension-run.json", "results/freeze.json",
          "results/receipts/extension-eval-1.json.gz"]
COHORT = list(range(2000, 2041))  # PROTOCOL.md, Evaluation cohort
DEV = {1000, 1001, 1002}
SWEEP_MODELS = 10  # first 10 models get init seeds 0, 1, 2
N_TEST = 10000
EPS = 1e-9


def sha256(rel):
    with open(os.path.join(PKG, rel), "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def load():
    with open(os.path.join(PKG, RUN, "results.json")) as f:
        res = json.load(f)
    with open(os.path.join(PKG, RUN, "progress.jsonl")) as f:
        prog = [json.loads(line) for line in f if line.strip()]
    with open(os.path.join(PKG, "results/extension-run.json")) as f:
        run = json.load(f)
    return {"results": res, "progress": prog, "run": run}


def verdict_of(lo, hi):
    """Outcome rules from PROTOCOL.md, Analysis plan."""
    if lo > 0.01:
        return "supported"
    if lo >= -0.01 and hi <= 0.01:
        return "tie"
    if hi < -0.01:
        return "reversed"
    return "inconclusive"


def recompute(rows):
    gaps = np.array([r["acc_spwlin_by_init"]["0"] - r["acc_lin"] for r in rows])
    k = len(gaps)
    rng = np.random.default_rng(12345)
    boot = np.array([gaps[rng.integers(0, k, k)].mean() for _ in range(10000)])
    rng2 = np.random.default_rng(12345)
    boot_choice = np.array([rng2.choice(gaps, k, replace=True).mean() for _ in range(10000)])
    spreads = [max(r["acc_spwlin_by_init"].values()) - min(r["acc_spwlin_by_init"].values())
               for r in rows if len(r["acc_spwlin_by_init"]) > 1]
    shares = [r["mechanism"]["error_share_sandwiched"] for r in rows if r["mechanism"]["error_share_sandwiched"] is not None]
    masses = [r["mechanism"]["sandwiched_mass"] for r in rows if r["mechanism"]["error_share_sandwiched"] is not None]
    lo, hi = float(np.percentile(boot_choice, 2.5)), float(np.percentile(boot_choice, 97.5))
    return {
        "k_models": k, "mean_gap": float(gaps.mean()), "sd_gap": float(gaps.std(ddof=1)),
        "ci95_bootstrap": [lo, hi],
        "ci95_bootstrap_index_resampling": [float(np.percentile(boot, 2.5)), float(np.percentile(boot, 97.5))],
        "verdict": verdict_of(lo, hi),
        "models_gap_positive": int((gaps > 0).sum()), "models_gap_above_0.01": int((gaps > 0.01).sum()),
        "median_gap": float(np.median(gaps)), "max_gap": float(gaps.max()),
        "init_spread_spwlin_median": float(np.median(spreads)), "init_spread_spwlin_max": float(max(spreads)),
        "corollary4_agreement_min": min(r["corollary4_agreement"] for r in rows),
        "models_corollary4_one": sum(1 for r in rows if abs(r["corollary4_agreement"] - 1.0) < EPS),
        "mechanism_error_share_sandwiched_mean": float(np.mean(shares)),
        "mechanism_sandwiched_mass_mean": float(np.mean(masses)),
        "failed_models": sum(1 for r in rows for a in [r["acc_lin"], *r["acc_spwlin_by_init"].values()]
                             if not (a == a) or a < 0.5),
    }


def check(data):
    checks = []

    def add(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    rows, prog, run = data["results"]["rows"], data["progress"], data["run"]
    summ = data["results"]["summary"]
    seeds = [r["model_seed"] for r in rows]
    add("results rows identical to progress.jsonl rows, same order", rows == prog, f"{len(rows)} vs {len(prog)} rows")
    add("cohort is model seeds 2000 to 2040 in order, no duplicates", seeds == COHORT, f"{len(seeds)} seeds")
    add("no development seed in the cohort", not (set(seeds) & DEV))
    sweep_ok = all(set(r["acc_spwlin_by_init"]) == ({"0", "1", "2"} if i < SWEEP_MODELS else {"0"}) for i, r in enumerate(rows))
    add("init sweep on the first 10 models only (seeds 0, 1, 2)", sweep_ok)
    add("acc_spwlin equals init seed 0 accuracy on every model",
        all(r["acc_spwlin"] == r["acc_spwlin_by_init"]["0"] for r in rows))
    add("gap equals acc_spwlin minus acc_lin on every model",
        all(abs(r["gap"] - (r["acc_spwlin"] - r["acc_lin"])) < EPS for r in rows))
    accs = [a for r in rows for a in [r["acc_lin"], *r["acc_spwlin_by_init"].values()]]
    add("every accuracy is a multiple of 1/10000 in [0, 1]",
        all(0 <= a <= 1 and abs(a * N_TEST - round(a * N_TEST)) < 1e-6 for a in accs), f"{len(accs)} accuracies")
    add("control-arm error count equals (1 - acc_lin) x 10000 on every model",
        all(r["mechanism"]["n_errors"] == round((1 - r["acc_lin"]) * N_TEST) for r in rows))
    add("sandwiched mass is 0 exactly when no class is sandwiched",
        all((r["mechanism"]["sandwiched_mass"] == 0) == (not r["mechanism"]["sandwiched"]) for r in rows))
    add("error share in [0, 1] or null", all(r["mechanism"]["error_share_sandwiched"] is None
                                             or 0 <= r["mechanism"]["error_share_sandwiched"] <= 1 for r in rows))
    rec = recompute(rows)
    for key in ("k_models", "models_gap_positive", "corollary4_agreement_min"):
        add(f"summary {key} recomputed", summ.get(key) == rec[key], f"{summ.get(key)} vs {rec[key]}")
    for key in ("mean_gap", "sd_gap", "init_spread_spwlin_median", "init_spread_spwlin_max",
                "mechanism_error_share_sandwiched_mean", "mechanism_sandwiched_mass_mean"):
        add(f"summary {key} recomputed", summ.get(key) is not None and abs(summ[key] - rec[key]) < 1e-9,
            f"{summ.get(key)} vs {rec[key]}")
    ci = summ.get("ci95_bootstrap", [math.nan, math.nan])
    add("bootstrap interval recomputed exactly (rng.choice, seed 12345, 10,000 resamples)",
        all(abs(a - b) < 1e-12 for a, b in zip(ci, rec["ci95_bootstrap"])), f"{ci} vs {rec['ci95_bootstrap']}")
    alt = rec["ci95_bootstrap_index_resampling"]
    add("bootstrap interval within 0.002 under explicit index resampling (same seed, same draw stream)",
        all(abs(a - b) < 0.002 for a, b in zip(ci, alt)), f"{alt}")
    add("verdict follows the protocol outcome rules", str(summ.get("verdict", "")).startswith(rec["verdict"]),
        f"{summ.get('verdict')} vs {rec['verdict']}")
    add("no failed training (NaN or accuracy below 0.5)", rec["failed_models"] == 0, f"{rec['failed_models']} failures")
    prim = run.get("primary", {})
    add("extension-run.json primary matches the recomputation to 6 decimals",
        prim.get("k_models") == rec["k_models"] and abs(prim.get("mean_gap", math.nan) - rec["mean_gap"]) < 1e-6
        and all(abs(a - b) < 1e-6 for a, b in zip(prim.get("ci95_bootstrap", [math.nan] * 2), rec["ci95_bootstrap"]))
        and prim.get("target_met") == (rec["ci95_bootstrap"][0] > 0.01) and prim.get("verdict") == rec["verdict"])
    with open(os.path.join(PKG, "results/freeze.json")) as f:
        sealed = json.load(f)["files"]
    bad = [p for p, h in sealed.items() if sha256(p) != h]
    add("sealed files unchanged since the freeze", not bad, ", ".join(bad) or f"{len(sealed)} of {len(sealed)} match")
    add("receipt present", os.path.exists(os.path.join(PKG, "results/receipts/extension-eval-1.json.gz")))
    return checks, rec


def corruptions(data):
    def reorder(d):
        for key in ("progress",):
            d[key][0], d[key][1] = d[key][1], d[key][0]
        d["results"]["rows"][0], d["results"]["rows"][1] = d["results"]["rows"][1], d["results"]["rows"][0]

    def score_change(d):
        d["results"]["rows"][5]["acc_lin"] = round(d["results"]["rows"][5]["acc_lin"] - 0.01, 4)
        d["progress"][5] = copy.deepcopy(d["results"]["rows"][5])

    def membership(d):
        for rows in (d["results"]["rows"], d["progress"]):
            rows[-1] = dict(rows[-1], model_seed=1000)

    def drop_model(d):
        d["results"]["rows"].pop(3)
        d["progress"].pop(3)

    def label_flip(d):
        d["results"]["summary"]["verdict"] = "supported: interval above 0.01"

    def gap_sign_flip(d):
        for rows in (d["results"]["rows"], d["progress"]):
            rows[7]["gap"] = -rows[7]["gap"]

    out = []
    for name, fn in [("reorder two models", reorder), ("score change on one model", score_change),
                     ("membership change: seed 2040 replaced by development seed 1000", membership),
                     ("membership change: one model dropped", drop_model),
                     ("label flip: verdict set to supported", label_flip), ("label flip: one gap sign flipped", gap_sign_flip)]:
        d = copy.deepcopy(data)
        fn(d)
        try:
            checks, _ = check(d)
            rejected = not all(c["ok"] for c in checks)
            failed = [c["name"] for c in checks if not c["ok"]][:3]
        except Exception as e:  # a crash on corrupt input also counts as a rejection
            rejected, failed = True, [f"raised {type(e).__name__}"]
        out.append({"name": name, "rejected": rejected, "caught_by": failed})
    return out


def main():
    out = os.path.join(PKG, "results/extension-validation.json")
    data = load()
    checks, rec = check(data)
    record = {
        "validator": "validate/validate_extension.py",
        "inputs": {p: sha256(p) for p in INPUTS},
        "passed": all(c["ok"] for c in checks),
        "checks": checks,
        "corruption_tests": corruptions(data),
        "recomputed": {"primary_endpoint": rec["mean_gap"], **rec},
    }
    record["passed"] = record["passed"] and all(t["rejected"] for t in record["corruption_tests"])
    with open(out, "x") as f:
        json.dump(record, f, indent=1)
    print(json.dumps({"passed": record["passed"], "failed": [c["name"] for c in checks if not c["ok"]],
                      "corruptions_rejected": sum(t["rejected"] for t in record["corruption_tests"])}))
    sys.exit(0 if record["passed"] else 1)


if __name__ == "__main__":
    main()
