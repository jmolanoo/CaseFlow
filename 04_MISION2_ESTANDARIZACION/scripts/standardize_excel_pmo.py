#!/usr/bin/env python3
"""
Estandarización editorial integral de los 5 libros Excel PMO oficiales de CaseFlow AI (Lote 1).
- Preserva 100% de los datos, hojas y estructura institucional PMO.
- Inserta hoja '00 - Portada y Control' con logotipo CaseFlow AI, Información del Proyecto y Control de Versiones.
- Unifica tipografía Calibri, paleta institucional PMO (#1F497D / #365F91), bordes #CBD5E1, ajuste de texto,
  altos de fila sin recortes, semántica de estados y configuración de impresión PDF (Landscape, Fit-to-1-Page-Wide).
"""
import os
import shutil
from pathlib import Path
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.drawing.image import Image as XLImage
from openpyxl.utils import get_column_letter

BDIR = Path("/home/molano/CaseFlow/04_MISION2_ESTANDARIZACION/00_BACKUP_ORIGINAL_2026-11-21/Documentacion_Oficial")
OUT_DIR = Path("/home/molano/CaseFlow/04_MISION2_ESTANDARIZACION/04_DOCS_INTERVENIDOS/LOTE_1_EXCEL")
LOGO_PATH = Path("/home/molano/CaseFlow/04_MISION2_ESTANDARIZACION/02_PLANTILLA_MAESTRA/assets/CaseFlow_Logo_Cover.png")
OUT_DIR.mkdir(parents=True, exist_ok=True)

NAVY = "1F497D"
STEEL = "365F91"
SLATE_LIGHT = "F4F7FA"
BORDER_HEX = "CBD5E1"
TEXT_DARK = "222222"
TEXT_MUTED = "595959"

THIN_SIDE = Side(style="thin", color=BORDER_HEX)
MED_NAVY = Side(style="medium", color=NAVY)
STD_BORDER = Border(left=THIN_SIDE, right=THIN_SIDE, top=THIN_SIDE, bottom=THIN_SIDE)

FILL_NAVY = PatternFill("solid", fgColor=NAVY)
FILL_STEEL = PatternFill("solid", fgColor=STEEL)
FILL_SUBTLE = PatternFill("solid", fgColor=SLATE_LIGHT)
FILL_WHITE = PatternFill("solid", fgColor="FFFFFF")
FILL_OK = PatternFill("solid", fgColor="E6F4EA")
FILL_WARN = PatternFill("solid", fgColor="FEF7E0")
FILL_CRIT = PatternFill("solid", fgColor="FCE8E6")

WORKBOOKS = [
    {
        "file": "04 - Historias de Usuario.xlsx",
        "code": "CF-DOC-04",
        "title": "Historias de Usuario y Criterios de Aceptación (Gherkin)",
        "summary": "46 Historias de Usuario (HU-CF-001 a HU-CF-046) con criterios de aceptación formales Dado/Cuando/Entonces.",
        "v1_desc": "Historias iniciales del prototipo conceptual (22/10/2026).",
        "v2_desc": "Consolidación de 46 HU verificadas contra Sprints 1–4, Auditoría RBAC y Fase 1.",
        "header_rows": {"Historias de Usuario": (4, 5)},
    },
    {
        "file": "05 - Product Backlog.xlsx",
        "code": "CF-DOC-05",
        "title": "Pila del Producto (Product Backlog)",
        "summary": "Priorización, estimación de esfuerzo, asignación de iteraciones y estado real de las 46 Historias de Usuario.",
        "v1_desc": "Product Backlog inicial de la propuesta académica.",
        "v2_desc": "Actualización con trazabilidad real de Sprints 1–4, Fase 1 y Backlog Futuro.",
        "header_rows": {"Historias de Usuario": (4, 4)},
    },
    {
        "file": "06 - Lista de Tareas de la Iteración.xlsx",
        "code": "CF-DOC-06",
        "title": "Lista de Tareas de la Iteración (Scrum)",
        "summary": "Desglose operativo de tareas ejecutadas en Sprints 1–4/Fase 1/VPS y matriz detallada de 144 tareas planificadas.",
        "v1_desc": "Lista inicial de tareas Scrum por historia de usuario.",
        "v2_desc": "Adición de hoja de Sprints Ejecutados verificados y enunciados completos visibles.",
        "header_rows": {
            "00 - Sprints Ejecutados": (3, 3),
            "01 - Lista de tareas": (4, 4),
            "02 - Resumen": (3, 3),
            "05 - Enunciados completos": (1, 1),
        },
    },
    {
        "file": "13 - Casos de Prueba.xlsx",
        "code": "CF-DOC-13",
        "title": "Especificación y Resultados de Casos de Prueba",
        "summary": "Catálogo de casos de prueba funcionales, seguridad RBAC, BYOK, triaje y validación con trazabilidad a Pytest (27/27).",
        "v1_desc": "Casos de prueba iniciales sobre plantilla PMO.",
        "v2_desc": "Sincronización con suite real de 27 pruebas automatizadas y verificación en VPS.",
        "header_rows": {"Plantilla de Casos de Prueba": (5, 6)},
    },
    {
        "file": "17 - Reporte de Errores SW.xlsx",
        "code": "CF-DOC-17",
        "title": "Reporte y Bitácora de Errores de Software",
        "summary": "Bitácora consolidada de 20 incidencias (DEF-01 a DEF-20: 19 cerradas/verificadas, 1 abierta baja) y fichas detalladas PMO.",
        "v1_desc": "Registro inicial de incidencias Sprints 1–3.",
        "v2_desc": "Consolidación de DEF-01 a DEF-20 con trazabilidad 1:1 al Documento 14 y commits reales.",
        "header_rows": {"Bitácora Consolidada": (3, 3)},
    },
]


