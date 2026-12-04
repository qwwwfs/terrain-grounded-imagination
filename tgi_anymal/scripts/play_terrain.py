import sys
import time
import torch

from tgi_anymal.env.sim import IsaacLocoSim, launch_app
from tgi_anymal.policy_io import load_policy_bundle

ck = sys.argv[1]
N = int(sys.argv[2]) if len(sys.argv) > 2 else 1
dev = sys.argv[3] if len(sys.argv) > 3 else "cuda:0"

# 启动可视化
from isaaclab.app import launch_simulation
from isaaclab.physics import PhysicsCfg
import tgi_anymal.env.sim as sim_module

sim_module._APP = launch_simulation(
    PhysicsCfg(),
    {
        "physics": "newton_mjwarp",
        "headless": False,
        "visualizer": ["viser"],
        "max_visible_envs": 16
    }
)
sim_module._APP.__enter__()
app = sim_module._APP

# 加载模型
b = load_policy_bundle(ck, dev)
a = b.args

# 读取训练时的地形配置
pk = {
    k: int(v)
    for k, v in (
        x.split(":")
        for x in a["parkour"].split(",") if x
    )
}

# 创建仿真环境




import tgi_anymal.env.env_cfg as ec

terrain_name = sys.argv[4] if len(sys.argv) > 4 else "climb_up"
original_terrains = ec.isaac_terrains_cfg

def single_terrain(*args, **kwargs):
    cfg = original_terrains(*args, **kwargs)

    tile = cfg.sub_terrains[terrain_name].copy()
    tile.proportion = 1.0

    cfg.sub_terrains = {terrain_name: tile}
    cfg.num_cols = 1

    print("Terrain:", terrain_name, flush=True)
    return cfg

ec.isaac_terrains_cfg = single_terrain

sim = IsaacLocoSim(
    N, dev,
    seed=7,
    stones_share=a["stepping_stones"],
    pit_step=a["pit_step"],
    parkour=pk,
    episode_s=a["episode_s"],
    goal_dist=tuple(a["goal_dist"])
)

# 创建策略执行器
run = b.make_runner(sim, noise=False)

# 保留原评估脚本的额外终止条件
def extra(S):
    c = run.mdp.min_clearance(S) < a["term_clear"]
    f = S[0][..., 2] < a["term_floor"]
    return c | f

sim.extra_termination = extra

print("PLAY START", flush=True)

# 仿真循环
try:
    with torch.inference_mode():
        while True:
            start = time.perf_counter()

            action = run.act()
            sim.step(action)

            x, y, z = sim.flat_state()[0, :3].tolist()

            sim.env.sim.set_camera_view(
                eye=(x-3, y+3, z+2),
                target=(x, y, z)
            )


            elapsed = time.perf_counter() - start
            time.sleep(max(0, sim.dt - elapsed))

except KeyboardInterrupt:
    print("PLAY STOP")

finally:
    sim.env.close()
