# AGENTS.md — Reglas Operativas, Gobernanza de Contexto y Catálogo de Agentes de CaseFlow AI

> **Nota de Trazabilidad e Higiene Documental:**  
> Durante los Sprints 1 a 4, la Auditoría RBAC, la Fase 1 y la Misión 2, las reglas persistentes para agentes de IA operaron desde el archivo maestro `/home/molano/CaseFlow/GEMINI.md` y desde los ocho (8) paquetes de especialización en `/home/molano/CaseFlow/.agents/skills/*/SKILL.md`.  
> El presente archivo `AGENTS.md` fue formalizado el **21 de noviembre de 2026** (Misión 3: Auditoría Integral de Cumplimiento de Rúbricas) para satisfacer explícitamente el estándar `AGENTS.md` exigido en el literal `g)` del numeral 9 de la rúbrica oficial de **Ingeniería de Software – Electiva 1 (USCO)**, consolidando en un único contrato las reglas reales, restricciones, subagentes y procedimientos verificados del proyecto sin alterar `GEMINI.md`.

---

## 1. Identidad Institucional y Regla de Aislamiento Estricto de Contexto

1. **Aislamiento Absoluto del Proyecto (`Regla de Contexto Estricto`):**
   - **CaseFlow AI** es completamente independiente y separado de cualquier otro proyecto alojado en la misma estación o servidor.
   - Queda estrictamente prohibido mezclar roles, docentes, tablas, paletas cromáticas o referencias de otros sistemas.
2. **Datos Institucionales Oficiales:**
   - **Institución:** Universidad Surcolombiana (USCO) — Facultad de Ingeniería — Programa de Ingeniería de Software.
   - **Asignatura:** Ingeniería de Software – Electiva 1.
   - **Docente Supervisor y Product Owner:** **Ing. Eduardo Martínez Vidal** (`eduardo.martinez@usco.edu.co`).
   - **Evento de Sustentación:** **INNOVASOFT IX Versión** (19 de noviembre de 2026).
3. **Estructura Horizontal del Equipo de Desarrollo:**
   - **Integrantes:** **Danna Nerieth Palencia** y **Jairo Molano Salgado** (`u20222208068@usco.edu.co`).
   - **Regla Innegociable de Equipo:** El equipo trabaja bajo un modelo de **ingeniería conjunta y horizontal**, sin asignación de cargos jerárquicos individuales ni roles fragmentados (ambos integrantes co-desarrollan frontend, backend, pruebas automatizadas y documentación PMO).

---

## 2. Reglas de Arquitectura y Convenciones de Programación para Agentes

### 2.1. Arquitectura Cliente-Servidor No Monolítica
- **Frontend SPA (`frontend/`):** React 18.3 + TypeScript 5.6 + Vite 5.4 + Tailwind CSS 3.4 + Framer Motion 11.11 + Lucide React, servido en producción por Nginx 1.31 Alpine (`frontend/nginx.conf`) con proxy inverso `/api/* -> http://backend:8000/api/`.
- **Backend API REST (`backend/`):** Python 3.12 + FastAPI >= 0.115 + Uvicorn ASGI + SQLAlchemy 2.0 ORM + Pydantic v2 (`backend/app/schemas.py`), exponiendo **38 rutas HTTP operativas** (36 endpoints de negocio en 5 routers modulares: `auth.py`, `ai_vault.py`, `help_desks.py`, `tickets.py`, `ai_context.py`, más 2 sondas operativas `/` y `/api/health`).
- **Persistencia (`backend/app/models.py` y `database.py`):** 11 entidades relacionales normalizadas con integridad referencial (`ForeignKey(..., ondelete="CASCADE")`, `unique=True`, `index=True`, `nullable=False`), ejecutadas sobre SQLite en modo WAL (`/app/data/caseflow.db`) con compatibilidad directa con PostgreSQL mediante `DATABASE_URL`.

### 2.2. Reglas de Diseño Visual e Interfaz ("Software Craft Trimodal")
1. **Regla de 2 Tipografías Exclusivas en la UI Web:**
   - `Google Sans` para lectura general, formularios, tablas y métricas.
   - `Alex Brush` exclusivamente para acentos editoriales cursivos.
   - **Prohibición estricta:** Cero uso de tipografía monoespaciada (`font-mono`) en la interfaz de usuario comercial.
