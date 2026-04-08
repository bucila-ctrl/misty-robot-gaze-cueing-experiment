# Misty II HRI Experiments

This repository contains Human-Robot Interaction (HRI) experiments built with the **Misty II robot**.

## Tasks

### 1. Gaze-Cueing Experiment
A PsychoPy-based reaction time task using Misty as a cueing agent.

- cue types: **eyes** and **arrows**
- target identities: **L** and **T**
- response keys:
  - `B` for `L`
  - `H` for `T`
- measures:
  - reaction time
  - response accuracy
  - cue congruency

#### How this is implemented in code
- cue type is defined by block:
- targets are presented on lateral monitors using PsychoPy:
- response mapping is coded as:
  - `L -> b`
  - `T -> h`
- trial data are saved to `.csv` with:
  - participant info
  - block type
  - congruency
  - target side
  - target identity
  - response
  - accuracy
  - reaction time

---

### 2. Adaptive Color Recognition Experiment
A Misty-based interaction task where the robot detects object colors and responds under different behavioral conditions.
- optional face training
- color recognition through Misty's camera
- four conditions:
  - Success-Neutral
  - Success-Celebrate
  - Error-No Apology
  - Error-Apology

#### Experimenter confirmation
The final object color is **not based only on Misty’s automatic detection**.
After Misty detects a color:
the detected result is shown in the terminal
the experimenter can confirm it or correct it manually
the confirmed value is saved as actual_color
Participant feedback and robot reaction
Misty announces a color using speech
the participant judges whether Misty’s answer is correct
the robot then reacts according to condition
