from dataclasses import dataclass, asdict

@dataclass
class TrialData:
    participant_id: str
    run_number: int
    
    block_number: int
    trial_number: int
    
    condition: str
    target: bool = False
    target_accuracy: bool = False

    s1_onset: float = None
    s2_onset: float = None
    s1_category: str = None
    s2_category: str = None


    def to_dict(self):
        return asdict(self)
