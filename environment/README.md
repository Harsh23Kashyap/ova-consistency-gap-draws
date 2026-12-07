# Environment

Python 3.12 managed by uv; packages pinned in pyproject.toml and locked in uv.lock (numpy 2.2.6, torch 2.8.0 CPU, pytest 8.4.2).

Fresh machine:

    cd environment
    uv sync
    .venv/bin/python -m pytest ../tests -q

Runners import the write-once and seal helpers from the toolkit directory two levels above the package (prt_local.py). No network, GPU or credentials are needed at run time.
