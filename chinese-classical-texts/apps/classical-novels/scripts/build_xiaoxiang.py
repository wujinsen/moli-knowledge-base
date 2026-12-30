"""用独立的 Python + bpy 进程制作潇湘馆、通行数据与室内外 Cycles 样片。"""
import argparse
import json
from math import atan2, cos, pi, sin, tan, tau
from pathlib import Path
from random import Random

import bpy
from mathutils import Vector

from _xiaoxiang_materials import paint_atlas, prepare_surfaces, textiles
from _xiaoxiang_mesh import Batch, bake_and_tint, blender, export_glb, show_vertex_colors


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "src" / "data"
OUTPUT = ROOT / "public" / "honglou" / "scene3d"
RNG = Random(172340)
TIMBER, PLASTER, STONE, ROCK, GROUND, TILE, GOLD, SILK, LAMP, LEAF, WATER, CERAMIC, INK = [
    Batch(name) for name in ("Timber", "Limewash", "Paving", "Limestone", "Grove", "GreyTile",
                             "Bronze", "RicePaper", "Lamp", "Foliage", "Water", "Porcelain", "Ornament")
]
CANE = Batch("Cane")
GAUZE, GLASS, CLOTH, MAT = [Batch(name) for name in ("WindowSilk", "Glass", "Brocade", "FloorMat")]
BATCHES = [TIMBER, PLASTER, STONE, ROCK, GROUND, TILE, GOLD, SILK, LAMP, LEAF, WATER, CERAMIC,
           INK, CANE, CLOTH, MAT, GAUZE, GLASS]
WALLS, WATERLINE, BRIDGES = [], [], []
BRASS, TEAK, DARK, JADE = 0xd7aa5e, 0xe3c7a1, 0x9e8470, 0x285046
# 第 17 回只确定三间相通、里间出后院。读书在西、寝居在东及以下尺寸是复原选择。
DIVIDER, REAR_DOOR, DOOR_WIDTH, REAR_WALL = 2.02, 3.04, 1.28, -12.5
VIEWS = {
    "gate": {"x": 0, "z": 15.95, "pitch": 0.016, "yaw": 0},
    "court": {"x": 0, "z": 9.85, "pitch": 0.07, "yaw": 0},
    "study": {"x": 0, "z": -0.67, "pitch": -0.105, "yaw": -0.055},
    "desk": {"x": -2.854, "z": -3.48, "pitch": -0.212, "yaw": 2.79},
    "bedroom": {"x": 2.106, "z": -1.808, "pitch": -0.09, "yaw": -1.115},
    "rear": {"x": REAR_DOOR+0.18, "z": -6.88, "pitch": 0.102, "yaw": 0.817},
}
EYE, FOV = 1.64, 58
DAIYU = (0.62, -3.66)


def obstacle(x, z, w, d, fixture=None):
    rect = dict(x=round(x, 4), z=round(z, 4), width=round(w, 4), depth=round(d, 4))
    if fixture:
        rect["fixture"] = fixture
    WALLS.append(rect)


def post(x, z, height, radius=0.145):
    obstacle(x, z, radius * 2, radius * 2)
    STONE.spindle((x, 0.11, z), (x, 0.54, z),
                  [(t, r*radius) for t, r in [(0, 1.72), (0.12, 1.72), (0.16, 1.49), (0.28, 1.45),
                                              (0.41, 1.27), (0.65, 1.5), (0.8, 1.46), (0.9, 1.22), (1, 1.17)]],
                  0xcacbc2, 24)
    TIMBER.rod((x, 0.49, z), (x, height, z), radius, 0xe69b80, 24, radius * 0.91)
    for y, h in [(0.515, 0.038), (height-0.23, 0.068), (height-0.32, 0.013)]:
        GOLD.rod((x, y, z), (x, y+h, z), radius+0.004, BRASS, 20)


def lantern(x, y, z, size=1):
    # 上下束口的绢灯，肋条随灯身曲线收分。
    shape = [(0, 0.116), (0.07, 0.19), (0.2, 0.24), (0.41, 0.26),
             (0.59, 0.26), (0.8, 0.24), (0.93, 0.19), (1, 0.116)]
    half = 0.33 * size
    LAMP.spindle((x, y-half, z), (x, y+half, z), [(t, r*size) for t, r in shape], 0xe15025, 28)
    for i in range(16):
        a = tau * i / 16
        ribs = [(x+cos(a)*(r+0.002)*size, y+(t*2-1)*half, z+sin(a)*(r+0.002)*size) for t, r in shape]
        for p, q in zip(ribs, ribs[1:]):
            GOLD.rod(p, q, 0.005*size, 0xb07639, 4)
    for sign in (-1, 1):
        c = y + sign * half
        GOLD.rod((x, c-0.033, z), (x, c+0.033, z), size*0.136, BRASS, 20)
    TIMBER.rod((x, y+half, z), (x, y+half+0.47, z), 0.013, DARK)
    GOLD.rod((x, y-half, z), (x, y-half-0.11, z), 0.034, BRASS)
    for i in range(9):
        a = i * tau/9
        SILK.rod((x, y-half-0.09, z), (x+0.046*cos(a), y-half-0.32*size, z+0.046*sin(a)), 0.01, 0xbc3923, 4)


def roof(x, y, z, w, d, h, detailed=False):
    """四坡起翘：筒瓦逐垄沿曲线排布，檐口另做瓦当、滴水与椽头。"""
    kick = min(w, d) * 0.062
    count = max(10, int(w / (0.204 if detailed else 0.29)))
    rows = 16 if detailed else 7

    def surface(u, t, side):
        return (x + w * 0.5 * u * (1-0.27*t),
                y + h * (0.42*t + 0.58*t*t) + kick * u**6 * (1-t)**2,
                z + side * d * 0.5 * (1-t))

    for side in (1, -1):
        us = [side * (2*i/count - 1) for i in range(count+1)]
        TILE.grid([[surface(u, j/rows, side) for u in us] for j in range(rows+1)], 0x384143)
        for i, u in enumerate(us):
            course = []
            for j in range(rows+1):
                t = j/rows
                px, py, pz = surface(u, t, side)
                # 每一排瓦下缘略高，近看能读出压叠关系。
                for delta in ([0.0, 0.012] if detailed and 0 < j < rows else [0.0]):
                    r = (0.068 if detailed else 0.081) * (1-0.25*t) + delta
                    course.append([(px+side*r*cos(k*pi/5), py+r*sin(k*pi/5), pz+side*delta) for k in range(6)])
            TILE.grid(course, RNG.choice([0x475356, 0x505959, 0x414c50, 0x546162]))
            px, py, pz = surface(u, 0, side)
            if detailed:
                TILE.rod((px, py, pz-side*0.02), (px, py, pz+side*0.046), 0.077, 0x465155, 14)
                TILE.rod((px, py, pz+side*0.046), (px, py, pz+side*0.052), 0.052, 0x717b79, 12)
                TILE.rod((px, py, pz+side*0.052), (px, py, pz+side*0.056), 0.035, 0x303b40, 8)
                if i < count:
                    mid = (u+us[i+1])/2
                    mx, my, mz = surface(mid, 0, side)
                    TILE.face([(px, py, pz), (mx, my-0.134, mz), surface(us[i+1], 0, side)], 0x414d4e)
            if i % 2 == 0:
                TIMBER.beam((px, py-0.17, pz-side*0.02), (px, py+0.1, pz-side*0.95), 0.115, 0.12, TEAK, 0.012)
                TILE.box(px, py-0.166, pz-side*0.024, 0.11, 0.116, 0.042, JADE)
            if i:
                qx, qy, qz = surface(us[i-1], 0, side)
                TIMBER.beam((qx, qy-0.105, qz-side*0.15), (px, py-0.105, pz-side*0.15), 0.174, 0.195, DARK)

        for end in (-1, 1):
            pts = [surface(end, j/rows, side) for j in range(rows+1)]
            for a, b in zip(pts, pts[1:]):
                TILE.rod(a, b, 0.112, 0x455356, 10)
    for end in (-1, 1):
        TILE.grid([[surface(end, j/rows, 1), surface(end, j/rows, -1)] for j in range(rows+1)], 0x384848)
        pts = [(x+end*w*(0.35+0.067*t), y+h+0.105+0.38*t*t, z) for t in (0, 0.3, 0.56, 0.8, 1)]
        for a, b in zip(pts, pts[1:]):
            TILE.rod(a, b, 0.106, 0x354347)
    TILE.box(x, y+h, z, w*0.735, 0.24, 0.23, 0x505856, 0.036)
    TILE.rod((x-w*0.37, y+h+0.13, z), (x+w*0.37, y+h+0.13, z), 0.108, 0x354347)


