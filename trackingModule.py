"""MediaPipe hand landmark detection.

Adapted from the hand tracking module in Abhi Kakadiya's Air-Canvas.
"""
import cv2
import mediapipe as mp


class handDetector:
    def __init__(self):
        self.mpHands = mp.solutions.hands
        self.mpDraw = mp.solutions.drawing_utils
        self.hand = self.mpHands.Hands(
            static_image_mode=False, max_num_hands=1,
            min_tracking_confidence=0.5, min_detection_confidence=0.85,
        )
        self.result = None
        self.landMarkList = []

    def HandDetection(self, img, draw=True):
        rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        rgb.flags.writeable = False
        self.result = self.hand.process(rgb)
        hands = self.result.multi_hand_landmarks or []
        if draw:
            for hand in hands:
                self.mpDraw.draw_landmarks(img, hand, self.mpHands.HAND_CONNECTIONS)
        return img

    def findPosition(self, img, handNumber=0, draw=True):
        self.landMarkList = []
        hands = self.result.multi_hand_landmarks if self.result else None
        if hands and 0 <= handNumber < len(hands):
            h, w = img.shape[:2]
            for idx, landmark in enumerate(hands[handNumber].landmark):
                x, y = int(landmark.x * w), int(landmark.y * h)
                self.landMarkList.append([idx, x, y])
                if draw:
                    cv2.circle(img, (x, y), 3, (255, 0, 255), -1)
        return self.landMarkList

    def fingers_Fisted_Splayed(self):
        if len(self.landMarkList) != 21:
            return []
        lm = self.landMarkList
        thumb = int(lm[4][1] < lm[3][1])
        return [thumb] + [int(lm[tip][2] < lm[tip - 2][2])
                          for tip in (8, 12, 16, 20)]

    def close(self):
        self.hand.close()
