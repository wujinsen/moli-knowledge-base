"""用独立的 Python + bpy 进程制作潇湘馆、通行数据与三机位 Cycles 样片。"""
import argparse
import json
from math import atan2, cos, pi, sin, tan, tau
from pathlib import Path
from random import Random

import bpy
from mathutils import Vector

from _xiaoxiang_materials import paint_atlas, prepare_surfaces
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
BATCHES = [TIMBER, PLASTER, STONE, ROCK, GROUND, TILE, GOLD, SILK, LAMP, LEAF, WATER, CERAMIC, INK, CANE]
WALLS, WATERLINE, BRIDGES = [], [], []
BRASS, TEAK, DARK, JADE = 0xd7aa5e, 0xe3c7a1, 0x9e8470, 0x285046
VIEWS = {
    "gate": {"x": 0, "z": 15.95, "pitch": 0.016, "yaw": 0},
    "court": {"x": 0, "z": 9.85, "pitch": 0.07, "yaw": 0},
    "study": {"x": 0, "z": -0.83, "pitch": -0.16, "yaw": -0.08},
}
EYE, FOV = 1.64, 58
DAIYU = (0.62, -3.66)


def obstacle(x, z, w, d):
    WALLS.append(dict(x=round(x, 4), z=round(z, 4), width=w, depth=d))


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
    if z < 0:
        INK.panel("silk", x, y, z+0.016, w, h)
    for j in range(count):
        cx = x + (j-(count-1)/2)*w/count
        width = w/count
        SILK.box(cx, y, z, width*0.98, h, 0.027, 0xe3d6ac)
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


def front():
    for s in (-1, 1):
        obstacle(s*5.8, -3, 0.24, 6.2)
        PLASTER.box(s*5.8, 1.76, -3, 0.24, 3.52, 6.2)
        obstacle(s*3.66, 0, 4.34, 0.24)
        for z in (0, -6):
            cx = s*3.66
            PLASTER.box(cx, 0.43, z, 4.34, 0.86, 0.26)
            STONE.box(cx, 0.28, z, 4.38, 0.31, 0.34, 0x999996)
            TIMBER.box(cx, 0.84, z, 4.33, 0.15, 0.36, TEAK, 0.019)
            PLASTER.box(cx, 3.2, z, 4.33, 0.65, 0.27)
            for side in (-1, 1):
                TIMBER.box(cx+side*2.048, 1.88, z, 0.248, 2.11, 0.28, DARK, 0.023)
            lattice(cx, z, 3.87, 1.89, 1.98, 6)
        TIMBER.box(s*1.465, 1.81, 0, 0.15, 3.36, 0.33, TEAK, 0.024)
        lantern(s*3.1, 2.36, 1.51)
        for row in range(4):
            cx = s*(2.19+row*0.98)
            TIMBER.box(cx, 0.51, 0.15, 0.898, 0.44, 0.069, TEAK, 0.025)
            TIMBER.box(cx, 0.51, 0.19, 0.77, 0.31, 0.046, DARK, 0.02)
        # 半卷湘帘，门中净空保留两米以上。
        SILK.grid([[(s*(1.46-u*span), y, -0.26+sin(36*u)*0.048) for u in [i/24 for i in range(25)]]
                   for y, span in [(0.2, 0.43), (0.92, 0.24), (1.24, 0.16), (2.03, 0.41), (2.68, 0.87), (3.11, 1.48)]],
                  0x739a8a)
        GOLD.box(s*1.37, 1.24, -0.325, 0.215, 0.075, 0.055, BRASS)

    obstacle(0, -6, 11.6, 0.24)
    PLASTER.box(0, 1.75, -6, 3.04, 3.5, 0.245)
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