def gate():
    # 月洞门是贯穿墙厚的真洞口；门圈按径向分砖，行走边界只约束两侧墙脚。
    for side in (-1, 1):
        obstacle(side*6, 12.5, 9, 0.34)
        PLASTER.box(side*6.46, 1.32, 12.5, 8.08, 2.64, 0.34)
        STONE.box(side*6.46, 0.225, 12.5, 8.1, 0.45, 0.42, 0xabaeb0)
        TILE.box(side*6.46, 2.69, 12.5, 8.22, 0.18, 0.71, 0x465255, 0.04)
        TIMBER.box(side*2.14, 2.87, 12.94, 0.1, 0.12, 0.96, DARK)
        lantern(side*2.14, 2.17, 13.28, 0.77)

    def radial(a, r, z):
        return r*cos(a), 1.64+r*sin(a), z

    def border(a, z):
        reach = min(2.42/max(abs(cos(a)), 1e-6), (2.19 if sin(a) > 0 else 1.64)/max(abs(sin(a)), 1e-6))
        return radial(a, reach, z)

    angles = sorted([i*tau/80 for i in range(80)] + [atan2(dy, x) % tau for x in (-2.42, 2.42) for dy in (-1.64, 2.19)])
    for i, a in enumerate(angles):
        b = angles[i+1] if i+1 < len(angles) else tau
        for z in (12.33, 12.67):
            PLASTER.face([radial(a, 1.74, z), border(a, z), border(b, z), radial(b, 1.74, z)])
        TILE.face([radial(a, 1.68, 12.22), radial(b, 1.68, 12.22),
                   radial(b, 1.68, 12.78), radial(a, 1.68, 12.78)], 0x737978)
    for side in (-1, 1):
        z = 12.5 + side*0.278
        for i in range(80):
            a, b = i*tau/80, (i+1)*tau/80 - 0.002
            STONE.face([radial(a, 1.68, z), radial(a, 1.963, z), radial(b, 1.963, z),
                        radial(b, 1.68, z)], RNG.choice([0x737e82, 0x848c8d, 0x6e7876]))
            TILE.rod(radial(a, 1.95, z), radial(b+0.002, 1.95, z), 0.033, 0x535a5b, 8)
    roof(0, 3.86, 12.5, 5.75, 1.8, 0.69)


def lattice(x, z, w, y, h, count):
    """格扇，上部冰裂菱花，下部绦环板；每扇有真实厚度、边梃和压线。"""
    # 一层透光窗纱，让窗外真竹与后院随视差移动，不再把窗景画在木板上。
    GAUZE.grid([[(x+(u/12-0.5)*w, y+(v/6-0.5)*h, z) for u in range(13)] for v in range(7)])
    for j in range(count):
        cx = x + (j-(count-1)/2)*w/count
        width = w/count
        for s in (-1, 1):
            TIMBER.box(cx+s*(width/2-0.022), y, z, 0.049, h+0.1, 0.107, TEAK, 0.009)
            TIMBER.box(cx, y+s*h/2, z, width, 0.096, 0.12, TEAK, 0.011)
        for side in (-1, 1):
            front = z + side * 0.034
            for k in range(4):
                cy = y + (k-1.5)*h/4
                pts = [(cx+dx*width, cy+dy*h/4, front) for dx, dy in
                       [(-0.43, -0.15), (-0.17, -0.5), (0.17, -0.5), (0.43, -0.15),
                        (0.43, 0.15), (0.17, 0.5), (-0.17, 0.5), (-0.43, 0.15)]]
                for a, b in zip(pts, pts[1:]+pts[:1]):
                    TIMBER.beam(a, b, 0.028, 0.025, TEAK)
                TIMBER.box(cx, cy, front, 0.024, h/4, 0.029, DARK)
                TIMBER.box(cx, cy, front, width*0.9, 0.024, 0.031, DARK)
                GOLD.box(cx, cy, front+side*0.019, 0.047, 0.047, 0.012, BRASS)


def window(x, z, width, count):
    PLASTER.box(x, 0.43, z, width, 0.86, 0.26)
    STONE.box(x, 0.28, z, width, 0.31, 0.34, 0x999996)
    TIMBER.box(x, 0.84, z, width, 0.15, 0.36, TEAK, 0.019)
    PLASTER.box(x, 3.2, z, width, 0.65, 0.27)
    for side in (-1, 1):
        TIMBER.box(x+side*(width/2-0.12), 1.88, z, 0.24, 2.11, 0.28, DARK, 0.023)
    lattice(x, z, width-0.46, 1.89, 1.98, count)


def back_wall():
    # 门洞必须同时切断窗台、格扇和碰撞墙。门扇向后院敞开，靠右门框。
    left, right = REAR_DOOR-DOOR_WIDTH/2, REAR_DOOR+DOOR_WIDTH/2
    for start, end in ((-5.8, left), (right, 5.8)):
        obstacle((start+end)/2, -6, end-start, 0.24, "backWall")
    PLASTER.box((-5.8+left)/2, 1.75, -6, 5.8+left, 3.5, 0.24)
    window((right+5.8)/2, -6, 5.8-right, 3)
    PLASTER.box(REAR_DOOR, 2.965, -6, DOOR_WIDTH, 1.13, 0.24)
    for x in (left, right):
        TIMBER.box(x, 1.3, -6, 0.105, 2.45, 0.34, TEAK, 0.014)
    TIMBER.box(REAR_DOOR, 2.42, -6, 1.53, 0.15, 0.37, TEAK, 0.015)
    STONE.box(REAR_DOOR, 0.091, -6.38, 1.57, 0.175, 0.52)
    obstacle(right, -6.68, 0.08, 1.16, "door")
    TIMBER.box(right, 1.29, -6.68, 0.08, 2.13, 1.16, DARK, 0.015)
    for y in (0.76, 1.82):
        TIMBER.box(right-0.045, y, -6.68, 0.036, 0.91, 0.98, TEAK, 0.013)
    GOLD.rod((right-0.11, 1.25, -7.1), (right, 1.25, -7.1), 0.043, BRASS, 14)


def front():
    for s in (-1, 1):
        obstacle(s*5.8, -3, 0.24, 6.2)
        PLASTER.box(s*5.8, 1.76, -3, 0.24, 3.52, 6.2)
        obstacle(s*3.66, 0, 4.34, 0.24)
        window(s*3.66, 0, 4.34, 6)
        TIMBER.box(s*1.465, 1.81, 0, 0.15, 3.36, 0.33, TEAK, 0.024)
        lantern(s*3.1, 2.36, 1.51)
        for row in range(4):
            cx = s*(2.19+row*0.98)
            TIMBER.box(cx, 0.51, 0.15, 0.898, 0.44, 0.069, TEAK, 0.025)
            TIMBER.box(cx, 0.51, 0.19, 0.77, 0.31, 0.046, DARK, 0.02)
    # 紫鹃打起的湘帘（第 40 回），竹篾横排，穿绳收卷。
    for j in range(22):
        CANE.rod((-1.39, 2.45+j*0.022, 0.18), (1.39, 2.45+j*0.022, 0.18), 0.011, 0xb3a973, 6)
    CANE.rod((-1.415, 2.45, 0.18), (1.415, 2.45, 0.18), 0.065, 0x92845b, 16)
    for x in (-1.21, -0.88, -0.27, 0.27, 0.88, 1.21):
        TIMBER.box(x, 2.682, 0.198, 0.018, 0.48, 0.024, DARK)
    back_wall()
    TIMBER.box(0, 3.13, 0, 3.1, 0.65, 0.35, TEAK)
    STONE.box(0, 0.079, -2, 12.47, 0.158, 8.04)
    STONE.box(0, 0.049, 2.17, 3.58, 0.098, 0.38, 0xf1ede0, 0.023)
    TIMBER.box(0, 3.42, -2.42, 12.95, 0.13, 7.93, DARK)
    # 细分墙根与桌脚下的地板，让接触遮蔽落在板面内，不只烘到四个角上。
    for i in range(22):
        z = -5.86+i*0.27
        TIMBER.grid([[(-5.775+11.55*j/92, y, z+offset) for j in range(93)]
                     for offset, y in [(0.135, 0.181), (0.127, 0.192), (0, 0.192), (-0.127, 0.192), (-0.135, 0.181)]],
                    RNG.choice([TEAK, 0xe0cebb, 0xc5af9e]), repeat=(6.35+i%5*0.46, 0.19+i%3*0.12))
    for x in (-5.78, -1.84, 1.84, 5.78):
        post(x, 1.12, 3.16)
        for k in range(3):
            TIMBER.box(x, 2.86+0.15*k, 1.12, 0.45+0.36*k, 0.14, 0.48+0.23*k, TEAK, 0.017)
            for s in (-1, 1):
                TILE.box(x+s*(0.19+k*0.15), 2.95+0.15*k, 1.12, 0.15, 0.125, 0.32+0.24*k, JADE, 0.019)
        for side in (-1, 1):
            TIMBER.beam((x, 2.48, 1.12), (x+side*0.74, 3.1, 1.12), 0.126, 0.115, TEAK, 0.013)
    for yy, w, h, c in [(3.01, 12.7, 0.108, DARK), (3.18, 12.97, 0.24, TEAK), (3.38, 13.25, 0.15, DARK)]:
        TIMBER.box(0, yy, 1.12, w, h, 0.46, c, 0.024)
    for side in (-1, 1):
        for i in range(3):
            INK.panel("frieze", side*(2.52+i*1.17), 3.18, 1.356, 1.15, 0.205)
        TIMBER.box(side*1.84, 1.62, 1.286, 0.31, 2.24, 0.087, DARK, 0.018)
        INK.panel("upper" if side == 1 else "lower", side*1.84, 1.62, 1.332, 0.255, 2.14)
    TIMBER.box(0, 2.85, 1.575, 3.17, 0.81, 0.17, DARK, 0.033)
    INK.panel("tablet", 0, 2.85, 1.664, 3.045, 0.727)
    for side in (-1, 1):
        GOLD.box(0, 2.85+side*0.37, 1.666, 3.1, 0.026, 0.028, BRASS)
        GOLD.box(side*1.53, 2.85, 1.666, 0.026, 0.75, 0.028, BRASS)
    roof(0, 3.62, -2.55, 14.05, 9.45, 2.27, True)


