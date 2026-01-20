import pygame
import os
from settings import *

class Menu:
    def __init__(self, game):
        self.game = game
        
        self.w, self.h = self.game.window.get_size()
        self.mid_w, self.mid_h = self.w / 2, self.h / 2
        
        scale_factor = min(self.w / 800, self.h / 600)
        self.title_size = int(70 * scale_factor)
        self.item_size = int(30 * scale_factor)
        self.offset = int(-150 * scale_factor)
        self.spacing = int(50 * scale_factor)
        
        self.run_display = True
        
        self.hitbox_w = 300 * scale_factor
        self.hitbox_h = 40 * scale_factor
        
        self.cursor_rect = pygame.Rect(0, 0, self.item_size, self.item_size)

        try:
            self.bg_img = pygame.image.load(os.path.join("img", "menu.jpg"))
            self.bg_img = pygame.transform.scale(self.bg_img, (self.w, self.h))
        except:
            self.bg_img = None

        self.state = 'Start'
        
        self.startx, self.starty = self.mid_w, self.mid_h
        self.instrx, self.instry = self.mid_w, self.mid_h + self.spacing
        self.quitx, self.quity = self.mid_w, self.mid_h + (self.spacing * 2)
        
        self.cursor_rect.midtop = (self.startx + self.offset, self.starty)

    def draw_text(self, text, size, x, y, color=TEXT_GRAY):
        font = pygame.font.SysFont('Arial', size, bold=True)
        text_surface = font.render(text, True, color)
        text_rect = text_surface.get_rect()
        text_rect.center = (x, y)
        self.game.window.blit(text_surface, text_rect)

    def draw_cursor(self):
        self.draw_text('->', self.item_size, self.cursor_rect.x, self.cursor_rect.y, WHITE)

    def draw_background(self):
        if self.bg_img:
            self.game.window.blit(self.bg_img, (0, 0))
        else:
            self.game.window.fill(BLACK)

    def blit_screen(self):
        self.draw_background()
        self.draw_text('EscapeRoom 3D', self.title_size, self.mid_w, self.mid_h - (self.spacing * 4), TITLE_GRAY)
        
        self.draw_text('Start Game', self.item_size, self.startx, self.starty, TEXT_GRAY)
        self.draw_text('Instructions', self.item_size, self.instrx, self.instry, TEXT_GRAY)
        self.draw_text('Exit', self.item_size, self.quitx, self.quity, TEXT_GRAY)
        
        self.draw_cursor()
        pygame.display.update()

    def display_menu(self):
        self.run_display = True
        while self.run_display:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.game.running = False
                    self.run_display = False
                
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_RETURN:
                        self.activate_selection()
                    if event.key == pygame.K_DOWN:
                        self.move_cursor_key(1)
                    if event.key == pygame.K_UP:
                        self.move_cursor_key(-1)
                    if event.key == pygame.K_ESCAPE:
                        self.game.running = False
                        self.run_display = False

                if event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1: 
                        self.check_mouse_click()

            self.check_mouse_hover()
            self.blit_screen()

    def move_cursor_key(self, direction):
        if self.state == 'Start':
            if direction == 1: self.state = 'Instructions'
            else: self.state = 'Exit'
        elif self.state == 'Instructions':
            if direction == 1: self.state = 'Exit'
            else: self.state = 'Start'
        elif self.state == 'Exit':
            if direction == 1: self.state = 'Start'
            else: self.state = 'Instructions'
        self.update_cursor_pos()

    def update_cursor_pos(self):
        if self.state == 'Start':
            self.cursor_rect.midtop = (self.startx + self.offset, self.starty)
        elif self.state == 'Instructions':
            self.cursor_rect.midtop = (self.instrx + self.offset, self.instry)
        elif self.state == 'Exit':
            self.cursor_rect.midtop = (self.quitx + self.offset, self.quity)

    def check_mouse_hover(self):
        mx, my = pygame.mouse.get_pos()
        if abs(mx - self.startx) < self.hitbox_w/2 and abs(my - self.starty) < self.hitbox_h/2:
            self.state = 'Start'
            self.update_cursor_pos()
        elif abs(mx - self.instrx) < self.hitbox_w/2 and abs(my - self.instry) < self.hitbox_h/2:
            self.state = 'Instructions'
            self.update_cursor_pos()
        elif abs(mx - self.quitx) < self.hitbox_w/2 and abs(my - self.quity) < self.hitbox_h/2:
            self.state = 'Exit'
            self.update_cursor_pos()

    def check_mouse_click(self):
        mx, my = pygame.mouse.get_pos()
        target_y = 0
        if self.state == 'Start': target_y = self.starty
        elif self.state == 'Instructions': target_y = self.instry
        elif self.state == 'Exit': target_y = self.quity
        
        if abs(mx - self.mid_w) < self.hitbox_w/2 and abs(my - target_y) < self.hitbox_h/2:
            self.activate_selection()

    def activate_selection(self):
        if self.state == 'Start':
            self.game.playing = True
            self.run_display = False
        elif self.state == 'Instructions':
            self.display_instructions()
        elif self.state == 'Exit':
            self.game.running = False
            self.run_display = False

    def display_instructions(self):
        run_instr = True
        while run_instr:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.game.running = False
                    run_instr = False
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE or event.key == pygame.K_BACKSPACE:
                        run_instr = False
            
            self.draw_background()
            s = pygame.Surface((self.w - 100, self.h - 100))
            s.set_alpha(200)
            s.fill(BLACK)
            self.game.window.blit(s, (50, 50))
            
            self.draw_text('INSTRUCTIONS', self.title_size, self.mid_w, self.mid_h - (self.h * 0.3), TITLE_GRAY)
            
            controls = [
                "CONTROLS:",
                "W, A, S, D  -  Move",
                "SPACE  -  Jump",
                "SHIFT  -  Sprint",
                "E - Interact / Press Button",
                "",
                "OBJECTIVE:",
                "Find the BUTTON to open the door,",
                "collect items and enter the VOID!"
            ]
            
            start_y = self.mid_h - (self.h * 0.15)
            line_spacing = self.spacing * 0.7
            
            for line in controls:
                self.draw_text(line, int(self.item_size * 0.8), self.mid_w, start_y, TEXT_GRAY)
                start_y += line_spacing
                
            self.draw_text("Press ESC to return", int(self.item_size * 0.7), self.mid_w, self.h - 50, DESC_GRAY)
            
            pygame.display.update()