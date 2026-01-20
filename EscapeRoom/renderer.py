import pygame
import os
from OpenGL.GL import *
from OpenGL.GLU import *
from settings import *

class Renderer:
    def __init__(self):
        self.wall_texture_id = self.load_texture("wall.jpg")
        self.floor_texture_id = self.load_texture("floor.jpg")

    def load_texture(self, filename):
        path = os.path.join("img", filename)
        if not os.path.exists(path): return None
        try:
            textureSurface = pygame.image.load(path).convert_alpha()
            textureData = pygame.image.tostring(textureSurface, "RGB", 1)
            width = textureSurface.get_width()
            height = textureSurface.get_height()

            tex_id = glGenTextures(1)
            glBindTexture(GL_TEXTURE_2D, tex_id)
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR_MIPMAP_LINEAR)
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_REPEAT)
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_REPEAT)
            gluBuild2DMipmaps(GL_TEXTURE_2D, GL_RGB, width, height, GL_RGB, GL_UNSIGNED_BYTE, textureData)
            return tex_id
        except: return None

    def draw_textured_cube(self, x, y, z, sx, sy, sz, texture_id):
        if texture_id:
            glEnable(GL_TEXTURE_2D) 
            glBindTexture(GL_TEXTURE_2D, texture_id) 
            glColor3f(1, 1, 1)
        else:
            glDisable(GL_TEXTURE_2D) 
            glColor3f(0.5, 0.5, 0.5)

        glPushMatrix()
        glTranslatef(x, y, z)
        glScalef(sx, sy, sz)
        glBegin(GL_QUADS)
        
        rep_x, rep_y, rep_z = sx * 0.5, sy * 0.5, sz * 0.5
        
        glNormal3f(0, 0, 1); glTexCoord2f(0, 0); glVertex3f(-1, -1, 1); glTexCoord2f(rep_x, 0); glVertex3f(1, -1, 1); glTexCoord2f(rep_x, rep_y); glVertex3f(1, 1, 1); glTexCoord2f(0, rep_y); glVertex3f(-1, 1, 1)
        glNormal3f(0, 0, -1); glTexCoord2f(rep_x, 0); glVertex3f(1, -1, -1); glTexCoord2f(0, 0); glVertex3f(-1, -1, -1); glTexCoord2f(0, rep_y); glVertex3f(-1, 1, -1); glTexCoord2f(rep_x, rep_y); glVertex3f(1, 1, -1)
        glNormal3f(-1, 0, 0); glTexCoord2f(0, 0); glVertex3f(-1, -1, -1); glTexCoord2f(rep_z, 0); glVertex3f(-1, -1, 1); glTexCoord2f(rep_z, rep_y); glVertex3f(-1, 1, 1); glTexCoord2f(0, rep_y); glVertex3f(-1, 1, -1)
        glNormal3f(1, 0, 0); glTexCoord2f(0, 0); glVertex3f(1, -1, 1); glTexCoord2f(rep_z, 0); glVertex3f(1, -1, -1); glTexCoord2f(rep_z, rep_y); glVertex3f(1, 1, -1); glTexCoord2f(0, rep_y); glVertex3f(1, 1, 1)
        glNormal3f(0, 1, 0); glTexCoord2f(0, 0); glVertex3f(-1, 1, 1); glTexCoord2f(rep_x, 0); glVertex3f(1, 1, 1); glTexCoord2f(rep_x, rep_z); glVertex3f(1, 1, -1); glTexCoord2f(0, rep_z); glVertex3f(-1, 1, -1)
        glNormal3f(0, -1, 0); glVertex3f(-1, -1, -1); glVertex3f(1, -1, -1); glVertex3f(1, -1, 1); glVertex3f(-1, -1, 1)
        glEnd()
        glPopMatrix()

    def draw_color_cube(self, x, y, z, sx, sy, sz, color):
        glDisable(GL_TEXTURE_2D)
        glPushMatrix()
        glTranslatef(x, y, z)
        glScalef(sx, sy, sz)
        glColor3fv(color)
        glBegin(GL_QUADS)
        glNormal3f(0,0,1); glVertex3f(-1,-1,1); glVertex3f(1,-1,1); glVertex3f(1,1,1); glVertex3f(-1,1,1)
        glNormal3f(0,0,-1); glVertex3f(1,-1,-1); glVertex3f(-1,-1,-1); glVertex3f(-1,1,-1); glVertex3f(1,1,-1)
        glNormal3f(-1,0,0); glVertex3f(-1,-1,-1); glVertex3f(-1,-1,1); glVertex3f(-1,1,1); glVertex3f(-1,1,-1)
        glNormal3f(1,0,0); glVertex3f(1,-1,1); glVertex3f(1,-1,-1); glVertex3f(1,1,-1); glVertex3f(1,1,1)
        glNormal3f(0,1,0); glVertex3f(-1,1,1); glVertex3f(1,1,1); glVertex3f(1,1,-1); glVertex3f(-1,1,-1)
        glNormal3f(0,-1,0); glVertex3f(-1,-1,-1); glVertex3f(1,-1,-1); glVertex3f(1,-1,1); glVertex3f(-1,-1,1)
        glEnd()
        glPopMatrix()