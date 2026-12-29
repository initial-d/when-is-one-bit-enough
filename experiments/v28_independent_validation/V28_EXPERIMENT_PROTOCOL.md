# V28 Independent Large-Scale Validation Protocol

**Version:** V28-1.0  
**Freeze time:** 2026-12-25 23:55 Asia/Shanghai  
**Parent manuscript:** `paper_v27_PR_submission`  
**Research scope:** independent-task external validation only

## 1. Objective

Measure whether VGBC retains its cost-success advantage on SWE-bench Verified issues that were not used in the design, calibration, debugging, or prior comparison archives. The algorithm, verifier definition, action prompts, and paper theory remain frozen during this run.

## 2. Dataset and cohort

- Source: Princeton NLP SWE-bench Verified test split, 500 instances.
- Exact prior-use exclusions are recorded in `manifest_summary.json` and excluded by full `instance_id`.
- The manifest is outcome-independent. It is formed by deterministic SHA-256 ordering within repository and repository round-robin selection.
- Phase 1 pilot: first 15 eligible instances.
- Confirmatory cohort: all remaining 452 eligible instances, fixed before model outcomes are opened. The first 200 are the predeclared primary analysis slice, and the remaining 252 form an extended external-validity analysis.
- Pilot and confirmatory cohorts are disjoint. The pilot is reported separately and is never pooled into the confirmatory estimate.
- No task is removed because a model succeeds, fails, or appears difficult. Only infrastructure, evaluator, or reproducibility failures may receive a predeclared status.

## 3. Models and generation

- Gemma 4 31B IT
- Qwen3.8-27B
- Candidate generation, replan, and repair prompts are frozen before hidden evaluation.
- Sampling parameters, seed schedule, maximum output length, and cache keys are recorded per output.
- Cache keys include model, instance, checkpoint, action, prompt hash, sampling configuration, and seed.

## 4. Information available to the online controller

The visible verifier may use only deployment-time information from the current workspace, including syntax/import checks, repository-local public tests selected without reference to `test_patch`, and bounded diagnostic output. It may not use gold patches, hidden tests, `test_patch`, hidden outcomes, or post hoc labels. The verifier construction script and selected checks are recorded per instance before hidden evaluation.

## 5. Paired policies

Each frozen initial candidate is copied into isolated branches:

- **Stop**: submit the initial candidate.
- **Fixed Replan**: execute the predeclared fixed intervention schedule.
- **VGBC one-stage**: continue only when the visible verifier fails, with the frozen budget.
- **VGBC two-stage**: apply the same rule for the second intervention, with the frozen cap.

The branches share the same initial candidate and action prompts. Model outputs are reused only when the cache key is identical. Hidden evaluation is run after all branch decisions are frozen.

## 6. Recorded measurements

For each task-model-stage-policy row, record task and repository identifiers, prompt and cache hashes, visible verifier result, hidden outcome before and after intervention, rescue/damage, calls and tokens, GPU inference time, verifier time, workspace restoration time, total runtime, and a failure category. Infrastructure failure, model-generation failure, patch-application failure, evaluator failure, and valid hidden failure are separate statuses.

## 7. Offline analyses

The analysis will compute pass/fail intervention values, gain separation, fixed-vs-VGBC paired differences, matched-budget random and correctness-only references, binary-versus-richer information frontiers, hindsight upper bounds, budget-dependent information value, one-stage versus two-stage value, repository-level effects, logistic regression and shallow GBDT baselines trained only on historical development data, and task/repository leave-one-out sensitivity.

Repeated samples are not treated as independent tasks. All intervals are task-level paired bootstrap intervals. The non-inferiority tolerance is fixed before confirmatory outcomes are opened and an interval crossing the tolerance is reported as inconclusive.

## 8. Reproducibility and audit

The task manifest, raw model outputs, visible verifier logs, hidden-evaluation logs, restoration logs, cache manifests, and summary tables are retained. Every reported aggregate is rebuilt from `independent_paired_ledger.csv` by an independent analysis script. The manuscript is not edited until the ledger and audit are complete.
