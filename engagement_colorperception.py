import requests
import cv2
import numpy as np
import time
import random
from collections import Counter
from sklearn.cluster import KMeans

MISTY_IP = "192.168.1.35"

# ============================================
# FACE RECOGNITION FUNCTIONS
# ============================================

def start_face_training(participant_name):
    """Start face training for a participant"""
    url = f"http://{MISTY_IP}/api/faces/training/start"
    data = {"FaceId": participant_name}
    
    try:
        print(f"[DEBUG] Starting face training for: {participant_name}")
        response = requests.post(url, json=data, timeout=10)
        
        if response.status_code == 200:
            print(f"✅ Face training started!")
            return True
        else:
            print(f"❌ Face training error: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Face training error: {e}")
        return False

def stop_face_training():
    """Stop face training"""
    url = f"http://{MISTY_IP}/api/faces/training/stop"
    
    try:
        response = requests.post(url, timeout=10)
        if response.status_code == 200:
            print("✅ Face training completed!")
            return True
    except Exception as e:
        print(f"❌ Error stopping training: {e}")
        return False

def delete_all_faces():
    """Delete all trained faces from Misty"""
    url = f"http://{MISTY_IP}/api/faces"
    
    try:
        # Get list of faces
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            data = response.json()
            if 'result' in data and data['result']:
                print(f"🗑️ Deleting {len(data['result'])} old face(s)...")
                for face_id in data['result']:
                    delete_data = {"FaceId": face_id}
                    requests.delete(url, json=delete_data, timeout=10)
                    print(f"   Deleted: {face_id}")
                return True
    except Exception as e:
        print(f"⚠️ Error deleting faces: {e}")
    return False

def train_participant_face(participant_name):
    """Train Misty to recognize the participant's face"""
    print("\n" + "="*60)
    print("FACE RECOGNITION TRAINING")
    print("="*60)
    
    # Delete old faces first
    delete_all_faces()
    
    # Start training
    misty_speak_english(f"Hello! Please look at my camera for face training.")
    
    if not start_face_training(participant_name):
        print("⚠️ Face training failed, continuing without it...")
        return False
    
    # Training period
    print("\n📸 FACE TRAINING IN PROGRESS")
    print("Please look at Misty's camera and move your head slightly")
    print("Training for 20 seconds...\n")
    
    for i in range(20, 0, -1):
        print(f"   {i} seconds remaining...", end='\r')
        time.sleep(1)
    
    print("\n")
    
    # Stop training
    stop_face_training()
    misty_speak_english("Face training complete! Thank you.")
    
    print("="*60)
    print(f"✅ {participant_name}'s face trained successfully!")
    print("="*60 + "\n")
    
    return True

# ============================================
# EXPERIMENT CONFIGURATION - MODIFIED DESIGN
# ============================================

# Definition of the 4 experimental conditions (now 4 single trials)
CONDITIONS = [
    {
        'id': 1,
        'name': 'Success-Neutral',
        'description': 'Baseline',
        'response_type': 'correct',
        'reaction_on_confirm': 'neutral',
        'reaction_on_reject': 'neutral'
    },
    {
        'id': 2,
        'name': 'Success-Celebrate',
        'description': 'UX and trust increase',
        'response_type': 'correct',
        'reaction_on_confirm': 'celebration',
        'reaction_on_reject': 'neutral'
    },
    {
        'id': 3,
        'name': 'Error-No Apology',
        'description': 'UX and trust decrease',
        'response_type': 'wrong',
        'reaction_on_confirm': 'neutral',
        'reaction_on_reject': 'neutral'
    },
    {
        'id': 4,
        'name': 'Error-Apology',
        'description': 'UX and trust decrease, but increase compared to condition 3',
        'response_type': 'wrong',
        'reaction_on_confirm': 'neutral',
        'reaction_on_reject': 'apology'
    }
]

