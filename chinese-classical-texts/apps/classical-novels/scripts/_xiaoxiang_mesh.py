"""按材质合批的庭院构件。造型使用网页的 Y 向上坐标，写入 Blender 时转换到 Z 向上。"""
from functools import lru_cache
from math import cos, sin, tau
import subprocess

import bpy
from mathutils import Vector
import numpy as np

from _xiaoxiang_materials import ATLAS, material


@lru_cache(None)
def linear(rgb):
    return tuple(((rgb >> shift & 255) / 255) ** 2.2 for shift in (16, 8, 0))


def blender(p):
    x, y, z = p
    return x, -z, y


class Batch:
    def __init__(self, name):
        self.name = name
        self.points, self.faces, self.uv, self.tint, self.smooth = [], [], [], [], []

    def vertex(self, p, uv, color):
        self.points.append(blender(p))
        self.uv.append(uv)
        self.tint.append(linear(color))

    def face(self, points, color=0xffffff, uv=None):
        start = len(self.points)
        if uv is None:
            uv = [(p[0] * 0.47, (p[1] + p[2]) * 0.47) for p in points]
        for p, coords in zip(points, uv, strict=True):
            self.vertex(p, coords, color)
        self.faces.append(tuple(range(start, len(self.points))))
        self.smooth.append(False)

    def grid(self, rows, color=0xffffff, *, smooth=True, repeat=(1, 1), grain=False):
        """相邻截面共享顶点，木纹沿梁柱长度而不是绕其周长铺展。"""
        width = len(rows[0])
        start = len(self.points)
        for j, row in enumerate(rows):
            for i, p in enumerate(row):
                u, v = i / (width - 1), j / (len(rows) - 1)
                uv = (v * repeat[1], u * repeat[0]) if grain else (u * repeat[0], v * repeat[1])
                self.vertex(p, uv, color)
                if i and j:
                    k = start + width * j + i
                    self.faces.append((k - width - 1, k - width, k, k - 1))
                    self.smooth.append(smooth)

    def sweep(self, a, b, profile, color, *, smooth=False, scale=1, cap=True):
        a, b = Vector(a), Vector(b)
        axis = (b - a).normalized()
        right = Vector((1, 0, 0)) if abs(axis.y) > 0.9999 else axis.cross(Vector((0, 1, 0))).normalized()
        up = axis.cross(right)
        rings = [[a.lerp(b, t) + u * right + v * up for u, v in section] for t, section in profile]
        width = sum((p - q).length for p, q in zip(rings[0], rings[0][1:]))
        self.grid(rings, color, smooth=smooth, repeat=(width / scale, (b - a).length / scale), grain=True)
        if cap:
            self.face(rings[0][-2::-1], color)
            self.face(rings[-1][:-1], color)

    def beam(self, a, b, w, h, color=0xffffff, bevel=0):
        w, h = w / 2, h / 2
        r = min(bevel, w * 0.8, h * 0.8)
        section = ([(-w+r, -h), (w-r, -h), (w, -h+r), (w, h-r),
                    (w-r, h), (-w+r, h), (-w, h-r), (-w, -h+r)]
                   if r else [(-w, -h), (w, -h), (w, h), (-w, h)])
        section.append(section[0])
        self.sweep(a, b, [(0, section), (1, section)], color, scale=1.7)

    def box(self, x, y, z, w, h, d, color=0xffffff, bevel=0):
        if h >= max(w, d):
            self.beam((x, y-h/2, z), (x, y+h/2, z), w, d, color, bevel)
        elif w >= d:
            self.beam((x-w/2, y, z), (x+w/2, y, z), d, h, color, bevel)
        else:
            self.beam((x, y, z-d/2), (x, y, z+d/2), w, h, color, bevel)

    def spindle(self, a, b, profile, color=0xffffff, n=12, cap=True):
        circle = [(cos(tau*i/n), sin(tau*i/n)) for i in range(n+1)]
        self.sweep(a, b, [(t, [(r*u, r*v) for u, v in circle]) for t, r in profile],
                   color, smooth=True, scale=1.4, cap=cap)

    def rod(self, a, b, r, color=0xffffff, n=10, end=None):
        self.spindle(a, b, [(0, r), (1, r if end is None else end)], color, n)

    def panel(self, key, x, y, z, w, h, horizontal=False, side=False):
        left, top, right, bottom = ATLAS[key]
        l, t, r, b = (left+3)/1024, 1-(top+3)/1024, (right-3)/1024, 1-(bottom-3)/1024
        pts = []
        for i, j in [(-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5)]:
            if horizontal:
                pts.append((x+i*w, y, z-j*h))
            elif side:
                pts.append((x, y+j*h, z+i*w))
            else:
                pts.append((x+i*w, y+j*h, z))
        self.face(pts, uv=[(l, b), (r, b), (r, t), (l, t)])

    def mesh(self, cache):
        mesh = bpy.data.meshes.new(self.name)
        mesh.from_pydata(self.points, [], self.faces)
        mesh.polygons.foreach_set("use_smooth", np.asarray(self.smooth, dtype=bool))
        indices = np.empty(len(mesh.loops), dtype=np.int32)
        mesh.loops.foreach_get("vertex_index", indices)
        layer = mesh.uv_layers.new(name="UVMap")
        layer.data.foreach_set("uv", np.asarray(self.uv, dtype=np.float32)[indices].ravel())
        mesh.color_attributes.new(name="Shade", type="BYTE_COLOR", domain="POINT")
        mesh.update()
        obj = bpy.data.objects.new(self.name, mesh)
        bpy.context.collection.objects.link(obj)
        mesh.materials.append(material(self.name, cache))
        return obj


