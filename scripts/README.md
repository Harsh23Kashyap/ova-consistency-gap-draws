# scripts

- run_baseline.py `<run_id> [seeds] [n_train]`: development baseline on seeds 1000 to 1002.
- run_extension.py `<run_id>`: the sealed 41-model comparison (seeds 2000 to 2040). It checks the seal first and refuses to overwrite an existing run folder. The eval-1 run took 2,740 s on a shared CPU.
