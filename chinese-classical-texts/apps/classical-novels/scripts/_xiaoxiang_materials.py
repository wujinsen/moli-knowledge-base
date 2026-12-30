"""潇湘馆离线材质。木纹取自 Poly Haven 的 CC0 dark_wood，其他表面由高度场生成。"""
from hashlib import sha256
from io import BytesIO
from math import cos, pi, sin
from pathlib import Path
import random
from urllib.request import Request, urlopen

import bpy
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont


PBR = {"Timber", "Limewash", "Paving", "Limestone", "Grove", "GreyTile", "Cane", "Water"}


def timber(cache: Path):
    path = cache / "dark_wood_diff_1k.jpg"
    if not path.exists():
        url = f"https://dl.polyhaven.org/file/ph-assets/Textures/jpg/1k/dark_wood/{path.name}"
        req = Request(url, headers={"User-Agent": "CourtyardModel/1.0 (offline material preparation)"})
        with urlopen(req, timeout=120) as response:
            data = response.read()
    else:
        data = path.read_bytes()
    if sha256(data).hexdigest() != "d68da31655bf47024af893156a6a01a6c95bb60f55d97e2dc9bdd47be320e5b5":
        raise ValueError(f"木纹原图内容不符，请核对 Poly Haven 原始 1K JPG：{path}")
    rgb = np.array(Image.open(BytesIO(data)).convert("RGB"), dtype=np.float32)
    if not path.exists():
        path.write_bytes(data)
    return rgb * np.array([152, 92, 59]) / rgb.mean(axis=(0, 1))


def prepare_surfaces(cache: Path):
    """在可平铺的高度场上求切线空间法线。颜色、粗糙度与裂隙共用同一组采样。"""
    cache.mkdir(parents=True, exist_ok=True)
    # 也可从打包的 .blend 解出同名成套材质，离线重建房间时不再请求原图。
    if all((cache / f"{name}{suffix}.png").is_file() for name in PBR for suffix in ("", "-normal", "-rough")):
        return
    rng = np.random.default_rng(1723)
    size = 1024

    def noise(nx, ny=None):
        ny = ny or nx
        field = rng.standard_normal((ny, nx), dtype=np.float32)
        gap_x, gap_y = 2*size//nx, 2*size//ny
        pad = Image.fromarray(np.pad(field, 2, mode="wrap"))
        large = pad.resize((size+2*gap_x, size+2*gap_y), Image.Resampling.BICUBIC)
        return np.asarray(large)[gap_y:gap_y+size, gap_x:gap_x+size]

    def pbr(name, rgb, roughness, height, resolution=512):
        dx = np.roll(height, 1, 1) - np.roll(height, -1, 1)
        dy = np.roll(height, -1, 0) - np.roll(height, 1, 0)
        nz = 1 / np.sqrt(dx*dx + dy*dy + 1)
        normal = (np.stack((dx*nz, dy*nz, nz), axis=-1) + 1) * 127.5
        for suffix, array in [("", rgb), ("-normal", normal), ("-rough", roughness)]:
            image = Image.fromarray(array.clip(0, 255).astype(np.uint8))
            image.resize((resolution, resolution), Image.Resampling.LANCZOS).save(cache / f"{name}{suffix}.png")

    fine = noise(512)
    wood = timber(cache)
    pbr("Timber", wood, 155 + 17*fine - wood[:, :, 0]*0.13, wood[:, :, 0]/192, size)
    grain = noise(8, 256) + noise(16, 512)*0.4
    pbr("Cane", (211 + 19*grain[:, :, None])*np.array([0.97, 1, 0.89]), 139 + 10*grain, grain*0.072)
    stain = noise(8)*0.56 + noise(32)*0.4 + noise(128)*0.24
    pbr("Limewash", [237, 231, 216] + (8*stain+5*fine)[:, :, None], 219 + 7*fine, (stain+fine)*0.09)
    slate = noise(16)*0.6 + noise(128)*0.4 + fine*0.17
    pbr("GreyTile", [229, 234, 235] + (slate*18)[:, :, None], 159 + 19*slate, slate*0.24)
    strata = noise(8) + 0.42*noise(32) + 0.24*noise(64) + 0.12*noise(128)
    seams = np.exp(-24*np.abs(strata + fine*0.032))
    relief = 12*strata + 5*noise(128) + 11*fine - 53*seams
    pbr("Paving", [164, 160, 150] + relief[:, :, None], 186 - relief*0.3, relief/92, size)
    moss = np.clip(stain + 0.53*noise(128) + fine*0.18, 0, 1)[:, :, None]
    rock = [130, 129, 118] + relief[:, :, None]*1.4 + moss*[-48, -21, -70]
    pbr("Limestone", rock, 197 + relief*0.63, relief/37 + moss[:, :, 0]*0.5)
    soil = [80, 84, 50] + (stain*17 + fine*14)[:, :, None] + moss*[3, 24, -5]
    pbr("Grove", soil, 218 + fine*9, fine*0.26 + moss[:, :, 0]*1.2, size)
    ripple = noise(8, 64) + 0.46*noise(16, 128)
    pbr("Water", [69, 124, 116] + (ripple*7)[:, :, None], 46 + 5*ripple, ripple*0.31)


