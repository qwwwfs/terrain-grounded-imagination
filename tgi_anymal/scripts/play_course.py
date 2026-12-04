import sys
import time
import numpy as np
import torch
import trimesh

from isaaclab.app import launch_simulation
from isaaclab.physics import PhysicsCfg

import tgi_anymal.env.sim as sm
import tgi_anymal.env.env_cfg as ec
from tgi_anymal.policy_io import load_policy_bundle

dev = "cuda:0"
speed = float(sys.argv[2]) if len(sys.argv) > 2 else 8.0
assert speed > 0
print("Playback speed:", speed, flush=True)

sm._APP = launch_simulation(
    PhysicsCfg(),
    {
        "physics": "newton_mjwarp",
        "headless": False,
        "visualizer": ["viser"],
        "max_visible_envs": 1,
    }
)
sm._APP.__enter__()


# 原版地形综合赛道
COURSE = [
    ("flat", 0),
    ("stepping_stones", 6),
    ("climb_up", 4),
    ("gap", 5),
    ("climb_down", 5),
    ("pit", 6),
    ("pit_step", 6),
    ("boxes", 6),
    ("pyramid_stairs", 7),
    ("pyramid_stairs_inv", 7),
    ("hf_pyramid_slope", 7),
    ("hf_pyramid_slope_inv", 7),
    ("random_rough", 7),
]

original = ec.isaac_terrains_cfg
course_info = {}

def course_cfg(*args, **kwargs):
    cfg = original(*args, **kwargs)

    subs = cfg.sub_terrains
    sx, sy = 6.0, 6.0
    course_info["tile_x"] = sx
    course_info["length"] = sx * len(COURSE)

    def generate_course(difficulty, tile_cfg):
        meshes = []

        for i, (name, level) in enumerate(COURSE):
            sub = subs[name].copy()
            sub.size = (sx, sy)

            # 使用实际等级区间的中点
            d = (level + 0.5) / 10.0

            # 拼接地图采用真实物理地板
            if name == "stepping_stones":
                sub.virtual_share = 0.0

            parts, origin = sub.function(d, sub)

            for mesh in parts:
                mesh.apply_translation(
                    (i * sx, 0.0, 0.0)
                )
                meshes.append(mesh)

            print(
                f"Terrain {i+1}: {name}, L{level}",
                flush=True
            )

        return meshes, np.array(
            [sx / 2, sy / 2, 0.0]
        )

    tile = subs["flat"].copy()
    tile.function = generate_course
    tile.proportion = 1.0

    cfg.sub_terrains = {"course": tile}
    cfg.num_rows = 1
    cfg.num_cols = 1
    cfg.size = (sx * len(COURSE), sy)
    cfg.border_width = 0.0

    return cfg

ec.isaac_terrains_cfg = course_cfg

# 固定初始朝向
original_env = sm.make_isaac_env_cfg

def make_env(*args, **kwargs):
    cfg = original_env(*args, **kwargs)
    pose = cfg.events.reset_base.params["pose_range"]
    pose["yaw"] = (0.0, 0.0)
    return cfg

sm.make_isaac_env_cfg = make_env

# 加载原作者策略
b = load_policy_bundle(sys.argv[1], dev)
a = b.args

sim = sm.IsaacLocoSim(
    1, dev,
    episode_s=600.0,
    pit_step=0.05,
    parkour={"climb_up": 1, "climb_down": 1, "gap": 1},
    sgs_spawns=1,
    sgs_dirs=1,
    push_interval_s=(1000.0, 1001.0)
)

run = b.make_runner(sim, noise=False)

def extra(S):
    return (
        (run.mdp.min_clearance(S) < a["term_clear"])
        | (S[0][..., 2] < a["term_floor"])
    )

sim.extra_termination = extra

# 地图出生点
origin = sim.env.scene.terrain.terrain_origins[0, 0]
ox, oy, oz = origin.tolist()

# 连续目标点，相对于赛道出生点

# 沿赛道中心线生成连续目标点
distance = course_info["tile_x"] * (len(COURSE) - 1)
segments = int(np.ceil(distance / 3.0))

waypoints = [
    (float(x), 0.0)
    for x in np.linspace(0, distance, segments + 1)[1:]
]

print("Course distance:", distance, flush=True)
print("Waypoints:", len(waypoints), flush=True)

idx = 0
segment_start = 0
step = 0

# 保持策略熟悉的8秒目标时间
original_command = sim.command

def command():
    cmd = original_command()
    remaining = max(
        0.0,
        8.0 - (step-segment_start)*sim.dt
    )
    cmd[:, 3] = remaining
    return cmd

sim.command = command

print("COURSE START", flush=True)

try:
    with torch.inference_mode():
        while idx < len(waypoints):
            start = time.perf_counter()

            gx, gy = waypoints[idx]

            sim.goal[0, 0] = ox + gx
            sim.goal[0, 1] = oy + gy
            sim.goal[0, 2] = 0.0

            out = sim.step(run.act())
            step += 1

            if bool(out["done"][0]):
                print("Episode terminated", flush=True)
                break

            pos = sim.flat_state()[0, :3]
            dist = (pos[:2] - sim.goal[0, :2]).norm()

            if dist.item() < 0.45:
                print("Waypoint reached:", idx+1, flush=True)
                idx += 1
                segment_start = step

            if (step-segment_start)*sim.dt > 8.0:
                print("Waypoint timeout:", idx+1, flush=True)
                break

            if step % 25 == 0:
                x, y, z = pos.tolist()
                sim.env.sim.set_camera_view(
                    eye=(x-3, y+3, z+2),
                    target=(x, y, z)
                )

            time.sleep(max(
                0, sim.dt/speed-(time.perf_counter()-start)
            ))

        if idx == len(waypoints):
            print("COURSE COMPLETE!", flush=True)

except KeyboardInterrupt:
    print("COURSE STOP")

finally:
    sim.env.close()
