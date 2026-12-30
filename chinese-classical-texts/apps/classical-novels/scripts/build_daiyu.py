"""为潇湘馆制作独立的林黛玉静态人物 GLB。坐标与庭院一致，双足落在本地 Y=0。"""
import argparse
from bisect import bisect_right
from math import cos, exp, pi, sin, sqrt, tau
from pathlib import Path
from random import Random

import bpy
from mathutils import Euler, Vector

from _daiyu_textures import dress_material, textures
from _xiaoxiang_mesh import Batch, bake_and_tint, blender, export_glb, show_vertex_colors


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "public" / "honglou" / "scene3d" / "lin-daiyu.glb"
RNG = Random(327)
BATCHES = [Batch(name) for name in (
    "Complexion", "Eyes", "Rouge", "Lashes", "Hands", "Hair", "Metal", "Jade",
    "Wisteria", "Celadon", "Silk", "FlowerHoe",
)]
FACE, EYE, LIP, INK, SKIN, HAIR, GOLD, GEM, ROBE, SKIRT, SILK, HOE = BATCHES
CREAM, LILAC, TEAL, BRASS, PEARL = 0xfff4dc, 0x9c7eac, 0x457573, 0xe3b669, 0xfff4dc
FLESH = 0xf6ceba
ORIGIN = Vector((-0.013, 1.506, 0.028))
TILT = Euler((0.102, -0.113, 0.078), "XYZ").to_matrix()


def head(x, y, z):
    return ORIGIN + TILT @ Vector((x, y, z))


def samples(n):
    return (i/n for i in range(n+1))


def spline(a, b, c, d, t):
    return b + 0.5*t*((c-a) + t*((2*a-5*b+4*c-d) + t*(3*(b-c)+d-a)))


def ring_data(rows, y):
    """按实际高度插值轮廓，脸、衣领和绣边取样自各自的同一曲面。"""
    i = min(len(rows)-2, max(0, bisect_right(rows, (y, float('inf')))-1))
    t = (y-rows[i][0]) / (rows[i+1][0]-rows[i][0])
    return tuple(spline(rows[max(0, i-1)][j], rows[i][j], rows[i+1][j],
                        rows[min(len(rows)-1, i+2)][j], t) for j in range(1, len(rows[0])))


def oval(batch, center, radii, color, n=12, m=8, rotation=None):
    center = Vector(center)
    rx, ry, rz = radii
    def point(u, v):
        a, b = u*tau, (v-0.5)*(pi-0.001)
        p = Vector((sin(a)*rx*cos(b), ry*sin(b), cos(a)*rz*cos(b)))
        return center + (rotation @ p if rotation is not None else p)
    batch.grid([[point(u, v) for u in samples(n)] for v in samples(m)], color)


def strand(batch, points, radii, color=0xffffff, *, steps=4, sides=7, flat=1):
    """沿曲线平行移动截面，避免发绺、镶边在弯折处翻转。"""
    pts = [Vector(p) for p in points]
    if isinstance(radii, (float, int)):
        radii = [radii]*len(pts)
    curve, sizes = [], []
    for i in range(len(pts)-1):
        for j in range(steps):
            t = j/steps
            curve.append(spline(pts[max(i-1, 0)], pts[i], pts[i+1], pts[min(i+2, len(pts)-1)], t))
            sizes.append((1-t)*radii[i] + t*radii[i+1])
    curve.append(pts[-1])
    sizes.append(radii[-1])
    rings = []
    right = Vector((1, 0, 0))
    for i, (p, r) in enumerate(zip(curve, sizes, strict=True)):
        axis = (curve[min(i+1, len(curve)-1)] - curve[max(i-1, 0)]).normalized()
        if abs(axis.dot(right)) > 0.999:
            right = axis.orthogonal()
        right = (right - axis*right.dot(axis)).normalized()
        up = axis.cross(right)
        rings.append([p + r*(right*cos(t*tau)+up*flat*sin(t*tau)) for t in samples(sides)])
    batch.grid(rings, color)
    batch.face(rings[0][-2::-1], color)
    batch.face(rings[-1][:-1], color)


