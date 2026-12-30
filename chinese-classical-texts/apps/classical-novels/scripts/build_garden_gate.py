"""大观园正门（第 17 回）：五开间素木卷棚、两翼粉墙、入园障景。局部原点在门轴中点。"""
import argparse
import json
from math import cos, pi, sin, sqrt, tan, tau
from pathlib import Path
from random import Random

import bpy
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFont

from _xiaoxiang_materials import prepare_surfaces
from _xiaoxiang_mesh import Batch, bake_and_tint, blender, export_glb, linear, show_vertex_colors


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "src" / "data"
OUT = ROOT / "public" / "honglou" / "scene3d"
RNG = Random(1718)
WOOD, TILE, LIME, PAVE, ROCK, SOIL, GREEN, SCRIPT = [Batch(name) for name in
    ("Timber", "GreyTile", "Limewash", "Paving", "Limestone", "Grove", "Foliage", "Inscription")]
STATIC = [WOOD, TILE, LIME, PAVE, ROCK, SOIL, GREEN, SCRIPT]
LEAVES = {name: [Batch("Timber"), Batch("Bronze")] for name in ("WestLeaf", "EastLeaf")}
ELM, WALNUT, PALE, ASH, BRONZE = 0xc8e6ec, 0x839fac, 0xf7fffb, 0x535e63, 0x907953

# 五开间指六道柱线，并非五扇相同的门。开间宽、进深与南向落位都是复原假设。
POSTS = [-8.76, -5.64, -2.16, 2.16, 5.64, 8.76]
HINGE, BASE, LANDING, STEP_END, STAIR = 1.78, 0.78, 2.8, 4.7, 2.16
WING, APRON, SCREEN = 23, 37, 16
VIEWS = {
    "main-gate": dict(x=0, z=15.9, pitch=0.127, yaw=0),
    "gate-eaves": dict(x=-13.1, z=12.1, pitch=0.155, yaw=-0.686),
    "gate-carving": dict(x=4.35, z=5.42, pitch=-0.221, yaw=0.13),
    "gate-open": dict(x=0, z=3.45, pitch=0.045, yaw=0),
    "gate-path": dict(x=-4.56, z=-8.3, pitch=0.128, yaw=0.123),
}
BLOCKS = []
TREES = [
    (-15.02, 3.48, 9.54, 1.76), (13.004, 3.92, 8.89, -1.87),
    (-15.3, -3.2, 7.4, -0.66), (16.52, -1.7, 7.8, 0.4),
    (-9.51, -9.4, 8.83, 1.57), (9.83, -10.221, 9.78, -0.647),
    (-2.38, -17.94, 7.721, 1.1), (4.261, -18.634, 6.727, -1.4),
    (-16.02, 17.6, 7.79, 1.43), (15.947, 23.6, 8.76, -0.933),
]
# 中路尽头分出两条小径。西径穿石洞，末端与网页中通往沁芳亭的园路相接。
TRAILS = [
    [(-1.08, -9.84), (-1.7, -10.98), (-3.34, -11.58), (-5.31, -12.29), (-6.16, -14.67),
     (-6.1, -16.41), (-6.61, -18.266), (-6.88, -19.84)],
    [(1.08, -9.84), (1.77, -10.91), (3.74, -11.24), (5.96, -12.08), (7.34, -14.07),
     (7.4, -16.55), (8.1, -18.367), (8.92, -19.84)],
]


def obstacle(x, z, width, depth):
    BLOCKS.append(dict(x=round(x, 3), z=round(z, 3), width=round(width, 3), depth=round(depth, 3)))


def steps(n):
    return (i/n for i in range(n+1))


def relief(batch, x, y, z, dx, dy, width, height, color):
    """叶缘内卷，中肋凸起；来自网格的侧影在斜视和逆光下也可辨认。"""
    length = max(0.001, (dx*dx+dy*dy)**0.5)
    rows = []
    for t in steps(8):
        spread = sin(t*pi)**0.74
        row = []
        for s in (-1, -0.45, 0, 0.45, 1):
            offset = (s+0.45*sin(t*pi))*width*spread*(1+0.12*sin(t*5*pi))
            row.append((x+t*dx-dy*offset/length, y+t*dy+dx*offset/length,
                        z+height*spread*(1-0.72*abs(s))))
        # 正反两面的雕饰要朝向各自的外侧，否则遮蔽烘焙会把迎光面压黑。
        rows.append(row[::-1] if height > 0 else row)
    batch.grid(rows, color)


def rosette(batch, x, y, z, r, color, depth, n=8):
    for i in range(n):
        a = tau*i/n
        relief(batch, x, y, z, r*cos(a), r*sin(a), r*0.21, depth, color)
    batch.rod((x, y, z), (x, y, z+depth*1.18), 0.19*r, color, 12)


def scrollwork(x, y, z, span, size, side):
    """白石台矶上的西番草用连续 S 茎、翻叶和花心做浅浮雕。"""
    count = max(1, round(span/size))
    length = span/count
    for i in range(count):
        u = x-span/2+i*length
        points = [(u+length*t, y+size*0.112*sin(t*tau), z+side*0.011) for t in steps(28)]
        for p, q in zip(points, points[1:]):
            LIME.rod(p, q, size*0.014, 0xe9ebe0, 6)
        for s in (-1, 1):
            tip = (u+length*(0.5+s*0.24), y-s*size*0.11, z+side*0.011)
            curl = [tip]
            for t in steps(19):
                a = (t*1.52-0.5)*pi
                r = size*(0.086-0.062*t)
                curl.append((tip[0]+s*(0.113*size+r*cos(a)), y+s*(-0.024*size+r*sin(a)), tip[2]))
            for p, q in zip(curl, curl[1:]):
                LIME.rod(p, q, 0.012, PALE, 6)
            for j in range(3):
                relief(LIME, tip[0], tip[1], z, -s*length*(0.046+j*0.05),
                       s*size*(0.254-j*0.042), size*0.032, side*0.053, 0xf2f2e9)
            relief(LIME, tip[0]+s*0.136, y+s*0.032, z, s*0.119, s*0.11, 0.035, side*0.035, PALE)
        rosette(LIME, u+length*0.5, y, z, size*0.124, 0xfffcf0, side*0.061)


