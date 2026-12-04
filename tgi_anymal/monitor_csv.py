import csv
import time
import math
from pathlib import Path
from torch.utils.tensorboard import SummaryWriter

writers = {}
last_steps = {}

groups = {
    "wm_loss": "WorldModel",
    "wm_err8": "WorldModel",
    "contact_acc": "WorldModel",
    "fpm_loss": "Perception",

    "pi_loss": "Actor",
    "pi_gradnorm": "Actor",
    "v_loss": "Critic",

    "imag_rew": "Imagination",
    "imag_survival": "Imagination",

    "sim_rew": "Simulation",
    "goal_dist": "Simulation",
    "ep_len": "Simulation",
    "ep_rew": "Simulation",
    "term_frac": "Simulation",

    "terrain_level": "Curriculum",

    "wall_h": "Performance",
    "sim_steps": "Performance",
    "it_per_s": "Performance",
    "lr": "Training",
}

try:
    while True:
        for path in Path("logs").glob("*/train_log.csv"):
            name = path.parent.name

            if name not in writers:
                writers[name] = SummaryWriter(
                    f"tb_logs/{name}"
                )
                last_steps[name] = -1
                print("Monitoring:", name, flush=True)

            with path.open() as f:
                for row in csv.DictReader(f):
                    try:
                        step = int(float(row["iteration"]))
                    except (ValueError, TypeError, KeyError):
                        continue

                    if step <= last_steps[name]:
                        continue

                    if any(v is None for v in row.values()):
                        continue

                    for key, group in groups.items():
                        try:
                            value = float(row[key])
                            if math.isfinite(value):
                                writers[name].add_scalar(
                                    f"{group}/{key}",
                                    value,
                                    step
                                )
                        except (ValueError, TypeError, KeyError):
                            pass

                    last_steps[name] = step

            writers[name].flush()

        time.sleep(5)
finally:
    for writer in writers.values():
        writer.close()
