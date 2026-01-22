import sys
import os
import json
import glob
import time as mytimer
import random
import math
import csv
from datetime import datetime
from psychopy import visual, event, core, monitors, parallel, gui
from PIL import Image  # For reading image dimensions

# Parameters for robust trigger detection (from functional_run.py)
sleepAfterTriggerRead = 0.0028  # ~2.8ms sleep between rapid trigger reads
nTriggerReads = 4              # number of quick consecutive reads per check

# ------------------------------------------------------------------------------------
# -------------------------- MONITOR CONFIGURATION ---------------------------------
# ------------------------------------------------------------------------------------
monitor_name = "MyMonitor"
my_monitor = monitors.Monitor(monitor_name)
my_monitor.setSizePix((1920, 1080))   # Resolution
my_monitor.setWidth(42.0)             # Width in cm
my_monitor.setDistance(57.0)          # Viewing distance in cm

# ------------------------------------------------------------------------------------
# ----------------------- EXPERIMENTAL INFORMATION ---------------------------------
# ------------------------------------------------------------------------------------
exp_info = {
    'Debug Mode': '',
    'Testing Mode': '',  
    'Participant Name': '',
    'Participant ID': '',
    'Run Number': '',
    'Image Folder': ''  
}
info_dialog = gui.DlgFromDict(dictionary=exp_info, title='Participant information')
if not info_dialog.OK:
    print('User cancel')
    core.quit()

print('Participant info:', exp_info)
debug_mode = exp_info['Debug Mode'].lower() == 'y'
testing = exp_info['Testing Mode'].lower() == 'y'  # Global test mode

subjname = exp_info['Participant ID']   # Participant ID
subjcode = exp_info['Participant Name']  # Participant Name
runnumber = exp_info['Run Number']

# ------------------------------------------------------------------------------------
# -------------------------- PSYCHOPY WINDOW ---------------------------------------
# ------------------------------------------------------------------------------------
win = visual.Window(
    size=(800, 600),
    monitor=my_monitor,
    units='deg',       
    fullscr=True,
    color="grey"
)

# ------------------------------------------------------------------------------------
# --------------------- INITIALIZE PARALLEL PORT (optional) --------------------------
# ------------------------------------------------------------------------------------
try:
    parallel.setPortAddress(0xE020)  # Example address (set only once)
except Exception as e:
    print(f"Parallel port not initialized: {e}")

# ------------------------------------------------------------------------------------
# ---------------------------- GLOBAL VARIABLES ------------------------------------
# ------------------------------------------------------------------------------------
experiment_data = {
    "participant": {
        "id": subjname,
        "name": subjcode
    },
    "run": runnumber,
    "debug_mode": debug_mode,
    "testing": testing,
    "monitor": {
        "name": monitor_name,
        "resolution": [1920, 1080],
        "width_cm": 42.0,
        "distance_cm": 57.0
    },
    "experiment_start": None,  # Set at the beginning of the experiment (ISO format)
    "experiment_end": None,
    "total_duration_sec": None,
    "blocks": []
}

json_filename = f"{subjname}{runnumber}.json"
csv_filename = f"{subjname}{runnumber}.csv"

global_trial_counter = 0

# Global buffer to ensure that all stimuli are used at least once
unused_stimuli = []  # Initialized at the beginning of the experiment

# New global variables to store the time of the very first trial trigger
first_trial_trigger = None
trigger_clock = core.Clock()    
trigger_counter = 0
first_tag_trigger = None 
# ------------------------------------------------------------------------------------
# ---------------------------- SAVE FUNCTIONS --------------------------------------
# ------------------------------------------------------------------------------------
def save_experiment_data_json():
    """Saves the hierarchically structured experiment data as JSON."""
    try:
        with open(json_filename, "w") as f:
            json.dump(experiment_data, f, indent=4)
        print(f"JSON saved as {json_filename}")
    except Exception as e:
        print("Error saving JSON:", e)

