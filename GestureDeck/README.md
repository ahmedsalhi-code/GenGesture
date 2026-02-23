# GestureDeck 🖐️
**Vision-Based Desktop Control System — v1.0**

Control your desktop with natural hand gestures via a standard webcam.  
No special hardware. No GPU required. Just your hands.

---

## Features

| Gesture | Action |
|---|---|
| ☝️ Index finger | Move cursor |
| 🤏 Thumb + Index pinch | Left click |
| 🤏 Thumb + Middle pinch | Right click |
| 🤏 Double pinch | Double click |
| 🤏 Pinch + hold + move | Click & drag |
| ✌️ Two fingers up/down | Scroll |
| 🤏 Thumb + index spread/close | Zoom in / out |
| 🖐️ Open palm (hold 1s) | Enter / Confirm |
| ✊ Fist (hold 1s) | Escape / Cancel |
| 4️⃣ Four fingers swipe L/R | Alt+Tab window switch |
| 👍 Thumbs up | **Toggle control ON/OFF** |

---

## Requirements

- Python **3.10+**
- Webcam (720p or higher recommended)
- CPU: Intel i5 8th gen / AMD Ryzen 5 equivalent (no GPU needed)
- RAM: 4 GB minimum
- OS: Windows 10/11, macOS 12+, Ubuntu 20.04+

---

## Quick Start

### 1. Clone / extract the project
```bash
cd GestureDeck
```

### 2. Run the setup script

**macOS / Linux:**
```bash
bash setup.sh
source venv/bin/activate
```

**Windows:**
```bat
setup.bat
venv\Scripts\activate
```

### 3. Launch GestureDeck

```bash
# Terminal + camera overlay window
python main.py

# With live config panel (adjust sensitivity at runtime)
python launch_gui.py
```

---

## Command-Line Options

```
python main.py [OPTIONS]

  --camera INT        Camera device index          (default: 0)
  --width  INT        Capture width in pixels       (default: 640)
  --height INT        Capture height in pixels      (default: 480)
  --smoothing FLOAT   EMA alpha 0.05–0.95           (default: 0.2)
  --confidence FLOAT  Detection confidence 0–1      (default: 0.85)
  --no-gui            Run headless (no overlay)
  --debug             Show landmark indices
```

Example — use camera 1, smoother cursor:
```bash
python main.py --camera 1 --smoothing 0.1
```

---

## Project Structure

```
GestureDeck/
├── main.py                  # CLI entry point
├── launch_gui.py            # GUI control panel launcher
├── requirements.txt
├── setup.sh / setup.bat
├── gesturedeck/
│   ├── __init__.py
│   ├── app.py               # Main orchestration loop
│   ├── camera.py            # Module 1+2: Capture & pre-processing
│   ├── detector.py          # Module 3: MediaPipe hand detection
│   ├── classifier.py        # Module 4: Gesture classification
│   ├── controller.py        # Module 5: Desktop automation
│   └── config_gui.py        # Tkinter settings panel
└── tests/
    └── test_classifier.py   # pytest unit tests
```

---

## Running Tests

```bash
python -m pytest tests/ -v
```

---

## Architecture

```
Camera → Pre-process → MediaPipe → Gesture Classifier → Desktop Controller
                                        ↑
                              EMA Jitter Smoother
```

The **Gesture Classifier** uses purely geometric rules on MediaPipe's 21 hand landmarks — no ML training required, runs at 30+ FPS on CPU.

Cursor jitter is suppressed via Exponential Moving Average:

```
x̂ₜ = α · xₜ + (1 − α) · x̂ₜ₋₁
```

---

## Tuning Tips

| Issue | Fix |
|---|---|
| Cursor too jittery | Lower `--smoothing` (e.g. `0.1`) |
| Cursor too laggy | Raise `--smoothing` (e.g. `0.4`) |
| Pinches triggering too easily | Raise pinch threshold in GUI |
| Pinches not registering | Lower pinch threshold in GUI |
| Low FPS | Lower `--width 320 --height 240` |
| Detection fails | Improve lighting; face camera directly |

---

## Safety

- Control is **PAUSED by default** on launch — show 👍 to activate.
- A green border = active, grey border = paused.
- Move your hand out of frame to stop cursor control instantly.

---

## License

MIT License — free for personal and commercial use.