def partition(side):
    """两段落地隔扇围出暗间，中央的花罩下留空，供访客穿行。"""
    x = side*DIVIDER
    for start, end in ((-5.94, -4.04), (-1.36, -0.1)):
        width, z = end-start, (start+end)/2
        obstacle(x, z, 0.16, width, "partition")
        TIMBER.box(x, 0.589, z, 0.096, 0.8, width, DARK, 0.014)
        SILK.box(x, 1.795, z, 0.025, 1.6, width, 0xd9c9a1)
        for t in (start, z, end):
            TIMBER.box(x, 1.73, t, 0.15, 3.1, 0.109, TEAK, 0.013)
        for y in (0.26, 0.93, 1.02, 2.54):
            TIMBER.box(x, y, z, 0.17, 0.08, width, TEAK, 0.008)
        for j in range(6):
            pos = start + (j+0.5)*width/6
            TIMBER.box(x, 1.77, pos, 0.078, 1.48, 0.028, TEAK)
            for y in (1.25, 2.32):
                for s in (-1, 1):
                    TIMBER.beam((x, y-0.17, pos), (x, y, pos+s*width/12), 0.061, 0.028, DARK)
                    TIMBER.beam((x, y, pos+s*width/12), (x, y+0.17, pos), 0.061, 0.028, DARK)
        for s in (-1, 1):
            TIMBER.box(x, 0.59, z+s*width/4, 0.128, 0.47, width*0.5-0.14, TEAK, 0.016)
    for y in (2.62, 3.12):
        TIMBER.box(x, y, -3, 0.23, 0.164, 5.93, DARK, 0.016)
    for i in range(18):
        z = -5.78+i*0.326
        for s in (-1, 1):
            TIMBER.beam((x, 2.645, z-s*0.145), (x, 3.074, z+s*0.145), 0.062, 0.033, TEAK)
        GOLD.box(x, 2.86, z, 0.088, 0.045, 0.046, BRASS)
    for s in (-1, 1):
        cornice = [(x, 1.93+0.59*sin(t*pi/2), -2.7+s*(0.69+0.59*cos(t*pi/2))) for t in [i/14 for i in range(15)]]
        for a, b in zip(cornice, cornice[1:]):
            TIMBER.rod(a, b, 0.049, TEAK, 9)
            GOLD.rod((x-side*0.045, *a[1:]), (x-side*0.045, *b[1:]), 0.009, BRASS, 6)
        TIMBER.box(x, 1.07, -2.7+s*1.28, 0.16, 1.76, 0.107, DARK, 0.01)
        TIMBER.box(x, 2.36, -2.7+s*1.146, 0.141, 0.25, 0.196, DARK, 0.022)
        if side > 0:
            TIMBER.box(x-0.093, 1.576, -2.7+s*1.398, 0.039, 1.409, 0.259, DARK, 0.011)
            INK.panel("innerUpper" if s > 0 else "innerLower", x-0.117, 1.576, -2.7+s*1.398, 0.226, 1.362, side=True)
    TIMBER.box(x, 2.52, -2.7, 0.184, 0.099, 1.415, TEAK)


def table(x, z, w, d, top, kind="table"):
    obstacle(x, z, w, d, kind)
    TIMBER.box(x, top-0.042, z, w, 0.084, d, TEAK, 0.017)
    TIMBER.box(x, top-0.108, z, w-0.102, 0.052, d-0.085, DARK, 0.009)
    for s in (-1, 1):
        lx = x+s*(w/2-0.125)
        for t in (-1, 1):
            lz = z+t*(d/2-0.112)
            TIMBER.box(lx, top/2+0.04, lz, 0.084, top-0.3, 0.084, DARK, 0.012)
            TIMBER.box(lx, 0.254, lz, 0.109, 0.108, 0.109, TEAK, 0.013)
            TIMBER.beam((lx, top-0.349, lz), (lx-s*0.175, top-0.16, lz), 0.044, 0.054, TEAK)
        TIMBER.box(lx, 0.386, z, 0.055, 0.064, d-0.19, TEAK)
        TIMBER.box(x, top-0.167, z+s*(d/2-0.112), w-0.22, 0.105, 0.065, TEAK, 0.008)


def chair(x, z, cover):
    obstacle(x, z, 0.685, 0.65, "chair")
    TIMBER.box(x, 0.637, z, 0.68, 0.092, 0.59, TEAK, 0.017)
    CLOTH.box(x, 0.711, z, 0.595, 0.059, 0.505, cover, 0.015)
    for s in (-1, 1):
        for t in (-1, 1):
            xx, zz = x+s*0.272, z+t*0.24
            TIMBER.rod((xx, 0.19, zz), (xx, 0.62, zz), 0.036, DARK)
            TIMBER.rod((xx, 0.65, zz), (xx, 1.195 if t < 0 else 0.964, zz), 0.024, TEAK)
        TIMBER.box(x+s*0.272, 0.396, z, 0.035, 0.064, 0.48, TEAK)
        TIMBER.box(x, 0.354, z+s*0.24, 0.565, 0.037, 0.034, TEAK)
    arc = [(x+0.34*sin(a), 1.065+0.177*cos(a), z-0.32*cos(a)) for a in [i*0.115 for i in range(-20, 21)]]
    for a, b in zip(arc, arc[1:]):
        TIMBER.rod(a, b, 0.032, TEAK, 9)
    TIMBER.box(x, 0.94, z-0.278, 0.291, 0.565, 0.062, DARK, 0.012)
    drape = [[(x+u*0.194, y+0.009*cos(7*u), z-d-0.008*sin(10*u)) for u in [i/10 for i in range(-10, 11)]]
             for y, d in [(0.79, 0.221), (1.17, 0.218), (1.29, 0.256), (1.29, 0.335), (1.205, 0.382), (0.732, 0.366)]]
    CLOTH.grid(drape, cover, repeat=(0.9, 2))
    for j in (0, -1):
        for a, b in zip(drape, drape[1:]):
            SILK.rod(a[j], b[j], 0.006, 0xd0b78b, 6)
    for a, b in zip(drape[-1], drape[-1][1:]):
        SILK.rod(a, b, 0.008, 0xccaf88, 5)


def covered_tea(x, y, z):
    profile = [(0, 0.062), (0.06, 0.109), (0.12, 0.119), (0.14, 0.052), (0.24, 0.05),
               (0.5, 0.085), (0.765, 0.099), (0.79, 0.089), (0.914, 0.036), (1, 0.024)]
    CERAMIC.spindle((x, y, z), (x, y+0.162, z), profile, 0xf3f2e5, 20)
    for h, r in ((0.018, 0.119), (0.123, 0.099), (0.155, 0.026)):
        CERAMIC.rod((x, y+h, z), (x, y+h+0.006, z), r, 0x405e7d, 20)


