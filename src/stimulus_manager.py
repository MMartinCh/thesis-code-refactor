import os
import re
import random
from psychopy import visual
from .enums.conditions import Condition

class StimulusManager:
    
    all_cues = [str]
    all_faces = [str]
    stimulus_usage = {str: int}

    def __init__(self, stim_dir: str, win: visual.Window):
        self.win = win
        self.stim_dir = stim_dir
        self.all_cues = [f for f in os.listdir(self.stim_dir) if re.match(r".*._c_.*\.jpg", f)]
        self.all_faces = [f for f in os.listdir(self.stim_dir) if re.match(r".*._f_.*\.jpg", f)]
        self.stimulus_usage = {stim : 0 for stim in self.all_cues + self.all_faces}
    
    def get_stimulus_pair(self, trial_type: Condition) -> list[visual.ImageStim]:
        real_identities = ["am", "im", "hp", "poc"]

        if not trial_type == Condition.NEUTRAL:
            stim_identity = random.choice(real_identities)
            real_identities.remove(stim_identity)
        
        match trial_type:
            case Condition.CONGRUENT:        
                cue_stim = self.get_stimulus("cue", stim_identity)
                face_stim = self.get_stimulus("face", stim_identity)

            case Condition.INCONGRUENT_REAL:
                cue_stim = self.get_stimulus("cue", stim_identity)
                face_stim = self.get_stimulus("face", random.choice(real_identities))

            case Condition.INCONGRUENT_FAKE:
                cue_stim = self.get_stimulus("cue", stim_identity)
                face_stim = self.get_stimulus("face", "mock")

            case Condition.NEUTRAL:
                cue_stim = self.get_stimulus("cue", "mock")
                face_stim = self.get_stimulus("face")

            case _:
                raise ValueError(f"INVALID CONDITION FOR GETTING STIMULUS PAIR: {trial_type}")

        cue_image = self.load_stimulus_image(cue_stim)
        face_image = self.load_stimulus_image(face_stim)
        stim_ids = {"cue": cue_stim, "face": face_stim}

        return [cue_image, face_image, stim_ids]
    
    def get_stimulus(self, stim_type : str, stim_identity: str = "all") -> str:
        match stim_type:
            case "cue":
                candidates = self.all_cues
            case "face":
                candidates = self.all_faces
            case _:
                raise ValueError(f"INVALID STIMULUS TYPE: {stim_type}")

        if not stim_identity == "all":
            candidates = [stim for stim in candidates if stim.startswith(stim_identity)]
            if len(candidates) == 0:
                raise Warning(f"NO CANDIDATES FOUND FOR STIMULUS IDENTITY {stim_identity}")

        min_usage = min(self.stimulus_usage[stim] for stim in candidates)
        candidates = [stim for stim in candidates if self.stimulus_usage[stim] == min_usage]

        random_stim = random.choice(candidates)
        self.stimulus_usage[random_stim] += 1

        return random_stim
    
    def load_stimulus_image(self, stim: str) -> visual.ImageStim:
        stimulus_image = visual.ImageStim(
            win= self.win,
            image= os.path.join(self.stim_dir, stim),
            size= (8,8)
        )

        return stimulus_image
    
    def get_stimulus_usage(self) -> dict[str: int]:
        return self.stimulus_usage