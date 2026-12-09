# Interactive 2D

Current playable prototype:
- Grey background with a black frame.
- Xiao Xiao-inspired stick figure falling and landing.
- An original stylized AKM side-view SVG sprite falls and comes to rest on the character's head.
- Webcam preview opens automatically.
- MediaPipe tracks the index fingertip (landmark 8). A green marker appears on the camera preview and the corresponding game-space position.
- Core physics and update loop remain in the main scene.

No enemies, levels, AI opponents, or challenge progression are included.

## Setup (Windows / Python 3.12)

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python main.py
```

Press `ESC` to close the program. Allow camera access in Windows. If the wrong camera is selected, change `CAMERA_INDEX` in `config/settings.py`.

## Asset note

`character/akm.svg` is an original vector game sprite, drawn for this project. Its silhouette follows the publicly documented side-profile features of an AKM (wooden stock and handguard, receiver, curved magazine, barrel and sights). It is not a copied third-party sprite.
