#!/usr/bin/env python3
"""Renderiza cada libro Excel PMO (.xlsx) a un PDF vectorial multipágina (Landscape Letter) vía HTML + Puppeteer."""
import base64
import html
import subprocess
import tempfile
from pathlib import Path
import openpyxl

LOGO_PATH = Path("/home/molano/CaseFlow/04_MISION2_ESTANDARIZACION/02_PLANTILLA_MAESTRA/assets/CaseFlow_Logo_Cover.png")


def xlsx_to_html(xlsx_path: Path, code: str, title: str) -> str:
    wb = openpyxl.load_workbook(xlsx_path, data_only=True)
    logo_b64 = base64.b64encode(LOGO_PATH.read_bytes()).decode("ascii") if LOGO_PATH.exists() else ""

    parts = [f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8"/>
<title>{html.escape(code)} — {html.escape(title)}</title>
<style>
  @page {{ size: letter landscape; margin: 12mm 10mm 14mm 10mm; }}
  body {{ font-family: Calibri, 'Segoe UI', Arial, sans-serif; color: #222222; font-size: 8.5pt; margin: 0; padding: 0; background: #FFFFFF; }}
  .sheet-page {{ page-break-after: always; }}
  .sheet-page:last-child {{ page-break-after: auto; }}
  .banner {{ background: #1F497D; color: #FFFFFF; text-align: center; font-weight: bold; font-size: 9.5pt; padding: 6px 10px; border-radius: 3px; }}
  .cover-box {{ text-align: center; padding: 14px 10px 8px 10px; }}
  .cover-title {{ color: #1F497D; font-size: 18pt; font-weight: bold; margin: 8px 0 4px 0; }}
  .cover-sub {{ color: #365F91; font-size: 11.5pt; font-weight: bold; font-style: italic; margin: 0 0 8px 0; }}
  .sheet-hdr {{ background: #1F497D; color: #FFFFFF; font-size: 11pt; font-weight: bold; padding: 6px 10px; margin: 0 0 8px 0; border-radius: 3px; display: flex; justify-content: space-between; }}
  table {{ width: 100%; border-collapse: collapse; table-layout: auto; margin-bottom: 10px; font-size: 7.8pt; }}
  th, td {{ border: 0.5pt solid #CBD5E1; padding: 4px 6px; vertical-align: top; word-wrap: break-word; overflow-wrap: anywhere; line-height: 1.25; }}
  thead {{ display: table-header-group; }}
  tr {{ page-break-inside: avoid; }}
</style>
</head>
<body>
"""]

    for s_idx, sname in enumerate(wb.sheetnames):
        ws = wb[sname]
        parts.append('<div class="sheet-page">')
        parts.append(f'<div class="sheet-hdr"><span>CaseFlow AI · {html.escape(code)} — {html.escape(title)}</span><span>Hoja: {html.escape(sname)}</span></div>')
        if sname == "00 - Portada y Control" and logo_b64:
            parts.append(f'<div class="cover-box"><img src="data:image/png;base64,{logo_b64}" style="height:56px;"/></div>')

        # Compute non-empty bounds
        max_r, max_c = 1, 1
        min_c = 999
        for r in range(1, ws.max_row + 1):
            for c in range(1, ws.max_column + 1):
                v = ws.cell(r, c).value
                if v is not None and str(v).strip() != "":
                    if r > max_r: max_r = r
                    if c > max_c: max_c = c
                    if c < min_c: min_c = c
        if min_c == 999:
            min_c = 1

        # Build merged cell lookup
        merged_skip = set()
        merged_span = {}
        for mrange in ws.merged_cells.ranges:
            r1, c1, r2, c2 = mrange.min_row, mrange.min_col, mrange.max_row, mrange.max_col
            merged_span[(r1, c1)] = (r2 - r1 + 1, c2 - c1 + 1)
            for rr in range(r1, r2 + 1):
                for cc in range(c1, c2 + 1):
                    if (rr, cc) != (r1, c1):
                        merged_skip.add((rr, cc))

        parts.append("<table>")
        for r in range(1, max_r + 1):
            # Check if entire row is empty
            if all((ws.cell(r, c).value is None or str(ws.cell(r, c).value).strip() == "") for c in range(min_c, max_c + 1)):
                continue
            parts.append("<tr>")
            for c in range(min_c, max_c + 1):
                if (r, c) in merged_skip:
                    continue
                cell = ws.cell(r, c)
                val = "" if cell.value is None else str(cell.value)
                rspan, cspan = merged_span.get((r, c), (1, 1))
                span_attr = ""
                if rspan > 1: span_attr += f' rowspan="{rspan}"'
                if cspan > 1: span_attr += f' colspan="{cspan}"'

                bg = "#FFFFFF"
                if cell.fill and cell.fill.fill_type == "solid" and cell.fill.fgColor and cell.fill.fgColor.rgb:
                    rgb = str(cell.fill.fgColor.rgb)
                    if len(rgb) == 8:
                        rgb = rgb[2:]
                    if len(rgb) == 6 and rgb != "000000":
                        bg = f"#{rgb}"

                fg = "#222222"
                bold = "normal"
                italic = "normal"
                if cell.font:
                    if cell.font.bold: bold = "bold"
                    if cell.font.italic: italic = "italic"
                    if cell.font.color and cell.font.color.rgb:
                        frgb = str(cell.font.color.rgb)
                        if len(frgb) == 8:
                            frgb = frgb[2:]
                        if len(frgb) == 6:
                            fg = f"#{frgb}"
                if bg.upper() in ("#1F497D", "#365F91") and fg == "#222222":
                    fg = "#FFFFFF"
                    bold = "bold"

                align = "left"
                if cell.alignment and cell.alignment.horizontal:
                    align = cell.alignment.horizontal

                style = f"background:{bg};color:{fg};font-weight:{bold};font-style:{italic};text-align:{align};"
                safe_val = html.escape(val).replace("\n", "<br/>")
                parts.append(f'<td{span_attr} style="{style}">{safe_val}</td>')
            parts.append("</tr>")
        parts.append("</table></div>")

    parts.append("</body></html>")
    return "".join(parts)


def render_xlsx_pdf(xlsx_path: Path, pdf_path: Path, code: str, title: str):
    html_str = xlsx_to_html(xlsx_path, code, title)
    html_file = xlsx_path.with_suffix(".html")
    html_file.write_text(html_str, encoding="utf-8")

    js = f"""
    const puppeteer = require('/usr/lib/node_modules/@mermaid-js/mermaid-cli/node_modules/puppeteer');
    (async () => {{
      const browser = await puppeteer.launch({{ headless: 'new', args: ['--no-sandbox', '--disable-setuid-sandbox'] }});
      const page = await browser.newPage();
      await page.goto('file://{html_file.resolve()}', {{ waitUntil: 'networkidle0' }});
      await page.pdf({{
        path: '{pdf_path.resolve()}',
        format: 'Letter',
        landscape: true,
        printBackground: true,
        displayHeaderFooter: true,
        headerTemplate: '<div></div>',
        footerTemplate: '<div style="width:100%;font-family:Calibri,Arial,sans-serif;font-size:8pt;color:#595959;text-align:center;">CaseFlow AI · {code} · Universidad Surcolombiana (USCO) · Página <span class="pageNumber"></span> de <span class="totalPages"></span></div>',
        margin: {{ top: '10mm', bottom: '14mm', left: '10mm', right: '10mm' }}
      }});
      await browser.close();
    }})();
    """
    subprocess.run(["node", "-e", js], check=True)
    html_file.unlink(missing_ok=True)
    print(f"RENDERED XLSX PDF: {pdf_path.name} ({pdf_path.stat().st_size // 1024} KB)")
