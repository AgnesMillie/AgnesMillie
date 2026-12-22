"""As cenas do README. Cada função monta uma peça e devolve o palco pronto para render."""
import math

from mathutils import Vector

from kit import *

# Prensagem do disco: uma cor de vinil por mês, em tons que conversam com a paleta.
PRESSINGS = ["#141B2C", "#2A162E", "#34141D", "#43200F", "#33270F", "#16281D", "#0F2A29", "#13213A", "#30200F", "#421A0B", "#2C1018", "#33090F"]


def table(stage, extra=3.0):
    return box((stage.width / 100 + extra, stage.height / 100 + extra, 0.2), walnut(), (0, 0, -0.2), 0)


def mix(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def tone(level):
    """Do cobre ao creme, passando pelo latão."""
    stops = [rgb("#7E3A22"), rgb(COPPER), rgb(BRASS), rgb("#FFF0CF")]
    position = min(level, 0.9999) * (len(stops) - 1)
    return mix(stops[int(position)], stops[int(position) + 1], position % 1)


def blades(items, mat, parent=None, location=(0, 0, 0)):
    """Lâminas em uma malha só. Cada item: (matriz, (x, y, z), cor)."""
    vertices, faces, colors = [], [], []
    for matrix, (sx, sy, sz), color in items:
        base = len(vertices)
        for z in (0, 1):
            vertices += [matrix @ Vector((x * sx / 2, y * sy / 2, z * sz)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        faces += [tuple(base + i for i in f) for f in ((4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]
        colors += [color] * 20
    mesh = bpy.data.meshes.new("Lâminas")
    mesh.from_pydata(vertices, [], faces)
    layer = mesh.color_attributes.new("tone", "FLOAT_COLOR", "CORNER")
    for target, color in zip(layer.data, colors):
        target.color = color
    return add("Lâminas", mesh, mat, location, parent=parent)


# ── peças do estúdio ──────────────────────────────────────────────────────


def record(radius, location, label, color=VINYL, label_radius=None, parent=None):
    label_radius = label_radius or radius * 0.4
    group_ = group(location, parent=parent)
    disc(radius, 0.05, vinyl(color), parent=group_, bevel=0.02)
    lathe([(radius * 0.985, 0.05), (radius * 0.975, 0.056), (radius * 0.965, 0.05)], vinyl(color), parent=group_)
    disc(label_radius, 0.012, paper(label), (0, 0, 0.05), parent=group_, bevel=0.004)
    return group_


def cup(location, turn=0.0, parent=None, scale=1.0):
    g = group(location, (0, 0, turn), parent, scale)
    lathe([(0, 0.03), (0.42, 0.03), (0.5, 0.05), (0.84, 0.13), (0.86, 0.15), (0.83, 0.16), (0.5, 0.09), (0.44, 0.07), (0, 0.07)], ceramic(BRASS), parent=g)
    lathe([(0, 0.08), (0.3, 0.08), (0.34, 0.12), (0.5, 0.42), (0.56, 0.72), (0.555, 0.75), (0.53, 0.745), (0.49, 0.6), (0.47, 0.5)], ceramic(), parent=g)
    lathe([(0, 0.63), (0.44, 0.63), (0.505, 0.638)], material("Café", COFFEE, 0.08, coat=1.0), parent=g)
    lathe([(0.41, 0.634), (0.47, 0.642), (0.503, 0.64)], material("Crema", "#A8622F", 0.35), parent=g)
    tube([(0.5, 0, 0.62), (0.7, 0, 0.66), (0.84, 0, 0.5), (0.74, 0, 0.33), (0.45, 0, 0.3)], 0.055, ceramic(), parent=g)
    return g


def day_ring(data, parent, z, ring=1.34):
    """Os dias do ano em relevo: comprimento e altura crescem com as contribuições."""
    counts = [day["count"] for day in data["days"]]
    peak = max(1, *(count or 0 for count in counts))
    today = next(i for i, day in enumerate(data["days"]) if day["date"] == data["today"])
    step = 2 * math.pi / len(counts)
    items = []
    for i, count in enumerate(counts):
        level = math.sqrt((count or 0) / peak)
        # Ângulo zero sob a agulha. O disco gira no sentido horário: o que já tocou vai adiante.
        matrix = Matrix.Rotation(-(today - i) * step, 4, "Z") @ Matrix.Translation((ring, 0, 0))
        size = (0.05 + level * 0.66, ring * step * 0.56, 0.02 + level * 0.3) if count else (0.05, ring * step * 0.5, 0.016)
        color = rgb("#4A2A2A") if count is None else tone(0.25 + level * 0.75) if count else rgb("#9A7B62")
        items.append((matrix, size, color))
    return blades(items, vertex_glow(0.45), parent, (0, 0, z))


def tonearm(pivot, tip):
    """Braço em S. `pivot` e `tip` são pontos no espaço."""
    pivot, tip = Vector(pivot), Vector(tip)
    span = tip - pivot
    length, angle = span.to_2d().length, math.atan2(span.y, span.x)
    lathe([(0, 0), (0.25, 0), (0.25, 0.05), (0.23, 0.08), (0.16, 0.08), (0.16, 0.3), (0.13, 0.34), (0, 0.34)], brass(), pivot - Vector((0, 0, 0.42)))
    lathe([(0.18, 0.081), (0.2, 0.095), (0.22, 0.081)], steel(), pivot - Vector((0, 0, 0.42)))
    arm = group(pivot, (0, 0, angle))
    drop = span.z
    box((0.3, 0.22, 0.2), steel(0.2), (0, 0, -0.1), 0.03, parent=arm)
    disc(0.05, 0.03, brass(), (0, 0, 0.1), parent=arm)
    tube([(0.1, 0, 0), (length * 0.3, 0.02, drop * 0.05), (length * 0.55, -0.07, drop * 0.15), (length * 0.78, 0.0, drop * 0.3), (length - 0.36, 0.05, drop * 0.42)], 0.034, brass(0.16), parent=arm)
    tube([(-0.1, 0, 0), (-0.62, 0, 0)], 0.04, steel(), smooth=False, parent=arm)
    lathe([(0, 0), (0.12, 0), (0.14, 0.02), (0.14, 0.26), (0.12, 0.28), (0, 0.28)], steel(0.22), (-0.62, 0, 0), (0, math.pi / 2, 0), arm)
    for i in range(4):
        lathe([(0.141, 0), (0.146, 0.01), (0.141, 0.02)], rubber(), (-0.58 + i * 0.05, 0, 0), (0, math.pi / 2, 0), arm)
    head = group((length - 0.2, 0.03, drop * 0.55), (0, 0, -0.22), arm)
    box((0.44, 0.17, 0.04), brass(0.2), (0, 0, 0), 0.012, parent=head)
    box((0.26, 0.13, 0.13), lacquer(OXBLOOD), (0.05, 0, -0.13), 0.015, parent=head)
    tube([(0.18, 0.09, 0.02), (0.3, 0.16, 0.05), (0.33, 0.24, 0.09)], 0.012, brass(), parent=head)
    for x in (-0.08, 0.08):
        disc(0.022, 0.02, steel(), (x, 0, 0.04), parent=head)


def turntable(stage, data, center, needle=-24):
    """Toca-discos completo, com o disco do ano e a agulha no dia de hoje."""
    x, y, _ = center
    slab(4.36, 4.14, 0.36, 0.2, lacquer("#5A1820"), (x + 0.1, y, 0.06), 0.05)
    slab(4.4, 4.18, 0.06, 0.22, brass(0.3), (x + 0.1, y, 0.02), 0.01)
    top = 0.42
    # prato, com os pontos estroboscópicos na borda
    lathe([(0, 0), (1.97, 0), (2.0, 0.03), (2.0, 0.13), (1.97, 0.16), (1.9, 0.17), (0, 0.17)], steel(0.25), (x, y, top))
    dots = [(Matrix.Rotation(i * 2 * math.pi / 120, 4, "Z") @ Matrix.Translation((1.935, 0, 0)), (0.03, 0.045, 0.006), rgb(OXBLOOD)) for i in range(120)]
    blades(dots, vertex_glow(0.05), None, (x, y, top + 0.168))
    month = int(data["today"][5:7]) - 1
    surface = top + 0.17
    plate = group((x, y, surface), (0, 0, math.radians(needle)))
    record(1.84, (x, y, surface), BRASS, PRESSINGS[month], 0.74)
    day_ring(data, plate, 0.05)
    lathe([(0.72, 0), (0.735, 0.008), (0.75, 0)], brass(), (x, y, surface + 0.06))
    text(str(data["year"]), (x, y + 0.14, surface + 0.062), 56, ink(), "display", "middle")
    text("Lado A", (x, y - 0.42, surface + 0.062), 25, ink(), "bold", "middle")
    lathe([(0, 0.13), (0.03, 0.12), (0.045, 0.08), (0.045, 0)], steel(0.15), (x, y, surface + 0.06), segments=48)
    # agulha pousada no anel, sobre o dia de hoje
    angle = math.radians(needle)
    tip = (x + 1.34 * math.cos(angle), y + 1.34 * math.sin(angle), surface + 0.2)
    tonearm((x + 1.94, y + 1.24, top + 0.42), tip)
    # comandos
    px, py = x + 2.04, y - 1.3
    slab(0.2, 1.1, 0.02, 0.1, rubber(), (px, py, top), 0.005)
    for i in range(9):
        box((0.05 if i % 4 else 0.09, 0.012, 0.004), brass(), (px - 0.19, py - 0.44 + i * 0.11, top), 0)
    box((0.24, 0.12, 0.09), ceramic(), (px, py + 0.12, top + 0.02), 0.02)
    disc(0.17, 0.05, brass(), (x - 1.78, y - 1.78, top), 0.015)
    disc(0.12, 0.03, steel(0.2), (x - 1.78, y - 1.78, top + 0.05), 0.01)
    disc(0.035, 0.03, glow("#FF7A3C", 14), (x - 1.44, y - 1.88, top), 0.01)
    return {"today": tip, "led": (x - 1.44, y - 1.88, top + 0.03)}


# ── capa ──────────────────────────────────────────────────────────────────


def plug(location, angle, scale=1.0, parent=None):
    """Plugue P10 deitado, apontando para +X."""
    g = group(location, (0, 0, angle), parent, scale)
    turned = (0, math.pi / 2, 0)
    lathe([(0, 0), (0.08, 0), (0.1, 0.03), (0.1, 0.42), (0.075, 0.46), (0.075, 0.5), (0, 0.5)], steel(0.22), (0, 0, 0.1), turned, g)
    for i in range(7):
        lathe([(0.1, 0), (0.106, 0.012), (0.1, 0.024)], rubber(), (0.08 + i * 0.045, 0, 0.1), turned, g)
    lathe([(0, 0.5), (0.048, 0.5), (0.048, 0.98), (0.03, 1.0), (0.046, 1.04), (0.02, 1.14), (0, 1.15)], brass(0.16), (0, 0, 0.1), turned, g)
    for z in (0.72, 0.86):
        lathe([(0.0485, 0), (0.05, 0.004), (0.05, 0.02), (0.0485, 0.024)], rubber(), (z, 0, 0.1), turned, g)
    return g


def capa(data):
    stage = Stage(840, 440, tilt=20)
    table(stage)
    stage.evening()
    marks = turntable(stage, data, stage.at(588, 226))
    size = 326 / max(measure(word, 1, "display") * 100 for word in ("Agnes", "Millie"))
    letters = material("Letra", CREAM, 0.32, coat=0.6)
    for word, y in (("Agnes", 158), ("Millie", 306)):
        text(word, stage.at(30, y), size, letters, "display", depth=0.2, bevel=0.018)
    for line, y in (("Engenharia de", 364), ("Software Sênior", 400)):
        text(line, stage.at(34, y), 29, material("Letra de latão", BRASS, 0.4, coat=0.5), "bold", depth=0.03, bevel=0.003)
    cup(stage.at(318, 382), 2.5, scale=0.6)
    marks["steam"] = stage.at(318, 382) + Vector((0, 0, 0.45))
    stage.marks = {name: stage.pixel(point) for name, point in marks.items()}
    return stage


# ── rotação: o ano no visor de um amplificador ────────────────────────────

MONTHS = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"]


def integer(value):
    return f"{value:,}".replace(",", ".")


def decimal(value):
    return f"{value:.1f}".rstrip("0").rstrip(".").replace(".", ",")


def long_date(date):
    day = int(date[8:])
    return f"{day}{'º' if day == 1 else ''} de {MONTHS[int(date[5:7]) - 1]}"


def screw(location, turn):
    disc(0.075, 0.03, brass(0.3), location, 0.012)
    box((0.11, 0.018, 0.004), rubber(), Vector(location) + Vector((0, 0, 0.029)), 0, (0, 0, turn))


def window(stage, x, y, width, height):
    """Visor rebaixado com moldura de latão. Devolve a altura do fundo."""
    center = stage.at(x + width / 2, y + height / 2)
    stretch = 1 / math.cos(stage.tilt)
    slab(width / 100 + 0.1, height / 100 * stretch + 0.1, 0.05, 0.1, brass(0.22), center, 0.02)
    slab(width / 100, height / 100 * stretch, 0.012, 0.06, material("Visor", "#0B0607", 0.18, coat=1.0), center + Vector((0, 0, 0.045)), 0.004)
    return 0.058


def rotacao(data):
    rows = len(data["breakdown"])
    top = max(196, 44 + rows * 38)
    height = top + 268
    stage = Stage(840, height, tilt=10)
    stage.evening()
    box((9.2, height / 100 + 1, 0.2), walnut(), (0, 0, -0.3), 0)
    slab(8.12, (height - 28) / 100 / math.cos(stage.tilt), 0.12, 0.12, lacquer("#3A1319"), stage.at(420, height / 2, -0.12), 0.03)
    for x, y, turn in ((32, 32, 0.4), (808, 32, 1.1), (32, height - 32, 2.0), (808, height - 32, 0.1)):
        screw(stage.at(x, y), turn)

    total = integer(data["total"])
    size = min(104, 104 * 3.0 / measure(total, 104, "display"))
    z = window(stage, 54, 36, 330, 104)
    text(total, stage.at(219, 88 + size * 0.36, z), size, glow("#FF9A2E", 1.5), "display", "middle", 0.03)
    text(f"contribuições em {data['year']}", stage.at(54, 177), 28, ink(CREAM), "bold")
    text(f"até {long_date(data['today'])}", stage.at(54, 208), 26, ink(MUTED))
    for i, item in enumerate(data["breakdown"]):
        y = 68 + i * 38
        text(item["label"], stage.at(436, y), 28, ink(MUTED))
        text(integer(item["value"]), stage.at(780, y), 28, ink(CREAM), "bold", "end")

    # analisador de espectro: uma coluna por semana, em segmentos de LED
    y0, tall = top + 32, 176
    z = window(stage, 44, y0, 752, tall)
    weeks = data["weeks"]
    peak = max(1, *(week or 0 for week in weeks))
    current = max(i for i, week in enumerate(weeks) if week is not None)
    pitch, half = 728 / len(weeks), 9
    lit, off = [], []
    for i, week in enumerate(weeks):
        level = round(half * math.sqrt((week or 0) / peak))
        for row in range(-half, half + 1):
            place = Matrix.Translation(stage.at(56 + (i + 0.5) * pitch, y0 + tall / 2 + row * 8.6, z))
            on = week is not None and abs(row) <= level and (week or row == 0)
            color = rgb("#FFF0CF") if i == current else tone(0.3 + 0.62 * abs(row) / half)
            (lit if on else off).append((place, (0.092, 0.058, 0.02 if on else 0.006), color if on else rgb("#2B1517" if week is not None else "#1C1011")))
    blades(lit, vertex_glow(0.9))
    blades(off, vertex_glow(0.12))
    for i, month in enumerate(MONTHS):
        now = i == int(data["today"][5:7]) - 1
        text(month[0].upper(), stage.at(56 + (i + 0.5) * 728 / 12, height - 26), 26, glow("#FF9A2E", 1.2) if now else ink(MUTED), "bold" if now else "text", "middle")
    return stage


# ── mesa de som: uma linguagem por canal ──────────────────────────────────


def knob(location, radius, turn, color=VINYL, parent=None):
    g = group(location, (0, 0, turn), parent)
    lathe([(0, 0), (radius * 1.25, 0), (radius * 1.2, 0.02), (radius, 0.03), (radius * 0.92, 0.2), (radius * 0.84, 0.22), (0, 0.22)], material("Botão", color, 0.35, coat=0.4), parent=g)
    disc(radius * 0.7, 0.012, brass(0.25), (0, 0, 0.215), parent=g)
    box((0.03, radius * 0.6, 0.008), ink(WINE), (0, radius * 0.4, 0.225), 0, parent=g)


def mesa(data):
    stage = Stage(840, 400, tilt=26)
    stage.evening()
    table(stage)
    flat = math.cos(stage.tilt)
    slab(8.0, 3.7 / flat, 0.2, 0.08, lacquer("#33141A"), stage.at(420, 204), 0.03)
    for x in (24, 816):
        slab(0.26, 3.86 / flat, 0.42, 0.08, walnut(), stage.at(x, 204), 0.05)
    z = 0.2
    languages = data["languages"]
    channel = 744 / max(1, len(languages))
    peak = languages[0]["share"] if languages else 1
    top, travel = 142, 150
    for i, language in enumerate(languages):
        x = 48 + channel * (i + 0.5)
        level = language["share"] / peak
        if i:
            box((0.012, 3.3 / flat, 0.006), brass(0.3), stage.at(x - channel / 2, 204, z), 0)
        # visor da porcentagem e botão de ganho
        slab(1.02, 0.6 / flat, 0.03, 0.05, brass(0.25), stage.at(x - 18, 68, z), 0.01)
        slab(0.96, 0.54 / flat, 0.036, 0.04, material("Visor", "#0B0607", 0.18, coat=1.0), stage.at(x - 18, 68, z), 0.004)
        text(f"{language['share'] * 100:.0f}%", stage.at(x - 18, 83, z + 0.037), 42, glow("#FF9A2E", 1.5), "display", "middle", 0.012)
        knob(stage.at(x + 52, 76, z), 0.12, 2.2 - 4.4 * level)
        # trilho, escala e medidor de nível
        slab(0.11, travel / 100 / flat + 0.26, 0.008, 0.05, rubber("#070405"), stage.at(x, top + travel / 2, z), 0.002)
        for n in range(11):
            wide = 0.2 if n % 5 == 0 else 0.11
            box((wide, 0.016, 0.004), ink(MUTED), stage.at(x - 34, top + n * travel / 10, z), 0)
        steps = 14
        leds = [
            (Matrix.Translation(stage.at(x + 38, top + travel * (1 - (n + 0.5) / steps), z)), (0.15, 0.075, 0.03 if on else 0.01), tone(0.3 + 0.6 * n / steps) if on else rgb("#2B1517"))
            for n in range(steps)
            for on in [n < max(1, round(level * steps))]
        ]
        blades(leds, vertex_glow(0.9))
        cap = group(stage.at(x, top + travel * (1 - level), z))
        slab(0.46, 0.3, 0.2, 0.05, ceramic(), (0, 0, 0.03), 0.045, parent=cap)
        box((0.46, 0.03, 0.02), lacquer(OXBLOOD), (0, 0, 0.222), 0.003, parent=cap)
        for offset in (-0.09, -0.06, 0.06, 0.09):
            box((0.4, 0.008, 0.012), ink(MUTED), (0, offset, 0.225), 0, parent=cap)
        # fita crepe escrita à mão pelo técnico de som
        strip = group(stage.at(x, 350, z), (0, 0, (-1) ** i * 0.012))
        box((channel / 100 - 0.12, 0.38, 0.008), paper("#EBD9B4"), (0, 0, 0), 0, parent=strip)
        size = min(26, 26 * (channel / 100 - 0.22) / measure(language["name"], 26, "bold"))
        text(language["name"], (0, -0.09, 0.009), size, ink(), "bold", "middle", parent=strip)
    return stage


# ── faixas bônus: recordes do ano em compactos ────────────────────────────


def bonus(data):
    stage = Stage(840, 330, tilt=14)
    stage.evening()
    table(stage)
    facts = [
        (integer(data["activeDays"]), "dias ativos", COPPER, CREAM),
        (integer(data["longest"]), "dias seguidos", BRASS, OXBLOOD),
        (integer(data["best"]["count"]), "no melhor dia", CREAM, BRASS),
        (decimal(data["weekly"]), "por semana", "#8C2B33", CREAM),
    ]
    pressing = PRESSINGS[int(data["today"][5:7]) - 1]
    for i, (value, caption, sleeve, label) in enumerate(facts):
        g = group(stage.at(117 + i * 202, 176), (0, 0, (0.03, -0.022, 0.018, -0.03)[i]))
        side = 1.93
        lathe([(0.52, 0.0), (0.52, 0.02), (0.55, 0.026), (0.58, 0.02)], paper(sleeve), (0, -0.02, 0.05), parent=g)
        record(0.9, (0, 0.36, 0.0), label, pressing, 0.46, g)
        # capa de papel com janela redonda, deixando ver o selo
        square_ring(side, 2.2, 0.53, 0.03, paper(sleeve), (0, -0.12, 0.062), g, (0, 0.12))
        disc(0.5, 0.004, vinyl(pressing), (0, 0, 0.056), parent=g)
        disc(0.44, 0.006, paper(label), (0, 0, 0.058), parent=g)
        size = min(56, 56 * 0.76 / measure(value, 56, "display"))
        dark = label in (OXBLOOD,)
        text(value, (0, -size * 0.0035, 0.066), size, ink(CREAM if dark else WINE), "display", "middle", 0.01, parent=g)
        text(caption, (0, -1.0, 0.093), 26.5, ink(CREAM if sleeve == "#8C2B33" else WINE), "bold", "middle", parent=g)
    return stage


def square_ring(width, depth, hole, height, mat, location, parent, center=(0, 0)):
    """Folha retangular com um furo redondo."""
    curve = bpy.data.curves.new("Folha", "CURVE")
    curve.dimensions, curve.fill_mode, curve.extrude, curve.bevel_depth = "2D", "BOTH", height / 2, 0.006
    outline = curve.splines.new("POLY")
    outline.points.add(3)
    for point, (x, y) in zip(outline.points, ((-1, -1), (1, -1), (1, 1), (-1, 1))):
        point.co = (x * width / 2, y * depth / 2, 0, 1)
    circle = curve.splines.new("POLY")
    circle.points.add(95)
    for i, point in enumerate(circle.points):
        a = -2 * math.pi * i / 96
        point.co = (center[0] + hole * math.cos(a), center[1] + hole * math.sin(a), 0, 1)
    outline.use_cyclic_u = circle.use_cyclic_u = True
    return add("Folha", curve, mat, location, parent=parent)


# ── projetos: LPs saindo da capa ──────────────────────────────────────────


def art_eventflow(g):
    """Sequenciador de bateria: cada evento é um passo aceso."""
    slab(3.4, 1.5, 0.1, 0.08, lacquer("#33141A"), (0, 0.68, 0.06), 0.02, parent=g)
    active = {0, 4, 7, 10, 13, 18, 22, 25, 29}
    for i in range(32):
        x, y = -1.47 + (i % 8) * 0.42, 1.2 - (i // 8) * 0.345
        color = "#FF3A14" if i == 18 else "#FF9A2E"
        slab(0.34, 0.27, 0.07, 0.05, glow(color, 1.1) if i in active else rubber("#4A2A2A"), (x, y, 0.16), 0.02, parent=g)


def art_apex(g):
    """Medidores de nível: uma barra por verificação, com uma falha."""
    slab(3.4, 1.5, 0.05, 0.08, material("Visor", "#0B0607", 0.18, coat=1.0), (0, 0.68, 0.06), 0.02, parent=g)
    segments = []
    for i in range(26):
        down = i == 18
        level = 2 if down else round(9 + 3 * math.sin(i * 0.9) * math.cos(i * 0.37))
        for n in range(12):
            on = n < level
            color = rgb("#FF4A2A") if down and on else tone(0.35 + 0.6 * n / 12) if on else rgb("#2B1517")
            segments.append((Matrix.Translation((-1.53 + i * 0.1224, 0.06 + n * 0.112, 0.11)), (0.086, 0.076, 0.03 if on else 0.008), color))
    blades(segments, vertex_glow(0.9), g)


def art_snapshot(g):
    """Código lido como partitura, sob uma lupa."""
    for i in range(5):
        tube([(-1.75, 0.3 + i * 0.2, 0.07), (1.75, 0.3 + i * 0.2, 0.07)], 0.009, copper(), smooth=False, parent=g)

    def note(x, step, mat):
        y = 0.2 + step * 0.1
        head = group((x, y, 0.06), (0, 0, 0.35), g)
        head.scale = (1.25, 0.9, 1)
        lathe([(0, 0), (0.09, 0), (0.105, 0.04), (0.08, 0.08), (0, 0.1)], mat, parent=head)
        box((0.03, 0.56, 0.05), mat, (x + 0.1, y + 0.3, 0.07), 0.008, parent=g)
        return x + 0.1, y + 0.58

    dark = lacquer("#3A1319")
    for (x1, s1), (x2, s2) in (((-1.4, 1), (-0.95, 2)), ((0.35, 2), (0.8, 3))):
        a, b = note(x1, s1, dark), note(x2, s2, dark)
        length, turn = math.dist(a, b) + 0.03, math.atan2(b[1] - a[1], b[0] - a[0])
        box((length, 0.1, 0.06), dark, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 0.03, 0.07), 0.008, (0, 0, turn), g)
    note(-0.35, 4, lacquer(COPPER))
    note(1.4, 1, dark)
    lens = group((-0.32, 0.72, 0.2), (0, 0, -0.7), g)
    lathe([(0.5, 0), (0.57, 0), (0.58, 0.05), (0.57, 0.1), (0.5, 0.1), (0.5, 0)], brass(), parent=lens)
    lathe([(0, 0.03), (0.3, 0.035), (0.5, 0.05), (0.3, 0.075), (0, 0.085)], material("Lente", "#FFE9C8", 0.05, coat=1.0, Alpha=0.16), parent=lens)
    tube([(0.57, 0, 0.05), (0.72, 0, 0.05)], 0.05, brass(), smooth=False, parent=lens)
    tube([(0.7, 0, 0.05), (1.25, 0, 0.05)], 0.075, lacquer(OXBLOOD), smooth=False, parent=lens)


def art_audyn(g):
    """Biblioteca de discos."""
    for i, (x, label) in enumerate(((1.12, COPPER), (0.0, CREAM), (-1.12, BRASS))):
        record(0.74, (x, 0.68, 0.06 + i * 0.05), label, VINYL, 0.28, g)
        disc(0.025, 0.01, ink(), (x, 0.68, 0.122 + i * 0.05), parent=g)


PROJECTS = {
    "eventflow": ("EventFlow", ["Gestão de eventos com autenticação e", "permissões por papel de acesso."], "NestJS, React, TypeScript, MySQL, Docker", BRASS, WINE, OXBLOOD, art_eventflow),
    "apex-monitor": ("Apex Monitor", ["Monitoramento da saúde de APIs em", "microsserviços independentes."], "Node.js, TypeScript, Express, MySQL, Docker", "#33141A", CREAM, COPPER, art_apex),
    "developer-snapshot": ("Developer Snapshot", ["Análise qualitativa de perfis do GitHub", "a partir do código público."], "Python, FastAPI, React, TypeScript, Docker", CREAM, WINE, BRASS, art_snapshot),
    "audyn": ("Audyn 2.0", ["Player de música para desktop, com", "biblioteca local e playlists."], "Rust, Tauri, React, TypeScript, SQLite", OXBLOOD, CREAM, CREAM, art_audyn),
}


def project(name):
    def build(_data):
        title, summary, tools, ground, color, label, art = PROJECTS[name]
        stage = Stage(408, 360, tilt=12)
        table(stage)
        stage.evening(0.8)
        record(1.62, stage.at(204, 178), label, VINYL, 0.6)
        g = group(stage.at(204, 204, 0.07))
        box((3.84, 3.1, 0.06), paper(ground), (0, -0.0, 0.0), 0.012, parent=g)
        art(g)
        text(title, (-1.76, -0.54, 0.061), 42, ink(color), "display", parent=g, depth=0.01)
        for i, line in enumerate(summary):
            text(line, (-1.75, -0.81 - i * 0.215, 0.061), 17.5, ink(color), parent=g)
        text(tools, (-1.75, -1.36, 0.061), 15.5, ink(color), "bold", parent=g)
        return stage

    return build


# ── quem está tocando: encarte e credencial ───────────────────────────────


def wrap(content, size, width, style="text"):
    """Quebra o texto em linhas de até `width` unidades."""
    lines = [""]
    for word in content.split():
        longer = f"{lines[-1]} {word}".strip()
        if lines[-1] and measure(longer, size, style) > width:
            lines.append(word)
        else:
            lines[-1] = longer
    return lines


def encarte(_data):
    """Folha do encarte, com o texto de apresentação e a marca da xícara."""
    stage = Stage(408, 360, tilt=12)
    table(stage)
    stage.evening(0.8)
    g = group(stage.at(204, 182), (0, 0, 0.012))
    box((3.74, 3.34, 0.012), paper("#D9C39A"), (0.05, -0.04, 0), 0, (0, 0, -0.03), g)
    box((3.74, 3.34, 0.02), paper(CREAM), (0, 0, 0.014), 0.004, parent=g)
    stain = material("Marca de café", "#C99B6B", 0.8)
    for radius, width in ((0.36, 0.02), (0.33, 0.007)):
        lathe([(radius, 0), (radius, 0.0015), (radius + width, 0.0015), (radius + width, 0)], stain, (1.4, -1.2, 0.034), parent=g)
    y = 1.17
    for line in ("Software que continua", "simples depois de crescer"):
        text(line, (-1.66, y, 0.035), 37, ink("#8C2B33"), "display", parent=g, depth=0.008)
        y -= 0.37
    y -= 0.04
    for paragraph, width in (
        ("Arquitetura de sistemas distribuídos, contratos bem definidos entre módulos e confiabilidade sob carga.", 3.36),
        ("Boa parte desse trabalho é silenciosa: remover o que não precisa existir antes que a complexidade vire dívida.", 3.36),
        ("Entre uma entrega e outra, café quente e um disco girando.", 2.6),
    ):
        for line in wrap(paragraph, 18, width):
            text(line, (-1.65, y, 0.035), 18, ink(), parent=g)
            y -= 0.235
        y -= 0.09
    return stage


def credencial(_data):
    """Credencial de turnê, pendurada no cordão."""
    stage = Stage(408, 360, tilt=12)
    table(stage)
    stage.evening(0.8)
    g = group(stage.at(204, 206), (0, 0, -0.02))
    for side in (-1, 1):
        # as duas pontas do cordão se encontram no mosquetão
        strap = group((side * 0.42, 1.92, 0.05 + 0.02 * side), (0, 0, -side * 0.75), g)
        box((0.2, 1.5, 0.02), material("Cordão", COPPER, 0.75, bump=(70, 0.4)), (0, 0, 0), 0.004, parent=strap)
    slab(3.6, 2.76, 0.05, 0.16, brass(0.25), (0, 0, 0), 0.015, parent=g)
    slab(3.54, 2.7, 0.07, 0.14, lacquer(OXBLOOD), (0, 0, 0), 0.015, parent=g)
    slab(0.62, 0.13, 0.006, 0.06, rubber(), (0, 1.17, 0.068), 0, parent=g)
    slab(0.2, 0.42, 0.05, 0.05, steel(0.2), (0, 1.32, 0.07), 0.015, parent=g)
    letters = material("Letra", CREAM, 0.32, coat=0.6)
    size = 3.1 / measure("Disponível", 1, "display")
    text("Disponível", (0, 0.24, 0.07), size, letters, "display", "middle", 0.03, 0.004, parent=g)
    text("para novos projetos", (0, -0.2, 0.07), 32, material("Letra de latão", BRASS, 0.4, coat=0.5), "bold", "middle", 0.012, parent=g)
    slab(3.3, 0.76, 0.008, 0.06, paper(CREAM), (0, -0.84, 0.07), 0.002, parent=g)
    for i, line in enumerate(("A partir do Brasil, em", "português, inglês e espanhol")):
        text(line, (0, -0.77 - i * 0.26, 0.08), 21, ink(), "bold" if i else "text", "middle", parent=g)
    return stage


# ── ferramentas: pedais de efeito ligados em série ────────────────────────

# Título, linhas de ferramentas, cor do pedal, cor da tinta, marcas do botão e quantas estão acesas.
# Nos níveis, o botão mostra a intensidade. Nas listas, há uma marca por item.
PEDALS = {
    "linguagens": ("Linguagens", ["Python, Java,", "TypeScript, JavaScript,", "Go, C#, PHP e Kotlin"], BRASS, WINE, 8, 8),
    "especialista": ("Nível especialista", ["React, Node.js, Docker,", "Python, PostgreSQL,", "APIs REST e Tailwind"], OXBLOOD, CREAM, 11, 11),
    "avancado": ("Nível avançado", ["AWS, TensorFlow,", "MongoDB, GraphQL", "e Figma"], COPPER, WINE, 11, 8),
    "dia-a-dia": ("No dia a dia", ["Git, GitHub, GitLab,", "Jira e VS Code"], CREAM, WINE, 5, 5),
}


def pedal(name):
    def build(_data):
        title, tools, body, color, marks, lit = PEDALS[name]
        stage = Stage(408, 236, tilt=14)
        table(stage)
        stage.evening(0.8)
        g = group(stage.at(204, 120))
        # o cabo sai na mesma altura dos dois lados e continua no pedal vizinho
        for side in (-1, 1):
            tube([(side * 1.7, 0.1, 0.17), (side * 2.6, 0.1, 0.17)], 0.05, rubber("#1A1113"), smooth=False, parent=g)
            lathe([(0, 0), (0.085, 0), (0.085, 0.2), (0.06, 0.24), (0, 0.24)], steel(0.22), (side * 1.68, 0.1, 0.17), (0, side * math.pi / 2, 0), g)
        slab(3.46, 2.04, 0.34, 0.14, lacquer(body), (0, 0, 0), 0.05, parent=g)
        top = 0.34
        text(title, (-1.52, 0.45, top), 37, ink(color), "display", parent=g, depth=0.012)
        for i, line in enumerate(tools):
            text(line, (-1.51, 0.04 - i * 0.29, top), 20, ink(color), "bold", parent=g)
        # botão com escala luminosa: da esquerda embaixo à direita embaixo
        x, y = 1.2, 0.44
        disc(0.4, 0.012, material("Visor", "#0B0607", 0.18, coat=1.0), (x, y, top), 0.004, parent=g)
        start, sweep = math.radians(225), math.radians(270)
        angles = [start - sweep * i / (marks - 1) for i in range(marks)]
        dots = [
            (Matrix.Rotation(angle, 4, "Z") @ Matrix.Translation((0.325, 0, 0)), (0.07, 0.042, 0.018), tone(0.35 + 0.6 * i / marks) if i < lit else rgb("#3A1B1D"))
            for i, angle in enumerate(angles)
        ]
        blades(dots, vertex_glow(0.9), g, (x, y, top + 0.012))
        knob((x, y, top + 0.012), 0.17, angles[lit - 1] - math.pi / 2, parent=g)
        # chave de pé
        lathe([(0, 0), (0.24, 0), (0.24, 0.03), (0.2, 0.045), (0, 0.045)], steel(0.25), (x, -0.52, top), parent=g, segments=6, smooth=20)
        lathe([(0, 0), (0.15, 0), (0.15, 0.12), (0.12, 0.16), (0, 0.17)], steel(0.16), (x, -0.52, top + 0.04), parent=g)
        disc(0.035, 0.03, glow("#FF7A3C", 14), (x - 0.38, -0.52, top), 0.01, parent=g)
        return stage

    return build


# ── instrumentos das áreas ────────────────────────────────────────────────


def base(stage):
    """Praticável redondo de nogueira. A margem à direita separa a imagem do texto."""
    g = group(stage.at(56, 58))
    disc(0.52, 0.06, brass(0.25), parent=g, bevel=0.015)
    disc(0.49, 0.07, walnut(), parent=g, bevel=0.01)
    return group((0, 0, 0.07), parent=g)


def keys(count, width, depth, parent, y=0.0, z=0.0):
    step = width / count
    for i in range(count):
        box((step * 0.92, depth, 0.05), ceramic(), (-width / 2 + (i + 0.5) * step, y, z), 0.006, parent=parent)
        if i % 7 in (0, 1, 3, 4, 5) and i < count - 1:
            box((step * 0.55, depth * 0.6, 0.05), rubber(), (-width / 2 + (i + 1) * step, y + depth * 0.2, z + 0.045), 0.006, parent=parent)


def teclado(g):
    tilt = group((0, 0, 0), (0, 0, 0.25), g)
    slab(0.86, 0.46, 0.09, 0.03, lacquer(OXBLOOD), bevel=0.012, parent=tilt)
    keys(8, 0.78, 0.26, tilt, -0.07, 0.08)
    for i in range(4):
        disc(0.028, 0.04, brass(), (-0.3 + i * 0.11, 0.15, 0.09), parent=tilt)
    box((0.22, 0.07, 0.006), glow("#FF9A2E", 1.2), (0.25, 0.15, 0.09), 0, parent=tilt)


def drum(g, location, radius, height, color):
    d = group(location, parent=g)
    lathe([(0, 0), (radius, 0), (radius, height), (0, height)], lacquer(color), parent=d)
    disc(radius * 0.96, 0.012, ceramic(), (0, 0, height), parent=d)
    for z in (0, height - 0.025):
        lathe([(radius, z), (radius + 0.014, z), (radius + 0.014, z + 0.035), (radius, z + 0.035)], brass(), parent=d)


def bateria(g):
    drum(g, (0, -0.06, 0), 0.17, 0.2, OXBLOOD)
    drum(g, (-0.15, 0.2, 0.1), 0.105, 0.13, COPPER)
    drum(g, (0.12, 0.22, 0.1), 0.105, 0.13, COPPER)
    drum(g, (0.31, -0.06, 0.02), 0.12, 0.17, COPPER)
    drum(g, (-0.3, -0.1, 0.05), 0.11, 0.08, CREAM)
    for x, y, r in ((-0.36, 0.14, 0.13), (0.35, 0.22, 0.14)):
        tube([(x, y, 0), (x, y, 0.36)], 0.009, steel(), smooth=False, parent=g)
        lathe([(0, 0.035), (0.03, 0.035), (0.04, 0.012), (r, 0), (r, 0.004), (0.04, 0.017), (0, 0.04)], brass(0.2), (x, y, 0.34), (0.12, 0.1, 0), g)


def sintetizador(g):
    tilt = group((0, 0, 0), (0, 0, -0.2), g)
    slab(0.84, 0.62, 0.1, 0.03, lacquer("#33141A"), bevel=0.012, parent=tilt)
    for x in (-0.43, 0.43):
        box((0.04, 0.64, 0.14), walnut(), (x, 0, 0), 0.01, parent=tilt)
    slab(0.5, 0.2, 0.012, 0.02, material("Visor", "#0B0607", 0.18, coat=1.0), (-0.12, 0.17, 0.1), 0.003, parent=tilt)
    tube([(-0.34 + i * 0.022, 0.17 + 0.065 * math.sin(i * 0.63), 0.118) for i in range(21)], 0.009, glow("#FF9A2E", 1.8), parent=tilt)
    for i, color in enumerate((CREAM, COPPER, CREAM, BRASS)):
        lathe([(0, 0), (0.045, 0), (0.038, 0.06), (0, 0.06)], lacquer(color), (-0.3 + i * 0.13, -0.02, 0.1), parent=tilt)
    for i in range(2):
        lathe([(0, 0), (0.055, 0), (0.046, 0.07), (0, 0.07)], steel(), (0.27, 0.2 - i * 0.17, 0.1), parent=tilt)
    keys(9, 0.76, 0.17, tilt, -0.19, 0.09)


def acervo(g):
    crate = group((0, -0.08, 0), (0, 0, 0.3), g, 0.82)
    for x, y, w, d in ((0, -0.27, 0.7, 0.03), (0, 0.27, 0.7, 0.03), (-0.34, 0, 0.03, 0.56), (0.34, 0, 0.03, 0.56)):
        for z in (0.0, 0.11):
            box((w, d, 0.09), material("Pinho", "#B9793F", 0.6, bump=(24, 0.3)), (x, y, z), 0.006, parent=crate)
    colors = [BRASS, OXBLOOD, CREAM, COPPER, "#33141A", BRASS, CREAM, OXBLOOD, COPPER, CREAM, "#33141A", BRASS]
    for i, color in enumerate(colors):
        box((0.58, 0.022, 0.4 + 0.02 * (i % 3)), paper(color), (0.01 * (-1) ** i, -0.22 + i * 0.04, 0.02), 0.002, (-0.16, 0, 0), crate)


def plugue(g):
    plug((-0.2, -0.2, 0.0), 0.75, 0.62, g)
    tube([(-0.2, -0.2, 0.06), (-0.33, -0.33, 0.05), (-0.36, -0.1, 0.04), (-0.2, 0.18, 0.04), (-0.3, 0.32, 0.04), (-0.05, 0.38, 0.04), (0.06, 0.2, 0.04)], 0.03, rubber(COPPER), parent=g)


def fones(g, scale=1.0):
    h = group((0, -0.02, 0), (0, 0, 0.35), g, scale)
    arc = [(0.31 * math.cos(a), 0.31 * math.sin(a) + 0.04, 0.09) for a in (math.radians(-8 + i * 196 / 12) for i in range(13))]
    tube(arc, 0.034, material("Couro", "#4A2017", 0.55, bump=(60, 0.4)), parent=h)
    tube([(x * 1.13, (y - 0.04) * 1.13 + 0.04, z) for x, y, z in arc], 0.01, brass(), parent=h)
    for side in (-1, 1):
        ear = group((side * 0.3, -0.1, 0.1), (0, side * math.pi / 2, 0), h)
        lathe([(0, -0.09), (0.11, -0.09), (0.15, -0.06), (0.15, 0.0), (0, 0.0)], material("Couro", "#4A2017", 0.55, bump=(60, 0.4)), parent=ear)
        lathe([(0, 0), (0.155, 0), (0.15, 0.05), (0.1, 0.075), (0, 0.08)], lacquer(COPPER), parent=ear)
        lathe([(0, 0.08), (0.06, 0.08), (0.055, 0.092), (0, 0.092)], brass(), parent=ear)
    return h


def instrument(model):
    def build(_data):
        stage = Stage(132, 116, tilt=38, transparent=True)
        stage.evening(0.42, 1.25)
        model(base(stage))
        return stage

    return build


# ── placas de título, botões e encerramento ───────────────────────────────

TRACKS = {"A1": "Quem está tocando", "A2": "As gravações", "A3": "O repertório", "B1": "Os instrumentos", "B2": "Rotação", "B3": "Faixas bônus"}


def plate(width, height, radius):
    stage = Stage(width, height, tilt=8, transparent=True)
    stage.evening(0.9, 1.1)
    center = stage.at(width / 2, height / 2)
    slab((width - 6) / 100, (height - 6) / 100, 0.07, radius, brass(0.25), center, 0.015)
    slab((width - 11) / 100, (height - 11) / 100, 0.1, radius - 0.025, lacquer("#4A151D"), center, 0.02)
    return stage


def track(position, label):
    def build(_data):
        stage = plate(math.ceil(measure(label, 40, "display") * 100) + 104, 68, 0.12)
        record(0.255, stage.at(39, 34, 0.1), BRASS, VINYL, 0.185)
        text(position, stage.at(39, 40.5, 0.163), 18.5, ink(), "bold", "middle")
        text(label, stage.at(76, 48, 0.1), 40, material("Letra", CREAM, 0.32, coat=0.6), "display", depth=0.03, bevel=0.003)
        return stage

    return build


def selector(position, label):
    """Índice: tecla de jukebox com a etiqueta de papel da faixa. Latão no lado A, cobre no lado B."""

    def build(_data):
        width, height = 276, 60
        stage = Stage(width, height, tilt=14, transparent=True)
        stage.evening(0.9, 1.1)
        flat = math.cos(stage.tilt)
        center = stage.at(width / 2, height / 2 + 1)
        slab(2.68, 0.5 / flat, 0.08, 0.09, brass(0.22), center, 0.02)
        slab(2.62, 0.44 / flat, 0.1, 0.07, lacquer("#2A0E13"), center, 0.015)
        # etiqueta de papel, presa sob um filete em cima e outro embaixo
        card = stage.at(164, height / 2 + 1, 0.1)
        box((2.06, 0.37 / flat, 0.008), paper(CREAM), card, 0)
        for side in (-1, 1):
            box((2.06, 0.022, 0.003), ink("#8C2B33"), card + Vector((0, side * 0.15 / flat, 0.008)), 0)
        size = min(20, 20 * 1.88 / measure(label, 20, "bold"))
        text(label, stage.at(164, height / 2 + 7.5, 0.109), size, ink(), "bold", "middle")
        # tecla
        key = stage.at(34, height / 2 + 1, 0.1)
        side_a = position[0] == "A"
        slab(0.46, 0.38 / flat, 0.14, 0.09, material("Tecla", BRASS if side_a else COPPER, 0.3, coat=0.8), key, 0.045)
        text(position, stage.at(34, height / 2 + 7.5, 0.24), 20, ink(WINE), "bold", "middle", 0.008)
        return stage

    return build


def button(label, play):
    def build(_data):
        left = 54 if play else 30
        stage = plate(math.ceil(measure(label, 19, "bold") * 100) + left + 30, 54, 0.22)
        if play:
            x, y, z = stage.at(39, 27, 0.1)
            mesh = bpy.data.meshes.new("Play")
            mesh.from_pydata([(-0.06, -0.09, 0.012), (0.09, 0, 0.012), (-0.06, 0.09, 0.012)], [], [(0, 1, 2)])
            add("Play", mesh, glow("#FF9A2E", 1.5), (x, y, z))
        text(label, stage.at(left, 33.5, 0.1), 19, material("Letra", CREAM, 0.32, coat=0.6), "bold", depth=0.012)
        return stage

    return build


def encerramento(_data):
    stage = Stage(840, 270, tilt=22)
    table(stage)
    stage.evening()
    text("Fim do lado B", stage.at(34, 112), 84, material("Letra", CREAM, 0.32, coat=0.6), "display", depth=0.14, bevel=0.012)
    for i, line in enumerate(("O conhecimento compartilhado é o", "único bem que cresce ao ser distribuído.")):
        text(line, stage.at(36, 172 + i * 38), 27, material("Letra de latão", BRASS, 0.4, coat=0.5), "bold", depth=0.02, bevel=0.002)
    sleeve = group(stage.at(752, 96), (0, 0, -0.16))
    record(1.42, (-0.75, 0.1, 0), COPPER, VINYL, 0.5, sleeve)
    box((3.0, 3.0, 0.08), paper(OXBLOOD), (0.95, 0, 0.07), 0.012, parent=sleeve)
    for i, color in enumerate((COPPER, BRASS, CREAM)):
        tube([(-0.42 + i * 0.13, -1.5, 0.15), (-0.42 + i * 0.13, 1.5, 0.15)], 0.028, paper(color), smooth=False, parent=sleeve)
    cup(stage.at(722, 186, 0.06), 0.6, scale=0.95)
    stage.marks = {"steam": stage.pixel(stage.at(722, 186) + Vector((0, 0, 0.75)))}
    return stage


# Refeitas todos os dias, com os dados do ano vigente.
LIVE = {"capa": capa, "rotacao": rotacao, "mesa-de-som": mesa, "faixas-bonus": bonus}

# Só mudam quando a arte muda.
FIXED = {
    "encarte": encarte,
    "credencial": credencial,
    **{f"pedal-{name}": pedal(name) for name in PEDALS},
    **{f"disco-{name}": project(name) for name in PROJECTS},
    **{f"instrumento-{model.__name__}": instrument(model) for model in (teclado, bateria, sintetizador, acervo, plugue, fones)},
    **{f"faixa-{position.lower()}": track(position, label) for position, label in TRACKS.items()},
    **{f"indice-{position.lower()}": selector(position, label) for position, label in TRACKS.items()},
    "botao-portfolio": button("Visitar o portfólio", True),
    "botao-catalogo": button("Ver o catálogo completo", False),
    "encerramento": encerramento,
}
SCENES = {**LIVE, **FIXED}
