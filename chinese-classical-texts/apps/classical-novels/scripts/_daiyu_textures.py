"""黛玉角色专用 UV 贴图：面部晕色、虹膜、发丝与折枝花绣。"""
from math import cos, pi, sin, tau
from random import Random

import bpy
import numpy as np
from PIL import Image, ImageDraw, ImageFilter


def save(path, rgb):
    Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).save(path)


def complexion(cache, widths):
    # 与头像环线共享面宽，按实际面部位置而非球面 UV 放置眼晕和腮红。
    y, a = np.mgrid[0.126:-0.107:768j, -pi:pi:1536j]
    x = np.abs(np.sin(a)) * np.interp(y, *zip(*widths))
    skin = np.full((*x.shape, 3), [251, 219, 199], dtype=np.float32)
    for cx, cy, w, h, change in [
        (0.046, -0.026, 0.024, 0.016, (2, -32, -26)),
        (0.034, 0.008, 0.023, 0.009, (-27, -49, -40)),
        (0.048, 0.002, 0.012, 0.008, (-11, -32, -29)),
        (0.031, -0.009, 0.016, 0.004, (-4, -16, -12)),
        (0, -0.032, 0.012, 0.011, (-1, -17, -13)),
        (0, -0.045, 0.012, 0.004, (-15, -31, -24)),
        (0, -0.063, 0.023, 0.009, (-4, -23, -17)),
        (0, -0.084, 0.018, 0.008, (3, 7, 7)),
        (0, 0.044, 0.036, 0.026, (4, 6, 8)),
    ]:
        weight = np.exp(-((x-cx)/w)**2 - ((y-cy)/h)**2) * (abs(a) < pi/2)
        skin += weight[:, :, None] * change
    skin += np.random.default_rng(3).normal(0, 1.55, (*x.shape, 1))
    save(cache / "Complexion.png", skin)

    y, x = np.mgrid[0.012:-0.012:384j, -0.021:0.021:672j]
    r = np.hypot(x, y + 0.0011) / 0.00715
    a = np.arctan2(y + 0.0011, x)
    white = np.full((*x.shape, 3), [239, 223, 212], dtype=np.float32)
    white -= np.maximum(0, (y + 0.001)*6000)[:, :, None]
    iris = (0.76 - y*65 + 0.13*np.sin(a*81+r*8) + 0.07*np.sin(a*56))[:, :, None] * [107, 63, 41]
    iris[(r < 0.47) | (r > 0.87)] = [40, 27, 33]
    iris[(r < 0.39)] = [24, 17, 27]
    eye = np.where((r < 1)[:, :, None], iris, white)
    for cx, cy, radius in [(-0.002, 0.0021, 0.0011), (0.0024, -0.0026, 0.00049)]:
        eye[np.hypot(x-cx, y-cy) < radius] = [255, 254, 240]
    save(cache / "Eyes.png", eye)