def add_cover_sheet(wb: openpyxl.Workbook, meta: dict):
    sname = "00 - Portada y Control"
    if sname in wb.sheetnames:
        del wb[sname]
    ws = wb.create_sheet(title=sname, index=0)
    ws.views.sheetView[0].showGridLines = False

    col_widths = {1: 4, 2: 28, 3: 24, 4: 24, 5: 38, 6: 18}
    for ci, w in col_widths.items():
        ws.column_dimensions[get_column_letter(ci)].width = w

    # Top institutional banner
    ws.merge_cells("B2:F2")
    ws["B2"] = "UNIVERSIDAD SURCOLOMBIANA (USCO) · PROGRAMA DE INGENIERÍA DE SOFTWARE · ELECTIVA 1"
    ws["B2"].font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    ws["B2"].fill = FILL_NAVY
    ws["B2"].alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[2].height = 24

    # Embed CaseFlow Cover Logo
    ws.row_dimensions[3].height = 10
    for r in range(4, 9):
        ws.row_dimensions[r].height = 18
    if LOGO_PATH.exists():
        img = XLImage(str(LOGO_PATH))
        img.width = 280
        img.height = 71
        ws.add_image(img, "C4")

    # Document Title & Subtitle
    ws.merge_cells("B9:F9")
    ws["B9"] = f"{meta['code']} — {meta['title']}"
    ws["B9"].font = Font(name="Calibri", size=18, bold=True, color=NAVY)
    ws["B9"].alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws.row_dimensions[9].height = 34

    ws.merge_cells("B10:F10")
    ws["B10"] = "CaseFlow AI — Plataforma Inteligente Multi-Tenant de Mesas de Ayuda con Arquitectura BYOK"
    ws["B10"].font = Font(name="Calibri", size=12, italic=True, bold=True, color=STEEL)
    ws["B10"].alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[10].height = 22

    ws.merge_cells("B11:F11")
    ws["B11"] = meta["summary"]
    ws["B11"].font = Font(name="Calibri", size=10, color=TEXT_MUTED)
    ws["B11"].alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws.row_dimensions[11].height = 28

    # Section 1: Información del Proyecto
    ws.merge_cells("B13:F13")
    ws["B13"] = "1. INFORMACIÓN DEL PROYECTO Y CONTROL DOCUMENTAL"
    ws["B13"].font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    ws["B13"].fill = FILL_NAVY
    ws["B13"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[13].height = 22

    info_rows = [
        ("Institución / Programa", "Universidad Surcolombiana (USCO) — Programa de Ingeniería de Software"),
        ("Asignatura / Evento", "Ingeniería de Software – Electiva 1 | Sustentación: INNOVASOFT IX Versión"),
        ("Código y Versión Documental", f"{meta['code']} | Versión 3.0 (Estandarización Editorial Integral Misión 2)"),
        ("Fecha de Emisión", "21 de noviembre de 2026"),
        ("Equipo de Co-Desarrollo (Horizontal)", "Danna Nerieth Palencia & Jairo Molano Salgado"),
        ("Docente Supervisor y Product Owner", "Ing. Eduardo Martínez Vidal"),
        ("Estado Documental", "Aprobado — Plantilla Institucional PMO Armonizada"),
    ]
    r = 14
    for idx, (k, v) in enumerate(info_rows):
        ws.merge_cells(start_row=r, start_column=3, end_row=r, end_column=6)
        c_k = ws.cell(r, 2, k)
        c_v = ws.cell(r, 3, v)
        c_k.font = Font(name="Calibri", size=10, bold=True, color=NAVY)
        c_v.font = Font(name="Calibri", size=10, color=TEXT_DARK)
        fill = FILL_SUBTLE if idx % 2 == 0 else FILL_WHITE
        for col in range(2, 7):
            cell = ws.cell(r, col)
            cell.fill = fill
            cell.border = STD_BORDER
            cell.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
        ws.row_dimensions[r].height = 21
        r += 1

    # Section 2: Control de Versiones
    r += 1
    ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=6)
    ws.cell(r, 2, "2. HISTORIAL DE CONTROL DE VERSIONES").font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    ws.cell(r, 2).fill = FILL_NAVY
    ws.cell(r, 2).alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[r].height = 22
    r += 1

    vc_headers = ["Versión", "Fecha", "Responsables", "Descripción del Cambio", "Estado"]
    for idx, h in enumerate(vc_headers, start=2):
        c = ws.cell(r, idx, h)
        c.font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
        c.fill = FILL_STEEL
        c.border = STD_BORDER
        c.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[r].height = 21
    r += 1

    vc_rows = [
        ("1.0", "22/10/2026", "Danna Palencia & Jairo Molano", meta["v1_desc"], "Superada"),
        ("2.0", "21/11/2026", "Danna Palencia & Jairo Molano", meta["v2_desc"], "Base Verificada"),
        ("3.0", "21/11/2026", "Danna Palencia & Jairo Molano", "Estandarización visual Misión 2: portada unificada, tipografía Calibri homogénea, semántica de estados y ajuste PDF.", "Vigente / Aprobada"),
    ]
    for idx, row_vals in enumerate(vc_rows):
        fill = FILL_SUBTLE if idx % 2 == 1 else FILL_WHITE
        for ci, val in enumerate(row_vals, start=2):
            c = ws.cell(r, ci, val)
            c.font = Font(name="Calibri", size=10, bold=(ci == 2 or (idx == 2 and ci == 6)), color=("137333" if idx == 2 and ci == 6 else TEXT_DARK))
            c.fill = FILL_OK if (idx == 2 and ci == 6) else fill
            c.border = STD_BORDER
            c.alignment = Alignment(horizontal="center" if ci in (2, 3, 6) else "left", vertical="center", wrap_text=True)
        ws.row_dimensions[r].height = 30 if idx == 2 else 22
        r += 1

    # Print setup
    ws.page_setup.orientation = ws.ORIENTATION_LANDSCAPE
    ws.page_setup.paperSize = ws.PAPERSIZE_LETTER
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 1
    ws.oddFooter.center.text = f"CaseFlow AI · {meta['code']} · Versión 3.0 · Universidad Surcolombiana (USCO)"
    ws.oddFooter.right.text = "Página &P de &N"


