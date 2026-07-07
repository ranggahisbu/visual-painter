import cv2
import mediapipe as mp

class HandDetector:
    """
    Class to detect hand landmarks and determine finger states using MediaPipe.
    """
    def __init__(self, mode=False, max_hands=1, detection_con=0.7, track_con=0.5):
        self.mode = mode
        self.max_hands = max_hands
        self.detection_con = detection_con
        self.track_con = track_con

        # Initialize MediaPipe Hands
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=self.mode,
            max_num_hands=self.max_hands,
            min_detection_confidence=self.detection_con,
            min_tracking_confidence=self.track_con
        )
        self.mp_draw = mp.solutions.drawing_utils
        self.results = None
        self.lm_list = []
        self.handedness = None

    def find_hands(self, img, draw=True):
        """
        Detect hands in the image and optionally draw landmarks.
        """
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        self.results = self.hands.process(img_rgb)

        if self.results.multi_hand_landmarks:
            for hand_lms in self.results.multi_hand_landmarks:
                if draw:
                    self.mp_draw.draw_landmarks(
                        img, hand_lms, self.mp_hands.HAND_CONNECTIONS,
                        self.mp_draw.DrawingSpec(color=(0, 255, 0), thickness=2, circle_radius=2),
                        self.mp_draw.DrawingSpec(color=(0, 0, 255), thickness=2)
                    )
        return img

    def find_position(self, img, hand_no=0, draw=True):
        """
        Find coordinates of all 21 landmarks for a specific hand index.
        Returns a list of landmarks [[id, x, y], ...] and the hand label (Left/Right).
        """
        self.lm_list = []
        self.handedness = None
        
        if self.results and self.results.multi_hand_landmarks:
            if hand_no < len(self.results.multi_hand_landmarks):
                my_hand = self.results.multi_hand_landmarks[hand_no]
                # Get Handedness (Left / Right)
                self.handedness = self.results.multi_handedness[hand_no].classification[0].label
                
                h, w, c = img.shape
                for lm_id, lm in enumerate(my_hand.landmark):
                    cx, cy = int(lm.x * w), int(lm.y * h)
                    self.lm_list.append([lm_id, cx, cy])
                    if draw:
                        # Draw a small circle at the fingertips
                        if lm_id in [4, 8, 12, 16, 20]:
                            cv2.circle(img, (cx, cy), 6, (255, 0, 255), cv2.FILLED)
                            
        return self.lm_list, self.handedness

    def fingers_up(self):
        """
        Returns a list of 5 binary values [thumb, index, middle, ring, pinky]
        where 1 represents the finger is up/extended, and 0 represents closed.
        """
        fingers = []
        if len(self.lm_list) < 21:
            return [0, 0, 0, 0, 0]

        # Finger tips landmarks: Index (8), Middle (12), Ring (16), Pinky (20)
        # Finger PIP joints: Index (6), Middle (10), Ring (14), Pinky (18)
        tip_ids = [8, 12, 16, 20]
        pip_ids = [6, 10, 14, 18]

        # 1. Thumb detection (Uses horizontal axis)
        # Note: Handedness is relative to the camera image coordinate space.
        # "Right" hand means thumb is on the left side of the hand (smaller x).
        # "Left" hand means thumb is on the right side of the hand (larger x).
        if self.handedness == "Right":
            if self.lm_list[4][1] < self.lm_list[3][1]:
                fingers.append(1)
            else:
                fingers.append(0)
        else:  # Left Hand
            if self.lm_list[4][1] > self.lm_list[3][1]:
                fingers.append(1)
            else:
                fingers.append(0)

        # 2. Other 4 fingers (Index, Middle, Ring, Pinky)
        for i in range(len(tip_ids)):
            # Tip Y coordinate is smaller than PIP Y coordinate when raised
            if self.lm_list[tip_ids[i]][2] < self.lm_list[pip_ids[i]][2]:
                fingers.append(1)
            else:
                fingers.append(0)

        return fingers
