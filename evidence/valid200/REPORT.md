# 200-state paired validation

Frozen queue: 200 independent checkpoints from 13 calibrated tasks. Gemma 4 and Qwen3.8 used identical prompts and state keys.

| Model | Stop | Fixed replan | VGBC | VGBC calls | Call saving | VGBC rescues | VGBC breaks |
|---|---:|---:|---:|---:|---:|---:|---:|
| g | 86/200 | 109/200 | **123/200** | 90/200 | 55.0% | 37 | 0 |
| q | 86/200 | 109/200 | **123/200** | 90/200 | 55.0% | 37 | 0 |

Visible probe PASS occurred for 110/200 states, so VGBC issued 90 repair calls. Both models produced 37 VGBC rescues and no VGBC regressions against Stop. Fixed replan used 200 calls and achieved 109 successes.

## Audit notes

The Gemma and Qwen intervention files contain 200 rows each. Their prompt hashes differ on all 200 states and only 11 raw replies coincide, confirming separate model runs. The replay uses 13 calibrated task-specific workers and overlaps earlier replay archives. The remote controlled worker skipped the populated jail layer because the host did not provide the canonical jail directory. We therefore treat this package as a dense stress-test audit and report it separately from the canonical evaluator results.