# 眼眶中线为局部高度 0；每一圈分别给出半脸宽度、前额/下颌深度与脑后轮廓。
HEAD = [
    (-0.107, 0.002, 0.049, 0.044), (-0.104, 0.019, 0.063, 0.025),
    (-0.094, 0.033, 0.071, 0.001), (-0.077, 0.05, 0.074, -0.038),
    (-0.056, 0.064, 0.078, -0.073), (-0.03, 0.076, 0.079, -0.092),
    (-0.011, 0.08, 0.078, -0.101), (0.009, 0.08, 0.079, -0.105),
    (0.03, 0.082, 0.084, -0.107), (0.055, 0.081, 0.082, -0.102),
    (0.078, 0.076, 0.073, -0.095), (0.098, 0.066, 0.056, -0.081),
    (0.116, 0.043, 0.029, -0.058), (0.126, 0.002, -0.011, -0.014),
]


def contour(x, y, c, front, back):
    z = (front+back + (front-back)*c) / 2
    if c <= 0:
        return z
    def bell(cx, cy, w, h):
        return exp(-((abs(x)-cx)/w)**2 - ((y-cy)/h)**2)
    z += 0.019*(1-c*c)*c
    z += 0.0034*bell(0.043, -0.024, 0.027, 0.02) - 0.0048*bell(0.033, 0.002, 0.023, 0.013)
    z += 0.002*bell(0.03, 0.02, 0.025, 0.01)
    z += 0.011*bell(0, -0.016, 0.009, 0.029) + 0.012*bell(0, -0.034, 0.011, 0.01)
    z += 0.006*bell(0.0102, -0.039, 0.005, 0.0055) - 0.002*bell(0.013, -0.044, 0.005, 0.003)
    z += 0.0045*bell(0, -0.062, 0.023, 0.013) + 0.0028*bell(0, -0.089, 0.021, 0.011)
    return z


def on_face(x, y, offset=0):
    w, front, back = ring_data(HEAD, y)
    return head(x, y, contour(x, y, sqrt(max(0, 1-(x/w)**2)), front, back) + offset)


def eyes(s):
    def rim(u, upper):
        span = max(0, 1-u*u)**0.74
        return 0.0018*u + (0.0052 if upper else -0.0046)*span

    # 巩膜、虹膜和高光随弧形睑裂铺展，UV 使用眼眶的物理宽高，保持虹膜为圆形。
    rows, uv = [], []
    for v in samples(14):
        row = []
        for t in samples(48):
            u = s*(2*t-1)
            x = s*(0.0314 + u*0.0185)
            y = (1-v)*rim(u, False) + v*rim(u, True)
            row.append(on_face(x, y, 0.0007 + 0.003*(1-u*u)*(0.8+0.2*sin(v*pi))))
            uv.append((0.5+(x-s*0.0312)/0.042, 0.5+y/0.024))
        rows.append(row)
    EYE.grid(rows)
    EYE.uv[-len(uv):] = uv
    for top in (True, False):
        pts, widths = [], []
        for t in samples(24):
            u = t*2-1
            x = s*(0.0314 + u*0.0185)
            pts.append(on_face(x, rim(u, top), 0.00074+0.0025*(1-u*u)))
            widths.append(0.00026 + (0.001 if top else 0.00034)*sin(pi*t)**0.52)
        if top:
            pts.extend([on_face(s*0.052, 0.0031, 0.0009), on_face(s*0.055, 0.0046, 0.0003)])
            widths.extend([0.00057, 0.00008])
        strand(INK, pts, widths, 0x362028 if top else 0x985c55, steps=1)
    crease = [on_face(s*(0.034+u*0.017), rim(u, True)+0.0035, 0.00026) for u in [i/10 for i in range(-9, 11)]]
    strand(INK, crease, 0.00034, 0xac6d60, steps=1)
    for i in range(9):
        u = 0.16+i*0.099
        x, y = s*(0.0314+u*0.0185), rim(u, True)
        root = on_face(x, y, 0.00068+0.0025*(1-u*u))
        strand(INK, [root, root+Vector((s*0.001, 0.0007, 0.0015)),
                     root+Vector((s*0.0027, 0.0021, 0.002))], [0.00039, 0.00023, 0.00004], 0x322027, sides=4, steps=2)
    brow = [(0.011, 0.0225), (0.018, 0.023), (0.032, 0.0247), (0.045, 0.0243), (0.054, 0.021), (0.062, 0.016)]
    strand(INK, [on_face(s*x, y, 0.00052) for x, y in brow],
           [0.0002, 0.00137, 0.00188, 0.00155, 0.00093, 0.00008], 0x4b3130, sides=9)