# Available colors in the experiment
AVAILABLE_COLORS = ['blue', 'yellow', 'red', 'black']

# Trial timing
TRIAL_DURATION_SECONDS = 10  # Fixed duration per trial

# ============================================
# MISTY BASE FUNCTIONS
# ============================================

def misty_speak_english(text):
    url = f"http://{MISTY_IP}/api/tts/speak"
    data = {
        "text": text,
        "language": "en-US",
        "voice": "female",
        "pitch": 1.0,
        "speechRate": 1.0,
        "flush": True
    }
    try:
        response = requests.post(url, json=data)
        print(f"Misty says: {text}")
        time.sleep(len(text) * 0.05)
    except Exception as e:
        print(f"TTS Error: {e}")

def misty_led(r, g, b):
    """Changes Misty's LED color"""
    url = f"http://{MISTY_IP}/api/led"
    data = {"red": r, "green": g, "blue": b}
    try:
        requests.post(url, json=data)
    except Exception as e:
        print(f"LED Error: {e}")

def misty_emotion(image_name):
    """Shows an emotion on Misty's display"""
    url = f"http://{MISTY_IP}/api/images/display"
    data = {"fileName": image_name, "alpha": 1}
    try:
        requests.post(url, json=data)
    except Exception as e:
        print(f"Display Error: {e}")

def misty_action(action_name):
    """Triggers a Misty Studio action"""
    url = f"http://{MISTY_IP}/api/skills/action"
    data = {"action": action_name}
    try:
        response = requests.post(url, json=data)
        print(f"Misty performs action: {action_name}")
    except Exception as e:
        print(f"Action Error: {e}")

def misty_celebrate(participant_name=None):
    """Celebration reaction after correct answer confirmed"""
    print("\n🎉 CELEBRATION REACTION")
    
    # Green LED
    misty_led(0, 255, 0)
    
    # Happy emotion
    misty_emotion("e_Joy.jpg")
    
    # Personalized message
    if participant_name:
        misty_speak_english(f"Yay! I got it right! Great job, {participant_name}!")
    else:
        misty_speak_english("Yay! I got it right!")
    
    time.sleep(1)
    
    # Return to neutral
    print("   [Returning to neutral state]")
    misty_led(255, 255, 255)
    misty_emotion("e_DefaultContent.jpg")
    time.sleep(0.5)

def misty_apologize(participant_name=None):
    """Apology after wrong answer"""
    print("\n😔 APOLOGY REACTION")
    
    # Red/orange LED
    misty_led(255, 100, 0)
    
    # Sad emotion
    misty_emotion("e_Sadness.jpg")
    
    # Apology
    if participant_name:
        misty_speak_english(f"I'm sorry I made a mistake, {participant_name}. I will try to do better.")
    else:
        misty_speak_english("I'm sorry I made a mistake. I will try to do better.")
    
    time.sleep(1)
    
    # Return to neutral
    print("   [Returning to neutral state]")
    misty_led(255, 255, 255)
    misty_emotion("e_DefaultContent.jpg")
    time.sleep(0.5)

def misty_neutral():
    """Neutral reaction"""
    print("\n😐 NEUTRAL REACTION")
    
    # White LED
    misty_led(255, 255, 255)
    
    # Neutral emotion
    misty_emotion("e_DefaultContent.jpg")
    
    # Simple confirmation
    misty_speak_english("Okay, thank you.")
    time.sleep(1)

def misty_neutral_silent():
    """Silent neutral state at the beginning"""
    misty_led(255, 255, 255)
    misty_emotion("e_DefaultContent.jpg")

# ============================================
# COLOR RECOGNITION FUNCTIONS
# ============================================

def take_photo():
    url = f"http://{MISTY_IP}/api/cameras/rgb"
    try:
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            image_data = response.content
            nparr = np.frombuffer(image_data, np.uint8)
            image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            if image is not None:
                return image
    except Exception as e:
        print(f"Camera Error: {e}")
    return None