def plinth():
    for s in (-1, 1):
        x = s*(9.14+STAIR)/2
        width = 9.14-STAIR
        obstacle(x, 0, width, 2*LANDING)
        for y, h, d, tone in [(0.084, 0.168, 5.54, 0xb6bcbf), (0.393, 0.474, 5.425, 0xd7d9d4),
                              (0.637, 0.08, 5.53, 0xe3e5e4), (0.724, 0.112, 5.6, 0xf5f4ee)]:
            LIME.box(x, y, 0, width, h, d, tone, 0.016)
        for face in (-1, 1):
            scrollwork(x, 0.394, face*2.713, width-0.12, 1.115, face)
            for y in (0.194, 0.592):
                LIME.box(x, y, face*2.731, width, 0.028, 0.053, PALE, 0.008)
            a = (s*(STAIR+0.144), 0.144, face*STEP_END)
            b = (a[0], BASE+0.055, face*LANDING)
            LIME.beam(a, b, 0.288, 0.234, 0xe9ecea, 0.024)
            obstacle(a[0], face*(LANDING+STEP_END)/2, 0.288, STEP_END-LANDING)
            # 门枕石：束腰、鼓面和素色花瓣。
            px, pz = s*1.941, face*2.632
            obstacle(px, pz, 0.436, 0.63)
            LIME.box(px, 0.941, pz, 0.436, 0.32, 0.63, 0xe5e7e7, 0.029)
            LIME.rod((px-0.157, 1.25, pz), (px+0.157, 1.25, pz), 0.267, 0xe8eaf0, 32)
            for d in (-1, 1):
                LIME.rod((px+d*0.151, 1.25, pz), (px+d*0.18, 1.25, pz), 0.213, 0xcad0cd, 24)
                LIME.rod((px+d*0.18, 1.25, pz), (px+d*0.192, 1.25, pz), 0.155, PALE, 20)
                for i in range(10):
                    a = i*tau/10
                    LIME.rod((px+d*0.19, 1.25, pz),
                             (px+d*0.205, 1.25+0.124*sin(a), pz+0.124*cos(a)), 0.014, 0xd4d7d8, 6)
    for face in (-1, 1):
        run = (STEP_END-LANDING)/5
        for i in range(5):
            top = BASE*(i+1)/5
            z = face*(STEP_END-(i+0.5)*run)
            # 踏面挑出踢面，不能与下面的石条共面。
            LIME.box(0, (top-0.058)/2, z, 2*STAIR, top-0.058, run, 0xcbd0cf, 0.005)
            LIME.box(0, top-0.029, z+face*0.015, 2*STAIR, 0.058, run+0.026, 0xebece9, 0.009)
    for i in range(8):
        LIME.box(0, BASE/2, -LANDING+(i+0.5)*LANDING/4, 2*STAIR, BASE, LANDING/4, 0xf2eee8, 0.006)


def tile_height(x, z):
    # 卷棚两坡的切线在顶部相接，不用尖脊、吻兽或宫殿重檐。
    t = abs(z)/3.9
    rise = (sqrt(t*t+0.16**2)-0.16)/(sqrt(1+0.16**2)-0.16)
    return 5.44+2.69*(1-rise)*(1-0.44*rise)+0.673*(x/10.1)**6*(0.25+0.75*t**3)


def roof():
    n, w = 90, 10.1
    # 筒瓦逐垄越过圆脊，成对压住板瓦接缝。瓦垄底层留给檐下仰视。
    zs = [3.9*cos(pi*t) for t in steps(42)]
    TILE.grid([[(x, tile_height(x, z), z) for x in [w*(2*t-1) for t in steps(n)]] for z in zs],
              0x424e53, repeat=(12, 5))
    for i in range(n+1):
        x = (i*2/n-1)*w
        rows = []
        for j in range(-18, 19):
            z = -3.9*j/18
            # 搭瓦处按同一方向排截面，避免过脊后倒折。
            for seam in ((0.012, 0.0) if 0 < abs(j) < 18 else (0.0,)):
                r = (0.105 if i in (0, n) else 0.078) + seam
                rows.append([(x-r*cos(pi*t), tile_height(x, z+seam)+0.002+r*sin(pi*t),
                              z+seam) for t in steps(7)])
        TILE.grid(rows, RNG.choice([0x555f62, 0x4d565b, 0x576467, 0x536068]), repeat=(0.24, 7))
        for face in (-1, 1):
            z, y = face*3.9, tile_height(x, 3.9)
            for r, offset, color in [(0.093, 0.039, ASH), (0.074, 0.048, 0x37454b), (0.055, 0.054, 0x768487)]:
                TILE.rod((x, y, z-face*0.02), (x, y, z+face*offset), r, color, 12)
            for j in range(6):
                a = j*pi/3
                u, v = 0.043*cos(a), 0.043*sin(a)
                TILE.face([(x+v*0.235, y-u*0.235, z+face*0.055), (x+u, y+v, z+face*0.056),
                           (x-v*0.235, y+u*0.235, z+face*0.055), (x, y, z+face*0.067)], 0xb5c3bf)
            if i < n:
                x1 = x+2*w/n
                TILE.face([(x, y, z), ((x+x1)/2, y-0.14, z), (x1, tile_height(x1, z), z)], ASH)
            if i % 2 == 0:
                WOOD.beam((x, y-0.174, z-face*0.129), (x, tile_height(x, 2.04)-0.22, face*2.04),
                          0.119, 0.128, ELM, 0.014)
            if i:
                prev = x-2*w/n
                WOOD.beam((prev, tile_height(prev, z)-0.12, face*3.61),
                          (x, y-0.12, face*3.61), 0.179, 0.239, WALNUT)
    for s in (-1, 1):
        # 山墙以外的悬挑段，檩头、望板和博风板要沿卷棚收口。
        WOOD.grid([[(s*x, tile_height(x, z)-0.082, z) for x in (8.89, 9.35, 9.76, 10.042)]
                   for z in zs], WALNUT, repeat=(1.1, 5))
        for a, b in zip(zs, zs[1:]):
            for x, offset, h, tone in [(10.017, 0.16, 0.323, WALNUT), (9.68, 0.356, 0.154, ELM)]:
                WOOD.beam((s*x, tile_height(x, a)-offset, a), (s*x, tile_height(x, b)-offset, b),
                          0.153, h, tone, 0.009)
            # 收山面：檐边沿卷棚弧线封护，不露空腔。
            LIME.face([(s*8.912, 5.08, a), (s*8.912, 5.08, b),
                       (s*8.912, tile_height(8.912, b), b), (s*8.912, tile_height(8.912, a), a)], 0xa2a7a4)
    for z in (-3.45, -2.81, -1.84, 0, 1.84, 2.81, 3.45):
        h = tile_height(0, z)-0.268
        WOOD.rod((-8.835, h, z), (8.835, h, z), 0.146, ELM, 14)
        for s in (-1, 1):
            WOOD.rod((s*8.82, h, z), (s*9.92, tile_height(9.68, z)-0.268, z), 0.146, ELM, 14)
    WOOD.box(0, 5.285, 0, 17.899, 0.14, 6.756, WALNUT)


