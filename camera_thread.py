import cv2
import mediapipe as mp
from google.protobuf.json_format import MessageToDict
from PyQt6.QtCore import QThread, pyqtSignal
from PyQt6.QtGui import QImage

from gestures import Gest, HLabel, gest_to_name
from hand_recognition import HandRecog
from controller import Controller

# MediaPipe setup
mp_drawing = mp.solutions.drawing_utils
mp_hands   = mp.solutions.hands


class CameraThread(QThread):
    frame_ready    = pyqtSignal(QImage)
    status_changed = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self._running = False

    def run(self):
        self._running = True
        handmajor = HandRecog(HLabel.MAJOR)
        handminor = HandRecog(HLabel.MINOR)

        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            self.status_changed.emit("❌  Camera not found")
            return

        cap.set(cv2.CAP_PROP_FRAME_WIDTH,  640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

        with mp_hands.Hands(
            max_num_hands=2,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5,
        ) as hands:
            while self._running and cap.isOpened():
                success, image = cap.read()
                if not success:
                    continue

                image = cv2.cvtColor(cv2.flip(image, 1), cv2.COLOR_BGR2RGB)
                image.flags.writeable = False
                results = hands.process(image)
                image.flags.writeable = True

                status = "No hand detected"

                if results.multi_hand_landmarks:
                    left, right = None, None
                    for idx in range(len(results.multi_hand_landmarks)):
                        try:
                            d = MessageToDict(results.multi_handedness[idx])
                            label = d['classification'][0]['label']
                            if label == 'Right':
                                right = results.multi_hand_landmarks[idx]
                            else:
                                left  = results.multi_hand_landmarks[idx]
                        except Exception:
                            pass

                    handmajor.update_hand_result(right)
                    handminor.update_hand_result(left)
                    handmajor.set_finger_state()
                    handminor.set_finger_state()

                    gest_minor = handminor.get_gesture()
                    gest_major = handmajor.get_gesture()

                    # 👌👌 Both hands pinch → screenshot
                    if (gest_minor == Gest.PINCH_MINOR
                            and gest_major == Gest.PINCH_MAJOR):
                        if Controller.screenshot_cooldown <= 0:
                            Controller.take_screenshot()
                            Controller.screenshot_cooldown = 30
                        status = "📸 Screenshot!"
                    elif gest_minor == Gest.PINCH_MINOR:
                        Controller.handle_controls(gest_minor,
                                                   handminor.hand_result)
                        status = f"[L] {gest_to_name(gest_minor)}"
                    else:
                        Controller.handle_controls(gest_major,
                                                   handmajor.hand_result)
                        status = f"[R] {gest_to_name(gest_major)}"

                    if Controller.screenshot_cooldown > 0:
                        Controller.screenshot_cooldown -= 1

                    # Draw landmarks
                    for hand_lm in results.multi_hand_landmarks:
                        mp_drawing.draw_landmarks(
                            image, hand_lm, mp_hands.HAND_CONNECTIONS
                        )
                else:
                    Controller.reset_pinch_flags()
                    Controller.prev_hand = None

                self.status_changed.emit(status)

                cv2.putText(
                    image, status, (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 80), 2,
                )

                h, w, ch = image.shape
                qt_img = QImage(image.data, w, h, ch * w, QImage.Format.Format_RGB888)
                self.frame_ready.emit(qt_img.copy())

        cap.release()

    def stop(self):
        """Stop the camera thread."""
        self._running = False
        self.wait()
