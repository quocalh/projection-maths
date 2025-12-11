import numpy as np
from pygame.locals import *
import pygame as pg
WIDTH = 800
HEIGHT = 800
VERTEX_RADIUS = 10
FPS = 0

def Yaw(radian: float):
    cos = np.cos(radian)
    sin = np.sin(radian)
    return np.array([
        [   cos     ,   -sin    ,   0       ,   0   ],
        [   sin     ,   cos     ,   0       ,   0   ],
        [   0       ,   0       ,   1       ,   0   ],
        [   0       ,   0       ,   0       ,   1   ],
    ], dtype = np.float64)

def Pitch(radian: float):
    cos = np.cos(radian)
    sin = np.sin(radian)
    return np.array([
        [   cos     ,   0   ,   sin     ,   0   ],
        [   0       ,   1   ,   0       ,   0   ],
        [   -sin    ,   0   ,   cos     ,   0   ],
        [   0       ,   0   ,   0       ,   1   ],
    ], dtype = np.float64)

def Roll(radian: float):
    cos = np.cos(radian)
    sin = np.sin(radian)
    return np.array([
        [   1       ,   0   ,   0       ,   0   ],
        [   0       ,   cos ,   -sin    ,   0   ],
        [   0       ,   sin ,   cos     ,   0   ],
        [   0       ,   0   ,   0       ,   1   ],
    ], dtype = np.float64)

class PerspectiveBounds:
    __slots__ = ("zn", "zf",
                 "tn", "tf", 
                 "bn", "bf", 
                 "rn", "rf", 
                 "ln", "lf",
                 )
    def __init__(self, z_near = 10, z_far = 20,
                 top_near = 10, top_far = 12, 
                 bottom_near = -10, bottom_far = -12,
                 right_near = 10, right_far = 12,
                 left_near = -10, left_far = -12,
    ) -> None:
        self.zn = z_near
        self.zf = z_far

        self.tn = top_near 
        self.tf = top_far

        self.bn = bottom_near
        self.bf = bottom_far

        self.rn = right_near
        self.rf = right_far

        self.ln = left_near
        self.lf = left_far
    
class OrthogonalBounds:
    __slots__ = ("n", "f", 
                 "t", "b",
                 "l", "r"
                 )
    def __init__(self, near = 10, far = 200,
                 top = 20, bottom = -20,
                 left = -20, right = 20, 
                 ):
        self.n = near
        self.f = far
        self.b = bottom
        self.t = top
        self.l = left
        self.r = right