def short_qin(x, y, z):
    """程高本第 89 回写壁上短琴；轮廓沿琴肩、腰、尾收放，琴面略拱。"""
    outline = [(0, 0.081), (0.12, 0.078), (0.18, 0.066), (0.235, 0.079), (0.64, 0.106),
               (0.73, 0.111), (0.791, 0.096), (0.917, 0.092), (1, 0.105)]
    for sign in (-1, 1):
        TIMBER.box(x+sign*0.083, y+0.71, z-0.043, 0.032, 0.152, 0.129, DARK, 0.009)
    sections = []
    for h, w in outline:
        sections.append([(x+w*sin(a), y+h*1.057, z+0.036*cos(a)) for a in [i*tau/20 for i in range(21)]])
    TIMBER.grid(sections, 0x774d44)
    for h in (0.049, 0.983):
        TIMBER.box(x, y+h, z+0.041, 0.157, 0.019, 0.021, DARK)
    for i in range(-3, 4):
        SILK.rod((x+0.013*i, y+0.05, z+0.054), (x+0.017*i, y+0.984, z+0.054), 0.0012, 0xd3bd89, 5)
    for t in (1/8, 1/6, 1/5, 1/4, 1/3, 2/5, 1/2, 3/5, 2/3, 3/4, 4/5, 5/6, 7/8):
        h = y+0.05+t*0.934
        CERAMIC.rod((x-0.061, h, z), (x-0.061, h, z+0.031), 0.0055, 0xe3dcc3, 8)


def reception():
    # 第 40 回黛玉捧小茶盘奉盖碗茶。中央留给入室、转向和人物互动。
    MAT.grid([[(-1.76+3.52*i/24, 0.195, -1.09-3.47*j/24) for i in range(25)] for j in range(25)])
    table(0, -5.275, 1.33, 0.701, 0.944)
    TIMBER.box(0, 0.966, -5.215, 0.904, 0.044, 0.415, DARK, 0.012)
    for s in (-1, 1):
        chair(1.247*s, -5.138, 0x779589)
        covered_tea(0.211*s, 0.988, -5.218)
    CLOTH.box(0, 2.11, -5.825, 1.295, 1.971, 0.038, 0x928968)
    INK.panel("scroll", 0, 2.11, -5.796, 1.074, 1.742)
    for y in (1.139, 3.081):
        TIMBER.rod((-0.73, y, -5.79), (0.73, y, -5.79), 0.029, DARK)
    for s in (-1, 1):
        TIMBER.box(s*1.874, 1.74, -5.819, 0.14, 3.1, 0.144, TEAK)
        TIMBER.box(s*1.342, 0.254, -5.779, 1.164, 0.114, 0.081, DARK)
    short_qin(-1.272, 1.524, -5.758)
    # 第 64 回雪雁谈黛玉平日陈设，屋里以鲜果代熏香。
    CERAMIC.spindle((0.44, 0.946, -5.498), (0.44, 1.034, -5.498),
                    [(0, 0.07), (0.34, 0.066), (0.78, 0.139), (1, 0.154)], 0x8eada0, 22)
    for dx, dz in [(-0.059, 0), (0.05, 0.039), (0.027, -0.061)]:
        CERAMIC.spindle((0.44+dx, 1.021, -5.498+dz), (0.44+dx, 1.146, -5.498+dz),
                        [(0, 0.021), (0.21, 0.05), (0.46, 0.056), (0.89, 0.044), (1, 0.018)], 0xe5b25b)


def glass_lantern(x, y, z):
    """第 45 回的玻璃绣球灯放在书架上，带提梁与小蜡。"""
    GOLD.rod((x, y, z), (x, y+0.043, z), 0.115, BRASS, 20)
    LAMP.rod((x, y+0.044, z), (x, y+0.181, z), 0.026, 0xffdb9c)
    TIMBER.rod((x, y+0.18, z), (x, y+0.196, z), 0.0025, DARK, 5)
    rings = [(0, 0.065), (0.14, 0.116), (0.35, 0.144), (0.55, 0.15), (0.81, 0.128), (1, 0.069)]
    GLASS.spindle((x, y+0.044, z), (x, y+0.339, z), rings, n=16)
    for i in range(8):
        a = i*tau/8
        ribs = [(x+r*cos(a), y+0.044+0.295*h, z+r*sin(a)) for h, r in rings]
        for p, q in zip(ribs, ribs[1:]):
            GOLD.rod(p, q, 0.0056, BRASS, 5)
    GOLD.rod((x, y+0.335, z), (x, y+0.359, z), 0.077, BRASS, 16)
    loop = [(x, y+0.357+0.078*sin(a), z+0.071*cos(a)) for a in [i*pi/12 for i in range(13)]]
    for p, q in zip(loop, loop[1:]):
        GOLD.rod(p, q, 0.0065, BRASS, 6)


def bookcase(x, z, side=False):
    """书口朝室内，侧架沿西墙放置，窗下不立高柜。"""
    rng = Random(45 if side else 40)

    def book_box(batch, u, y, v, w, h, d, color):
        if side:
            batch.box(x+v, y, z-u, d, h, w, color)
        else:
            batch.box(x+u, y, z+v, w, h, d, color)

    obstacle(x, z, 0.58 if side else 2.88, 2.88 if side else 0.58, "shelf")
    book_box(TIMBER, 0, 1.539, -0.257, 2.82, 2.64, 0.044, DARK)
    for j in range(5):
        book_box(TIMBER, (j-2)*0.697, 1.528, 0, 0.069, 2.68, 0.57, DARK)
    for j in range(6):
        y = 0.38+j*0.486
        book_box(TIMBER, 0, y, 0, 2.911, 0.058, 0.59, TEAK)
        if j == 5:
            book_box(TIMBER, 0, y+0.051, 0, 3.023, 0.063, 0.67, DARK)
            break
        book_box(TIMBER, 0, y-0.039, 0.252, 2.79, 0.026, 0.041, DARK)
        for k in range(4):
            u = (k-1.5)*0.697
            if side and (k, j) == (0, 2):
                glass_lantern(x+0.089, y+0.03, z-u)
                continue
            if (j+k) % 6 == 0:
                for i in range(6):
                    bx = u-0.242+0.097*i
                    h = rng.uniform(0.28, 0.392)
                    book_box(SILK, bx, y+0.031+h/2, 0.067, 0.083, h, 0.361, rng.choice([0x4a6476, 0x646850, 0x93594c]))
                    book_box(SILK, bx, y+h-0.06, 0.251, 0.034, 0.116, 0.01, 0xf7e4bb)
                continue
            cover = rng.choice([0x2f4c5a, 0x6d3731, 0x484357, 0x6b654d, 0x7b8155])
            w = rng.uniform(0.418, 0.551)
            for i in range(rng.randint(4, 7)):
                by, bu, bv = y+0.059+i*0.055, u+rng.uniform(-0.025, 0.025), rng.uniform(-0.012, 0.065)
                book_box(SILK, bu, by, bv, w, 0.049, 0.377, rng.choice([0xf4e3c1, 0xd8c59f, 0xe9d7ac]))
                book_box(SILK, bu, by+0.024, bv, w+0.01, 0.009, 0.395, cover)
                book_box(SILK, bu, by, bv+0.19, w, 0.049, 0.01, cover)
                book_box(SILK, bu+w*0.213, by, bv+0.197, 0.173, 0.027, 0.007, 0xf2e0b0)
                for dx in (-0.43, -0.287, 0.441):
                    book_box(SILK, bu+dx*w, by, bv+0.198, 0.005, 0.055, 0.007, 0xbfa681)


