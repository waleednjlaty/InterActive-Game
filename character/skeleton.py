"""Reference proportions for the classic Xiao Xiao-style stick figure.

Coordinates are authored in a 1280x720 design space. The pose is a neutral,
front-facing stance; Character applies uniform scaling and world positioning.
"""


# يخزن شكل الهيكل الأساسي للشخصية كنقاط مفاصل مرجعية.
class Skeleton:
    # يعرّف مواقع الرأس والرقبة والكتفين واليدين والوركين والقدمين.
    def __init__(self):
        self.joints = {
            # Head and compact neck.
            "head": (640, 200),
            "neck": (640, 238),

            # Narrow shoulders and short, slightly angled arms.
            "left_shoulder": (612, 248),
            "right_shoulder": (668, 248),
            "left_elbow": (592, 282),
            "right_elbow": (688, 282),
            "left_hand": (584, 316),
            "right_hand": (696, 316),

            # Short torso and compact pelvis.
            "hip": (640, 340),

            # Short, slightly separated legs.
            "left_knee": (620, 405),
            "right_knee": (660, 405),
            "left_foot": (610, 490),
            "right_foot": (670, 490),
        }