def save_experiment_data_csv():
    """
    Saves the experiment data as CSV. The data is flattened from the hierarchical structure,
    so that each row represents a trial.
    """
    fieldnames = [
    "participant_id", "participant_name", "run", "block_number", 
    "trial_number", "global_trial_number", "trial_type", "condition",
    "reaction_time", "trial_trigger_time", "s1_onset", "s2_onset", "isi", "iti",
    "button_press", "s1_filename", "s2_filename", "s1_category", "s2_category",
    "elapsed_since_previous", "target_trial_counter",
    "is_target", 
    "target_accuracy",  
    "timer",
    "tag"
    ]

    rows = []
    for block in experiment_data["blocks"]:
        for trial in block["trials"]:
            row = {
                "participant_id": experiment_data["participant"]["id"],
                "participant_name": experiment_data["participant"]["name"],
                "run": experiment_data["run"],
                "block_number": block["block_number"],
                "trial_number": trial["trial_number"],
                "global_trial_number": trial["global_trial_number"],
                "trial_type": trial["trial_type"],
                "condition": trial["condition"],
                "reaction_time": trial["reaction_time"],
                "trial_trigger_time": trial["trial_trigger_time"],
                "s1_onset": trial["s1_onset"],
                "s2_onset": trial["s2_onset"],
                "isi": trial["isi"],
                "iti": trial["iti"],
                "button_press": trial["button_press"],
                "s1_filename": trial["s1_filename"],
                "s2_filename": trial["s2_filename"],
                "s1_category": trial["s1_category"],
                "s2_category": trial["s2_category"],
                "elapsed_since_previous": trial["elapsed_since_previous"],
                "target_trial_counter": trial.get("target_trial_counter", ""),
                "is_target": trial.get("is_target", ""),
                "target_accuracy": trial.get("target_accuracy", ""),
                "timer": trial.get("timer", ""),
                "tag": trial.get("tag", "")
            }
            rows.append(row)
    try:
        with open(csv_filename, "w", newline="") as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)
        print(f"CSV saved as {csv_filename}")
    except Exception as e:
        print("Error saving CSV:", e)

def update_files():
    """Updates the JSON and CSV files"""
    save_experiment_data_json()
    save_experiment_data_csv()

# ------------------------------------------------------------------------------------
# ---------------------------- GENERAL FUNCTIONS -----------------------------------
# ------------------------------------------------------------------------------------
def cleanup():
    """Safely closes the experiment and frees resources."""
    win.close()
    core.quit()
    
def draw_text_center(txt, color=[1, 1, 1], pos=(0, 0), height=1.0):
    """Draws centered text."""
    temp_stim = visual.TextStim(win=win, text=txt, color=color, pos=pos, height=height)
    temp_stim.draw()

def custom_flip():
    """Calls win.flip() and optionally draws debug information if enabled."""
    if debug_mode:
        if current_trial_info:
            debug_info_stim.text = current_trial_info
            debug_info_stim.draw()
        if current_block_info:
            block_info_stim.text = current_block_info
            block_info_stim.draw()
    win.flip()

def wait_for_key(max_time):
    """Waits for a key press for up to max_time seconds."""
    start = core.getTime()
    while (core.getTime() - start) < max_time:
        keys = event.getKeys(timeStamped=True)
        if keys:
            key, t = keys[0]
            return (t - start) * 1000.0, True
        core.wait(0.01)
    return None, False