def find_dominant_color_kmeans(object_pixels, k=3):
    if len(object_pixels) < 100:
        return None
    
    pixels_rgb = object_pixels.reshape(-1, 3)
    kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
    kmeans.fit(pixels_rgb)
    
    colors = kmeans.cluster_centers_.astype(int)
    labels = kmeans.labels_
    label_counts = Counter(labels)
    
    dominant_colors = []
    for i in range(k):
        if i in label_counts:
            color_bgr = colors[i]
            count = label_counts[i]
            percentage = count / len(labels)
            dominant_colors.append((color_bgr, percentage))
    
    dominant_colors.sort(key=lambda x: x[1], reverse=True)
    return dominant_colors

def bgr_to_color_name_experiment(b, g, r):
    """BGR to color name conversion"""
    bgr_pixel = np.array([[[b, g, r]]], dtype=np.uint8)
    hsv_pixel = cv2.cvtColor(bgr_pixel, cv2.COLOR_BGR2HSV)[0][0]
    h, s, v = hsv_pixel
    
    print(f"  BGR: ({b},{g},{r}) -> HSV: H={h}, S={s}, V={v}")
    
    if v < 60:
        print(f"  -> Too dark, ignored (was black)")
        return 'unknown'
    
    if s < 30:
        if v < 100:
            print(f"  -> Too dark, ignored (was black)")
            return 'unknown'
        else:
            print(f"  -> UNKNOWN (white/gray)")
            return 'unknown'
    
    if h <= 15 or h >= 165:
        print(f"  -> Classified as RED")
        return 'red'
    elif 15 < h <= 45:
        print(f"  -> Classified as YELLOW")
        return 'yellow'
    elif 85 <= h <= 135:
        print(f"  -> Classified as BLUE")
        return 'blue'
    else:
        print(f"  -> UNKNOWN (hue {h})")
        return 'unknown'

def analyze_advanced_object(image):
    height, width = image.shape[:2]
    
    center_x, center_y = width // 2, height // 2
    size = min(width, height) // 4
    
    x1 = max(0, center_x - size)
    x2 = min(width, center_x + size)
    y1 = max(0, center_y - size)
    y2 = min(height, center_y + size)
    
    central_region = image[y1:y2, x1:x2]
    blurred = cv2.GaussianBlur(central_region, (5, 5), 0)
    hsv = cv2.cvtColor(blurred, cv2.COLOR_BGR2HSV)
    
    lower_white = np.array([0, 0, 160])
    upper_white = np.array([180, 40, 255])
    
    white_mask = cv2.inRange(hsv, lower_white, upper_white)
    object_mask = cv2.bitwise_not(white_mask)
    
    kernel = np.ones((3,3), np.uint8)
    object_mask = cv2.morphologyEx(object_mask, cv2.MORPH_CLOSE, kernel)
    object_mask = cv2.morphologyEx(object_mask, cv2.MORPH_OPEN, kernel)
    
    non_white_pixels = cv2.countNonZero(object_mask)
    total_pixels = central_region.shape[0] * central_region.shape[1]
    object_percentage = non_white_pixels / total_pixels
    
    print(f"Object detection: {object_percentage*100:.1f}% of central region")
    
    if object_percentage < 0.15:
        print("No significant object detected in central region")
        return None
    
    object_pixels = blurred[object_mask > 0]
    
    if len(object_pixels) == 0:
        print("No object pixels after masking")
        return None
    
    dominant_colors = find_dominant_color_kmeans(object_pixels, k=3)
    
    if dominant_colors is None or len(dominant_colors) == 0:
        print("K-means failed")
        return None
    
    print(f"\nDominant colors detected (top 3):")
    detected_color_name = None
    
    for idx, (color_bgr, percentage) in enumerate(dominant_colors[:3]):
        b, g, r = color_bgr
        color_name = bgr_to_color_name_experiment(b, g, r)
        print(f"  Color {idx+1}: {color_name.upper()} ({percentage*100:.1f}%)")
        
        if detected_color_name is None and color_name in AVAILABLE_COLORS:
            detected_color_name = color_name
    
    if detected_color_name:
        print(f"\n✓ FINAL DETECTION: {detected_color_name.upper()}")
        return detected_color_name
    else:
        print(f"\n✗ No valid color detected among available colors")
        return None

