#!/usr/bin/env python3
"""
Estandarización editorial y enriquecimiento gráfico de los 5 documentos Word PMO oficiales (Lote 3).
- Preserva íntegramente logotipos, encabezados/pies y estructuras tabulares institucionales PMO y FOR-TI-001.
- Inserta logotipo oficial CaseFlow AI en portada sin alterar los elementos institucionales.
- Corrige saltos de página (evita cortes de Historial de Versiones en portada), TOC obsoleto en Doc 03,
  conteo real de 38 rutas HTTP (36 endpoints de negocio + 2 sondas), e índices en Doc 12.
- Elimina 100% del código Mermaid crudo en Doc 08 y embebe diagramas PNG HiDPI 3x con pies de figura numerados.
- Homogeneiza tipografía Calibri, bordes de tabla #CBD5E1, tblHeader (repetir encabezados) y cantSplit en filas.
"""
import re
from pathlib import Path
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

BDIR = Path("/home/molano/CaseFlow/04_MISION2_ESTANDARIZACION/00_BACKUP_ORIGINAL_2026-11-21/Documentacion_Oficial")
OUT_DIR = Path("/home/molano/CaseFlow/04_MISION2_ESTANDARIZACION/04_DOCS_INTERVENIDOS/LOTE_3_WORD_PMO")
DIAG_DIR = Path("/home/molano/CaseFlow/04_MISION2_ESTANDARIZACION/03_DIAGRAMAS_MERMAID/rendered")
LOGO_PATH = Path("/home/molano/CaseFlow/04_MISION2_ESTANDARIZACION/02_PLANTILLA_MAESTRA/assets/CaseFlow_Logo_Cover.png")
OUT_DIR.mkdir(parents=True, exist_ok=True)

NAVY_HEX = "1F497D"
STEEL_HEX = "365F91"
ZEBRA_HEX = "F4F7FA"
BORDER_HEX = "CBD5E1"
NAVY_RGB = RGBColor(0x1F, 0x49, 0x7D)
STEEL_RGB = RGBColor(0x36, 0x5F, 0x91)
SLATE_RGB = RGBColor(0x33, 0x41, 0x55)
BODY_RGB = RGBColor(0x22, 0x22, 0x22)
MUTED_RGB = RGBColor(0x59, 0x59, 0x59)


def set_cell_shading(cell, hex_color: str):
    tcPr = cell._tc.get_or_add_tcPr()
    for old in tcPr.findall(qn("w:shd")):
        tcPr.remove(old)
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    tcPr.append(shd)


def set_cell_margins(cell, top=80, bottom=80, left=120, right=120):
    tcPr = cell._tc.get_or_add_tcPr()
    for old in tcPr.findall(qn("w:tcMar")):
        tcPr.remove(old)
    tcMar = OxmlElement("w:tcMar")
    for side, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        el = OxmlElement(f"w:{side}")
        el.set(qn("w:w"), str(val))
        el.set(qn("w:type"), "dxa")
        tcMar.append(el)
    tcPr.append(tcMar)


def set_table_borders(table, color=BORDER_HEX, sz="4"):
    tblPr = table._tbl.tblPr
    for old in tblPr.findall(qn("w:tblBorders")):
        tblPr.remove(old)
    borders = OxmlElement("w:tblBorders")
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        b = OxmlElement(f"w:{side}")
        b.set(qn("w:val"), "single")
        b.set(qn("w:sz"), sz)
        b.set(qn("w:space"), "0")
        b.set(qn("w:color"), color)
        borders.append(b)
    tblPr.append(borders)


def set_row_cant_split(row):
    trPr = row._tr.get_or_add_trPr()
    if trPr.find(qn("w:cantSplit")) is None:
        trPr.append(OxmlElement("w:cantSplit"))


def set_row_header(row):
    trPr = row._tr.get_or_add_trPr()
    if trPr.find(qn("w:tblHeader")) is None:
        trPr.append(OxmlElement("w:tblHeader"))


