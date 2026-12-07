"""Development-slice baseline: six algorithms at the Figure 1 sample size on development true-model seeds.

Run before the seal. Writes results/baseline/<run-id>/ and refuses to overwrite.
Usage: python scripts/run_baseline.py <run-id> [model_seeds comma list] [n_train]
"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from prt_local import open_new  # noqa: E402
from src import core  # noqa: E402

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def main():
    run_id = sys.argv[1]
    seeds = [int(s) for s in (sys.argv[2] if len(sys.argv) > 2 else "1000,1001,1002").split(",")]
    n_train = int(sys.argv[3]) if len(sys.argv) > 3 else 10000
    out_dir = os.path.join(PKG, "results", "baseline", run_id)
    os.makedirs(out_dir, exist_ok=False)
    rows = []
    with open_new(os.path.join(out_dir, "progress.jsonl")) as prog:
        for ms in seeds:
            model = core.true_model(ms)
            xtr, ytr = core.sample(model, n_train, ms * 10 + 1)
            xte, yte = core.sample(model, 10000, ms * 10 + 2)
            mass, sand = core.sandwiched_mass(model, xte)
            for alg in core.ALGORITHMS:
                t0 = time.time()
                lin = core.train(alg, xtr, ytr, init_seed=0)
                acc, _ = core.accuracy(alg, lin, xte, yte)
                row = {"model_seed": ms, "alg": alg, "n_train": n_train, "test_acc": acc,
                       "sandwiched_mass": mass, "sandwiched": [int(c) for c in sand], "seconds": round(time.time() - t0, 2)}
                rows.append(row)
                prog.write(json.dumps(row) + "\n")
                prog.flush()
                print(json.dumps(row))
    with open_new(os.path.join(out_dir, "results.json")) as f:
        json.dump(rows, f, indent=1)


if __name__ == "__main__":
    main()
