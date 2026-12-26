# Air Canvas – Real-Time Virtual Drawing

A webcam-based drawing application that turns hand gestures into digital brush strokes using computer vision. Select colors, erase strokes, clear the canvas, and export drawings without touching the drawing surface.

## Features

- Real-time hand landmark detection with MediaPipe
- Gesture-controlled drawing and color selection
- Six pen colors, an eraser, and a clear-canvas tool
- Adjustable brush thickness, eraser size, and ink opacity
- Webcam start/stop controls and optional landmark visualization
- Drawing word prompts and PNG export
- Original, optional sound effects generated in code
- No external image or audio asset folders required

## Tech stack

| Technology | Purpose |
| --- | --- |
| Python | Application logic |
| OpenCV | Webcam capture, frame processing, and rendering |
| MediaPipe | Hand landmark detection |
| NumPy | Canvas arrays and numerical processing |
| Streamlit | Interactive local web interface |
| Pygame | Optional sound feedback |

## How it works

```mermaid
flowchart LR
    A[Webcam] --> B[Frame processing]
    B --> C[MediaPipe hand landmarks]
    C --> D[Gesture recognition]
    D --> E[Canvas and toolbar]
    E --> F[Streamlit interface]
```

## Installation

**Requirements:** Python 3.10 or 3.11 recommended, a webcam, and a local desktop environment. Python 3.11 is recommended for dependency compatibility.

Download and extract the project ZIP, then open a terminal in the Air-Canvas folder.

### Windows (PowerShell)

```powershell
py -3.11 -m venv .venv
.venv\Scripts\python.exe -m pip install --upgrade pip
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m streamlit run main.py
```

### macOS / Linux

```bash
python3.11 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run main.py
```

Open the local URL shown in your terminal (typically http://localhost:8501). Choose **Start webcam** and allow your operating system to access the camera.

## Gesture controls

| Gesture | Action |
| --- | --- |
| Index finger raised, other three fingers lowered | Draw with selected tool |
| Index and middle fingers raised, ring and little fingers lowered | Select a toolbar tool |
| Two fingers over Clear | Reset the drawing |
| Two fingers over Eraser, then index finger raised | Erase strokes |
| Lower fingers or remove hand | Stop drawing |

Keep your hand upright, in good lighting, within the camera frame. The thumb does not affect draw/select mode.

Use the sidebar to change the brush, get a drawing prompt, toggle optional sounds, or clear the canvas. Click **Save drawing as PNG** to save the artwork. Click **Stop webcam** before closing the app.

## Repository structure

```text
Air-Canvas/
├── main.py                # Streamlit interface and canvas renderer
├── trackingModule.py      # MediaPipe hand detector
├── canvas_logic.py        # Gesture and toolbar logic
├── requirements.txt      # Python dependencies
├── tests/
│   └── test_canvas_logic.py
├── .gitignore
└── README.md
```

## Tests

Run the unit tests from the project directory:

```bash
python -m unittest discover -s tests -v
```

The tests cover gesture classification, toolbar boundaries, canvas bounds, and smoothing. A real camera and installed dependencies are still needed for end-to-end use.

## Troubleshooting

- **Camera unavailable:** close other applications using the webcam, enable camera permissions, or change the camera index in the sidebar.
- **MediaPipe installation errors:** use a supported Python version (3.11 recommended) and a fresh virtual environment.
- **No sound:** enable sound effects in the sidebar. The app works silently if no audio device is available.
- **Remote deployment:** this implementation opens the webcam attached to the machine running Streamlit, not a remote visitor's browser camera. Run locally for best results.

## Attribution

This project is adapted from [Air-Canvas by Abhi Kakadiya](https://github.com/abhi-kakadiya/Air-Canvas). The supplied source was refactored to improve portability, simplify the interface, and add tests, PNG export, and safer webcam handling.

The original license was not included in the supplied files. Verify the upstream license and obtain any required permission before publicly redistributing the adapted source. Preserve any applicable notices and acknowledge original authorship.

## Future improvements

- Undo and redo
- More robust gesture recognition for rotated hands
- Shape drawing and recognition
- Browser-native camera support for remote deployment
