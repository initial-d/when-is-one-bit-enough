# V28 Evidence Audit

## Current status

- Dataset snapshot downloaded and checksummed locally.
- Prior-use exclusion list frozen.
- Pilot and full 452-task confirmatory manifests generated.
- Remote GPU host and Gemma environment verified.
- Model execution and evaluator preflight remain in progress.

## Required audit checks

- [ ] manifest checksum and exact exclusion match
- [ ] pilot infrastructure validation
- [ ] candidate prompt and visible verifier freeze
- [ ] isolated workspace restoration check
- [ ] Gemma paired run
- [ ] Qwen paired run
- [ ] hidden evaluation
- [ ] repeated-sampling subset
- [ ] independent ledger rebuild
- [ ] task-level bootstrap and repository leave-one-out
- [ ] failure-category accounting
- [ ] final go/no-go decision
