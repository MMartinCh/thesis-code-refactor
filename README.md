# Experiment script: Predictive coding effects of context cues on face recognition 

Script for an fMRI experiment on visual cue-induced effects on face processing, following predictive coding theory.
Manages configuration, stimulus randomization, timing and display, response detection and result loggin according to the experimental paradigm. The codebase follows a
modular, object-oriented design to support clarity and reusability.

Developed as part of my Master's thesis in cognitive psychology and cognitive neuroscience. This repo serves for version control and reproducibility. 

## Usage
To run the experiment with default settings, pull the repo and run the program with [run_experiment.py](https://github.com/MMartinCh/thesis-code-refactor/blob/main/run_experiment.py).

With some adjustment other experimental paradigms in an fMRI setting may be run. Logic for [trigger timing](https://github.com/MMartinCh/thesis-code-refactor/blob/main/src/trigger_manager.py), [stimulus management](https://github.com/MMartinCh/thesis-code-refactor/blob/main/src/stimulus_manager.py), [running trials](https://github.com/MMartinCh/thesis-code-refactor/blob/main/src/trial_runner.py), [experiment orchestration and trial shuffling](https://github.com/MMartinCh/thesis-code-refactor/blob/main/src/experiment_controller.py) and [logs](https://github.com/MMartinCh/thesis-code-refactor/blob/main/src/log_manager.py) is implemented in customizable modules. Experiment parameters can be adjusted in [config](https://github.com/MMartinCh/thesis-code-refactor/blob/main/config/config.json).

Stimulus files must follow a fixed naming scheme so they can be automatically detected and categorized by the script. Filenames encode stimulus type and condition using predefined prefixes (for details see [src/stimulus_manager.py](https://github.com/MMartinCh/thesis-code-refactor/blob/main/src/stimulus_manager.py).
For requirements see [requirements.txt](https://github.com/MMartinCh/thesis-code-refactor/blob/main/requirements.txt). 

## License
[MIT © Moritz Martin](https://github.com/MMartinCh/thesis-code-refactor/blob/main/LICENSE)