def face():
    rows = []
    for t in samples(114):
        y = -0.107 + 0.233*t
        w, front, back = ring_data(HEAD, y)
        row = []
        for u in samples(166):
            a = (u-0.5)*tau
            x = w*sin(a)
            row.append(head(x, y, contour(x, y, cos(a), front, back)))
        rows.append(row)
    FACE.grid(rows)
    for s in (-1, 1):
        eyes(s)
        oval(SKIN, head(s*0.077, -0.018, -0.006), (0.011, 0.026, 0.014), FLESH, 18, 12, TILT)
        oval(SKIN, head(s*0.085, -0.016, -0.005), (0.004, 0.016, 0.01), 0xd29182, 12, 9, TILT)
        strand(INK, [on_face(s*x, y, 0.00043) for x, y in
                     [(0.0038, -0.0426), (0.0068, -0.0423), (0.009, -0.0416), (0.0115, -0.0423)]],
               [0.0001, 0.00078, 0.00064, 0.0001], 0x914e47)
    seam = []
    for upper in (True, False):
        rows = []
        for v in samples(8):
            row = []
            for t in samples(40):
                u = 2*t-1
                x = 0.019*u
                line = -0.0622 - 0.00032*cos(2*pi*u) + 0.0014*u*u
                cupid = 0.0045 + 0.00135*exp(-((abs(u)-0.31)/0.18)**2)
                y = line + v*(1-u*u)*(cupid if upper else -0.0068)
                row.append(on_face(x, y, 0.0002+(1-u*u)*(0.003*(1-v)+0.0018*sin(pi*v))))
                if upper and v == 0:
                    seam.append(on_face(x, line, 0.00044+(1-u*u)*0.003))
            rows.append(row)
        LIP.grid(rows if upper else rows[::-1], 0xb64450 if upper else 0xe57776)
    strand(INK, seam, 0.00031, 0x7e3542, steps=1, sides=5)


def blossom(anchor, size, side, shade):
    """攒珠花钿：花瓣各有起伏，金丝沿花瓣边缘收口。"""
    center = Vector(anchor)
    for i in range(5):
        a = i*tau/5 + 0.31
        u, v = Vector((cos(a), sin(a), 0)), Vector((-sin(a), cos(a), 0))
        rows = []
        for t in samples(7):
            row = []
            for j in samples(5):
                f = 2*j-1
                p = center + size*(u*t + v*f*0.4*sin(pi*t)**0.5)
                p.z += side*size*(t*t*0.25+f*f*0.12)
                row.append(p)
            rows.append(row)
        GEM.grid(rows, shade)
        for j in [0, -1]:
            strand(GOLD, [r[j] for r in rows], size*0.021, BRASS, steps=1, sides=4)
    oval(GOLD, center+Vector((0, 0, side*size*0.09)), (size*0.23,)*3, BRASS)
    oval(GEM, center+Vector((0, 0, side*size*0.24)), (size*0.147,)*3, PEARL)


def pendant(x, y, z, length, radius):
    GOLD.rod((x, y, z), (x, y-length, z), 0.00057, BRASS, 6)
    for t in [0.03, 0.24, 0.46, 0.68]:
        oval(GEM, (x, y-length*t, z), (radius*0.53,)*3, PEARL, 9, 6)
    GEM.spindle((x, y-length-radius, z), (x, y-length+radius*2.25, z),
                [(0, 0.00032), (0.1, radius*0.68), (0.32, radius), (0.6, radius*0.8), (1, 0.00035)], 0x68b2ae, 14)


