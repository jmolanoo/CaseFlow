# Documento 14: Informe de Errores e Incidencias — CaseFlow AI

| Campo | Detalle |
| :---- | :---- |
| **Proyecto** | CaseFlow AI — Plataforma Inteligente Multi-Tenant de Mesas de Ayuda (BYOK) |
| **Institución** | Universidad Surcolombiana (USCO) — Programa de Ingeniería de Software |
| **Asignatura** | Ingeniería de Software – Electiva 1 |
| **Docente Supervisor y Product Owner** | Ing. Eduardo Martínez Vidal |
| **Equipo de Desarrollo** | Danna Nerieth Palencia & Jairo Molano Salgado |
| **Fecha de Corte** | 21 de noviembre de 2026 |
| **Versión Documental** | 2.0 (Trazabilidad 1:1 con Documento 17 — `17 - Reporte de Errores SW.xlsx`) |

---

## 1\. Introducción y Objetivo

El presente informe técnico documenta de manera estructurada, trazable y verificable el ciclo completo de las **veinte (20) incidencias, defectos y hallazgos técnicos** (`DEF-01` a `DEF-20`) identificados durante el desarrollo de los Sprints 1 a 4, la Auditoría RBAC, la Fase 1 de consolidación UX/triaje y la recuperación del entorno en servidor VPS.

Su objetivo es permitir a docentes, evaluadores e integrantes del equipo comprender con precisión qué ocurrió en cada incidencia, cuál fue su causa raíz, qué solución técnica se aplicó, cuál es la evidencia verificable de su corrección y qué hallazgos menores permanecen abiertos.

## 2\. Convención de Estados de Incidencias

Para garantizar rigor documental sin declarar falsamente resuelto ningún problema sin evidencia:

- **Identificado:** Problema registrado y reproducido, aún sin intervención de código.  
- **Investigado:** Causa raíz analizada y plan de corrección definido.  
- **Corregido:** Cambio aplicado en código fuente, pendiente de validación de regresión.  
- **Cerrado y Verificado:** Solución aplicada, respaldada por commit en Git y comprobada mediante pruebas automatizadas (`pytest`), compilación (`npm run build`), salud Docker o auditoría Quality Gate.

## 3\. Resumen Cuantitativo al Corte (21/11/2026)

| Clasificación | Total | Cerrado y Verificado | Identificado / Abierto |
| :---- | :---: | :---: | :---: |
| **Crítico** | 1 | 1 (`DEF-19`) | 0 |
| **Alto** | 8 | 8 (`DEF-01`, `DEF-02`, `DEF-08`, `DEF-10`, `DEF-13`, `DEF-14`, `DEF-16`, `DEF-17`) | 0 |
| **Medio** | 8 | 8 (`DEF-03`, `DEF-04`, `DEF-06`, `DEF-09`, `DEF-11`, `DEF-12`, `DEF-15`, `DEF-18`) | 0 |
| **Bajo / Deuda Técnica** | 3 | 2 (`DEF-05`, `DEF-07`) | 1 (`DEF-20` — Parcial / No Bloqueante) |
| **TOTAL** | **20** | **19 (95%)** | **1 (5% — No Bloqueante)** |

> **Nota de Conteo Exacto por Severidad:** Crítico (1: DEF-19), Alto (8: DEF-01, DEF-02, DEF-08, DEF-10, DEF-13, DEF-14, DEF-16, DEF-17), Medio (8: DEF-03, DEF-04, DEF-06, DEF-09, DEF-11, DEF-12, DEF-15, DEF-18), Bajo (3: DEF-05, DEF-07, DEF-20). Total exacto \= **20 incidencias** (19 Cerradas y Verificadas, 1 Identificada/Abierta).

---

## 4\. Fichas Técnicas Detalladas de Incidencias Críticas, Altas y Abiertas

### DEF-19 — Exposición de Pestañas Administrativas y Notas Internas a Roles No Administrativos

- **Contexto:** Auditoría de Seguridad y Roles Post-Sprint 4 (04/11/2026).  
- **Componente Afectado:** `frontend/src/components/WorkspaceView.tsx`, `backend/app/routers/tickets.py`, `backend/app/routers/ai_context.py`, `backend/app/routers/ai_vault.py`.  
- **Comportamiento Esperado:** Los roles `agent` y `requester` no visualizan ni pueden invocar módulos de administración; los solicitantes únicamente ven sus propios tickets y jamás acceden a notas internas (`is_internal=True`).  
- **Comportamiento Observado:** Pestañas de configuración sensible eran accesibles en vistas no administrativas y se requería endurecimiento de filtros y códigos HTTP 403 en el servidor.  
- **Pasos de Reproducción:** Iniciar sesión con un usuario de rol `requester` o `agent`, abrir un Workspace y consultar pestañas o endpoints de contexto, toggles, bóveda o tickets de terceros.  
- **Análisis de Causa Raíz:** Ausencia de renderizado condicional estricto por `desk.user_role === 'admin'` y validaciones incompletas de rol en endpoints de contexto y tickets.  
- **Impacto / Severidad / Prioridad:** Alto impacto en privacidad y seguridad multi-tenant \| **Severidad: Crítico \| Prioridad: Crítica**.  
- **Solución Aplicada:** Restricción de pestañas administrativas en `WorkspaceView.tsx` con auto-redirección a `'tickets'`, refuerzo de guards HTTP 403 en `tickets.py`, `ai_context.py` y `ai_vault.py`, y exclusión estricta de comentarios con `is_internal=True` para solicitantes.  
- **Validación Posterior y Evidencia:** Commit `62f2ff6` \+ prueba automatizada `tests/test_role_permissions.py::test_role_based_permissions_matrix` (PASSED en VPS el 21/11/2026).  
- **Estado Actual:** **Cerrado y Verificado**.

