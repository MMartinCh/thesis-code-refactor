from pathlib import Path
from .data.trial_data import TrialData
import csv

class LogManager:
    def __init__(self, path: Path, participant_id: str = "TEST", run_number: int = 1):
        self.trial_logs = []
        self.output_dir = path
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.participant_id = participant_id
        self.run_number = run_number
        self.out_path = self.output_dir / f"{participant_id}{str(run_number)}.csv"

    def append_trial(self, trial_data: TrialData):
        trial_data_dict = trial_data.to_dict()
        self.trial_logs.append(trial_data_dict)

    def check_filepath(self, filepath: Path) -> Path:
        if not filepath.exists():
            return filepath
        
        else:
            suffix = 1 

            while True:
                alt_name = f"{self.participant_id}{str(suffix)}.csv"
                alt_path = self.output_dir / alt_name

                if not alt_path.exists():
                    filepath = alt_path
                    print(f"Log already exists. Saving as {alt_name}")
                    return filepath
                
                suffix += 1

    def log_to_csv(self):
        HEADERS = [
            "trial_number",
            "condition",
            "target",
            "target_accuracy",
            "s1_onset",
            "s2_onset",
            "s1_category",
            "s2_category",
        ]

        filepath = self.check_filepath(self.out_path)

        with filepath.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames= HEADERS)
            writer.writeheader()
            writer.writerows(self.trial_logs)

        print(f"Logs saved to path: {filepath}")
