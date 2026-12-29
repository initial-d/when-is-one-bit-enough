"""Reproducible analysis for the frozen verifier-gated cascade v3 package.

The 82-state package is the primary evidence set. Checkpoints are clustered by
11 task instances, so all inferential summaries are task-cluster summaries.
"""
from __future__ import annotations
import json, math, random, csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EVID = ROOT / "evidence"
OUT = ROOT / "analysis"
FIG = ROOT / "figures"
OUT.mkdir(exist_ok=True)
FIG.mkdir(exist_ok=True)
summary = json.loads((EVID / "independent_82_summary.json").read_text())

# Fixed-action control was scored on the same 82 checkpoints in the frozen audit.
fixed_actions = {
    "g": {"continue": 36, "inspect": 43, "replan": 47, "restart": 34, "gated": 48},
    "q": {"continue": 38, "inspect": 32, "replan": 42, "restart": 23, "gated": 49},
}
labels = {"g": "Gemma 4 31B IT", "q": "Qwen3.8-27B"}

def task_vectors(model, a, b):
    return [x[a] / x["n"] - x[b] / x["n"] for x in summary["models"][model]["tasks"]]

def bootstrap(vals, B=200000, seed=17):
    rng = random.Random(seed)
    n = len(vals)
    draws = []
    for _ in range(B):
        draws.append(sum(vals[rng.randrange(n)] for _ in range(n)) / n)
    draws.sort()
    return {"mean": sum(vals)/n, "lo95": draws[int(.025*B)], "hi95": draws[int(.975*B)-1]}

def exact_sign_p(vals):
    nz = [v for v in vals if abs(v) > 1e-12]
    pos = sum(v > 0 for v in nz)
    # one-sided sign permutation probability under a symmetric null
    return len(nz), pos, (0.5 ** len(nz)) if pos == len(nz) else sum(math.comb(len(nz), k) for k in range(pos, len(nz)+1)) / 2**len(nz)

out = {"primary_states": summary["n_states"], "task_count": 11, "models": {}}
for m in ("g", "q"):
    rec = summary["models"][m]
    diff_stop = task_vectors(m, "gated", "stop")
    diff_fixed = task_vectors(m, "gated", "fixed_replan")
    n1, p1, sp1 = exact_sign_p(diff_stop)
    n2, p2, sp2 = exact_sign_p(diff_fixed)
    out["models"][m] = {
        "label": labels[m],
        "success": {k: rec[k] for k in ("stop", "fixed_replan", "gated")},
        "calls": {"fixed_replan": rec["fixed_calls"], "gated": rec["gated_calls"]},
        "call_reduction": 1 - rec["gated_calls"] / rec["fixed_calls"],
        "cost": rec["estimated_measured_cost"],
        "fixed_action_rates": {k: v / 82 for k, v in fixed_actions[m].items()},
        "task_bootstrap": {
            "gated_minus_stop": bootstrap(diff_stop, seed=17),
            "gated_minus_fixed": bootstrap(diff_fixed, seed=19),
        },
        "exact_task_sign": {
            "gated_minus_stop": {"nonzero_tasks": n1, "positive_tasks": p1, "one_sided_p": sp1},
            "gated_minus_fixed": {"nonzero_tasks": n2, "positive_tasks": p2, "one_sided_p": sp2},
        },
        "task_deltas": [
            {"task": x["task"], "n": x["n"],
             "stop": x["stop"] / x["n"], "fixed": x["fixed_replan"] / x["n"],
             "gated": x["gated"] / x["n"],
             "gated_minus_stop": x["gated"] / x["n"] - x["stop"] / x["n"],
             "gated_minus_fixed": x["gated"] / x["n"] - x["fixed_replan"] / x["n"]}
            for x in rec["tasks"]
        ],
    }
(EVID / "analysis_v3.json").write_text(json.dumps(out, indent=2))
with (EVID / "task_deltas_v3.csv").open("w", newline="") as f:
    w = csv.writer(f); w.writerow(["model", "task", "n", "stop_rate", "fixed_rate", "gated_rate", "gated_minus_stop", "gated_minus_fixed"])
    for m in ("g", "q"):
        for x in out["models"][m]["task_deltas"]:
            w.writerow([m, x["task"], x["n"], x["stop"], x["fixed"], x["gated"], x["gated_minus_stop"], x["gated_minus_fixed"]])