def hair():
    def scalp(a, t):
        low = -0.17+0.54*cos(a)+0.12*max(cos(a), 0)**2
        b = low + (1.57-low)*t
        return head(0.091*sin(a)*cos(b), 0.01+0.13*sin(b), -0.011+0.116*cos(a)*cos(b))
    HAIR.grid([[scalp((u-0.5)*tau, v) for u in samples(96)] for v in samples(38)], repeat=(3, 1))
    # 后发自然垂于披帛之外，向下逐渐分束收尖。
    for i in range(17):
        f = (i-8)/8
        pts = [head(f*0.062, 0.062, -0.084), head(f*0.074, -0.046, -0.106),
               Vector((f*0.081-0.017, 1.322, -0.112-0.021*cos(i))),
               Vector((f*0.101-0.014, 1.116, -0.128-0.013*cos(i))),
               Vector((f*0.092+0.041, 0.905, -0.173-0.02*sin(i))),
               Vector((f*0.106+0.021, 0.716+0.073*sin(i), -0.199)),
               Vector((f*0.081-0.014, 0.622+0.075*sin(i), -0.225))]
        strand(HAIR, pts, [0.026, 0.025, 0.026, 0.022, 0.019, 0.011, 0.00024],
               RNG.choice([0xfdf1ee, 0xd3cad8, 0xe7deef]), flat=0.69, sides=9)
        strand(HAIR, [p+Vector((0.006*cos(k+i), 0, -0.014)) for k, p in enumerate(pts)],
               [0.003, 0.0035, 0.003, 0.0021, 0.0014, 0.0009, 0.00015], 0xead0c8, sides=5)
    oval(HAIR, head(0, 0.125, -0.059), (0.05, 0.055, 0.051), 0xffffff, 32, 20, TILT)
    for s in (-1, 1):
        # 两股绾发从鬓角上挑，到顶心后回盘。
        for i in range(6):
            a = i*0.004
            pts = [head(s*0.001, 0.082+a, 0.054-a), head(s*0.018, 0.069+a, 0.085-a*0.83),
                   head(s*0.046, 0.062+a, 0.074-a*0.89), head(s*0.071, 0.044+a, 0.049-a*0.79),
                   head(s*0.086, 0.015+a, 0.014-a), head(s*0.079, 0.045+a, -0.066),
                   head(s*0.043, 0.117, -0.067+a)]
            strand(HAIR, pts, [0.002, 0.006, 0.009, 0.011, 0.013, 0.014, 0.009], flat=0.68, sides=10)
        oval(HAIR, head(s*0.029, 0.114, -0.041), (0.055, 0.052, 0.062), 0xffffff, 32, 20, TILT)
        for j in range(7):
            a = j*tau/7
            pts = [head(s*(0.036+0.04*cos(u*tau)+0.01*sin(u*tau)), 0.119+0.043*sin(u*tau)+s*0.004,
                        -0.043+0.042*sin(a+u*tau)+0.012*cos(a)) for u in samples(20)]
            strand(HAIR, pts, 0.012, 0xf8eff3 if j % 2 else 0xdbcede, steps=2, sides=8)
        for i in range(13):
            x = s*(0.001+i*0.0039)
            bottom = 0.041+0.006*cos(i*0.77+0.4*s)
            strand(HAIR, [head(x*0.59, 0.078, 0.078), on_face(x, 0.064, 0.009),
                          on_face(x+s*0.003, 0.052, 0.005), on_face(x+s*0.008, bottom, 0.001)],
                   [0.0026, 0.0029, 0.0018, 0.0001], flat=0.45)
        for j in range(3):
            pts = [head(s*0.073, 0.055, 0.041), head(s*(0.073+j*0.003), -0.01, 0.047-j*0.006),
                   head(s*0.072, -0.097, 0.038-j*0.005), Vector((s*(0.078+j*0.006), 1.318, 0.079)),
                   Vector((s*0.102, 1.195+0.033*j, 0.115)), Vector((s*0.127, 1.111+0.052*j, 0.108))]
            strand(HAIR, pts, [0.005, 0.006, 0.004, 0.004, 0.0028, 0.00012], steps=6, sides=8)
        ear = head(s*0.082, -0.034, 0.002)
        oval(GEM, ear, (0.0041,)*3, PEARL)
        pendant(*ear, 0.056, 0.0045)
        cluster = head(s*0.067, 0.099 if s > 0 else 0.076, 0.085)
        GOLD.rod(head(s*0.031, 0.088, 0.012), cluster, 0.0021, BRASS)
        GOLD.rod(cluster, head(s*0.087, 0.062, 0.019), 0.0013, BRASS)
        blossom(cluster, 0.024, 1, 0xe6bedd if s == 1 else 0x6cb6b3)
        for i in range(4):
            a = 1.18*i
            q = cluster+Vector((s*0.032*cos(a), 0.026*sin(a), -0.009))
            GOLD.rod(cluster, q, 0.001, BRASS, 6)
            blossom(q, 0.008, 1, PEARL if i % 2 else 0xe5ae9d)
        pin = head(s*0.123, 0.074, -0.014)
        GOLD.rod(head(0, 0.102, -0.018), pin, 0.0017, BRASS, 9)
        oval(GEM, pin, (0.008, 0.005, 0.005), 0x64aead)
        for j in range(3):
            pendant(pin.x-s*j*0.007, pin.y, pin.z+j*0.004, 0.083-j*0.012, 0.0038)
    GOLD.rod(head(0, 0.06, -0.075), head(0, 0.05, -0.133), 0.0031, BRASS)
    blossom(head(0, 0.05, -0.133), 0.028, -1, 0xe1aaca)
    for i in range(11):
        t = i/10
        pearl = head((t-0.5)*0.149, 0.063+0.02*sin(t*pi), -0.116-0.011*sin(pi*t))
        GOLD.rod(head(0, 0.05, -0.133), pearl, 0.00085, BRASS, 5)
        oval(GEM, pearl, (0.0048,)*3, PEARL)


