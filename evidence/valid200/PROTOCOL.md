# Controlled 200-state replay protocol

The replay uses 200 paired states from 13 calibrated task-specific workers. Gemma 4 31B IT and Qwen3.8-27B receive the same state manifest and policy prompt structure, with separate model outputs stored in `g200.out` and `q200.out`. `valid200_control.py` applies edits, scores visible probes and hidden outcomes, and computes Stop, Fixed, and VGBC outcomes.

The remote worker is stored as `worker_relaxed.py`. It is identical to the canonical task worker except that the populated jail layer is not entered because the remote host did not provide the canonical jail directory. This is why the replay is reported as a controlled stress-test audit and is not pooled with the canonical evaluator claims.