### DEF-16 — Colisión de Credenciales BYOK Globales entre Distintas Mesas de Ayuda

- **Contexto:** Evolución arquitectónica Sprint 3 \-\> Sprint 4 (03/11/2026).  
- **Componente Afectado:** `backend/app/models.py` (`UserAICredential`), `backend/app/routers/ai_vault.py`, `frontend/src/components/Dashboard.tsx`, `WorkspaceView.tsx`.  
- **Comportamiento Esperado:** Cada mesa de ayuda debe operar con su propia clave API y proveedor sin afectar otras mesas del mismo usuario.  
- **Comportamiento Observado:** Una sola credencial global configurada en el Dashboard se compartía entre todas las mesas, mezclando presupuestos y proveedores.  
- **Análisis de Causa Raíz:** La tabla `user_ai_credentials` solo tenía llave foránea a `user_id` sin columna `help_desk_id`.  
- **Impacto / Severidad / Prioridad:** Limitación crítica multi-tenant \| **Severidad: Alto \| Prioridad: Alta**.  
- **Solución Aplicada:** Se incorporó `help_desk_id` a `UserAICredential`, se adaptaron los endpoints `/api/ai/vault/*` con parámetro `desk_slug` y se reubicó la interfaz de bóveda dentro de cada Workspace.  
- **Validación Posterior y Evidencia:** Commit `4865b43` \+ `tests/test_desk_ai_vault.py::test_desk_isolated_ai_vault` (PASSED en VPS).  
- **Estado Actual:** **Cerrado y Verificado**.

### DEF-01 — Fallo de Healthcheck IPv4/IPv6 en Contenedor Frontend Nginx

- **Contexto:** Contenerización Docker Sprint 1 (03/11/2026).  
- **Componente Afectado:** `frontend/nginx.conf`, `frontend/Dockerfile`.  
- **Comportamiento Esperado:** `caseflow-frontend` alcanza estado `healthy` tras el arranque.  
- **Comportamiento Observado:** El healthcheck fallaba en Alpine al resolver `localhost` hacia IPv6 `::1` mientras Nginx solo escuchaba en IPv4.  
- **Análisis de Causa Raíz:** Ausencia de directivas `listen [::]:80;` y `listen [::]:5173;` y uso de `localhost` en lugar de `127.0.0.1` en `wget`.  
- **Impacto / Severidad / Prioridad:** Bloqueo de despliegue Docker \| **Severidad: Alto \| Prioridad: Alta**.  
- **Solución Aplicada:** Se habilitaron listeners IPv6 en `nginx.conf` y sonda explícita sobre `http://127.0.0.1:80/`.  
- **Validación Posterior y Evidencia:** Commit `5e172a9` \+ verificación viva en VPS (`caseflow-frontend: Up (healthy)`).  
- **Estado Actual:** **Cerrado y Verificado**.

### DEF-20 — Advertencias de Deprecación en Pytest, Timestamp Estático en `/api/health` y Archivos `.pyc` Rastreados

- **Contexto:** Recuperación de entorno VPS y auditoría técnica integral (21/11/2026).  
- **Componente Afectado:** `backend/app/config.py`, `backend/app/schemas.py`, `backend/app/database.py`, `backend/app/main.py`, `backend/app/routers/*.py` e índice Git.  
- **Comportamiento Esperado:** Ejecución limpia de Pytest sin advertencias de deprecación, fecha UTC dinámica en `/api/health` y repositorio libre de binarios `.pyc`.  
- **Comportamiento Observado:**  
  1. 20 archivos `.pyc` estaban rastreados en el repositorio Git generando suciedad en `git status` al correr pruebas.  
  2. `pytest` emite 177 warnings por sintaxis heredada (`class Config` en Pydantic v2, `declarative_base()` de SQLAlchemy 1.x y `datetime.datetime.utcnow()` en Python 3.12).  
  3. `GET /api/health` en `backend/app/main.py` devuelve el timestamp estático `"2026-11-03T17:05:00Z"`.  