# 每层衣片自下而上放样，裙摆往身后略拖，肩部与腰线错开。
GOWN = [
    (0.0, 0.321, 0.304, 0.02, -0.046), (0.094, 0.298, 0.27, 0.018, -0.031),
    (0.26, 0.243, 0.213, 0.01, -0.022), (0.57, 0.192, 0.159, -0.005, -0.018),
    (0.81, 0.163, 0.123, -0.009, -0.007), (0.96, 0.133, 0.098, -0.009, 0),
    (1.05, 0.122, 0.092, -0.007, 0), (1.135, 0.143, 0.104, -0.006, 0.002),
    (1.21, 0.164, 0.112, -0.005, 0), (1.276, 0.18, 0.086, -0.006, 0),
    (1.309, 0.166, 0.075, -0.008, 0), (1.336, 0.089, 0.063, -0.009, 0.001),
    (1.36, 0.049, 0.053, -0.01, 0.001),
]


def cloth(y, a, layer=0):
    width, depth, cx, cz = ring_data(GOWN, y)
    drape = max(0, 1-y)**1.3
    fold = ((0.009 + 0.011*drape)*sin(23*a+1.6*y+0.8*sin(a*4)) + 0.011*sin(11*a-1.2*y))
    fold *= min(1, drape*1.9) if y < 1 else 0.08
    reach = layer + fold
    return Vector((cx+(width+reach)*sin(a), y, cz+(depth+reach)*cos(a)))