def embroidery(cache, name, color, thread, count):
    """在衣身两襟与背面分别铺设枝蔓，花芯和金边略高于缎面。"""
    rng = Random(23)
    size = 1536
    y, x = np.mgrid[0:1:complex(size), 0:1:complex(size)]
    silk = np.full((size, size, 3), color, dtype=np.float32)
    silk += (7*np.cos(52*x)*np.cos(52*y) + 5*np.sin(86*(x+y)) + 12*y)[:, :, None]
    cloth = Image.fromarray(silk.clip(0, 255).astype(np.uint8))
    relief = Image.new("L", cloth.size, 0)
    d, bump = ImageDraw.Draw(cloth), ImageDraw.Draw(relief)

    def stitch(points, ink, width):
        d.line(points, ink, width)
        bump.line(points, 154, width)

    def petal(x, y, a, length, width, ink):
        edge = [(0, 0), (0.38, -0.77), (0.77, -1), (1, -0.4), (0.93, 0),
                (1, 0.4), (0.77, 1), (0.38, 0.77)]
        pts = [(x + i*length*cos(a)-j*width*sin(a), y + i*length*sin(a)+j*width*cos(a)) for i, j in edge]
        d.polygon(pts, fill=ink)
        bump.polygon(pts, fill=115)
        stitch([(x, y), (x+length*cos(a)*0.79, y+length*sin(a)*0.79)], thread, 1)

    for i in range(count):
        sx = size*(i+0.5)/count
        sy = rng.uniform(340, 1470)
        length = rng.uniform(150, 375)
        if i in (0, count-1, count//2):
            sy, length = 1442, 750
        phase = rng.random()*tau
        line = [(sx+42*sin(t*5+phase), sy-t*length) for t in np.linspace(0, 1, 56)]
        stitch(line, thread, 3)
        for k in range(6, 56, 6):
            px, py = line[k]
            a = -pi/2 + (1 if k % 12 else -1)*rng.uniform(0.51, 1.49)
            petal(px, py, a, rng.randrange(21, 54), 7, rng.choice(["#749089", "#abb5a1", "#e2cc9f"]))
            if k % 18 != 0:
                continue
            cx, cy = px+cos(a)*39, py+sin(a)*39
            r = rng.uniform(14, 32)
            for j in range(5):
                petal(cx, cy, j*tau/5+phase, r, r*0.48, rng.choice(["#fff1d8", "#f4c3be", "#e4d4ee"]))
            d.ellipse((cx-4, cy-4, cx+4, cy+4), "#c39052")
    for inset, width in [(11, 4), (20, 2), (55, 3), (63, 2)]:
        stitch([(0, size-inset), (size, size-inset)], thread, width)
    for i in range(0, size, 32):
        stitch([(i, size-38), (i+16, size-51), (i+32, size-38), (i+16, size-25), (i, size-38)], thread, 2)
    weave = np.random.default_rng(27).normal(0, 3, (size, size))
    save(cache / f"{name}.png", np.asarray(cloth) + weave[:, :, None])
    height = np.asarray(relief.filter(ImageFilter.GaussianBlur(1.15)))/255 + weave*0.012
    dy, dx = np.gradient(height)
    nz = 1/np.sqrt(1+dx*dx+dy*dy)
    normals = (np.stack([-dx*nz, dy*nz, nz], axis=2)+1)*127.5
    Image.fromarray(normals.astype(np.uint8)).resize((768, 768)).save(cache / f"{name}-normal.png")


def textures(cache, widths):
    complexion(cache, widths)
    embroidery(cache, "Wisteria", [159, 129, 183], "#f2d595", 16)
    embroidery(cache, "Celadon", [152, 191, 183], "#f3e5be", 11)
    rng = np.random.default_rng(19)
    y, x = np.mgrid[0:1:512j, 0:1:512j]
    strands = rng.normal(0, 0.16, (1, 512)) + np.sin(227*x + 0.95*np.sin(12*y))*0.09
    save(cache / "Hair.png", (1+strands+0.14*np.sin(y*16))[:, :, None]*[37, 28, 34])


def dress_material(obj, cache):
    mat = obj.data.materials[0]
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Roughness"].default_value = {
        "Hair": 0.54, "Eyes": 0.42, "Complexion": 0.62, "Hands": 0.58,
        "Jade": 0.24, "Metal": 0.29, "Rouge": 0.39, "Lashes": 0.73,
    }.get(mat.name, 0.51)
    if mat.name == "Metal":
        shader.inputs["Metallic"].default_value = 0.64
    elif mat.name in {"Hair", "Eyes", "Hands", "Complexion"}:
        shader.inputs["Specular IOR Level"].default_value = 0.24
    if mat.name not in {"Hair", "Eyes", "Complexion", "Wisteria", "Celadon"}:
        return
    tree = mat.node_tree
    tex = tree.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(cache / f"{mat.name}.png"))
    tex.location = (-730, 330)
    tree.links.new(tex.outputs["Color"], shader.inputs["Base Color"])
    if mat.name in {"Wisteria", "Celadon"}:
        height = tree.nodes.new("ShaderNodeTexImage")
        height.image = bpy.data.images.load(str(cache / f"{mat.name}-normal.png"))
        height.image.colorspace_settings.name = "Non-Color"
        height.location = (-730, -180)
        normal = tree.nodes.new("ShaderNodeNormalMap")
        normal.location = (-390, -110)
        tree.links.new(height.outputs["Color"], normal.inputs["Color"])
        tree.links.new(normal.outputs["Normal"], shader.inputs["Normal"])