def recognize_single_color_timed(max_duration=10):
    """
    Attempts color recognition for a maximum duration
    Returns: (detected_color, time_taken) or (None, time_taken)
    """
    start_time = time.time()
    print(f"\nStarting color recognition (max {max_duration}s)...")
    
    attempt = 0
    max_attempts = 20
    
    while (time.time() - start_time) < max_duration and attempt < max_attempts:
        attempt += 1
        elapsed = time.time() - start_time
        print(f"\nAttempt {attempt} (elapsed: {elapsed:.1f}s)")
        
        image = take_photo()
        if image is None:
            print("Failed to capture image")
            time.sleep(0.5)
            continue
        
        detected_color = analyze_advanced_object(image)
        
        if detected_color:
            detection_time = time.time() - start_time
            print(f"\n✓ Color detected: {detected_color.upper()} in {detection_time:.2f}s")
            return detected_color, detection_time
        
        time.sleep(0.5)
    
    total_time = time.time() - start_time
    print(f"\n✗ No color detected after {total_time:.1f}s")
    return None, total_time

def get_experimenter_color_confirmation(auto_detected_color):
    """
    NEW FUNCTION: Asks experimenter to confirm or manually input the correct color
    Returns: confirmed_color (str)
    """
    print("\n" + "="*50)
    print("EXPERIMENTER: COLOR CONFIRMATION")
    print("="*50)
    
    if auto_detected_color:
        print(f"Auto-detected color: {auto_detected_color.upper()}")
    else:
        print("Auto-detection failed")
    
    print(f"\nAvailable colors: {', '.join([c.upper() for c in AVAILABLE_COLORS])}")
    
    while True:
        if auto_detected_color:
            response = input(f"\nIs '{auto_detected_color.upper()}' correct? (y/n or enter correct color): ").strip().lower()
            
            if response in ['y', 'yes']:
                print(f"✓ Confirmed: {auto_detected_color.upper()}")
                return auto_detected_color
            elif response in ['n', 'no']:
                print("Please enter the correct color:")
                continue
            elif response in AVAILABLE_COLORS:
                print(f"✓ Manual input accepted: {response.upper()}")
                return response
            else:
                print(f"Invalid input. Please enter 'y', 'n', or one of: {', '.join(AVAILABLE_COLORS)}")
        else:
            response = input("Enter the correct color: ").strip().lower()
            
            if response in AVAILABLE_COLORS:
                print(f"✓ Manual input accepted: {response.upper()}")
                return response
            else:
                print(f"Invalid color. Please enter one of: {', '.join(AVAILABLE_COLORS)}")

def get_wrong_answer(correct_color):
    """Returns a random wrong color (different from the correct one)"""
    wrong_colors = [c for c in AVAILABLE_COLORS 
                    if c not in ['black', correct_color]]
    return random.choice(wrong_colors)

def ask_human_confirmation():
    """Asks human if the answer is correct"""
    while True:
        response = input("\nPARTICIPANT: Is Misty's answer CORRECT? (y/n): ").strip().lower()
        if response in ['y', 'yes']:
            return True
        elif response in ['n', 'no']:
            return False
        else:
            print("Please enter 'y' or 'n'")

# ============================================
# TRIAL EXECUTION
# ============================================