def study():
    for x in [-4.9, -2.56, 0, 2.56, 4.9]:
        TIMBER.box(x, 3.23, -2.75, 0.195, 0.22, 6.4, TEAK, 0.022)
    for z in [-1.9, -3.92, -5.64]:
        TIMBER.box(0, 3.14, z, 11.4, 0.15, 0.135, DARK, 0.021)
    for s in (-1, 1):
        # 两侧暗间的落地花罩。
        for z in (-0.62, -4.28):
            TIMBER.box(s*2.96, 1.73, z, 0.153, 3.24, 0.15, TEAK, 0.012)
            obstacle(s*2.96, z, 0.153, 0.15)
        TIMBER.box(s*2.96, 2.99, -2.5, 0.18, 0.34, 5, DARK, 0.018)
        x = s*4.03
        obstacle(x, -5.21, 2.86, 0.76)
        TIMBER.box(x, 1.47, -5.54, 2.84, 2.64, 0.071, DARK)
        for k in range(4):
            TIMBER.box(x+(k-1.5)*0.913, 1.52, -5.18, 0.079, 2.69, 0.717, DARK, 0.009)
        for j in range(6):
            y = 0.34+j*0.49
            TIMBER.box(x, y, -5.16, 2.91, 0.063, 0.76, TEAK, 0.009)
            if j == 5:
                break
            for k in (-1, 0, 1):
                bx = x+k*0.913 + RNG.uniform(-0.12, 0.12)
                for i in range(RNG.randint(3, 6)):
                    by = y+0.072+i*0.064
                    bx += RNG.uniform(-0.026, 0.026)
                    cover = RNG.choice([0x3b5358, 0x985239, 0x46434b, 0x6e684d])
                    SILK.box(bx, by, -5.05, 0.54, 0.051, 0.381, 0xeadaaf)
                    SILK.box(bx, by+0.027, -5.045, 0.559, 0.009, 0.397, cover)
                    SILK.box(bx-0.245, by, -4.85, 0.063, 0.061, 0.018, cover)
                    SILK.box(bx+0.15, by, -4.85, 0.012, 0.061, 0.018, 0xa68e6d)
    SILK.box(0, 1.754, -5.835, 1.76, 2.71, 0.042, 0x998456)
    INK.panel("scroll", 0, 1.765, -5.81, 1.43, 2.39)
    for y in (0.4, 3.08):
        TIMBER.rod((-1, y, -5.8), (1, y, -5.8), 0.037, DARK)
    obstacle(-1.54, -3.36, 2.38, 1.06)
    TIMBER.box(-1.54, 0.91, -3.36, 2.38, 0.119, 1.06, TEAK, 0.024)
    TIMBER.box(-1.54, 0.818, -3.36, 2.26, 0.098, 0.98, DARK, 0.018)
    for x in [-2.55, -0.53]:
        for z in [-3.74, -2.98]:
            TIMBER.box(x, 0.508, z, 0.118, 0.64, 0.12, TEAK, 0.017)
            TIMBER.box(x, 0.245, z, 0.163, 0.123, 0.156, DARK, 0.019)
            TIMBER.beam((x, 0.57, z), (x+(0.22 if x < -1 else -0.22), 0.79, z), 0.062, 0.093, TEAK)
        TIMBER.box(x, 0.38, -3.36, 0.096, 0.08, 0.83, DARK)
    TIMBER.box(-1.54, 0.75, -2.96, 2.1, 0.127, 0.093, TEAK, 0.011)
    INK.panel("page", -1.48, 0.973, -3.34, 0.83, 0.588, True)
    for x in (-1.932, -1.035):
        SILK.rod((x, 1.015, -3.67), (x, 1.015, -3.01), 0.044, 0xf6e6c1, 16)
        TIMBER.rod((x, 1.015, -3.705), (x, 1.015, -2.975), 0.022, DARK)
    TILE.box(-0.74, 1.012, -3.45, 0.313, 0.076, 0.375, 0x242928, 0.035)
    CERAMIC.rod((-0.74, 1.049, -3.46), (-0.74, 1.054, -3.46), 0.118, 0x111510, 18)
    TIMBER.rod((-0.91, 1.06, -3.36), (-0.6, 1.081, -3.05), 0.011, TEAK)
    CERAMIC.spindle((-2.3, 0.973, -3.55), (-2.3, 1.233, -3.55),
                    [(0, 0.074), (0.08, 0.086), (0.9, 0.082), (1, 0.09)], 0x69958b, 24)
    for i in range(-2, 3):
        x, y, z = -2.3 + i*0.04, 1.365 + RNG.random()*0.094, -3.55 + RNG.uniform(-0.09, 0.09)
        TIMBER.rod((-2.3, 1.19, -3.55), (x, y, z), 0.011, TEAK)
        TILE.rod((x, y, z), (x+i*0.012, y+0.069, z), 0.017, 0x302621, end=0.001)
    obstacle(-1.9, -2.27, 0.61, 0.61)
    TIMBER.spindle((-1.9, 0.19, -2.27), (-1.9, 0.61, -2.27),
                   [(0, 0.26), (0.08, 0.27), (0.17, 0.23), (0.56, 0.295), (0.8, 0.25), (0.91, 0.3), (1, 0.3)], TEAK, 24)
    SILK.rod((-1.9, 0.61, -2.27), (-1.9, 0.66, -2.27), 0.28, 0x5c7971, 24)
    # 窗下小几和收口青瓷瓶。
    obstacle(1.88, -4.88, 0.83, 0.77)
    TIMBER.box(1.88, 0.858, -4.88, 0.83, 0.078, 0.77, TEAK, 0.014)
    for x in (1.55, 2.21):
        for z in (-5.16, -4.6):
            TIMBER.box(x, 0.5, z, 0.083, 0.64, 0.084, DARK, 0.01)
    CERAMIC.spindle((1.88, 0.9, -4.88), (1.88, 1.52, -4.88),
                    [(0, 0.12), (0.05, 0.131), (0.24, 0.162), (0.52, 0.176), (0.69, 0.083),
                     (0.76, 0.054), (0.95, 0.057), (1, 0.092)], 0x7ea599, 36)
    for i in range(5):
        branch = Vector((1.88+RNG.uniform(-0.4, 0.4), 1.89+RNG.random()*0.52, -4.78))
        TIMBER.rod((1.88, 1.48, -4.88), branch, 0.008, DARK, 6, 0.003)
        for j in range(6):
            flower(branch.lerp(Vector((1.88, 1.48, -4.88)), j*0.093), 0.039)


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


