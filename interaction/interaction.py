"""Translate vision observations into game-space events."""
class Interaction:
    def __init__(self):
        self.previous_hand = None
        self.face_seen = False

    def update_hand(self, normalized_point, width, height, ball):
        if normalized_point is None:
            self.previous_hand = None
            return None
        x = max(0,min(width,int(normalized_point[0]*width)))
        y = max(0,min(height,int(normalized_point[1]*height)))
        if self.previous_hand is not None:
            dx,dy = x-self.previous_hand[0], y-self.previous_hand[1]
            if dx*dx+dy*dy > 24*24:
                ball.velocity.update(dx*3.2,dy*3.2)
        self.previous_hand = (x,y)
        return (x,y)

    def update_face(self, face_point):
        detected = face_point is not None
        newly_detected = detected and not self.face_seen
        self.face_seen = detected
        return newly_detected
