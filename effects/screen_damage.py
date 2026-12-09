"""Comic-style screen cracks drawn over the game surface."""
import pygame

# تأثير تشققات مرئية على الشاشة عند تشغيل حدث الإصابة.
class ScreenDamage:
    # يبدأ التأثير معطلاً وبشفافية صفر.
    def __init__(self):
        self.active = False
        self.alpha = 0

    # يفعّل التشققات ويضبط الشفافية الابتدائية.
    def trigger(self):
        self.active = True
        self.alpha = 230

    # يقلل الشفافية تدريجياً حتى يختفي التأثير.
    def update(self, dt):
        if self.active: self.alpha = max(0, self.alpha-8*dt)

    # يرسم التشققات على طبقة شفافة ثم يدمجها مع الشاشة.
    def draw(self, surface):
        if not self.active or self.alpha <= 0: return
        overlay = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        color = (25,20,20,round(self.alpha))
        c = (surface.get_width()//2,surface.get_height()//2)
        paths = [
            [c,(c[0]-75,c[1]-55),(c[0]-125,c[1]-115)],
            [c,(c[0]+80,c[1]-40),(c[0]+145,c[1]-100)],
            [c,(c[0]+30,c[1]+75),(c[0]+100,c[1]+145)],
            [c,(c[0]-65,c[1]+60),(c[0]-120,c[1]+135)],
            [(c[0]-75,c[1]-55),(c[0]-115,c[1]-40)],
            [(c[0]+80,c[1]-40),(c[0]+125,c[1]-20)],
        ]
        for path in paths: pygame.draw.lines(overlay,color,False,path,3)
        surface.blit(overlay,(0,0))
