# Binary-verifier sufficiency validation decision

Date: 2026-12-16

This document records the offline validation completed before any result revision. No new model calls were made and the frozen experiment archive was not modified.

## Data used

- **146-state first-stage ledger per model**
  - 82 independent states
  - 64 Django states from two 32-state archives
  - state-level `V`, stop outcome, fixed-replan outcome, recorded VGBC outcome, and extra model-call count
- **96-state second-stage archive per model**
  - post-replan verifier signal
  - stop, retry, repair, and cost records
- The 96-state and independent 82-state archives have zero state-key overlap, although their task IDs overlap. They are therefore reported as separate archives rather than pooled as independent task samples.

Files:

- `evidence/binary_sufficiency_146/ledger_146.csv`
- `evidence/binary_sufficiency_146/summary.json`
- `evidence/binary_sufficiency_146/verifier_degradation.csv`
- `evidence/binary_sufficiency_146/leave_one_task.csv`
- `evidence/binary_sufficiency_96/ledger_96.csv`
- `evidence/binary_sufficiency_96/summary.json`
- `evidence/verifier_value_curve.csv`

## 1. First-stage result on 146 states

The first-stage incremental outcome is `fixed_replan - stop`.

| model | verifier pass mean gain | verifier fail mean gain | pass negative states | fail positive states |
|---|---:|---:|---:|---:|
| Gemma | -0.0149 | 0.3544 | 1/67 | 28/79 |
| Qwen | -0.0299 | 0.3291 | 2/67 | 26/79 |

The direction is consistent across models. Task-bootstrap intervals for the fail-group mean gain are `[0.254, 0.718]` for Gemma and `[0.134, 0.521]` for Qwen. The pass-group intervals have upper endpoint zero.

At the final recorded sequential VGBC route, the separation is at least as clear:

- Gemma final gain is zero on all 67 verifier-pass states and positive on 28 of 79 verifier-fail states.
- Qwen final gain is zero on all 67 verifier-pass states and positive on 31 of 79 verifier-fail states.

The final route reaches 84/146 for Gemma and 87/146 for Qwen, using 98 extra model calls for each model. Fixed replan reaches 83/146 and 80/146. Stop reaches 56/146 for both.

### What this validates

The 146-state archive supports a **conditional decision-separation claim**. A verifier-fail signal identifies a group with positive average intervention value, while a verifier-pass signal identifies a group with approximately zero or negative average value.

### What it does not validate

It does not establish statewise optimality at a positive model-call price. Many fail states have zero incremental gain. Under a strict statewise net-utility condition, the observed interval collapses to `lambda = 0` because some fail states have zero gain and some pass states have zero gain. The positive interval `[0, 0.354]` for Gemma and `[0, 0.329]` for Qwen is an **aggregate mean separation interval**, not a universal per-state cost guarantee. The measured wall-clock test records cover 78 of the 82 independent keys per model and do not cover the Django archive, so the utility analysis uses model-call units as the primary cost proxy.

## 2. Second-stage result on the 96-state archive

Here the intervention is `repair` after the post-replan verifier.

| model | verifier pass mean repair gain | verifier fail mean repair gain | pass positive/negative | fail positive/negative |
|---|---:|---:|---:|---:|
| Gemma | -0.0263 | 0.2000 | 0/2 | 4/0 |
| Qwen | 0.0133 | 0.1905 | 1/0 | 4/0 |

The second-stage archive gives the same qualitative pattern, with a small Qwen exception in the verifier-pass group. VGBC reaches 59/96 for Gemma and 58/96 for Qwen. The full post-hoc action oracle reaches 59/96 for Gemma and 63/96 for Qwen under the previously defined action set. Thus Gemma is tied with the oracle in this archive, while Qwen retains a four-state oracle gap.

This result supports `near-optimality under conditions` as a research question. It does not support a universal sufficiency theorem.

## 3. Cost and regret analysis

For each archive, the verifier-only route was compared with hindsight action choices under a common utility form

\[
U = Y - \lambda C.
\]

The sequential 146-state route has exact zero utility regret at `lambda = 0` relative to the observed action set because its final outcome dominates stop and matches or improves fixed replan on the recorded states. At positive `lambda`, regret grows because the route still spends calls on fail states with zero success gain. This is the empirical reason a cost-aware extension remains relevant, but the current data do not justify claiming the fixed VGBC rule is cost-optimal for all positive prices.

The second-stage 96-state value curve shows:

- Gemma's verifier-only policy is tied with the best verifier-only rule at low positive cost prices.
- Qwen's verifier-only policy is below the full-information oracle at every tested price. At zero and very small prices, always-repair is the best verifier-only rule, while the pass/fail rule becomes the best verifier-only rule once the call price is large enough to penalize unnecessary repairs.
- Richer post-hoc information has value on Qwen, but the leave-one-task results do not establish that this value transfers as a stable deployable rule.

## 4. Verifier degradation

The 146-state controlled degradation experiment distinguishes error location from error rate.

- False-pass errors are damaging because they suppress intervention on verifier-fail states. Targeting high-gain fail states causes a much sharper success drop than random flips at the same nominal rate.
- False-fail errors mainly increase calls. They produce little success improvement and can lower utility when the intervention is ineffective.
- Random flipping produces the expected gradual success decline and call inflation.

Therefore verifier accuracy alone is insufficient to characterize decision value. The location of the errors relative to intervention gains matters.

## 5. Decision

**Continue the research line, but freeze the claim at conditional decision sufficiency.** The evidence is strong enough to justify a theory-and-analysis paper centered on:

> A binary verifier can be decision-sufficient for a restricted intervention problem when its pass/fail partition separates average net intervention value, even when it is not predictively sufficient.

The evidence is not strong enough to justify:

- universal binary-verifier sufficiency
- statewise optimality at positive cost
- a claim that richer features never help
- treating the 146 states as fully independent task samples
- presenting the post-hoc oracle as a deployable controller

## 6. Required next validation before changing the paper

1. Add an explicit cost-aware policy comparison with a fixed, pre-declared call-price grid.
2. Report the 146-state first-stage result and 96-state second-stage result as separate analyses.
3. Include task-bootstrap intervals and a leave-one-task table.
4. Keep the verifier-degradation experiment as a boundary analysis, especially the targeted false-pass condition.
5. Only after these tables are frozen should downstream reporting be revised.

Current decision: **validation passes for continued investigation and theory development. It does not yet pass as evidence for an unconditional sufficiency claim.**