def bake_and_tint(objects, batches, *, distance=0.55):
    """将局部遮蔽烘进 COLOR_0。建筑与人物的遮蔽半径不同，日照仍用实时阴影。"""
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 1
    ao = bpy.data.materials.new("BakeAO")
    ao.use_nodes = True
    nodes, link = ao.node_tree.nodes, ao.node_tree.links.new
    probe = nodes.new("ShaderNodeAmbientOcclusion")
    probe.inputs["Distance"].default_value = distance
    probe.samples = 12
    emission = nodes.new("ShaderNodeEmission")
    link(probe.outputs["AO"], emission.inputs["Color"])
    link(emission.outputs[0], nodes.get("Material Output").inputs["Surface"])
    materials = [obj.data.materials[0] for obj in objects]
    for obj in objects:
        obj.data.materials[0] = ao
        obj.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    if "FINISHED" not in bpy.ops.object.bake(type="EMIT", target="VERTEX_COLORS"):
        raise RuntimeError("Cycles 顶点遮蔽烘焙失败")
    for obj, batch, mat in zip(objects, batches, materials, strict=True):
        obj.data.materials[0] = mat
        data = obj.data.color_attributes["Shade"].data
        values = np.empty((len(data), 4), dtype=np.float32)
        data.foreach_get("color", values.ravel())
        values[:, :3] = (0.42 + 0.58 * values[:, :3]) * np.asarray(batch.tint)
        values[:, 3] = 1
        data.foreach_set("color", values.ravel())
        obj.select_set(False)
    bpy.data.materials.remove(ao)


def show_vertex_colors(obj):
    """glTF 自动相乘 COLOR_0。导出后再连接 Blender 预览节点，避免重复乘色。"""
    mat = obj.data.materials[0]
    nodes, link = mat.node_tree.nodes, mat.node_tree.links.new
    shader = nodes.get("Principled BSDF")
    base = shader.inputs["Base Color"]
    color = nodes.new("ShaderNodeVertexColor")
    color.layer_name = "Shade"
    color.location = (-750, 750)
    multiply = nodes.new("ShaderNodeMixRGB")
    multiply.blend_type = "MULTIPLY"
    multiply.location = (-410, 620)
    multiply.inputs[0].default_value = 1
    multiply.inputs[1].default_value = base.default_value
    if base.is_linked:
        link(base.links[0].from_socket, multiply.inputs[1])
    link(color.outputs["Color"], multiply.inputs[2])
    link(multiply.outputs[0], base)


def export_glb(cache, packer, filename):
    """庭院和人物共用同一套 Three.js 解码器，统一保留材质名、顶点色和网格精度。"""
    packed = cache / filename
    raw = cache / f"{packed.stem}-raw.glb"
    result = bpy.ops.export_scene.gltf(filepath=str(raw), export_format="GLB", export_animations=False,
                                       export_vertex_color="ACTIVE", export_all_vertex_colors=False)
    if "FINISHED" not in result:
        raise RuntimeError("glTF 导出失败")
    subprocess.run([str(packer.resolve()), "-i", str(raw), "-o", str(packed), "-cc", "-ce", "ext", "-tc",
                    "-tq", "8", "-kn", "-km", "-vp", "16", "-vt", "15", "-vn", "10"], check=True)
    return packed
