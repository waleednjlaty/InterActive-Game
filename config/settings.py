"""Central configuration for Interactive 2D."""
# عرض نافذة اللعبة بالبكسل.
WIDTH = 1280
# ارتفاع نافذة اللعبة بالبكسل.
HEIGHT = 720
# معدل الإطارات المستهدف في الثانية.
FPS = 60
# عنوان نافذة اللعبة.
TITLE = "Interactive 2D"
# لون خلفية مساحة اللعب بصيغة RGB.
BACKGROUND_COLOR = (125, 125, 125)
# لون الإطار الخارجي.
BORDER_COLOR = (0, 0, 0)
# المسافة بين حافة النافذة والإطار.
BORDER_MARGIN = 50
# سماكة خط الإطار.
BORDER_WIDTH = 7
CHARACTER_COLOR = (12, 12, 12)
ACCENT_COLOR = (255, 190, 0)
# The bottom edge of the frame is the floor; there is no separate ground line.
# إحداثي الأرض؛ الحافة السفلية للإطار هي سطح الأرض.
GROUND_Y = HEIGHT - BORDER_MARGIN
# رقم الكاميرا التي يفتحها OpenCV؛ غالباً 0 للكاميرا الافتراضية.
CAMERA_INDEX = 0
# عرض إطار الكاميرا المطلوب.
CAMERA_WIDTH = 640
# ارتفاع إطار الكاميرا المطلوب.
CAMERA_HEIGHT = 480
CAMERA_MIRROR = True
VISION_ENABLED_BY_DEFAULT = False
# نصف قطر الكرة في المسار الموسع للمشروع.
BALL_RADIUS = 18
# تسارع الجاذبية المستخدم في حركة الكرة.
BALL_GRAVITY = 950.0
