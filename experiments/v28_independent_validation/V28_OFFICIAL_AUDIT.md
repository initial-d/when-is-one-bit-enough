# V28 Official Hidden Evaluation Audit

Date: 2026-12-27

## Evaluator

The official SWE-bench Verified harness ran on the remote evaluation host with Docker enabled. A one-task pilot completed first and confirmed official image creation, patch application, test execution, and report writing.

The full run used `/tmp/official_predictions_v28.jsonl` with 450 submitted predictions and 8 workers. The raw harness report included the 500-instance test split, so 50 non-submitted instances were excluded from the reconstructed analysis.

## Reconstructed 450-instance outcome

| Outcome | Count |
|---|---:|
| Resolved | 13 |
| Tested and unresolved | 113 |
| Patch application failed | 324 |
| Total submitted | 450 |

The official report classified some patch-failure cleanup messages as `container_unavailable`. The reconstruction uses the task-level `run_instance.log` and `report.json` files. Docker cleanup errors after a patch failure are not counted as independent environment failures.

## Model split

| Model | Resolved | Tested unresolved | Patch apply failed | Total |
|---|---:|---:|---:|---:|
| Gemma 4 31B IT | 6 | 62 | 157 | 225 |
| Qwen3.8-27B | 7 | 51 | 167 | 225 |

## Interpretation

This run validates the official evaluator path and provides an external audit of the frozen initial candidate patches. It is not yet a paired evaluation of Stop, Fixed Replan, VGBC one-stage, and VGBC two-stage. Those intervention branches require the corresponding frozen replan and repair outputs, which were not present in the submitted prediction file.

The manuscript is therefore unchanged. The reconstructed results are retained as an audit artifact and are not reported as a VGBC effect estimate.
