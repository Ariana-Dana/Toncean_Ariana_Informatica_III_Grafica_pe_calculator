import pygame
import math
from settings import *

class Player:
    def __init__(self):
        self.reset()
        
    def reset(self):
        self.x = 2.0
        self.z = 2.0
        self.y = 0.0
        self.yaw = 0.0
        self.pitch = 0.0
        self.vel_y = 0
        self.on_ground = True
        self.bob_angle = 0.0
        self.bob_offset_y = 0.0
        self.W = self.S = self.A = self.D = self.SHIFT = self.SPACE = False

    def handle_input(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_w: self.W = True
            if event.key == pygame.K_s: self.S = True
            if event.key == pygame.K_a: self.A = True
            if event.key == pygame.K_d: self.D = True
            if event.key == pygame.K_LSHIFT: self.SHIFT = True
            if event.key == pygame.K_SPACE: self.SPACE = True
        elif event.type == pygame.KEYUP:
            if event.key == pygame.K_w: self.W = False
            if event.key == pygame.K_s: self.S = False
            if event.key == pygame.K_a: self.A = False
            if event.key == pygame.K_d: self.D = False
            if event.key == pygame.K_LSHIFT: self.SHIFT = False
            if event.key == pygame.K_SPACE: self.SPACE = False

    def handle_mouse(self, width, height):
        mx, my = pygame.mouse.get_pos()
        dx = mx - width // 2
        dy = my - height // 2
        
        self.yaw += dx * MOUSE_SENSITIVITY * 1
        self.pitch -= dy * MOUSE_SENSITIVITY * 1
        
        if self.pitch > 89: self.pitch = 89
        if self.pitch < -89: self.pitch = -89
        
        pygame.mouse.set_pos(width // 2, height // 2)

    def check_collision(self, x, z, door_state_open):
        margin = 0.35 
        check_points = [(x, z), (x + margin, z), (x - margin, z), (x, z + margin), (x, z - margin)]
        for px, pz in check_points:
            col = int(round(px / 2))
            row = int(round(pz / 2))
            if row < 0 or row >= len(MAZE_MAP) or col < 0 or col >= len(MAZE_MAP[0]): return True 
            tile = MAZE_MAP[row][col]
            
            if tile in ['1', '-', '|']: return True 
            if tile == 'E': return True
            if tile == 'D' and not door_state_open: return True
            if tile == 'C' and self.y < 1.0: return True
        return False

    def get_obstacle_height(self, x, z):
        col = int(round(x / 2)); row = int(round(z / 2))
        if 0 <= row < len(MAZE_MAP) and 0 <= col < len(MAZE_MAP[0]):
            if MAZE_MAP[row][col] == 'C': return 1.0
        return None

    def update(self, dt, door_open_height):
        move_speed = (SPEED * 2 if self.SHIFT else SPEED) * dt
        rad = math.radians(self.yaw)
        forward_x = math.sin(rad); forward_z = -math.cos(rad)
        right_x = math.cos(rad); right_z = math.sin(rad)
        
        dx = 0; dz = 0
        is_moving = False
        if self.W: dx += forward_x; dz += forward_z; is_moving = True
        if self.S: dx -= forward_x; dz -= forward_z; is_moving = True
        if self.A: dx -= right_x; dz -= right_z; is_moving = True
        if self.D: dx += right_x; dz += right_z; is_moving = True

        length = math.sqrt(dx*dx + dz*dz)
        if length > 0: 
            dx = (dx / length) * move_speed
            dz = (dz / length) * move_speed

        is_door_open = door_open_height > 2.0
        if not self.check_collision(self.x + dx, self.z, is_door_open): self.x += dx
        if not self.check_collision(self.x, self.z + dz, is_door_open): self.z += dz

        if is_moving and self.on_ground:
            self.bob_angle += 15.0 * dt
            self.bob_offset_y = math.sin(self.bob_angle) * 0.1
        else:
            self.bob_offset_y = self.bob_offset_y * 0.9

        obs_height = self.get_obstacle_height(self.x, self.z)
        
        col = int(round(self.x / 2)); row = int(round(self.z / 2))
        tile_under = MAZE_MAP[row][col] if 0 <= row < len(MAZE_MAP) else '1'

        if tile_under == 'X':
            self.vel_y -= GRAVITY * dt; self.y += self.vel_y * dt
            if self.y < -5.0: self.reset()
        elif obs_height is not None and self.y <= obs_height + 0.1:
            self.y = obs_height; self.vel_y = 0; self.on_ground = True
            if self.SPACE: self.vel_y = JUMP_STRENGTH; self.on_ground = False
        else:
            if self.SPACE and self.on_ground: self.vel_y = JUMP_STRENGTH; self.on_ground = False
            self.vel_y -= GRAVITY * dt; self.y += self.vel_y * dt
            if self.y <= 0: self.y = 0; self.vel_y = 0; self.on_ground = True