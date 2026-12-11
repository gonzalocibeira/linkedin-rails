#!/usr/bin/env python3
"""Rebuild committed Rails SVGs and PNGs. PNG rendering needs rsvg-convert."""
import argparse
import html
import shutil
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PRIMARY, INK, PAPER, MUTED = "#F7350D", "#161614", "#FDF7EE", "#676159"
NAMES = ("start", "help", "set-schedule", "ideas", "draft-schedule", "draft", "asset",
         "review", "research", "update", "analyze", "post-schedule", "status")
SPANISH = {
    "Your knowledge. Your voice. Your approval.": "Tu experiencia. Tu voz. Tu aprobación.",
    "EDITORIAL SYSTEM": "SISTEMA EDITORIAL",
    "CREATE": "CREAR",
    "Text-only posts can skip assets": "Los posts de texto no necesitan recursos visuales",
    "Profile + exports": "Perfil + exportaciones",
    "Context + voice": "Contexto + voz",
    "Supported angles": "Ángulos con respaldo",
    "An approved backlog": "Ideas aprobadas",
    "One complete post": "Un post completo",
    "In your own voice": "Con tu propia voz",
    "Image · GIF · PDF": "Imagen · GIF · PDF",
    "Preview real exports": "Vista previa real",
    "Check the details": "Revisa los detalles",
    "Approve exact versions": "Aprueba cada versión",
    "Approve the batch": "Aprueba el lote",
    "Verify on LinkedIn": "Verifica en LinkedIn",
    "PLAN": "PLANIFICAR",
    "Cadence + content mix": "Frecuencia + enfoque",
    "Local times + timezone": "Horarios + zona horaria",
    "Choose the weeks": "Elige las semanas",
    "Get complete drafts": "Borradores completos",
    "Start with a plan.": "Empieza con un plan.",
    "Keep the final say.": "Tú tienes la última palabra.",
    "KNOWLEDGE FILE": "ARCHIVO DE CONTEXTO",
    "Sources + topics": "Fuentes + temas",
    "New facts + preferences": "Datos nuevos + preferencias",
    "Metrics + experiments": "Métricas + experimentos",
    "READ-ONLY": "SOLO LECTURA",
    "Skills + this map": "Guía + este mapa",
    "Calendar + next steps": "Calendario + próximos pasos",
    "SAVE": "GUARDAR",
    "Retain selected working material": "Conserva el material que elijas",
    "EDITORIAL": "REVISIÓN FINAL",
    "Approve final copy and assets": "Aprueba texto y recursos visuales",
    "SCHEDULE": "PROGRAMAR",
    "Authorize exact account and times": "Autoriza cuenta y horarios exactos",
}


def quote_mark(color=PRIMARY):
    """Clean Bézier contours of the approved quotation/rails concept (534 × 401)."""
    return f'''<g fill="{color}">
<path d="M1 400 219 51C239 19 260 0 284 0H431L340 157C316 187 301 221 301 253V342H426L397 401H211L299 234C290 221 276 217 251 219C256 188 282 153 319 125C280 123 244 138 214 160C181 191 163 225 163 259V400Z"/>
<path d="M458 126H534L429 335V248C429 228 416 216 402 216H376C380 182 403 155 431 134C439 128 448 126 458 126Z"/>
</g>'''


def lettering(color=INK):
    root = ET.parse(ROOT / "assets/brand-lettering.svg")
    paths = "".join(f'<path d="{node.attrib["d"]}"/>'
                    for node in root.iter("{http://www.w3.org/2000/svg}path"))
    return f'<g fill="{color}">{paths}</g>'


def lockup(foreground=INK, symbol=PRIMARY):
    return (f'<g transform="translate(24 40) scale(.356)">{quote_mark(symbol)}</g>'
            f'<g transform="translate(236 34)">{lettering(foreground)}</g>')


def icon(color=PRIMARY, background=PAPER):
    backdrop = f'<rect width="108" height="108" fill="{background}"/>' if background else ""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 108 108" width="108" height="108" role="img" aria-label="LinkedIn Rails">
{backdrop}<g transform="translate(8 19) scale(.172)">{quote_mark(color)}</g></svg>\n'''


def standalone_mark(color=PRIMARY):
    return icon(color, background=None)


def wordmark(dark=False, transparent=False):
    background, foreground = (INK, PAPER) if dark else (PAPER, INK)
    backdrop = "" if transparent else f'<rect width="528" height="216" fill="{background}"/>'
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 528 216" width="528" height="216" role="img" aria-label="LinkedIn Rails">
{backdrop}{lockup(foreground, PAPER if dark else PRIMARY)}</svg>\n'''


