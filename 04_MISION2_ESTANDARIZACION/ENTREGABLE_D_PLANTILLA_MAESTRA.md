# ENTREGABLE D: Plantilla Maestra y Estándar Editorial Unificado — CaseFlow AI

**Versión del Estándar:** 3.0 (Misión 2 — Estandarización Integral)  
**Fecha de Aprobación:** 21 de noviembre de 2026  
**Referencia Institucional Prioritaria:** Plantillas oficiales USCO / PMO en `01_DOCUMENTACION_FORMATOS/`  

---

## 1. Principio Rector de Armonización

Los formatos institucionales PMO originales (`CF - PMO-*.docx`, `CF - Informe-Pruebas-SW.docx` y los 5 libros Excel PMO) constituyen la **línea base prioritaria**. Ningún elemento institucional oficial (encabezado `La Oficina de Proyectos de Informática PMO`, cuadro `FOR-TI-001`, tablas obligatorias PMO) se elimina ni se altera arbitrariamente. Sobre su ADN visual se construye la **Plantilla Maestra Unificada** que profesionaliza e iguala todos los documentos del proyecto (Google Docs, Word, Excel y PDF).

---

## 2. Identidad Tipográfica y Cromática Unificada

### 2.1. Tipografía Editorial (Documentos)
- **Familia principal unificada:** **Calibri** (familia predominante en las plantillas institucionales PMO Word y Excel; se purgan mezclas accidentales de Arial, Carlito y Century Gothic).
- **Código / Rutas API / Comandos CLI breves:** **Consolas / Roboto Mono** 9 pt sobre sombreado suave `#F1F5F9` (jamás para código Mermaid, el cual está prohibido en documentos finales).
- **Tipografía exclusiva de diagramas Mermaid:** **`Merriweather Variable`, serif** con **`theme: neutral`** (Sección 3 obligatoria).

### 2.2. Paleta Editorial Institucional
| Elemento | Hexadecimal | Uso Editorial |
|---|---:|---|
| **Azul Marino Institucional PMO** | `#1F497D` | Título de portada, H1, encabezados de tabla, barra superior de portada |
| **Azul Acero Institucional PMO** | `#365F91` | Subtítulo de portada, H2, acentos y bordes destacados |
| **Pizarra Técnico** | `#334155` | H3, subtítulos de figuras/fichas |
| **Gris Carbón (Cuerpo)** | `#222222` | Texto de párrafos, listas y celdas de datos |
| **Gris Metadatos** | `#595959` | Encabezados/pies de página, pies de figura y notas al pie |
| **Fondo Cebra / Callout** | `#F4F7FA` / `#F1F5F9` | Filas pares de tablas y cajas de notas técnicas |
| **Borde Equilibrado de Tabla** | `#CBD5E1` | Líneas internas/externas de 0.5 pt |
| **Semántica QA (Aprobado / Parcial / Crítico)** | `#E6F4EA` / `#FEF7E0` / `#FCE8E6` | Celdas de estado en matrices de pruebas, RBAC y defectos |

### 2.3. Escala Jerárquica y Espaciado
- **Título Portada:** 22–24 pt, Negrita, `#1F497D`
- **Subtítulo Proyecto:** 13–14 pt, Negrita/Itálica, `#365F91`
- **Heading 1 (H1):** 15–16 pt, Negrita, `#1F497D` (`space_above: 16pt`, `space_below: 6pt`)
- **Heading 2 (H2):** 12.5–13 pt, Negrita, `#365F91` (`space_above: 12pt`, `space_below: 4pt`)
- **Heading 3 (H3):** 11 pt, Negrita, `#334155` (`space_above: 10pt`, `space_below: 3pt`)
- **Cuerpo de texto:** 11 pt, Regular, `#222222`, interlineado `1.15`, espacio posterior `5–6pt`
- **Texto en tablas:** 9.5–10 pt (encabezado 10 pt Negrita `#FFFFFF` sobre `#1F497D`)
- **Pie de figura / tabla:** 9.5 pt, Itálica con prefijo en Negrita (`Figura N. Descripción específica.`), centrado, `#475569`
- **Márgenes de página:** Carta (`21.59 × 27.94 cm`), márgenes equilibrados `2.0–2.5 cm` (ancho útil de texto e imágenes `16.5 cm` / `6.5 in`).

