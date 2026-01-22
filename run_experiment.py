from config.init_functions import load_config, init_window
from config.settings_ui import run_settings_ui
from src.experiment_controller import ExperimentController
from src.log_manager import LogManager
from src.stimulus_manager import StimulusManager
from src.trial_runner import Trial
from src.trigger_manager import TriggerManager
from src.utils.paths import project_path

if __name__ == "__main__":
    print(*[2, 4])
    settings = run_settings_ui()
    config = load_config(project_path("config"))

    win = init_window(window_config= config["window"], fullscr= settings["fullscr"])
    log_manager = LogManager(project_path("logs"), participant_id= settings["participant_id"], run_number= settings["run_number"])
    stimulus_manager = StimulusManager(project_path("stimuli"), win)
    trigger_manager = TriggerManager(settings["testing"])
    trial_runner = Trial(log_manager, stimulus_manager, trigger_manager, config["trial"], win)
    experiment = ExperimentController(trial_runner, log_manager, trigger_manager, config["block"], win)

    experiment.run_experiment()