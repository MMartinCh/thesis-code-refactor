from .enums.conditions import Condition
from .trial_runner import Trial
from .log_manager import LogManager
from .trigger_manager import TriggerManager
from .utils.presenter import show_text
from .utils.safe_quit import safe_quit
from psychopy import core, visual
import random

class ExperimentController():
    def __init__(self, trial_runner: Trial, log_manager: LogManager, trigger_manager: TriggerManager, block_config: dict, win: visual.Window):
        self.trial_runner = trial_runner
        self.lm = log_manager
        self.tm = trigger_manager
        self.win = win
        
        self.blocks_per_run = 1 #block_config["blocks_per_run"]
        self.trials_per_block = 5#block_config["trials_per_block"]
        self.trials_per_run = self.blocks_per_run * self.trials_per_block
        self.break_duration = block_config["break_duration"]

        self.condition_percentages = {
            Condition.CONGRUENT : block_config["congruent_percentage"],
            Condition.INCONGRUENT_REAL : block_config["incongruent_real_percentage"],
            Condition.INCONGRUENT_FAKE : block_config["incongruent_fake_percentage"],
            Condition.NEUTRAL : block_config["neutral_percentage"],
        }
            
        self.target_percentage = block_config["target_percentage"]

    def run_experiment(self):
        condition_order = self.shuffle_conditions()
        target_order = self.shuffle_target_trials()

        self.start_experiment()

        for block in range(self.blocks_per_run):
            self.trial_runner.block += 1

            for _ in range(self.trials_per_block):
                condition = condition_order.pop()
                target = target_order.pop()

                self.trial_runner.run_trial(condition, target)
                self.trial_runner.inter_trial_interval()

            if not block + 1 == self.blocks_per_run:
                self.block_break()

        self.end_experiment()

    def shuffle_conditions(self) -> list[Condition]:
        trials_per_run = self.trials_per_block * self.blocks_per_run

        condition_order = []

        for condition, percentage in self.condition_percentages.items():
            n_trials = int(trials_per_run * percentage)
            condition_order.extend([condition] * n_trials)

        random.shuffle(condition_order)
        return condition_order

    def shuffle_target_trials(self) -> list[bool]:
        target_order = []

        n_target = int(self.trials_per_run * self.target_percentage)
        target_order.extend([Condition.TARGET] * n_target)

        while len(target_order) < self.trials_per_run:
            target_order.append(False)

        random.shuffle(target_order)
        return target_order

    def block_break(self):
        show_text("New Block", self.win)
        core.wait(self.break_duration)

    def start_experiment(self):
        show_text("GET READY", self.win)
        core.wait(2)

        show_text("Waiting for scanner...", self.win)
        self.tm.wait_for_triggers(3)
        core.wait(1)

    def end_experiment(self):
        show_text("END OF THIS RUN", self.win)
        core.wait(3)
        safe_quit(self.lm, self.win)
        
        