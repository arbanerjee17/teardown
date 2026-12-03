import cv2
import mediapipe as mp
import math

class HandTracker:
    def __init__(self, max_hands=2):
        self.hands = mp.solutions.hands.Hands(
            max_num_hands=max_hands,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.6)
        self.draw = mp.solutions.drawing_utils
        self.conn = mp.solutions.hands.HAND_CONNECTIONS

    def process(self, frame):
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        res = self.hands.process(rgb)
        h, w = frame.shape[:2]
        hands = []
        if res.multi_hand_landmarks:
            for lm in res.multi_hand_landmarks:
                pts = [(int(p.x * w), int(p.y * h)) for p in lm.landmark]
                hands.append(pts)
                self.draw.draw_landmarks(frame, lm, self.conn)
        return hands

def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])

def is_pinch(pts, thresh=40):
    return dist(pts[4], pts[8]) < thresh