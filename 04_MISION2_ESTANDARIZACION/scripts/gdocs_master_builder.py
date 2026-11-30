#!/usr/bin/env python3
"""
Motor Maestro de Publicación Editorial Unificada para Google Docs de CaseFlow AI (Misión 2).
Aplica la Plantilla Maestra (Portada Unificada con logotipo CaseFlow + Control Documental +
Tipografía Calibri + Paleta Institucional PMO #1F497D/#365F91 + Tablas auto-ajustadas +
Inserción de diagramas Mermaid renderizados a PNG HiDPI 3x con código fuente .mmd en alt-text).
"""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

LOGO_PATH = Path("/home/molano/CaseFlow/04_MISION2_ESTANDARIZACION/02_PLANTILLA_MAESTRA/assets/CaseFlow_Logo_Cover.png")
NAVY = "#1F497D"
STEEL = "#365F91"
SLATE = "#334155"
BODY = "#222222"
MUTED = "#595959"
ZEBRA = "#F4F7FA"
CALLOUT_BG = "#F1F5F9"
BORDER = "#CBD5E1"
FONT = "Calibri"


def run_cmd(cmd: list[str], check: bool = True) -> subprocess.CompletedProcess:
    r = subprocess.run(cmd, capture_output=True, text=True)
    if check and r.returncode != 0:
        raise RuntimeError(f"Command failed ({r.returncode}): {' '.join(cmd)}\nSTDOUT: {r.stdout}\nSTDERR: {r.stderr}")
    return r