def insert_paragraph_before(paragraph, text="", align=None, space_before=0, space_after=4, bold=False, italic=False, size_pt=10.5, color_rgb=BODY_RGB):
    p = paragraph.insert_paragraph_before()
    if align is not None:
        p.alignment = align
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.15
    if text:
        run = p.add_run(text)
        run.font.name = "Calibri"
        run.font.size = Pt(size_pt)
        run.bold = bold
        run.italic = italic
        run.font.color.rgb = color_rgb
    return p


def insert_paragraph_after(paragraph, text="", align=None, space_before=0, space_after=4, bold=False, italic=False, size_pt=10.5, color_rgb=BODY_RGB):
    new_p = OxmlElement("w:p")
    paragraph._p.addnext(new_p)
    p = docx.text.paragraph.Paragraph(new_p, paragraph._parent)
    if align is not None:
        p.alignment = align
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.15
    if text:
        run = p.add_run(text)
        run.font.name = "Calibri"
        run.font.size = Pt(size_pt)
        run.bold = bold
        run.italic = italic
        run.font.color.rgb = color_rgb
    return p


def insert_page_break_before(paragraph):
    p = paragraph.insert_paragraph_before()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    run = p.add_run()
    run.add_break(docx.enum.text.WD_BREAK.PAGE)
    return p


def insert_figure_block_after(anchor_p, fig_num: int, png_name: str, caption: str, intro_text: str, interp_text: str, width_in: float = 6.1):
    """Inserta patrón completo de 4 pasos: Intro -> Imagen PNG HiDPI centrada -> Pie numerado -> Interpretación."""
    png_path = DIAG_DIR / png_name
    assert png_path.exists(), f"Missing rendered diagram: {png_path}"

    cur = anchor_p
    if intro_text:
        cur = insert_paragraph_after(cur, intro_text, space_before=6, space_after=6, size_pt=10.5, color_rgb=BODY_RGB)

    # Image paragraph (keep_with_next so image never detaches from caption!)
    p_img = insert_paragraph_after(cur, "", align=WD_ALIGN_PARAGRAPH.CENTER, space_before=4, space_after=3)
    p_img.paragraph_format.keep_with_next = True
    # Calculate safe height limit (max 6.8 in tall to fit cleanly on page)
    from PIL import Image
    with Image.open(png_path) as im:
        w_px, h_px = im.size
    aspect = h_px / max(w_px, 1)
    use_w = min(width_in, 6.2)
    if use_w * aspect > 6.6:
        use_w = 6.6 / aspect
    p_img.add_run().add_picture(str(png_path), width=Inches(use_w))

    # Caption paragraph
    p_cap = insert_paragraph_after(p_img, "", align=WD_ALIGN_PARAGRAPH.CENTER, space_before=2, space_after=8)
    r1 = p_cap.add_run(f"Figura {fig_num}. ")
    r1.font.name = "Calibri"
    r1.font.size = Pt(9.5)
    r1.bold = True
    r1.italic = True
    r1.font.color.rgb = SLATE_RGB
    r2 = p_cap.add_run(caption)
    r2.font.name = "Calibri"
    r2.font.size = Pt(9.5)
    r2.italic = True
    r2.font.color.rgb = MUTED_RGB

    cur = p_cap
    if interp_text:
        cur = insert_paragraph_after(cur, interp_text, space_before=2, space_after=8, size_pt=10.5, color_rgb=BODY_RGB)
    return cur