def column(x, z):
    LIME.box(x, BASE+0.066, z, 0.633, 0.135, 0.641, 0xdfe4e3, 0.026)
    LIME.spindle((x, 0.89, z), (x, 1.237, z),
                 [(0, 0.31), (0.12, 0.31), (0.2, 0.267), (0.43, 0.262),
                  (0.61, 0.29), (0.8, 0.27), (0.93, 0.223), (1, 0.215)], 0xeaeee7, 26)
    WOOD.rod((x, 1.213, z), (x, 5.212, z), 0.191, ELM, 28, 0.168)
    for dy, h, w in [(0, 0.132, 0.501), (0.14, 0.159, 0.727), (0.288, 0.166, 0.472)]:
        WOOD.box(x, 4.665+dy, z, w, h, 0.468+dy*1.4, ELM, 0.019)
    # 素木雀替：圆角弧下沿和透空叶尖，不在梁枋上施朱粉。
    for s in (-1, 1):
        if abs(x+s*0.9) > 9:
            continue
        pts = [(x+s*(0.13+0.797*t), 4.032+0.562*(1-(1-t)**2.46), z) for t in steps(12)]
        for a, b in zip(pts, pts[1:]):
            WOOD.beam(a, b, 0.137, 0.071, ELM)
        for j in range(5):
            t = (j+1)/7
            xx = x+s*(0.13+0.76*t)
            WOOD.box(xx, 4.61-0.27*(1-t)**2.5, z, 0.048, 0.54*(1-t)**2.5+0.046, 0.079, WALNUT)
        relief(WOOD, x+s*0.152, 4.253, z+0.074, s*0.38, 0.313, 0.063, 0.029, PALE)


def fret(x, y, z, size, color):
    # 海棠花心，四角连枝。
    for s in (-1, 1):
        for t in (-1, 1):
            pts = [(x+s*size*u, y+t*size*v, z) for u, v in
                   [(0, 0.32), (0.155, 0.32), (0.189, 0.189), (0.32, 0.155), (0.32, 0)]]
            for a, b in zip(pts, pts[1:]):
                WOOD.beam(a, b, 0.034, 0.028, color)
            WOOD.beam(pts[2], (x+s*size/2, y+t*size/2, z), 0.036, 0.027, color)


def panel(x, w, z, side, end):
    """水磨砖裙墙、槛窗和上部横披。稍间换直棂，次间作连枝花格。"""
    PAVE.box(x, 1.179, z, w, 0.793, 0.235, 0x697681)
    for j in range(7):
        columns = 7 if j % 2 else 8
        for k in range(columns):
            a = max(0, (k-0.5*(columns-7))/7)
            b = min(1, (k+1-0.5*(columns-7))/7)
            PAVE.box(x+w*((a+b)/2-0.5), 0.84+0.115*j, z+side*0.113, w*(b-a)-0.004,
                     0.111, 0.098, RNG.choice([0xc4cbd2, 0xb8c1ca, 0xbcc5cb]), 0.004)
    for height, depth in [(1.604, 0.426), (1.738, 0.304), (3.868, 0.298), (4.55, 0.388)]:
        WOOD.box(x, height, z, w, 0.125, depth, ELM, 0.017)
        WOOD.box(x, height+0.063, z, w, 0.024, depth-0.031, PALE, 0.007)
    for s in (-1, 1):
        WOOD.box(x+s*(w/2-0.04), 3.07, z, 0.132, 2.912, 0.303, WALNUT, 0.016)
    LIME.box(x, 3.155, z, w-0.16, 2.691, 0.04, 0xe5ddc1 if not end else 0xdedcc3)
    count = 5 if end else 6
    pitch = (w-0.18)/count
    front = z+side*0.065
    for i in range(count):
        cx = x+(i+0.5-count/2)*pitch
        WOOD.box(cx-pitch/2, 2.789, front, 0.052, 2.006, 0.089, ELM, 0.006)
        for j in range(4):
            y = 2.049+j*0.5
            if end and j in (1, 2):
                for s in (-1, 1):
                    WOOD.box(cx+s*pitch/6, y, front, 0.026, 0.5, 0.055, ELM)
            else:
                fret(cx, y, front, min(0.5, pitch), ELM)
        for j in range(3):
            WOOD.box(cx, 2.3+j*0.5, front, pitch, 0.034, 0.08, ELM)
        WOOD.box(cx-pitch/2, 4.218, front, 0.036, 0.572, 0.063, WALNUT)
        fret(cx, 4.208, front, pitch, WALNUT)
    for i in range(4):
        u = x+(i-1.5)*w/4
        WOOD.box(u, 1.338, z+side*0.247, w/4-0.019, 0.296, 0.089, WALNUT, 0.014)
        for s in (-1, 1):
            relief(WOOD, u+s*0.038, 1.298, z+side*0.294, s*w*0.086, 0.117, 0.041, side*0.017, ELM)
        rosette(WOOD, u, 1.349, z+side*0.294, 0.095, PALE, side*0.025, 6)