def build_cover_and_control_ops(spec: dict) -> list[dict]:
    """Genera las operaciones batch para Página 1 (Portada Unificada) y Página 2 (Control Documental)."""
    code = spec["code"]
    title = spec["title"]
    subtitle = spec.get("subtitle", "CaseFlow AI — Plataforma Inteligente Multi-Tenant de Mesas de Ayuda con Arquitectura BYOK")
    version = spec.get("version", "3.0")
    date_str = spec.get("date", "21 de noviembre de 2026")
    status = spec.get("status", "Aprobado — Estandarización Integral Misión 2")
    category = spec.get("category", "Documentación Técnica Oficial")
    v_rows = spec["version_history"]
    extra_meta = spec.get("extra_meta", [])

    ops = [
        # CRITICAL: Clear any inherited paragraph bullet on index 1 left over from previous doc before --replace-all inserts!
        {
            "op": "raw",
            "raw_request": {
                "deleteParagraphBullets": {
                    "range": {"startIndex": 1, "endIndex": 2}
                }
            },
        },
        # Force paged mode + unified Letter margins (top/bottom 58pt, left/right 58pt)
        {
            "op": "raw",
            "raw_request": {
                "updateDocumentStyle": {
                    "documentStyle": {
                        "documentFormat": {"documentMode": "PAGES"},
                        "pageSize": {
                            "width": {"magnitude": 612, "unit": "PT"},
                            "height": {"magnitude": 792, "unit": "PT"},
                        },
                        "marginTop": {"magnitude": 58, "unit": "PT"},
                        "marginBottom": {"magnitude": 58, "unit": "PT"},
                        "marginLeft": {"magnitude": 58, "unit": "PT"},
                        "marginRight": {"magnitude": 58, "unit": "PT"},
                    },
                    "fields": "documentFormat,pageSize,marginTop,marginBottom,marginLeft,marginRight",
                }
            },
        },
        {
            "op": "set-default-style",
            "font_family": FONT,
            "font_size": 10.5,
            "text_color": BODY,
            "line_spacing": 115,
        },
        # Institutional Header Banner on Cover
        {
            "op": "append",
            "text": "UNIVERSIDAD SURCOLOMBIANA (USCO)  ·  PROGRAMA DE INGENIERÍA DE SOFTWARE  ·  ELECTIVA 1",
            "alignment": "CENTER",
            "bold": True,
            "font_size": 9.5,
            "text_color": "#FFFFFF",
            "paragraph_bg_color": NAVY,
            "space_above": 0,
            "space_below": 24,
        },
        # Anchor where CaseFlow Cover Logo will be inserted cleanly
        {
            "op": "append",
            "text": "[[LOGO_CASEFLOW_PORTADA]]",
            "alignment": "CENTER",
            "font_size": 9,
            "text_color": "#FFFFFF",
            "space_above": 6,
            "space_below": 16,
        },
        {
            "op": "append",
            "text": f"DOCUMENTO OFICIAL  ·  {code}",
            "alignment": "CENTER",
            "bold": True,
            "font_size": 10,
            "text_color": STEEL,
            "space_above": 10,
            "space_below": 6,
        },
        {
            "op": "heading",
            "text": title,
            "level": "TITLE",
            "alignment": "CENTER",
            "bold": True,
            "font_family": FONT,
            "font_size": 22,
            "text_color": NAVY,
            "space_above": 4,
            "space_below": 8,
        },
        {
            "op": "append",
            "text": subtitle,
            "alignment": "CENTER",
            "italic": True,
            "bold": True,
            "font_size": 12,
            "text_color": STEEL,
            "space_above": 0,
            "space_below": 18,
        },
        {"op": "horizontal-rule"},
        # Compact Cover Metadata Table
        {
            "op": "insert-table",
            "table_data": [
                ["Atributo Documental", "Especificación Oficial"],
                ["Código Documental", code],
                ["Versión Vigente", f"Versión {version} ({date_str})"],
                ["Categoría / Área", category],
                ["Estado del Documento", status],
                ["Evento de Sustentación", "INNOVASOFT IX Versión (Noviembre 2026)"],
            ],
            "table_header_bg_color": NAVY,
            "table_header_text_color": "#FFFFFF",
            "table_header_bold": True,
            "table_font_family": FONT,
            "table_font_size": 9.5,
            "table_cell_colors": [[""], [ZEBRA, ZEBRA], ["", ""], [ZEBRA, ZEBRA], ["", ""], [ZEBRA, ZEBRA]],
            "table_cell_bold": [[True, True], [True, False], [True, False], [True, False], [True, False], [True, False]],
            "table_col_widths": [175, 321],
            "table_border_color": BORDER,
            "table_border_width": 0.5,
        },
        {
            "op": "append",
            "text": "Equipo de Co-Desarrollo (Trabajo Horizontal Conjunto)",
            "alignment": "CENTER",
            "bold": True,
            "font_size": 10.5,
            "text_color": NAVY,
            "space_above": 28,
            "space_below": 2,
        },
        {
            "op": "append",
            "text": "Danna Nerieth Palencia  ·  Jairo Molano Salgado",
            "alignment": "CENTER",
            "font_size": 11,
            "text_color": BODY,
            "space_above": 0,
            "space_below": 12,
        },
        {
            "op": "append",
            "text": "Docente Supervisor y Product Owner",
            "alignment": "CENTER",
            "bold": True,
            "font_size": 10.5,
            "text_color": NAVY,
            "space_above": 4,
            "space_below": 2,
        },
        {
            "op": "append",
            "text": "Ing. Eduardo Martínez Vidal",
            "alignment": "CENTER",
            "font_size": 11,
            "text_color": BODY,
            "space_above": 0,
            "space_below": 22,
        },
        {
            "op": "append",
            "text": "Universidad Surcolombiana (USCO) · Neiva, Huila · 2026",
            "alignment": "CENTER",
            "italic": True,
            "font_size": 9.5,
            "text_color": MUTED,
            "space_above": 12,
            "space_below": 0,
        },
        {"op": "page-break"},
        # PAGE 2: Control Documental
        {
            "op": "heading",
            "text": "Información del Proyecto",
            "level": "1",
            "font_family": FONT,
            "font_size": 15,
            "bold": True,
            "text_color": NAVY,
            "space_above": 4,
            "space_below": 6,
        },
        {
            "op": "insert-table",
            "table_data": [
                ["Campo", "Detalle Institucional y Técnico"],
                ["Institución / Programa", "Universidad Surcolombiana (USCO) — Programa de Ingeniería de Software"],
                ["Asignatura", "Ingeniería de Software – Electiva 1"],
                ["Nombre del Proyecto", "CaseFlow AI — Plataforma Inteligente Multi-Tenant de Mesas de Ayuda (BYOK)"],
                ["Código y Versión", f"{code} · Versión {version}"],
                ["Fecha de Emisión", date_str],
                ["Equipo de Co-Desarrollo", "Danna Nerieth Palencia & Jairo Molano Salgado (Trabajo horizontal sin jerarquías)"],
                ["Docente Supervisor / PO", "Ing. Eduardo Martínez Vidal"],
                ["Estado Documental", status],
            ] + extra_meta,
            "table_header_bg_color": NAVY,
            "table_header_text_color": "#FFFFFF",
            "table_header_bold": True,
            "table_font_family": FONT,
            "table_font_size": 9.5,
            "table_cell_colors": [[""]] + [[ZEBRA, ZEBRA] if i % 2 == 0 else ["", ""] for i in range(8 + len(extra_meta))],
            "table_cell_bold": [[True, True]] + [[True, False] for _ in range(8 + len(extra_meta))],
            "table_col_widths": [165, 331],
            "table_border_color": BORDER,
            "table_border_width": 0.5,
        },
        {
            "op": "heading",
            "text": "Control de Versiones",
            "level": "1",
            "font_family": FONT,
            "font_size": 15,
            "bold": True,
            "text_color": NAVY,
            "space_above": 18,
            "space_below": 6,
        },
        {
            "op": "insert-table",
            "table_data": [["Versión", "Fecha", "Responsables", "Descripción del Cambio", "Estado"]] + v_rows,
            "table_header_bg_color": NAVY,
            "table_header_text_color": "#FFFFFF",
            "table_header_bold": True,
            "table_font_family": FONT,
            "table_font_size": 9,
            "table_cell_colors": [[""]] + [
                [ZEBRA, ZEBRA, ZEBRA, ZEBRA, "#E6F4EA" if i == len(v_rows) - 1 else ZEBRA]
                if i % 2 == 0
                else ["", "", "", "", "#E6F4EA" if i == len(v_rows) - 1 else ""]
                for i in range(len(v_rows))
            ],
            "table_col_widths": [48, 70, 115, 195, 68],
            "table_border_color": BORDER,
            "table_border_width": 0.5,
        },
        {"op": "page-break"},
    ]
    return ops