- **Análisis de Causa Raíz:** Commits iniciales previos a `.gitignore` y adopción de sintaxis clásica Pydantic/SQLAlchemy/datetime.  
- **Impacto / Severidad / Prioridad:** No bloquea operación ni pruebas \| **Severidad: Bajo \| Prioridad: Baja**.  
- **Solución Aplicada (Parcial):** Los 20 archivos `.pyc` fueron eliminados del índice Git en el commit `88ab061` (verificado en VPS). La refactorización de los 177 warnings y del timestamp dinámico en `/api/health` permanece pendiente para la versión 1.1.0.  
- **Estado Actual:** **Identificado / Abierto (No Bloqueante — Remediación Parcial Aplicada)**.

---

## 5\. Catálogo Consolidado de Todas las Incidencias (`DEF-01` a `DEF-20`)

| ID | Descripción Resumida | Módulo | Severidad | Evidencia de Cierre / Estado |
| :---: | :---- | :---- | :---: | :---- |
| **DEF-01** | Fallo de healthcheck IPv4/IPv6 en Nginx | Docker / Nginx | Alto | **Cerrado y Verificado** (`5e172a9`, VPS healthy) |
| **DEF-02** | `node_modules` y artefactos rastreados en Git | Repositorio / Git | Alto | **Cerrado y Verificado** (`c0bba12`, `550308e`) |
| **DEF-03** | Falta de reenvío automático de puertos en Codespaces | `.devcontainer` | Medio | **Cerrado y Verificado** (`2e4237f`) |
| **DEF-04** | Solapamiento de iconos con placeholders en inputs | Frontend CSS | Medio | **Cerrado y Verificado** (`.craft-input-with-icon`) |
| **DEF-05** | Fondo azulado disonante en Modo Oscuro estándar | Frontend Tema | Bajo | **Cerrado y Verificado** (`216634e`, grises neutros) |
| **DEF-06** | Botones secundarios sin regla Duo-Tone | Frontend UX | Medio | **Cerrado y Verificado** (`216634e`) |
| **DEF-07** | Presencia de fuentes monoespaciadas (`font-mono`) | Frontend Tipografía | Bajo | **Cerrado y Verificado** (`28f3310`, Google Sans \+ Alex Brush) |
| **DEF-08** | Referencias universitarias en interfaz comercial | Frontend Copy | Alto | **Cerrado y Verificado** (`216634e`) |
| **DEF-09** | Tarjetas planas sin estructura Bento Grid | Frontend UI | Medio | **Cerrado y Verificado** (`216634e`) |
| **DEF-10** | Recuadros involuntarios en divisores `.border-hairline` | Frontend CSS | Alto | **Cerrado y Verificado** (`922e9f2`) |
| **DEF-11** | Tipografía cursiva `Caveat` informal y pequeña | Frontend Tipografía | Medio | **Cerrado y Verificado** (`922e9f2`, `Alex Brush`) |
| **DEF-12** | Palidez excesiva del color primario en Modo Claro | Frontend Paleta | Medio | **Cerrado y Verificado** (`922e9f2`, `#e11d48`/`#f43f5e`) |
| **DEF-13** | Ausencia de matriz de gobernanza de IA RBAC | Backend / IA | Alto | **Cerrado y Verificado** (`c7819c4`, `test_copilot_and_gov.py`) |
| **DEF-14** | Desconexión entre diagnóstico de cierre y memoria | Backend / Tickets | Alto | **Cerrado y Verificado** (`c7819c4`, aprendizaje dinámico) |
| **DEF-15** | Carencia de filtros y alertas de riesgo SLA | Frontend / Backend | Medio | **Cerrado y Verificado** (`c7819c4`, `sla_status`) |
| **DEF-16** | Colisión de credenciales BYOK globales entre mesas | Arquitectura BYOK | Alto | **Cerrado y Verificado** (`4865b43`, `test_desk_ai_vault.py`) |
| **DEF-17** | Falta de incorporación autónoma por enlaces multi-rol | Invitaciones | Alto | **Cerrado y Verificado** (`4865b43`, `test_members_and_invitations.py`) |
| **DEF-18** | Carencia de panel de administración de miembros | Seguridad Miembros | Medio | **Cerrado y Verificado** (`4865b43`, guards `owner_id`) |
| **DEF-19** | Exposición de módulos admin y notas internas a no-admin | Seguridad RBAC | **Crítico** | **Cerrado y Verificado** (`62f2ff6`, `test_role_permissions.py`) |
| **DEF-20** | 177 warnings de deprecación, `/api/health` estático y `.pyc` | Backend / Git | Bajo | **Identificado / Abierto** (`.pyc` corregido en `88ab061`; resto pendiente) |

## 6\. Conclusiones y Acciones Pendientes

- **Cero defectos críticos o altos abiertos:** El 100% de las incidencias críticas y altas (`DEF-01`, `DEF-02`, `DEF-08`, `DEF-10`, `DEF-13`, `DEF-14`, `DEF-16`, `DEF-17`, `DEF-19`) cuentan con solución verificada mediante commits trazables y pruebas automatizadas.  
- **Acción pendiente programada:** Resolver la parte remanente de `DEF-20` migrando esquemas a `ConfigDict`, `sqlalchemy.orm.declarative_base()`, `datetime.now(datetime.UTC)` y timestamp dinámico en `/api/health`.