def writing_room():
    bookcase(-5.34, -3.012, True)
    bookcase(-3.86, -5.502)
    # 案贴前窗，坐者面向 +Z，字顶朝窗。砚底压住纸角。
    table(-3.746, -0.797, 2.51, 0.975, 0.986, "desk")
    chair(-4.338, -1.891, 0x938b84)
    CLOTH.box(-3.754, 0.991, -0.842, 1.456, 0.009, 0.755, 0x5a726d)
    INK.panel("page", -3.721, 1, -0.854, -0.987, -0.656, True)
    for x in (-4.09, -3.409):
        GOLD.box(x, 1.01, -0.544, 0.206, 0.016, 0.031, 0xbc9260, 0.004)
    TILE.box(-4.297, 1.023, -0.984, 0.322, 0.065, 0.358, 0x242928, 0.026)
    CERAMIC.rod((-4.297, 1.054, -0.984), (-4.297, 1.061, -0.984), 0.117, 0x111510, 24)
    TIMBER.rod((-3.132, 1.012, -1.1), (-3.166, 1.016, -0.692), 0.011, TEAK)
    TILE.rod((-3.166, 1.016, -0.692), (-3.176, 1.007, -0.608), 0.014, 0x302621, end=0.001)
    CERAMIC.spindle((-2.786, 0.989, -0.675), (-2.786, 1.246, -0.675),
                    [(0, 0.077), (0.07, 0.096), (0.87, 0.093), (1, 0.099)], 0x659b8c, 24)
    for i in range(-3, 4):
        x, y, z = -2.786+i*0.035, 1.399+0.064*cos(i*2), -0.675+0.076*sin(2*i)
        TIMBER.rod((-2.786, 1.183, -0.675), (x, y, z), 0.009, TEAK)
        TILE.rod((x, y, z), (x+i*0.012, y+0.061, z), 0.016, 0x302621, end=0.001)
    for j in range(3):
        SILK.box(-4.62, 1.015+j*0.061, -0.598, 0.501, 0.051, 0.326, 0xeee0c1)
        SILK.box(-4.62, 1.043+j*0.061, -0.598, 0.511, 0.012, 0.338, 0x384d60)
    covered_tea(-2.913, 0.989, -1.052)


def mirror_stand():
    """题帕后揭锦袱照镜（第 34 回）。镜、镜架与覆在一边的锦袱。"""
    x, z = 4.752, -5.431
    table(x, -5.253, 1.36, 0.711, 0.886)
    TIMBER.box(x, 0.972, z+0.095, 0.858, 0.168, 0.415, TEAK, 0.01)
    for s in (-1, 1):
        TIMBER.box(x+s*0.196, 0.986, z+0.312, 0.364, 0.102, 0.033, DARK, 0.012)
        GOLD.rod((x+s*0.196, 0.981, z+0.326), (x+s*0.196, 0.981, z+0.353), 0.021, BRASS, 12)
        TIMBER.rod((x+s*0.347, 1.05, z), (x+s*0.347, 1.65, z), 0.026, DARK)
        TIMBER.beam((x+s*0.347, 1.05, z+0.191), (x+s*0.347, 1.34, z), 0.039, 0.039, TEAK)
    TIMBER.rod((x-0.368, 1.465, z), (x+0.368, 1.465, z), 0.02, DARK)
    TIMBER.rod((x, 1.465, z-0.05), (x, 1.465, z+0.021), 0.338, TEAK, 48)
    GOLD.rod((x, 1.465, z+0.023), (x, 1.465, z+0.031), 0.319, BRASS, 48)
    CERAMIC.rod((x, 1.465, z+0.032), (x, 1.465, z+0.039), 0.302, 0xacada4, 48)
    CLOTH.grid([[(x+0.147+u*0.271+0.018*sin(6*y), y-0.173*u*u, z+offset+0.022*cos(tau*u*4))
                 for u in [j/28 for j in range(29)]] for y, offset in
                [(1.39, -0.112), (1.856, -0.077), (1.832, 0.05), (1.65, 0.099), (1.431, 0.129), (1.218, 0.173)]],
               0xb88075, repeat=(0.65, 2))
    INK.panel("kerchief", 4.266, 0.894, -5.128, 0.34, 0.384, True)
    CERAMIC.rod((5.241, 0.888, -5.132), (5.241, 0.974, -5.132), 0.096, 0xa6544d, 28)
    GOLD.rod((5.241, 0.969, -5.132), (5.241, 0.989, -5.132), 0.098, BRASS, 28)


def bedroom():
    """床隔碧纱窗可见（第 26 回）；架子床形制与帷帐色彩为场景设计。"""
    x, z = 4.81, -2.77
    obstacle(x, z, 1.63, 2.63, "bed")
    for sx in (-1, 1):
        for sz in (-1, 1):
            px, pz = x+sx*0.745, z+sz*1.25
            TIMBER.box(px, 1.374, pz, 0.101, 2.362, 0.101, DARK, 0.016)
            for h in (0.28, 0.637, 2.275, 2.45):
                GOLD.box(px, h, pz, 0.117, 0.028, 0.117, BRASS)
        TIMBER.box(x, 0.93, z+sx*1.25, 1.48, 0.478, 0.054, TEAK, 0.014)
        TIMBER.box(x, 1.17, z+sx*1.25, 1.54, 0.061, 0.079, DARK, 0.013)
    for y, h, tone in [(0.548, 0.198, DARK), (0.685, 0.09, TEAK), (2.438, 0.166, DARK), (2.548, 0.071, TEAK)]:
        TIMBER.box(x, y, z, 1.671, h, 2.706, tone, 0.021)
    for i in range(8):
        mid = z-1.05+i*0.3
        for s in (-1, 1):
            for t in (-1, 1):
                TIMBER.beam((3.965, 0.546+s*0.066, mid), (3.965, 0.546, mid+0.14*t), 0.029, 0.022, TEAK)
        GOLD.rod((3.964, 0.546, mid), (3.948, 0.546, mid), 0.016, BRASS)
    CLOTH.box(x, 0.789, z, 1.476, 0.135, 2.4, 0xf2dfb9, 0.05)
    CLOTH.box(x, 0.937, z-0.911, 0.927, 0.153, 0.406, 0xe6d8b9, 0.059)
    CLOTH.spindle((x-0.412, 1.087, z-0.855), (x+0.316, 1.087, z-0.934),
                  [(0, 0.06), (0.08, 0.116), (0.17, 0.093), (0.83, 0.093), (0.92, 0.116), (1, 0.06)],
                  0x84a898, 28)
    for s in (-1, 1):
        a = x-0.048+s*0.264
        SILK.rod((a, 1.087, z-0.895-s*0.028), (a+0.019, 1.087, z-0.896-s*0.028), 0.104, 0xf2c998, 24)
    quilt = []
    for j in range(25):
        row = []
        for i in range(29):
            u, v = i/28, j/24
            drop = max(0, 1-u*8)
            row.append((3.99+1.52*u+0.013*sin(3*v), 0.933+0.023*sin(i*0.89+j*0.28)+0.069*sin(pi*v)
                        -0.241*drop*drop, z-0.446+1.613*v+0.061*sin(5*u)))
        quilt.append(row)
    CLOTH.grid(quilt[3:], 0xd79582, repeat=(2, 2))
    CLOTH.grid(quilt[:4], 0xf3d3b6)
    for a, b in zip(quilt[3], quilt[3][1:]):
        SILK.rod(a, b, 0.008, 0x815548, 6)
    # 半掩的两幅帐幔在系带处收束，帐檐与下摆各有一道滚边。
    for s in (-1, 1):
        folds = []
        for i in range(37):
            t = i/36
            width = 0.128+0.341*max(0, 1-t/0.426)**0.74+1.079*max(0, (t-0.426)/0.574)**2.28
            amp = 0.018+0.055*min(1, 3.8*abs(t-0.426))
            folds.append([(3.911+amp*cos(8*pi*u+0.7*sin(t*5))-0.054*sin(t*pi),
                           0.372+2.052*t+0.018*sin(7*pi*u)*(1-t), z+s*(1.291-u*width))
                          for u in [k/42 for k in range(43)]])
        CLOTH.grid(folds, 0x9ac4b9, repeat=(1.4, 3))
        for a, b in zip(folds, folds[1:]):
            SILK.rod(a[-1], b[-1], 0.009, 0xf4dcaa, 7)
        tie = z+s*1.208
        CLOTH.box(3.854, 1.233, tie, 0.142, 0.064, 0.238, 0xc7a265, 0.027)
        GOLD.rod((3.788, 1.233, tie), (3.744, 1.233, tie), 0.038, BRASS, 16)
        for j in (-1, 1):
            b = tie+j*0.083
            h = 1.057+j*0.042
            SILK.rod((3.744, 1.233, tie), (3.717, h, b), 0.005, 0xd8b470)
            CERAMIC.rod((3.717, h+0.006, b), (3.717, h-0.019, b), 0.013, 0x6d9581)
            SILK.spindle((3.717, h-0.019, b), (3.717, h-0.174, b+0.01*j),
                         [(0, 0.009), (0.13, 0.014), (1, 0.022)], 0xc99653)
    valance = []
    for t in (0, 0.093, 0.5, 1):
        valance.append([(3.758+0.019*cos(u*tau*21), 2.402-(1-t)*(0.096+0.145*abs(sin(3*pi*u))), z+(u-0.5)*2.613)
                        for u in [i/92 for i in range(93)]])
    CLOTH.grid(valance, 0x619389, repeat=(5, 0.4))
    TIMBER.box(3.845, 2.446, z, 0.235, 0.134, 2.754, DARK, 0.021)
    for height in (2.402, 2.483):
        GOLD.box(3.722, height, z, 0.016, 0.009, 2.645, BRASS)
    SILK.grid([[(a-0.006, b, c) for a, b, c in row] for row in valance[:2]], 0xf2d7a1)
    CLOTH.grid([[(5.568+0.028*sin(i*0.88), y, z-1.23+2.46*i/70) for i in range(71)]
                for y in (0.73, 1.099, 2.36)], 0xe6ddc2, repeat=(3, 2))
    TIMBER.box(3.784, 0.257, z, 0.419, 0.139, 1.233, TEAK, 0.021)
    obstacle(3.784, z, 0.419, 1.233, "step")
    mirror_stand()
    # 第 52 回的玉石条盆、宣石与单瓣水仙。
    table(4.416, -0.712, 1.76, 0.622, 0.873)
    CERAMIC.box(4.42, 0.956, -0.71, 0.796, 0.159, 0.289, 0xa9ccbd, 0.034)
    WATER.box(4.42, 1.032, -0.71, 0.733, 0.016, 0.219, 0x8fa798)
    for i in range(7):
        root = Vector((4.137+0.092*i, 1.032, -0.71+0.04*sin(i*3)))
        STONE.rod(root, root+Vector((0.014, 0.064, 0)), 0.051, 0xe4dbb7, 8, 0.032)
        for j in range(5):
            leaf(root, i+j*2.4, 0.135, 0.015, 2.24+0.37*cos(i+j), 0x568144)
        tip = root+Vector((0.05*cos(i), 0.361+0.088*sin(i*2), 0.046*sin(i)))
        CANE.rod(root, tip, 0.005, 0x76933d, 5)
        for j in range(6):
            a = j*pi/3+0.27*i
            u, v = Vector((0, cos(a), sin(a))), Vector((0, -sin(a), cos(a)))
            LEAF.face([tip, tip+0.033*u+0.013*v, tip+0.058*u, tip+0.033*u-0.013*v], 0xfffae8)
        GOLD.rod(tip, tip+Vector((-0.017, 0, 0)), 0.013, 0xe3b840, 8)


