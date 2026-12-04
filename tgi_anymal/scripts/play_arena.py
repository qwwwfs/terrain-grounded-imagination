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
speed = float(sys.argv[2]) if len(sys.argv) > 2 else 10.0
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

original = ec.isaac_terrains_cfg

def generate_course(difficulty, cfg):
    meshes = []
    rng = np.random.default_rng(7)

    def box(x0, x1, y0, y1, z0, z1):
        meshes.append(trimesh.creation.box(
            (x1-x0, y1-y0, z1-z0),
            trimesh.transformations.translation_matrix(
                ((x0+x1)/2, (y0+y1)/2, (z0+z1)/2)
            )
        ))

    # 起点
    box(0, 3, 1, 4, -0.5, 0)

    # 30cm翻墙
    box(3, 5, 1, 4, -0.5, 0.30)
    box(5, 6, 1, 4, -0.5, 0)

    # 梅花桩
    box(6, 9.2, 1, 4, -0.8, -0.65)

    for x in np.arange(6.32, 9.0, 0.64):
        for y in np.arange(1.32, 3.8, 0.64):
            h = rng.uniform(-0.03, 0.03)
            box(x-0.22, x+0.22,
                y-0.22, y+0.22, -0.65, h)

    # 沟壑
    box(9.2, 11, 1, 4, -0.5, 0)
    box(11.35, 17, 1, 4, -0.5, 0)

    # 转弯区域
    box(14, 18, 4, 5, -0.5, 0)

    # 崎岖地形
    for x in np.arange(14, 18, 0.5):
        for y in np.arange(5, 7, 0.5):
            box(x, x+0.5, y, y+0.5,
                -0.5, rng.uniform(-0.04, 0.10))

    # 第二个转弯
    box(14, 18, 7, 10, -0.5, 0)

    # 楼梯
    for i in range(4):
        x = 13.5-i*0.5
        box(x, x+0.5, 7, 10,
            -0.5, (i+1)*0.10)

    box(9, 12, 7, 10, -0.5, 0.40)

    # 用连续斜面连接平台
    ramp = trimesh.creation.box((3.0, 3.0, 0.15))
    angle = np.arctan2(0.20, 3.0)

    ramp.apply_transform(
        trimesh.transformations.rotation_matrix(
            -angle, [0, 1, 0]
        )
    )
    ramp.apply_translation((7.5, 8.5, 0.225))
    meshes.append(ramp)

    # 下台阶与终点
    box(4, 6, 7, 10, -0.5, 0.20)
    box(0, 4, 7, 10, -0.5, 0)

    return meshes, np.array([1.5, 2.5, 0.0])


def course_cfg(*args, **kwargs):
    cfg = original(*args, **kwargs)
    tile = cfg.sub_terrains["flat"].copy()
    tile.function = generate_course
    tile.proportion = 1.0

    cfg.sub_terrains = {"course": tile}
    cfg.num_rows = 1
    cfg.num_cols = 1
    cfg.size = (20.0, 10.0)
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


# 世界赛道坐标
route = [
    (4.5, 2.5),
    (6.0, 2.5),
    (8.0, 2.5),
    (10.2, 2.5),
    (12.8, 2.5),
    (16.0, 2.5),
    (16.0, 4.5),
    (16.0, 6.5),
    (16.0, 8.5),
    (14.0, 8.5),
    (11.0, 8.5),
    (8.0, 8.5),
    (5.0, 8.5),
    (2.0, 8.5),
]

waypoints = [
    (x-1.5, y-2.5)
    for x, y in route
]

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
            pos_now = sim.flat_state()[0, :3]
            dx = ox + gx - pos_now[0]
            dy = oy + gy - pos_now[1]
            sim.goal[0, 2] = torch.atan2(dy, dx)

            out = sim.step(run.act())
            step += 1
            if step % 50 == 0:
                print(
                    "POS:", sim.flat_state()[0, :3].tolist(),
                    "GOAL:", sim.goal[0].tolist(),
                    flush=True
                )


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
