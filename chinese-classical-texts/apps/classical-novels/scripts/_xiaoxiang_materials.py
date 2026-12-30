"""潇湘馆离线材质。木纹取自 Poly Haven 的 CC0 dark_wood，其他表面由高度场生成。"""
from hashlib import sha256
from io import BytesIO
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
    "silk": (624, 704, 1024, 1024),
}


def paint_atlas(cache: Path, font: Path, location: dict, poem: str):
    """匾联取自地点快照，画心、蕉叶窗影和纹样原绘；只输出字形栅格，不分发字体。"""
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

    art = Image.new("RGB", (432, 768), "#f0e6cb")
    pen = ImageDraw.Draw(art)
    for y, ink in [(155, "#cdcebc"), (237, "#afb9aa"), (332, "#869e93"), (470, "#678374")]:
        ridge = []
        height = y
        for x in range(-2, 435, 2):
            height += rng.uniform(-11, 11) + (y - height) * 0.03
            ridge.append((x, height + 0.4 * min(x, 432 - x)))
        pen.polygon(ridge + [(432, y + 172), (0, y + 172)], fill=ink)
        for x, top in ridge[::2]:
            pen.line((x, top, x - rng.randrange(23), y + 136), fill=ink, width=rng.randint(2, 8))
        art = art.filter(ImageFilter.GaussianBlur(1.4))
        pen = ImageDraw.Draw(art)
    pen.ellipse((267, 105, 314, 152), fill="#c58261")
    for i in range(14):
        x, y = rng.randrange(180, 388), rng.randrange(160, 297)
        pen.line((x - 11, y - 4, x, y, x + 7, y - 6), fill="#344d45", width=2)
    for i in range(39):
        x, y = rng.randint(-20, 402), rng.randint(557, 763)
        pen.line((x, y, x + rng.randint(16, 76), y), fill="#adaf94", width=1)
    for i in range(3):
        x, y = 24 + 31 * i, 720
        for _ in range(12):
            xx, yy = x + rng.randint(-12, 25), y - rng.randrange(27, 52)
            pen.line((x, y, xx, yy), fill="#334b3a", width=6)
            for side in [-1, 1]:
                ex, ey = xx + side * rng.randint(25, 106), yy + rng.randint(-30, 28)
                pen.polygon([(x, y), (ex, ey), ((x + ex) / 2, (y + ey) / 2 - 11)], fill="#2f483a")
            x, y = xx, yy
    pen.rectangle((372, 619, 398, 650), fill="#ae4a39")
    atlas.paste(art, ATLAS["scroll"][:2])
    atlas.paste(art.crop((10, 255, 410, 575)).filter(ImageFilter.GaussianBlur(6)), ATLAS["silk"][:2])
    pen = ImageDraw.Draw(atlas)
    pen.rectangle(ATLAS["page"], fill="#f5edcf")
    face = ImageFont.truetype(str(font), 31)
    for i, char in enumerate(poem[:54]):
        pen.text((964 - 40 * (i // 7), 301 + 34 * (i % 7)), char, font=face, fill="#342f26", anchor="mm")
    pen.rectangle(ATLAS["frieze"], fill="#18433d")
    for x in range(664, 1024, 80):
        for r in (25, 36):
            pen.line((x, 632 - r, x + r, 632, x, 632 + r, x - r, 632, x, 632 - r), fill="#d9ad64", width=4)
        pen.ellipse((x - 10, 622, x + 10, 642), fill="#cab178")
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

    if name in PBR or name == "Ornament":
        base = texture(f"{name}.png", 520)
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