def study():
    for x in (-4.9, -DIVIDER, 0, DIVIDER, 4.9):
        TIMBER.box(x, 3.23, -2.75, 0.195, 0.22, 6.4, TEAK, 0.022)
    for z in (-1.9, -3.92, -5.64):
        TIMBER.box(0, 3.14, z, 11.4, 0.15, 0.135, DARK, 0.021)
    for side in (-1, 1):
        partition(side)
    reception()
    writing_room()
    bedroom()


def leaf(base, angle, length, width, slope, color):
    """叶脊上拱，梢端下垂；叶宽沿枝端渐收，近景不用多面球代替树冠。"""
    along = Vector((cos(angle), 0, sin(angle)))
    across = Vector((-sin(angle), 0, cos(angle)))
    rows = []
    for t, spread in [(0, 0.06), (0.32, 0.95), (0.65, 0.73), (1, 0.01)]:
        center = base + along * (length*t) + Vector((0, length*(t*slope-0.61*t*t), 0))
        tip = across * (width*spread)
        rows.append([center-tip, center+Vector((0, width*0.32*spread, 0)), center+tip])
    LEAF.grid(rows, color)


def flower(center, size):
    for i in range(5):
        a = i*tau/5
        p = center + Vector((cos(a), sin(a), 0.17))*size
        side = Vector((-sin(a), cos(a), 0))*size*0.53
        LEAF.face([center, p-side, p+Vector((0, 0, size*0.32)), p+side],
                  RNG.choice([0xfff6df, 0xf4e5db, 0xfff7f3]))


def bamboo(x, z, height):
    obstacle(x, z, 0.1, 0.1)
    radius = RNG.uniform(0.026, 0.065)
    a = Vector((x, 0, z))
    b = a + Vector((RNG.uniform(-0.6, 0.6), height, RNG.uniform(-0.55, 0.55)))
    n = int(height / RNG.uniform(0.43, 0.62))
    stem = [(0.0, radius)]
    for i in range(1, n):
        r = radius * (1-0.59*i/n)
        stem.extend([((i-0.08)/n, r), (i/n, r*1.2), ((i+0.05)/n, r)])
        root = a.lerp(b, i/n)
        if root.y < 1.45 or RNG.random() < 0.39:
            continue
        angle = RNG.random()*tau
        end = root + Vector((cos(angle), RNG.uniform(0.2, 0.67), sin(angle)))*RNG.uniform(0.52, 1.34)
        CANE.rod(root, end, 0.016, 0x769049, 5, 0.004)
        for j in range(9):
            start = root.lerp(end, 0.19+0.1*j)
            leaf(start, angle+(-1)**j*RNG.uniform(0.45, 1.37), RNG.uniform(0.24, 0.62),
                 RNG.uniform(0.018, 0.049), RNG.uniform(-0.42, 0.9),
                 RNG.choice([0x527431, 0x476b35, 0x729437, 0x9da94b, 0x2c5a37]))
    stem.append((1, radius*0.23))
    CANE.spindle(a, b, stem, RNG.choice([0x769146, 0x58773b, 0x97a152, 0x466a3d]), 9)


def pear(x, z):
    obstacle(x, z, 0.39, 0.39)
    a = Vector((x, 0, z))
    fork = a + Vector((0.32, 2.46, 0.07))
    TIMBER.rod(a, fork, 0.24, DARK, 14, 0.146)
    for i in range(8):
        angle = i*2.4
        b = fork + Vector((1.55*cos(angle), RNG.uniform(1.6, 3.3), 1.55*sin(angle)))
        TIMBER.rod(fork, b, 0.098, DARK, 9, 0.044)
        for j in range(6):
            k = angle + RNG.uniform(-1.5, 1.5)
            c = b + Vector((cos(k), RNG.uniform(-0.26, 1.52), sin(k))) * RNG.uniform(0.6, 1.55)
            TIMBER.rod(b, c, 0.042, DARK, 6, 0.009)
            for _ in range(9):
                tip = b.lerp(c, RNG.random()) + Vector((RNG.uniform(-0.13, 0.13), RNG.random()*0.28, 0))
                leaf(tip, k+j, 0.22, 0.056, RNG.random(), 0x789246)
                flower(tip, RNG.uniform(0.044, 0.097))


def rock(x, z, radius, height):
    # 不规则截面的驳岸石，大块石有独立的通行边界。
    if height > 0.43:
        obstacle(x, z, radius*1.45, radius*1.21)
    scale = [radius * RNG.uniform(0.77, 1.15) for _ in range(9)]
    rows = []
    for dy, r in [(-0.09, 0.9), (0.29, 1.0), (0.83, 0.66), (1.0, 0.1)]:
        rows.append([(x+cos(-tau*i/9)*r*scale[i % 9]+dy*radius*0.24,
                      height*dy*(1+0.115*sin(i*tau/3)), z+sin(-tau*i/9)*r*scale[i % 9]*0.81)
                     for i in range(10)])
    ROCK.grid(rows, RNG.choice([0xe3e1d9, 0xdfebe2, 0xc9c9ba]), repeat=(radius*2, height*0.85))
    ROCK.face(rows[-1][:-1])


def banana(x, z):
    obstacle(x, z, 0.206, 0.206)
    CANE.rod((x, 0, z), (x, 1.141, z), 0.125, 0x80934e, end=0.076)
    for j in range(12):
        a = j*2.4
        length = 1.11+0.26*sin(j*1.25)
        slope = 0.87+j*0.128
        along, across = Vector((cos(a), 0, sin(a))), Vector((-sin(a), 0, cos(a)))
        blade = []
        for i in range(17):
            t = i/16
            center = Vector((x, 0.91+j*0.019, z)) + along*(t*length)
            center.y += t*slope-0.96*t*t
            w = 0.021+0.24*sin(pi*t)**0.71
            blade.append([center+across*(f*w)+Vector((0, -w*abs(f)**2*0.52+f*0.015*cos(j+i), 0))
                          for f in (-1, -0.55, 0, 0.55, 1)])
        LEAF.grid(blade, [0x527c39, 0x608735, 0x6d9438, 0x3c7139][j % 4])
        for first, last in zip(blade, blade[1:]):
            CANE.rod(first[2], last[2], 0.008, 0xb3bd72, 5)
        for row in blade[3:15:2]:
            for i in [0, -1]:
                CANE.rod(row[2], row[i], 0.0021, 0x9caf5f, 4)