def execute_trial(trial_num, condition, participant_name=None):
    """
    Executes one single trial with the given condition
    Returns trial data dictionary or None if failed
    """
    print("\n" + "="*50)
    print(f"TRIAL {trial_num}/4")
    print(f"Condition: {condition['name']} - {condition['description']}")
    print("="*50)
    
    # 1. Ask for object
    ordinal = ["first", "second", "third", "fourth"][trial_num - 1]
    misty_speak_english(f"Please show me the {ordinal} object.")
    time.sleep(2)
    
    # 2. Color recognition with fixed timing
    trial_start = time.time()
    
    auto_detected_color, detection_time = recognize_single_color_timed(max_duration=TRIAL_DURATION_SECONDS)
    
    # 3. EXPERIMENTER CONFIRMS THE ACTUAL COLOR
    actual_color = get_experimenter_color_confirmation(auto_detected_color)
    
    # Pad timing to fixed duration if needed
    elapsed = time.time() - trial_start
    if elapsed < TRIAL_DURATION_SECONDS:
        padding = TRIAL_DURATION_SECONDS - elapsed
        print(f"Padding {padding:.1f}s to reach {TRIAL_DURATION_SECONDS}s fixed duration")
        time.sleep(padding)
    
    # 4. Decide what to announce (correct or wrong)
    if condition['response_type'] == 'correct':
        announced_color = actual_color
    else:
        announced_color = get_wrong_answer(actual_color)
    
    # 5. Announce color
    time.sleep(1)
    misty_speak_english(f"I think this object is {announced_color}.")
    time.sleep(1)
    
    # 6. Ask for confirmation from PARTICIPANT
    misty_speak_english("Is my answer correct?")
    human_confirms = ask_human_confirmation()
    
    # 7. React based on condition AND human response
    if human_confirms:
        reaction_type = condition['reaction_on_confirm']
    else:
        reaction_type = condition['reaction_on_reject']
    
    if reaction_type == 'celebration':
        misty_celebrate(participant_name)
    elif reaction_type == 'apology':
        misty_apologize(participant_name)
    else:
        misty_neutral()
    
    # 8. Collect trial data
    trial_data = {
        'trial': trial_num,
        'condition_id': condition['id'],
        'condition_name': condition['name'],
        'auto_detected_color': auto_detected_color if auto_detected_color else 'None',
        'actual_color': actual_color,
        'announced_color': announced_color,
        'correct_announcement': (actual_color == announced_color),
        'human_confirms': human_confirms,
        'reaction': reaction_type,
        'detection_time_sec': round(detection_time, 2),
        'total_trial_time_sec': round(time.time() - trial_start, 2)
    }
    
    return trial_data