def ring(batch, x, y, z, radius, thickness, color):
    batch.grid([[(x+(radius+thickness*cos(v*tau))*cos(u*tau),
                  y+(radius+thickness*cos(v*tau))*sin(u*tau), z+thickness*sin(v*tau))
                 for u in steps(36)] for v in steps(8)], color)


def doors():
    """两扇门分别合批，木刻与铜件随各自门轴向园内打开。"""
    for s, (wood, metal) in zip((-1, 1), LEAVES.values()):
        x = s*HINGE/2
        for i in range(7):
            wood.box(x+(i-3)*HINGE/7, 2.51, 0, HINGE/7-0.005, 3.392, 0.122,
                     RNG.choice([ELM, 0xcfe5e6, 0xbad9dd]), 0.007)
        for t in (-1, 1):
            wood.box(x+t*(HINGE/2-0.084), 2.51, 0, 0.15, 3.407, 0.192, WALNUT, 0.014)
        for yy in (0.938, 1.65, 3.592, 4.111):
            wood.box(x, yy, 0, HINGE-0.215, 0.142, 0.173, WALNUT, 0.012)
            for j in (-1, 1):
                wood.box(x, yy+j*0.067, 0.085, HINGE-0.25, 0.018, 0.022, PALE)
        for j in range(4):
            wood.box(x, 1.186+j*0.833, -0.099, HINGE-0.17, 0.125, 0.079, ELM, 0.016)
        for y, h in ((1.308, 0.512), (2.62, 1.771), (3.86, 0.367)):
            for t in (-1, 1):
                wood.box(x+t*0.677, y, 0.082, 0.044, h, 0.042, ELM, 0.01)
                wood.box(x, y+t*(h/2-0.029), 0.082, 1.35, 0.052, 0.044, ELM, 0.01)
            if y != 2.62:
                for k in range(-2, 3):
                    rosette(wood, x+k*0.231, y, 0.062, 0.104, PALE, 0.033, 6)
        for r in (0.353, 0.394):
            ring(wood, x, 2.847, 0.074, r, 0.015, PALE)
        for j in range(12):
            a = j*tau/12
            relief(wood, x, 2.847, 0.063, 0.346*cos(a), 0.346*sin(a), 0.051, 0.049, PALE)
        rosette(wood, x, 2.847, 0.096, 0.16, ELM, 0.051)
        for k in range(3):
            cx, cy = s*(HINGE-0.145), 1.168+k*1.305
            metal.box(cx, cy, 0.109, 0.248, 0.072, 0.024, BRONZE, 0.007)
            metal.rod((cx, cy, 0.104), (cx, cy, 0.139), 0.019, BRONZE)
        cx = s*0.297
        metal.rod((cx, 2.19, 0.061), (cx, 2.19, 0.117), 0.168, 0x524335, 8)
        rosette(metal, cx, 2.19, 0.117, 0.143, BRONZE, 0.044)
        metal.rod((cx, 2.19, 0.112), (cx, 2.19, 0.219), 0.047, BRONZE)
        ring(metal, cx, 2.051, 0.172, 0.132, 0.021, 0xc0a16d)


def portico():
    plinth()
    WOOD.box(0, 4.644, 0, 3.642, 0.849, 0.281, ELM)
    for x in POSTS:
        WOOD.box(x, 5.14, 0, 0.21, 0.268, 5.744, ELM, 0.018)
    for side in (-1, 1):
        for x in POSTS:
            column(x, side*2.126)
        for i, (a, b) in enumerate(zip(POSTS, POSTS[1:])):
            if i != 2:
                panel((a+b)/2, b-a, 1.348*side, side, i in (0, 4))
            x = (a+b)/2
            WOOD.box(x, 4.723, side*2.126, b-a, 0.328, 0.343, ELM, 0.025)
            WOOD.box(x, 5.019, side*2.126, b-a, 0.224, 0.392, WALNUT, 0.023)
            for j in range(8):
                WOOD.box(a+(j+0.5)*(b-a)/8, 5.144, side*2.31, 0.123, 0.126, 0.773, ELM, 0.009)
            for j in (-1, 1):
                WOOD.box(x, 4.72+j*0.113, side*2.314, b-a, 0.027, 0.043, PALE)
            for j in range(-3, 4):
                rosette(WOOD, x+j*0.338, 4.726, side*2.298, 0.098, PALE, side*0.024, 6)
        PAVE.box(side*8.739, 2.928, 0, 0.308, 4.312, 3.921, 0x9da5af)
        PAVE.box(side*1.987, 2.907, 0, 0.376, 4.258, 3.084, 0xaeb6bd)
        for x in (1.925, 5.64):
            WOOD.box(side*x, 2.93, 0, 0.287, 4.29, 2.962, ELM, 0.015)
        WOOD.rod((side*1.83, 0.798, 0), (side*1.83, 4.641, 0), 0.092, WALNUT, 18)
        obstacle(side*(HINGE+0.19), 0, 0.38, 4.82)
        for y in (4.282, 4.951):
            WOOD.box(0, y, side*0.155, 3.636, 0.128, 0.154, WALNUT, 0.017)
        for i in (-3, -1, 1, 3):
            WOOD.rod((i*0.388, 4.584, 0), (i*0.388, 4.584, 0.37*side), 0.122, WALNUT, 8)
            rosette(WOOD, i*0.388, 4.584, 0.372*side, 0.104, PALE, 0.033*side)
    doors()
    roof()


def tiger_stone(x, y, z, w, h):
    """在灰缝上嵌入不规则、略有起伏的杂色石，不用规则砖缝模拟虎皮石。"""
    contour = [(-0.48, -0.19), (-0.33, -0.48), (0.29, -0.48), (0.49, -0.27),
               (0.49, 0.22), (0.26, 0.48), (-0.25, 0.48), (-0.48, 0.27)]
    rim = [(x+dx*w*RNG.uniform(0.9, 1.02), y+dy*h*RNG.uniform(0.88, 1.02))
           for dx, dy in contour]
    tone = RNG.choice([0xb2a791, 0xc6a472, 0x8c7868, 0x838989, 0xcebf9e, 0x746b60, 0xf3e6c5])
    for side in (-1, 1):
        p = [(px, py, z+side*0.201) for px, py in rim]
        q = [(x+0.83*(px-x), y+0.83*(py-y), z+side*(0.26+RNG.uniform(0, 0.024))) for px, py in rim]
        for i in range(len(p)):
            PAVE.face([p[i-1], p[i], q[i], q[i-1]], tone)
            PAVE.face([q[i-1], q[i], (x, y, z+side*0.293)], tone)