ATLAS = {
    "tablet": (0, 0, 1024, 248),
    "upper": (0, 256, 96, 1024),
    "lower": (96, 256, 192, 1024),
    "scroll": (192, 256, 624, 1024),
    "page": (624, 256, 1024, 560),
    "frieze": (624, 560, 1024, 704),
    "innerUpper": (624, 704, 688, 1024),
    "innerLower": (688, 704, 752, 1024),
    "kerchief": (752, 704, 1024, 1024),
}


def textiles(cache: Path):
    """帐幔与椅披用可平铺暗花绫，明间席面单独绘制边饰。"""
    rng = np.random.default_rng(40)

    def rosette(pen, x, y, r, colors):
        for i in range(8):
            a = i*pi/4
            petals = [(0.16, 0), (0.49, -0.18), (0.78, -0.16), (1, 0), (0.78, 0.16), (0.49, 0.18)]
            points = [(x+r*(u*cos(a)-v*sin(a)), y+r*(v*cos(a)+u*sin(a))) for u, v in petals]
            pen.polygon(points, fill=colors[i % 2], outline=colors[2], width=2)
            pen.line((points[0], points[3]), colors[2], 1)
        pen.ellipse((x-0.16*r, y-0.16*r, x+0.16*r, y+0.16*r), fill=colors[2])

    def weave(image, name):
        w, h = image.size
        y, x = np.indices((h, w))
        noise = rng.normal(0, 4, (h, w)) + (x % 3 == 0)*4 - (y % 4 == 0)*6
        data = np.asarray(image) + noise[:, :, None]
        Image.fromarray(data.clip(0, 255).astype('uint8')).save(cache / f"{name}.png")

    silk = Image.new("RGB", (512, 512), "#f9f8eb")
    pen = ImageDraw.Draw(silk)
    for x in range(-128, 640, 128):
        for y in range(-128, 640, 128):
            pen.line([(x, y-128), (x+128, y), (x, y+128), (x-128, y), (x, y-128)], "#dfd4b8", 2)
            if (x+y) % 256 == 0:
                rosette(pen, x, y, 68, ("#fffaea", "#eadfca", "#bfab8b"))
            else:
                pen.ellipse((x-11, y-11, x+11, y+11), outline="#dacbac", width=3)
    weave(silk, "Brocade")
    gauze = Image.new("RGB", (512, 512), "#f7f6ef")
    yarn = ImageDraw.Draw(gauze)
    for i in range(0, 512, 8):
        yarn.line((i, 0, i, 512), "#c5c3b9", 1)
        yarn.line((0, i, 512, i), "#ece8d9", 2)
    weave(gauze, "WindowSilk")

    mat = Image.new("RGB", (768, 768), "#71867b")
    pen = ImageDraw.Draw(mat)
    for inset, width, ink in [(0, 38, "#33534f"), (8, 3, "#d2b789"), (20, 5, "#996650"),
                              (38, 40, "#b9986d"), (80, 4, "#d8bc87"), (92, 5, "#405954")]:
        pen.rectangle((inset, inset, 767-inset, 767-inset), outline=ink, width=width)
    for t in range(58, 711, 31):
        for v in (58, 710):
            rosette(pen, t, v, 14, ("#8b5943", "#cbae79", "#496057"))
            rosette(pen, v, t, 14, ("#8b5943", "#cbae79", "#496057"))
    for x in range(144, 625, 80):
        for y in range(144, 625, 80):
            if abs(x-384)+abs(y-384) > 165:
                rosette(pen, x, y, 22 if (x+y) % 160 else 11, ("#afa57b", "#9c8567", "#52695b"))
    for radius, ink in [(135, "#b5ae88"), (130, "#445f56"), (120, "#b2a271")]:
        pen.ellipse((384-radius, 384-radius, 384+radius, 384+radius), outline=ink, width=2)
    for i in range(12):
        rosette(pen, 384+91*cos(i*pi/6), 384+91*sin(i*pi/6), 23, ("#667869", "#c5ac83", "#546453"))
    rosette(pen, 384, 384, 67, ("#748777", "#af9979", "#dbc092"))
    weave(mat, "FloorMat")


