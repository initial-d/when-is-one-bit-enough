# Independent validation on SWE-bench task 1766

Date: 2026-12-16

This experiment continues the budget-aware long-horizon Agent control line and does not use HAF. It uses the previously unseen AgentLens task `psf/requests-1766`, whose issue is quoting the Digest Auth `qop` value.

## Design

- Base commit: `847735553aeda6e6633f2b32e14ba14ba86887a4`
- Target file: `requests/auth.py`
- Checkpoints: 15, extracted from the deterministic 12-step and 24-step prefixes of the AgentLens trajectories.
- Base calibration: the unmodified file fails both the visible probe and the independent hidden acceptance test. The gold patch passes both.
- Visible probe: constructs a Digest header for a single `qop=auth` challenge and checks the quote.
- Hidden acceptance: uses a query URI and a multi-valued `qop=auth,auth-int` challenge and checks the complete header fields. It is a separate evaluator from the probe.
- The model output used for fixed replan and gated replan is paired. Every checkpoint uses the same prompt, seed, and single-item generation for both policies.

## Policies

- Stop: submit the current state.
- Fixed replan: spend one replan call on every checkpoint.
- Gated escalation: run the cheap probe on every checkpoint. Submit when it passes. When it fails, run one replan and probe again. Run a second repair only after the second probe still fails.

## Paired results

| Model | Stop | Fixed replan | Gated escalation | Fixed breaks | Gated breaks | Gated rescues over stop |
|---|---:|---:|---:|---:|---:|---:|
| Gemma 4 31B IT | 11/15 | 10/15 | **14/15** | 4 | 0 | 3 |
| Qwen3.8-27B | 11/15 | 6/15 | **14/15** | 8 | 0 | 3 |

A break means a policy turns a state that passed under stop into a failing state. The gated policy did not break any of the 11 initially passing states in this replay. This is an observation, not a safety guarantee.

## Cost accounting

Model-call cost is input tokens plus four times output tokens, divided by 1000. Each diagnostic is assigned 0.1 cost units, matching the prior replay convention.

| Model | Policy | Model calls | Diagnostics | Input tokens | Output tokens | Cost units |
|---|---|---:|---:|---:|---:|---:|
| Gemma | Fixed replan | 15 | 0 | 21,699 | 1,247 | 26.687 |
| Gemma | Gated escalation | 5 | 19 | 7,249 | 273 | **10.241** |
| Qwen | Fixed replan | 15 | 0 | 20,299 | 1,004 | 24.315 |
| Qwen | Gated escalation | 4 | 19 | 5,471 | 268 | **8.443** |

The hidden acceptance runs are evaluation only and are not charged to a policy. The diagnostic cost remains a convention and should be replaced by measured test execution cost in a larger study.

## Interpretation

This task provides a genuinely unseen-task check with an independent acceptance interface. It supports the central mechanism more strongly than the earlier correlated replay. The value is not that every replan is harmful. The result shows that spending a replan on every state can overwrite already-correct work, while a cheap verifier can concentrate the budget on states that need intervention.

The evidence remains preliminary. It is one new task with 15 correlated checkpoints. The hidden test is still hand-authored for this task, the model is sampled once per checkpoint, and the intervention is limited to one local edit per call. The result justifies expanding the evaluation to more unseen tasks and measured wall-clock or GPU cost. It does not justify claiming a general algorithm yet.