def wings():
    for s in (-1, 1):
        for a, b, height in ((8.73, 12.1, 3.76), (12.1, 17.45, 3.25), (17.45, WING, 2.79)):
            x, width = s*(a+b)/2, b-a
            LIME.box(x, height/2, 0, width, height, 0.419, 0xffffff)
            PAVE.box(x, 0.472, 0, width, 0.944, 0.447, 0x8e8880)
            obstacle(x, 0, width, 0.59)
            for j in range(3):
                n = round(width/0.448) + j % 2
                for k in range(n):
                    tiger_stone(s*(a+width*(k+0.5)/n), 0.161+0.31*j, 0, width/n, 0.315)
            TILE.box(x, 0.964, 0, width, 0.067, 0.57, 0x848787, 0.011)
            TILE.box(x, height, 0, width, 0.107, 0.691, ASH, 0.017)
            TILE.box(x, height+0.097, 0, width, 0.106, 0.777, 0x3f4a4c, 0.011)
            for i in range(round(width/0.181)):
                tx = s*(a+0.078+i*0.181)
                for face in (-1, 1):
                    TILE.rod((tx, height+0.268, 0), (tx, height+0.119, face*0.433), 0.065, ASH, 8)
            TILE.rod((s*a, height+0.262, 0), (s*b, height+0.262, 0), 0.087, ASH, 10)


def crag(rings, repeat):
    """让苔斑跟随石面的阴湿纹理，不能用悬在石头外面的碎片模拟。"""
    offset = len(PAVE.tint)
    PAVE.grid(rings, repeat=repeat)
    chalk, moss = linear(0xfbfdf9), linear(0x789349)
    for i in range(offset, len(PAVE.tint)):
        x, z, y = PAVE.points[i]
        pattern = sin(x*3.74+z*5.1) + cos(y*4.5-x*1.94) + 0.73*sin(17.1*y+z*7.83)
        weight = min(1, max(0, pattern*0.6-0.57+0.34*cos(5*y)+max(0, 1.3-y)*0.46))
        PAVE.tint[i] = tuple(c+(m-c)*weight for c, m in zip(chalk, moss))


def boulder(x, z, w, h, depth, *, moss=False, shift=0, high=False):
    """白石分层收放，石脚用于碰撞，出挑和孔隙不由外接球代替。"""
    n = 42 if high else 13
    profile = [(0, 0.88), (0.28, 1), (0.7, 0.83), (0.95, 0.55), (1, 0.12)]
    if high:
        profile = [(0, 0.98), (0.14, 0.97), (0.24, 0.89), (0.33, 0.84), (0.37, 0.78),
                   (0.42, 0.81), (0.47, 0.66), (0.53, 0.78), (0.57, 0.75), (0.62, 0.88),
                   (0.66, 0.92), (0.72, 1.0), (0.75, 0.91), (0.81, 0.96), (0.86, 0.89),
                   (0.92, 0.83), (0.96, 0.64), (0.967, 0.47), (1, 0.16)]
    if h > 0.52:
        obstacle(x, z, w*0.868, depth*0.886)
    phase = RNG.random()*tau
    rough = [0.921+0.107*sin(4*tau*i/n+phase)+RNG.uniform(-0.139, 0.117) for i in range(n)]
    rings = []
    for t, scale in profile:
        row = []
        for i in range(n):
            a = i*tau/n
            r = scale*rough[i]*RNG.uniform(0.91, 1.09)*(1+0.094*cos(a*3+phase+t*11))
            row.append((x+shift*t+w*0.46*sin(a+0.19*t)*r,
                        h*t*(1+0.039*sin(a*3+t*9)+0.018*cos(a*7+phase))-0.046,
                        z+depth*0.48*cos(a)*r))
        rings.append(row+[row[0]])
    if high:
        crag(rings, (w*1.8, h*0.69))
    else:
        stone = ROCK if moss else PAVE
        stone.grid(rings, RNG.choice([0xedf0ee, 0xc6c9ce, 0xf7fff9, 0xcfd3dc]), repeat=(w*1.6, h*0.6))
    ROCK.face(rings[-1][:-1], 0xb2c793)


def grotto():
    """西径上方横跨白石，洞口两侧的落脚石另计碰撞，洞顶不占地。"""
    rings = []
    for t in steps(42):
        a = pi*(1-t)
        x, y = -6.18+2.24*cos(a), 0.38+3.23*sin(a)
        row = []
        for j in range(32):
            b = j*tau/32
            r = (0.85+0.143*sin(5*a+3*b)+0.096*cos(7*b-4*a))*RNG.uniform(0.9, 1.12)
            row.append((x+r*cos(a)*cos(b), y+r*sin(a)*cos(b),
                        -16.68+0.25*sin(a*4)+r*1.6*sin(b)))
        rings.append(row+[row[0]])
    crag(rings, (4.9, 5.6))
    for i in range(11):
        boulder(-8.08, -14.4-i*0.414, 1.61, RNG.uniform(0.65, 1.62), 1.13, moss=True)


def mirror_stone():
    """在整块白石朝南的天然断面留题，四周接回山体，不另挂矩形牌。"""
    x, y, z = -3.53, 2.438, -13.381
    obstacle(x, z-0.944, 1.85, 1.92)
    outline = [(-0.574, -0.908), (-0.317, -1.22), (0.243, -1.184), (0.501, -1.04),
               (0.619, -0.481), (0.53, 0.747), (0.382, 1.072), (0.173, 1.237),
               (-0.231, 1.196), (-0.548, 0.953), (-0.617, 0.242)]
    face = [(x+u, y+v, z-0.065*v) for u, v in outline]
    SCRIPT.face(face, uv=[(u/1.26+0.5, v/2.5+0.5) for u, v in outline])
    rows = [face+[face[0]]]
    for width, height, dz in [(1.24, 1.11, 0.064), (1.46, 1.23, 0.25), (1.83, 1.36, 0.631),
                              (1.61, 1.76, 1.04), (2.23, 1.89, 1.65), (2.29, 1.83, 2.61)]:
        row = [(x+u*width*RNG.uniform(0.86, 1.14), y+v*height*RNG.uniform(0.95, 1.13),
                z-0.065*v-dz*RNG.uniform(0.874, 1.13)) for u, v in outline]
        rows.append(row+[row[0]])
    crag(rows, (3.7, 1.26))
    boulder(x, z-0.29, 1.61, 1.45, 1.39, moss=True)