def gown():
    for s in (-1, 1):
        oval(SILK, (s*0.094, 0.043, 0.077+s*0.031), (0.064, 0.043, 0.131), 0x6b5377, 26, 9)
    SKIRT.grid([[cloth(0.024+0.008*sin(7*a)*(1-v)**8+v*1.011, a)
                 for a in [(u-0.5)*tau for u in samples(160)]] for v in samples(53)])
    SILK.grid([[cloth(1.0+v*(0.36-0.035*max(0, cos(u*tau))**3), u*tau) for u in samples(84)]
               for v in samples(38)], 0xe5ede2)
    neck = []
    for t in samples(24):
        ring = []
        for u in samples(48):
            a = u*tau
            collar = cloth(1.36-0.035*max(0, cos(a))**3, a)
            r = 0.042 + 0.012*t**3
            p = Vector((-0.01+r*sin(a), 1.449, 0.008+r*cos(a)))
            reach = 1-(1-t)**6
            ring.append((collar.x+(p.x-collar.x)*reach, collar.y+(p.y-collar.y)*t, collar.z+(p.z-collar.z)*reach))
        neck.append(ring)
    SKIN.grid(neck, FLESH)
    strand(SILK, neck[0], 0.0029, CREAM, steps=1)

    # 两襟的边线和衣身共享参数，侧面和背面仍然是连续的弧形衣片。
    rows = []
    for t in samples(86):
        y = 0.056+1.298*t
        gap = 0.29+0.38*(1-t)**0.65+0.73*max(0, (y-1.054)/0.3)**1.8
        ring = []
        for u in samples(130):
            a = gap+u*(tau-2*gap)
            height = y + (1-t)**5*(0.11+0.133*cos(a)+0.014*sin(7*a))
            height = max(0.024, height)
            offset = 0.018+max(0, 1.04-height)*(0.025+0.016*cos(9*a+3*height))
            p = cloth(height, a, offset)
            p.x += 0.022*(1-t)**4*sin(a*2)
            p.z -= 0.032*(1-t)**4
            ring.append(p)
        rows.append(ring)
    ROBE.grid(rows)
    for k in (0, -1):
        path = [row[k] for row in rows]
        strand(SILK, path, 0.0086, CREAM, steps=1)
        strand(GOLD, [p+Vector((0, 0, 0.007)) for p in path], 0.0017, BRASS, steps=1, sides=5)
    for s in (-1, 1):
        # 白中衣交领，交叠处上下错层。
        strips = []
        for t in samples(34):
            y = 1.098+0.261*t
            strips.append([cloth(y, s*(1.68*t-0.645+0.42*(u-0.5)), 0.009+s*0.0031) for u in samples(5)])
        SILK.grid(strips, 0xfff9e8)
        strand(SILK, [r[0] for r in strips], 0.0023, 0xa1b6b5, steps=1)

    belt = [[cloth(0.978+0.088*t, u*tau, 0.027) for u in samples(84)] for t in samples(9)]
    SILK.grid(belt, TEAL)
    for i in [0, 1, -2, -1]:
        strand(GOLD, belt[i], 0.00165, BRASS, steps=1, sides=5)
    for i in range(31):
        a = i*tau/31
        p = cloth(1.021, a, 0.028)
        oval(GEM, p, (0.0032,)*3, PEARL, 8, 5)
    knot = Vector((-0.009, 1.022, 0.141))
    for s in [-1, 1]:
        arc = [knot+Vector((s*0.059*(1-cos(t*tau)), 0.029*sin(t*tau)-0.014*t, 0.008*sin(2*t*tau))) for t in samples(32)]
        strand(SILK, arc, 0.009, 0x698b89, steps=1, sides=9, flat=0.5)
        sash = []
        for t in samples(56):
            y = 0.29+0.051*s+(0.707-0.051*s)*t
            a = s*(0.19+0.13*sin(5*t)+0.22*(1-t))
            sash.append([cloth(y, a+(u-0.5)*0.196, 0.047+0.011*sin(9*t+4*u)) for u in samples(8)])
        SILK.grid(sash, 0x678d87 if s < 0 else 0x93b4aa)
        for i in (0, -1):
            strand(SILK, [row[i] for row in sash], 0.0019, CREAM, steps=1, sides=5)
    blossom(knot, 0.038, 1, 0xc3e0d4)
    for i in range(3):
        strand(SILK, [knot+Vector((0.012*i, 0, 0)), (0.003+0.021*i, 0.923, 0.163),
                      (0.007, 0.81, 0.184)], 0.0028, TEAL)
    for scale, batch, color in [(0.032, GOLD, BRASS), (0.026, GEM, 0x83b9aa)]:
        strand(batch, [(0.007+scale*cos(t*tau), 0.789+scale*sin(t*tau), 0.193) for t in samples(32)],
               0.003 if batch == GOLD else 0.006, color, steps=1)
    for i in range(9):
        dx = RNG.uniform(-0.017, 0.017)
        strand(SILK, [(0.008, 0.76, 0.197), (0.008+dx/2, 0.686, 0.221),
                      (0.026+dx, 0.601+0.019*sin(i), 0.228)], 0.002, TEAL, sides=5)