def standardize_all_tables(doc: docx.Document, skip_indices: set[int] | None = None):
    skip_indices = skip_indices or set()
    for ti, tbl in enumerate(doc.tables):
        if ti in skip_indices:
            continue
        set_table_borders(tbl, BORDER_HEX, sz="4")
        if not tbl.rows:
            continue
        # Detect if this is a 2-col key/value info table vs a standard multi-col header table
        first_texts = [c.text.strip().lower() for c in tbl.rows[0].cells]
        is_kv = len(tbl.columns) == 2 and any(k in first_texts[0] for k in ("empresa", "proyecto", "actor", "caso de uso"))
        for ri, row in enumerate(tbl.rows):
            set_row_cant_split(row)
            if ri == 0 and not is_kv:
                set_row_header(row)
            for ci, cell in enumerate(row.cells):
                set_cell_margins(cell, top=70, bottom=70, left=110, right=110)
                if ri == 0 and not is_kv:
                    set_cell_shading(cell, NAVY_HEX)
                elif is_kv and ci == 0:
                    set_cell_shading(cell, ZEBRA_HEX)
                elif ri > 0:
                    set_cell_shading(cell, ZEBRA_HEX if ri % 2 == 0 else "FFFFFF")
                for p in cell.paragraphs:
                    # CRITICAL FIX: Remove inherited paragraph/run <w:shd> so white header text is NEVER hidden by white shading!
                    pPr = p._p.find(qn("w:pPr"))
                    if pPr is not None:
                        for old_shd in pPr.findall(qn("w:shd")):
                            pPr.remove(old_shd)
                    p.paragraph_format.space_before = Pt(1)
                    p.paragraph_format.space_after = Pt(1)
                    p.paragraph_format.line_spacing = 1.12
                    for r in p.runs:
                        rPr = r._r.find(qn("w:rPr"))
                        if rPr is not None:
                            for old_rshd in rPr.findall(qn("w:shd")):
                                rPr.remove(old_rshd)
                        r.font.name = "Calibri"
                        if ri == 0 and not is_kv:
                            r.bold = True
                            r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
                            r.font.size = Pt(9.5)
                        else:
                            r.font.size = Pt(9.5)
                            if is_kv and ci == 0:
                                r.bold = True
                                r.font.color.rgb = NAVY_RGB
                            else:
                                r.font.color.rgb = BODY_RGB


def standardize_paragraphs_font(doc: docx.Document):
    """Homogeneiza Calibri en cuerpo y headings sin alterar colores de portada institucional ni títulos especiales."""
    for p in doc.paragraphs:
        t = p.text.strip()
        if not t:
            continue
        for r in p.runs:
            if r.font.name in (None, "Arial", "Consolas", "Times New Roman", "Cambria"):
                r.font.name = "Calibri"
            # Replace outdated "32 endpoints" wording with exact verified count
            if "32 endpoints" in r.text:
                r.text = r.text.replace("32 endpoints", "38 rutas HTTP (36 endpoints de negocio y 2 sondas)")
        # Improve heading hierarchy readability
        sname = p.style.name if p.style else ""
        if "Heading 1" in sname or "Título 1" in sname:
            p.paragraph_format.keep_with_next = True
            for r in p.runs:
                r.font.color.rgb = NAVY_RGB
        elif "Heading 2" in sname or "Título 2" in sname:
            p.paragraph_format.keep_with_next = True
            for r in p.runs:
                r.font.color.rgb = STEEL_RGB


def append_version_row(tbl, cols_values: list[str]):
    row = tbl.add_row()
    for ci, val in enumerate(cols_values):
        if ci < len(row.cells):
            row.cells[ci].text = val


def find_para(doc: docx.Document, prefix: str, contains: str | None = None):
    for p in doc.paragraphs:
        t = p.text.strip()
        if prefix and t.startswith(prefix):
            return p
        if contains and contains in t:
            return p
    return None


def insert_cover_logo_before_title(doc: docx.Document, title_prefix: str):
    tp = find_para(doc, title_prefix)
    if tp is not None and LOGO_PATH.exists():
        p_logo = tp.insert_paragraph_before()
        p_logo.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p_logo.paragraph_format.space_before = Pt(2)
        p_logo.paragraph_format.space_after = Pt(10)
        p_logo.add_run().add_picture(str(LOGO_PATH), width=Inches(2.3))


def update_cover_version_label(doc: docx.Document, new_label: str):
    for p in doc.paragraphs[:12]:
        if "Versión 2.0" in p.text or "Fecha: 21/11/2026" in p.text:
            for r in p.runs:
                if "Versión 2.0" in r.text:
                    r.text = r.text.replace("Versión 2.0", "Versión 3.0")
            if "Versión 3.0" not in p.text:
                p.text = new_label
                for r in p.runs:
                    r.font.name = "Calibri"
                    r.font.size = Pt(12)
                    r.bold = True
                    r.italic = True
            break


# ---------------------------------------------------------------------------
# DOCUMENT-SPECIFIC HANDLERS
# ---------------------------------------------------------------------------