def style_data_sheet(ws, meta: dict):
    sname = ws.title
    hdr_range = meta.get("header_rows", {}).get(sname)
    is_ficha = sname.startswith("Ficha DEF-")

    # Determine real used bounds (ignore trailing blank columns/rows)
    max_r, max_c = 1, 1
    for r in range(1, ws.max_row + 1):
        for c in range(1, ws.max_column + 1):
            v = ws.cell(r, c).value
            if v is not None and str(v).strip() != "":
                if r > max_r: max_r = r
                if c > max_c: max_c = c

    # Style every populated cell cleanly
    for r in range(1, max_r + 1):
        row_max_lines = 1
        for c in range(1, max_c + 1):
            cell = ws.cell(r, c)
            val = cell.value
            sval = str(val).strip() if val is not None else ""
            # Unify font to Calibri preserving size/bold intentions
            old_f = cell.font
            fsize = old_f.size if (old_f and old_f.size and 8 <= old_f.size <= 18) else 10
            fbold = bool(old_f.bold) if old_f else False
            fitalic = bool(old_f.italic) if old_f else False

            if hdr_range and hdr_range[0] <= r <= hdr_range[1] and sval:
                cell.font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
                cell.fill = FILL_NAVY if r == hdr_range[1] else FILL_STEEL
                cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
                cell.border = STD_BORDER
            elif not is_ficha and hdr_range and r < hdr_range[0] and sval:
                # Title / subtitle rows above table headers
                if r == 1:
                    cell.font = Font(name="Calibri", size=14, bold=True, color=NAVY)
                elif r == 2:
                    cell.font = Font(name="Calibri", size=10, italic=True, color=STEEL)
                else:
                    cell.font = Font(name="Calibri", size=10, bold=fbold, color=TEXT_MUTED)
                cell.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
            elif is_ficha:
                # Preserve PMO Ficha layout, only unify font -> Calibri and clean borders/headers
                if r == 1 and sval:
                    cell.font = Font(name="Calibri", size=14, bold=True, color=NAVY)
                elif fbold or (cell.fill and cell.fill.fgColor and str(cell.fill.fgColor.rgb) in ("FFEAEEF3", "FFD9D9D9", "FF1F497D")):
                    cell.font = Font(name="Calibri", size=10, bold=True, color=NAVY)
                    if sval:
                        cell.fill = FILL_SUBTLE
                else:
                    cell.font = Font(name="Calibri", size=10, bold=fbold, italic=fitalic, color=TEXT_DARK)
                cell.alignment = Alignment(horizontal=cell.alignment.horizontal or "left", vertical="center", wrap_text=True)
                if sval:
                    cell.border = STD_BORDER
            else:
                # Data row
                cell.font = Font(name="Calibri", size=10, bold=fbold, italic=fitalic, color=TEXT_DARK)
                cell.border = STD_BORDER
                low = sval.lower()
                # Semantic coloring ONLY for concise status / severity cells (never narrative paragraphs)
                is_badge = len(sval) <= 34
                if is_badge and any(tok in low for tok in ("aprobado", "passed", "completada", "terminada", "cerrado y verificado", "cerrado")):
                    cell.fill = FILL_OK
                    cell.font = Font(name="Calibri", size=10, bold=True, color="137333")
                elif is_badge and any(tok in low for tok in ("planificada", "abierto", "pendiente", "implementada parcialmente", "en progreso", "backlog futuro")):
                    cell.fill = FILL_WARN
                    cell.font = Font(name="Calibri", size=10, bold=True, color="9A6700")
                elif is_badge and low in ("crítico", "critico", "crítica", "critica", "fallido", "bloqueante"):
                    cell.fill = FILL_CRIT
                    cell.font = Font(name="Calibri", size=10, bold=True, color="B3261E")
                else:
                    if hdr_range and r > hdr_range[1]:
                        cell.fill = FILL_SUBTLE if (r - hdr_range[1]) % 2 == 0 else FILL_WHITE
                cell.alignment = Alignment(
                    horizontal="center" if (len(sval) <= 14 and c in (1, 2, 5, 6)) else "left",
                    vertical="top",
                    wrap_text=True,
                )

            # Estimate wrapped lines for row height
            if sval:
                col_w = ws.column_dimensions[get_column_letter(c)].width or 14
                eff_w = max(col_w - 2, 10)
                est = sum(max(1, (len(line) + int(eff_w) - 1) // int(eff_w)) for line in sval.splitlines())
                if est > row_max_lines:
                    row_max_lines = est

        # Apply readable row height without truncating text
        if hdr_range and hdr_range[0] <= r <= hdr_range[1]:
            ws.row_dimensions[r].height = max(24, min(42, row_max_lines * 15 + 8))
        elif r == 1:
            ws.row_dimensions[r].height = 28
        else:
            ws.row_dimensions[r].height = max(20, min(115, row_max_lines * 14.5 + 8))

    # Smart column widths (never wrap short badges/dates mid-word; cap wide prose cleanly)
    for c in range(1, max_c + 1):
        col_let = get_column_letter(c)
        cur = ws.column_dimensions[col_let].width
        max_len = 0
        for r in range(1, min(max_r + 1, 80)):
            v = ws.cell(r, c).value
            if v is not None:
                s = str(v).strip()
                if len(s) <= 46:
                    max_len = max(max_len, len(s))
                else:
                    max_len = max(max_len, 42)
        if not cur or cur < 12:
            ws.column_dimensions[col_let].width = max(13, min(44, max_len + 4))
        elif cur > 50:
            ws.column_dimensions[col_let].width = 46

    # Freeze header rows & print repeat titles
    if hdr_range:
        ws.freeze_panes = f"A{hdr_range[1] + 1}"
        ws.print_title_rows = f"{hdr_range[0]}:{hdr_range[1]}"

    # Set clean print area and landscape fit-to-1-page-wide for PDF export
    ws.print_area = f"A1:{get_column_letter(max_c)}{max_r}"
    ws.page_setup.orientation = ws.ORIENTATION_LANDSCAPE
    ws.page_setup.paperSize = ws.PAPERSIZE_LETTER
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.page_margins.left = 0.4
    ws.page_margins.right = 0.4
    ws.page_margins.top = 0.6
    ws.page_margins.bottom = 0.6
    ws.oddHeader.left.text = f"CaseFlow AI — {meta['code']}"
    ws.oddHeader.right.text = "Universidad Surcolombiana (USCO) · PMO"
    ws.oddFooter.center.text = f"{meta['title']} | Versión 3.0"
    ws.oddFooter.right.text = "Página &P de &N"


def main():
    for meta in WORKBOOKS:
        src = BDIR / meta["file"]
        dst = OUT_DIR / meta["file"]
        wb = openpyxl.load_workbook(src)
        for sname in list(wb.sheetnames):
            style_data_sheet(wb[sname], meta)
        add_cover_sheet(wb, meta)
        wb.active = 0
        wb.save(dst)
        print(f"STANDARDIZED XLSX: {dst.name} | sheets={wb.sheetnames}")


if __name__ == "__main__":
    main()
