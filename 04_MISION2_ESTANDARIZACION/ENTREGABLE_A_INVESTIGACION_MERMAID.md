# ENTREGABLE A: Informe de Investigación Técnica de Mermaid y Estrategia de Renderizado

**Proyecto:** CaseFlow AI — Plataforma Inteligente Multi-Tenant de Mesas de Ayuda (BYOK)  
**Institución:** Universidad Surcolombiana (USCO) — Programa de Ingeniería de Software  
**Asignatura:** Ingeniería de Software – Electiva 1  
**Docente Supervisor y Product Owner:** Ing. Eduardo Martínez Vidal  
**Equipo de Trabajo:** Danna Nerieth Palencia & Jairo Molano Salgado  
**Fecha:** 21 de noviembre de 2026  

---

## 1. Propósito de la Investigación

Antes de intervenir cualquier documento oficial de CaseFlow AI en la Misión 2, se ejecutó una investigación técnica exhaustiva sobre la documentación oficial de **Mermaid.js** (`https://mermaid.js.org/`) y una verificación empírica real en el entorno operativo del proyecto (`@mermaid-js/mermaid-cli` v11.17.1 + motor `mermaid` v11.17.2) para establecer un criterio riguroso de selección de diagramas, un estándar visual homogéneo y una cadena determinista de renderizado vectorial y de alta resolución.

---

## 2. Catálogo de Tipos de Diagramas Investigados y Verificados Empíricamente (26/26)

Todos los tipos solicitados fueron consultados en la documentación oficial de Mermaid (`mermaid.js.org`) y **probados empíricamente** mediante compilación real con `mmdc` v11.17.1 en el servidor VPS (`nihon-server`, Node.js v20.20.2, Chromium Headless Puppeteer):

### 2.1. Diagramas de Procesos y Comportamiento

| Tipo de Diagrama | Palabra Clave | Estado en v11.17.2 | Capacidades Destacadas | Limitaciones y Criterio de Uso |
|---|---|---|---|---|
| **Flowchart** | `flowchart TD/LR` | Estable — **PASS** | Subgraphs anidados, formas semánticas (`[]`, `()`, `([])`, `{}`, `[()]`), estilos por clase, motores de enrutamiento **Dagre** y **ELK** (`layout: elk`). | En grafos muy densos (>20 nodos) Dagre genera cruces; activar `layout: elk` para arquitecturas o matrices complejas. |
| **Sequence Diagram** | `sequenceDiagram` | Estable — **PASS** | `actor` vs `participant`, `autonumber`, bloques `alt`/`else`/`opt`/`loop`, activación de líneas de vida y notas. | Mantener <=6 participantes por vista para preservar legibilidad al ancho de página carta. |
| **State Diagram** | `stateDiagram-v2` | Estable — **PASS** | Estados inicial/final `[*]`, transiciones etiquetadas, estados compuestos, bifurcaciones `<<choice>>` y notas. | Ideal para ciclos de vida finitos (tickets, incidencias); no usar para flujos con múltiples actores. |
| **User Journey** | `journey` | Estable — **PASS** | Secciones secuenciales, puntuación de fricción/satisfacción (1–5) y actores involucrados. | Estrictamente lineal; no admite ramificaciones ni bucles. |
| **Sankey** | `sankey-beta` | Beta — **PASS** | Flujos ponderados proporcionales (`Origen,Destino,Valor`). | Requiere datos cuantitativos reales; escaso control manual de etiquetas largas. |
| **Requirement Diagram** | `requirementDiagram` | Estable — **PASS** | Estándar SysML: `requirement`, `functionalRequirement`, `element`, `risk`, `verifymethod` (`test`, `inspection`, `analysis`, `demonstration`) y relaciones `satisfies`/`verifies`/`refines`. | Requiere clave exacta `verifymethod` (en minúsculas). Crece rápido en vertical; limitar a 4–6 requisitos por vista. |

### 2.2. Diagramas de Arquitectura y Estructura

