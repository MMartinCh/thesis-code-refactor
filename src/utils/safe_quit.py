from psychopy import core, visual
from ..log_manager import LogManager

def safe_quit(log_manager: LogManager, win: visual.Window) -> None:
    print("Experiment manually quit.")
    log_manager.log_to_csv()
    win.close()
    core.quit()