def wait_for_scanner():
    """
    Waits for scanner triggers.
    In test mode, the first 3 triggers are simulated every 1000ms.
    """
    global trigger_clock, trigger_counter, first_tag_trigger
    if testing:
        print("TEST MODE: Simulating first 3 scanner triggers every 1000ms.")
        trigger_clock.reset()
        trigger_counter = 0
        for _ in range(3):
            core.wait(1.0)
            trigger_counter += 1
            if first_tag_trigger is None:                
                first_tag_trigger = core.getTime()
            print(f"TEST TRIGGER {trigger_counter}")
            if debug_mode:
                draw_text_center("Waiting for scanner...", color=[1, 1, 1], height=1.2)
                draw_text_center(f"Waiting for triggers ({trigger_counter})", color=[1, 0, 0], pos=(0, -2))
                win.flip()
        print("First 3 triggers completed. Experiment starting...")
    else:
        TRs_to_wait = 3
        trigger_count = 0
        draw_text_center("Waiting for scanner...", color=[1, 1, 1], height=1.2)
        if debug_mode:
            draw_text_center(f"Waiting for triggers (0/{TRs_to_wait})", color=[1, 0, 0], pos=(0, -2), height=1.0)
        win.flip()
        try:
            last_state = 0
            while trigger_count < TRs_to_wait:
                # Rapidly read the trigger multiple times to avoid missing a pulse
                rep = 0
                triggered = False
                while rep < nTriggerReads:
                    if parallel.readPin(10) == 1:
                        triggered = True
                    # mytimer.sleep(sleepAfterTriggerRead)  # short delay ~2.8ms
                    rep += 1
                # Determine current state based on quick reads
                current_state = 1 if triggered else 0
                if current_state == 1 and last_state == 0:
                    trigger_count += 1
                    if first_tag_trigger is None:               
                        first_tag_trigger = core.getTime()
                    print(f"REAL TRIGGER {trigger_count}/{TRs_to_wait}")
                    if debug_mode:
                        draw_text_center("Waiting for scanner...", color=[1, 1, 1], height=1.2)
                        draw_text_center(f"Waiting for triggers ({trigger_counter})", color=[1, 0, 0], pos=(0, -2))
                        # update "Waiting for triggers ({trigger_count}/3)" on-screen text
                        win.flip()
                last_state = current_state
        except Exception as e:
            print(f"Parallel port error: {e}")
            draw_text_center("ERROR: Parallel port failed. Experiment aborted.", color=[1, 1, 1])
            win.flip()
            core.wait(5)
            update_files()
            cleanup()
    print("Experiment started!")

def wait_for_trial_trigger():
    """
    Waits for one of the first three scanner triggers (1st, 2nd, or 3rd).
    In test mode, a trigger is simulated every 1000ms.
    """
    global trigger_clock, trigger_counter, first_trial_trigger
    if testing:
        print("TEST MODE: Simulating first 3 scanner triggers every 1000ms.")
        trigger_clock.reset()
        trigger_counter = 0
        trigger_choice = random.choice([2, 3, 4])
        for _ in range(trigger_choice):
            core.wait(1.0)
            trigger_counter += 1
            print(f"TEST TRIGGER {trigger_counter} detected.")
        trigger_time = core.getTime()
        print(f"TEST TRIGGER {trigger_choice} detected at {trigger_time}")
    else:
        try:
            print("Waiting for trial trigger (scanner pulse)...")
            last_state = 0
            trigger_choice = random.choice([2, 3, 4]) 
            print('TR JITTER is :' + str(trigger_choice))
            trigger_count = 0
            while trigger_count < trigger_choice:
                rep = 0
                triggered = False
                while rep < nTriggerReads:
                    if parallel.readPin(10) == 1:
                        triggered = True
                    mytimer.sleep(sleepAfterTriggerRead)
                    rep += 1
                current_state = 1 if triggered else 0
                if current_state == 1 and last_state == 0:
                    trigger_count += 1
                    print(f"REAL TRIGGER {trigger_count}/{trigger_choice}")
                last_state = current_state
            trigger_time = core.getTime()
            print(f"Trial trigger {trigger_choice} detected at {trigger_time}")
        except Exception as e:
            print(f"Parallel port error: {e}")
            cleanup()
    # Set first_trial_trigger if not yet defined
    if first_trial_trigger is None:
        first_trial_trigger = trigger_time
    return trigger_time, trigger_choice

