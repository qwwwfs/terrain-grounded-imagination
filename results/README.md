# Phase 1 experiment data

These files describe one ANYmal-D training run on an RTX 5060 Laptop GPU. The training seed was 0. The evaluated EMA policy is `ckpt_060000.pt` at iteration 60,000. Its SHA-256 is `7a30b3c399ba05a4fee3c32eff6affaf1338e3123cc254ac5a62ba4cf9d9c79d`. The checkpoint stays local.

| File | Source and transformation |
|---|---|
| [train_log.csv](train_log.csv) | Byte-for-byte copy of the 214,289-byte training CSV. All 1,201 rows are included, from iteration 50 to 60,050 at 50-iteration intervals. The existing training figure ends at the saved checkpoint at 60,000. |
| [training_config.json](training_config.json) | Saved training arguments with the machine-specific output path removed. The original training target was 120,000 iterations. |
| [terrain_evaluation.csv](terrain_evaluation.csv) | The 127 terrain/level rows from the archived `eval_60000.txt` table. Columns have descriptive headers and retain the printed numeric values. The simulator startup and console diagnostics are omitted. |

## Training metrics

The logger averages metrics over each logging interval. World-model metrics use the last world-model update of each iteration. The CSV preserves the logger's native units, precision, and startup values.

| Metric | CSV column | Definition |
|---|---|---|
| World Model Loss | `wm_loss` | Masked, normalized squared dynamics loss, divided by the prediction window. The world-model optimizer also uses contact and force terms. |
| World Model Prediction Error | `wm_err8` | Mean normalized squared state error at step eight, over windows where that step is valid. |
| Contact Accuracy | `contact_acc` | Fraction of correct foot contact classifications across valid model rollout steps. |
| Goal Distance | `goal_dist` | Mean planar distance to the active goal, in metres. |
| Terrain Level | `terrain_level` | Mean curriculum terrain difficulty level. |
| Simulation Reward | `sim_rew` | Mean simulator reward per second, using the 0.02 s simulator control step. |
| Imagination Reward | `imag_rew` | Mean imagined reward per second with rollout survival weighting. |
| Episode Length | `ep_len` | Mean completed-episode length in control steps. Multiply by 0.02 for seconds. |
| Termination Fraction | `term_frac` | Fraction of completed training episodes ending with the simulator's termination flag. |
| SGS Success Rate | Unavailable | The trainer prints SGS `mean_success` and level profiles to its console. The retained CSV and available TensorBoard events do not contain those values for this run. |

The remaining columns retain the upstream logging names for step counts, wall time, perception and policy losses, episode reward, and optimizer or throughput metrics. See [the training logger](../tgi_anymal/src/tgi_anymal/training/logger.py) and [trainer](../tgi_anymal/src/tgi_anymal/training/trainer.py) for details.

## Terrain evaluation

The archived run used `scripts/anymal_term_level.py` with 128 parallel environments, 4,000 control steps, and simulator seed 7. The step budget is recorded in the local command that wrote `eval_60000.txt`. The evaluation enables policy observation noise and samples terrain through the upstream success-guided curriculum. An episode succeeds if its final planar distance to the goal is under 0.5 m. The time budget per episode is 8 s.

Each CSV row summarizes one terrain family and difficulty level among completed episodes. `episodes` is the observed count. `success_rate` and the termination and contact columns are fractions on a 0–1 scale. `episode_length_s`, `xy_travel_m`, and `base_z_change_m` retain their printed units. `sideways_share` averages each episode's share of moving steps spent travelling sideways. Termination flags can co-occur.

The table covers 13 terrain families, levels 0–9 where observed, and 1,285 completed episodes. The episode-weighted success rate is approximately 94.3%, calculated as `sum(episodes × success_rate) / sum(episodes)` from the rounded per-level rates. Missing terrain/level combinations had no printed row. The evaluation rate and training SGS statistics measure different quantities. The original paper used different evaluation conditions, so its result cannot be compared directly with this run.