def h1(text: str) -> dict:
    return {
        "op": "heading",
        "text": text,
        "level": "1",
        "font_family": FONT,
        "font_size": 15,
        "bold": True,
        "text_color": NAVY,
        "space_above": 16,
        "space_below": 5,
    }


def h2(text: str) -> dict:
    return {
        "op": "heading",
        "text": text,
        "level": "2",
        "font_family": FONT,
        "font_size": 12.5,
        "bold": True,
        "text_color": STEEL,
        "space_above": 12,
        "space_below": 4,
    }


def h3(text: str) -> dict:
    return {
        "op": "heading",
        "text": text,
        "level": "3",
        "font_family": FONT,
        "font_size": 11,
        "bold": True,
        "text_color": SLATE,
        "space_above": 9,
        "space_below": 3,
    }


def para(text: str, bold: bool = False, italic: bool = False) -> dict:
    return {
        "op": "append",
        "text": text,
        "font_family": FONT,
        "font_size": 10.5,
        "bold": bold,
        "italic": italic,
        "text_color": BODY,
        "line_spacing": 115,
        "space_above": 0,
        "space_below": 5,
    }


def callout(label: str, text: str) -> dict:
    return {
        "op": "rich-text",
        "font_family": FONT,
        "font_size": 10,
        "paragraph_bg_color": CALLOUT_BG,
        "indent_start": 10,
        "indent_end": 10,
        "space_above": 6,
        "space_below": 8,
        "runs": [
            {"text": f"{label}: ", "bold": True, "text_color": NAVY, "font_family": FONT, "font_size": 10},
            {"text": text, "bold": False, "text_color": BODY, "font_family": FONT, "font_size": 10},
        ],
    }


def bullet(label: str, text: str, first: bool = False, last: bool = False) -> dict:
    return {
        "op": "rich-text",
        "bullet_preset": "BULLET_DISC_CIRCLE_SQUARE",
        "font_family": FONT,
        "font_size": 10.5,
        "space_above": 6 if first else 2,
        "space_below": 6 if last else 2,
        "runs": [
            {"text": f"{label}: ", "bold": True, "text_color": BODY, "font_family": FONT, "font_size": 10.5},
            {"text": text, "bold": False, "text_color": BODY, "font_family": FONT, "font_size": 10.5},
        ],
    }