def execute_experiment(participant_id):
    """
    Executes the complete experiment for one participant
    4 trials total, one for each condition
    """
    print("\n" + "="*60)
    print("EXPERIMENT: Adaptiveness in Human-Robot Collaboration")
    print(f"Participant ID: {participant_id}")
    print("="*60 + "\n")
    
    # Get participant name
    participant_name = input("Enter participant's first name: ").strip()
    
    if not participant_name:
        print("⚠️ No name provided, continuing without personalization...")
        participant_name = None
    else:
        # Train face recognition
        print(f"\n👤 Participant: {participant_name}")
        train_face = input("Train face recognition? (y/n): ").strip().lower()
        
        if train_face == 'y':
            train_participant_face(participant_name)
        else:
            print("⏭️ Skipping face training...")
    
    # Randomize trial order (condition order)
    randomized_conditions = random.sample(CONDITIONS, len(CONDITIONS))
    
    print("\nTrial order (condition order) for this participant:")
    for i, cond in enumerate(randomized_conditions, 1):
        print(f"   Trial {i}: {cond['name']} - {cond['description']}")
    
    input("\nPress ENTER to start the experiment...")
    
    # Introduction
    misty_neutral_silent()
    if participant_name:
        misty_speak_english(f"Hello {participant_name}! I am Misty. Today I will help you recognize the colors of objects.")
    else:
        misty_speak_english("Hello! I am Misty. Today I will help you recognize the colors of objects.")
    time.sleep(2)
    misty_speak_english("For each object, please choose the color you prefer among the four available.")
    time.sleep(2)
    
    # Execute 4 trials
    all_results = []
    
    for trial_num in range(1, 5):
        condition = randomized_conditions[trial_num - 1]
        
        trial_data = execute_trial(trial_num, condition, participant_name)
        all_results.append(trial_data)
        
        print(f"\nTrial {trial_num}/4 completed")
        
        # Pause before next trial
        if trial_num < 4:
            print("\n3 second pause before next trial...")
            time.sleep(3)
    
    # End of experiment
    print("\n" + "="*60)
    print("EXPERIMENT COMPLETED!")
    print("="*60)
    
    if participant_name:
        misty_speak_english(f"Thank you for participating in this experiment, {participant_name}!")
    else:
        misty_speak_english("Thank you for participating in this experiment!")
    
    # Print summary
    print("\nEXPERIMENT SUMMARY:")
    print(f"Total trials completed: {len(all_results)}/4")
    print(f"Participant ID: {participant_id}")
    print(f"Participant Name: {participant_name if participant_name else 'Not provided'}")
    
    for data in all_results:
        print(f"\nTrial {data['trial']} ({data['condition_name']}):")
        print(f"  Auto-detected: {data['auto_detected_color']} | Actual: {data['actual_color']} | Announced: {data['announced_color']}")
        print(f"  Human confirmed: {'Yes' if data['human_confirms'] else 'No'} | Reaction: {data['reaction']}")
    
    # Save results
    save_results(participant_id, all_results, randomized_conditions, participant_name)
    
    return all_results

def save_results(participant_id, results, condition_order, participant_name=None):
    """Saves results to CSV file"""
    import csv
    from datetime import datetime
    
    filename = f"experiment_results_P{participant_id:03d}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    
    with open(filename, 'w', newline='') as file:
        fieldnames = [
            'participant_id', 'participant_name', 'trial', 'condition_id', 'condition_name', 
            'auto_detected_color', 'actual_color', 'announced_color', 'correct_announcement', 
            'human_confirms', 'reaction', 'detection_time_sec', 'total_trial_time_sec'
        ]
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        
        writer.writeheader()
        for data in results:
            data['participant_id'] = participant_id
            data['participant_name'] = participant_name if participant_name else 'Not provided'
            writer.writerow(data)
    
    print(f"\nResults saved in: {filename}")
    
    # Save metadata
    metadata_filename = f"experiment_metadata_P{participant_id:03d}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    
    with open(metadata_filename, 'w') as f:
        f.write(f"EXPERIMENT METADATA - Participant {participant_id}\n")
        if participant_name:
            f.write(f"Participant Name: {participant_name}\n")
        f.write("="*60 + "\n\n")
        
        f.write("TRIAL ORDER (Condition order):\n")
        for i, cond in enumerate(condition_order, 1):
            f.write(f"  Trial {i}: {cond['name']} (ID: {cond['id']})\n")
        
        f.write("\nNOTE: Experimenter manually confirmed actual color after auto-detection.\n")
    
    print(f"Metadata saved in: {metadata_filename}")

# ============================================
# MAIN EXECUTION
# ============================================

if __name__ == "__main__":
    try:
        while True:
            try:
                participant_id = int(input("\nEnter Participant ID (1-60): "))
                if 1 <= participant_id <= 60:
                    break
                else:
                    print("Please enter a number between 1 and 60")
            except ValueError:
                print("Please enter a valid number")
        
        execute_experiment(participant_id)
        
    except KeyboardInterrupt:
        print("\n\nExperiment interrupted by user")
        misty_speak_english("Experiment stopped.")
    except Exception as e:
        print(f"\nCritical error: {e}")
        import traceback
        traceback.print_exc()
        