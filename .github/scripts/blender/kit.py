"""Estúdio: materiais, formas, texto em relevo, câmera, luz e render em Cycles.

Uma unidade equivale a 100 px de uma peça com 840 de largura. As cenas são
montadas sobre a mesa (plano XY) e fotografadas de cima, com leve inclinação.
"""
import json
import math
import re
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

FONTS = json.loads((Path(__file__).parent.parent / "lib" / "glyphs.json").read_text(encoding="utf-8"))

WINE, OXBLOOD, COPPER, BRASS = "#2A1216", "#8C2B33", "#D0693C", "#E3AE57"
CREAM, VINYL, MUTED, COFFEE = "#F6E7CF", "#100B0D", "#CDAE9F", "#2B120A"


def rgb(color, alpha=1.0):
    """Hexadecimal sRGB para linear."""
    channels = [int(color[i : i + 2], 16) / 255 for i in (1, 3, 5)]
    return (*[c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels], alpha)


# ── cena, câmera e render ─────────────────────────────────────────────────


class Stage:
    """Uma peça de `width` x `height` px, em coordenadas de px com origem no alto à esquerda."""

    def __init__(self, width, height, tilt=20, transparent=False, distance=26):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        _materials.clear()
        self.width, self.height, self.tilt = width, height, math.radians(tilt)
        scene = self.scene = bpy.context.scene
        scene.render.engine = "CYCLES"
        scene.render.resolution_x, scene.render.resolution_y = width * 2, height * 2
        scene.render.film_transparent = transparent
        scene.view_settings.view_transform = "AgX"
        scene.view_settings.look = "AgX - Medium High Contrast"
        scene.view_settings.exposure = 0.45
        world = bpy.data.worlds.new("World")
        scene.world = world
        world.use_nodes = True
        world.node_tree.nodes["Background"].inputs[0].default_value = rgb("#8A5A48")
        world.node_tree.nodes["Background"].inputs[1].default_value = 0.5

        camera = bpy.data.cameras.new("Camera")
        self.camera = bpy.data.objects.new("Camera", camera)
        scene.collection.objects.link(self.camera)
        self.camera.location = (0, -math.sin(self.tilt) * distance, math.cos(self.tilt) * distance)
        self.camera.rotation_euler = (self.tilt, 0, 0)
        camera.sensor_fit = "HORIZONTAL"
        camera.angle = 2 * math.atan(width / 200 / distance)
        scene.camera = self.camera

    def at(self, x, y, z=0.0):
        """Ponto da mesa que aparece no px (x, y) da imagem."""
        return Vector(((x - self.width / 2) / 100, (self.height / 2 - y) / 100 / math.cos(self.tilt), z))

    def pixel(self, point):
        """Px em que um ponto do espaço aparece."""
        from bpy_extras.object_utils import world_to_camera_view

        bpy.context.view_layer.update()
        view = world_to_camera_view(self.scene, self.camera, Vector(point))
        return [round(view.x * self.width, 1), round((1 - view.y) * self.height, 1)]

    def light(self, location, size, power, color="#FFFFFF", target=(0, 0, 0)):
        data = bpy.data.lights.new("Area", "AREA")
        data.shape = "RECTANGLE"
        data.size, data.size_y = size if isinstance(size, tuple) else (size, size)
        data.energy = power
        data.color = rgb(color)[:3]
        lamp = bpy.data.objects.new("Area", data)
        lamp.location = location
        lamp.rotation_euler = (Vector(target) - Vector(location)).to_track_quat("-Z", "Y").to_euler()
        lamp.visible_camera = False
        self.scene.collection.objects.link(lamp)
        return lamp

    def evening(self, scale=1.0, strength=1.0):
        """Abajur à esquerda, contraluz de cobre à direita e um rebatedor no alto para os metais."""
        self.light((-8 * scale, 6 * scale, 6.5 * scale), 2.4 * scale, 940 * scale**2 * strength, "#FFE2BF")
        self.light((7 * scale, 3 * scale, 4 * scale), (1.2 * scale, 5 * scale), 200 * scale**2 * strength, "#FF9A66")
        self.light((1 * scale, -5 * scale, 13 * scale), (11 * scale, 4 * scale), 420 * scale**2 * strength, "#FFF0E0")

    def render(self, path, samples=128, scale=100):
        scene, cycles = self.scene, self.scene.cycles
        scene.render.resolution_percentage = scale
        cycles.samples = samples
        cycles.use_adaptive_sampling = True
        cycles.adaptive_threshold = 0.02
        cycles.use_denoising = True
        cycles.denoiser = "OPENIMAGEDENOISE"
        cycles.max_bounces, cycles.glossy_bounces, cycles.transmission_bounces = 6, 4, 6
        cycles.caustics_reflective = cycles.caustics_refractive = False
        cycles.sample_clamp_indirect = 4
        cycles.seed = 7
        cycles.device = "GPU" if use_gpu() else "CPU"  # no GitHub Actions, sempre CPU
        image = scene.render.image_settings
        image.file_format = "WEBP"
        image.color_mode = "RGBA" if scene.render.film_transparent else "RGB"
        image.quality = 84
        scene.render.filepath = str(path)
        bpy.ops.render.render(write_still=True)