def process_doc_01():
    doc = docx.Document(BDIR / "01 - PMO-Modelo Propuesta.docx")
    insert_cover_logo_before_title(doc, "Propuesta de servicios profesionales")
    update_cover_version_label(doc, "Fecha: 21/11/2026 | Versión 3.0 (Estandarizada Misión 2)")

    # Page break cleanly before Historial de versiones so table doesn't split on page 1
    p_hv = find_para(doc, "Historial de versiones")
    if p_hv:
        insert_page_break_before(p_hv)

    # Add v3.0 row to Historial de versiones (Table 0)
    append_version_row(doc.tables[0], [
        "21/11/2026", "3.0", "Danna Palencia y Jairo Molano", "Universidad Surcolombiana",
        "Estandarización visual Misión 2: portada armonizada, diagrama C4 Context, cronograma Gantt real y homogeneización tipográfica."
    ])

    # Enrich with Figure 1 (C4 Context) after "Estructura del flujo operativo requerido" bullet list -> before "Objetivos"
    p_obj = find_para(doc, "Objetivos")
    if p_obj:
        p_intro = insert_paragraph_before(
            p_obj,
            "Para sintetizar el posicionamiento del sistema frente a los distintos roles organizacionales y a los proveedores externos de Inteligencia Artificial bajo el modelo BYOK, la Figura 1 presenta el diagrama de contexto arquitectónico de CaseFlow AI.",
            space_before=8, space_after=6
        )
        insert_figure_block_after(
            p_intro, 1, "DIAG_01_01_c4_context.png",
            "Diagrama de Contexto del Sistema (C4 Context) — Actores, plataforma SPOC CaseFlow AI y proveedores LLM externos (BYOK).",
            "",
            "El diagrama evidencia el desacoplamiento total entre la operación diaria de las mesas de ayuda y los servicios externos de inferencia: los usuarios interactúan exclusivamente con la plataforma web, mientras el motor BYOK gestiona conexiones salientes TLS sin exponer credenciales ni imponer costos de inferencia al servidor central."
        )

    # Enrich with Figure 2 (Gantt Plan de trabajo) before "Personal y recursos"
    p_pr = find_para(doc, "Personal y recursos")
    if p_pr:
        p_intro2 = insert_paragraph_before(
            p_pr,
            "La ejecución incremental del proyecto desde el prototipo inicial hasta los Sprints 1–4, la auditoría RBAC, la Fase 1 de consolidación visual, la sustentación en INNOVASOFT IX y la continuidad operativa en servidor VPS se consolida visualmente en el cronograma de la Figura 2.",
            space_before=8, space_after=6
        )
        insert_figure_block_after(
            p_intro2, 2, "DIAG_01_02_gantt_plan_trabajo.png",
            "Cronograma real de ejecución por sprints e hitos verificados de CaseFlow AI (octubre – noviembre de 2026).",
            "",
            "Este cronograma refleja los entregables efectivamente ejecutados y verificados en el repositorio oficial, garantizando trazabilidad directa con los informes de cada iteración."
        )

    standardize_paragraphs_font(doc)
    standardize_all_tables(doc)
    out = OUT_DIR / "01 - PMO-Modelo Propuesta.docx"
    doc.save(out)
    print("SAVED:", out.name)