def bamboo_scroll(rng):
    """竖幅墨竹：分层铺淡墨、画竹节和收尖的叶，再加纸纹与印色。"""
    paper = Image.new("RGB", (432, 768), "#ede5cf")
    for i, ink in enumerate(("#d1d0b8", "#a4b19a", "#758673", "#394e43", "#233c32")):
        pen = ImageDraw.Draw(paper)
        x, y = [370, 228, 38, 287, 103][i], 790
        drift = [-14, 11, 26, -18, 19][i]
        for j in range(9):
            nx, ny = x+drift+rng.randint(-8, 8), y-rng.randint(66, 101)
            width = 13-j
            pen.line((x, y, nx, ny), ink, width)
            pen.line((nx-width*0.7, ny, nx+width*0.7, ny-2), ink, 3)
            if 1 <= j <= 6 and rng.random() < 0.76:
                sign = rng.choice((-1, 1))
                end = nx+sign*rng.uniform(68, 144), ny-rng.uniform(21, 63)
                pen.line(((nx, ny), end), ink, 2)
                for k in range(9):
                    f = rng.uniform(0.23, 1)
                    px, py = nx+(end[0]-nx)*f, ny+(end[1]-ny)*f
                    a = rng.uniform(-1.22, 1.45)
                    dx, dy = sign*cos(a)*rng.uniform(29, 78), sin(a)*rng.uniform(29, 64)
                    pen.polygon([(px, py), (px+dx*0.44-dy*0.09, py+dy*0.44+dx*0.09),
                                 (px+dx, py+dy), (px+dx*0.46+dy*0.055, py+dy*0.46-dx*0.055)], ink)
            x, y = nx, ny
        if i < 2:
            paper = paper.filter(ImageFilter.GaussianBlur(2))
    pen.rectangle((363, 661, 389, 694), fill="#a84b37")
    pen.rectangle((367, 665, 385, 690), outline="#e6cb9d", width=2)
    return paper


