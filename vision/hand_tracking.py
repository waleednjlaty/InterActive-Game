"""Optional MediaPipe hand landmark tracker."""
# استيراد MediaPipe اختيارياً حتى يمكن تشغيل بقية المشروع بدونه.
try:
    import mediapipe as mp
except ImportError:
    mp = None

# غلاف بسيط لإعداد MediaPipe واستخراج نقطة طرف السبابة.
class HandTracker:
    # ينشئ كاشف يد واحدة ويضبط دقة اكتشافها واستمرار تتبعها.
    def __init__(self):
        if mp is None:
            raise RuntimeError("MediaPipe missing. Install with: python -m pip install -r requirements.txt")
        self.hands = mp.solutions.hands.Hands(
            static_image_mode=False,max_num_hands=1,
            min_detection_confidence=.55,min_tracking_confidence=.55)

    # يعالج صورة RGB ويرجع إحداثيات طرف السبابة بشكل نسبي.
    def process(self,rgb_frame):
        # يشغّل نموذج MediaPipe على إطار الكاميرا الحالي.
        result = self.hands.process(rgb_frame)
        # إذا لم تُكتشف يد، لا توجد إحداثيات يمكن إرجاعها.
        if not result.multi_hand_landmarks: return None
        # النقطة رقم 8 في MediaPipe هي طرف السبابة.
        point = result.multi_hand_landmarks[0].landmark[8]
        return (point.x,point.y)

    # يغلق موارد MediaPipe عند إنهاء اللعبة.
    def close(self): self.hands.close()