def process_doc_03():
    doc = docx.Document(BDIR / "03 - PMOI-Documento de requerimientos.docx")
    insert_cover_logo_before_title(doc, "Documento de requerimientos de software")
    update_cover_version_label(doc, "Fecha: 21/11/2026 | Versión 3.0 (Estandarizada Misión 2)")

    # Fix stale placeholder TOC XML entries ("Nombre de la funcionalidad 1/2/N")
    for elem in doc.element.body.iter():
        if elem.tag == qn("w:t") and elem.text:
            if "(Nombre de la funcionalidad 1)" in elem.text:
                elem.text = elem.text.replace("(Nombre de la funcionalidad 1)", "F01–F03: Autenticación, Mesas Multi-Tenant y RBAC")
            elif "(Nombre de la funcionalidad 2)" in elem.text:
                elem.text = elem.text.replace("(Nombre de la funcionalidad 2)", "F04–F05: Ciclo de Tickets, Triaje SLA y Bóveda BYOK")
            elif "(Nombre de la funcionalidad N)" in elem.text:
                elem.text = elem.text.replace("(Nombre de la funcionalidad N)", "F06–F07: Memoria IA, Copiloto, Gobernanza y UX Trimodal")
            elif "32 endpoints" in elem.text:
                elem.text = elem.text.replace("32 endpoints", "38 rutas HTTP (36 endpoints de negocio y 2 sondas)")

    # Page break cleanly before Historial de Versiones
    p_hv = find_para(doc, "Historial de Versiones")
    if p_hv:
        insert_page_break_before(p_hv)

    append_version_row(doc.tables[0], [
        "21/11/2026", "3.0", "Danna Palencia y Jairo Molano", "Universidad Surcolombiana",
        "Estandarización Misión 2: depuración de TOC, corrección a 38 rutas HTTP reales e inclusión de 3 diagramas técnicos (Mapa Funcional, Flujo Triaje/SLA y Trazabilidad SysML)."
    ])

    # Figure 1: Mindmap of Functional Modules before "Clases y características de usuarios"
    p_cl = find_para(doc, "Clases y características de usuarios")
    if p_cl:
        p_i1 = insert_paragraph_before(
            p_cl,
            "La arquitectura funcional especificada en este documento organiza los 23 requerimientos funcionales (RF-01 a RF-23) en siete dominios coherentes, cuya estructura jerárquica se ilustra en la Figura 1.",
            space_before=6, space_after=6
        )
        insert_figure_block_after(
            p_i1, 1, "DIAG_03_01_mindmap_modulos.png",
            "Mapa funcional de módulos y requerimientos (RF-01 a RF-23) de la plataforma CaseFlow AI.",
            "",
            "Esta taxonomía asegura cobertura integral desde la identidad y el gobierno multi-tenant hasta la operación diaria de tickets, la bóveda criptográfica BYOK y la experiencia trimodal."
        )

    # Figure 2: Requirement Diagram (SysML) before "Reglas de negocio"
    p_rn = find_para(doc, "Reglas de negocio")
    if p_rn:
        p_i2 = insert_paragraph_before(
            p_rn,
            "Para evidenciar la trazabilidad directa entre los requerimientos críticos del sistema, los componentes implementados en el backend y su mecanismo de verificación automatizada, la Figura 2 presenta el diagrama formal de requisitos.",
            space_before=6, space_after=6
        )
        insert_figure_block_after(
            p_i2, 2, "DIAG_03_03_trazabilidad_req.png",
            "Diagrama formal de requisitos críticos y su relación de satisfacción/verificación sobre los módulos de CaseFlow AI.",
            "",
            "Cada requisito crítico de seguridad, multi-tenancy, triaje y gobernanza de IA se encuentra vinculado a pruebas deterministas ejecutables en Pytest."
        )

    # Figure 3: Triage & SLA Business Rule Flowchart before "Requerimientos de interfaces externas"
    p_ie = find_para(doc, "Requerimientos de interfaces externas")
    if p_ie:
        p_i3 = insert_paragraph_before(
            p_ie,
            "La regla de negocio clave que gobierna la radicación desacoplada de prioridades (modo asistido con IA frente a modo manual autónomo con triaje rápido de personal técnico y evaluación SLA) se representa en el diagrama de flujo de la Figura 3.",
            space_before=6, space_after=6
        )
        insert_figure_block_after(
            p_i3, 3, "DIAG_03_02_flujo_triaje_sla.png",
            "Flujo operativo de reglas de negocio para radicación, triaje de prioridad (IA vs. Manual), control SLA y aprendizaje dinámico.",
            "",
            "Este flujo garantiza que ningún solicitante manipule artificialmente la prioridad de sus casos y que la mesa opere con plena autonomía incluso sin claves API de IA conectadas."
        )

    standardize_paragraphs_font(doc)
    standardize_all_tables(doc)
    out = OUT_DIR / "03 - PMOI-Documento de requerimientos.docx"
    doc.save(out)
    print("SAVED:", out.name)


