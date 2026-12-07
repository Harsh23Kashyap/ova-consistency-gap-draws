"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


RESULTS = "results/extension/eval-1/results.json"
VALIDATION = "results/extension-validation.json"
MODEL_FIELDS = ("model_seed", "acc_lin", "acc_spwlin", "gap", "acc_spwlin_by_init", "corollary4_agreement")
MECH_FIELDS = ("sandwiched", "sandwiched_mass", "error_share_sandwiched", "n_errors")
SUMMARY_FIELDS = ("k_models", "mean_gap", "ci95_bootstrap", "verdict", "models_gap_positive")
RECOMPUTED_FIELDS = ("models_gap_above_0.01", "median_gap", "max_gap")


def project_models(results):
    return [{**{k: r[k] for k in MODEL_FIELDS}, **{k: r["mechanism"][k] for k in MECH_FIELDS}} for r in results["rows"]]


def project_summary(results, validation):
    out = {k: results["summary"][k] for k in SUMMARY_FIELDS}
    out.update({k: validation["recomputed"][k] for k in RECOMPUTED_FIELDS})
    return out


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {"schema": 1, "package_version": "1.0.0", "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims]}
    data["models"] = project_models(json.load(open(os.path.join(PKG, RESULTS))))
    data["summary"] = project_summary(json.load(open(os.path.join(PKG, RESULTS))), json.load(open(os.path.join(PKG, VALIDATION))))
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
