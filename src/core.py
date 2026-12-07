"""Reimplementation of the Section 5.1 synthetic experiment of Zhang and Agarwal (NeurIPS 2020).

Written from the paper text; no upstream code exists. Unstated details (batch size, init, seeds) are fixed here
and recorded in PROTOCOL.md.
"""
import numpy as np
import torch

D, N_CLASSES = 2, 4
BIASES = np.array([0.2, 0.1, -0.1, -0.2])
CENTER, RADIUS = np.array([0.3, -0.1]), 0.5
BATCH = 10
EPOCHS = 50
LR = 0.01

ALGORITHMS = ("mc_logistic", "crammer_singer", "ova_logistic_lin", "ova_hinge_lin", "ova_logistic_spwlin", "ova_hinge_spwlin")


def true_model(seed):
    rng = np.random.default_rng(seed)
    w = rng.standard_normal((N_CLASSES, D))
    w /= np.linalg.norm(w, axis=1, keepdims=True)
    return w, BIASES.copy()


def sample(model, m, seed):
    """Uniform on the disk, labelled by argmax of the true linear scores (realizable, no noise)."""
    rng = np.random.default_rng(seed)
    r = RADIUS * np.sqrt(rng.uniform(size=m))
    t = rng.uniform(0, 2 * np.pi, size=m)
    x = CENTER + np.stack([r * np.cos(t), r * np.sin(t)], axis=1)
    w, b = model
    y = np.argmax(np.einsum("md,kd->mk", x, w) + b, axis=1)
    return x.astype(np.float32), y.astype(np.int64)


def spwlin(g):
    """f_y = min over y' != y of g_y - g_y' (Section 4)."""
    diff = g.unsqueeze(2) - g.unsqueeze(1)
    eye = torch.eye(g.shape[1], dtype=torch.bool)
    return diff.masked_fill(eye, float("inf")).min(dim=2).values


def scores(alg, lin, x):
    g = lin(x)
    return spwlin(g) if alg.endswith("spwlin") else g


def loss_fn(alg, f, y):
    onehot = torch.nn.functional.one_hot(y, f.shape[1]).bool()
    if alg == "mc_logistic":
        return torch.nn.functional.cross_entropy(f, y)
    if alg == "crammer_singer":
        fy = f.gather(1, y[:, None]).squeeze(1)
        other = f.masked_fill(onehot, -float("inf")).max(dim=1).values
        return torch.clamp(1 - fy + other, min=0).mean()
    sign = torch.where(onehot, 1.0, -1.0)
    if alg.startswith("ova_logistic"):
        return torch.nn.functional.softplus(-sign * f).sum(dim=1).mean()
    if alg.startswith("ova_hinge"):
        return torch.clamp(1 - sign * f, min=0).sum(dim=1).mean()
    raise ValueError(alg)


def train(alg, x, y, init_seed):
    """AdamW, weight decay 0, 50 epochs, lr 0.01 halved every 5 epochs (footnote 8). Batch size 10 is our choice (development probe, results/exposure-ledger.md)."""
    torch.manual_seed(init_seed)
    lin = torch.nn.Linear(D, N_CLASSES)
    opt = torch.optim.AdamW(lin.parameters(), lr=LR, weight_decay=0.0)
    sched = torch.optim.lr_scheduler.StepLR(opt, step_size=5, gamma=0.5)
    xt, yt = torch.from_numpy(x), torch.from_numpy(y)
    gen = torch.Generator().manual_seed(init_seed)
    for _ in range(EPOCHS):
        perm = torch.randperm(len(xt), generator=gen)
        for i in range(0, len(xt), BATCH):
            idx = perm[i:i + BATCH]
            opt.zero_grad()
            loss_fn(alg, scores(alg, lin, xt[idx]), yt[idx]).backward()
            opt.step()
        sched.step()
    return lin


def accuracy(alg, lin, x, y):
    with torch.no_grad():
        pred = scores(alg, lin, torch.from_numpy(x)).argmax(dim=1).numpy()
    return float((pred == y).mean()), pred


def sandwiched_mass(model, x_ref):
    """Share of disk mass in classes that border two or more other classes inside the disk.

    A class with one neighbour in the disk is separable from the rest by a single line; a class with two or more
    neighbours is not, which is where one-vs-all over linear scores is expected to fail.
    """
    w, b = model
    s = np.einsum("md,kd->mk", x_ref.astype(np.float64), w) + b
    order = np.argsort(-s, axis=1)
    top, second = order[:, 0], order[:, 1]
    eps = 0.01
    near = (s[np.arange(len(s)), top] - s[np.arange(len(s)), second]) < eps
    neighbours = {c: set(second[near & (top == c)]) | set(top[near & (second == c)]) for c in range(N_CLASSES)}
    sandwiched = [c for c in range(N_CLASSES) if len(neighbours[c]) >= 2]
    return float(np.isin(top, sandwiched).mean()), sandwiched
