---
name: caseflow-editorial-visual-design
description: >-
  Especialista en diseño editorial unificado, visualización técnica y pipeline de renderizado Mermaid para CaseFlow AI.
  Usar para aplicar la Plantilla Maestra documental (portadas, control de versiones, tablas, tipografía),
  renderizar diagramas Mermaid con Merriweather Variable + tema neutral, e integrar imágenes nítidas en Google Docs, Word y PDF.
---

# Especialización: Diseño Editorial, Visualización y Renderizado (CaseFlow AI)

## 1. Propósito y Alcance
Unificar la identidad editorial y gráfica de **todos** los documentos oficiales de **CaseFlow AI** (plantillas PMO institucionales en Word/Excel y documentos técnicos en Google Docs/PDF), y proveer el pipeline determinista de renderizado de diagramas Mermaid a SVG y PNG de alta resolución.

## 2. Estándar Visual de Diagramas Mermaid
Configuración obligatoria en el frontmatter de **todos** los diagramas `.mmd`:

```yaml
---
config:
  theme: neutral
  fontFamily: '''Merriweather Variable'', serif'
---
```

### Paleta Neutral Permitida (variaciones discretas)
- **Fondo general:** `#FFFFFF`
- **Superficie primaria de nodo:** `#F4F4F5` (borde `#52525B`, texto `#18181B`)
- **Superficie secundaria / énfasis suave:** `#E4E4E7` (borde `#3F3F46`, texto `#18181B`)
- **Superficie destacada / encabezado o actor clave:** `#27272A` (borde `#18181B`, texto `#FFFFFF`) — usar con moderación.
- **Contenedores / Subgraphs:** `#FAFAFA` con borde punteado o sólido `#A1A1AA`.
- **Conectores y flechas:** `#3F3F46` (grosor 1.5px).
- **Prohibido:** Colores neón, arcoíris o paletas diferentes entre documentos.

### Pipeline Oficial de Renderizado
Ejecutar siempre mediante el script reutilizable:
```bash
/home/molano/.cache/caseflow-doc-tools/bin/python \
  /home/molano/CaseFlow/.agents/skills/caseflow-editorial-visual-design/scripts/render_mermaid.py \
  --input <archivo.mmd> --out-dir <directorio_salida> [--width 1400] [--scale 3]
```

Qué garantiza el script:
1. Verifica que el `.mmd` contenga el bloque frontmatter obligatorio (`theme: neutral` y `Merriweather Variable`).
2. Renderiza `.svg` (archivo maestro vectorial) y `.png` a escala `3x` (~300 DPI) con `mmdc` 11.17.1 + Puppeteer (`--no-sandbox`) + alias fontconfig `Merriweather Variable` -> `Merriweather-Variable.ttf`.
3. Recorta márgenes sobrantes y añade un margen blanco equilibrado de 28 px al PNG para una incrustación limpia sin bordes pegados.
4. Valida dimensiones y ausencia de errores de renderizado Mermaid.

## 3. Estándar Editorial de la Plantilla Maestra CaseFlow AI
- **Integración con plantillas institucionales PMO:**
  - En los 5 documentos Word PMO (`01`, `03`, `08`, `11`, `12`) y 5 libros Excel PMO (`04`, `05`, `06`, `13`, `17`), **se preservan intactos los logotipos, tablas oficiales y estructura institucional USCO/PMO**, homogeneizando tipografía, portadas, control de versiones, tablas y añadiendo diagramas renderizados de alta resolución.
  - En los 9 documentos técnicos de Google Docs (`02`, `07`, `09`, `10`, `14`, `15`, `16`, `18`, `19`) y los Entregables/Anexos sin plantilla previa, se aplica la **Plantilla Maestra Unificada CaseFlow AI**:
    1. **Portada institucional unificada** (Encabezado institucional USCO — Programa de Ingeniería de Software — Electiva 1, Lockup oficial CaseFlow AI, Título del documento, Código documental `CF-DOC-XX`, Versión, Fecha, Equipo horizontal: Danna Nerieth Palencia & Jairo Molano Salgado, Docente Supervisor & Product Owner: Ing. Eduardo Martínez Vidal, Evento: INNOVASOFT IX Versión).
    2. **Tabla de Información del Proyecto** (estandarizada con los mismos campos que las plantillas PMO).
    3. **Tabla de Control de Versiones** (Versión, Fecha, Autores, Descripción del Cambio, Estado).
    4. **Tabla de Aprobaciones** (cuando corresponda).
    5. **Cuerpo estructurado** (Introducción, Objetivos, Alcance, Desarrollo técnico con narrativa + tablas + figuras numeradas, Conclusiones, Referencias).
- **Jerarquía Tipográfica Unificada (Google Docs y Word):**
  - **Fuente principal:** `Calibri` / `Merriweather` (respetando la familia predominante de las plantillas PMO institucionales — verificar auditoría exacta de fuentes PMO en `01_DOCUMENTACION_FORMATOS/` antes de fijar la fuente final del cuerpo!).
  - **Colores editoriales sobrios:** Títulos primarios `#1F2937` / acento institucional sobrio `#334155` o el azul marino institucional de las plantillas PMO (fijado exactamente tras auditar las plantillas originales en `01_DOCUMENTACION_FORMATOS/`).
  - **Texto cuerpo:** `#202124`, 11 pt, interlineado 1.15, alineación izquierda/justificada limpia.
  - **Tablas:** Encabezado oscuro institucional con texto blanco en negrita, filas alternas sutiles (`#F8FAFC`), bordes `#CBD5E1` (0.5 pt), anchos proporcionales sin texto cortado.
- **Regla estricta de figuras:**
  - Estructura obligatoria: **(1) Párrafo introductorio -> (2) Imagen PNG renderizada nítida -> (3) Pie de figura numerado (`Figura N. Descripción específica del diagrama.`) -> (4) Interpretación / desarrollo técnico.**
  - **PROHIBIDO** dejar bloques de código Mermaid visibles en el documento final.
  - Los códigos fuente `.mmd` se conservan en el repositorio técnico (`04_MISION2_ESTANDARIZACION/02_MERMAID_SOURCES/` y también en el texto alternativo `--alt-description-file` de Google Docs cuando aplique).
  - Para Google Docs, insertar siempre PNG (`gdocs mutate insert-image-from-file`), nunca SVG.

## 4. Criterios de Verificación Visual
Antes de entregar un documento:
- Exportar el documento a PDF y renderizar **todas** sus páginas a PNG con `pymupdf`.
- Inspeccionar visualmente cada página: portada, encabezados/pies, tablas sin desbordes, saltos de página limpios, figuras nítidas y centradas, cero texto recortado y cero código Mermaid visible.
