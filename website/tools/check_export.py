"""Check an exported model pair against the bundled data.json. Exit 0 only if every field matches."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_PATHS = [os.path.join(HERE, "..", "dist", "data.json"), os.path.join(HERE, "..", "public", "data.json")]


def check(export, data):
    problems = []
    for key in ("schema", "package_version", "data_sha256"):
        if export.get(key) != data.get(key):
            problems.append(f"{key} differs from the bundled data")
    known = {c["id"] for c in data["claims"]}
    if not export.get("claim_ids") or not set(export["claim_ids"]) <= known:
        problems.append("claim_ids missing or not in the bundled claims")
    models = {m["model_seed"]: m for m in data["models"]}
    for role in ("selected", "compared"):
        rec = export.get(role) or {}
        src = models.get(rec.get("model_seed"))
        if src is None:
            problems.append(f"{role}: model seed not in the bundled data")
        elif rec != src:
            problems.append(f"{role}: fields differ from seed {rec.get('model_seed')} in the bundled data")
        elif abs(src["acc_spwlin"] - src["acc_lin"] - src["gap"]) > 1e-9:
            problems.append(f"{role}: gap is not the accuracy difference")
    if not problems:
        expect = export["selected"]["gap"] - export["compared"]["gap"]
        if abs(export.get("gap_difference", float("nan")) - expect) > 1e-12:
            problems.append("gap_difference does not match the two gaps")
    return problems


def main():
    export = json.load(open(sys.argv[1]))
    path = next(p for p in DATA_PATHS if os.path.exists(p))
    problems = check(export, json.load(open(path)))
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
