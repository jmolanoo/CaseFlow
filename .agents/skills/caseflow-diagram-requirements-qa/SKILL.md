---
name: caseflow-diagram-requirements-qa
description: >-
  Especialista en diagramación de requisitos, casos de uso, trazabilidad, planificación y aseguramiento de calidad (QA)
  para CaseFlow AI con Mermaid v11. Usar para requirementDiagram, diagramas de casos de uso, flujos de pruebas,
  xychart-beta, pie, quadrantChart, gantt, timeline, kanban y mindmap.
---

# Especialización: Requisitos, Planificación y Pruebas (CaseFlow AI)

## 1. Propósito y Alcance
Representar de forma clara, trazable y rigurosa los requisitos funcionales/no funcionales, actores y casos de uso, planes y resultados de pruebas, cobertura de código, ciclo de incidencias, cronogramas por sprints y priorización del backlog de **CaseFlow AI**.

## 2. Selección del Tipo de Diagrama Mermaid

| Artefacto Documental | Tipo Mermaid Recomendado | Aplicación en CaseFlow AI |
|---|---|---|
| Requisitos y verificación trazable | `requirementDiagram` | Trazabilidad RF/RNF -> módulos del sistema -> suites `pytest` (Doc 03, Doc 11) |
| Mapa de Casos de Uso por Actor/Módulo | `flowchart LR` con `subgraph` por módulo y nodos ovalados `(["CU-XX"])` | Agrupación de actores (Admin, Agente, Solicitante, Motor IA) y casos de uso (Doc 08) |
| Estrategia y pirámide/pipeline de pruebas | `flowchart TD` o `block-beta` | Niveles de prueba (Unitarias, Integración, RBAC, E2E, Build Frontend) (Doc 11, Doc 15) |
| Cobertura de pruebas por módulo / evolución por sprint | `xychart-beta` | Porcentaje de cobertura por router/servicio, evolución de tests S1–S4 (Doc 12, Doc 16) |
| Distribución proporcional de tests o defectos | `pie` | Distribución de casos por estado (Aprobado/Fallido) o severidad de defectos (Doc 12, Doc 14) |
| Matriz de riesgos / priorización de requisitos | `quadrantChart` | Riesgos técnicos (Probabilidad vs Impacto) o Backlog (Esfuerzo vs Valor) (Doc 01, Doc 11) |
| Cronograma de sprints y fases | `gantt` o `timeline` | Plan de trabajo Sprints 1–4 hasta sustentación INNOVASOFT IX (Doc 01, Doc 19) |
| Organización de capacidades / módulos funcionales | `mindmap` | Mapa de alcance funcional del producto (Doc 01, Doc 02, Doc 03) |
| Flujo de estados de trabajo o incidencias | `kanban` o `stateDiagram-v2` | Ciclo de vida de defectos y seguimiento Scrum (Doc 14, Entregables) |

## 3. Estándar Visual Obligatorio
```yaml
---
config:
  theme: neutral
  fontFamily: '''Merriweather Variable'', serif'
---
```

Reglas específicas de Requisitos y QA:
- **Cero datos inventados:** Toda cifra en `xychart-beta`, `pie`, `gantt` o `quadrantChart` debe provenir directamente de la documentación oficial auditada o de ejecuciones reales verificadas (`pytest`, cobertura real, conteo real de RF/HU/CU/CP/defectos).
- En `requirementDiagram`, usar el campo exacto `verifymethod` (`test`, `inspection`, `analysis`, `demonstration`) y `risk` (`low`, `medium`, `high`). Mantener grupos de 4–6 requisitos por diagrama para evitar alargamiento vertical excesivo.
- En diagramas de casos de uso (`flowchart LR`), distinguir visualmente actores (rectángulos con borde sólido oscuro), frontera del sistema (`subgraph`) y casos de uso (nodos estadio `(["CU-01: ..."])`), usando flechas punteadas para `<<include>>` y `<<extend>>`.
- Complementar los diagramas con **matrices de trazabilidad en tabla** (RF ↔ HU ↔ CU ↔ CP ↔ Resultado) cuando el documento requiera consulta tabular exacta.

## 4. Criterios de Calidad
1. Consistencia numérica 100% entre texto, tablas y gráficas del mismo documento y entre documentos relacionados (p. ej. Doc 11, Doc 12, Doc 13, Doc 14, Doc 15, Doc 16, Doc 17).
2. Etiquetas en español técnico claro, sin abreviaturas crípticas sin definir.
3. Verificación visual del PNG renderizado mediante `.agents/skills/caseflow-editorial-visual-design/scripts/render_mermaid.py`.

## 5. Ejemplo de Referencia (`xychart-beta`)

```mermaid
---
config:
  theme: neutral
  fontFamily: '''Merriweather Variable'', serif'
---
xychart-beta
    title "Cobertura de Código por Módulo Backend (%)"
    x-axis ["auth", "tickets", "help_desks", "ai_vault", "copilot", "models"]
    y-axis "Cobertura (%)" 0 --> 100
    bar [95, 92, 90, 88, 86, 100]
```