def use_gpu():
    preferences = bpy.context.preferences.addons["cycles"].preferences
    for backend in ("OPTIX", "CUDA", "HIP", "ONEAPI", "METAL"):
        try:
            preferences.compute_device_type = backend
        except TypeError:
            continue
        preferences.get_devices()
        devices = [device for device in preferences.devices if device.type == backend]
        if devices:
            for device in preferences.devices:
                device.use = device.type == backend
            return True
    return False


# ── materiais ─────────────────────────────────────────────────────────────

_materials = {}


def material(name, color=CREAM, rough=0.5, metal=0.0, coat=0.0, glow=0.0, bump=None, **extra):
    """Principled com o essencial. `bump`: (escala, força) de um ruído fino."""
    key = (name, color, rough, metal, coat, glow, bump, tuple(sorted(extra.items())))
    if key in _materials:
        return _materials[key]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    tree = mat.node_tree
    shader = tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = rgb(color)
    shader.inputs["Roughness"].default_value = rough
    shader.inputs["Metallic"].default_value = metal
    shader.inputs["Coat Weight"].default_value = coat
    shader.inputs["Coat Roughness"].default_value = 0.06
    if glow:
        shader.inputs["Emission Color"].default_value = rgb(color)
        shader.inputs["Emission Strength"].default_value = glow
    for socket, value in extra.items():
        shader.inputs[socket.replace("_", " ")].default_value = value
    if bump:
        coords = tree.nodes.new("ShaderNodeTexCoord")
        noise = tree.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value, noise.inputs["Detail"].default_value = bump[0], 6
        relief = tree.nodes.new("ShaderNodeBump")
        relief.inputs["Strength"].default_value, relief.inputs["Distance"].default_value = bump[1], 0.02
        tree.links.new(coords.outputs["Object"], noise.inputs["Vector"])
        tree.links.new(noise.outputs["Fac"] if "Fac" in noise.outputs else noise.outputs[0], relief.inputs["Height"])
        tree.links.new(relief.outputs["Normal"], shader.inputs["Normal"])
    _materials[key] = mat
    return mat


lacquer = lambda color: material("Laca", color, 0.38, coat=0.6)
ink = lambda color=WINE: material("Tinta", color, 0.6, glow=0.0 if color == WINE else 0.12)
brass = lambda rough=0.24: material("Latão", "#D9A04A", rough, metal=1.0)
steel = lambda rough=0.3: material("Aço", "#C9BDB4", rough, metal=1.0)
copper = lambda rough=0.28: material("Cobre", "#C8653B", rough, metal=1.0)
paper = lambda color: material("Papel", color, 0.82, bump=(38, 0.25))
rubber = lambda color="#1A1113": material("Borracha", color, 0.7)
ceramic = lambda color=CREAM: material("Cerâmica", color, 0.22, coat=0.8)
glow = lambda color, power=3.0: material("Luz", color, 0.4, glow=power)