def rear_garden():
    """第 17 回：里间小门通后院，梨蕉、两间退步与墙下引泉。"""
    for i in range(5):
        STONE.box(REAR_DOOR-0.096*i, 0.043, -6.99-0.584*i, 1.21, 0.076, 0.559, 0xddd9c5, 0.019)
    for i in range(7):
        STONE.box(1.545-0.843*i, 0.044, -9.39+0.048*sin(i), 0.812, 0.078, 0.967, 0xe3dccd, 0.016)
    for x in (-5.25, -2.55):
        obstacle(x, -11.27, 2.7, 2.14, "retreat")
        PLASTER.box(x, 1.072, -11.27, 2.7, 2.144, 2.14)
        STONE.box(x, 0.156, -11.27, 2.72, 0.312, 2.21, 0x9c9b8b)
        TIMBER.box(x, 2.107, -11.27, 2.705, 0.196, 2.18, DARK)
        TIMBER.box(x-0.665, 1.072, -10.16, 0.884, 2.018, 0.126, DARK, 0.013)
        for i in [0, 1]:
            TIMBER.box(x-0.665, 0.576+i*0.96, -10.081, 0.708, 0.803, 0.058, TEAK, 0.018)
        GOLD.rod((x-0.327, 1.086, -10.155), (x-0.327, 1.086, -10.035), 0.034, BRASS)
        TIMBER.box(x-1.316, 1.095, -10.173, 0.099, 2.181, 0.13, DARK)
        SILK.box(x+0.574, 1.248, -10.169, 1.166, 0.97, 0.087, 0xd9debf)
        for i in range(6):
            TIMBER.box(x+0.231*i, 1.248, -10.098, 0.035, 1.016, 0.057, DARK)
        for h in (0.78, 1.24, 1.735):
            TIMBER.box(x+0.574, h, -10.098, 1.196, 0.04, 0.057, DARK)
    roof(-3.9, 2.164, -11.27, 6.12, 2.86, 1.02)
    TIMBER.box(-1.226, 1.095, -10.173, 0.099, 2.181, 0.13, DARK)
    TIMBER.box(-3.9, 2.048, -11.25, 5.95, 0.109, 2.591, TEAK, 0.035)
    STONE.box(-3.9, 0.068, -10.062, 5.528, 0.132, 0.322, 0xe0d7c4)
    pear(-0.475, -8.071)
    for x, z, r, h in [(-0.72, -7.74, 0.371, 0.51), (-0.627, -8.29, 0.446, 0.75),
                       (-0.066, -8.09, 0.315, 0.285), (0.461, -11.167, 0.54, 0.794),
                       (1.622, -11.462, 0.37, 0.423), (1.783, -11.896, 0.355, 1.05)]:
        rock(x, z, r, h)
        for _ in range(16):
            leaf(Vector((x+RNG.uniform(-0.36, 0.36), 0.041, z+RNG.uniform(-0.48, 0.48))),
                 RNG.random()*tau, 0.348, 0.053, RNG.uniform(1.24, 2.15), 0x598538)
    for i in range(123):
        a, r = i*2.4, RNG.uniform(0.8, 3.37)
        flower(Vector((-0.475+cos(a)*r, 0.02, -8.071+sin(a)*r)), 0.027)
    for i in range(9):
        root = Vector((-0.255, 1.81+i*0.197, -8.071))
        tip = root+Vector((1.777*cos(i*2.36), 0.545+0.124*i, 1.318*sin(i*2.36)))
        TIMBER.rod(root, tip, 0.074, DARK, 10, 0.023)
        for j in range(9):
            f = root.lerp(tip, 0.27+j*0.086)
            twig = f+Vector((0.32*cos(j+i), 0.353*sin(1.872*j+i)+0.15, 0.47*sin(j+i)))
            TIMBER.rod(f, twig, 0.021, DARK, 7, 0.005)
            for k in range(6):
                p = f.lerp(twig, 0.464+0.105*k)
                leaf(p, k+i, 0.181, 0.048, 0.632, 0x6e914c)
                flower(p+Vector((0.05*sin(k), 0.041*cos(k), 0.016)), RNG.uniform(0.042, 0.089))

    # 水口在墙下，水脉从屋东绕至前阶，后院通道在泉沟以西。
    source = 6.47
    for a, b in ((-10.5, source-0.25), (source+0.25, 10.5)):
        PLASTER.box((a+b)/2, 1.28, REAR_WALL, b-a, 2.56, 0.28)
    PLASTER.box(source, 1.48, REAR_WALL, 0.5, 2.16, 0.28)
    banks = []
    course = [(source+0.071*sin(i*pi/10), REAR_WALL+i*0.24) for i in range(61)]
    course.extend([(6.47-1.94*(1-cos(t*pi/2)), 1.9+0.714*sin(t*pi/2)) for t in [i/14 for i in range(1, 15)]])
    for i, (x, z) in enumerate(course):
        last, ahead = course[max(0, i-1)], course[min(i+1, len(course)-1)]
        dx, dz = ahead[0]-last[0], ahead[1]-last[1]
        length = (dx*dx+dz*dz)**0.5
        WATERLINE.append(dict(x=round(x, 4), z=round(z, 4), radius=0.19))
        banks.append([(x+offset*dz/length, 0.05, z-offset*dx/length) for offset in (0.203, -0.203)])
    WATER.grid(banks, repeat=(0.28, 9.7))
    for row, following in zip(banks, banks[1:]):
        for a, b in zip(row, following):
            STONE.beam(a, b, 0.074, 0.099, 0x929886)


def grounds():
    GROUND.box(0, 0.003, (16.7+REAR_WALL)/2, 21, 0.027, 16.7-REAR_WALL)
    for s in (-1, 1):
        obstacle(s*10.5, 0, 0.26, 25)
        PLASTER.box(s*10.5, 1.28, 0, 0.26, 2.56, 25)
        STONE.box(s*10.5, 0.23, 0, 0.34, 0.46, 25, 0x868985)
        TILE.box(s*10.5, 2.57, 0, 0.49, 0.154, 25, 0x3f4b4e, 0.032)
    obstacle(0, REAR_WALL, 21, 0.28)
    TILE.box(0, 2.57, REAR_WALL, 21, 0.16, 0.51, 0x415153)

    # 曲廊与廊下坐凳。
    for z in [0.5, 3.5, 6.5, 9.5]:
        for x in [-8.8, -6.5]:
            post(x, z, 2.87, 0.115)
        lantern(-6.62, 2.18, z+0.43, 0.69)
        TIMBER.box(-7.65, 2.74, z, 2.85, 0.21, 0.26, TEAK)
    for x in [-8.8, -6.5]:
        TIMBER.box(x, 2.86, 5.1, 0.22, 0.22, 10.8, TEAK, 0.018)
    for x in (-4.22, -1.72):
        post(x, 10.59, 2.91, 0.111)
    TIMBER.box(-4.18, 2.82, 10.59, 5.77, 0.24, 0.198, TEAK, 0.018)
    for z in [2, 5, 8]:
        TIMBER.box(-8.8, 0.5, z, 0.42, 0.098, 2.93, TEAK, 0.023)
        TIMBER.box(-8.8, 0.96, z, 0.12, 0.076, 2.93, TEAK, 0.015)
        for offset in [-1, -0.5, 0, 0.5, 1]:
            TIMBER.box(-8.8, 0.71, z+offset, 0.047, 0.43, 0.06, DARK)
        obstacle(-8.8, z, 0.36, 2.94)
    STONE.box(-7.65, 0.076, 4.98, 2.9, 0.15, 11.24)
    STONE.box(-4.31, 0.075, 9.68, 6.85, 0.15, 2.2)
    roof(-7.65, 2.98, 5, 3.6, 11.27, 1.01)
    roof(-4.3, 2.98, 9.6, 7.22, 3.2, 0.93)

    for i in range(27):
        z = 2.57 + i*0.636
        x = 0.34*sin((z-2.5)*0.62)
        joint = RNG.uniform(-0.35, 0.35)
        for s in [-1, 1]:
            w = 0.98 - s*joint
            STONE.box(x+joint+s*w/2, 0.042, z, w-0.012, 0.069, 0.626,
                      RNG.choice([0xe4e4db, 0xd0d1d4, 0xf5f2e8, 0xe3e1db]), 0.015)
            for j in range(5):
                rock(x+s*RNG.uniform(1.04, 1.22), z-0.3+0.124*j, RNG.uniform(0.069, 0.116), RNG.uniform(0.065, 0.121))
    for i in range(115):
        z = RNG.uniform(2.31, 13.8)
        x = RNG.uniform(-0.99, 0.99)
        leaf(Vector((x, 0.088, z)), RNG.random()*tau, 0.126, 0.019, 0.59, RNG.choice([0xb89e55, 0x998434, 0x7f8739]))

    # 泉沟共用同一条中心线生成水面、驳岸和碰撞，不从显示网格反推可走性。
    banks = []
    for i in range(35):
        z = 2.42 + i*0.274
        x = 4.53 + sin(i*0.216)*0.75
        WATERLINE.append({"x": round(x, 4), "z": round(z, 4), "radius": 0.827})
        banks.append([(x+dx, 0.049, z) for dx in (0.93, -0.93)])
        for s in (-1, 1):
            rock(x+s*0.98, z, RNG.uniform(0.19, 0.46), RNG.uniform(0.18, 0.36))
    WATER.grid(banks, repeat=(1, 4.2))
    BRIDGES.append({"x": 4.6, "z": 6, "width": 4.5, "depth": 1.35})
    for i in range(3):
        STONE.box(4.6, 0.095, 5.55+i*0.45, 4.5, 0.184, 0.442, 0xe2e0d3, 0.018)
    for x, z in [(2.85, 4.53), (-3.31, 5.7), (6.93, 9.51), (-2.12, 12.08)]:
        rock(x, z, 0.67, 1.12)
        rock(x+0.46, z, 0.36, 0.53)

    for _ in range(78):
        x = RNG.choice([RNG.uniform(-5.94, -2.24), RNG.uniform(6.81, 10)])
        z = RNG.uniform(2.61, 8.29 if x < 0 else 11.87)
        bamboo(x, z, RNG.uniform(4.15, 9.45))
    for i in range(18):
        bamboo(RNG.choice([-1, 1])*RNG.uniform(2.33, 3.55), RNG.uniform(7.01, 8.39), RNG.uniform(5.2, 8.3))
    for i in range(320):
        z = RNG.uniform(2.42, 11.88)
        x = RNG.choice([-1, 1])*RNG.uniform(1.46, 2.88)
        for j in range(7):
            leaf(Vector((x, 0.025, z)), RNG.random()*tau, RNG.uniform(0.11, 0.36),
                 RNG.uniform(0.009, 0.033), RNG.uniform(0.73, 1.8), RNG.choice([0x435e24, 0x7c9435, 0x526f33]))
    rear_garden()
    pear(7.92, -3.46)
    for x, z in [(4.35, -8.65), (1.12, -10.92), (-7, -5), (6.96, 1.7)]:
        banana(x, z)