def get_category_from_filename(filename):
    """
    Extracts the category from the filename.
    Assumes the filename is in the format 'category_number.ext' (e.g., mum_1.jpg).
    """
    base = os.path.basename(filename)
    parts = base.split('_')
    if parts:
        return parts[0]
    else:
        return "unknown"
        
def check_for_quit():
    keys = event.getKeys()
    if 'q' in keys or 'escape' in keys:
        update_files()
        raise Exception("Experiment aborted by user (Q or ESC pressed)")
        
def check_target_response(keys, trial_start_time, is_target, fixation_still_rotated):
    rt = None
    button_press = 0
    response_correct = False
    fixation_state = 'keep'

    if keys:
        key, timestamp = keys[0]
        button_press = 1
        if key == 'space':
            print("Space press registered")
            rt = (timestamp - trial_start_time) * 1000.0
            if is_target and fixation_still_rotated:
                response_correct = True
                fixation_state = 'revert'
            else:
                response_correct = False  # wrong if fixation already reverted
        if key == 'q':
            update_files()
            raise Exception("Experiment aborted by user (Q or ESC pressed)")

    return button_press, response_correct, rt, fixation_state

# ------------------------------------------------------------------------------------
# ------------------------- LOAD STIMULI FILES -------------------------------------
# ------------------------------------------------------------------------------------
os.chdir(r"C:\Users\Martin\Desktop\Uni\Masterarbeit\Masterarbeit - Experiment-Script")
print(os.getcwd())
image_folder = exp_info['Image Folder'].strip().upper() # set folder
if image_folder not in ['F', 'UF']:
    print("Invalid input for image folder. Defaulting to 'F'.")
    image_folder = 'F'

pattern = os.path.join(image_folder, "*_*_*.*")
stimuli_files = glob.glob(pattern)
allowed_ext = (".jpg", ".jpeg", ".png", ".bmp", ".gif")
stimuli_files = [f for f in stimuli_files if f.lower().endswith(allowed_ext)]

# define: cue/ face AND franchise/ mock per cue/ face
pattern_c = os.path.join(image_folder, "*_c_*.*")
pattern_f = os.path.join(image_folder, "*_f_*.*")

cues = glob.glob(pattern_c)
faces = glob.glob(pattern_f)
real_label = ("poc", "im", "am", "hp")

real_cues = [f for f in cues if os.path.basename(f).lower().startswith(real_label)]
real_faces = [f for f in faces if os.path.basename(f).lower().startswith(real_label)]
mock_cues = [f for f in cues if os.path.basename(f).lower().startswith("mock")]
mock_faces = [f for f in faces if os.path.basename(f).lower().startswith("mock")]

if not stimuli_files:
    print(f"No stimuli found in folder '{image_folder}'!")
    cleanup()
random.shuffle(stimuli_files)
image_counter = 0
image_usage = {f: 0 for f in stimuli_files}

preloaded_images = {}
for f in stimuli_files:
    with Image.open(f) as img:
        orig_width, orig_height = img.size
    category = get_category_from_filename(f)
    preloaded_images[f] = {
        "category": category,
        "normal": visual.ImageStim(win=win, image=f),
    }

# ------------------------------------------------------------------------------------
# --------------------- STIMULUS SELECTION WITH USAGE LIMIT --------------------------
# ------------------------------------------------------------------------------------
def get_next_cue(previous_filename):
    global image_usage, real_cues, preloaded_images, unused_stimuli

    previous_category = preloaded_images[previous_filename]["category"]

    # Filter unused cues of a different category
    unused_cues = [
        f for f in unused_stimuli 
        if f in real_cues and preloaded_images[f]["category"] != previous_category
    ]
    if unused_cues:
        candidate = random.choice(unused_cues)
        unused_stimuli.remove(candidate)
        return candidate

    # Fallback: least-used cue from a different category
    candidates = [
        f for f in real_cues 
        if preloaded_images[f]["category"] != previous_category
    ]
    if not candidates:
        raise ValueError("No suitable real cue available from a different category.")

    min_usage = min(image_usage[img] for img in candidates)
    filtered = [img for img in candidates if image_usage[img] == min_usage]
    return random.choice(filtered)