def sleeve(s, wrist):
    # 各圈指定肩顶、袖底和折回方向；袖口朝向腕部，垂坠部分有独立衬里。
    frames = [
        (0.096, 1.297, 0.002, 1.087, 0.066, 0),
        (0.163, 1.306, -0.006, 0.947, 0.083, 0.12),
        (0.216, 1.239, 0.013, 0.711, 0.091, 0.55),
        (0.239, 1.144, 0.071, 0.541, 0.095, 1.28),
        (0.211, wrist.y+0.054, wrist.z-0.022, 0.498, 0.077, 1.87),
        (0.178, wrist.y+0.051, wrist.z+0.001, 0.522, 0.067, 2.5),
        (abs(wrist.x)+0.026, wrist.y+0.041, wrist.z+0.014, 0.602, 0.064, 2.73),
    ]
    outer = []
    for i in range(31):
        a = min(i//5, 5)
        x, y, z, low, r, rot = (spline(frames[max(a-1, 0)][j], frames[a][j],
                                        frames[a+1][j], frames[min(a+2, 6)][j], i/5-a) for j in range(6))
        row = []
        for t in samples(48):
            b = t*tau
            sag = (1-cos(b))*0.5
            width = sin(b)*(r + 0.007*sin(8*b+i*0.24))*(1-0.35*sag)
            row.append(Vector((s*(x+width*sin(rot)+sag*0.082),
                               y+(low-y)*sag+0.008*sin(5*b),
                               z-width*cos(rot)-0.049*sag+0.012*sin(6*b+0.21*i))))
        outer.append(row)
    ROBE.grid(outer, repeat=(1, 1))
    inner = [[p + Vector((-s*0.014*t, -0.016*t, 0.031*t)) for p in outer[-1]] for t in samples(3)]
    SILK.grid(inner, CREAM)
    for j in [-1, -2]:
        strand(SILK, outer[j], 0.0031, CREAM if j == -1 else LILAC, steps=1, sides=6)
    strand(GOLD, inner[-1], 0.0015, BRASS, steps=1, sides=5)
    SILK.spindle(wrist+Vector((0.047*s, -0.028, -0.039)), wrist,
                 [(0, 0.054), (0.62, 0.043), (0.9, 0.039), (1, 0.039)], CREAM, 18)
    # 披帛在袖后扬起，再向裙侧落下。
    veil = []
    for t in samples(48):
        x = s*(0.205+0.147*sin(pi*(t+0.06))+0.046*cos(11*t)+0.097*t**6)
        y = 0.156+0.94*t
        z = -0.357*(1-t)**2+0.112*sin(5*t)
        veil.append([(x+s*0.024*sin(u*pi), y+(u-0.5)*0.061, z+(u-0.5)*0.123) for u in samples(8)])
    SILK.grid(veil, 0xd8c9e1)
    strand(SILK, [r[-1] for r in veil], 0.002, CREAM, steps=1, sides=5)
    blossom(veil[-1][2], 0.026, -1, 0xe8c2d4)


def hand(center, axis, s):
    # 花锄轴向展开四指，每一指绕杆屈曲；虎口与拇指位于另一侧。
    side = Vector((axis.y, -axis.x, 0)).normalized()*s
    front = Vector((0, 0, 1))
    front = (front - axis*front.dot(axis)).normalized()
    def at(d, x, z):
        return center+axis*d+side*x+front*z
    wrist = at(-0.013, 0.078, -0.028)
    strand(SKIN, [wrist+side*0.024, wrist, at(0, 0.052, -0.019),
                  at(0, 0.033, -0.008), at(0, 0.021, 0.005)],
           [0.029, 0.025, 0.032, 0.035, 0.03], FLESH, sides=16, flat=0.61)
    for i in range(4):
        d = (i-1.5)*0.015
        r = [0.0063, 0.0073, 0.0077, 0.007][i]
        p = [at(d, 0.032, -0.002), at(d, 0.021, 0.012), at(d, 0.009, 0.02),
             at(d-0.001, -0.008, 0.019), at(d-0.003, -0.017, 0.009),
             at(d-0.004, -0.018, -0.002-i*0.0015)]
        strand(SKIN, p, [r*1.17, r, r*0.96, r, r*0.86, r*0.66], FLESH, steps=3, sides=10)
        oval(SKIN, p[-1], (r*0.7,)*3, FLESH, 9, 6)
    strand(SKIN, [at(0.015, 0.048, -0.016), at(0.029, 0.021, -0.018), at(0.033, -0.001, -0.017),
                  at(0.026, -0.016, -0.007), at(0.018, -0.019, 0.004)],
           [0.015, 0.012, 0.0098, 0.009, 0.005], FLESH, sides=11)
    sleeve(s, wrist)


def flower_hoe():
    a, b = Vector((-0.178, 0.928, 0.305)), Vector((0.369, 1.57, 0.003))
    axis = (b-a).normalized()
    HOE.rod(a, b, 0.0112, 0x94653f, 20)
    for t in [0.002, 0.026, 0.86, 0.94, 0.976]:
        start = a.lerp(b, t)
        GOLD.rod(start, start+axis*0.007, 0.0121, 0xb98651, 16)
    head_end = b+Vector((0.044, -0.011, 0.002))
    GOLD.rod(b-axis*0.027, b+axis*0.009, 0.016, 0x65564b, 18)
    HOE.rod(b, head_end, 0.011, 0x504e4b, 14)
    blade = []
    for t in samples(9):
        row = []
        for u in samples(7):
            j = u-0.5
            row.append(head_end+Vector((0.036*t+0.006*sin(t*pi)+j*(0.014+0.039*t), -0.11*t+0.014*j*j,
                                        j*(0.02+0.047*t))))
        blade.append(row)
    HOE.grid(blade, 0x756e63)
    strand(GOLD, blade[-1], 0.0015, 0xabaa99, steps=1)
    for s, t in [(-1, 0.192), (1, 0.467)]:
        hand(a.lerp(b, t), axis, s)
    # 第 23 回锄上所挂的花囊。花色和纹样取美术设定。
    cord = a.lerp(b, 0.892)
    x, y, z = cord.x+0.009, cord.y-0.115, cord.z
    for s in (-1, 1):
        strand(SILK, [cord, (x+s*0.029, y+0.044, z), (x+s*0.009, y, z)], 0.0024, TEAL)
    ROBE.grid([[(x+sin(t*tau)*r, y+h+0.003*cos(t*tau*9), z+cos(t*tau)*r*0.82) for t in samples(36)]
               for h, r in [(-0.143, 0.003), (-0.124, 0.044), (-0.081, 0.06), (-0.049, 0.049),
                            (-0.026, 0.023), (-0.018, 0.018), (0, 0.034)]])
    blossom((x, y-0.079, z+0.05), 0.024, 1, 0xf6d1ce)
    GOLD.rod((x, y-0.023, z), (x, y-0.018, z), 0.024, BRASS, 14)
    for i in range(7):
        strand(SILK, [(x, y-0.142, z), (x+i*0.001, y-0.18, z),
                      (x+(i-3)*0.005, y-0.231, z)], 0.0021, 0xb57e9e, sides=5)


def proofs(folder):
    folder.mkdir(parents=True, exist_ok=True)
    scene = bpy.context.scene
    scene.world = bpy.data.worlds.new("Soft daylight")
    scene.world.use_nodes = True
    bg = scene.world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.58, 0.72, 0.74, 1)
    bg.inputs["Strength"].default_value = 0.68
    for pos, energy, size, color in [((-1.84, 2.8, 2.14), 186, 2.0, (1, 0.86, 0.76)),
                                      ((1.6, 1.95, 0.8), 82, 1.9, (0.78, 0.88, 1)),
                                      ((0.52, 2.6, -1.4), 215, 1.25, (1, 0.9, 0.76))]:
        bpy.ops.object.light_add(type="AREA", location=blender(pos))
        light = bpy.context.object
        light.data.energy, light.data.size, light.data.color = energy, size, color
        light.rotation_euler = (Vector((0, 0, 1.1))-light.location).to_track_quat("-Z", "Y").to_euler()
    scene.cycles.samples = 20
    scene.cycles.max_bounces = 5
    scene.cycles.use_denoising = True
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    for key, angle, height, span in [("front", 0, 0.88, 1.91), ("profile", -pi/2, 0.88, 1.91),
                                     ("back", pi, 0.88, 1.91), ("portrait", -0.32, 1.444, 0.57)]:
        portrait = key == "portrait"
        scene.render.resolution_x, scene.render.resolution_y = (1100, 1280) if portrait else (768, 1344)
        bpy.ops.object.camera_add(location=blender((4*sin(angle), height+0.046, 4*cos(angle))))
        cam = scene.camera = bpy.context.object
        cam.name = key
        cam.data.type, cam.data.ortho_scale = "ORTHO", span
        cam.rotation_euler = (Vector((0, 0, height))-cam.location).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = str(folder / f"{key}.png")
        bpy.ops.render.render(write_still=True)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(folder / "lin-daiyu.blend"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, required=True, help="纹理与未压缩模型目录")
    parser.add_argument("--packer", type=Path, required=True, help="支持 BasisU 的原生 gltfpack")
    parser.add_argument("--proofs", type=Path, help="另存正、侧、背与面部样片、可编辑工程")
    args = parser.parse_args()
    if not bpy.app.background:
        raise RuntimeError("只允许在独立后台进程生成模型")
    cache = args.cache.resolve()
    cache.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.threads_mode = "FIXED"
    scene.render.threads = 6
    textures(cache, [(y, w) for y, w, *_ in HEAD])
    face()
    hair()
    gown()
    flower_hoe()
    objects = [batch.mesh(cache) for batch in BATCHES]
    for obj in objects:
        dress_material(obj, cache)
    bake_and_tint(objects, BATCHES, distance=0.019)
    packed = export_glb(cache, args.packer, OUT.name)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_bytes(packed.read_bytes())
    print("Model:", OUT.name, OUT.stat().st_size, "bytes", flush=True)
    if args.proofs:
        for obj in objects:
            show_vertex_colors(obj)
        proofs(args.proofs.resolve())


if __name__ == "__main__":
    main()
