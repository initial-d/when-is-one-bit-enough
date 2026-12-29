#!/usr/bin/env python3
"""Reproduce the correctness-only offline reference from the frozen ledger."""
import csv, json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ledger = ROOT / "evidence/binary_sufficiency_146/ledger_146.csv"
out = ROOT / "evidence/perfect_correctness_baseline.json"
rows = list(csv.DictReader(ledger.open()))
results = []
for model, label in [("g", "Gemma 4 31B IT"), ("q", "Qwen3.8-27B")]:
    subset = [r for r in rows if r["model"] == model and r["archive"] == "independent_82"]
    n = len(subset)
    k = 41
    n0 = sum(int(r["y_stop"]) for r in subset)
    incorrect = n - n0
    net_delta = sum(int(r["y_fixed"]) - int(r["y_stop"]) for r in subset if int(r["y_stop"]) == 0)
    expected = n0 + k * net_delta / incorrect
    results.append({"model": label, "N": n, "K": k, "N0": n0,
                    "incorrect_states": incorrect, "sum_delta_in_incorrect": net_delta,
                    "expected_success": expected,
                    "vgbc_one_stage_success": 48 if model == "g" else 44})
out.write_text(json.dumps({"results": results}, indent=2) + "\n")
print(json.dumps({"results": results}, indent=2))
