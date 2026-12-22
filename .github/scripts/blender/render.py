"""Renderiza as peças do README a partir do resumo gerado por build.mjs.

  Peças de dados, refeitas todos os dias pelo workflow:
    blender -b --factory-startup --python-exit-code 1 -P .github/scripts/blender/render.py -- dados.json

  Peças fixas, só quando a arte muda (de preferência em uma máquina com GPU):
    blender -b --factory-startup --python-exit-code 1 -P .github/scripts/blender/render.py -- dados.json --fixed --samples 256

  Outras opções: --only capa rotacao   --scale 50 (rascunho)   --force
"""
import argparse
import base64
import hashlib
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
from scenes import FIXED, LIVE  # noqa: E402

# Dados que cada peça usa. Se não mudaram, o render anterior continua valendo.
USES = {
    "capa": ["year", "today", "days"],
    "rotacao": ["year", "today", "total", "weeks", "breakdown"],
    "mesa-de-som": ["languages"],
    "faixas-bonus": ["month", "activeDays", "longest", "best", "weekly"],
}


def signature(name, data):
    source = b"".join((HERE / file).read_bytes().replace(b"\r\n", b"\n") for file in ("kit.py", "scenes.py", "render.py"))
    used = {key: data["today"][:7] if key == "month" else data[key] for key in USES[name]}
    return hashlib.sha256(source + json.dumps(used, sort_keys=True).encode()).hexdigest()


def living_cover(stage, image, target):
    """A capa em SVG: o render embutido e, por cima, vapor, LED e o brilho do dia de hoje."""
    (led_x, led_y), (day_x, day_y), (cup_x, cup_y) = (stage.marks[key] for key in ("led", "today", "steam"))
    encoded = base64.b64encode(image.read_bytes()).decode()
    # Gradientes em vez de feGaussianBlur: o filtro animado pesa em qualquer navegador.
    wisps = "".join(
        f'<ellipse class="s" style="animation-delay:{delay}s" cx="{cup_x + dx}" cy="{cup_y - 14}" rx="{rx}" ry="26" fill="url(#v)"/>'
        for dx, rx, delay in ((-9, 9, 0), (3, 11, -2.4), (12, 8, -4.6))
    )
    target.write_text(
        f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {stage.width} {stage.height}" width="{stage.width}" height="{stage.height}">
<style>
.s{{opacity:0}}
.l{{opacity:.35}}
.d{{opacity:.3}}
@media (prefers-reduced-motion:no-preference){{
.s{{animation:s 7s ease-in-out infinite}}
.l{{animation:l 2.4s ease-in-out infinite}}
.d{{animation:l 3.6s ease-in-out infinite}}
}}
@keyframes s{{0%{{opacity:0;transform:translate(0,10px)}}35%{{opacity:.42}}65%{{transform:translate(4px,-12px)}}100%{{opacity:0;transform:translate(-3px,-32px)}}}}
@keyframes l{{50%{{opacity:.9}}}}
</style>
<defs>
<clipPath id="c"><rect width="{stage.width}" height="{stage.height}" rx="8"/></clipPath>
<radialGradient id="v"><stop stop-color="#fff3e0" stop-opacity=".9"/><stop offset="1" stop-color="#fff3e0" stop-opacity="0"/></radialGradient>
<radialGradient id="r"><stop stop-color="#ff7a3c"/><stop offset="1" stop-color="#ff7a3c" stop-opacity="0"/></radialGradient>
<radialGradient id="g"><stop stop-color="#ffd9a0" stop-opacity=".8"/><stop offset="1" stop-color="#ffb45a" stop-opacity="0"/></radialGradient>
</defs>
<g clip-path="url(#c)">
<image width="{stage.width}" height="{stage.height}" href="data:image/webp;base64,{encoded}"/>
<circle class="l" cx="{led_x}" cy="{led_y}" r="15" fill="url(#r)"/>
<circle class="d" cx="{day_x}" cy="{day_y}" r="30" fill="url(#g)"/>
{wisps}
</g>
</svg>
""",
        encoding="utf-8",
        newline="\n",
    )
    image.unlink()


parser = argparse.ArgumentParser()
parser.add_argument("data", type=Path)
parser.add_argument("--fixed", action="store_true")
parser.add_argument("--only", nargs="+", default=[])
parser.add_argument("--samples", type=int, default=96)
parser.add_argument("--scale", type=int, default=100)
parser.add_argument("--force", action="store_true")
parser.add_argument("--output", type=Path, default=ROOT)
options = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :])

data = json.loads(options.data.read_text(encoding="utf-8"))
scenes, folder = (FIXED, "assets") if options.fixed else (LIVE, "profile")
if unknown := set(options.only) - set(scenes):
    parser.error(f"peças desconhecidas: {', '.join(sorted(unknown))}")
output = options.output.resolve() / folder
output.mkdir(parents=True, exist_ok=True)
ledger = output / "assinaturas.json"
done = json.loads(ledger.read_text()) if ledger.exists() else {}

for name in options.only or scenes:
    started = time.time()
    if not options.fixed:
        current = signature(name, data)
        target = output / ("capa.svg" if name == "capa" else f"{name}.webp")
        if not options.force and target.exists() and done.get(name) == current:
            print(f"[ok] {name}: sem mudanças", flush=True)
            continue
    stage = scenes[name](data)
    image = output / f"{name}.webp"
    stage.render(image, options.samples, options.scale)
    if name == "capa":
        living_cover(stage, image, target)
    if not options.fixed:
        # Gravada a cada peça: uma falha no meio não invalida o que já ficou pronto.
        done[name] = current
        ledger.write_text(json.dumps(done, indent=2, sort_keys=True) + "\n", newline="\n")
    print(f"[ok] {name}: {time.time() - started:.0f}s", flush=True)
