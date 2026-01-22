from pathlib import Path
from psychopy import monitors, visual
import json

def load_config(project_path: Path) -> dict:
    config_path = project_path / "config.json"

    with open(config_path, "r", encoding="utf-8") as f:
        config = json.load(f)

    return config

    
def init_window(window_config: dict, fullscr) -> visual.Window:
    mon_cfg = window_config["monitor"]

    mon_name = mon_cfg["monitor_name"]
    mon_size = mon_cfg["monitor_size"]
    mon_width = mon_cfg["monitor_width"]
    mon_distance = mon_cfg["monitor_distance"]

    exp_monitor = monitors.Monitor(
        name = mon_name,
        width= mon_width,
        distance= mon_distance,
        )
    
    exp_monitor.setSizePix(mon_size)
    
    window = visual.Window(
        size = window_config["size"],
        units= window_config["units"],
        color= window_config["color"],
        fullscr= fullscr,
        monitor= exp_monitor
        )
    
    return window

def init_classes() -> list:
    pass