2. **Paleta Duo-Tone Estricta y Tres Modos Visuales:**
   - Modos soportados en vivo (`ThemeSelector.tsx`): **Modo Claro (`light`)**, **Modo Oscuro Neutro (`dark`)** y **Modo Oscuro AMOLED (`amoled`)**.
   - Color primario de marca: **Salmón / Fucsia** (`#E11D48` en Claro, `#F43F5E` en Oscuro/AMOLED).
   - Contraste estructural Duo-Tone: **Negro carbón (`#09090B`)** en Modo Claro y **Blanco puro (`#FFFFFF`)** en Modos Oscuros, sobre grises neutros sin tinte azulado (`#121214`, `#18181B`, `#232328`, `#000000`).
3. **Geometría y Ergonomía de Componentes:**
   - Todos los botones interactivos adoptan forma de píldora (`rounded-full`) con micro-interacción `hover:scale-105`.
   - Modales con animación de entrada/salida (`AnimatePresence`) y desenfoque de pantalla completa (`fixed inset-0 z-[100] backdrop-blur-md`).
   - Separación obligatoria de modales de tickets: `TicketViewModal.tsx` (consulta íntegra sin recortes y triaje rápido) y `TicketAttendModal.tsx` (atención técnica formal, notas internas `is_internal=True`, diagnóstico de cierre y Copiloto).
   - Los solicitantes (`requester`) **nunca eligen prioridad al radicar**; la prioridad es asignada automáticamente cuando la mesa tiene IA activa o mediante triaje rápido del personal técnico (`PATCH /api/desks/{slug}/tickets/{ticket_code}/priority`).

### 2.3. Reglas de Integración de Inteligencia Artificial (BYOK y Gobernanza RBAC)
1. **Bóveda BYOK Aislada por Mesa (`user_ai_credentials.help_desk_id`):**
   - Cada mesa de ayuda gestiona su propia credencial de API para **Google Gemini**, **OpenAI** o **Anthropic Claude**, cifrada en reposo con **Fernet (AES-128-CBC + HMAC-SHA256 con clave derivada SHA-256)** en `crypto_service.py`.
   - Validación saliente HTTPS real (`httpx.AsyncClient`, TLS, timeout 8s) y medición dinámica de latencia (`latency_ms`) en `ai_service.py`.
2. **Estado Verídico de IA (`check_desk_ai_active`):**
   - Una mesa solo se reporta con IA activa (`is_ai_active=True`) cuando simultáneamente `desk.is_ai_enabled == True` y posee una credencial activa en `user_ai_credentials`.
3. **Gobernanza Granular por Rol (`AIFeatureToggle`) y Supervisión Humana (`Human-in-the-Loop`):**
   - Las 5 capacidades (`radicacion_asistida`, `copiloto_respuestas`, `diagnostico_casos`, `aprendizaje_resolucion`, `resumen_ejecutivo`) validan permisos por rol (`requester`, `agent`, `admin`) en servidor (`check_feature_permission` -> `HTTP 403`).
   - Ninguna salida de asistencia modifica estados ni publica respuestas sin confirmación explícita de un operador humano.

---

## 3. Catálogo de Subagentes y Skills Reutilizables del Proyecto

### 3.1. Subagentes Definidos e Invocados en el Ciclo de Ingeniería (`define_subagent` / `invoke_subagent`)

