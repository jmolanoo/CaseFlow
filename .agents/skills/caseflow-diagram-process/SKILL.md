---
name: caseflow-diagram-process
description: >-
  Especialista en diagramación de procesos, flujos operativos, secuencias e interacciones de CaseFlow AI con Mermaid v11.
  Usar para flowcharts, sequenceDiagram, stateDiagram-v2, user journey, sankey-beta y workflows de soporte, SLA e IA.
---

# Especialización: Procesos y Flujos (CaseFlow AI)

## 1. Propósito y Alcance
Convertir descripciones narrativas extensas de procesos operativos, protocolos de autenticación, ciclos de vida de tickets, flujos de triage IA, recorridos de usuario y pipelines de ejecución en representaciones visuales claras, precisas y verificables.

## 2. Selección del Tipo de Diagrama Mermaid

| Tipo de Proceso / Comportamiento | Tipo Mermaid | Cuándo Usarlo |
|---|---|---|
| Flujo de trabajo con decisiones, ramificaciones y excepciones | `flowchart TD` o `flowchart LR` | Radicación de tickets, triage IA vs manual, pipeline de pruebas/CI, gestión de incidencias |
| Intercambio cronológico entre actores, SPA, API, BD y LLM | `sequenceDiagram` | Autenticación JWT, radicación con triage BYOK, generación de borrador Copilot, ingesta retrospectiva |
| Ciclo de vida con estados finitos, eventos y guardas | `stateDiagram-v2` | Estados de un ticket (`open`, `in_progress`, `resolved`, `closed`), ciclo de vida de defectos/incidencias |
| Experiencia paso a paso del usuario con nivel de fricción | `journey` | Onboarding de mesa de ayuda, experiencia del solicitante vs agente |
| Distribución o volumen de flujos entre etapas (con datos reales) | `sankey-beta` | Distribución de casos por canal/estado o flujo de pruebas ejecutadas |

## 3. Estándar Visual Obligatorio
```yaml
---
config:
  theme: neutral
  fontFamily: '''Merriweather Variable'', serif'
---
```

Reglas de diseño de procesos:
- **Flowcharts:** Usar verbos en infinitivo o acción clara en nodos de proceso (`["Validar credenciales JWT"]`), preguntas cerradas en rombos de decisión (`{"¿Mesa tiene IA activa?"}`), y etiquetas explícitas en cada rama (`|Sí|`, `|No|`). Agrupar fases o roles en `subgraph` cuando mejore la lectura.
- **Sequence Diagrams:** Usar `actor` para humanos y `participant` para sistemas/servicios. Emplear `alt`/`else` para caminos alternos (p. ej. modo IA vs modo manual, error 401/403), `opt` para pasos opcionales, y `autonumber` cuando la documentación referencie los pasos por número.
- **State Diagrams:** Definir siempre estado inicial `[*]` y estado(s) terminal(es) `[*]`, nombrar cada transición con el evento o actor disparador, y usar estados compuestos solo si aportan claridad.
- **Sin ambigüedad:** Nunca dejar decisiones sin ambas salidas o nodos huérfanos.

## 4. Criterios de Calidad
1. Trazabilidad exacta con las reglas de negocio de CaseFlow AI (p. ej. el solicitante NO elige prioridad; en modo manual queda `"Sin prioridad asignada"` y el agente clasifica desde tablero; en modo IA la prioridad se asigna automáticamente vía BYOK).
2. Máximo 6 participantes por `sequenceDiagram` para garantizar legibilidad en página carta.
3. Mensajes breves y técnicos (evitar párrafos dentro de flechas).
4. Renderizar con `.agents/skills/caseflow-editorial-visual-design/scripts/render_mermaid.py` y verificar visualmente el PNG.

## 5. Ejemplo de Referencia (`stateDiagram-v2`)

```mermaid
---
config:
  theme: neutral
  fontFamily: '''Merriweather Variable'', serif'
---
stateDiagram-v2
    [*] --> Abierto : Solicitante radica ticket
    Abierto --> EnProgreso : Agente asume o atiende caso
    EnProgreso --> Resuelto : Agente registra diagnóstico y solución
    Resuelto --> EnProgreso : Reapertura por recurrencia
    Resuelto --> Cerrado : Confirmación de cierre / SLA cumplido
    Cerrado --> [*]
```
