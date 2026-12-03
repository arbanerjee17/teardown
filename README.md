# teardown
# Gesture-Controlled Virtual Teardown

<img width="1056" height="839" alt="Screenshot (232)" src="https://github.com/user-attachments/assets/4a34228a-8121-4315-8773-2010d6bf419a" />

Take apart an electronic gadget on screen using only hand gestures and a webcam.
Pinch and pull your hands apart to explode a phone or an ESP32 dev board into layers,
grab individual parts, and point at a part to see what it does.

## Features
- Real-time hand tracking with MediaPipe (21 landmarks per hand)
- Two-hand pinch to explode, one-hand pinch to grab and move parts
- Point at a part to see its name and function
- Fist to reassemble
- Two gadgets: phone and ESP32 DevKit (press 1 or 2 to switch)

## Gestures
| Gesture | Action |
|---|---|
| Pinch with both hands, move apart or together | Explode and reassemble |
| Pinch with one hand on a part | Grab and move it |
| Point with the index finger | Show part name and info |
| Fist | Reset everything |

## Setup
Requires **Python 3.10, 3.11 or 3.12** (MediaPipe 0.10.14 does not support newer versions).

```bash
git clone https://github.com/<your-username>/gesture-teardown.git
cd gesture-teardown
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

Press `Esc` to quit, `1` for the phone, `2` for the ESP32.

## Project structure
```
main.py          app loop, gestures to actions
hand_tracker.py  MediaPipe wrapper
gestures.py      pinch, fist, hand-size scaling
teardown.py      Part class, layer loading, gadget definitions
assets/          transparent PNG layers per gadget
```

## Adding a gadget
1. Make transparent PNG layers of the same canvas size and put them in `assets/<gadget>/`.
2. Add an entry in `GADGETS` in `teardown.py` (file name, label, info, explode direction).
3. Add a key in `GADGET_KEYS` in `main.py`.

## Built with
Python, OpenCV, MediaPipe, NumPy

## Author
Aparup, Associate, IIMCIP-TIC
