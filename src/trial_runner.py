from psychopy import core, event, visual
from .log_manager import LogManager
from .stimulus_manager import StimulusManager
from .trigger_manager import TriggerManager
from .data.trial_data import TrialData
from .enums.conditions import Condition
from .enums.trial_states import TrialState as State 
from .utils.input_handler import handle_input, Input
from .utils.presenter import show_fixation, show_stim
from .utils.safe_quit import safe_quit 
import random

class Trial:
    def __init__(self, log_manager: LogManager, stimulis_manager: StimulusManager, trigger_manager: TriggerManager, trial_config: dict, win):
        self.lm = log_manager
        self.sm = stimulis_manager
        self.tm = trigger_manager

        self.block = 0
        self.stim_duration = trial_config["stim_duration"]
        self.pre_stim_frange = trial_config["pre_stim_frange"]
        self.isi_irange = trial_config["isi_irange"]
        self.iti_irange = trial_config["iti_irange"]
        self.response_time = trial_config["response_time"]

        self.win = win
        self.fixation_config = trial_config["fixation"]
        self.fixation = visual.TextStim(win= win, text= self.fixation_config["text"], color= self.fixation_config["color"], height= self.fixation_config["height"])
        self.target_fixation = visual.TextStim(win= win, text= self.fixation_config["text"], color= self.fixation_config["color"], height= self.fixation_config["height"], ori= 45)

        self.trial_number = 0

    def run_trial(self, condition: Condition, target: bool = False):
        cue_stim, face_stim, stim_ids = self.sm.get_stimulus_pair(condition)

        self.trial_number += 1
        response = None
        s1_onset = None
        s2_onset = None

        trial_timer = core.Clock()
        pre_stim_dur = random.uniform(*self.pre_stim_frange)
        isi = random.uniform(*self.isi_irange)
        state_start = 0.0

        state = State.START

        while not state == State.FINISHED:
            now = trial_timer.getTime()
            fixation = self.target_fixation if trial_timer.getTime() <= self.response_time and target else self.fixation

            response = self.check_input(response, now)

            if state == State.START:
                show_fixation(fixation, self.win)
                state, state_start = self.transition_state(state, now, state_start, pre_stim_dur)

            elif state == State.CUE:
                s1_onset = self.tm.timestamp()
                show_stim(cue_stim, fixation, self.win)
                state, state_start = self.transition_state(state, now, state_start, self.stim_duration)

            elif state == State.ISI:
                show_fixation(fixation, self.win)
                state, state_start = self.transition_state(state, now, state_start, isi)

            elif state == State.FACE:
                s2_onset = self.tm.timestamp()
                show_stim(face_stim, fixation, self.win)
                state, state_start = self.transition_state(state, now, state_start, self.stim_duration)

            elif state == State.END:
                show_fixation(fixation, self.win)
                state, state_start = self.transition_state(state, now, state_start, self.stim_duration)

        target_accuracy = self.check_target_accuracy(target, response)
        print(f"Target is {target} | Response Time is {response if response is not None else 'None'} : Target detection {'ACCURATE' if target_accuracy else 'NOT ACCURATE'}")

        self.lm.append_trial(TrialData(
            participant_id= self.lm.participant_id,
            run_number= self.lm.run_number,
            block_number= self.block,
            trial_number= self.trial_number,
            condition= condition.value if not target else Condition.TARGET.value,
            target= target,
            target_accuracy= target_accuracy,
            s1_onset= s1_onset,
            s2_onset= s2_onset,
            s1_category= stim_ids["cue"],
            s2_category= stim_ids["face"],
        ))

    def transition_state(self, current_state: State, current_time: float, current_state_start: float, state_duration: float, ) -> State:
        state_order = [State.START, State.CUE, State.ISI, State.FACE, State.END, State.FINISHED]

        next_state_idx = 1
        for i, state in enumerate(state_order):
            if state == current_state:
                next_state_idx += i
        
        next_state = state_order[next_state_idx] 
        
        if current_time - current_state_start >= state_duration: 
            next_state_start = current_time
            return next_state, next_state_start
        
        else:
            return current_state, current_state_start

    def inter_trial_interval(self):
        iti = random.randint(*self.iti_irange)
        self.win.flip()
        self.tm.wait_for_triggers(iti)

    def check_input(self, response: float, now: float) -> float | None:
        user_input = handle_input(event.getKeys())
        
        match user_input:
            case Input.RESPONSE:
                if response is None: 
                    response = now
                    print(f"Response collected at {response}")
                    return response
                
            case Input.QUIT:
                        safe_quit(self.lm, self.win)
            
            case _:
                return response
        
    def check_target_accuracy(self, target: bool, response_timestamp: float | None) -> bool:        
        if target:
            return response_timestamp is not None and response_timestamp <= self.response_time
        else:
            return response_timestamp is None