def process_doc_08():
    doc = docx.Document(BDIR / "08 - PMO-Casos de Uso.docx")
    insert_cover_logo_before_title(doc, "Especificación de Casos de Uso")
    update_cover_version_label(doc, "Fecha: 21/11/2026 | Versión 3.0 (Estandarizada Misión 2)")

    # CRITICAL FIX: Clean stale placeholders in TOC SDT AND in all 16 CU tables ([Del caso de uso], Casos de uso relacionados.])
    for elem in doc.element.body.iter(qn("w:t")):
        if not elem.text:
            continue
        if "[Nombre de Actor 1]" in elem.text:
            elem.text = elem.text.replace("[Nombre de Actor 1]", "ACT-01 a ACT-04 — Actores del Sistema")
        if "[Nombre de Caso de Uso Nro. 1]" in elem.text:
            elem.text = elem.text.replace("[Nombre de Caso de Uso Nro. 1]", "CU-01 a CU-16 — Especificación de Casos de Uso")
        if "[Del caso de uso]" in elem.text:
            elem.text = elem.text.replace("[Del caso de uso]", "Caso de uso")
        if "Casos de uso relacionados.]" in elem.text:
            elem.text = elem.text.replace("Casos de uso relacionados.]", "Casos de uso relacionados.")
        if "El diagrama fuente en notación Mermaid se incluye a continuación para su renderizado visual en la entrega final:" in elem.text:
            elem.text = elem.text.replace(
                "El diagrama fuente en notación Mermaid se incluye a continuación para su renderizado visual en la entrega final:",
                "La Figura 1 presenta el diagrama oficial de casos de uso agrupado por dominios funcionales y actores del sistema:"
            )

    p_hv = find_para(doc, "Historial de Versiones")
    if p_hv:
        insert_page_break_before(p_hv)

    append_version_row(doc.tables[0], [
        "21/11/2026", "3.0", "Danna Palencia y Jairo Molano", "Universidad Surcolombiana",
        "Estandarización Misión 2: eliminación de código Mermaid y placeholders residuales, corrección de sombreado en encabezados PMO, inserción de Diagrama de Casos de Uso (PNG 3x) y Diagrama de Secuencia."
    ])

    # Keep actor/CU headings attached to their immediately following table!
    for p in doc.paragraphs:
        t = p.text.strip()
        if t.startswith(("ACT-0", "CU-", "Curso Normal", "Cursos Alternos", "Descripción de Actores", "Especificación de Casos de Uso")):
            p.paragraph_format.keep_with_next = True

    # Locate and REPLACE the raw Mermaid block (P017 containing "flowchart LR")!
    mermaid_p = None
    for p in doc.paragraphs:
        if "flowchart LR" in p.text and "ADM((Administrador))" in p.text:
            mermaid_p = p
            break
    assert mermaid_p is not None, "Could not locate raw Mermaid block in Doc 08!"

    # Insert Figure 1 right after mermaid_p, then REMOVE mermaid_p completely!
    insert_figure_block_after(
        mermaid_p, 1, "DIAG_08_01_casos_de_uso.png",
        "Diagrama de Casos de Uso de CaseFlow AI (CU-01 a CU-16) agrupado por dominios funcionales y actores del sistema.",
        "",
        ""
    )
    mermaid_p._element.getparent().remove(mermaid_p._element)

    # Add Figure 2 (Sequence Diagram) right before "Descripción de Actores"
    p_act = find_para(doc, "Descripción de Actores")
    if p_act:
        p_i2 = insert_paragraph_before(
            p_act,
            "Complementando la vista estática de casos de uso, la Figura 2 ilustra la interacción secuencial en tiempo real entre el Solicitante, la SPA React, la API FastAPI, la base de datos y el Agente de Soporte a través de los casos de uso CU-04, CU-05, CU-06 y CU-09.",
            space_before=8, space_after=6
        )
        insert_figure_block_after(
            p_i2, 2, "DIAG_08_02_secuencia_ticket_byok.png",
            "Diagrama de Secuencia del flujo integral de radicación, inspección segura, triaje, asistencia Copiloto (Human-in-the-Loop) y cierre.",
            "",
            "La secuencia confirma el aislamiento de notas internas (is_internal=True), el control RBAC en cada endpoint y la validación humana obligatoria sobre toda sugerencia generada por el Copiloto."
        )

    standardize_paragraphs_font(doc)
    standardize_all_tables(doc)
    out = OUT_DIR / "08 - PMO-Casos de Uso.docx"
    doc.save(out)
    print("SAVED:", out.name)