def get_next_mock(previous_filename):
    global image_usage, mock_cues, preloaded_images, unused_stimuli

    previous_category = preloaded_images[previous_filename]["category"]

    # Filter unused mocks of a different category
    unused_cues = [
        f for f in unused_stimuli 
        if f in mock_cues and preloaded_images[f]["category"] != previous_category
    ]
    if unused_cues:
        candidate = random.choice(unused_cues)
        unused_stimuli.remove(candidate)
        return candidate

    # Fallback: least-used mock cue from a different category
    candidates = [
        f for f in mock_cues 
        if preloaded_images[f]["category"] != previous_category
    ]
    if not candidates:
        raise ValueError("No suitable mock cue available from a different category.")

    min_usage = min(image_usage[img] for img in candidates)
    filtered = [img for img in candidates if image_usage[img] == min_usage]
    return random.choice(filtered)
    

def get_coherent_stimulus(reference_filename):
    global image_usage, faces, preloaded_images, unused_stimuli
    reference_category = preloaded_images[reference_filename]["category"]
    unused_faces = [img for img in unused_stimuli if img in faces and preloaded_images[img]["category"] == reference_category]

    if unused_faces:
        candidate = random.choice(unused_faces)
        unused_stimuli.remove(candidate) 
        return candidate

    # Fall back: use least-used face of same category
    candidates_same_cat = [img for img in faces if preloaded_images[img]["category"] == reference_category]
    if not candidates_same_cat:
        raise ValueError("No suitable image available with same category.")

    min_usage = min(image_usage[img] for img in candidates_same_cat)
    candidates = [img for img in candidates_same_cat if image_usage[img] == min_usage]
    if not candidates:
        raise ValueError("No suitable image available that meets the usage conditions.")
    
    candidate = random.choice(candidates)
    return candidate

def get_incoherent_stimulus(reference_filename):
    global image_usage, faces, preloaded_images, unused_stimuli
    reference_category = preloaded_images[reference_filename]["category"]
    unused_faces = [img for img in unused_stimuli if img in faces and preloaded_images[img]["category"] != reference_category]

    if unused_faces:
        candidate = random.choice(unused_faces)
        unused_stimuli.remove(candidate) 
        return candidate

    # Fall back: use least-used face of same category
    candidates_same_cat = [img for img in faces if preloaded_images[img]["category"] != reference_category]
    if not candidates_same_cat:
        raise ValueError("No suitable image available with same category.")

    min_usage = min(image_usage[img] for img in candidates_same_cat)
    candidates = [img for img in candidates_same_cat if image_usage[img] == min_usage]
    if not candidates:
        raise ValueError("No suitable image available that meets the usage conditions.")
    
    candidate = random.choice(candidates)
    return candidate
    
def get_any_stimulus():
    global image_usage, faces, unused_stimuli
    unused_faces = [f for f in unused_stimuli if f in faces]
    if unused_faces:
        candidate = random.choice(unused_faces)
        unused_stimuli.remove(candidate)
        return candidate

    # If no unused, use least-used face from `faces`
    min_usage = min(image_usage[img] for img in faces)
    candidates = [img for img in faces if image_usage[img] == min_usage]
    if not candidates:
        raise ValueError("No suitable face image available.")
    return random.choice(candidates)

# ------------------------------------------------------------------------------------
# ---------------------- DEBUG AND BLOCK TEXT STIMS --------------------------------
# ------------------------------------------------------------------------------------
debug_info_stim = visual.TextStim(win=win, text='', color='red', pos=(0, 0), height=0.6)
block_info_stim = visual.TextStim(
    win=win,
    text='',
    color='green',
    pos=(-10, 7),
    height=0.6,
    anchorHoriz='left',
    anchorVert='top'
)

