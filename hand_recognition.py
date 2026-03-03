import math
from gestures import Gest, HLabel


class HandRecog:
    def __init__(self, hand_label: HLabel):
        self.finger       = 0
        self.ori_gesture  = Gest.PALM
        self.prev_gesture = Gest.PALM
        self.frame_count  = 0
        self.hand_result  = None
        self.hand_label   = hand_label

    def update_hand_result(self, hand_result):
        self.hand_result = hand_result

    # ── Distance helpers ─────────────────────────────────────────────────────

    def get_signed_dist(self, point):
        lm = self.hand_result.landmark
        sign = 1 if lm[point[0]].y < lm[point[1]].y else -1
        dx = lm[point[0]].x - lm[point[1]].x
        dy = lm[point[0]].y - lm[point[1]].y
        return math.sqrt(dx*dx + dy*dy) * sign

    def get_dist(self, point):
        lm = self.hand_result.landmark
        dx = lm[point[0]].x - lm[point[1]].x
        dy = lm[point[0]].y - lm[point[1]].y
        return math.sqrt(dx*dx + dy*dy)

    def get_dz(self, point):
        lm = self.hand_result.landmark
        return abs(lm[point[0]].z - lm[point[1]].z)

    # ── Finger state ─────────────────────────────────────────────────────────

    def set_finger_state(self):
        if self.hand_result is None:
            return
        points = [[8,5,0], [12,9,0], [16,13,0], [20,17,0]]
        self.finger = 0
        for point in points:
            dist  = self.get_signed_dist(point[:2])
            dist2 = self.get_signed_dist(point[1:])
            try:
                ratio = round(dist / dist2, 1)
            except ZeroDivisionError:
                ratio = round(dist / 0.01, 1)
            self.finger = (self.finger << 1) | (1 if ratio > 0.5 else 0)

    # ── Gesture classification ────────────────────────────────────────────────

    def get_gesture(self) -> Gest:
        if self.hand_result is None:
            return Gest.PALM

        current_gesture = Gest.PALM

        if self.finger in [Gest.LAST3, Gest.LAST4] and self.get_dist([8, 4]) < 0.05:
            current_gesture = (
                Gest.PINCH_MINOR if self.hand_label == HLabel.MINOR
                else Gest.PINCH_MAJOR
            )
        elif self.finger == Gest.FIRST2:
            d2 = self.get_dist([5, 9])
            ratio = self.get_dist([8, 12]) / d2 if d2 != 0 else 0
            if ratio > 1.7:
                current_gesture = Gest.V_GEST
            elif self.get_dz([8, 12]) < 0.1:
                current_gesture = Gest.TWO_FINGER_CLOSED
            else:
                current_gesture = Gest.MID
        elif self.finger == 14:
            current_gesture = Gest.THREE_FINGER
        elif self.finger == Gest.FIST:
            lm = self.hand_result.landmark
            if lm[4].y < lm[3].y:          
                 current_gesture = Gest.THUMB
            else:
                current_gesture = Gest.FIST
        else:
            current_gesture = self.finger   
        if current_gesture == self.prev_gesture:
            self.frame_count += 1
        else:
            self.frame_count = 0
        self.prev_gesture = current_gesture

        if self.frame_count > 4:
            self.ori_gesture = current_gesture
        return self.ori_gesture