def process_doc_11():
    doc = docx.Document(BDIR / "11 - PMO-Plan de Pruebas de Software.docx")
    insert_cover_logo_before_title(doc, "Plan de Pruebas de Software")
    update_cover_version_label(doc, "Fecha: 21/11/2026 | Versión 3.0 (Estandarizada Misión 2)")

    p_hv = find_para(doc, "Historial de Versiones")
    if p_hv:
        insert_page_break_before(p_hv)

    append_version_row(doc.tables[0], [
        "21/11/2026", "3.0", "Danna Palencia y Jairo Molano", "Universidad Surcolombiana",
        "Estandarización Misión 2: corrección a 38 rutas HTTP reales, incorporación de Diagrama de Estrategia QA/Quality Gate y Matriz Visual de Riesgos de Calidad."
    ])

    # Figure 1: Strategy & Quality Gate before "Criterios de Aceptación o Rechazo"
    p_car = find_para(doc, "Criterios de Aceptación o Rechazo")
    if p_car:
        p_i1 = insert_paragraph_before(
            p_car,
            "La estrategia multinivel de aseguramiento de calidad adoptada por CaseFlow AI encadena verificaciones automatizadas desde pruebas unitarias puras hasta validación de despliegue en contenedores VPS, según se ilustra en la Figura 1.",
            space_before=6, space_after=6
        )
        insert_figure_block_after(
            p_i1, 1, "DIAG_11_01_estrategia_pruebas.png",
            "Estrategia integral de pruebas multinivel y Puerta de Calidad (Quality Gate) de CaseFlow AI.",
            "",
            "Cada nivel actúa como barrera de regresión obligatoria antes de autorizar el cierre de iteraciones o la publicación de entregables."
        )

    # Figure 2: Risk Quadrant Matrix before "Referencias"
    p_ref = find_para(doc, "Referencias")
    if p_ref:
        p_i2 = insert_paragraph_before(
            p_ref,
            "La priorización de los riesgos técnicos y de calidad evaluados en este plan se mapea por probabilidad e impacto en el cuadrante de la Figura 2.",
            space_before=6, space_after=6
        )
        insert_figure_block_after(
            p_i2, 2, "DIAG_11_02_matriz_riesgos.png",
            "Matriz de Riesgos de Calidad (Probabilidad vs. Impacto) priorizada para la ejecución de pruebas.",
            "",
            "Los riesgos de mayor criticidad (fuga de permisos RBAC y exposición de credenciales BYOK) recibieron cobertura prioritaria mediante pruebas dedicadas de regresión (test_role_permissions.py y test_desk_ai_vault.py)."
        )

    standardize_paragraphs_font(doc)
    standardize_all_tables(doc)
    out = OUT_DIR / "11 - PMO-Plan de Pruebas de Software.docx"
    doc.save(out)
    print("SAVED:", out.name)


