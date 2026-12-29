# V30 Operator Transfer Evidence Audit
## Frozen scope

Two models, 200 frozen states per model, three intervention operators, and five independent samples per state/operator. The ledger contains 6,000 unique generation records and 6,000 scored records. Repeated samples are aggregated within state for task-level inference.
## Primary result
- **Gemma / standard_replan**: Pass mean Δ=-0.093, Fail mean Δ=0.324, gated gain=0.146, fixed gain=0.095, one-bit regret=0.006.
- **Gemma / conservative_repair**: Pass mean Δ=-0.087, Fail mean Δ=0.360, gated gain=0.162, fixed gain=0.114, one-bit regret=0.009.
- **Gemma / independent_retry**: Pass mean Δ=-0.151, Fail mean Δ=0.300, gated gain=0.135, fixed gain=0.052, one-bit regret=0.011.
- **Qwen / standard_replan**: Pass mean Δ=-0.096, Fail mean Δ=0.447, gated gain=0.201, fixed gain=0.148, one-bit regret=0.010.
- **Qwen / conservative_repair**: Pass mean Δ=-0.084, Fail mean Δ=0.498, gated gain=0.224, fixed gain=0.178, one-bit regret=0.009.
- **Qwen / independent_retry**: Pass mean Δ=-0.102, Fail mean Δ=0.433, gated gain=0.195, fixed gain=0.139, one-bit regret=0.022.

Across all six model/operator combinations, Pass states have negative mean continuation value and Fail states have positive mean continuation value. The sign pattern is therefore preserved when the downstream intervention operator changes.
## Operator comparison
- **Gemma / conservative_repair-vs-standard_replan**: paired gated-gain difference=0.016, task-independent state bootstrap 95% CI [-0.009, 0.041].
- **Gemma / independent_retry-vs-standard_replan**: paired gated-gain difference=-0.011, task-independent state bootstrap 95% CI [-0.034, 0.011].
- **Qwen / conservative_repair-vs-standard_replan**: paired gated-gain difference=0.023, task-independent state bootstrap 95% CI [-0.001, 0.049].
- **Qwen / independent_retry-vs-standard_replan**: paired gated-gain difference=-0.006, task-independent state bootstrap 95% CI [-0.028, 0.015].

## Integrity checks

- All 6,000 instance IDs are unique.
- Each model has exactly 200 states × 3 operators × 5 repeats.
- No generation record was removed because of its outcome.
- Format failures are retained and counted separately. They contribute zero continuation gain because the frozen candidate is preserved.
- Hidden evaluation was run in the Linux remote evaluator. Local macOS scoring was not used for the reported results.
- The experiment does not establish that one operator is universally best. It establishes that the Pass/Fail sign separation remains stable across the tested operators.
