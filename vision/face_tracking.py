"""Optional MediaPipe face detector."""
try:
    import mediapipe as mp
except ImportError:
    mp = None

class FaceTracker:
    def __init__(self):
        if mp is None:
            raise RuntimeError("MediaPipe missing. Install with: python -m pip install -r requirements.txt")
        self.detector = mp.solutions.face_detection.FaceDetection(
            model_selection=0,min_detection_confidence=.55)

    def process(self,rgb_frame):
        result = self.detector.process(rgb_frame)
        if not result.detections: return None
        box = result.detections[0].location_data.relative_bounding_box
        return (box.xmin+box.width/2,box.ymin+box.height/2)

    def close(self): self.detector.close()