def bake_probe(cache):
    """在竹径上采集无人物的线性 HDR 反射，供釉面、水面与铜件共用。"""
    scene = bpy.context.scene
    scene.render.resolution_x, scene.render.resolution_y = 512, 256
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "HDR"
    scene.cycles.samples = 8
    scene.cycles.max_bounces = 5
    scene.cycles.use_denoising = True
    scene.world = bpy.data.worlds.new("Daylight")
    scene.world.use_nodes = True
    background = scene.world.node_tree.nodes.get("Background")
    background.inputs["Color"].default_value = (0.79, 0.88, 1, 1)
    background.inputs["Strength"].default_value = 0.85
    bpy.ops.object.light_add(type="SUN", location=(-8, -18, 11.6))
    lamp = bpy.context.object
    lamp.rotation_euler = (-lamp.location).to_track_quat("-Z", "Y").to_euler()
    lamp.data.energy, lamp.data.angle = 3.9, 0.08
    lamp.data.color = (1, 0.891, 0.714)
    bpy.ops.object.light_add(type="AREA", location=(0, 2.3, 3.03))
    lamp = bpy.context.object
    lamp.data.energy, lamp.data.size, lamp.data.color = 104, 4.4, (1, 0.85, 0.71)
    for x in (-3.85, 3.85):
        bpy.ops.object.light_add(type="AREA", location=(x, 0.37, 2.285))
        lamp = bpy.context.object
        lamp.rotation_euler = (1.05, 0, 0)
        lamp.data.energy, lamp.data.size, lamp.data.color = 64, 2.39, (1, 0.92, 0.795)
    bpy.ops.object.camera_add(location=blender((0, 1.8, 5.65)), rotation=(pi/2, 0, 0))
    probe = scene.camera = bpy.context.object
    probe.data.type = "PANO"
    probe.data.panorama_type = "EQUIRECTANGULAR"
    scene.render.filepath = str(cache / "xiaoxiang.hdr")
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(probe, do_unlink=True)


def render_proofs(folder, actor):
    """人物只加入离线对照图，不能烘进静态庭院，否则网页会显示两位黛玉。"""
    scene = bpy.context.scene
    scene.render.resolution_x, scene.render.resolution_y = 1280, 720
    scene.render.image_settings.file_format = "PNG"
    scene.cycles.samples = 20
    if actor:
        with bpy.data.libraries.load(str(actor.resolve()), link=False) as (src, dst):
            dst.meshes = src.meshes
        for mesh in dst.meshes:
            obj = bpy.data.objects.new(mesh.name, mesh)
            scene.collection.objects.link(obj)
            obj.location = blender((DAIYU[0], 0.196, DAIYU[1]))
            obj.rotation_euler.z = -0.11
    for key, view in VIEWS.items():
        bpy.ops.object.camera_add(location=blender((view["x"], EYE, view["z"])))
        cam = scene.camera = bpy.context.object
        cam.name = key
        cam.data.sensor_fit = "VERTICAL"
        cam.data.lens = cam.data.sensor_height / (2*tan(FOV*pi/360))
        angle, pitch = view["yaw"], view["pitch"]
        cam.rotation_euler = Vector((-sin(angle)*cos(pitch), cos(angle)*cos(pitch), sin(pitch))).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = str(folder / f"{key}.png")
        bpy.ops.render.render(write_still=True)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(folder / "xiaoxiang.blend"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, required=True, help="原始纹理和中间文件目录")
    parser.add_argument("--packer", type=Path, required=True, help="原生 gltfpack，需支持 BasisU")
    parser.add_argument("--font", type=Path, default=Path(r"C:\Windows\Fonts\simkai.ttf"))
    parser.add_argument("--proofs", type=Path, help="可选，另输出室内外同机位样片和打包的 .blend")
    parser.add_argument("--actor", type=Path, help="可选，仅在样片中放入 build_daiyu.py 输出的 lin-daiyu.blend")
    args = parser.parse_args()
    cache = args.cache.resolve()
    places = json.loads((DATA / "红楼梦.garden_map.json").read_text(encoding="utf-8"))
    resident = next(n for n in json.loads((DATA / "红楼梦.garden_scene_full.json").read_text(encoding="utf-8"))["npcs"]
                    if n["id"] == "林黛玉")
    location = next(n for n in places["nodes"] if n["id"] == resident["at"])
    text = (ROOT / "src" / "content" / "chapters" / "红楼梦" / "045.md").read_text(encoding="utf-8")
    start = text.index("秋花惨淡秋草黄")
    poem = "".join(c for c in text[start:start+64] if "\u4e00" <= c <= "\u9fff")
    prepare_surfaces(cache)
    textiles(cache)
    paint_atlas(cache, args.font, location, poem)
    if not bpy.app.background:
        raise RuntimeError("只允许在独立后台进程生成模型")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.threads_mode = "FIXED"
    scene.render.threads = 6
    gate()
    front()
    study()
    grounds()
    objects = [batch.mesh(cache) for batch in BATCHES]
    print("Triangles:", sum(sum(len(f)-2 for f in batch.faces) for batch in BATCHES), flush=True)
    bake_and_tint(objects, BATCHES)
    packed = export_glb(cache, args.packer, "xiaoxiang.glb")
    for obj in objects:
        show_vertex_colors(obj)
    bake_probe(cache)
    OUTPUT.mkdir(parents=True, exist_ok=True)
    (OUTPUT / packed.name).write_bytes(packed.read_bytes())
    (OUTPUT / "xiaoxiang.hdr").write_bytes((cache / "xiaoxiang.hdr").read_bytes())
    manifest = dict(eye=EYE, fov=FOV, views=VIEWS, resident=dict(x=DAIYU[0], z=DAIYU[1]),
                    rooms=dict(divider=DIVIDER, back=-6, rearWall=REAR_WALL, width=11.6, doorX=REAR_DOOR),
                    walls=WALLS, water=WATERLINE, decks=BRIDGES)
    (DATA / "honglou.court3d.json").write_text(json.dumps(manifest, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"Exported {packed.name}: {packed.stat().st_size:,} bytes", flush=True)
    if args.proofs:
        args.proofs.mkdir(parents=True, exist_ok=True)
        render_proofs(args.proofs.resolve(), args.actor)


if __name__ == "__main__":
    main()
