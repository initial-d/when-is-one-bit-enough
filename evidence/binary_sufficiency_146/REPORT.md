# Binary-verifier sufficiency audit on the 146-state archive

Offline analysis only. No model calls and no paper edits.

Rows: 292, with 146 states per model. Each model combines independent_82 and two 32-state Django archives.

## Main decision-value separation

### g

| verifier | n | mean Δsuccess | min | max | positive | zero | negative |
|---|---:|---:|---:|---:|---:|---:|---:|
| pass | 67 | -0.0149 | -1 | 0 | 0 | 66 | 1 |
| fail | 79 | 0.3544 | 0 | 1 | 28 | 51 | 0 |

Mean separation interval for a unit-cost replan: [0.0000, 0.3544], nonempty=True.
Statewise interval over all observed states: [0, 0], nonempty=True.

The recorded sequential VGBC route has mean final gain 0.3544 on verifier-fail rows and 0.0000 on verifier-pass rows.
The recorded route uses 98 extra model calls in aggregate.

### q

| verifier | n | mean Δsuccess | min | max | positive | zero | negative |
|---|---:|---:|---:|---:|---:|---:|---:|
| pass | 67 | -0.0299 | -1 | 0 | 0 | 65 | 2 |
| fail | 79 | 0.3291 | 0 | 1 | 26 | 53 | 0 |

Mean separation interval for a unit-cost replan: [0.0000, 0.3291], nonempty=True.
Statewise interval over all observed states: [0, 0], nonempty=True.

The recorded sequential VGBC route has mean final gain 0.3924 on verifier-fail rows and 0.0000 on verifier-pass rows.
The recorded route uses 98 extra model calls in aggregate.

## Interpretation

The 146-state archive supports a directional, conditional result rather than universal sufficiency. The binary rule is useful when the verifier-fail group has positive intervention value and the verifier-pass group has non-positive value after the chosen cost price. The statewise interval is the stricter diagnostic. Django rows do not contain an observed repair outcome, so they are used for the first replan decision only.

## Files

- `ledger_146.csv` contains the unified per-state ledger.
- `verifier_degradation.csv` contains controlled false-pass, false-fail, random, and targeted flips.
- `leave_one_task.csv` contains leave-one-task diagnostics.