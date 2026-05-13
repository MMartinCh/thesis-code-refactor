# Modular fMRI Experimental Framework: Predictive Coding

A high-precision Python framework designed for event-related fMRI studies to investigate predictive processing in the visual cortex. This system manages real-time stimulus delivery and participant inputs, hardware synchronization, and automated data logging within a modular, object-oriented architecture. 

## Technical Details
  * Object-Oriented Design: Developed with a decoupled architecture to separate experimental logic from hardware I/O, ensuring high maintainability and code reusability.
  * Real-Time Hardware Sync: Integrated trigger_manager for precise synchronization with fMRI scanner pulses.
  * Dynamic Configuration: Experimental parameters (timing, trial counts, condition shuffling etc.) are abstracted into an external JSON layer for easy configuration.
  * Automated Data Ingestion: Includes a regex-based stimulus management system that automatically categorizes assets based on standardized naming conventions.

## System Architecture
  * [ExperimentController](https://github.com/MMartinCh/thesis-code-refactor/blob/main/src/experiment_controller.py): Manages the global state machine and experimental flow.
  * [TrialRunner](https://github.com/MMartinCh/cue-face-experiment/blob/main/src/trial_runner.py): Handles the logic of individual trials and stimulus presentation.
  * [TriggerManager](https://github.com/MMartinCh/cue-face-experiment/blob/main/src/trigger_manager.py): Interfaces with external hardware for scanner synchronization.
  * [StimulusManager](https://github.com/MMartinCh/cue-face-experiment/blob/main/src/stimulus_manager.py): Automates asset detection and conditional mapping.
  * [LogManager](https://github.com/MMartinCh/cue-face-experiment/blob/main/src/log_manager.py): Generates structured, analysis-ready log files in real-time.

## Usage
To run the experiment with default settings, clone the repository and run the program from [run_experiment.py](https://github.com/MMartinCh/thesis-code-refactor/blob/main/run_experiment.py).

Stimulus files must follow a regex based naming scheme so they can be automatically detected and categorized by the script. Filenames encode stimulus type and condition using predefined prefixes (for details see [src/stimulus_manager.py](https://github.com/MMartinCh/thesis-code-refactor/blob/main/src/stimulus_manager.py).
For requirements see [requirements.txt](https://github.com/MMartinCh/thesis-code-refactor/blob/main/requirements.txt). 

## Research Background 
This software was developed as part of my Master's thesis, investigating cue-induced predictive processing in the face-selective cortex. The fMRI data collected from this experiment was analyzed using my [automated fMRI-pipeline](https://github.com/MMartinCh/fmri-pipeline). This repository serves for the purpose of version control, transparency and reusability. 


## License
[MIT © Moritz Martin](https://github.com/MMartinCh/thesis-code-refactor/blob/main/LICENSE)
