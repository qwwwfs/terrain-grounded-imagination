# TGI Phase 1 Reproduction Report

Phase 1 is complete and this report archives its simulation results. The goal was to train and evaluate Terrain-Grounded Imagination (TGI) for ANYmal-D on a laptop GPU with 8 GB of VRAM and document the engineering needed to run it. The baseline was upstream commit `ac75a3233f4fcdffb9d677be9d7284fb801a7619`.

## Environment and issues

- **Host.** Ubuntu 26.04 LTS with an NVIDIA GeForce RTX 5060 Laptop GPU (8 GB, 8,151 MiB reported) and driver 595.99.02.
- **Runtime.** Python 3.12.16, Isaac Lab at `e3f7d9ff1`, PyTorch 2.11.0+cu130, Newton 1.6.1, Warp 1.17.0, Viser 1.1.1, and TensorBoard 2.21.0. The ANYmal-D launcher uses Isaac Lab's `launch_simulation` with `newton_mjwarp`.
- **Memory.** The run used 2,048 parallel environments, a 7.0 GB trainer budget, and synchronous collection. At 200 replay steps this halves replay capacity from the 4,096-environment default. BF16, model sizes, and update batch sizes followed upstream defaults. Peak VRAM was not recorded.
- **Checkpoint and logging.** Upstream uses `last.pt` for training resume and numbered checkpoints for policy evaluation. A resumed run with a fresh output directory previously created a CSV without a header. The fork initializes the header for an empty file and preserves the header of an existing resumed log.

## Results

| Measurement | Phase 1 record |
|---|---:|
| Parallel training environments | 2,048 |
| Saved training iteration | 60,000 |
| Checkpoint wall time | 22.52 h |
| Simulator transitions | 307,331,072 |
| Terrain families evaluated | 13 |
| Completed evaluation episodes | 1,285 |
| Approximate episode-weighted success | 94.3% |

The saved run configuration supplies the training settings. The checkpoint metadata and training CSV agree at iteration 60,000. The training chart uses 1,200 records through that iteration without smoothing. The archived evaluation output contains 127 terrain-and-level rows. The evaluation chart aggregates those rows as `sum(episodes × printed success rate) / sum(episodes)`. The rates in the output are rounded, so the aggregate is approximate. [Public CSVs and provenance](results/README.md) · [Plots and terrain breakdown](README.md#terrain-evaluation)

The evaluation used one checkpoint, 128 environments, 4,000 control steps, simulator seed 7, and a 0.5 m goal tolerance. The step budget comes from the historical command that wrote the evaluation log. Episode counts varied across terrain families under the curriculum. The original paper used different evaluation conditions, which preclude a direct comparison.

## Reproduction commands

Use the Isaac Lab Python environment described above. Run installation from the repository root and use a fresh training output directory.

```bash
python -m pip install -e fpm --no-deps
python -m pip install -e tgi_anymal
cd tgi_anymal
python scripts/train.py --log_dir logs/rtx5060 --num_envs 2048 --vram_gb 7 --async_collect 0 --ckpt_every 500 --iterations 60000
python scripts/anymal_term_level.py logs/rtx5060/ckpt_060000.pt 128 4000
```

The training run was configured for 120,000 iterations and produced the available 60,000-iteration checkpoint. The evaluation command uses the recovered step budget. The README also contains the pinned environment setup and commands for resuming, playback, and TensorBoard.

## Code contributions and upstream review

| Classification | Change | Upstream assessment |
|---|---|---|
| Bug fix | Initialize the CSV header on resume when the output file is empty. | An independent one-line branch and [PR draft](UPSTREAM_PR_DRAFT.md) are available. The patch is verified on CPU for empty and existing logs. |
| Environment adaptation | Select Newton MJWarp with the newer Isaac Lab launcher. | Consider a separate change after checking both the upstream-supported runtime and the newer Isaac Lab API. The fork enters a process-wide context and leaves explicit teardown to future integration work. |
| Existing checkpoint behavior | Resume from `last.pt`; use the numbered checkpoint for evaluation. | No loading code changed. Both files were read on CPU. Exact replay, simulator and random-number generator state, and the foothold-predictor optimizer are outside the saved resume state. |
| Experiment configuration | Use 2,048 environments, a 7 GB budget, and synchronous collection. | Document as a hardware-specific recipe using the existing CLI flags. |
| New tools | Add Viser playback for compact maps, individual terrains, and waypoint courses, plus a CSV-to-TensorBoard monitor. | The monitor can stand alone if upstream wants it. The playback prototypes override simulator and terrain configuration at runtime. A stable interface and playback checks would make them easier to maintain upstream. |

## Limitations and follow-up research

- Repeat the evaluation over several training and evaluation seeds with a fixed step budget and balanced terrain coverage. Prioritize stepping stones and climb-up, the two terrain families with the lowest observed success rates.
- Measure peak VRAM and throughput while varying the environment count, replay capacity, and asynchronous collection.
- Verify an actual GPU resume, including optimizer continuity and replay warm-up. Run repeated waypoint trials and test camera behavior across Isaac Lab versions. The retained turning-course footage shows one completion at waypoint 14.

This phase covers simulation. Checkpoints, full desktop recordings, and raw evaluation console output are retained locally. The repository includes the numerical training CSV, per-level evaluation CSV, archived GIF excerpts, and derived plots. [Demo provenance](results/DEMO_RECORDINGS.md)