| Tipo de Diagrama | Palabra Clave | Estado en v11.17.2 | Capacidades Destacadas | Limitaciones y Criterio de Uso |
|---|---|---|---|---|
| **C4 Context** | `C4Context` | Experimental estable — **PASS** | `Person`, `System`, `System_Ext`, `Enterprise_Boundary`, `Rel`. Respeta nivel 1 del modelo C4. | Enrutamiento automático rígido; usar textos breves y claros en descripciones. |
| **C4 Container** | `C4Container` | Experimental estable — **PASS** | `Container`, `ContainerDb`, `System_Boundary`, protocolos explícitos. | Ideal para vistas Cliente-Servidor (SPA, Proxy, API, BD, LLM). |
| **C4 Component** | `C4Component` | Experimental estable — **PASS** | `Component`, `Container_Boundary` para módulos internos. | Limitar a <=10 componentes para evitar recorte o exceso de anchura. |
| **C4 Dynamic** | `C4Dynamic` | Experimental estable — **PASS** | Relaciones numeradas secuenciales a nivel de contenedores. | Para trazas detalladas con `alt`/`else` preferir `sequenceDiagram`. |
| **C4 Deployment** | `C4Deployment` | Experimental estable — **PASS** | `Deployment_Node` anidados (VPS -> Docker -> Contenedor). | En topologías con múltiples subredes y puertos, `flowchart TB` + `layout: elk` ofrece mayor control visual. |
| **Architecture Diagram** | `architecture-beta` | Beta — **PASS** | `group`, `service` con íconos semánticos (`cloud`, `server`, `database`, `internet`), puertos direccionales (`:R --> L:`). | Etiquetas muy largas se comprimen; ideal para mapas compactos de servicios. |
| **Block Diagram** | `block-beta` | Beta — **PASS** | Disposición en grilla explícita (`columns N`), bloques con span (`a:2`). | Poco flexible para grafos con múltiples flechas cruzadas. |
| **Class Diagram** | `classDiagram` | Estable — **PASS** | Visibilidad (`+`, `-`, `#`), estereotipos (`<<Entity>>`, `<<Service>>`), multiplicidad y relaciones UML (`*--`, `o--`, `-->`, `..>`). | Con >10 clases llenas de atributos se vuelve diminuto en PDF; dividir en vista panorámica + vistas por subdominio. |
| **Entity Relationship** | `erDiagram` | Estable — **PASS** | Notación pata de gallo (`\|\|--o{`, `\|\|--\|\|`), columnas, tipos y llaves `PK`/`FK`/`UK`. | Aplicar misma regla modular: 1 ER panorámico limpio + subesquemas detallados con todas las columnas. |

### 2.3. Diagramas de Planificación y Organización

| Tipo de Diagrama | Palabra Clave | Estado en v11.17.2 | Capacidades y Uso Recomendado |
|---|---|---|---|
| **Gantt** | `gantt` | Estable — **PASS** | Cronogramas con secciones, fechas exactas, dependencias (`after`) e hitos (`milestone`). Ideal para Plan de Trabajo (Doc 01). |
| **Timeline** | `timeline` | Estable — **PASS** | Cronologías por iteración/hito sin necesidad de duraciones diarias rígidas. Ideal para evolución histórica (Doc 19). |
| **Mindmap** | `mindmap` | Estable — **PASS** | Jerarquía radial basada en indentación. Excelente para taxonomía de módulos y requisitos funcionales (Doc 03). |
| **Kanban** | `kanban` | Beta — **PASS** | Tableros por columnas de estado. Útil para flujos Scrum / tableros operativos. |
| **Quadrant Chart** | `quadrantChart` | Estable — **PASS** | Matriz 2x2 normalizada (`[0..1, 0..1]`). Ideal para Matriz de Riesgos de Calidad (Doc 11). |
| **Treemap** | `treemap-beta` | Beta — **PASS** | Rectángulos jerárquicos proporcionales a métricas numéricas. |

### 2.4. Diagramas de Información y Análisis

