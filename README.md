# Terrain-Grounded Imagination

**Reproduction guide** | [Experiment report](REPRODUCTION_REPORT.md) · [Training log](results/train_log.csv) · [Terrain evaluation](results/terrain_evaluation.csv) · [Upstream project](https://github.com/leggedrobotics/terrain-grounded-imagination)

[![arXiv](https://img.shields.io/badge/arXiv-2611.41771-b31b1b.svg)](https://arxiv.org/abs/2611.41771)

**Paper:** [Terrain-Grounded Imagination: A Recipe for Training Perceptive Legged Locomotion through a World Model](https://arxiv.org/abs/2611.41771)

<a id="anymal-d-reproduction-on-an-rtx-5060-laptop-gpu"></a>

## Reproduction Overview

Phase 1 is complete. This independent reproduction applies the upstream 3D TGI recipe to ANYmal-D on a consumer RTX 5060 Laptop GPU with 8 GB of VRAM. The work covers low-memory configuration, runtime compatibility, logging, and simulation playback. The TGI method and training recipe are from Matthias Heyrman and Marco Hutter. The reproduction starts from upstream commit `ac75a3233f4fcdffb9d677be9d7284fb801a7619`.

The run used **2,048 parallel environments** and saved iteration **60,000** after **22.52 hours**. In the archived evaluation, a single checkpoint reached approximately **94.3%** episode-weighted success across **1,285 completed episodes** and **13 terrain families**. [Experiment data](results/README.md) · [Phase 1 report](REPRODUCTION_REPORT.md) · [Original project documentation](#how-it-works)

## Demo Videos

These clips are from the Phase 1 desktop recordings of ANYmal-D running in **Isaac Lab with Newton MJWarp and Viser**. The corresponding playback commands use the local **`ckpt_060000.pt` EMA policy at iteration 60,000**. The GIFs contain selected, cropped viewport excerpts at 10 frames per second and retain the captured wall-clock timing. The course scripts were configured for accelerated playback. Actual playback speed depends on simulator and renderer throughput.

| Simulation scene | What the clip shows | Completion and playback |
|---|---|---|
| [Straight mixed-terrain course](media/rtx5060_straight_course.gif) | Stepping stones and the section around the gap on the 13-family course. | Two excerpts. Full-course completion was not verified for this recording. Requested playback speed 8×. |
| [Isolated stepping stones](media/rtx5060_stepping_stones.gif) | One robot negotiating the stepping-stone field in single-terrain playback. | One excerpt. This playback has no course-completion check. It targets real-time pacing. |
| [Turning course with waypoints](media/rtx5060_turning_course.gif) | Stair and final approach sections of the arena with turns, controlled by sequential waypoints. | Two excerpts from one run. The source recording's console shows waypoint 14 and `COURSE COMPLETE!`. Requested playback speed 10×. |

![ANYmal-D moving through a custom straight obstacle course in Isaac Lab](media/rtx5060_straight_course.gif)

[Capture provenance and instructions for recording new runs](results/DEMO_RECORDINGS.md). The original authors' MuJoCo and hardware demonstrations appear separately in the original project documentation below.

## Hardware and Software Configuration

| Component | Phase 1 environment |
|---|---|
| OS | Ubuntu 26.04 LTS |
| GPU and driver | GeForce RTX 5060 Laptop GPU, 8 GB (8,151 MiB reported), NVIDIA driver 595.99.02 |
| Python and PyTorch | Python 3.12.16, PyTorch 2.11.0+cu130, built for CUDA 13.0 |
| Isaac Lab | Git commit [`e3f7d9ff1f5d7f8280de3ece9000b7117f66bcf4`](https://github.com/isaac-sim/IsaacLab/commit/e3f7d9ff1f5d7f8280de3ece9000b7117f66bcf4), installed `isaaclab` package version 28.0.0 |
| Physics | Newton 1.6.1, Warp 1.17.0, `launch_simulation` with `physics="newton_mjwarp"` |
| Playback and metrics | Viser 1.1.1, MuJoCo 3.12.0, TensorBoard 2.21.0 |

`nvidia-smi` reports CUDA 13.2 as the driver capability. PyTorch reports CUDA 13.0 as its build version. The saved training configuration uses a **7.0 GB trainer budget**, synchronous collection, and 500-iteration checkpoint intervals. With the default 200 replay steps, 2,048 environments hold 409,600 transitions. The upstream 4,096-environment configuration holds 819,200. The run retained upstream BF16, compilation, CUDA graph, model, and batch-size settings. [Saved configuration](results/training_config.json)

## Training Curves

At iteration 60,000 the checkpoint recorded 307,331,072 simulator transitions. The plot uses 1,200 unmodified logged rows through that iteration. The full numeric CSV includes all 1,201 rows, including iteration 60,050. It contains world-model loss and eight-step prediction error, contact accuracy, goal distance, terrain level, simulator and imagination reward, episode length, and termination fraction. The training SGS success rate was printed to the console and was not retained in the available record. [Training CSV](results/train_log.csv) · [Metric definitions](results/README.md#training-metrics)

![Logged world-model loss and mean training goal distance through iteration 60,000](media/rtx5060_training.png)

## Terrain Evaluation

The archived evaluation used the EMA policy from `ckpt_060000.pt`, 128 parallel environments, 4,000 simulator control steps, simulator seed 7, and an 8 s episode budget. A completed episode succeeds if its final planar distance to the goal is under 0.5 m. Terrain and difficulty were sampled by the success-guided curriculum. Counts differ by terrain and difficulty. Rates weight the printed per-level values by their completed episode counts, so aggregate percentages are approximate. [Per-terrain, per-level CSV](results/terrain_evaluation.csv)

| Terrain | Episodes | Approx. success |
|---|---:|---:|
| Flat | 30 | 100.0% |
| Rough | 53 | 96.2% |
| Slopes | 62 | 96.6% |
| Inverted slopes | 57 | 100.0% |
| Stairs down | 79 | 96.4% |
| Stairs up | 113 | 94.7% |
| Boxes | 116 | 97.3% |
| Stepping stones | 250 | 87.2% |
| Pit | 52 | 92.3% |
| Pit with a step | 57 | 100.0% |
| Climb up | 131 | 88.7% |
| Climb down | 148 | 98.6% |
| Gap | 137 | 96.4% |
| **Overall** | **1,285** | **94.3%** |

![Episode-weighted success rate and completed episode count for each terrain family](media/rtx5060_terrain_success.png)

The original paper used a different checkpoint, evaluation scale, and seed protocol. These results cannot be compared directly.

## Engineering Contributions

- The ANYmal-D simulator uses Isaac Lab's `launch_simulation` API to select Newton MJWarp explicitly.
- Resuming into a fresh output directory writes the CSV header. The isolated patch and CPU check are in the [upstream PR draft](UPSTREAM_PR_DRAFT.md).
- Viser playback supports compact maps, individual terrain families, and straight and turning waypoint courses. The CSV monitor groups training metrics for TensorBoard.
- The 8 GB recipe uses upstream training flags. The checkpoint format and optimizer logic follow upstream.

## Reproduction Commands

From a clean parent directory, use `uv` to set up the pinned Isaac Lab checkout and install the Fork's ANYmal-D package into the same Python environment. The pin and Viser extra were checked against the installed environment and Isaac Lab manifest. A fresh install from these commands was not rerun during the final archive.

```bash
git clone https://github.com/isaac-sim/IsaacLab.git
(
  cd IsaacLab
  git checkout --detach e3f7d9ff1f5d7f8280de3ece9000b7117f66bcf4
  uv sync --locked --python 3.12.16 --extra viser
)
export ISAACLAB_PY="$PWD/IsaacLab/.venv/bin/python"

git clone --branch reproduction-rtx5060 https://github.com/qwwwfs/terrain-grounded-imagination.git
cd terrain-grounded-imagination
uv pip install --python "$ISAACLAB_PY" --no-deps -e fpm
uv pip install --python "$ISAACLAB_PY" -e tgi_anymal 'mujoco==3.12.0' 'viser==1.1.1' 'tensorboard==2.21.0'
cd tgi_anymal
```

Train with a fresh output directory. The original job requested 120,000 iterations. The command below targets the archived milestone using the saved low-memory settings. Training was verified by the original run.

```bash
"$ISAACLAB_PY" scripts/train.py --log_dir logs/rtx5060 --num_envs 2048 --vram_gb 7 --async_collect 0 --ckpt_every 500 --iterations 60000
```

Evaluate the resulting checkpoint with the same arguments as the historical evaluation. The weights are kept locally, so a fresh checkout needs its own trained policy.

```bash
ckpt=logs/rtx5060/ckpt_060000.pt
"$ISAACLAB_PY" scripts/anymal_term_level.py "$ckpt" 128 4000
```

Open the Viser URL printed by the chosen script. Run one playback at a time. The clips validate stepping stones, straight-course excerpts, and one turning-course run on the recorded Isaac Lab stack. Other terrain selections and version combinations may behave differently.

```bash
"$ISAACLAB_PY" scripts/play.py "$ckpt" 1 cuda:0
"$ISAACLAB_PY" scripts/play_terrain.py "$ckpt" 1 cuda:0 stepping_stones
"$ISAACLAB_PY" scripts/play_terrain.py "$ckpt" 1 cuda:0 pyramid_stairs
"$ISAACLAB_PY" scripts/play_terrain.py "$ckpt" 1 cuda:0 gap
"$ISAACLAB_PY" scripts/play_course.py "$ckpt" 1.0
"$ISAACLAB_PY" scripts/play_arena.py "$ckpt" 1.0
```

Run the CSV monitor and TensorBoard in separate terminals from `tgi_anymal/`.

```bash
"$ISAACLAB_PY" monitor_csv.py
"${ISAACLAB_PY%/*}/tensorboard" --logdir tb_logs
```

To continue a stopped run, use `last.pt` and a new output directory. `--iterations` is the total target. The checkpoint restores model weights plus the world-model, policy, and critic optimizers. The trainer refills the replay buffer and initializes a new foothold-predictor optimizer. Loading the local checkpoint and the log header were verified on CPU. End-to-end GPU resume remains unverified.

```bash
"$ISAACLAB_PY" scripts/train.py --log_dir logs/rtx5060_resumed --resume logs/rtx5060/last.pt --num_envs 2048 --vram_gb 7 --async_collect 0 --ckpt_every 500 --iterations 65000
```

## Known Limitations

- Results come from one trained seed and one evaluated checkpoint. Curriculum sampling produces uneven coverage. Phase 1 includes simulation only.
- The 7 GB setting is a decimal-GB trainer budget. Peak VRAM was not captured, and the same environment count has not been verified on other consumer GPUs.
- The launcher requires the newer Isaac Lab `launch_simulation` API. The older upstream launcher and alternative backend versions were not retested.
- The playback scripts use runtime overrides and Viser on the pinned stack. Camera behaviour and course completion may vary with the runtime or run. The selected clips do not estimate a course success rate.

<a id="license"></a>

## Attribution and License

© 2026 ETH Zurich<br>
Created by: Matthias Heyrman and Marco Hutter<br>
Licensed under the MIT License (see [LICENSE](LICENSE)).

Third-party files keep their original license (see [licenses/dependencies](licenses/dependencies)):

- `fpm/src/fpm/assets/data/G1/` is the Unitree G1 (29 DoF, rev 1.0) model from [unitree_ros](https://github.com/unitreerobotics/unitree_ros), converted to USD, BSD-3-Clause.
- `tgi/src/tgi/assets/g1_kinematics.xml` and `tgi_g1_3d/src/tgi_g1_3d/assets/g1_kinematics.xml` are the Unitree G1 model from [mjlab](https://github.com/mujocolab/mjlab) with the meshes removed, Apache-2.0.
- `tgi/src/tgi/assets/unitree_g1/` is the Unitree G1 (29 DoF) MuJoCo model from [unitree_mujoco](https://github.com/unitreerobotics/unitree_mujoco), BSD-3-Clause.
- `tgi_anymal/src/tgi_anymal/assets/anymal_d_kinematics_col.xml` is the ANYmal-D model from [anymal_d_simple_description](https://github.com/ANYbotics/anymal_d_simple_description) with the meshes removed and collision spheres added, BSD-3-Clause.

The ANYmal-D robot model and its ANYdrive actuator network are not part of this repository; Isaac Lab downloads them from its asset server.

The Phase 1 clips distribute rasterized simulation footage. The downloaded runtime assets, actuator weights and scene recordings that may embed asset geometry remain local. [NVIDIA ANYmal-D asset documentation](https://docs.isaacsim.omniverse.nvidia.com/6.2.0/assets/usd_assets_robots_quadruped.html#anybotics) · [Paper citation](#citation)

---

<table>
  <tr>
    <td width="50%"><img src="media/method.gif" width="100%" alt="Method overview on the Unitree G1: rollout in simulation, terrain-grounded imagination, a poorly supported touchdown, backpropagating the imagined return, event-gated return, policy update"></td>
    <td width="50%"><img src="media/anymal_3d.gif" width="100%" alt="ANYmal-D in MuJoCo: climbing a 0.9 m box with the world model's 3D terrain lookups, stepping stones, stairs down with the imagined and simulated landing force, spring-loaded tiles and soft foam"></td>
  </tr>
  <tr>
    <td align="center"><b>2.5D TGI</b>: Unitree G1</td>
    <td align="center"><b>3D TGI</b>: ANYmal-D</td>
  </tr>
</table>

Terrain-grounded imagination (TGI) trains legged locomotion policies entirely inside a learned world model. This repository contains [2.5D TGI for the Unitree G1](#25d-tgi-with-unitree-g1), [3D TGI for the Unitree G1](#3d-tgi-with-unitree-g1) and [3D TGI for ANYmal-D](#3d-tgi-with-anymal-d).

## How it works

- **World model.** Fit to simulator transitions, it predicts the robot's next state and its contact forces from the current state, the action and the terrain around the robot.
- **Terrain from the simulator.** The terrain is not learned: the world model, rewards, terminations, critic and perception read it from the simulator through differentiable lookups, so edges and gaps stay exact in imagination.
- **Training in imagination.** From simulator states, the policy rolls the world model out for 32 steps (0.64 s) and is updated by backpropagating the return through the model and the lookups, with a critic after the last step.
- **Gradient cut.** At imagined touchdowns on poorly supported terrain the backpropagated gradient is unreliable, so the return is cut there and the critic takes over.
- **Perception.** The recipe is not tied to one perception model: any perception that reads the terrain through the lookups works the same in the simulator and in imagination. We show two: foothold perception from [Watch Your Step](https://leggedrobotics.github.io/watch-your-step/), where a foothold prediction model (FPM) predicts the next footholds and the policy sees the terrain only around them, and a voxel-based visual perception from an egocentric LiDAR scan.
- **Impact penalty.** Imagined contact forces above a threshold are penalized, so the policy learns to avoid hard impacts before they happen.
- **Curriculum.** A success-guided sampler picks the terrain types and difficulties.

## Installation

Tested on Linux with Isaac Lab 3.0.0 (Isaac Sim 6.1, Newton 1.6.1, PyTorch 2.11). Install [Isaac Lab 3.0](https://isaac-sim.github.io/IsaacLab/), then, in its Python environment:

```bash
git clone https://github.com/leggedrobotics/terrain-grounded-imagination
cd terrain-grounded-imagination
pip install -e fpm --no-deps
pip install -e tgi
pip install -e tgi_g1_3d
pip install -e tgi_anymal
```

`fpm/` holds the G1 environments and the FPM of [foothold-prediction-model](https://github.com/leggedrobotics/foothold-prediction-model), `tgi/` the 2.5D G1 training, `tgi_g1_3d/` the 3D G1 training and `tgi_anymal/` the 3D ANYmal-D training.

## 2.5D TGI with Unitree G1

- **Environment.** The `fpm` G1 environment on Newton physics: velocity commands over stairs, gaps, pits and stepping stones.
- **Terrain input.** The heightmap under the pelvis and the soles.
- **Contacts.** The world model predicts the sole forces; forces above 450 N are penalized.

<table>
  <tr>
    <td width="50%"><img src="media/g1_course_foam.gif" width="100%" alt="G1 in MuJoCo walking a course of stakes, stepping stones, gaps and soft foam"></td>
    <td width="50%"><img src="media/g1_materials.gif" width="100%" alt="G1 in MuJoCo walking one lane through snow, a sand pile, water, gravel, foam, a seesaw and balance boards, tilting tiles, mud and ice"></td>
  </tr>
  <tr>
    <td align="center">Obstacle course (MuJoCo, sim-to-sim)</td>
    <td align="center">Dynamic Terrains (MuJoCo, sim-to-sim)</td>
  </tr>
</table>

<table>
  <tr>
    <td width="50%"><img src="media/hw_stairs.gif" width="100%" alt="G1 on hardware climbing two flights of a steel staircase"></td>
    <td width="50%"><img src="media/hw_mattress.gif" width="100%" alt="G1 on hardware walking over two stacked soft mattresses in a lab hall"></td>
  </tr>
  <tr>
    <td align="center">Stairs (hardware)</td>
    <td align="center">Mattresses (hardware)</td>
  </tr>
</table>

### Training

The defaults train the recipe: 8192 environments for 40k iterations, about 7.5 h on an RTX PRO 6000. From `tgi/`:

```bash
python scripts/convert_g1_usd.py   # once
python scripts/train.py --log_dir logs/<run_name>
```

### Export and evaluation

```bash
python scripts/export.py --ckpt logs/<run_name>/ckpt_040000.pt
python scripts/sim2sim.py --export_dir logs/<run_name>/export_040000 --terrains stairs:0.20 fpmstones:0.6 pit:0.30
bash scripts/isaac_eval.sh logs/<run_name>/export_040000/model_40000.pt 520 cuda:0
```

The export is in the `fpm` format, so `python scripts/play.py --checkpoint <export dir>/model_40000.pt` plays it from `fpm/`. `sim2sim.py` runs it in MuJoCo with Unitree's G1 model, and `isaac_eval.sh` runs the `fpm` locomotion validation.

`isaac_eval.sh` is a quick check (1100 steps, startup randomization on). The paper's locomotion test uses the full protocol: from `fpm/`, `python scripts/validate_locomotion.py --checkpoint <model.pt> --num_envs 520 --num_steps 3300 --save_results` with the startup randomization zeroed (`env.events.base_com.params.com_range.{x,y,z}=[0.0,0.0] env.events.default_joint_pos_offset.params.position_range=[0.0,0.0]`). It covers 13 terrain types, five of them held out from training, in about 2990 episodes. `--save_results` stores, per episode, the distance covered along the command as a share of the commanded distance and whether the robot fell. In the paper an episode is a success if the robot does not fall and covers at least 70 % of its commanded distance; the script's own printed "success" is the mean distance share.

Results of the paper (Table II): the recipe's policy at 40k iterations and PPO in the same setup, in % (mean ± standard deviation over five seeds), tested with Newton, which is used for training, and with PhysX for sim-to-sim transfer. Sparse: stepping stones, pallets and concentric gaps.

| Simulator | Test | TGI success | TGI falls | PPO success | PPO falls |
|---|---|---|---|---|---|
| Newton | Locomotion | 91.8 ± 1.2 | 1.0 ± 0.2 | 84.9 ± 2.0 | 0.6 ± 0.0 |
| Newton | Held out | 90.9 ± 1.3 | 1.5 ± 0.4 | 83.4 ± 2.2 | 1.0 ± 0.1 |
| Newton | Sparse | 55.7 ± 1.4 | 20.3 ± 1.3 | 48.2 ± 2.6 | 15.1 ± 0.9 |
| PhysX | Locomotion | 86.5 ± 2.2 | 1.0 ± 0.2 | 85.1 ± 2.3 | 0.8 ± 0.1 |
| PhysX | Held out | 86.7 ± 2.6 | 1.5 ± 0.2 | 83.0 ± 2.2 | 1.4 ± 0.3 |
| PhysX | Sparse | 54.8 ± 1.8 | 18.6 ± 0.8 | 48.5 ± 1.8 | 15.2 ± 1.3 |

## 3D TGI with Unitree G1

<table>
  <tr>
    <td width="50%"><img src="media/g1_3d_lowbar.gif" width="100%" alt="Unitree G1 squatting under a low bar; teal dots are the LiDAR voxels the policy sees"></td>
    <td width="50%"><img src="media/g1_3d_lowceil.gif" width="100%" alt="Unitree G1 walking crouched under a low ceiling; teal dots are the LiDAR voxels the policy sees"></td>
  </tr>
  <tr>
    <td width="50%"><img src="media/g1_3d_gaps_row.gif" width="100%" alt="Unitree G1 walking from a start platform over three 35 cm gaps to an end platform; teal dots are the LiDAR voxels the policy sees"></td>
    <td width="50%"><img src="media/g1_3d_rough.gif" width="100%" alt="Unitree G1 walking over rough terrain with steps of up to 10 cm; teal dots are the LiDAR voxels the policy sees"></td>
  </tr>
</table>

The recipe's policy at 40k iterations in the training simulator. Low bar, low ceiling and rough terrain: the hardest training levels. Gaps: three 35 cm gaps, the widest of training, between a start and an end platform, with the goal on the end platform 3.5 m away (training goals: 2.9 to 3.3 m). Teal: the voxels of its LiDAR scan (drawn without the sensor noise, dropout and up to 100 ms delay the policy gets).

- **Environment.** The `fpm` G1 environment on Newton physics, with a goal position instead of a velocity command: walk to goals over rough ground, stepping stones and gaps up to 35 cm wide, and duck under low bars, low ceilings and ledges with down to 1.0 m of clearance (the standing G1 is 1.31 m tall).
- **Terrain input in 3D.** The policy sees a 32 x 32 x 40 voxel grid at 5 cm from two torso LiDARs, ray-cast from the robot's state, so it is computed the same way in the simulator and in imagination. The world model, rewards and terminations read one 3D distance field of the terrain, with a fine layer for the ground and a coarse layer for the overhangs:
  - **Support.** At 15 points on each sole: the distance and surface normal. A point is supported when it is within 3 cm of a surface that faces up, so stone edges and gaps are exact.
  - **Collision points.** At 53 spheres on the legs, pelvis, torso, head and arms: the distance and normal to the nearest surface, the ground included. The ankle braces may touch the terrain, the shins and thighs are penalized near it, and any other body part ends the episode when it touches.
- **Goal command.** Each episode starts in the middle of an 8 m tile, with a goal near the tile's edge, 2.9 to 3.3 m from its centre, so the robot has to cross the tile's stones, gaps or overhangs. The policy sees the goal in its heading frame and the time left to reach it. A goal counts as reached after standing within 0.3 m of it for 1 s; then the next goal is drawn. The reward is the progress toward the goal at up to 0.6 m/s, then standing still once there.

### Training

The defaults train the recipe: 4096 environments for 40k iterations, 12.1 h on an RTX 5080 (16 GB). From `tgi_g1_3d/`:

```bash
python scripts/convert_g1_usd.py   # once
python scripts/train.py --log_dir logs/<run_name>
```

### Evaluation

```bash
python scripts/eval.py --ckpt logs/<run_name>/ckpt_040000.pt
```

reports the success rate, falls, contact terminations and ducking per terrain type and level. An episode succeeds when the robot survives its 20 s and reaches its first goal in the time allotted.

With 1,024 environments over the 10 terrain levels and no pushes (2,048 episodes), the recipe's policy at 40k iterations succeeds in 99.7 % of the episodes and falls in 0.15 %:

| Terrain | Episodes | Success |
|---|---|---|
| Rough | 306 | 99.7 % |
| Flat | 135 | 100 % |
| Stepping stones | 358 | 99.7 % |
| Stepping stones, level tops | 367 | 100 % |
| Gaps | 400 | 99.5 % |
| Low bar | 174 | 99.4 % |
| Low ceiling | 156 | 100 % |
| Ledge | 152 | 98.7 % |

On the three overhang terrains no episode ends in a fall, 0.6 % end with a body part in contact, and the robot ducks under the overhang in every episode.

## 3D TGI with ANYmal-D

- **Environment.** Isaac Lab's ANYmal-D rough-terrain task on Newton physics: reach a goal within 8 s over climbs, gaps, pits, boxes, stairs and stepping stones.
- **Terrain input in 3D.** The distance and direction from each foot and from spheres on the knees, shanks, thighs and body to the nearest surface, including walls.
- **Contacts on every body part.** The world model predicts the contact force on each foot and body part, such as a knee pressing on a wall during a climb or the impact of a landing; foot forces above 600 N are penalized.

<p align="center">
  <img src="media/anymal_course.gif" width="80%" alt="ANYmal-D in MuJoCo walking one course: climbing up 0.85 m, stepping stones over 0.85 m deep holes, stairs down, a 0.8 m gap, stairs up and climbing down 0.85 m"><br>
  One continuous run in MuJoCo (sim-to-sim): climb up 0.85 m, stepping stones, stairs down, a 0.8 m gap, stairs up, climb down
</p>

### Training

The defaults train the recipe: 4096 environments for 30k iterations, about 5.6 h on an RTX PRO 6000. From `tgi_anymal/`:

```bash
python scripts/train.py --log_dir logs/<run_name>
```

### Evaluation

```bash
python scripts/anymal_term_level.py logs/<run_name>/ckpt_030000.pt
```

reports the success rate and how episodes ended, per terrain type and level. An episode succeeds when the robot ends its 8 s within 0.5 m of the goal.

With 2048 environments for 2000 steps over the 10 terrain levels (10,270 episodes), the recipe's policy at 30k iterations reaches the goal in 92.4 % of the episodes, and 5.6 % end with a base contact (91.0 ± 2.1 % success over five seeds):

| Terrain | Episodes | Success |
|---|---|---|
| Flat | 232 | 100 % |
| Rough | 445 | 99.6 % |
| Slopes | 414 | 100 % |
| Slopes, inverted | 435 | 99.8 % |
| Stairs down | 633 | 98.0 % |
| Stairs up | 820 | 95.7 % |
| Boxes | 860 | 97.7 % |
| Stepping stones | 1864 | 82.1 % |
| Pit | 425 | 93.9 % |
| Pit with a step | 382 | 99.5 % |
| Climb up | 1261 | 78.1 % |
| Climb down | 1207 | 99.1 % |
| Gap | 1292 | 95.1 % |

## Previous Work

TGI builds on:

- [SuperMimic](https://arxiv.org/abs/2610.28480): the training scheme, in which a world model is fit to simulator transitions and the policy is trained by backpropagating the return through short imagined rollouts.
- [Watch Your Step](https://arxiv.org/abs/2610.29612): the foothold-gated perception, the G1 locomotion environments and the validation suites.
- [SHAC](https://arxiv.org/abs/2204.07137): the policy objective, a short-horizon return backpropagated through time and bootstrapped with a critic.
- [Robotic World Model](https://arxiv.org/abs/2501.10100): fitting the world model on autoregressive rollouts, so that it learns from its own compounding errors.

## Citation

If you use this code, please cite:

```bibtex
@misc{heyrman2026tgi,
  author        = {Heyrman, Matthias and Hutter, Marco},
  title         = {Terrain-Grounded Imagination: A Recipe for Training Perceptive Legged Locomotion through a World Model},
  year          = {2026},
  eprint        = {2611.41771},
  archivePrefix = {arXiv},
  primaryClass  = {cs.RO},
  url           = {https://arxiv.org/abs/2611.41771}
}
```

If you use the foothold prediction model or the G1 environments in `fpm/`, please also cite:

```bibtex
@misc{heyrman2026watch,
  author        = {Heyrman, Matthias and Li, Chenhao and Dadiotis, Ioannis and Hutter, Marco},
  title         = {Watch Your Step: Anticipated Perception for Humanoid Locomotion},
  year          = {2026},
  eprint        = {2610.29612},
  archivePrefix = {arXiv}
}
```