def walnut():
    """Nogueira escura, com veios ao longo de X."""
    if "walnut" in _materials:
        return _materials["walnut"]
    mat = material("Nogueira", "#3A1A16", 0.55, coat=0.08)
    tree, shader = mat.node_tree, mat.node_tree.nodes["Principled BSDF"]
    new, link = tree.nodes.new, tree.links.new
    coords, mapping = new("ShaderNodeTexCoord"), new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (0.35, 3.2, 1)
    broad, fine = new("ShaderNodeTexNoise"), new("ShaderNodeTexNoise")
    broad.inputs["Scale"].default_value, broad.inputs["Detail"].default_value, broad.inputs["Distortion"].default_value = 1.6, 8, 1.4
    fine.inputs["Scale"].default_value, fine.inputs["Detail"].default_value = 14, 10
    mix, ramp, relief = new("ShaderNodeMath"), new("ShaderNodeValToRGB"), new("ShaderNodeBump")
    mix.operation, mix.inputs[1].default_value = "MULTIPLY_ADD", 0.35
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[0].color = 0.45, rgb("#1C0B0C")
    ramp.color_ramp.elements[1].position, ramp.color_ramp.elements[1].color = 0.95, rgb("#5A2A1E")
    relief.inputs["Strength"].default_value, relief.inputs["Distance"].default_value = 0.18, 0.02
    link(coords.outputs["Object"], mapping.inputs["Vector"])
    for noise in (broad, fine):
        link(mapping.outputs["Vector"], noise.inputs["Vector"])
    link(fine.outputs[0], mix.inputs[0])
    link(broad.outputs[0], mix.inputs[2])
    link(mix.outputs[0], ramp.inputs["Fac"] if "Fac" in ramp.inputs else ramp.inputs[0])
    link(ramp.outputs[0], shader.inputs["Base Color"])
    link(mix.outputs[0], relief.inputs["Height"])
    link(relief.outputs["Normal"], shader.inputs["Normal"])
    _materials["walnut"] = mat
    return mat


def vinyl(color=VINYL):
    """Vinil: sulcos concêntricos em relevo e brilho anisotrópico radial."""
    key = f"vinyl{color}"
    if key in _materials:
        return _materials[key]
    mat = material(f"Vinil {color}", color, 0.3, Anisotropic=0.85)
    tree, shader = mat.node_tree, mat.node_tree.nodes["Principled BSDF"]
    new, link = tree.nodes.new, tree.links.new
    tangent = new("ShaderNodeTangent")
    tangent.direction_type, tangent.axis = "RADIAL", "Z"
    link(tangent.outputs[0], shader.inputs["Tangent"])
    coords, wave, relief = new("ShaderNodeTexCoord"), new("ShaderNodeTexWave"), new("ShaderNodeBump")
    wave.wave_type, wave.rings_direction = "RINGS", "Z"
    wave.inputs["Scale"].default_value = 7
    relief.inputs["Strength"].default_value, relief.inputs["Distance"].default_value = 0.35, 0.01
    link(coords.outputs["Object"], wave.inputs["Vector"])
    link(wave.outputs[0], relief.inputs["Height"])
    link(relief.outputs["Normal"], shader.inputs["Normal"])
    _materials[key] = mat
    return mat


def vertex_glow(power=0.6):
    """Metal cuja cor vem do atributo `tone` da malha."""
    key = f"tone{power}"
    if key in _materials:
        return _materials[key]
    mat = material(f"Tom {power}", BRASS, 0.3, metal=0.75)
    tree, shader = mat.node_tree, mat.node_tree.nodes["Principled BSDF"]
    tone = tree.nodes.new("ShaderNodeVertexColor")
    tone.layer_name = "tone"
    tree.links.new(tone.outputs["Color"], shader.inputs["Base Color"])
    tree.links.new(tone.outputs["Color"], shader.inputs["Emission Color"])
    shader.inputs["Emission Strength"].default_value = power
    _materials[key] = mat
    return mat


# ── formas ────────────────────────────────────────────────────────────────


def add(name, data, mat, location=(0, 0, 0), rotation=(0, 0, 0), parent=None):
    item = bpy.data.objects.new(name, data)
    if mat:
        data.materials.append(mat)
    item.location, item.rotation_euler, item.parent = location, rotation, parent
    bpy.context.scene.collection.objects.link(item)
    return item


