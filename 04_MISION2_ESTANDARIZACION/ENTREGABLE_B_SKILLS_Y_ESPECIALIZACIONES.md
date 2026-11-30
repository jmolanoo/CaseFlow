# ENTREGABLE B: Catálogo de Skills Nativos y Subagentes Especializados

**Proyecto:** CaseFlow AI — Plataforma Inteligente Multi-Tenant de Mesas de Ayuda (BYOK)  
**Fecha:** 21 de noviembre de 2026  

---

## 1. Arquitectura de Separación de Responsabilidades

Para evitar que un único proceso genérico elabore, estandarice y apruebe simultáneamente todos los documentos y diagramas sin criterio especializado, se construyeron **seis (6) skills nativos reutilizables** en el repositorio oficial (`/home/molano/CaseFlow/.agents/skills/`) y **seis (6) subagentes especializados reales** registrados mediante el mecanismo nativo `define_subagent` de Antigravity.

| Especialización | Skill Nativo (`.agents/skills/`) | Subagente Nativo (`define_subagent`) | Responsabilidades Principales |
|---|---|---|---|
| **A. Arquitectura de Software** | `caseflow-diagram-architecture` | `arch-diagrammer` | C4 Context/Container/Component/Dynamic/Deployment, `architecture-beta`, `block-beta`, topología VPS/Docker y flujos BYOK. |
| **B. Procesos y Flujos** | `caseflow-diagram-process` | `process-diagrammer` | `flowchart`, `sequenceDiagram`, `stateDiagram-v2`, `journey`, `sankey-beta`, workflows RBAC, triaje, SLA y Copiloto. |
| **C. Modelado de Datos** | `caseflow-diagram-data` | `data-diagrammer` | `erDiagram`, `classDiagram`, validación 100% contra `models.py`/`schemas.py`, descomposición modular panorámica + detalle. |
| **D. Requisitos y Pruebas** | `caseflow-diagram-requirements-qa` | `req-qa-diagrammer` | `requirementDiagram`, Casos de Uso, `mindmap`, `gantt`, `timeline`, `quadrantChart`, `pie`, `xychart-beta` con datos reales Pytest. |
| **E. Diseño Editorial y Visualización** | `caseflow-editorial-visual-design` | `editorial-designer` | Plantilla Maestra unificada, tipografía, tablas, portadas, integración de imágenes PNG en Google Docs/Word/PDF y script `render_mermaid.py`. |
| **F. Auditoría Documental Independiente** | `caseflow-document-audit` | `independent-doc-auditor` | Revisión independiente (solo lectura) con rúbrica ponderada 0–100 (7 dimensiones), veto por fallas críticas e inspección visual real de PDFs/PNGs. |

*(Adicionalmente, se conservan activos los 2 skills previos del proyecto: `caseflow-qa-gate` y `caseflow-spec-docs`, sumando un total de **8 skills reutilizables** versionados en `.agents/skills/`.)*

---

## 2. Ubicación de Recursos y Procedimiento de Reutilización

### 2.1. Árbol de Skills Nativos
```text
/home/molano/CaseFlow/.agents/skills/
├── caseflow-diagram-architecture/SKILL.md
├── caseflow-diagram-process/SKILL.md
├── caseflow-diagram-data/SKILL.md
├── caseflow-diagram-requirements-qa/SKILL.md
├── caseflow-editorial-visual-design/
│   ├── SKILL.md
│   ├── resources/
│   │   ├── puppeteer.json
│   │   └── mermaid-neutral-merriweather.css
│   └── scripts/
│       └── render_mermaid.py
├── caseflow-document-audit/SKILL.md
├── caseflow-qa-gate/SKILL.md
└── caseflow-spec-docs/SKILL.md
```

### 2.2. Invocación del Pipeline de Renderizado Reutilizable
```bash
/home/molano/.cache/caseflow-doc-tools/bin/python \
  /home/molano/CaseFlow/.agents/skills/caseflow-editorial-visual-design/scripts/render_mermaid.py \
  --input <ruta_archivo_o_carpeta.mmd> \
  --out-dir <directorio_salida> \
  --width 1600 --scale 3
```

### 2.3. Flujo de Trabajo entre Especialistas
1. Los diagramadores especializados (`arch-diagrammer`, `process-diagrammer`, `data-diagrammer`, `req-qa-diagrammer`) verifican el código real del repositorio, redactan el `.mmd` con el frontmatter obligatorio, renderizan SVG+PNG mediante `render_mermaid.py` e inspeccionan visualmente cada PNG.
2. El especialista editorial (`editorial-designer`) integra los PNGs en las plantillas unificadas (Google Docs, Word `.docx`, Excel `.xlsx` y PDFs), elimina todo código Mermaid visible y preserva el código fuente en `03_DIAGRAMAS_MERMAID/sources/`.
3. El auditor independiente (`independent-doc-auditor`) — que **nunca modifica documentos** — evalúa cada lote contra el respaldo original, verifica ausencia de código Mermaid, inspecciona visualmente las páginas PDF renderizadas a PNG y emite el dictamen formal (`APROBADO` o `DEVUELTO A CORRECCIÓN`).
