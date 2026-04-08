"""
Gaze-Cueing Experiment with Misty II Robot
Human-Robot Interaction Study
MODIFIED VERSION: L/T targets with B/H response keys
"""

from psychopy import visual, core, event, data, gui
from psychopy.hardware import keyboard
import random
import pandas as pd
from datetime import datetime
import requests
import json

# ==================== CONFIGURATION ====================

# Misty Robot settings
MISTY_IP = "192.168.1.33"
MISTY_URL = f"http://{MISTY_IP}/api"

# Image names on Misty - AGGIORNATE
# Eye gaze block (robot)
DIRECT_EYE_IMAGE = "robot_direct.jpg"
LEFT_EYE_IMAGE = "22.jpg"
RIGHT_EYE_IMAGE = "2.jpg"

# Arrow gaze block
DIRECT_ARROW_IMAGE = "arrow_d.png"
LEFT_ARROW_IMAGE = "arrow_left.jpg"
RIGHT_ARROW_IMAGE = "arrow_right.jpg"

# Timing parameters (in seconds)
FIXATION_DURATION_MIN = 0.5
FIXATION_DURATION_MAX = 1.0
ITI_DURATION = 2.5  # Fixed 2.5 seconds between trials

# ==================== MISTY CONTROL FUNCTIONS ====================

def display_image_on_misty(image_name):
    """
    Display an image on Misty's screen.
    """
    try:
        url = f"{MISTY_URL}/images/display"
        payload = {
            "FileName": image_name,
            "Layer": "DefaultImageLayer"
        }
        response = requests.post(url, json=payload, timeout=5)
        return response.status_code == 200
    except Exception as e:
        print(f"Error displaying image on Misty: {e}")
        return False

def clear_misty_screen():
    """
    Clear Misty's screen (display blank/default image).
    """
    try:
        url = f"{MISTY_URL}/images/display"
        payload = {
            "FileName": "e_DefaultContent.jpg",
            "Layer": "DefaultImageLayer"
        }
        response = requests.post(url, json=payload, timeout=5)
        return response.status_code == 200
    except Exception as e:
        print(f"Error clearing Misty screen: {e}")
        return False

# ==================== PARTICIPANT INFO ====================

expInfo = {
    'participant': '',
    'engagement': ['yes', 'no'],
    'session': '001'
}

dlg = gui.DlgFromDict(
    dictionary=expInfo, 
    title='Gaze-Cueing Experiment',
    order=['participant', 'engagement', 'session']
)

if not dlg.OK:
    core.quit()

# Determine block order (counterbalancing)
participant_num = int(expInfo['participant'])
if participant_num % 2 == 0:
    block_order = ['eyes', 'arrows']
else:
    block_order = ['arrows', 'eyes']

print(f"\nParticipant {expInfo['participant']}")
print(f"Block order: {block_order}")

# ==================== WINDOW SETUP ====================

# Main window (central screen with Misty - not used for targets)
# [removed] central window eliminated for 2-screen setup
# Left lateral monitor (screen 0 - sinistra) - SFONDO GRIGIO
win_left = visual.Window(
    size=[1920, 1080],
    fullscr=True,
    color='gray',  # MODIFICATO: grigio invece di bianco
    units='pix',
    screen=0  # Schermo a SINISTRA
)


# Alias center window to left screen for instructions/prompts
win = win_left
# Right lateral monitor (screen 1 - destra) - SFONDO GRIGIO
win_right = visual.Window(
    size=[1920, 1080],
    fullscr=True,
    color='gray',  # MODIFICATO: grigio invece di bianco
    units='pix',
    screen=1  # Schermo a DESTRA
)

# ==================== STIMULI ====================

# Fixation cross (appears at center before each trial)
fixation = visual.TextStim(
    win, 
    text='',  # removed '+' fixation per request; timing unchanged 
    color='black', 
    height=50,
    pos=(0, 0)
)

# Target (L or T symbols, appear left or right) - MODIFICATO
target_left_L = visual.TextStim(
    win_left,
    text='L',  # MODIFICATO: L invece di G
    color='black',
    height=100,
    pos=(0, 0)
)

target_left_T = visual.TextStim(
    win_left,
    text='T',  # MODIFICATO: T invece di F
    color='black',
    height=100,
    pos=(0, 0)
)

target_right_L = visual.TextStim(
    win_right,
    text='L',  # MODIFICATO: L invece di G
    color='black',
    height=100,
    pos=(0, 0)
)