def group(location=(0, 0, 0), rotation=(0, 0, 0), parent=None, scale=1.0):
    item = add("Grupo", None, None, location, rotation, parent)
    item.scale = (scale,) * 3
    return item


def _bevel(item, width, segments=4):
    if width:
        modifier = item.modifiers.new("Bevel", "BEVEL")
        modifier.width, modifier.segments, modifier.limit_method = width, segments, "ANGLE"
    for polygon in item.data.polygons:
        polygon.use_smooth = True
    item.data.set_sharp_from_angle(angle=math.radians(40))
    return item


def box(size, mat, location=(0, 0, 0), bevel=0.02, rotation=(0, 0, 0), parent=None):
    """Caixa apoiada em `location` pela base."""
    mesh, work = bpy.data.meshes.new("Caixa"), bmesh.new()
    bmesh.ops.create_cube(work, size=1)
    bmesh.ops.transform(work, matrix=Matrix.Translation((0, 0, size[2] / 2)) @ Matrix.Diagonal((*size, 1)), verts=work.verts)
    work.to_mesh(mesh)
    work.free()
    return _bevel(add("Caixa", mesh, mat, location, rotation, parent), bevel)


def slab(width, depth, height, radius, mat, location=(0, 0, 0), bevel=0.03, rotation=(0, 0, 0), parent=None):
    """Placa com cantos arredondados."""
    corner = [
        (sx * (width / 2 - radius) + radius * math.cos(a), sy * (depth / 2 - radius) + radius * math.sin(a))
        for sx, sy, start in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270))
        for a in (math.radians(start + step * 90 / 12) for step in range(13))
    ]
    mesh, work = bpy.data.meshes.new("Placa"), bmesh.new()
    face = work.faces.new([work.verts.new((x, y, 0)) for x, y in corner])
    top = bmesh.ops.extrude_face_region(work, geom=[face])
    bmesh.ops.translate(work, vec=(0, 0, height), verts=[v for v in top["geom"] if isinstance(v, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(work, faces=work.faces)
    work.to_mesh(mesh)
    work.free()
    return _bevel(add("Placa", mesh, mat, location, rotation, parent), bevel)


def lathe(profile, mat, location=(0, 0, 0), rotation=(0, 0, 0), parent=None, segments=128, smooth=40):
    """Sólido de revolução. `profile`: pontos (raio, z)."""
    vertices, faces = [], []
    for radius, z in profile:
        vertices += [(radius * math.cos(2 * math.pi * i / segments), radius * math.sin(2 * math.pi * i / segments), z) for i in range(segments)]
    for ring in range(len(profile) - 1):
        a, b = ring * segments, (ring + 1) * segments
        faces += [(a + i, a + (i + 1) % segments, b + (i + 1) % segments, b + i) for i in range(segments)]
    mesh = bpy.data.meshes.new("Torno")
    mesh.from_pydata(vertices, [], faces)
    work = bmesh.new()
    work.from_mesh(mesh)
    bmesh.ops.remove_doubles(work, verts=work.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(work, faces=work.faces)
    work.to_mesh(mesh)
    work.free()
    item = add("Torno", mesh, mat, location, rotation, parent)
    for polygon in mesh.polygons:
        polygon.use_smooth = True
    mesh.set_sharp_from_angle(angle=math.radians(smooth))
    return item


def disc(radius, height, mat, location=(0, 0, 0), bevel=0.01, hole=0.0, rotation=(0, 0, 0), parent=None):
    b = min(bevel, height / 2)
    outer = [(radius - b, 0), (radius, b), (radius, height - b), (radius - b, height)]
    return lathe([(hole, 0), *outer, (hole, height)] + ([(hole, 0)] if hole else []), mat, location, rotation, parent)


def tube(points, radius, mat, location=(0, 0, 0), smooth=True, parent=None, rotation=(0, 0, 0)):
    """Cabo ou haste ao longo dos pontos."""
    curve = bpy.data.curves.new("Tubo", "CURVE")
    curve.dimensions, curve.bevel_depth, curve.bevel_resolution, curve.use_fill_caps = "3D", radius, 6, True
    if smooth:
        spline = curve.splines.new("BEZIER")
        spline.bezier_points.add(len(points) - 1)
        for target, point in zip(spline.bezier_points, points):
            target.co, target.handle_left_type, target.handle_right_type = point, "AUTO", "AUTO"
        spline.resolution_u = 24
    else:
        spline = curve.splines.new("POLY")
        spline.points.add(len(points) - 1)
        for target, point in zip(spline.points, points):
            target.co = (*point, 1)
    return add("Tubo", curve, mat, location, rotation, parent)


# ── texto ─────────────────────────────────────────────────────────────────


def _contours(path):
    """Converte o atributo `d` de um contorno em listas de nós cúbicos (ponto, alça anterior, alça seguinte)."""
    tokens = re.findall(r"[MLHVQCZ]|-?\d+(?:\.\d+)?", path)
    contours, nodes, command, i = [], [], None, 0

    def take(count):
        nonlocal i
        values = [float(t) for t in tokens[i : i + count]]
        i += count
        return values

    while i < len(tokens):
        if tokens[i].isalpha():
            command = tokens[i]
            i += 1
            if command == "Z":
                if len(nodes) > 1 and nodes[0][0] == nodes[-1][0]:
                    nodes[0][1] = nodes.pop()[1]
                contours.append(nodes)
                nodes = []
            continue
        if command == "M":
            nodes = [[tuple(take(2)), None, None]]
            command = "L"
            continue
        start = nodes[-1][0]
        if command in "LHV":
            end = tuple(take(2)) if command == "L" else (take(1)[0], start[1]) if command == "H" else (start[0], take(1)[0])
            nodes.append([end, None, None])
            continue
        if command == "Q":
            cx, cy, x, y = take(4)
            first = (start[0] + 2 / 3 * (cx - start[0]), start[1] + 2 / 3 * (cy - start[1]))
            second = (x + 2 / 3 * (cx - x), y + 2 / 3 * (cy - y))
        else:
            ax, ay, bx, by, x, y = take(6)
            first, second = (ax, ay), (bx, by)
        nodes[-1][2] = first
        nodes.append([(x, y), second, None])
    return contours


def measure(content, size, style="text"):
    glyphs, kern = FONTS[style]["glyphs"], FONTS[style]["kern"]
    return sum(glyphs[c][0] + kern.get(p + c, 0) for p, c in zip(" " + content, content)) * size / 100_000


def text(content, location, size, mat, style="text", anchor="start", depth=0.004, bevel=0.0, rotation=(0, 0, 0), parent=None):
    """Texto em relevo, com a base em `location`. `size` em px, como nas peças vetoriais."""
    curve = bpy.data.curves.new("Texto", "CURVE")
    curve.dimensions, curve.fill_mode, curve.resolution_u = "2D", "BOTH", 6
    unit = size / 100_000
    glyphs, kern = FONTS[style]["glyphs"], FONTS[style]["kern"]
    x = -measure(content, size, style) * {"start": 0, "middle": 0.5, "end": 1}[anchor]
    previous = ""
    for char in content:
        x += kern.get(previous + char, 0) * unit
        for nodes in _contours(glyphs[char][1]):
            spline = curve.splines.new("BEZIER")
            spline.use_cyclic_u = True
            spline.bezier_points.add(len(nodes) - 1)
            for i, (target, (point, before, after)) in enumerate(zip(spline.bezier_points, nodes)):
                place = lambda p: (x + p[0] * unit, -p[1] * unit, 0)
                previous_point, next_point = nodes[i - 1][0], nodes[(i + 1) % len(nodes)][0]
                third = lambda q: (point[0] + (q[0] - point[0]) / 3, point[1] + (q[1] - point[1]) / 3)
                target.handle_left_type = target.handle_right_type = "FREE"
                target.co = place(point)
                target.handle_left = place(before or third(previous_point))
                target.handle_right = place(after or third(next_point))
        x += glyphs[char][0] * unit
        previous = char
    curve.extrude, curve.bevel_depth, curve.bevel_resolution, curve.offset = depth / 2, bevel, 3, -bevel
    item = add("Texto", curve, mat, location, rotation, parent)
    item.location.z += depth / 2 + bevel
    return item