| Tipo de Diagrama | Palabra Clave | Estado en v11.17.2 | Capacidades y Uso Recomendado |
|---|---|---|---|
| **Pie Chart** | `pie` / `pie showData` | Estable — **PASS** | Proporciones exactas de categorías con valores visibles (p. ej., distribución de defectos por severidad en Docs 12 y 14). |
| **XY Chart** | `xychart-beta` | Beta — **PASS** | Gráficas cartesianas de barras (`bar`) y líneas (`line`). Ideal para cobertura por módulo y evolución de pruebas (Docs 12, 15, 16). |
| **Git Graph** | `gitGraph` | Estable — **PASS** | Estrategias de ramas, commits y merges (ilustrativo; no se sincroniza automáticamente con Git). |
| **Packet Diagram** | `packet-beta` | Beta — **PASS** | Campos binarios y protocolos de red a nivel de bits. |
| **Radar Diagram** | `radar-beta` | Beta — **PASS** | Comparación multivariable en ejes radiales (confirmado disponible en Mermaid 11.17.2 con sintaxis `axis` y `curve`). |

---

## 3. Capacidades Transversales y Hallazgos Críticos de Renderizado

1. **Configuración mediante YAML Frontmatter (Estándar Moderno v11):** Se adopta exclusivamente la cabecera YAML frontmatter (las directivas `%%{init:...}%%` están deprecadas desde v10.5+):
   ```yaml
   ---
   config:
     theme: neutral
     fontFamily: '''Merriweather Variable'', serif'
   ---
   ```
2. **Motores de Layout (`dagre` vs `elk`):** `@mermaid-js/layout-elk` está instalado junto a `mmdc` v11.17.1. Se selecciona `layout: elk` para diagramas arquitectónicos y de casos de uso complejos, minimizando cruces de aristas.
3. **Hallazgo Crítico Empírico — Recorte Tipográfico de `Merriweather Variable` y Solución Definitiva:**
   - Durante la prueba inicial de renderizado se detectó que inyectar `Merriweather Variable` únicamente mediante CSS externo provocaba que Mermaid calculara el ancho de los `<foreignObject>` con la fuente serif de respaldo (`Liberation Serif`, ~18% más estrecha), recortando las últimas letras de las etiquetas.
   - **Solución técnica implementada y verificada visualmente:**
     1. Instalación local oficial de `Merriweather-Variable.ttf` y `Merriweather-Italic-Variable.ttf` (Google Fonts) en `~/.local/share/fonts/merriweather/`.
     2. Registro de alias nativo en `~/.config/fontconfig/fonts.conf` mapeando `Merriweather Variable` -> `Merriweather`, verificado con `fc-match "Merriweather Variable"`.
     3. Hoja de estilo CSS estandarizada (`mermaid-neutral-merriweather.css`) con `foreignObject { overflow: visible !important; }`, fondo `#FFFFFF` y esquinas redondeadas discretas (`rx: 6px; ry: 6px`).
     4. Configuración Puppeteer (`puppeteer.json`) con `--no-sandbox`, `--disable-setuid-sandbox` y `--font-render-hinting=none` para compatibilidad completa con Ubuntu 24.04 AppArmor.

---

## 4. Herramientas Seleccionadas y Estrategia de Exportación Dual

- **Motor seleccionado:** `@mermaid-js/mermaid-cli` (`mmdc` **v11.17.1**, `mermaid` **v11.17.2**, `@mermaid-js/layout-elk`) automatizado mediante el script reutilizable `.agents/skills/caseflow-editorial-visual-design/scripts/render_mermaid.py`.
- **Estrategia Dual (SVG + PNG HiDPI):**
  - **SVG vectorial maestro (`*.svg`):** Conservado como activo técnico escalable junto al fuente `.mmd` en `04_MISION2_ESTANDARIZACION/03_DIAGRAMAS_MERMAID/`.
  - **PNG de alta resolución (`*.png`, escala `-s 3` ≈ 300 DPI, fondo `#FFFFFF`, recorte automático + margen equilibrado de 28 px vía Pillow):** Formato obligatorio para inserción en **Google Docs** (`gdocs mutate insert-image-from-file` rechaza SVG), **Microsoft Word (`.docx`)** y exportación a **PDF**, garantizando nitidez total sin dependencia de fuentes instaladas en el equipo lector y preservando el código fuente `.mmd` tanto en el repositorio técnico como en los metadatos `alt-description` de Google Docs.