def workflow(language="en"):
    if language not in ("en", "es"):
        raise ValueError("Supported map languages: en, es")
    content = []
    def localize(value):
        if language == "en" or value in NAMES or value in ("LINKEDIN", "Rails", "li-rails-<username>.md") or value.isdigit():
            return value
        return SPANISH[value]
    def add(raw):
        content.append(raw)
    def text(x, y, value, size=20, weight=400, fill=INK, anchor="start", spacing=None):
        extra = f' letter-spacing="{spacing}"' if spacing is not None else ""
        add(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}"{extra}>{html.escape(localize(value))}</text>')
    def node(x, y, name, captions, color=PRIMARY):
        add(f'<circle cx="{x}" cy="{y}" r="15" fill="{PAPER}" stroke="{color}" stroke-width="6"/>')
        add(f'<circle cx="{x}" cy="{y}" r="4" fill="{color}"/>')
        text(x, y + 48, name, 23, 700, anchor="middle")
        for index, caption in enumerate(captions):
            text(x, y + 78 + 25 * index, caption, 18, fill=MUTED, anchor="middle")
    title = "LinkedIn Rails — agent-assisted editorial system" if language == "en" else "LinkedIn Rails — sistema editorial asistido por agentes"
    description = ("An editorial system combining agent skills, a portable knowledge workspace and a local Python helper. Railway map: start, ideas, draft, asset, review and post-schedule. Set-schedule and draft-schedule plan the calendar. Research, update and analyze feed the knowledge file. Help and status are read-only. Save, editorial and scheduling approvals are separate."
        if language == "en" else "Un sistema editorial que combina skills del agente, un espacio de conocimiento portátil y una herramienta local en Python. Mapa ferroviario: start, ideas, draft, asset, review y post-schedule. Set-schedule y draft-schedule planifican el calendario. Research, update y analyze alimentan el archivo de contexto. Help y status son de solo lectura. Guardar, aprobar la versión final y autorizar la programación son decisiones separadas.")
    add(f'<svg xmlns="http://www.w3.org/2000/svg" xml:lang="{language}" width="1680" height="1160" viewBox="0 0 1680 1160" role="img" aria-labelledby="title desc"><title id="title">{html.escape(title)}</title><desc id="desc">{html.escape(description)}</desc><rect width="1680" height="1160" fill="{PAPER}"/>')
    add(f'<g transform="translate(80 55) scale(.72)">{lockup()}</g>')
    add('<g font-family="Inter,Helvetica Neue,Arial,sans-serif">')
    text(96, 220, "Your knowledge. Your voice. Your approval.", 26, fill=MUTED)
    add(f'<rect x="1180" y="79" width="404" height="66" rx="33" fill="{INK}"/>')
    text(1382, 120, "EDITORIAL SYSTEM", 20, 650, PAPER, "middle", 1)
    text(96, 298, "CREATE", 16, 700, fill=PRIMARY, spacing=3)
    add(f'<path d="M160 365H1490" fill="none" stroke="{PRIMARY}" stroke-width="10" stroke-linecap="round"/>')
    add(f'<path d="M700 365V318Q700 300 720 300H1220Q1240 300 1240 318V365" fill="none" stroke="{PRIMARY}" stroke-width="3" stroke-dasharray="6 8"/>')
    text(970, 284, "Text-only posts can skip assets", 16, fill=MUTED, anchor="middle")
    node(160, 365, "start", ("Profile + exports", "Context + voice"))
    node(430, 365, "ideas", ("Supported angles", "An approved backlog"))
    node(700, 365, "draft", ("One complete post", "In your own voice"))
    node(970, 365, "asset", ("Image · GIF · PDF", "Preview real exports"))
    node(1240, 365, "review", ("Check the details", "Approve exact versions"), INK)
    node(1490, 365, "post-schedule", ("Approve the batch", "Verify on LinkedIn"))
    text(96, 548, "PLAN", 16, 700, fill=PRIMARY, spacing=3)
    add(f'<path d="M260 365V578Q260 600 282 600H790Q815 600 815 575V365" fill="none" stroke="{PRIMARY}" stroke-width="7" stroke-linecap="round"/>')
    node(430, 600, "set-schedule", ("Cadence + content mix", "Local times + timezone"))
    node(700, 600, "draft-schedule", ("Choose the weeks", "Get complete drafts"))
    text(1160, 592, "Start with a plan.", 27, 650)
    text(1160, 628, "Keep the final say.", 27, 650)
    add('<rect x="96" y="787" width="1000" height="202" rx="20" fill="#F0EAE1"/>')
    text(126, 827, "KNOWLEDGE FILE", 15, 700, INK, spacing=2)
    text(126, 860, "li-rails-<username>.md", 24, 650)
    add(f'<path d="M260 903H955" fill="none" stroke="{INK}" stroke-width="7" stroke-linecap="round"/>')
    for x, name, desc in ((285, "research", "Sources + topics"), (585, "update", "New facts + preferences"), (885, "analyze", "Metrics + experiments")):
        add(f'<circle cx="{x}" cy="903" r="11" fill="{PAPER}" stroke="{INK}" stroke-width="5"/>')
        text(x, 943, name, 22, 700, anchor="middle")
        text(x, 972, desc, 16, fill=MUTED, anchor="middle")
    add('<rect x="1120" y="787" width="464" height="202" rx="20" fill="#F0EAE1"/>')
    text(1150, 827, "READ-ONLY", 15, 700, MUTED, spacing=2)
    for x, name, desc in ((1230, "help", "Skills + this map"), (1460, "status", "Calendar + next steps")):
        add(f'<circle cx="{x}" cy="876" r="11" fill="{PAPER}" stroke="{MUTED}" stroke-width="5"/>')
        text(x, 920, name, 22, 700, anchor="middle")
        text(x, 954, desc, 16, fill=MUTED, anchor="middle")
    for x, num, name, desc in ((96, "01", "SAVE", "Retain selected working material"),
                               (625, "02", "EDITORIAL", "Approve final copy and assets"),
                               (1155, "03", "SCHEDULE", "Authorize exact account and times")):
        text(x, 1060, num, 20, 700, PRIMARY)
        text(x + 46, 1060, name, 19, 700, spacing=1)
        text(x, 1095, desc, 18, fill=MUTED)
    add('</g></svg>\n')
    return "\n".join(content)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--svg-only", action="store_true")
    args = parser.parse_args()
    root_assets = ROOT / "assets"
    root_assets.mkdir(exist_ok=True)
    (root_assets / "logo.svg").write_text(icon(), encoding="utf-8")
    (root_assets / "mark.svg").write_text(standalone_mark(), encoding="utf-8")
    (root_assets / "mark-mono.svg").write_text(standalone_mark(INK), encoding="utf-8")
    (root_assets / "wordmark.svg").write_text(wordmark(), encoding="utf-8")
    (root_assets / "wordmark-dark.svg").write_text(wordmark(dark=True), encoding="utf-8")
    (root_assets / "wordmark-transparent.svg").write_text(wordmark(transparent=True), encoding="utf-8")
    for name in NAMES:
        folder = ROOT / f"skills/li-rails-{name}/assets"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "icon.svg").write_text(standalone_mark(), encoding="utf-8")
    map_paths = []
    for language, filename in (("en", "rails-map.svg"), ("es", "rails-map-es.svg")):
        map_path = ROOT / "skills/li-rails-help/assets" / filename
        map_path.write_text(workflow(language), encoding="utf-8")
        map_paths.append(map_path)
    if not args.svg_only:
        renderer = shutil.which("rsvg-convert")
        if not renderer:
            raise SystemExit("Install librsvg/rsvg-convert to rebuild PNGs, or use --svg-only")
        exports = [(path, path.with_suffix(".png"), "1680") for path in map_paths]
        exports.extend((root_assets / f"{name}.svg", root_assets / f"{name}.png", width)
                       for name, width in (("logo", "512"), ("mark", "512"), ("mark-mono", "512"),
                                           ("wordmark", "1056"), ("wordmark-dark", "1056"), ("wordmark-transparent", "1056")))
        for src, target, width in exports:
            subprocess.run([renderer, "-w", width, "-o", str(target), str(src)], check=True)


if __name__ == "__main__":
    main()
