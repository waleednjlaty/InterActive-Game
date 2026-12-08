# Interactive 2D

The current stage contains only:
- A grey background with a black frame.
- One stick figure falling from above and stopping on the ground.
- A live webcam preview that opens automatically when the program starts.

There is no ball, weapon, shooting, hand control, face tracking, or other interaction in this stage.

## Windows setup

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python main.py
```

Press `ESC` to close the program. The webcam preview requires camera permission in Windows. If the wrong camera is selected, change `CAMERA_INDEX` in `config/settings.py`.
