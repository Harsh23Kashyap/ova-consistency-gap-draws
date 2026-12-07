import os
import sys

import numpy as np
import pytest
import torch

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, PKG)
sys.path.insert(0, os.path.join(PKG, "scripts"))
from src import core  # noqa: E402
import run_extension  # noqa: E402


def test_sample_inside_disk_and_realizable():
    model = core.true_model(7)
    x, y = core.sample(model, 2000, 8)
    assert np.all(np.linalg.norm(x - core.CENTER, axis=1) <= core.RADIUS + 1e-6)
    w, b = model
    assert np.array_equal(y, np.argmax(np.einsum("md,kd->mk", x.astype(np.float64), w) + b, axis=1))
    assert np.allclose(np.linalg.norm(w, axis=1), 1.0)


def test_spwlin_sign_matches_argmax():
    g = torch.randn(500, 4)
    f = core.spwlin(g)
    top = g.argmax(dim=1)
    assert torch.all(f[torch.arange(500), top] >= 0)
    assert torch.equal(f.argmax(dim=1), top)


def test_eval_seeds_disjoint_from_development():
    assert not set(run_extension.EVAL_MODEL_SEEDS) & {1000, 1001, 1002}


def test_summary_verdicts():
    def rows(gaps):
        return [{"gap": g, "acc_spwlin_by_init": {"0": 0.9, "1": 0.9}, "mechanism": {"error_share_sandwiched": None}} for g in gaps]
    assert run_extension.summarize(rows([0.05, 0.06, 0.04, 0.05]))["verdict"].startswith("supported")
    assert run_extension.summarize(rows([0.0, 0.001, -0.001, 0.0]))["verdict"].startswith("tie")


def test_runner_refuses_without_valid_seal(tmp_path, monkeypatch):
    monkeypatch.setattr(run_extension, "check_seal", lambda pkg: ["changed: PROTOCOL.md"])
    monkeypatch.setattr(sys, "argv", ["run_extension.py", "x"])
    with pytest.raises(SystemExit):
        run_extension.main()


def test_runner_refuses_to_overwrite(tmp_path, monkeypatch):
    monkeypatch.setattr(run_extension, "check_seal", lambda pkg: [])
    monkeypatch.setattr(run_extension, "PKG", str(tmp_path))
    (tmp_path / "results" / "extension" / "taken").mkdir(parents=True)
    monkeypatch.setattr(sys, "argv", ["run_extension.py", "taken"])
    with pytest.raises(FileExistsError):
        run_extension.main()


def test_run_model_smoke(monkeypatch):
    monkeypatch.setattr(run_extension, "N_TRAIN", 200)
    monkeypatch.setattr(run_extension, "N_TEST", 200)
    monkeypatch.setattr(core, "EPOCHS", 1)
    row = run_extension.run_model(2000, sweep_inits=True)
    assert set(row["acc_spwlin_by_init"]) == {"0", "1", "2"}
    assert row["corollary4_agreement"] == 1.0
    assert row["gap"] == row["acc_spwlin"] - row["acc_lin"]