trial_counter = 0
current_trial_info = ""
current_block_info = None
trigger_clock = core.Clock()
trigger_counter = 0
previous_trial_onset = None

# ------------------------------------------------------------------------------------
# --------------------- INITIALIZE EXPERIMENT PARAMETERS ---------------------------
# ------------------------------------------------------------------------------------
blocknumber = 2  
trialsperblock = 30
n_trials = blocknumber * trialsperblock

start_block = 1
block_types = [1] * blocknumber
print("Block order:", block_types)

block_break_duration = 12  # 12 seconds break between blocks
stimtime = 0.25
maxresponsetime = 1
isi_values = [4, 4.25, 4.5, 4.75, 5] 
iti_delay = 0.25
if debug_mode: isi_values = [0.5]

# ------------------------------------------------------------------------------------
# --------------------------- MAIN EXPERIMENT --------------------------------------
# ------------------------------------------------------------------------------------
def main():
    global current_trial_info, current_block_info, trial_counter, previous_trial_onset, image_usage, global_trial_counter, unused_stimuli, image_counter, first_trial_trigger

    experiment_start_time = datetime.now()
    experiment_data["experiment_start"] = experiment_start_time.isoformat()

    unused_stimuli = list(stimuli_files)
    random.shuffle(unused_stimuli)
    prev_real_cue = None
    prev_mock_cue = None

    fixation = visual.TextStim(win=win, text="+", color="red", height=1.5)
    rotated_fixation = visual.TextStim(win=win, text="+", color="red", height=1.5, ori=45)

    draw_text_center("GET READY", color=[1, 1, 1], height=1.2)
    win.flip()
    core.wait(2)

    wait_for_scanner()
    fixation.draw()
    win.flip()
    core.wait(1)

    try:
        for block in range(blocknumber):
            current_block = block + 1
            block_type = block_types[block]
            block_name = "Alternation Block" if block_type == 1 else "Repetition Block"
            current_block_info = f"Block: {current_block} - {block_name}"

            block_data = {
                "block_number": current_block,
                "block_type": block_name,
                "trials": []
            }
            experiment_data["blocks"].append(block_data)
            
            n_coherent = int(0.40 * n_trials)
            n_incoherent = int(0.40 * n_trials)
            n_neutral = n_trials - n_coherent - n_incoherent
            trial_types = [1] * n_coherent + [2] * n_incoherent + [3] * n_neutral
            random.shuffle(trial_types)

            n_targets = int(0.1 * n_trials)  
            target_flags = [True] * n_targets + [False] * (n_trials - n_targets)
            random.shuffle(target_flags)

            isis = [random.choice(isi_values) for _ in range(trialsperblock)]
            itis = [0.05 for _ in range(trialsperblock)]

            if block_type == 1:
                target_configs = [
                    ("normal_then_target", "diff"),
                    ("target_then_normal", "diff"),
                    ("random", "diff"),
                    ("random", "same")
                ]
            random.shuffle(target_configs)
            
            
            for t in range(trialsperblock):
                trial_counter += 1
                global_trial_counter += 1
                trial_trigger_time, trial_trigger_choice = wait_for_trial_trigger()
                trial_tag = trial_trigger_time - first_tag_trigger
                elapsed_since_previous = (trial_trigger_time - previous_trial_onset) if previous_trial_onset else 0
                previous_trial_onset = trial_trigger_time

                trial_type = trial_types[t]
                is_target_trial = target_flags[t]
                event.clearEvents()

                # === Set filenames based on trial type ===
                if trial_type == 1:  # Coherent
                    s1_filename = get_next_cue(prev_real_cue) if prev_real_cue else get_next_cue(random.choice(real_cues))
                    s2_filename = get_coherent_stimulus(s1_filename)
                    prev_real_cue = s1_filename
                    trial_description = "coherent"

                elif trial_type == 2:  # Incoherent
                    s1_filename = get_next_cue(prev_real_cue) if prev_real_cue else get_next_cue(random.choice(real_cues))
                    s2_filename = get_incoherent_stimulus(s1_filename)
                    prev_real_cue = s1_filename

                    if s1_filename in real_cues and s2_filename in mock_faces:
                        trial_description = "incoherent_mock"
                    else:
                        trial_description = "incoherent"

                else:  # Neutral
                    s1_filename = get_next_mock(prev_mock_cue) if prev_mock_cue else get_next_mock(random.choice(mock_cues))
                    s2_filename = get_any_stimulus()
                    prev_mock_cue = s1_filename
                    trial_description = "neutral"

                    
                img1_stim = preloaded_images[s1_filename]["normal"]
                img2_stim = preloaded_images[s2_filename]["normal"]
                current_fixation = rotated_fixation if is_target_trial else fixation
                fixation_rotation_start_time = core.getTime() if is_target_trial else None

                rt, rt_isi, rt2 = None, None, None
                key_pressed = key_pressed2 = False
                response_correct = False
                button_press = 0

                # ---- TRIAL START ----
                start_trial = core.getTime()
                fixation_still_rotated = is_target_trial
                
                while (core.getTime() - start_trial) < random.choice([0.2, 0.3, 0.4, 0.5]):
                    current_fixation.draw()
                    custom_flip()
                    
                    fixation_rotated = (current_fixation == rotated_fixation)
                    if not key_pressed:
                        keys = event.getKeys(timeStamped=True)
                        if keys:
                            button_press, response_correct, rt, fixation_state = check_target_response(keys, start_s1, is_target_trial, fixation_still_rotated)
                            if fixation_state == 'revert':
                                current_fixation = fixation
                            if rt:
                                key_pressed = True
                
                # ---- STIMULUS 1 ----
                start_s1 = core.getTime()
                fixation_still_rotated = is_target_trial
                
                while (core.getTime() - start_s1) < stimtime:
                    img1_stim.draw()
                    current_fixation.draw()
                    custom_flip()
                    #check_for_quit()
                    fixation_rotated = (current_fixation == rotated_fixation)
                    if not key_pressed:
                        keys = event.getKeys(timeStamped=True)
                        if keys:
                            button_press, response_correct, rt, fixation_state = check_target_response(keys, start_s1, is_target_trial, fixation_still_rotated)
                            if fixation_state == 'revert':
                                current_fixation = fixation
                            if rt:
                                key_pressed = True


                # ---- ISI ----
                isi_start = core.getTime()
                
                while (core.getTime() - isi_start) < isis[t]:
                    current_fixation.draw()
                    win.flip()
                    fixation_rotated = (current_fixation == rotated_fixation)
                    if not key_pressed:
                        keys = event.getKeys(timeStamped=True)
                        if keys:
                            button_press, response_correct, rt_isi, fixation_state = check_target_response(keys, isi_start, is_target_trial, fixation_still_rotated)
                            if fixation_state == 'revert':
                                current_fixation = fixation
                            if rt_isi:
                                key_pressed = True
                    if fixation_rotation_start_time and (core.getTime() - fixation_rotation_start_time >= 1.0):
                        current_fixation = fixation
                        fixation_rotation_start_time = None
                        fixation_still_rotated = False

                # ---- STIMULUS 2 ----
                start_s2 = core.getTime()
                response_deadline = start_s2 + maxresponsetime
                while (core.getTime() - start_s2) < stimtime:
                    img2_stim.draw()
                    current_fixation.draw()
                    custom_flip()
                    fixation_rotated = (current_fixation == rotated_fixation)
                    #check_for_quit()
                    if not key_pressed2:
                        keys = event.getKeys(timeStamped=True)
                        if keys:
                            button_press, response_correct, rt2, fixation_state = check_target_response(keys, start_s2, is_target_trial, fixation_still_rotated)
                            if fixation_state == 'revert':
                                current_fixation = fixation
                            if rt2:
                                key_pressed2 = True

                # ---- ITI ----
                start_iti = core.getTime()
                while core.getTime() < response_deadline:
                    current_time = core.getTime()
                    fixation_rotated = (current_fixation == rotated_fixation)
                    
                    if (current_time - start_iti < iti_delay):
                        current_fixation.draw()
                    win.flip()
                    
                    if not key_pressed2:
                        keys = event.getKeys(timeStamped=True)
                        if keys:
                            button_press, response_correct, rt2, fixation_state = check_target_response(keys, start_iti, is_target_trial, fixation_still_rotated)
                            if fixation_state == 'revert':
                                current_fixation = fixation
                            if rt2:
                                key_pressed2 = True
                
                print(global_trial_counter)
                print("Target:", is_target_trial, "| Correct:", response_correct, "| Button Press:", button_press)

                
                #---- Logs ----
                final_rt = min(filter(None, [rt, rt_isi, rt2]), default=5000)
                button_press = 1 if (key_pressed or key_pressed2) else 0
                
                condition_str = "target" if is_target_trial else "normal"
                trial_timer = trial_trigger_time - first_trial_trigger
                
                # correct target response
                if button_press == 1:
                    if response_correct and is_target_trial: target_accuracy = "correct"
                    elif is_target_trial and not response_correct: target_accuracy = "missed"
                    elif not is_target_trial: target_accuracy = "incorrect"
                if button_press == 0:
                    if not is_target_trial: target_accuracy = "correct"
                    else: target_accuracy = "missed"
                print("Target accuracy: ", target_accuracy)

                    
                trial_result = {
                    "trial_number": t + 1,
                    "global_trial_number": global_trial_counter,
                    "trial_type": trial_type,
                    "condition": trial_description,
                    "reaction_time": final_rt,
                    "button_press": button_press,
                    "response_correct": response_correct,
                    "is_target": is_target_trial,
                    "target_accuracy": target_accuracy,
                    "trial_trigger_time": trial_trigger_time,
                    "s1_onset": start_s1,
                    "s2_onset": start_s2,
                    "isi": isis[t],
                    "iti": itis[t],
                    "s1_filename": s1_filename,
                    "s2_filename": s2_filename,
                    "s1_category": preloaded_images[s1_filename]["category"],
                    "s2_category": preloaded_images[s2_filename]["category"],
                    "elapsed_since_previous": elapsed_since_previous,
                    "is_target": condition_str,
                    "timer": trial_timer,
                    "tag": trial_tag
                }
                block_data["trials"].append(trial_result)

                image_usage[s1_filename] += 1
                if s1_filename != s2_filename:
                    image_usage[s2_filename] += 1

                if 'escape' in event.getKeys():
                    update_files()
                    raise Exception("Experiment aborted by user (ESC pressed)")

            if block < blocknumber - 1:
                draw_text_center("New Block", color=[1, 1, 1], height=1.2)
                win.flip()
                core.wait(block_break_duration)
                check_for_quit()

        draw_text_center("END OF THIS RUN", color=[1, 1, 1], height=1.2)
        win.flip()
        core.wait(3)
        experiment_end_time = datetime.now()
        experiment_data["experiment_end"] = experiment_end_time.isoformat()
        experiment_data["total_duration_sec"] = (experiment_end_time - experiment_start_time).total_seconds()
        print(f"Total block time was: {experiment_data['total_duration_sec'] / 60:.2f} minutes")
        update_files()

    except Exception as e:
        print("Experiment aborted due to an error:", e)
        update_files()
        raise e

    finally:
        cleanup()


if __name__ == "__main__":
    main()