def grounds():
    GROUND.box(0, 0.003, 3.1, 21, 0.027, 27.2)
    for s in (-1, 1):
        obstacle(s*10.5, 1, 0.26, 23)
        PLASTER.box(s*10.5, 1.28, 1, 0.26, 2.56, 23)
        STONE.box(s*10.5, 0.23, 1, 0.34, 0.46, 23, 0x868985)
        TILE.box(s*10.5, 2.57, 1, 0.49, 0.154, 23, 0x3f4b4e, 0.032)
    obstacle(0, -10.5, 21, 0.28)
    PLASTER.box(0, 1.28, -10.5, 21, 2.56, 0.28)
    TILE.box(0, 2.57, -10.5, 21, 0.16, 0.51, 0x415153)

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
    pear(-4.25, -8.32)
    pear(7.92, -3.46)
    for x, z in [(4.1, -8), (-7, -5), (6.96, 1.7)]:
        CANE.rod((x, 0, z), (x, 1.29, z), 0.105, 0x647035)
        for j in range(14):
            leaf(Vector((x, 1.1, z)), j*2.41, RNG.uniform(0.95, 1.86), 0.31,
                 RNG.uniform(0.66, 1.65), RNG.choice([0x447632, 0x709b3c, 0x608a32]))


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
    bpy.ops.object.light_add(type="SUN", location=(-12, -14, 19))
    lamp = bpy.context.object
    lamp.rotation_euler = (-lamp.location).to_track_quat("-Z", "Y").to_euler()
    lamp.data.energy, lamp.data.angle = 3.9, 0.08
    lamp.data.color = (1, 0.891, 0.714)
    bpy.ops.object.light_add(type="AREA", location=(0, 2.3, 3.03))
    lamp = bpy.context.object
    lamp.data.energy, lamp.data.size, lamp.data.color = 104, 4.4, (1, 0.85, 0.71)
    bpy.ops.object.camera_add(location=blender((0, 1.8, 5.65)), rotation=(pi/2, 0, 0))
    probe = scene.camera = bpy.context.object
    probe.data.type = "PANO"
    probe.data.panorama_type = "EQUIRECTANGULAR"
    scene.render.filepath = str(cache / "xiaoxiang.hdr")
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(probe, do_unlink=True)


def render_proofs(folder, resident):
    """同机位对照。人物放在仅供预览的平面上，网页仍由可交互的立绘负责。"""
    scene = bpy.context.scene
    scene.render.resolution_x, scene.render.resolution_y = 1280, 720
    scene.render.image_settings.file_format = "PNG"
    scene.cycles.samples = 20
    bpy.ops.mesh.primitive_plane_add(location=blender((DAIYU[0], 1.09, DAIYU[1])), rotation=(pi/2, 0, 0))
    board = bpy.context.object
    board.scale = (1.35, 0.9, 1)
    mat = bpy.data.materials.new("Preview only")
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get("Principled BSDF")
    image = mat.node_tree.nodes.new("ShaderNodeTexImage")
    image.image = bpy.data.images.load(str(ROOT / "public" / resident["sprite"].lstrip("/")))
    for output, channel in [("Color", "Base Color"), ("Alpha", "Alpha")]:
        mat.node_tree.links.new(image.outputs[output], shader.inputs[channel])
    board.data.materials.append(mat)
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
    parser.add_argument("--proofs", type=Path, help="可选，另输出三张同机位样片和打包的 .blend")
    args = parser.parse_args()
    cache = args.cache.resolve()
    places = json.loads((DATA / "红楼梦.garden_map.json").read_text(encoding="utf-8"))
    resident = next(n for n in json.loads((DATA / "红楼梦.garden_scene_full.json").read_text(encoding="utf-8"))["npcs"]
                    if n["id"] == "林黛玉")
    location = next(n for n in places["nodes"] if n["id"] == resident["at"])
    lines = json.loads((DATA / "红楼梦.dialogues.json").read_text(encoding="utf-8"))["pools"][resident["id"]]
    prepare_surfaces(cache)
    paint_atlas(cache, args.font, location, "".join(line["text"] for line in lines if line["chapter"] == 27))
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
                    walls=WALLS, water=WATERLINE, decks=BRIDGES)
    (DATA / "honglou.court3d.json").write_text(json.dumps(manifest, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"Exported {packed.name}: {packed.stat().st_size:,} bytes", flush=True)
    if args.proofs:
        args.proofs.mkdir(parents=True, exist_ok=True)
        render_proofs(args.proofs.resolve(), resident)


if __name__ == "__main__":
    main()