def bullet_plain(text: str, first: bool = False, last: bool = False) -> dict:
    return {
        "op": "bullet-list",
        "text": text,
        "font_family": FONT,
        "font_size": 10.5,
        "text_color": BODY,
        "space_above": 6 if first else 2,
        "space_below": 6 if last else 2,
    }


def code_block(lines: list[str]) -> list[dict]:
    ops = []
    for idx, ln in enumerate(lines):
        ops.append({
            "op": "append",
            "text": ln if ln else " ",
            "font_family": "Consolas",
            "font_size": 8.5,
            "text_color": "#1E293B",
            "paragraph_bg_color": "#F8FAFC",
            "indent_start": 12,
            "indent_end": 12,
            "line_spacing": 105,
            "space_above": 4 if idx == 0 else 0,
            "space_below": 6 if idx == len(lines) - 1 else 0,
        })
    return ops


def table(headers: list[str], rows: list[list[str]], col_widths: list[int] | None = None, font_size: float = 9.0, status_col: int | None = None) -> dict:
    data = [headers] + rows
    cell_colors = [[""]]
    cell_text_colors = [[""]]
    for ri, row in enumerate(rows):
        row_bg = []
        row_fg = []
        for ci, val in enumerate(row):
            low = str(val).lower()
            if status_col is not None and ci == status_col:
                if any(k in low for k in ("aprobado", "passed", "healthy", "operativo", "superado", "cerrado", "verificado", "implementado", "activo")):
                    row_bg.append("#E6F4EA")
                    row_fg.append("#137333")
                elif any(k in low for k in ("abierto", "pendiente", "parcial", "planificada", "saliente")):
                    row_bg.append("#FEF7E0")
                    row_fg.append("#9A6700")
                elif any(k in low for k in ("crítico", "critico", "fallido", "bloqueado")):
                    row_bg.append("#FCE8E6")
                    row_fg.append("#B3261E")
                else:
                    row_bg.append(ZEBRA if ri % 2 == 0 else "")
                    row_fg.append("")
            else:
                row_bg.append(ZEBRA if ri % 2 == 0 else "")
                row_fg.append("")
        cell_colors.append(row_bg)
        cell_text_colors.append(row_fg)

    op = {
        "op": "insert-table",
        "table_data": data,
        "table_header_bg_color": NAVY,
        "table_header_text_color": "#FFFFFF",
        "table_header_bold": True,
        "table_font_family": FONT,
        "table_font_size": font_size,
        "table_cell_colors": cell_colors,
        "table_cell_text_colors": cell_text_colors,
        "table_border_color": BORDER,
        "table_border_width": 0.5,
    }
    if col_widths:
        op["table_col_widths"] = col_widths
    return op


def figure_placeholder(fig_num: int, caption: str, source_note: str | None = None) -> tuple[str, list[dict]]:
    anchor = f"[[FIG_ANCHOR_{fig_num:02d}]]"
    ops = [
        {
            "op": "append",
            "text": anchor,
            "alignment": "CENTER",
            "font_size": 8,
            "text_color": "#FFFFFF",
            "space_above": 8,
            "space_below": 2,
        },
        {
            "op": "rich-text",
            "alignment": "CENTER",
            "font_family": FONT,
            "font_size": 9.5,
            "space_above": 2,
            "space_below": 8,
            "runs": [
                {"text": f"Figura {fig_num}. ", "bold": True, "italic": True, "text_color": SLATE, "font_family": FONT, "font_size": 9.5},
                {"text": caption + (f" ({source_note})" if source_note else ""), "bold": False, "italic": True, "text_color": MUTED, "font_family": FONT, "font_size": 9.5},
            ],
        },
    ]
    return anchor, ops


def footer_ops(code: str, version: str = "3.0") -> list[dict]:
    return [
        {"op": "horizontal-rule"},
        {
            "op": "append",
            "text": f"CaseFlow AI · {code} · Versión {version} · Universidad Surcolombiana (USCO) · INNOVASOFT IX (2026)",
            "alignment": "CENTER",
            "italic": True,
            "font_size": 8.5,
            "text_color": MUTED,
            "space_above": 4,
            "space_below": 0,
        },
    ]


