import pygame
import sys
import os
import math
import random
from settings import *
from menu import Menu
from renderer import Renderer
from player import Player
from particles import ParticleSystem

from OpenGL.GL import *
from OpenGL.GLU import *

class Game:
    def __init__(self):
        pygame.init()
        self.running = True
        self.playing = False
        self.clock = pygame.time.Clock()
        
        self.window = pygame.display.set_mode((WIDTH, HEIGHT), pygame.FULLSCREEN)
        pygame.display.set_caption("EscapeRoom 3D - Magic Edition")
        pygame.mouse.set_visible(True)
        pygame.event.set_grab(False)
        
        self.font = pygame.font.SysFont('Arial', 24, bold=True)
        
        self.ENTER_KEY = False
        self.ESCAPE_KEY = False
        self.UP_KEY = False
        self.DOWN_KEY = False
        
        self.menu = Menu(self)
        self.player = Player()
        self.particles = ParticleSystem()
        self.renderer = None 
        
        self.floor_shade = {}
        self.collectibles = []
        self.exit_locations = []
        self.stars = [] 
        self.score = 0
        
        self.door_lift = 0.0
        self.button_pressed = False
        self.button_scale_y = 0.35 
        self.rotation_angle = 0.0
        self.show_interact_msg = False 
        
        self.start_ticks = 0
        self.setup_world()

    def setup_world(self):
        self.player.reset()
        self.particles.reset()
        self.collectibles = []
        self.exit_locations = []
        self.floor_shade = {}
        self.score = 0
        self.door_lift = 0.0
        self.button_pressed = False
        self.button_scale_y = 0.35
        self.start_ticks = pygame.time.get_ticks()

        for r, row in enumerate(MAZE_MAP):
            for c, char in enumerate(row):
                self.floor_shade[(r, c)] = random.uniform(0.6, 0.9)
                if char == 'o':
                    self.collectibles.append([c * 2.0, r * 2.0, True])
                if char == 'E':
                    self.exit_locations.append((c * 2.0, r * 2.0))
        
        self.stars = []
        for _ in range(500):
            sx = random.uniform(-60, 60)
            sy = random.uniform(10, 50) 
            sz = random.uniform(-60, 60)
            self.stars.append((sx, sy, sz))

    def init_opengl(self):
        if pygame.display.get_surface(): pygame.display.quit()
        pygame.display.init()
        pygame.display.gl_set_attribute(pygame.GL_DEPTH_SIZE, 24)
        pygame.display.gl_set_attribute(pygame.GL_DOUBLEBUFFER, 1)
        self.window = pygame.display.set_mode((WIDTH, HEIGHT), pygame.DOUBLEBUF | pygame.OPENGL | pygame.FULLSCREEN)
        
        pygame.event.set_grab(True)
        pygame.mouse.set_visible(False)
        glMatrixMode(GL_PROJECTION); glLoadIdentity()
        gluPerspective(FOV, (WIDTH / HEIGHT), NEAR, FAR)
        glMatrixMode(GL_MODELVIEW)
        glEnable(GL_DEPTH_TEST); glEnable(GL_CULL_FACE); glEnable(GL_TEXTURE_2D)
        
        glEnable(GL_NORMALIZE) 
        glEnable(GL_BLEND); glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        glEnable(GL_LIGHTING)
        
        glEnable(GL_LIGHT0)
        glLightfv(GL_LIGHT0, GL_POSITION, [10.0, 20.0, 10.0, 0.0]) 
        glLightfv(GL_LIGHT0, GL_AMBIENT,  [0.1, 0.1, 0.25, 1.0])    
        glLightfv(GL_LIGHT0, GL_DIFFUSE,  [0.2, 0.2, 0.35, 1.0])    
        
        glEnable(GL_COLOR_MATERIAL); glColorMaterial(GL_FRONT, GL_AMBIENT_AND_DIFFUSE)
        
        glEnable(GL_FOG)
        glFogfv(GL_FOG_COLOR, [0.05, 0.05, 0.1, 1.0]) 
        glFogf(GL_FOG_DENSITY, 0.05)
        glClearColor(0.05, 0.05, 0.1, 1.0) 
        
        self.renderer = Renderer()

    def draw_text_overlay(self, text, x, y, color=(255, 255, 255)):
        glMatrixMode(GL_PROJECTION); glPushMatrix(); glLoadIdentity()
        gluOrtho2D(0, WIDTH, HEIGHT, 0)
        glMatrixMode(GL_MODELVIEW); glPushMatrix(); glLoadIdentity()
        
        glDisable(GL_DEPTH_TEST); glDisable(GL_LIGHTING); glDisable(GL_TEXTURE_2D)
        
        text_surf = self.font.render(text, True, color)
        text_data = pygame.image.tostring(text_surf, "RGBA", 1)
        w, h = text_surf.get_width(), text_surf.get_height()
        
        glEnable(GL_BLEND)
        glRasterPos2i(x, y + h) 
        glDrawPixels(w, h, GL_RGBA, GL_UNSIGNED_BYTE, text_data)
        
        glEnable(GL_TEXTURE_2D); glEnable(GL_LIGHTING); glEnable(GL_DEPTH_TEST)
        glMatrixMode(GL_PROJECTION); glPopMatrix()
        glMatrixMode(GL_MODELVIEW); glPopMatrix()

    def check_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False; self.playing = False; self.menu.run_display = False
            
            self.player.handle_input(event)
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN: self.ENTER_KEY = True
                if event.key == pygame.K_ESCAPE: self.ESCAPE_KEY = True
                
                if event.key == pygame.K_e:
                    for r, row in enumerate(MAZE_MAP):
                        for c, char in enumerate(row):
                            if char == 'B':
                                dist = math.sqrt((self.player.x - c*2.0)**2 + (self.player.z - r*2.0)**2)
                                if dist < 2.5: self.button_pressed = True

            if event.type == pygame.KEYUP:
                if event.key == pygame.K_RETURN: self.ENTER_KEY = False

    def update(self, dt):
        self.player.update(dt, self.door_lift)
        self.particles.add_from_collectibles(self.collectibles)
        self.particles.update(dt)
        
        self.rotation_angle += 120 * dt
        
        if self.button_pressed:
            if self.button_scale_y > 0.1: 
                self.button_scale_y -= 0.5 * dt
            if self.door_lift < 3.5: 
                self.door_lift += 1.0 * dt 

        for item in self.collectibles[:]:
            ix, iz, active = item
            if active:
                if math.sqrt((self.player.x - ix)**2 + (self.player.z - iz)**2) < 1.0:
                    self.collectibles.remove(item)
                    self.score += 1

        for ex, ez in self.exit_locations:
            dist = math.sqrt((self.player.x - ex)**2 + (self.player.z - ez)**2)
            if dist < 1.5:
                final_time = (pygame.time.get_ticks() - self.start_ticks) / 1000.0
                self.game_over(win=True, final_time=final_time)
        
        self.show_interact_msg = False
        for r, row in enumerate(MAZE_MAP):
            for c, char in enumerate(row):
                if char == 'B':
                    dist = math.sqrt((self.player.x - c*2.0)**2 + (self.player.z - r*2.0)**2)
                    if dist < 3.0 and not self.button_pressed:
                        self.show_interact_msg = True

    def draw(self):
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        glMatrixMode(GL_MODELVIEW); glLoadIdentity()
        
        rad_yaw = math.radians(self.player.yaw)
        rad_pitch = math.radians(self.player.pitch)
        look_x = math.sin(rad_yaw) * math.cos(rad_pitch)
        look_y = math.sin(rad_pitch)
        look_z = -math.cos(rad_yaw) * math.cos(rad_pitch)
        
        final_cam_y = self.player.y + 0.6 + self.player.bob_offset_y
        
        gluLookAt(self.player.x, final_cam_y, self.player.z,
                  self.player.x + look_x, final_cam_y + look_y, self.player.z + look_z,
                  0, 1, 0)
        
        glDisable(GL_LIGHTING)
        glDisable(GL_TEXTURE_2D)
        glPointSize(3.0) 
        glBegin(GL_POINTS)
        glColor3f(1, 1, 1) 
        for sx, sy, sz in self.stars:
            glVertex3f(self.player.x + sx, sy, self.player.z + sz)
        glEnd()
        glEnable(GL_LIGHTING)

        light_indices = [GL_LIGHT1, GL_LIGHT2, GL_LIGHT3, GL_LIGHT4, GL_LIGHT5]
        active_lights = 0
        for item in self.collectibles:
            if active_lights >= 5: break
            x, z, active = item
            light_id = light_indices[active_lights]
            if active:
                glEnable(light_id)
                glLightfv(light_id, GL_POSITION, [x, 0.5, z, 1.0])
                glLightfv(light_id, GL_DIFFUSE, [0.0, 1.0, 1.0, 1.0])
                glLightf(light_id, GL_LINEAR_ATTENUATION, 0.5)
                glLightf(light_id, GL_QUADRATIC_ATTENUATION, 0.1)
                active_lights += 1
        
        for i in range(active_lights, 5):
            glDisable(light_indices[i])

        if self.renderer.floor_texture_id: 
            glEnable(GL_TEXTURE_2D); glBindTexture(GL_TEXTURE_2D, self.renderer.floor_texture_id); glColor3f(1, 1, 1)
        else: glDisable(GL_TEXTURE_2D); glColor3f(0.8, 0.2, 0.2)
        
        glNormal3f(0, 1, 0)
        for r, row in enumerate(MAZE_MAP):
            for c, char in enumerate(row):
                if char != 'X':
                    x, z = c * 2.0, r * 2.0
                    shade = self.floor_shade.get((r, c), 1.0)
                    glColor3f(shade, shade, shade)
                    glPushMatrix(); glTranslatef(x, -1.0, z)
                    glBegin(GL_QUADS); glNormal3f(0, 1, 0)
                    glTexCoord2f(0, 0); glVertex3f(-1, 0, 1); glTexCoord2f(1, 0); glVertex3f(1, 0, 1)
                    glTexCoord2f(1, 1); glVertex3f(1, 0, -1); glTexCoord2f(0, 1); glVertex3f(-1, 0, -1)
                    glEnd(); glPopMatrix()

        glDisable(GL_TEXTURE_2D)

        for item in self.collectibles:
            self.draw_collectible(item[0], item[1])
            
        self.particles.draw()

        for r, row in enumerate(MAZE_MAP):
            for c, char in enumerate(row):
                x, z = c * 2.0, r * 2.0
                if char == '1': self.renderer.draw_textured_cube(x, 1.0, z, 1.0, 2.0, 1.0, self.renderer.wall_texture_id)
                elif char == '-': self.renderer.draw_textured_cube(x, 1.0, z, 1.0, 2.0, 0.1, self.renderer.wall_texture_id)
                elif char == '|': self.renderer.draw_textured_cube(x, 1.0, z, 0.1, 2.0, 1.0, self.renderer.wall_texture_id)
                elif char == 'C': self.renderer.draw_textured_cube(x, -1.0, z, 0.4, 1.0, 1.0, self.renderer.wall_texture_id)
                elif char == 'D': 
                    glPushMatrix(); glTranslatef(x, self.door_lift, z)
                    self.renderer.draw_textured_cube(0, 1.0, 0, 1.0, 2.0, 1.0, self.renderer.wall_texture_id)
                    glPopMatrix()
                elif char == 'B': 
                    self.renderer.draw_color_cube(x, -0.95, z, 0.6, 0.05, 0.6, GL_BUTTON_BASE)
                    glMaterialfv(GL_FRONT, GL_SPECULAR, [1.0, 1.0, 1.0, 1.0]) 
                    glMaterialf(GL_FRONT, GL_SHININESS, 50.0)
                    center_y = -1.0 + self.button_scale_y
                    self.renderer.draw_color_cube(x, center_y, z, 0.35, self.button_scale_y, 0.35, GL_BUTTON_TOP)
                    glMaterialfv(GL_FRONT, GL_SPECULAR, [0.0, 0.0, 0.0, 1.0])
                elif char == 'E':
                    self.renderer.draw_color_cube(x, 1.0, z, 1.0, 2.0, 1.0, GL_EXIT_COLOR)

        if self.show_interact_msg:
            self.draw_text_overlay("Press 'E' to Activate", WIDTH//2 - 100, HEIGHT//2 + 50, SLATE_GRAY)
        
        current_time = TIME_LIMIT - (pygame.time.get_ticks() - self.start_ticks) / 1000.0
        self.draw_text_overlay(f"TIME: {current_time:.1f}", 20, 20, HUD_TIME)
        self.draw_text_overlay(f"CUBES COLLECTED: {self.score}", 20, 50, HUD_CUBES)

        pygame.display.flip()

    def draw_collectible(self, x, z):
        glDisable(GL_TEXTURE_2D)
        glPushMatrix()
        float_y = math.sin(self.rotation_angle * 0.05) * 0.2
        glTranslatef(x, 0.0 + float_y, z) 
        glRotatef(self.rotation_angle, 1, 1, 1)
        glScalef(0.3, 0.3, 0.3) 
        glDisable(GL_LIGHTING)
        glBegin(GL_QUADS)
        glColor3f(0.0, 1.0, 1.0)
        glVertex3f(-1, -1, 1); glVertex3f(1, -1, 1); glVertex3f(1, 1, 1); glVertex3f(-1, 1, 1)
        glVertex3f(1, -1, -1); glVertex3f(-1, -1, -1); glVertex3f(-1, 1, -1); glVertex3f(1, 1, -1)
        glVertex3f(-1, -1, -1); glVertex3f(-1, -1, 1); glVertex3f(-1, 1, 1); glVertex3f(-1, 1, -1)
        glVertex3f(1, -1, 1); glVertex3f(1, -1, -1); glVertex3f(1, 1, -1); glVertex3f(1, 1, 1)
        glVertex3f(-1, 1, 1); glVertex3f(1, 1, 1); glVertex3f(1, 1, -1); glVertex3f(-1, 1, -1)
        glVertex3f(-1, -1, -1); glVertex3f(1, -1, -1); glVertex3f(1, -1, 1); glVertex3f(-1, -1, 1)
        glEnd()
        glEnable(GL_LIGHTING)
        glPopMatrix()

    def game_loop(self):
        self.init_opengl()
        self.setup_world()
        
        while self.playing:
            while glGetError() != GL_NO_ERROR: pass
            dt = self.clock.tick(FPS) / 1000.0 
            
            current_ticks = pygame.time.get_ticks()
            seconds_elapsed = (current_ticks - self.start_ticks) / 1000.0
            remaining_time = TIME_LIMIT - seconds_elapsed
            
            if remaining_time <= 0:
                self.game_over(win=False, final_time=TIME_LIMIT)
                return 

            if pygame.mouse.get_focused(): self.player.handle_mouse(WIDTH, HEIGHT)
            self.check_events()
            
            if self.ESCAPE_KEY:
                self.playing = False
                pygame.event.set_grab(False); pygame.mouse.set_visible(True)
                pygame.display.quit()
                pygame.display.init()
                
                self.window = pygame.display.set_mode((WIDTH, HEIGHT), pygame.FULLSCREEN)
                
                self.menu = Menu(self)
                self.ENTER_KEY = False
                return

            self.update(dt)
            if not self.playing: return 
            self.draw()

    def game_over(self, win, final_time=0.0):
        self.playing = False
        
        pygame.event.set_grab(False)
        pygame.mouse.set_visible(True)
        
        pygame.display.quit()
        pygame.display.init()
        
        self.window = pygame.display.set_mode((WIDTH, HEIGHT), pygame.FULLSCREEN)
        w_real, h_real = self.window.get_size()
        
        bg_img = None
        try:
            bg_img = pygame.image.load(os.path.join("img", "menu.jpg"))
            bg_img = pygame.transform.scale(bg_img, (w_real, h_real))
        except: pass

        font = pygame.font.SysFont('Arial', 64, bold=True)
        small_font = pygame.font.SysFont('Arial', 32)
        
        time_text = None
        if win:
            text = font.render("VICTORY!", True, TITLE_GRAY)
            subtext = small_font.render(f"Cubes Collected: {self.score}", True, TEXT_GRAY)
            time_text = small_font.render(f"Time: {final_time:.2f} seconds", True, SILVER)
        else:
            text = font.render("GAME OVER", True, DESC_GRAY)
            subtext = small_font.render("Time's up!", True, TEXT_GRAY)
            
        waiting = True
        while waiting:
            if bg_img: self.window.blit(bg_img, (0, 0))
            else: self.window.fill(BLACK)
            
            rect = text.get_rect(center=(w_real//2, h_real//2 - 40))
            self.window.blit(text, rect)
            
            rect_sub = subtext.get_rect(center=(w_real//2, h_real//2 + 20))
            self.window.blit(subtext, rect_sub)
            
            if time_text:
                rect_time = time_text.get_rect(center=(w_real//2, h_real//2 + 60))
                self.window.blit(time_text, rect_time)
            
            info = small_font.render("Press ENTER for Menu", True, DESC_GRAY)
            self.window.blit(info, (w_real//2 - info.get_width()//2, h_real - 80))
            
            pygame.display.flip()
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT: 
                    waiting = False; self.running = False
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_RETURN or event.key == pygame.K_ESCAPE: 
                        waiting = False
        
        self.menu = Menu(self)

    def main_loop(self):
        while self.running:
            self.menu.display_menu()
            self.game_loop()

if __name__ == "__main__":
    g = Game()
    g.main_loop()
    pygame.quit()
    sys.exit()