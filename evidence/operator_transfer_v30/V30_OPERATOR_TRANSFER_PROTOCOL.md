# Operator-transfer experiment v30

## Question
Does the same visible verifier bit remain decision-sufficient when the downstream intervention operator changes?

## Frozen operators
1. `standard_replan` uses the existing one-stage replan prompt.
2. `conservative_repair` requests a minimal, localized patch and forbids unrelated edits.
3. `independent_retry` restarts from the same frozen candidate context with an independent repair attempt.

The visible verifier, hidden evaluator, state checkpoint, model, sampling configuration, and cost accounting remain fixed. The operator prompt is the only intervention change.

## Execution
- Phase 0 pilot: 24 states per model, stratified to 12 visible-pass and 12 visible-fail states with deterministic task spread.
- Three independent samples per state/operator in the pilot.
- Expand to the full 146-state archive only after the pilot has both verifier groups, valid workspace restoration, and at least 90% executable outcomes.
- All patch-level failures, evaluator failures, and environment failures remain in the ledger with separate categories.
- No paper edits occur before the full audit.

## Primary estimands
For each model and operator, report mean hidden-test gain over Stop separately in Pass and Fail groups, regression/rescue counts, call cost, and the one-bit regret relative to a hindsight operator-aware gate.

A successful result is not defined as VGBC always winning. The key outcome is whether the sign of continuation value changes across operators. A sign change would provide direct evidence for the boundary in the title.
