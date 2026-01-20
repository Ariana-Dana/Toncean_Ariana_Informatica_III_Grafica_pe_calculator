import random
from OpenGL.GL import *
from settings import *

class ParticleSystem:
    def __init__(self):
        self.particles = []

    def reset(self):
        self.particles = []

    def add_from_collectibles(self, collectibles):
        if len(self.particles) < MAX_PARTICLES:
            for item in collectibles:
                ix, iz, active = item
                if active: 
                    px = ix + random.uniform(-0.3, 0.3)
                    py = 0.0 + random.uniform(-0.3, 0.3)
                    pz = iz + random.uniform(-0.3, 0.3)
                    vx = random.uniform(-0.1, 0.1)
                    vy = random.uniform(0.5, 1.0)
                    vz = random.uniform(-0.1, 0.1)
                    life = random.uniform(0.5, 1.0)
                    color_type = random.randint(0, 1)
                    self.particles.append([px, py, pz, vx, vy, vz, life, life, color_type])

    def update(self, dt):
        for p in self.particles[:]:
            p[0] += p[3] * dt
            p[1] += p[4] * dt
            p[2] += p[5] * dt
            p[6] -= dt
            if p[6] <= 0: 
                self.particles.remove(p)

    def draw(self):
        glDisable(GL_LIGHTING)
        glDisable(GL_TEXTURE_2D)
        glDepthMask(GL_FALSE)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        
        for p in self.particles:
            life_ratio = p[6] / p[7]
            if p[8] == 0: 
                base_color = globals().get('MAGIC_CYAN', (0.0, 1.0, 1.0))
            else: 
                base_color = globals().get('MAGIC_WHITE', (0.8, 0.8, 1.0))
            
            glPushMatrix()
            glTranslatef(p[0], p[1], p[2])
            scale = 0.05 * life_ratio 
            glScalef(scale, scale, scale)
            glColor4f(base_color[0], base_color[1], base_color[2], life_ratio)
            
            glBegin(GL_QUADS)
            glVertex3f(-1, -1, 1); glVertex3f(1, -1, 1); glVertex3f(1, 1, 1); glVertex3f(-1, 1, 1)
            glVertex3f(1, -1, -1); glVertex3f(-1, -1, -1); glVertex3f(-1, 1, -1); glVertex3f(1, 1, -1)
            glVertex3f(-1, -1, -1); glVertex3f(-1, -1, 1); glVertex3f(-1, 1, 1); glVertex3f(-1, 1, -1)
            glVertex3f(1, -1, 1); glVertex3f(1, -1, -1); glVertex3f(1, 1, -1); glVertex3f(1, 1, 1)
            glVertex3f(-1, 1, 1); glVertex3f(1, 1, 1); glVertex3f(1, 1, -1); glVertex3f(-1, 1, -1)
            glVertex3f(-1, -1, -1); glVertex3f(1, -1, -1); glVertex3f(1, -1, 1); glVertex3f(-1, -1, 1)
            glEnd()
            glPopMatrix()
            
        glDepthMask(GL_TRUE)
        glEnable(GL_LIGHTING)