"""Optional MediaPipe hand landmark tracker."""
try:
    import mediapipe as mp
except ImportError:
    mp = None

class HandTracker:
    def __init__(self):
        if mp is None:
            raise RuntimeError("MediaPipe missing. Install with: python -m pip install -r requirements.txt")
        self.hands = mp.solutions.hands.Hands(
            static_image_mode=False,max_num_hands=1,
            min_detection_confidence=.55,min_tracking_confidence=.55)

    def process(self,rgb_frame):
        result = self.hands.process(rgb_frame)
        if not result.multi_hand_landmarks: return None
        point = result.multi_hand_landmarks[0].landmark[8]
        return (point.x,point.y)

    def close(self): self.hands.close()