# Plotting is optional but available in the project environment.
try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np

    # Cost-success frontier. Cost is normalized study-specific control time.
    fig, ax = plt.subplots(figsize=(7.5, 5.4), constrained_layout=True)
    colors = {"fixed_replan": "#f59e0b", "gated": "#0f766e"}
    markers = {"g": "o", "q": "s"}
    for m in ("g", "q"):
        rec = out["models"][m]
        c = rec["cost"]
        for p, name in (("fixed_replan", "Fixed replan"), ("gated", "Verifier-gated cascade")):
            x = c["fixed_total_s"] if p == "fixed_replan" else c["gated_total_s"]
            y = rec["success"][p] / 82
            ax.scatter(x, y, s=120, marker=markers[m], color=colors[p], edgecolor="white", linewidth=1.2,
                       label=f"{labels[m]} · {name}")
        ax.plot([c["fixed_total_s"], c["gated_total_s"]], [rec["success"]["fixed_replan"]/82, rec["success"]["gated"]/82],
                color="#475569", alpha=.45, linewidth=1)
    ax.set_xlabel("Study-specific measured control time (s)")
    ax.set_ylabel("Hidden-test success rate")
    ax.set_title("Cost–success frontier on the frozen 82-state replay", fontweight="bold")
    ax.grid(alpha=.22); ax.legend(frameon=False, fontsize=8, loc="lower right")
    fig.savefig(FIG / "cost_success_frontier_v3.png", dpi=240); plt.close(fig)

    # Task-level heatmap of gated minus fixed rates.
    tasks = [x["task"] for x in summary["models"]["g"]["tasks"]]
    mat = np.array([[x["gated"] / x["n"] - x["fixed_replan"] / x["n"] for x in summary["models"][m]["tasks"]] for m in ("g", "q")])
    fig, ax = plt.subplots(figsize=(12, 2.5), constrained_layout=True)
    vmax = max(.26, float(np.max(np.abs(mat))))
    im = ax.imshow(mat, cmap="RdYlGn", vmin=-vmax, vmax=vmax, aspect="auto")
    ax.set_yticks([0, 1], ["Gemma", "Qwen"]); ax.set_xticks(range(len(tasks)), tasks)
    ax.set_xlabel("Task instance"); ax.set_title("Task-level success-rate delta: gated minus fixed replan", fontweight="bold")
    for i in range(2):
        for j in range(len(tasks)):
            ax.text(j, i, f"{mat[i,j]:+.2f}", ha="center", va="center", fontsize=8)
    fig.colorbar(im, ax=ax, shrink=.8, label="Rate difference")
    fig.savefig(FIG / "task_delta_heatmap_v3.png", dpi=240); plt.close(fig)

    # Aggregate outcome matrix.
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.6), constrained_layout=True)
    for ax, m in zip(axes, ("g", "q")):
        vals = [fixed_actions[m][k] / 82 for k in ("continue", "inspect", "replan", "restart", "gated")]
        bars = ax.bar(["Continue", "Inspect", "Replan", "Restart", "VGBC"], vals,
                      color=["#94a3b8", "#64748b", "#f59e0b", "#fb7185", "#0f766e"])
        ax.set_ylim(0, .75); ax.set_ylabel("Hidden success rate"); ax.set_title(labels[m]); ax.grid(axis="y", alpha=.22)
        for b, v in zip(bars, vals): ax.text(b.get_x()+b.get_width()/2, v+.015, f"{v:.2f}", ha="center", fontsize=8)
    fig.suptitle("Conditional escalation versus fixed-action controls", fontweight="bold")
    fig.savefig(FIG / "fixed_action_controls_v3.png", dpi=240); plt.close(fig)

    # Cascade diagram.
    fig, ax = plt.subplots(figsize=(10, 3.2), constrained_layout=True)
    ax.axis("off")
    boxes = [(0.02, .36, .18, .28, "Probe incumbent", "cheap visible test"),
             (.30, .60, .18, .22, "PASS", "submit"),
             (.30, .16, .18, .22, "FAIL", "buy one edit"),
             (.58, .16, .18, .22, "Replan + probe", "second checkpoint"),
             (.86, .60, .12, .22, "PASS", "submit"),
             (.86, .16, .12, .22, "FAIL", "repair once")]
    for x,y,w,h,title,sub in boxes:
        fc = "#dcfce7" if title == "PASS" else ("#fee2e2" if title == "FAIL" else "#e2e8f0")
        ax.add_patch(plt.Rectangle((x,y),w,h,facecolor=fc,edgecolor="#334155",linewidth=1.2))
        ax.text(x+w/2, y+h*.60, title, ha="center", va="center", fontsize=10, fontweight="bold")
        ax.text(x+w/2, y+h*.28, sub, ha="center", va="center", fontsize=8)
    arr = [(0.20,.50,.30,.71),(0.20,.50,.30,.27),(0.48,.27,.58,.27),(0.76,.27,.86,.71),(0.76,.27,.86,.27)]
    for x1,y1,x2,y2 in arr:
        ax.annotate("", xy=(x2,y2), xytext=(x1,y1), arrowprops=dict(arrowstyle="->", color="#475569", lw=1.4))
    ax.set_xlim(0,1); ax.set_ylim(0,1); ax.set_title("Verifier-Gated Budget Cascade (VGBC)", fontweight="bold")
    fig.savefig(FIG / "cascade_diagram_v3.png", dpi=240); plt.close(fig)
except Exception as e:
    (OUT / "plotting_error.txt").write_text(repr(e))

print(json.dumps(out, indent=2))
