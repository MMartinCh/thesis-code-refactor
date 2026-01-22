from enum import Enum

class TrialState(Enum):
    START = "start"
    CUE = "cue"
    ISI = "isi"
    FACE = "face"
    END = "end"
    FINISHED = "finished" 
