# Virtual Mouse - Gesture-Based Control System

A sophisticated hand gesture recognition system that allows you to control your computer using hand movements captured through your webcam. Control your mouse, volume, brightness, and more using intuitive hand gestures.

## Features

- 🖱️ **Gesture-Based Mouse Control** - Move cursor, click, drag, and scroll using hand gestures
- 🎚️ **System Controls** - Adjust volume and brightness with pinch gestures
- 📸 **Screenshot Capture** - Take screenshots with gesture combinations
- 🪟 **Transparent Overlay UI** - Minimal, see-through interface that doesn't obstruct your work
- 🎯 **Real-Time Hand Tracking** - Powered by MediaPipe for accurate hand detection
- 👋 **Two-Hand Support** - Distinguish and use both left and right hands simultaneously

## Gesture Controls

### Mouse Controls
- 👆 **Index Finger** - Move cursor
- ✌️ **V Gesture** (Index + Middle) - Left click
- 👍 **Thumb Up** - Right click
- ✊ **Fist** - Drag (hold left button)
- ☝️☝️☝️ **Three Fingers** (Index + Middle + Ring) - Double click

### System Controls
- 🤏 **Right-Hand Pinch** - Scroll (vertical/horizontal)
- 🤏 **Left-Hand Pinch** - Adjust volume (vertical) or brightness (horizontal)
- 👌 **OK Gesture** (Pinch without movement) - Toggle mute
- 👌👌 **Both Hands OK** - Take screenshot

## Requirements

- Python 3.8 or higher
- Webcam
- Windows OS (for system controls like volume and brightness)

### Dependencies

```
opencv-python
mediapipe
pyautogui
PyQt6
pycaw
comtypes
screen-brightness-control
```

## Installation

1. **Clone or download this repository**
   ```bash
   git clone <https://github.com/chandanraj-03/camera-gesture-mouse>
   cd camera-gesture-mouse
   ```

2. **Install required packages**
   ```bash
   pip install opencv-python mediapipe pyautogui PyQt6 pycaw comtypes screen-brightness-control
   ```

3. **Run the application**
   ```bash
   python app.py
   ```

## Usage

1. Launch the application by running `python app.py`
2. A transparent overlay window will appear in the top-right corner
3. Click **"▶ Start Tracking"** to activate the camera
4. Position your hand(s) in front of the camera
5. Perform gestures to control your system
6. The status bar shows which gesture is currently detected
7. Click **"⏹ Stop"** to pause tracking
8. Drag the window by clicking and holding anywhere on it

## Project Structure

```
cv_mouse/
│
├── app.py                  # Main entry point
├── gestures.py            # Gesture enumerations and definitions
├── hand_recognition.py    # Hand detection and gesture classification
├── controller.py          # System control handlers
├── camera_thread.py       # Video capture and processing thread
├── ui.py                  # Overlay window UI
└── README.md             # This file
```

## Module Descriptions

- **app.py** - Application entry point that initializes and launches the UI
- **gestures.py** - Defines gesture types (Gest enum) and hand labels (HLabel enum)
- **hand_recognition.py** - Contains HandRecog class for detecting finger positions and classifying gestures
- **controller.py** - Handles all system interactions (mouse, volume, brightness, screenshots)
- **camera_thread.py** - QThread worker that processes camera frames and detects hands
- **ui.py** - OverlayWindow class with transparent UI and camera feed display

## Configuration

### Adjusting Transparency
The UI transparency can be modified in `ui.py`:
- Window background opacity: Line 152 (`QColor(15, 15, 25, 80)`)
- Camera feed opacity: Line 83 (`setOpacity(0.2)`)

### Gesture Sensitivity
Pinch threshold can be adjusted in `controller.py`:
- `pinch_threshold = 0.3` (Line 27) - Lower values = more sensitive

### Camera Resolution
Camera resolution can be changed in `camera_thread.py`:
- Lines 36-37: `CAP_PROP_FRAME_WIDTH` and `CAP_PROP_FRAME_HEIGHT`

## Troubleshooting

### Camera Not Detected
- Ensure your webcam is connected and not in use by another application
- Try changing the camera index in `camera_thread.py` line 30: `cv2.VideoCapture(0)` to `cv2.VideoCapture(1)`

### Gestures Not Detected
- Ensure adequate lighting
- Keep your hand within the camera frame
- Try adjusting the `min_detection_confidence` in `camera_thread.py` line 40

### System Controls Not Working
- Ensure you're running on Windows (volume/brightness controls are Windows-specific)
- Run with administrator privileges if needed

## Tips for Best Performance

- Use good lighting conditions
- Keep a plain background behind your hands
- Position your hand 30-60cm from the camera
- Make gestures clear and deliberate
- Wait for gesture stabilization (status indicator shows current gesture)

## Known Limitations

- Volume and brightness controls are Windows-specific
- Requires decent lighting for accurate hand detection
- May have reduced accuracy with complex backgrounds
- Some gestures require holding for 4-5 frames for stabilization

## Credits

Built with:
- [MediaPipe](https://mediapipe.dev/) - Hand tracking
- [OpenCV](https://opencv.org/) - Computer vision
- [PyAutoGUI](https://pyautogui.readthedocs.io/) - System automation
- [PyQt6](https://www.riverbankcomputing.com/software/pyqt/) - User interface
- [pycaw](https://github.com/AndreMiras/pycaw) - Audio control
- [screen-brightness-control](https://github.com/Crozzers/screen_brightness_control) - Brightness control

## License

This project is open source and available for educational and personal use.

## Contributing

Contributions, issues, and feature requests are welcome!

---

**Made with ❤️ by Chandan raj**