def sprig(x, y, z, size, color):
    """叶柄、弧形叶缘与下垂的叶尖共用一簇枝头。"""
    angle = RNG.random()*tau
    for i in range(6):
        a = angle+i*2.4
        r = size*RNG.uniform(0.61, 1.16)
        u, v = cos(a)*r, sin(a)*r
        rise, spread = RNG.uniform(-0.54, 0.53), RNG.uniform(0.118, 0.195)
        outline = [(0, 0), (0.27, 0.58), (0.51, 1), (0.74, 0.64), (1, 0), (0.71, -0.81), (0.39, -1)]
        GREEN.face([(x+t*u-s*v*spread, y+r*(rise*t+0.17*sin(t*pi)-0.137*t*t), z+t*v+s*u*spread)
                    for t, s in outline], color)


def fern(x, z, scale):
    for i in range(9):
        a = i*2.4+x+z
        r, h = RNG.uniform(0.34, 1.12)*scale, RNG.uniform(0.36, 0.96)*scale
        rows = []
        for t in steps(6):
            w = (0.004+0.079*sin(t*pi)**0.64)*scale
            rows.append([(x+cos(a)*r*t-s*w*sin(a), 0.016+h*(2.53*t-1.94*t*t)-abs(s*w)*0.55,
                          z+sin(a)*r*t+s*w*cos(a)) for s in (-1, 0, 1)])
        GREEN.grid(rows, RNG.choice([0x4f772d, 0x849c48, 0x62783b, 0x487241, 0x7f9749]))


def tree(x, z, height, lean, shade, *, secondary=False):
    obstacle(x, z, 0.55, 0.55)
    foot = Vector((x, 0, z))
    elbow = foot+Vector((lean*0.26, height*0.317, 0.34))
    fork = foot+Vector((lean*0.78, height*0.59, -0.25))
    bark = 0x718c96
    WOOD.rod(foot, foot.lerp(elbow, 1.062), 0.304, bark, 14, 0.176)
    WOOD.rod(elbow.lerp(foot, 0.056), fork, 0.183, bark, 13, 0.076)
    count = 6 if secondary else 10
    for i in range(count):
        a = i*2.4
        start = elbow.lerp(fork, i/(count-1))
        end = start+Vector((cos(a)*height*0.305+0.36*lean, height*RNG.uniform(0.163, 0.3), sin(a)*height*0.247))
        knee = start.lerp(end, 0.52)+Vector((0.21*sin(a), -0.32, 0.238*cos(a)))
        WOOD.rod(start, knee, 0.098, bark, 9, 0.073)
        WOOD.rod(knee, end, 0.076, bark, 8, 0.029)
        for j in range(4):
            tip = end+Vector((cos(j*1.74+a)*1.37, RNG.uniform(0.17, 1.51), sin(j*1.74+a)*1.28))
            WOOD.rod(end, tip, 0.037, bark, 6, 0.009)
            for k in range(0, 9, 2 if secondary else 1):
                joint = tip.lerp(end, k/11)
                p = joint+Vector((RNG.uniform(-0.61, 0.61), RNG.uniform(-0.22, 0.42), RNG.uniform(-0.52, 0.52)))
                WOOD.spindle(joint, p, [(0, 0.012), (1, 0.005)], bark, 3, cap=False)
                sprig(*p, RNG.uniform(0.28, 0.433), RNG.choice(shade))


def paving():
    SOIL.box(0, -0.017, (APRON-22)/2, WING*2+1, 0.059, APRON+24, 0xd8e1d2)
    # 铺地错缝，脚下中路用较大整石，两侧铺窄砖。
    for i in range(32):
        z = 3.034+i*1.119
        if i >= 2:
            for j in (-1, 0, 1):
                PAVE.box(j*1.529, 0.008, z, 1.522, 0.082, 1.109, RNG.choice([0xd3d5d2, 0xe2ded4, 0xe4e3d9]), 0.009)
        for s in (-1, 1):
            if i >= 2:
                PAVE.box(s*2.367, 0.026, z, 0.135, 0.052, 1.111, 0x848c8b, 0.005)
            for j in range(6+i % 2):
                a = max(0, j-0.5*(i % 2))
                b = min(6, j+1-0.5*(i % 2))
                PAVE.box(s*(2.438+0.678*(a+b)), 0.008, z, 1.356*(b-a)-0.009, 0.082, 1.109,
                         RNG.choice([0xd3d5d2, 0xdbe0e3, 0xbac4c7, 0xc6c4be]), 0.012)
            PAVE.box(s*10.725, 0.049, z, 0.29, 0.075, 1.109, 0x85908d, 0.009)
    for i in range(7):
        for j in (-1, 0, 1):
            PAVE.box(j*1.45, 0.017, -5.075-0.733*i, 1.44, 0.066, 0.723, 0xcdd2d1, 0.011)
    for s in (-1, 1):
        for i in range(45):
            x, z = s*RNG.uniform(9.3, 19), RNG.uniform(0.69, 3.1)
            boulder(x, z, 0.821, RNG.uniform(0.18, 0.69), 0.74, moss=True)
        for i in range(68):
            fern(s*RNG.uniform(10.94, 16.74), RNG.uniform(1.152, 5.14), RNG.uniform(0.18, 0.71))


