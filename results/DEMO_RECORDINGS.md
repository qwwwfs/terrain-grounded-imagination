# Phase 1 simulation recordings

The clips are cropped excerpts of local screen recordings from December 4, 2026. They show Isaac Lab with Newton MJWarp physics and the Viser browser visualizer, with the local ANYmal-D EMA policy `ckpt_060000.pt`. The checkpoint identity follows the matching playback commands and scenes from the same session. See the [data archive](README.md) for the checkpoint hash and runtime evaluation conditions.

| Scene | Source recording start (UTC+08:00) | Included intervals | Playback and completion evidence |
|---|---|---|---|
| [Straight mixed-terrain course](../media/rtx5060_straight_course.gif) | 18:40:10 | 00:02–00:08 and 00:27–00:34 | Stepping-stone and gap sections. The course script requested 8× pacing. Full-course completion was not verified in this record. |
| [Isolated stepping stones](../media/rtx5060_stepping_stones.gif) | 18:59:42 | 00:05–00:11 | Single-terrain playback targets real time. The script runs successive episodes and has no course-completion check. |
| [Turning waypoint course](../media/rtx5060_turning_course.gif) | 18:49:48 | 00:04–00:11 and 00:25–00:34 | Stair and final approach sections. The script requested 10× pacing. At about 00:34 the source console prints `Waypoint reached: 14` and `COURSE COMPLETE!` for this run. |

Each clip shows only the simulator viewport. Excerpts are trimmed, resized, sampled at 10 frames per second, and encoded as GIFs with reduced colour palettes. The two multi-excerpt GIFs cut directly from the first interval to the second. Export preserves the captured timing within each interval. No frame interpolation or additional speed-up was applied. Runtime pacing depends on simulator and rendering throughput.

## Recording a new run

Use the [pinned environment setup](../README.md#reproduction-commands). From `tgi_anymal/`, with `ISAACLAB_PY` set to the Isaac Lab interpreter, choose one command below. Use a local checkpoint from a completed run and a GPU with sufficient free memory. `nvidia-smi` shows the current GPU use.

```bash
ckpt=logs/rtx5060/ckpt_060000.pt
"$ISAACLAB_PY" scripts/play.py "$ckpt" 1 cuda:0
"$ISAACLAB_PY" scripts/play_terrain.py "$ckpt" 1 cuda:0 stepping_stones
"$ISAACLAB_PY" scripts/play_terrain.py "$ckpt" 1 cuda:0 pyramid_stairs
"$ISAACLAB_PY" scripts/play_terrain.py "$ckpt" 1 cuda:0 gap
"$ISAACLAB_PY" scripts/play_course.py "$ckpt" 1.0
"$ISAACLAB_PY" scripts/play_arena.py "$ckpt" 1.0
```

1. Open the Viser URL printed in the terminal, typically `http://localhost:8080`. Pause simulation in Viser or use Reset Episode if you need a clean start.
2. In Ubuntu GNOME, open the screen capture UI with **Print Screen**, select video recording, and set the region to the browser viewport. Resume the simulation or start the course and capture the run. For a course, retain the terminal's final waypoint and finish status separately.
3. Stop the recording and exit the playback script when finished. Label the export with its simulator, checkpoint, terrain, observed completion status, playback setting, and any crop or cuts.

The checked-in playback scripts launch Viser but do not expose a video output path. Isaac Lab's Viser backend can also create `.viser` scene recordings through `ViserVisualizerCfg.record_to_viser`. The public clips use pixel recordings, while scene files and downloaded third-party assets stay local.