def prepare_gdocs_safe_image(png_path: Path, max_hw_ratio: float = 1.08) -> Path:
    """
    Google Docs escala imágenes al ancho útil (496 pt). Si una imagen vertical tiene H/W > 1.08,
    su altura supera la página Carta (792 pt) y se recorta. Este ayudante añade relleno blanco
    simétrico lateral (sin deformar ni reescalar píxeles) para garantizar H/W <= 1.05 (<= 521 pt).
    """
    from PIL import Image
    with Image.open(png_path) as im:
        w, h = im.size
        if h / max(w, 1) <= max_hw_ratio:
            return png_path
        target_w = int(h / 1.02)
        rgb = im.convert("RGB")
        canvas = Image.new("RGB", (target_w, h), (255, 255, 255))
        canvas.paste(rgb, ((target_w - w) // 2, 0))
        safe_dir = png_path.parent / "gdocs_safe"
        safe_dir.mkdir(parents=True, exist_ok=True)
        out_p = safe_dir / png_path.name
        canvas.save(out_p, format="PNG", dpi=(300, 300), optimize=True)
        return out_p


def table_caption(num: int, title: str) -> dict:
    return {
        "op": "rich-text",
        "font_family": FONT,
        "font_size": 9.5,
        "space_above": 6,
        "space_below": 3,
        "runs": [
            {"text": f"Tabla {num}. ", "bold": True, "text_color": NAVY, "font_family": FONT, "font_size": 9.5},
            {"text": title, "bold": False, "italic": True, "text_color": SLATE, "font_family": FONT, "font_size": 9.5},
        ],
    }


def publish_doc(doc_id: str, spec: dict, body_ops: list[dict], figures: list[dict], export_pdf_path: Path | None = None):
    """
    Publica el documento completo en Google Docs:
    1) Ejecuta mutate batch --replace-all con portada, control documental, cuerpo y marcadores de figuras.
    2) Inserta logotipo oficial en portada + cada PNG HiDPI (con proporción segura anti-recorte) en su posición exacta.
    3) Elimina todos los marcadores [[...]] de anclaje dejando únicamente las imágenes centradas.
    4) Optimiza tablas y exporta PDF local para inspección visual real.
    """
    full_ops = build_cover_and_control_ops(spec) + body_ops + footer_ops(spec["code"], spec.get("version", "3.0"))

    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as tf:
        json.dump(full_ops, tf, ensure_ascii=False, indent=2)
        batch_file = tf.name

    try:
        run_cmd(["gdocs", "mutate", "batch", doc_id, "--replace-all", "-f", batch_file])
    finally:
        os.unlink(batch_file)

    # Insert Cover Logo right after [[LOGO_CASEFLOW_PORTADA]]
    if LOGO_PATH.exists():
        run_cmd([
            "gdocs", "mutate", "insert-image-from-file", doc_id, str(LOGO_PATH),
            "--after", "[[LOGO_CASEFLOW_PORTADA]]",
        ])

    # Insert every figure image right after its anchor (safe aspect-ratio padded for Google Docs!)
    for fig in figures:
        safe_png = prepare_gdocs_safe_image(Path(fig["png"]))
        run_cmd([
            "gdocs", "mutate", "insert-image-from-file", doc_id, str(safe_png),
            "--after", fig["anchor"],
        ])

    # Remove all temporary anchor paragraphs cleanly via delete-paragraph-by-text batch
    cleanup_ops = [{"op": "delete-paragraph-by-text", "find": "[[LOGO_CASEFLOW_PORTADA]]"}]
    for fig in figures:
        cleanup_ops.append({"op": "delete-paragraph-by-text", "find": fig["anchor"]})

    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as tf:
        json.dump(cleanup_ops, tf, ensure_ascii=False)
        clean_file = tf.name
    try:
        run_cmd(["gdocs", "mutate", "batch", doc_id, "-f", clean_file])
    finally:
        os.unlink(clean_file)

    # Center all inline image paragraphs cleanly via structure/read check isn't needed if anchor paragraph inherited CENTER!
    # Also run auto-fit-tables for paged width (496 pt)
    run_cmd(["gdocs", "mutate", "auto-fit-tables", doc_id, "--target-width", "496"], check=False)

    if export_pdf_path:
        export_pdf_path.parent.mkdir(parents=True, exist_ok=True)
        run_cmd(["gdrive", "readonly", "export", doc_id, str(export_pdf_path), "--format", "pdf"])
    print(f"PUBLISHED GDOC {spec['code']} ({doc_id}) | figures={len(figures)}")