def process_doc_12():
    doc = docx.Document(BDIR / "12 - Informe de Pruebas de Software.docx")

    # Preserve institutional FOR-TI-001 header table intact! Fix cover indentation & add CaseFlow logo cleanly
    p_title_sub = find_para(doc, "CaseFlow AI — Plataforma Inteligente")
    if p_title_sub and LOGO_PATH.exists():
        p_logo = p_title_sub.insert_paragraph_before()
        p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_logo.paragraph_format.space_before = Pt(6)
        p_logo.paragraph_format.space_after = Pt(10)
        p_logo.add_run().add_picture(str(LOGO_PATH), width=Inches(2.5))

    # Fix misaligned cover metadata lines (P007..P009) to centered clean Calibri
    for p in doc.paragraphs[:12]:
        if any(k in p.text for k in ("Neiva, Huila", "Aseguramiento de Calidad", "Elaboró:")):
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.left_indent = Inches(0)
            p.paragraph_format.first_line_indent = Inches(0)
            for r in p.runs:
                r.font.name = "Calibri"
                r.font.size = Pt(10.5)
                r.font.color.rgb = SLATE_RGB

    # Fix Index of Figures & Index of Tables text
    for p in doc.paragraphs:
        if p.text.strip() == "ÍNDICE DE tablas":
            p.text = "ÍNDICE DE TABLAS"
        elif "Imagen 1 - Gráfico de Incidentes por Criticidad" in p.text:
            p.text = "Figura 1. Distribución de las 27 pruebas automatizadas aprobadas por módulo (backend/tests/).\nFigura 2. Cobertura real de líneas (%) por módulo del backend frente al umbral mínimo del 80%.\nFigura 3. Distribución cuantitativa de las 20 incidencias registradas (DEF-01 a DEF-20) por severidad."

    # Update Version History table (Table 0)
    append_version_row(doc.tables[0], [
        "3.0", "21/11/2026", "Danna Palencia & Jairo Molano",
        "Estandarización Misión 2: alineación de portada FOR-TI-001, incorporación de gráficas reales de pruebas, cobertura (85%) e incidencias por severidad."
    ])

    # Figure 1: Test distribution bar chart before "INFORME DE PRUEBAS NO FUNCIONALES"
    p_nf = find_para(doc, "INFORME DE PRUEBAS NO FUNCIONALES")
    if p_nf:
        p_i1 = insert_paragraph_before(
            p_nf,
            "La distribución de las 27 pruebas funcionales y de integración aprobadas (100% de éxito) a través de los diez módulos de prueba de backend/tests/ se ilustra en la Figura 1.",
            space_before=6, space_after=6
        )
        insert_figure_block_after(
            p_i1, 1, "DIAG_12_02_estado_pruebas_bar.png",
            "Distribución de las 27 pruebas automatizadas aprobadas por archivo de prueba (Pytest en VPS, 21/11/2026).",
            "",
            "Todas las suites aprobaron sin fallos ni omisiones, cubriendo autenticación, mesas multi-tenant, bóveda BYOK, invitaciones, RBAC, tickets y copiloto contextual."
        )

    # Figure 2: Code coverage chart before "ESTADO DE INCIDENCIAS"
    p_inc = find_para(doc, "ESTADO DE INCIDENCIAS")
    if p_inc:
        p_i2 = insert_paragraph_before(
            p_inc,
            "En el ámbito de aseguramiento de calidad estructural, la Figura 2 muestra la cobertura real de sentencias medida por módulo (85% global sobre 1,345 sentencias, superando el requisito institucional del 80%).",
            space_before=6, space_after=6
        )
        insert_figure_block_after(
            p_i2, 2, "DIAG_16_01_cobertura_modulos.png",
            "Cobertura real de líneas (%) por módulo del backend frente al umbral mínimo del 80% (pytest-cov).",
            "",
            "Los módulos de dominio y seguridad (models, schemas, auth router, crypto_service y main) alcanzan 100%, mientras que la brecha en ai_service.py (25%) corresponde únicamente a las llamadas de red salientes HTTPS reales."
        )

    # Figure 3: Defect severity pie chart before "CONCLUSIONES"
    p_con = find_para(doc, "CONCLUSIONES")
    if p_con:
        p_i3 = insert_paragraph_before(
            p_con,
            "El comportamiento histórico de las 20 incidencias documentadas durante el ciclo completo de desarrollo (19 cerradas y verificadas; 1 abierta de severidad baja y carácter no bloqueante) se resume gráficamente en la Figura 3.",
            space_before=6, space_after=6
        )
        insert_figure_block_after(
            p_i3, 3, "DIAG_12_01_defectos_severidad_pie.png",
            "Distribución cuantitativa de las 20 incidencias registradas (DEF-01 a DEF-20) por nivel de severidad.",
            "",
            "El 100% de las incidencias de severidad Crítica (1) y Alta (8) fueron cerradas y verificadas con trazabilidad en Git y pruebas de regresión automatizadas."
        )

    standardize_paragraphs_font(doc)
    standardize_all_tables(doc)
    out = OUT_DIR / "12 - Informe de Pruebas de Software.docx"
    doc.save(out)
    print("SAVED:", out.name)


def main():
    process_doc_01()
    process_doc_03()
    process_doc_08()
    process_doc_11()
    process_doc_12()
    print("ALL 5 PMO WORD DOCUMENTS STANDARDIZED SUCCESSFULLY.")


if __name__ == "__main__":
    main()
