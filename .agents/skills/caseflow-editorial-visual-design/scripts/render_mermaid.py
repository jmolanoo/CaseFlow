#!/usr/bin/env python3
"""
Pipeline oficial y reutilizable de renderizado de diagramas Mermaid para CaseFlow AI.
Valida el estándar visual obligatorio (theme: neutral + Merriweather Variable),
genera SVG vectorial maestro y PNG HiDPI (3x) con recorte limpio y margen uniforme.
"""
import argparse
import os
import re
import subprocess
import sys
from pathlib import Path
from PIL import Image, ImageChops

SKILL_RES_DIR = Path(__file__).resolve().parent.parent / "resources"
PUPPETEER_CFG = SKILL_RES_DIR / "puppeteer.json"
CSS_FILE = SKILL_RES_DIR / "mermaid-neutral-merriweather.css"

REQUIRED_THEME_RE = re.compile(r"^\s*theme:\s*neutral\s*$", re.MULTILINE)
REQUIRED_FONT_RE = re.compile(r"fontFamily:\s*'''Merriweather Variable'',\s*serif'")


def validate_frontmatter(mmd_text: str, path: Path) -> None:
    if not mmd_text.lstrip().startswith("---"):
        raise ValueError(f"{path.name}: falta bloque YAML frontmatter obligatorio (--- config: ... ---)")
    parts = mmd_text.split("---", 2)
    if len(parts) < 3:
        raise ValueError(f"{path.name}: bloque YAML frontmatter mal cerrado")
    fm = parts[1]
    if not REQUIRED_THEME_RE.search(fm):
        raise ValueError(f"{path.name}: frontmatter debe incluir 'theme: neutral'")
    if not REQUIRED_FONT_RE.search(fm):
        raise ValueError(f"{path.name}: frontmatter debe incluir \"fontFamily: '''Merriweather Variable'', serif'\"")


def trim_and_pad_png(png_path: Path, pad: int = 28) -> tuple[int, int]:
    with Image.open(png_path) as im:
        rgb = im.convert("RGB")
        bg = Image.new("RGB", rgb.size, (255, 255, 255))
        diff = ImageChops.difference(rgb, bg)
        bbox = diff.getbbox()
        if bbox:
            cropped = rgb.crop(bbox)
        else:
            cropped = rgb
        w, h = cropped.size
        canvas = Image.new("RGB", (w + 2 * pad, h + 2 * pad), (255, 255, 255))
        canvas.paste(cropped, (pad, pad))
        canvas.save(png_path, format="PNG", dpi=(300, 300), optimize=True)
        return canvas.size


def render_one(mmd_path: Path, out_dir: Path, width: int = 1600, height: int = 1200, scale: int = 3) -> dict:
    text = mmd_path.read_text(encoding="utf-8")
    validate_frontmatter(text, mmd_path)
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = mmd_path.stem
    svg_out = out_dir / f"{stem}.svg"
    png_out = out_dir / f"{stem}.png"

    base_cmd = [
        "mmdc",
        "-i", str(mmd_path),
        "-p", str(PUPPETEER_CFG),
        "-C", str(CSS_FILE),
        "-b", "white",
        "-w", str(width),
        "-H", str(height),
    ]

    for target, extra in [(svg_out, []), (png_out, ["-s", str(scale)])]:
        cmd = base_cmd + ["-o", str(target)] + extra
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode != 0:
            raise RuntimeError(f"mmdc falló en {mmd_path.name} -> {target.name}:\n{res.stderr}\n{res.stdout}")
        if not target.exists() or target.stat().st_size < 200:
            raise RuntimeError(f"Archivo de salida inválido o vacío: {target}")

    svg_content = svg_out.read_text(encoding="utf-8", errors="ignore")
    if "Syntax error in text" in svg_content:
        raise RuntimeError(f"Error de sintaxis Mermaid detectado en SVG de {mmd_path.name}")

    w, h = trim_and_pad_png(png_out, pad=28)
    return {
        "source": str(mmd_path),
        "svg": str(svg_out),
        "png": str(png_out),
        "png_width": w,
        "png_height": h,
        "png_bytes": png_out.stat().st_size,
        "svg_bytes": svg_out.stat().st_size,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Renderizador oficial Mermaid (CaseFlow AI)")
    ap.add_argument("--input", "-i", required=True, help="Archivo .mmd o directorio con archivos .mmd")
    ap.add_argument("--out-dir", "-o", required=True, help="Directorio destino para SVG y PNG")
    ap.add_argument("--width", "-w", type=int, default=1600)
    ap.add_argument("--height", "-H", type=int, default=1200)
    ap.add_argument("--scale", "-s", type=int, default=3)
    args = ap.parse_args()

    inp = Path(args.input)
    out_dir = Path(args.out_dir)
    files = sorted(inp.glob("*.mmd")) if inp.is_dir() else [inp]
    if not files:
        print(f"No se encontraron archivos .mmd en {inp}", file=sys.stderr)
        return 1

    ok = 0
    for f in files:
        info = render_one(f, out_dir, width=args.width, height=args.height, scale=args.scale)
        print(f"OK {f.name} -> PNG {info['png_width']}x{info['png_height']} ({info['png_bytes']} B) | SVG ({info['svg_bytes']} B)")
        ok += 1
    print(f"TOTAL RENDERIZADOS: {ok}/{len(files)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