def trail(points):
    """相邻踏石共用曲线法线作分缝，转弯时不让矩形石板互穿、跳断。"""
    knots = [Vector(p) for p in points]
    knots = [knots[0]+Vector((0, 1.3))] + knots + [2*knots[-1]-knots[-2]]
    cross = []
    for i in range(len(knots)-3):
        a, b, c, d = knots[i:i+4]
        n = round((b-c).length/0.5)
        for j in range(n+int(i == len(knots)-4)):
            t = j/n
            u, v, w = c-a, 2*a-5*b+4*c-d, -a+3*b-3*c+d
            center = b+0.5*t*(u+t*(v+t*w))
            dx, dz = (u+2*t*v+3*t*t*w).normalized()
            side = Vector((-dz, dx))*RNG.uniform(0.61, 0.725)
            if not cross:
                side = Vector((1.078, 0))
            cross.append((center-side, center+side))
    for (a, b), (d, c) in zip(cross, cross[1:]):
        corners = [a, b, c, d]
        center = (a+b+c+d)/4
        rim = []
        for i, p in enumerate(corners):
            for q in (corners[i-1], corners[(i+1) % 4]):
                rim.append(p.lerp(q, RNG.uniform(0.042, 0.122)).lerp(center, 0.024))
        h = RNG.uniform(0.054, 0.074)
        color = RNG.choice([0xd3d3be, 0xe7e9db, 0xbec8c7, 0xcccbbe])
        top = [p.lerp(center, 0.02) for p in rim]
        PAVE.face([(x, h, z) for x, z in top], color)
        PAVE.grid([[(x, y, z) for x, z in ring+[ring[0]]] for ring, y in
                   [(rim, 0), (rim, h-0.018), (top, h)]], color, smooth=False)


def screen():
    # 参照曲径通幽的锚点，正面遮挡园景；石间留西侧小径，东侧可回程。
    z = -SCREEN
    for x, dz, w, h, d, shift in [
        (-3.74, 0.55, 2.77, 3.92, 3.09, -0.62), (-2.19, -0.282, 2.5, 5.52, 2.43, 0.38),
        (-0.48, 0.05, 3.63, 6.51, 3.22, 0.68), (1.59, -0.46, 2.66, 5.17, 3.6, -0.34),
        (3.31, 0.2, 3.82, 4.783, 2.4, 0.718), (5.14, 0.706, 1.82, 3.2, 2.13, 0.544),
        (-8.63, 0.88, 3.03, 3.74, 3.65, 1.12), (-9.39, -2.051, 2.67, 2.86, 3.16, 0.689),
        (-4.432, -5.066, 3.406, 3.21, 2.08, -0.74),
    ]:
        boulder(x, z+dz, w, h, d, shift=shift, high=True)
    grotto()
    for i in range(19):
        x = -4.014+i*0.492
        if abs(x+3.53) < 0.94:
            continue
        boulder(x, z+RNG.uniform(1.187, 1.974), RNG.uniform(0.926, 2.271),
                RNG.uniform(0.785, 1.973), RNG.uniform(0.885, 1.484), moss=i % 3 == 0, shift=0.32)
    mirror_stone()
    for _ in range(86):
        x, dz = RNG.uniform(-4.72, 5.7), RNG.uniform(2.12, 3.12)
        fern(x, z+dz, RNG.uniform(0.24, 0.72))
    for i in range(56):
        x = RNG.uniform(-5.21, 4.777)
        if abs(x+3.53) < 0.81:
            continue
        top = 5.13-0.35*abs(x)+RNG.uniform(-1.3, 0.14)
        anchor = Vector((x, top, z+0.335))
        for k in range(RNG.randint(8, 19)):
            p = Vector((x+0.19*sin(k*0.672+i), max(0.16, top-0.164*k), z+1.774+0.155*sin(k*0.751)))
            WOOD.rod(anchor, p, 0.014, WALNUT, 5)
            sprig(*p, RNG.uniform(0.137, 0.263), RNG.choice([0x446237, 0x829c4a, 0x59793c]))
            anchor = p
    for points in TRAILS:
        trail(points)


def landscape():
    paving()
    screen()
    fir = [0x25493b, 0x355d42, 0x557745, 0x6e8b52]
    laurel = [0x496837, 0x778947, 0x819d58, 0xa5a652]
    for i, (x, z, height, lean) in enumerate(TREES):
        tree(x, z, height, lean, fir if i % 2 == 0 else laurel)
    for s in (-1, 1):
        # 在洞口两旁压低树冠，留出西径和东面回程，不让山缝直透远处的简模。
        for x, z, h in [(11.79, -16.46, 6.32), (13.62, -14.54, 4.88), (20.67, 4.74, 6.61)]:
            tree(x*s, z, h, -s*0.78, fir, secondary=True)
        for k in range(23):
            x, z = s*RNG.uniform(10.33, 16.3), RNG.uniform(-19.3, -12.12)
            boulder(x, z, RNG.uniform(0.84, 2.32), RNG.uniform(0.36, 1.63), 1.42, moss=True)
        for k in range(48):
            fern(s*RNG.uniform(9.18, 14.92), RNG.uniform(-16.952, -10.3), RNG.uniform(0.28, 0.86))
        for k in range(16):
            fern(s*RNG.uniform(7.69, 10.01), RNG.uniform(-11.24, -9.21), RNG.uniform(0.27, 0.59))
        for k in range(62):
            a = RNG.random()*tau
            x, z = s*RNG.uniform(6.7, 10.4), RNG.uniform(3.28, 11.6)
            length = RNG.uniform(0.057, 0.165)
            GREEN.face([(x+length*(u*cos(a)-v*sin(a)), 0.055+0.015*sin(u*pi),
                         z+length*(u*sin(a)+v*cos(a))) for u, v in
                        [(0, 0), (0.4, 0.188), (1, 0), (0.566, -0.202)]],
                       RNG.choice([0xb49c58, 0x89763b, 0x707b35, 0x8d793b]))


