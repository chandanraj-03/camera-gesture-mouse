import os
import math
import pyautogui
from datetime import datetime

pyautogui.FAILSAFE = False
from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
import screen_brightness_control as sbcontrol

from gestures import Gest


class Controller:
    
    tx_old              = 0
    ty_old              = 0
    flag                = False
    grabflag            = False
    pinchmajorflag      = False
    pinchminorflag      = False
    pinchstartxcoord    = None
    pinchstartycoord    = None
    pinchdirectionflag  = None
    prevpinchlv         = 0
    pinchlv             = 0
    framecount          = 0
    prev_hand           = None
    pinch_threshold     = 0.3
    pinch_major_moved   = False   
    pinch_minor_moved   = False
    screenshot_cooldown = 0    

    @staticmethod
    def getpinchylv(hand_result) -> float:
        return round((Controller.pinchstartycoord - hand_result.landmark[8].y) * 10, 1)

    @staticmethod
    def getpinchxlv(hand_result) -> float:
        return round((hand_result.landmark[8].x - Controller.pinchstartxcoord) * 10, 1)

    
    @staticmethod
    def changesystembrightness():
        try:
            raw     = sbcontrol.get_brightness()
            current = (raw[0] if isinstance(raw, list) else raw) / 100.0
            current = max(0.0, min(1.0, current + Controller.pinchlv / 50.0))
            sbcontrol.set_brightness(int(100 * current))
        except Exception as e:
            print(f"[Brightness] {e}")

    @staticmethod
    def changesystemvolume():
        try:
            devices   = AudioUtilities.GetSpeakers()
            interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
            volume    = cast(interface, POINTER(IAudioEndpointVolume))
            level     = volume.GetMasterVolumeLevelScalar()
            level     = max(0.0, min(1.0, level + Controller.pinchlv / 50.0))
            volume.SetMasterVolumeLevelScalar(level, None)
        except Exception as e:
            print(f"[Volume] {e}")

    @staticmethod
    def mute_system():
        try:
            devices   = AudioUtilities.GetSpeakers()
            interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
            volume    = cast(interface, POINTER(IAudioEndpointVolume))
            is_muted  = volume.GetMute()
            volume.SetMute(not is_muted, None)
            print(f"[Mute] {'Unmuted' if is_muted else 'Muted'}")
        except Exception as e:
            print(f"[Mute] {e}")

    @staticmethod
    def take_screenshot():
        try:
            pictures = os.path.join(os.path.expanduser("~"), "Pictures")
            os.makedirs(pictures, exist_ok=True)
            path = os.path.join(
                pictures,
                f"gesture_screenshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png",
            )
            pyautogui.screenshot(path)
            print(f"[Screenshot] Saved to {path}")
        except Exception as e:
            print(f"[Screenshot] {e}")

    @staticmethod
    def scrollVertical():
        pyautogui.scroll(3 if Controller.pinchlv > 0.0 else -3)

    @staticmethod
    def scrollHorizontal():
        pyautogui.keyDown('shift')
        pyautogui.scroll(-3 if Controller.pinchlv > 0.0 else 3)
        pyautogui.keyUp('shift')

    # ── Cursor position ──────────────────────────────────────────────────────

    @staticmethod
    def get_position(hand_result):
        """Calculate smooth cursor position from hand landmark."""
        lm       = hand_result.landmark[9]
        sx, sy   = pyautogui.size()
        x_old, y_old = pyautogui.position()
        x = int(lm.x * sx)
        y = int(lm.y * sy)

        if Controller.prev_hand is None:
            Controller.prev_hand = (x, y)

        dx = x - Controller.prev_hand[0]
        dy = y - Controller.prev_hand[1]
        distsq = dx*dx + dy*dy
        Controller.prev_hand = [x, y]

        if distsq <= 25:
            ratio = 0
        elif distsq <= 900:
            ratio = 0.07 * math.sqrt(distsq)
        else:
            ratio = 2.1

        return x_old + dx * ratio, y_old + dy * ratio

    # ── Pinch control ────────────────────────────────────────────────────────

    @staticmethod
    def pinch_control_init(hand_result):
        Controller.pinchstartxcoord = hand_result.landmark[8].x
        Controller.pinchstartycoord = hand_result.landmark[8].y
        Controller.pinchlv      = 0
        Controller.prevpinchlv  = 0
        Controller.framecount   = 0

    @staticmethod
    def pinch_control(hand_result, controlHorizontal, controlVertical,
                      hand_type='major'):
        lvx = Controller.getpinchxlv(hand_result)
        lvy = Controller.getpinchylv(hand_result)

        def _mark_moved():
            if hand_type == 'major':
                Controller.pinch_major_moved = True
            else:
                Controller.pinch_minor_moved = True

        if abs(lvy) > abs(lvx) and abs(lvy) > Controller.pinch_threshold:
            Controller.pinchdirectionflag = False
            if abs(Controller.prevpinchlv - lvy) >= Controller.pinch_threshold:
                Controller.prevpinchlv = lvy
                Controller.pinchlv     = lvy
                controlVertical()
                _mark_moved()
            else:
                Controller.framecount += 1
                if Controller.framecount >= 3:
                    Controller.framecount = 0
                    Controller.pinchlv    = lvy
                    controlVertical()
                    _mark_moved()

        elif abs(lvx) > Controller.pinch_threshold:
            Controller.pinchdirectionflag = True
            if abs(Controller.prevpinchlv - lvx) >= Controller.pinch_threshold:
                Controller.prevpinchlv = lvx
                Controller.pinchlv     = lvx
                controlHorizontal()
                _mark_moved()
            else:
                Controller.framecount += 1
                if Controller.framecount >= 3:
                    Controller.framecount = 0
                    Controller.pinchlv    = lvx
                    controlHorizontal()
                    _mark_moved()

    
    @staticmethod
    def reset_pinch_flags():
        Controller.pinchmajorflag    = False
        Controller.pinch_major_moved = False
        Controller.pinchminorflag    = False
        Controller.pinch_minor_moved = False

    @staticmethod
    def handle_controls(gesture, hand_result):
        if hand_result is None:
            Controller.reset_pinch_flags()
            if Controller.grabflag:
                Controller.grabflag = False
                pyautogui.mouseUp(button="left")
            return

        x, y = None, None
        if gesture != Gest.PALM:
            x, y = Controller.get_position(hand_result)

        if gesture not in (Gest.FIST, Gest.THUMB) and Controller.grabflag:
            Controller.grabflag = False
            pyautogui.mouseUp(button="left")

        if gesture != Gest.PINCH_MAJOR and Controller.pinchmajorflag:
            if not Controller.pinch_major_moved:
                Controller.mute_system()
            Controller.pinchmajorflag    = False
            Controller.pinch_major_moved = False

        if gesture != Gest.PINCH_MINOR and Controller.pinchminorflag:
            if not Controller.pinch_minor_moved:
                Controller.mute_system()
            Controller.pinchminorflag    = False
            Controller.pinch_minor_moved = False

        # ── Actions ───────────────────────────────────────────────────────────
        # 👆 Index finger → move cursor
        if gesture == Gest.INDEX:
            Controller.flag = True
            pyautogui.moveTo(x, y, duration=0.1)

        # ✊ Fist → drag
        elif gesture == Gest.FIST:
            if not Controller.grabflag:
                Controller.grabflag = True
                pyautogui.mouseDown(button="left")
            pyautogui.moveTo(x, y, duration=0.1)

        # ✌️ V gesture → left click
        elif gesture == Gest.V_GEST and Controller.flag:
            pyautogui.click()
            Controller.flag = False

        # 👍 Thumb up → right click
        elif gesture == Gest.THUMB and Controller.flag:
            pyautogui.click(button='right')
            Controller.flag = False

        # ☝️☝️☝️ Three fingers (index + middle + ring) → double click
        elif gesture == Gest.THREE_FINGER and Controller.flag:
            pyautogui.doubleClick()
            Controller.flag = False

        # 🤏 Right-hand pinch → scroll
        elif gesture == Gest.PINCH_MAJOR:
            if not Controller.pinchmajorflag:
                Controller.pinch_control_init(hand_result)
                Controller.pinchmajorflag    = True
                Controller.pinch_major_moved = False
            Controller.pinch_control(
                hand_result,
                Controller.scrollHorizontal,
                Controller.scrollVertical,
                'major',
            )

        # 🤏 Left-hand pinch → volume / brightness
        elif gesture == Gest.PINCH_MINOR:
            if not Controller.pinchminorflag:
                Controller.pinch_control_init(hand_result)
                Controller.pinchminorflag    = True
                Controller.pinch_minor_moved = False
            Controller.pinch_control(
                hand_result,
                Controller.changesystembrightness,
                Controller.changesystemvolume,
                'minor',
            )