| Subagente (`TypeName`) | Rol (`Role`) | Alcance y Responsabilidad Verificada | Permisos de Escritura |
|---|---|---|---|
| `quality-reviewer` | `Lead Quality Reviewer` | Auditoría obligatoria de cierre de Sprint (Quality Gate) verificando pruebas Pytest (>80% cobertura), compilación `tsc && vite build`, reglas UI Duo-Tone y sincronización PMO antes de emitir `[VEREDICTO: APROBADO 100%]`. | Solo lectura / Auditoría |
| `arch-diagrammer` | `Software Architecture Diagrammer` | Diseño y renderizado de diagramas de arquitectura C4 (`C4Context`, `C4Container`), despliegue VPS/Docker (`DIAG_10_01`, `DIAG_10_02`) y arquitectura BYOK (`DIAG_18_01`). | Escritura en `.mmd` / PNG |
| `process-diagrammer` | `Process & Workflow Diagrammer` | Diseño y renderizado de flujos de procesos, triaje/SLA (`DIAG_03_02`), secuencias BYOK y tickets (`DIAG_08_02`, `DIAG_18_02`), máquinas de estados (`DIAG_14_01`, `DIAG_19_02`) y User Journey (`DIAG_02_02`). | Escritura en `.mmd` / PNG |
| `data-diagrammer` | `Data Modeling Diagrammer` | Modelado estático UML de clases (`DIAG_07_01..03`) y diagramas Entidad-Relación pata de gallo (`DIAG_09_01..03`) verificados 1:1 contra `backend/app/models.py`. | Escritura en `.mmd` / PNG |
| `req-qa-diagrammer` | `Requirements & QA Diagrammer` | Diagramación de requisitos SysML (`DIAG_03_03`), casos de uso (`DIAG_08_01`), mapas funcionales (`DIAG_03_01`), Gantt (`DIAG_01_02`), timeline (`DIAG_19_03`), matriz de riesgos (`DIAG_11_02`) y gráficas Pytest/cobertura (`DIAG_12_*`, `DIAG_15_*`, `DIAG_16_*`). | Escritura en `.mmd` / PNG |
| `editorial-designer` | `Editorial Visual Designer` | Aplicación de la Plantilla Maestra documental (Calibri, paleta PMO `#1F497D`/`#365F91`, portadas unificadas, incrustación de PNG HiDPI 3x y purga de código Mermaid crudo). | Escritura documental |
| `independent-doc-auditor` | `Independent Document Auditor` | Auditor independiente de calidad documental (rúbrica ponderada 0–100 en 7 dimensiones y 6 condiciones críticas de veto automático, incluyendo inspección visual real de páginas PDF renderizadas a PNG). | Estrictamente solo lectura |

### 3.2. Skills Nativos Versionados en `/home/molano/CaseFlow/.agents/skills/`

1. `caseflow-qa-gate`: Protocolo estricto de Puerta de Calidad (diseño visual, separación de modales, triaje de prioridades, cobertura Pytest >80% y build frontend limpio).
2. `caseflow-spec-docs`: Procedimiento de documentación simultánea y sincronización continua de las 10 plantillas institucionales PMO (Word/Excel) y los 9 Google Docs técnicos.
3. `caseflow-diagram-architecture`: Reglas de diagramación C4, `architecture-beta` y topologías de despliegue en Mermaid v11.17.
4. `caseflow-diagram-process`: Reglas de diagramación para `flowchart`, `sequenceDiagram`, `stateDiagram-v2` y `journey`.
5. `caseflow-diagram-data`: Reglas de descomposición modular (vista panorámica + subesquemas legibles) para `classDiagram` y `erDiagram`.
6. `caseflow-diagram-requirements-qa`: Reglas para `requirementDiagram`, casos de uso, `gantt`, `timeline`, `quadrantChart`, `pie` y `xychart-beta`.
7. `caseflow-editorial-visual-design`: Plantilla Maestra editorial y pipeline determinista `scripts/render_mermaid.py` (`theme: neutral`, `Merriweather Variable`, SVG + PNG HiDPI 3x).
8. `caseflow-document-audit`: Rúbrica independiente 0–100 de auditoría documental y verificación visual página por página.

---

## 4. Procedimientos Obligatorios de Verificación y Sincronización Documental

1. **Verificación Empírica Previa a Cualquier Cierre:**
   - **Backend:** `cd /home/molano/CaseFlow/backend && PYTHONDONTWRITEBYTECODE=1 ./venv/bin/pytest --cov=app --cov-branch --cov-report=term-missing -v` (100% tests aprobados, cobertura de líneas > 80%).
   - **Frontend:** `cd /home/molano/CaseFlow/frontend && npm run build` (`tsc && vite build` con 0 errores).
   - **Contenedores:** `docker ps` verificando `caseflow-backend` y `caseflow-frontend` en estado `healthy` y `HTTP 200` en `/api/health`.
2. **Reglas de Documentación Oficial en Google Drive (`1fOxxIMx1X4v0kP6cjUhT_2Kx5HgNSQ5o`):**
   - Preservar íntegramente la estructura institucional de las 5 plantillas Word PMO (`01`, `03`, `08`, `11`, `12`) y las 5 plantillas Excel PMO (`04`, `05`, `06`, `13`, `17`).
   - Mantener los 9 documentos técnicos (`02`, `07`, `09`, `10`, `14`, `15`, `16`, `18`, `19`) como **Google Docs nativos** bajo la Plantilla Maestra unificada (prohibido subir archivos `.md` como entregables).
   - Mantener copias PDF individuales actualizadas de los 19 documentos solicitados por la rúbrica, verificando visualmente sus páginas renderizadas sin bloques de código Mermaid crudos ni marcadores residuales.