def paint_atlas(cache: Path, font: Path, location: dict, poem: str):
    """匾联取自地点快照，画心与纹样原绘；只输出字形栅格，不分发字体。"""
    atlas = Image.new("RGB", (1024, 1024), "#40301f")
    rng = random.Random(1723)
    for key, text in (("tablet", location["plaque"]), *location["couplet"].items()):
        x0, y0, x1, y1 = ATLAS[key]
        w, h = x1 - x0, y1 - y0
        vertical = key != "tablet"
        panel = Image.new("RGB", (w, h), "#441f17" if vertical else "#112f2d")
        pen = ImageDraw.Draw(panel)
        for inset, width in ((5, 3), (10, 1)):
            pen.rectangle((inset, inset, w - inset, h - inset), outline="#bd9554", width=width)
        face = ImageFont.truetype(str(font), 68 if vertical else 180)
        for i, char in enumerate(text):
            t = (i + 0.5) / len(text)
            x, y = (w / 2, 44 + t * (h - 88)) if vertical else (75 + (w - 150) * t, h / 2)
            for dy, ink in ((4, "#0d1411"), (-2, "#fff0bd"), (0, "#eac077")):
                pen.text((x, y + dy), char, font=face, anchor="mm", fill=ink)
        atlas.paste(panel, (x0, y0))

    atlas.paste(bamboo_scroll(rng), ATLAS["scroll"][:2])
    pen = ImageDraw.Draw(atlas)
    pen.rectangle(ATLAS["page"], fill="#f5edcf")
    face = ImageFont.truetype(str(font), 36)
    for i, char in enumerate(poem[:56]):
        pen.text((974 - 44 * (i // 7), 300 + 36 * (i % 7)), char, font=face, fill="#211f19", anchor="mm")
    pen.rectangle((637, 509, 665, 539), outline="#a8442e", width=4)
    pen.rectangle(ATLAS["frieze"], fill="#18433d")
    for x in range(664, 1024, 80):
        for r in (25, 36):
            pen.line((x, 632 - r, x + r, 632, x, 632 + r, x - r, 632, x, 632 - r), fill="#d9ad64", width=4)
        pen.ellipse((x - 10, 622, x + 10, 642), fill="#cab178")
    # 程高本第 89 回的里间小对与第 34 回题帕第三首，按直行从右向左排。
    for key, text in (("innerUpper", "绿窗明月在"), ("innerLower", "青史古人空")):
        l, t, r, b = ATLAS[key]
        pen.rectangle((l, t, r, b), fill="#473044")
        pen.rectangle((l+5, t+6, r-5, b-6), outline="#a07b57", width=2)
        face = ImageFont.truetype(str(font), 45)
        for i, char in enumerate(text):
            pen.text((l+32, t+48+56*i), char, font=face, fill="#f2d698", anchor="mm")
    pen.rectangle(ATLAS["kerchief"], fill="#f6eddd")
    pen.rectangle((761, 713, 1015, 1015), outline="#bc958a", width=3)
    face = ImageFont.truetype(str(font), 31)
    for i, char in enumerate("彩线难收面上珠湘江旧迹已模糊窗前亦有千竿竹不识香痕渍也无"):
        pen.text((969-47*(i//7), 752+36*(i % 7)), char, font=face, fill="#4c4344", anchor="mm")
    grain = np.random.default_rng(17).normal(0, 4.5, (1024, 1024, 1))
    Image.fromarray((np.asarray(atlas) + grain).clip(0, 255).astype(np.uint8)).save(cache / "Ornament.png")


def material(name: str, cache: Path):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes, link = mat.node_tree.nodes, mat.node_tree.links.new
    shader = nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (1, 1, 1, 1)
    shader.inputs["Roughness"].default_value = {
        "Bronze": 0.36, "Water": 0.14, "Porcelain": 0.23, "Lamp": 0.52,
    }.get(name, 0.78)
    if name == "Bronze":
        shader.inputs["Metallic"].default_value = 0.68
    if name in ("Lamp", "RicePaper"):
        shader.inputs["Emission Color"].default_value = (1.0, 0.55, 0.22, 1)
        shader.inputs["Emission Strength"].default_value = 0.42 if name == "Lamp" else 0.025

    def texture(file, y, linear=False):
        node = nodes.new("ShaderNodeTexImage")
        node.image = bpy.data.images.load(str(cache / file), check_existing=True)
        node.location = (-760, y)
        if linear:
            node.image.colorspace_settings.name = "Non-Color"
        return node.outputs["Color"]

    if name in ("WindowSilk", "Glass"):
        mat.surface_render_method = "BLENDED"
        color = (0.28, 0.59, 0.44, 1) if name == "WindowSilk" else (0.9, 0.78, 0.53, 1)
        shader.inputs["Base Color"].default_value = color
        shader.inputs["Alpha"].default_value = 0.57 if name == "WindowSilk" else 0.32
        shader.inputs["Roughness"].default_value = 0.78 if name == "WindowSilk" else 0.19
    if name in PBR or name in {"Ornament", "Brocade", "FloorMat", "WindowSilk"}:
        base = texture(f"{name}.png", 520)
        if name == "WindowSilk":
            tint = nodes.new("ShaderNodeMixRGB")
            tint.blend_type = "MULTIPLY"
            tint.inputs[0].default_value = 1
            tint.inputs[1].default_value = shader.inputs["Base Color"].default_value
            tint.location = (-400, 310)
            link(base, tint.inputs[2])
            base = tint.outputs[0]
        link(base, shader.inputs["Base Color"])
        if name == "Ornament":
            link(base, shader.inputs["Emission Color"])
            shader.inputs["Emission Strength"].default_value = 0.14
    if name in PBR:
        normal = nodes.new("ShaderNodeNormalMap")
        normal.location = (-410, -290)
        normal.inputs["Strength"].default_value = 0.8
        link(texture(f"{name}-normal.png", -300, True), normal.inputs["Color"])
        link(normal.outputs["Normal"], shader.inputs["Normal"])
        link(texture(f"{name}-rough.png", 90, True), shader.inputs["Roughness"])
    return mat


if __name__ == "__main__":
    import sys

    prepare_surfaces(Path(sys.argv[1]))