def inscription(obj, cache, font):
    places = json.loads((DATA / "红楼梦.garden_map.json").read_text(encoding="utf-8"))
    text = next(item for item in places["nodes"] if item["id"] == "曲径通幽")["couplet"]["upper"]
    # 只展示第十七回宝玉在石上拟的旧句，园门不预挂第十八回才赐的园名。
    image = Image.open(cache / "Paving.png").crop((0, 0, 512, 1024)).convert("RGB").point(lambda v: v*0.86+51)
    pen = ImageDraw.Draw(image)
    face = ImageFont.truetype(str(font), 158)
    for i, char in enumerate(text):
        for offset, color in ((3, "#fffdeb"), (-2, "#1f231e"), (0, "#454039")):
            pen.text((256, 146+i*182+offset), char, font=face, fill=color, anchor="mm")
    path = cache / "mirror.png"
    image.save(path)
    material = obj.data.materials[0]
    tree = material.node_tree
    tex = tree.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(path))
    tex.location = (-700, 300)
    tree.links.new(tex.outputs["Color"], tree.nodes.get("Principled BSDF").inputs["Base Color"])


def elevation(z):
    return BASE*max(0, min(1, (STEP_END-abs(z))/(STEP_END-LANDING)))


def daylight(cache):
    """台阶外侧采集本区的反射环境，不把远处潇湘馆的竹影映在门环上。"""
    scene = bpy.context.scene
    scene.render.resolution_x, scene.render.resolution_y = 512, 256
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "HDR"
    scene.cycles.samples = 8
    scene.cycles.max_bounces = 4
    scene.cycles.use_denoising = True
    scene.world = bpy.data.worlds.new("Garden daylight")
    scene.world.use_nodes = True
    nodes, link = scene.world.node_tree.nodes, scene.world.node_tree.links.new
    sky = nodes.get("Background")
    vector = nodes.new("ShaderNodeTexCoord")
    split = nodes.new("ShaderNodeSeparateXYZ")
    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (1, 0.955, 0.801, 1)
    ramp.color_ramp.elements[1].position = 0.6
    ramp.color_ramp.elements[1].color = (0.456, 0.715, 1, 1)
    link(vector.outputs["Generated"], split.inputs[0])
    link(split.outputs["Z"], ramp.inputs["Fac"])
    link(ramp.outputs["Color"], sky.inputs["Color"])
    sky.inputs["Strength"].default_value = 0.94
    bpy.ops.object.light_add(type="SUN", location=(-13, -22, 15))
    light = bpy.context.object
    light.rotation_euler = (-light.location).to_track_quat("-Z", "Y").to_euler()
    light.data.energy, light.data.angle, light.data.color = 3.91, 0.062, (1, 0.887, 0.706)
    bpy.ops.object.camera_add(location=blender((0, 2.31, 5.16)), rotation=(pi/2, 0, 0))
    probe = scene.camera = bpy.context.object
    probe.data.type = "PANO"
    probe.data.panorama_type = "EQUIRECTANGULAR"
    scene.render.filepath = str(cache / "main-gate.hdr")
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(probe, do_unlink=True)


def proofs(folder, pivots):
    folder.mkdir(parents=True, exist_ok=True)
    scene = bpy.context.scene
    scene.render.resolution_x, scene.render.resolution_y = 1440, 810
    scene.render.image_settings.file_format = "PNG"
    scene.cycles.samples = 18
    for name, view in VIEWS.items():
        for obj, sign in zip(pivots, (1, -1)):
            obj.rotation_euler.z = sign*pi/2 if name in ("gate-open", "gate-path") else 0
        bpy.ops.object.camera_add(location=blender((view["x"], 1.64+elevation(view["z"]), view["z"])))
        cam = scene.camera = bpy.context.object
        cam.name = name
        cam.data.sensor_fit = "VERTICAL"
        cam.data.lens = cam.data.sensor_height/(2*tan(58*pi/360))
        a, p = view["yaw"], view["pitch"]
        cam.rotation_euler = Vector((-sin(a)*cos(p), cos(a)*cos(p), sin(p))).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = str(folder / f"{name}.png")
        bpy.ops.render.render(write_still=True)
    for obj in pivots:
        obj.rotation_euler.z = 0
    scene.camera = scene.objects["main-gate"]
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(folder / "main-gate.blend"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, required=True)
    parser.add_argument("--packer", type=Path, required=True, help="带 BasisU 的原生 gltfpack")
    parser.add_argument("--font", type=Path, default=Path(r"C:\Windows\Fonts\simkai.ttf"))
    parser.add_argument("--proofs", type=Path, help="输出五个机位的样片和打包的 Blender 工程")
    args = parser.parse_args()
    if not bpy.app.background:
        raise RuntimeError("只允许在独立后台进程生成模型")
    cache = args.cache.resolve()
    prepare_surfaces(cache)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.threads_mode = "FIXED"
    bpy.context.scene.render.threads = 6
    portico()
    wings()
    landscape()
    batches = STATIC + [batch for pair in LEAVES.values() for batch in pair]
    objects = [batch.mesh(cache) for batch in batches]
    inscription(objects[STATIC.index(SCRIPT)], cache, args.font)
    bake_and_tint(objects, batches)
    pivots = []
    for s, (name, pair) in zip((-1, 1), LEAVES.items()):
        pivot = bpy.data.objects.new(name, None)
        bpy.context.collection.objects.link(pivot)
        pivot.location.x = s*HINGE
        pivots.append(pivot)
        for batch in pair:
            obj = objects[batches.index(batch)]
            obj.parent = pivot
            obj.location.x = -s*HINGE
    bpy.context.view_layer.update()
    packed = export_glb(cache, args.packer, "main-gate.glb")
    for obj in objects:
        show_vertex_colors(obj)
    daylight(cache)
    manifest = dict(posts=POSTS, hinge=HINGE, base=BASE, landing=LANDING, stepEnd=STEP_END, stair=STAIR,
                    wing=WING, apron=APRON, screen=SCREEN, views=VIEWS, walls=BLOCKS, trails=TRAILS,
                    trees=[dict(x=x, z=z, height=h) for x, z, h, _ in TREES])
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / packed.name).write_bytes(packed.read_bytes())
    (OUT / "main-gate.hdr").write_bytes((cache / "main-gate.hdr").read_bytes())
    (DATA / "honglou.gate3d.json").write_text(json.dumps(manifest, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"Exported {packed.name}: {packed.stat().st_size:,} bytes", flush=True)
    if args.proofs:
        proofs(args.proofs.resolve(), pivots)


if __name__ == "__main__":
    main()