class Camera:
    def __init__(self, position = (0, 0, -4, 0)):
        self.pos: np.ndarray = np.array(position, dtype = np.float64)
        self.orientation: np.ndarray = np.array([0, 0, 1], dtype = np.float64)
        
        self.velocity = 20
        self.original_velocity = 20

        self.world_normal: np.ndarray = np.array([0, 1, 0], dtype = np.float64)
        
        self.lookingSensitivity = 10
        self.rotMat = self.getRotMat

    @property
    def getRight(self):
        # check case: (0, 1, 0) x (0, 0, 1) = (1, 0, 0)
        
        cross = np.cross(self.world_normal, self.orientation)
        return cross / np.linalg.norm(cross)

    @property
    def getRotMat(self):
        o = self.orientation
        r = self.getRight
        u = np.cross(o, r)
        return np.array([
                [   r[0]    ,   u[0]    ,   o[0]    ,   0   ],
                [   r[1]    ,   u[1]    ,   o[1]    ,   0   ],
                [   r[2]    ,   u[2]    ,   o[2]    ,   0   ],
                [   0       ,   0       ,   0       ,   1   ],
        ], dtype = np.float64)

    def getMouseInput(self, dt: float):

        rel = pg.mouse.get_rel()
        # Be cautious here: dy in this case should be -dy (the roll rotation turns down as you move up)
        # but since when the mouse moves toward, it results in a negative dy (pygame y-coord is flipped -> need not to do anything
        dx = rel[0] * dt * self.lookingSensitivity
        dy = rel[1] * dt * self.lookingSensitivity
        
        rotMat = self.getRotMat
        # performing an extrinsic rot
        # (will turn it into intrinsic by in transformation)
        # i dont try to make it intrinsic already because i got some experiments i have to do with it
        Roll_dy = Roll(dy)
        rotMat = np.dot(rotMat, Roll_dy)
        rotMat = np.dot(rotMat, Pitch(dx))
        
        # NOTE: remember to clamp the y axis (mat mult - 2nd layer else if -> discard check)
        self.orientation[0] = rotMat[0][2]
        self.orientation[1] = rotMat[1][2]
        self.orientation[2] = rotMat[2][2]

        self.rotMat = rotMat

    def getKeyInput(self, dt: float):
        keys = pg.key.get_pressed()
        right = self.getRight
        if keys[K_LSHIFT]:
            self.velocity *= 2

        if keys[K_w]:
            self.pos[0] += self.orientation[0] * self.velocity * dt
            self.pos[1] += self.orientation[1] * self.velocity * dt
            self.pos[2] += self.orientation[2] * self.velocity * dt

        if keys[K_s]:
            self.pos[0] -= self.orientation[0] * self.velocity * dt
            self.pos[1] -= self.orientation[1] * self.velocity * dt
            self.pos[2] -= self.orientation[2] * self.velocity * dt

        if keys[K_a]:
            self.pos[0] -= right[0] * self.velocity * dt
            self.pos[1] -= right[1] * self.velocity * dt
            self.pos[2] -= right[2] * self.velocity * dt

        if keys[K_d]:
            self.pos[0] += right[0] * self.velocity * dt
            self.pos[1] += right[1] * self.velocity * dt
            self.pos[2] += right[2] * self.velocity * dt
        
        if keys[K_SPACE]:
            self.pos[1] += 1 * self.velocity * dt
        if keys[K_LCTRL]:
            self.pos[1] -= 1 * self.velocity * dt

        self.velocity = self.original_velocity

    def WorldSpaceToClipSpace(self, v4: np.ndarray) -> np.ndarray:
        raise "The object is a parent object, which poses no explicit method to project vector4 points -> try to use their offsprings"
    
    def ClipSpaceToScreenSpace(self, v4: np.ndarray, scr_width: int, scr_height: int):
        """ FOR NOW, THE FUNCTION WILL ONLY EXTRACT THE X AND Y VALUE, DISCARDING Z AND W VALUE"""
        # changing the range from [-1, 1] into [0, 1] in both x- and y-axis
        v4[0] = (v4[0] + 1) / 2 * scr_width
        # v4[1] has been changed into -v4[1] due to the fact that the pygame y-coordinate is flipped 
        v4[1] = (-v4[1] + 1) / 2 * scr_height
        return v4 


class PerspectiveCamera(Camera):
    def __init__(self, position = (0, 0, -6, 0), perspective_bounds = PerspectiveBounds()):
        super().__init__(position)
        self.perspective_bounds: PerspectiveBounds = perspective_bounds

        # they doesnt need to compute this every loop...
        b = self.perspective_bounds
        ax = 2 * b.zn / (b.rn - b.ln)
        ay = 2 * b.zn / (b.tn - b.bn)  
        az = 2 / (b.zf - b.zn)
        bx = (b.ln + b.rn) / (b.ln - b.rn)
        by = (b.tn + b.bn) / (b.bn - b.tn)
        bz = (b.zn + b.zf) / (b.zn - b.zf)

        self.projection_matrix = np.array([
            [   ax  ,   0   ,   0   ,   bx  ],
            [   0   ,   ay  ,   0   ,   by  ],
            [   0   ,   0   ,   az  ,   bz  ],
            [   0   ,   0   ,   0   ,   1   ],
        ], dtype = np.float64)

    def WorldSpaceToClipSpace(self, v4: np.ndarray) -> np.ndarray:

        def z_division(v4: np.ndarray):
            v4[0] = v4[0] / v4[2] # turn x into x/z
            v4[1] = v4[1] / v4[2] # likewise
            return v4
        
        # intrinsic means regard the player as the center, the origin of the coordinates
        # translation (intrinsic translation) - (update: dont use that term, but in the perspective context, i think it is still fine)
        v4 = v4 - self.pos
        # rotation : self.rotMat.T means intrinsic rotation (update: no you dumbfuck - it means rotate by an opposite rotation)
        # (we want to see the world through the camera's eye -> we need to inverse the rot mat (inverse the rotation) (yes, correct)
        v4 = np.dot(self.rotMat.T, v4)

        # the mat has already been computed, formulas and derivations are stored in my tablet
        v4 = z_division(v4)
        return np.dot(self.projection_matrix, v4)
        
    
    def Projecting(self, surface: pg.surface.Surface, 
                   v4: np.ndarray, 
                   color: tuple[int] = (0, 50, 255), 
                   scr_width: int = WIDTH, 
                   scr_height: int = HEIGHT) -> None:
        
        v4 = self.WorldSpaceToClipSpace(v4)
        v4 = self.ClipSpaceToScreenSpace(v4, scr_width, scr_height)

        pg.draw.circle(surface, color, v4[:2], VERTEX_RADIUS)
        

