# Interactive 2D

Procedural stick-figure interaction demo using Python and Pygame. Includes scripted character states, a stylized prop, bouncing ball, comic effects, keyboard/mouse interaction, and optional webcam hand/face tracking.

## Requirements
- Python 3.12 recommended
- Pygame 2.6.1+
- Optional webcam interaction: OpenCV and MediaPipe

## Windows PowerShell setup
```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python main.py
```

Minimal install without webcam features:
```powershell
python -m pip install pygame
python main.py
```

## Controls
- `ESC`: quit
- `R`: restart
- `C`: toggle webcam (requires OpenCV, MediaPipe and a working camera)
- `F`: trigger the comic face-event reaction for testing
- `SPACE` or left click after guarding: draw a harmless visual light streak
- Mouse drag before guarding: move the ball

## Sequence
1. Stick figure falls into the scene and becomes dizzy.
2. A stylized cartoon prop drops nearby.
3. Stars orbit the character's head.
4. Character moves into a pickup/guard pose.
5. The ball bounces and can be moved by hand tracking or mouse input.
6. Face detection triggers a comic screen crack and smoke puff; press F to test without a camera.

All weapon-like visuals are non-realistic props and effects. No real-world weapon operation or targeting is implemented.

## Tests
```powershell
python -m pip install pytest
python -m pytest -q
```

Do not commit `.venv/`, `__pycache__/`, local camera recordings, or machine-specific files. See `.gitignore`.