target_right_T = visual.TextStim(
    win_right,
    text='T',  # MODIFICATO: T invece di F
    color='black',
    height=100,
    pos=(0, 0)
)

# Instructions - AGGIORNATE con nuovi target e tasti
instructions = visual.TextStim(
    win,
    text="Look at Misty.\n\nWhen a letter (L or T) appears on either side screen,\npress the corresponding KEY as quickly as possible.\n\nPress B when you see L, press H when you see T.\n\nPress SPACE to start.",
    color='black',
    height=30,
    wrapWidth=1200
)

# Block start message
def create_block_message(block_num):
    return visual.TextStim(
        win,
        text=f"Block {block_num} of 2\n\nPress SPACE to begin.",
        color='black',
        height=30
    )

# Questionnaire message
questionnaire_msg = visual.TextStim(
    win,
    text="Please complete the questionnaire now.\n\nPress SPACE when finished to continue.",
    color='black',
    height=30
)

# ==================== TRIAL GENERATION ====================

def generate_trials(n_trials=64):
    """
    Generate trial list with constrained randomization.
    Now includes target identity (L or T).
    """
    trials = []
    
    # Create base trials - 8 conditions × 8 repetitions = 64 trials
    for congruency in ['congruent', 'incongruent']:
        for target_side in ['left', 'right']:
            for target_identity in ['L', 'T']:  # MODIFICATO: L e T invece di G e F
                for _ in range(8):  # 8 repetitions per condition
                    trials.append({
                        'congruency': congruency,
                        'target_side': target_side,
                        'target_identity': target_identity
                    })
    
    # Randomize with constraints
    valid = False
    max_attempts = 1000
    attempt = 0
    
    while not valid and attempt < max_attempts:
        random.shuffle(trials)
        valid = True
        
        # Check max 3 consecutive same condition
        for i in range(len(trials) - 3):
            if all(trials[i+j]['congruency'] == trials[i]['congruency'] for j in range(4)):
                valid = False
                break
            if all(trials[i+j]['target_side'] == trials[i]['target_side'] for j in range(4)):
                valid = False
                break
            if all(trials[i+j]['target_identity'] == trials[i]['target_identity'] for j in range(4)):
                valid = False
                break
        
        attempt += 1
    
    if not valid:
        print(f"Warning: Could not satisfy all constraints after {max_attempts} attempts")
    
    # Add cue_direction
    for trial in trials:
        if trial['congruency'] == 'congruent':
            trial['cue_direction'] = trial['target_side']
        else:
            trial['cue_direction'] = 'right' if trial['target_side'] == 'left' else 'left'
    
    return trials

# ==================== TRIAL EXECUTION ====================

def run_trial(trial, block_type, kb):
    """
    Execute a single trial.
    CORRECT SEQUENCE:
    1. Baseline image (direct gaze) on Misty
    2. Fixation (500-1000ms) - then disappears
    3. Cue (on Misty) appears FIRST
    4. Wait 1 second (SOA - Stimulus Onset Asynchrony)
    5. Target (L or T) appears on lateral screen
    6. BOTH stay visible UNTIL correct key press (B or H)
    7. After response: everything disappears, return to baseline
    8. 2.5 seconds pause
    9. Next trial
    """
    
    # 1. BASELINE IMAGE (direct gaze)
    if block_type == 'eyes':
        baseline_image = DIRECT_EYE_IMAGE
    else:  # arrows
        baseline_image = DIRECT_ARROW_IMAGE
    
    display_image_on_misty(baseline_image)
    
    # 2. FIXATION (randomized 500-1000ms)
    fixation_duration = random.uniform(FIXATION_DURATION_MIN, FIXATION_DURATION_MAX)
    fixation.draw()
    win.flip()
    core.wait(fixation_duration)
    
    # Clear fixation (blank screen briefly)
    win.flip()
    
    # 3. CUE appears FIRST on Misty
    
    # Select cue image for Misty
    if block_type == 'eyes':
        if trial['cue_direction'] == 'left':
            image_name = LEFT_EYE_IMAGE
        else:
            image_name = RIGHT_EYE_IMAGE
    else:  # arrows
        if trial['cue_direction'] == 'left':
            image_name = LEFT_ARROW_IMAGE
        else:
            image_name = RIGHT_ARROW_IMAGE
    
    # Display cue on Misty
    display_image_on_misty(image_name)
    
    # 4. WAIT 1 SECOND (SOA between cue and target)
    core.wait(1.0)
    
    # 5. NOW display target on lateral monitor
    
    # Select target stimulus based on identity and side
    if trial['target_side'] == 'left':
        if trial['target_identity'] == 'L':
            target_stim = target_left_L
        else:
            target_stim = target_left_T
        target_window = win_left
    else:  # right
        if trial['target_identity'] == 'L':
            target_stim = target_right_L
        else:
            target_stim = target_right_T
        target_window = win_right
    
    # Display target on lateral monitor
    target_stim.draw()
    target_window.flip()
    
    # 6. WAIT FOR B or H KEY - cue and target STAY VISIBLE
    kb.clock.reset()
    kb.clearEvents()
    
    rt = None
    response = None
    correct = None
    
    # Determine correct response (based on target identity, NOT side)
    # L -> B, T -> H
    correct_key = 'b' if trial['target_identity'] == 'L' else 'h'
    
    # Wait indefinitely for B or H key (no timeout) - MODIFICATO
    keys = kb.waitKeys(keyList=['b', 'h', 'escape'], waitRelease=False)
    
    if keys:
        if keys[0].name == 'escape':
            display_image_on_misty(baseline_image)
            clear_misty_screen()
            win_left.close()
            win_right.close()
            win.close()
            core.quit()
        response = keys[0].name
        rt = keys[0].rt * 1000  # convert to ms
        correct = 1 if response == correct_key else 0
    
    # 5. AFTER RESPONSE: Clear everything and return to baseline
    win_left.flip()  # Clear left screen
    win_right.flip()  # Clear right screen
    
    display_image_on_misty(baseline_image)  # Return to baseline (direct gaze)
    
    # 6. ITI - 2.5 seconds pause
    core.wait(ITI_DURATION)
    
    return {
        'rt': rt,
        'response': response,
        'correct': correct,
        'correct_response': correct_key
    }

