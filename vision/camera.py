"""Optional OpenCV camera capture."""
import cv2

class Camera:
    def __init__(self,index=0,width=640,height=480,mirror=True):
        self.capture = cv2.VideoCapture(index, cv2.CAP_DSHOW)
        self.capture.set(cv2.CAP_PROP_FRAME_WIDTH,width)
        self.capture.set(cv2.CAP_PROP_FRAME_HEIGHT,height)
        self.mirror = mirror
        self.available = self.capture.isOpened()

    def read(self):
        if not self.available: return None
        ok, frame = self.capture.read()
        if not ok:
            self.available = False
            return None
        return cv2.flip(frame,1) if self.mirror else frame

    def release(self):
        if self.capture is not None:
            self.capture.release()
            self.available = False