class OrthogonalCamera(Camera):
    def __init__(self, position = (0, 0, -6, 0), orthogonal_bounds = OrthogonalBounds()):
        super().__init__(position)
        self.orthogonal_bounds = orthogonal_bounds

        b = self.orthogonal_bounds # abbreviation
        ax = 2 / (b.r - b.l)
        ay = 2 / (b.t - b.b)
        az = 2 / (b.n - b.f)
        bx = (b.l + b.r) / (b.l - b.r)
        by = (b.t + b.b) / (b.b - b.t)
        bz = (b.n + b.f) / (b.n - b.f)

        self.projection_matrix = np.array([
            [   ax  ,   0   ,   0   ,   bx  ],
            [   0   ,   ay  ,   0   ,   by  ],
            [   0   ,   0   ,   az  ,   bz  ],
            [   0   ,   0   ,   0   ,   1   ],
        ], dtype = np.float64)

    def WorldSpaceToClipSpace(self, v4: np.ndarray):
        # translation (intrinsic)
        v4 = v4 - self.pos
        # rotation (intrinsic)
        # future note [17/11/25], calling it intrinsic is just misleading, since we deploy the mat with no interest in twisting the whole reference frame
        # after all, transpose mattrix doesn't flip the rotation order (it does but comes with inverted in angles), but give an opposite rotation (desired result)
        # to be precise, what we are doing - i would only call it perspective transformation
            # which means translating the object in a way that relative to the camera
                # and then apply inverse rotation (if you look to the right, mathematically and intuitively, the world will rotate to the left)
            # so to see the world in the perspective of the camera 
                # -> given P (world coord random points), Q (camera's position) belong to R^3 and M (view mat of the camera):
             # P_in_perspective = (P - Q) * M^(-1) // translate first, inverse rotate later (with orthogonality it can be either a transpose or an inverse) 

        # translate it, turn the view mat into intrinsic the mult it toghether 
        # return self._proj_mat @ self.get_view_mat.T @ self.Translate(-self._pos)

        # TL;DR: what you just do is "translate the point from world space to perspective space of the camera", not performing an intrinsic rotation here (we will get back to it when i done my linear algebra)
            # self.rotMat.T means you just only rotate the points in the opposite rotation, which is desired in our case
                # pinky promiste me about not using the term "intrinsic" to call this transformation again)))
        v4 = np.dot(self.rotMat.T, v4)
        # projection
        return np.dot(self.projection_matrix, v4)

    def Projecting(self, surface: pg.surface.Surface, 
                   v4: np.ndarray, 
                   color: tuple[int] = (0, 50, 255), 
                   scr_width: int = WIDTH, 
                   scr_height: int = HEIGHT) -> None:
        
        v4 = self.WorldSpaceToClipSpace(v4)
        v4 = self.ClipSpaceToScreenSpace(v4, scr_width, scr_height)

        pg.draw.circle(surface, color, v4[:2], VERTEX_RADIUS)
