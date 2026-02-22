import cv2
import numpy as np
import mediapipe as mp

class Gesture:
    def __init__(self):
        self.mpHands = mp.solutions.hands
        self.hands = self.mpHands.Hands(max_num_hands=1, min_detection_confidence=0.7)
        self.mpDraw = mp.solutions.drawing_utils

        # Initialize webcam
        self.cap = cv2.VideoCapture(0)
        print("gesture_init_completed")

    def get_fingers(self, lm):
        """Return list of finger states: 1 = extended, 0 = folded"""
        fingers = []

        # Thumb
        fingers.append(1 if lm[4].x < lm[3].x else 0)

        # Other 4 fingers
        for tip_id in [8, 12, 16, 20]:
            fingers.append(1 if lm[tip_id].y < lm[tip_id - 2].y else 0)

        return fingers

    def classify(self, fingers):
        if fingers == [0, 0, 0, 0, 0]:
            return "fist"
        if fingers == [1, 1, 1, 1, 1]:
            return "palm"
        if fingers == [0, 1, 0, 0, 0]:
            return "like"
        if fingers == [0, 1, 1, 0, 0]:
            return "peace"
        if fingers == [1, 0, 0, 1, 1]:
            return "rock"
        if fingers == [0, 1, 1, 1, 1]:
            return "live long"

        return "unknown"

    def get_gesture(self):
        success, frame = self.cap.read()
        if not success:
            return "none"

        imgRGB = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        result = self.hands.process(imgRGB)

        if not result.multi_hand_landmarks:
            return "none"

        handLms = result.multi_hand_landmarks[0].landmark
        fingers = self.get_fingers(handLms)
        gesture = self.classify(fingers)

        return gesture