---

## 3. Estructura Obligatoria de Portada y Control Documental

### Página 1 — Portada Unificada
1. **Encabezado Institucional:** `UNIVERSIDAD SURCOLOMBIANA (USCO) · Programa de Ingeniería de Software · Ingeniería de Software – Electiva 1`
2. **Identidad Visual del Proyecto:** Lockup oficial `CaseFlow_Logo_Cover.png` centrado (limpio sobre fondo blanco).
3. **Bloque de Título:** Código Documental (`CF-DOC-XX`), Título del Documento (24 pt `#1F497D`) y Subtítulo del Proyecto (`CaseFlow AI — Plataforma Inteligente Multi-Tenant de Mesas de Ayuda con Arquitectura BYOK`).
4. **Ficha Compacta de Identificación en Portada:** Tabla limpia de 2 columnas con: Código, Versión (`3.0`), Fecha (`21 de noviembre de 2026`), Estado (`Aprobado — Estandarización Misión 2`), Evento (`INNOVASOFT IX Versión`).
5. **Bloque de Autoría y Supervisión:**
   - **Equipo de Co-Desarrollo (Horizontal):** Danna Nerieth Palencia & Jairo Molano Salgado
   - **Docente Supervisor y Product Owner:** Ing. Eduardo Martínez Vidal
6. **Salto de Página (`page-break`).**

### Página 2 — Control Documental Estandarizado
1. **Tabla de Información del Proyecto** (7 campos homologados con las plantillas PMO: Empresa/Institución, Proyecto, Código y Versión, Fecha de Preparación, Cliente / Validación, Docente Supervisor & Product Owner, Equipo de Co-Desarrollo).
2. **Tabla de Control de Versiones** (columnas: `Versión`, `Fecha`, `Responsables`, `Descripción del Cambio`, `Estado` — trazando v1.0 -> v2.0 -> v3.0 Misión 2).
3. **Tabla de Aprobaciones** (en documentos PMO y entregables formales).
4. **Salto de Página** hacia la Sección 1 del cuerpo técnico.

---

## 4. Reglas de Tablas, Figuras y Diagramas

1. **Integración Contextual de Figuras (Patrón de 4 pasos):**
   - (a) Párrafo introductorio explicando el concepto.
   - (b) Imagen PNG HiDPI (3x, `theme: neutral`, `Merriweather Variable`), centrada, ajustada al ancho útil sin deformación ni desborde de margen.
   - (c) Pie de figura numerado y descriptivo: `Figura N. Título específico del diagrama o gráfica.`
   - (d) Párrafo interpretativo o tabla complementaria.
2. **Prohibición Absoluta de Código Mermaid Visible:** Ningún documento final (Word, Google Doc o PDF) puede mostrar bloques `mermaid`, `flowchart`, `classDiagram`, `erDiagram`, `sequenceDiagram` o notas de borrador tipo *"Nota para Renderizado Visual"*.
3. **Continuidad de Tablas:** Encabezado de tabla marcado como repetible entre páginas (`w:tblHeader`), filas configuradas con `w:cantSplit` para evitar cortes a mitad de renglón, y anchos proporcionales (`auto-fit-tables` en Google Docs).
4. **Hojas de Cálculo Excel PMO:** Tipografía `Calibri` uniforme, encabezados `#1F497D` con texto blanco negrita, ajuste de texto (`wrap_text=True`), paneles inmovilizados, filas de título repetidas al imprimir y configuración `landscape` + `fitToWidth=1` (`fitToPage=True`) para exportación PDF sin particiones horizontales.