# ==================== MAIN EXPERIMENT ====================

# Initialize keyboard
kb = keyboard.Keyboard()

# Prepare data file
timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
data_filename = f"data/sub-{expInfo['participant']}_engagement-{expInfo['engagement']}_{timestamp}.csv"

all_data = []

# Initial instructions
instructions.draw()
win.flip()
kb.waitKeys(keyList=['space'])

# Loop through blocks
for block_num, block_type in enumerate(block_order, start=1):
    
    print(f"\n{'='*50}")
    print(f"BLOCK {block_num}: {block_type.upper()}")
    print(f"{'='*50}")
    
    # Block start message
    block_msg = create_block_message(block_num)
    block_msg.draw()
    win.flip()
    kb.waitKeys(keyList=['space'])
    
    # Generate trials for this block
    trials = generate_trials(n_trials=64)
    
    # Loop through trials
    for trial_num, trial in enumerate(trials, start=1):
        
        # Execute trial
        trial_result = run_trial(trial, block_type, kb)
        
        # Save trial data - COMPLETO con tutti i dati richiesti
        trial_data = {
            'participant': expInfo['participant'],
            'engagement': expInfo['engagement'],
            'session': expInfo['session'],
            'block': block_num,
            'block_type': block_type,
            'trial': trial_num,
            'congruency': trial['congruency'],
            'target_side': trial['target_side'],
            'target_identity': trial['target_identity'],  # L o T
            'cue_direction': trial['cue_direction'],
            'correct_response': trial_result['correct_response'],  # b o h
            'response': trial_result['response'],  # tasto premuto dal partecipante
            'correct': trial_result['correct'],  # 1 se corretto, 0 se errato
            'rt': trial_result['rt'],  # response time in millisecondi
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        all_data.append(trial_data)
        
        # Progress feedback
        if trial_num % 16 == 0:
            print(f"  Progress: {trial_num}/64 trials completed")
    
    # End of block
    print(f"Block {block_num} completed!")
    
    # Questionnaire message (except after last block)
    if block_num < len(block_order):
        questionnaire_msg.draw()
        win.flip()
        kb.waitKeys(keyList=['space'])

# ==================== SAVE DATA ====================

df = pd.DataFrame(all_data)
df.to_csv(data_filename, index=False)
print(f"\n{'='*50}")
print(f"Data saved to: {data_filename}")
print(f"{'='*50}\n")

# Final message
final_msg = visual.TextStim(
    win,
    text="Experiment completed!\n\nThank you for your participation.",
    color='black',
    height=40
)
final_msg.draw()
win.flip()
core.wait(3)

# Clean up
clear_misty_screen()
win_left.close()
win_right.close()
win.close()
