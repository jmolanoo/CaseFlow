# Documento 15: Pruebas de Unidad e Integración — CaseFlow AI

| Campo | Detalle |
| :---- | :---- |
| **Proyecto** | CaseFlow AI — Plataforma Inteligente Multi-Tenant de Mesas de Ayuda (BYOK) |
| **Institución** | Universidad Surcolombiana (USCO) — Programa de Ingeniería de Software |
| **Asignatura** | Ingeniería de Software – Electiva 1 |
| **Docente Supervisor y Product Owner** | Ing. Eduardo Martínez Vidal |
| **Equipo de Desarrollo** | Danna Nerieth Palencia & Jairo Molano Salgado |
| **Última Ejecución Verificada** | 21 de noviembre de 2026 (Entorno VPS Linux `nihon-server`) |
| **Resultado Real de la Suite** | **27 / 27 Pruebas Aprobadas (100% éxito, 0 fallidas, 8.73 segundos)** |
| **Versión Documental** | 2.0 (Actualizada desde Sprint 1 / 18 pruebas hacia suite completa de 27 pruebas) |

---

## 1\. Introducción

Este documento presenta el informe técnico completo de las **Pruebas de Unidad e Integración Automatizadas** de la plataforma **CaseFlow AI**, ejecutadas sobre el núcleo backend FastAPI (`backend/tests/`). A diferencia de la versión anterior en Drive (detenida en 18 pruebas del Sprint 1), esta versión refleja la totalidad de los once (11) archivos de prueba vigentes en el repositorio oficial (`https://github.com/jmolanoo/CaseFlow`) y su re-ejecución real verificada el 21 de noviembre de 2026 en el servidor VPS.

## 2\. Objetivos

- **Objetivo General:** Verificar de manera automatizada, reproducible y determinista el comportamiento correcto de cada módulo del backend de CaseFlow AI (autenticación, criptografía, bóveda BYOK aislada, mesas multi-tenant, invitaciones, miembros, RBAC, tickets, SLAs, memoria contextual y copiloto).  
- **Objetivos Específicos:**  
  1. Garantizar que cada incremento funcional cuente con pruebas automatizadas de unidad e integración sin regresiones.  
  2. Validar los controles de seguridad críticos (hashing Bcrypt, tokens JWT, cifrado Fernet, aislamiento de claves por mesa y rechazos HTTP 400/401/403).  
  3. Diferenciar con claridad las pruebas efectivamente ejecutadas en el backend de aquellas pendientes de automatización en el frontend.

## 3\. Alcance y Componentes Evaluados

La suite automatizada evalúa de forma directa los siguientes componentes de `backend/app/`:

- `app/auth.py` y `app/routers/auth.py` (registro, login, JWT y `/me`).  
- `app/services/crypto_service.py` y `app/main.py` (cifrado Fernet, `/` y `/api/health`).  
- `app/routers/ai_vault.py` y `app/services/ai_service.py` (estado, ping sintético, conexión, desconexión y aislamiento BYOK por mesa).  
- `app/routers/help_desks.py` (Onboarding Wizard, slug único, listado multi-tenant, toggle IA, invitaciones custom y gestión de miembros).  
- `app/routers/tickets.py` (creación, cálculo SLA, radicación sin prioridad, triaje manual `PATCH /priority`, asignación, comentarios, notas internas y cierre).  
- `app/routers/ai_context.py` (edición de contexto, ingesta retrospectiva, refinamiento, matriz `AIFeatureToggle` y endpoints `/copilot/*`).

## 4\. Estrategia, Metodología y Tipos de Pruebas

- **Metodología:** Desarrollo Guiado por Pruebas (**TDD**) combinado con pruebas de contrato HTTP sobre esquemas Pydantic v2.  
- **Tipos de Pruebas Seleccionados y Justificación:**  
  1. **Pruebas Unitarias Puras** (`test_crypto_roundtrip`): validan algoritmos criptográficos aislados sin dependencia de red ni BD.  
  2. **Pruebas de Integración API \+ Base de Datos** (`TestClient` \+ SQLite temporal administrada por `conftest.py`): validan la interacción completa entre enrutadores FastAPI, dependencias de autenticación, modelos SQLAlchemy y reglas de negocio.  
  3. **Pruebas de Seguridad y Autorización RBAC** (`test_role_based_permissions_matrix`, `test_members_and_custom_invitations_flow`): verifican que ningún rol no autorizado supere los controles HTTP 403/400.

## 5\. Entorno y Herramientas Utilizadas

| Componente | Versión / Especificación Verificada |
| :---- | :---- |
| **Servidor de Ejecución** | VPS `nihon-server` — Ubuntu 24.04.5 LTS x86\_64 (12 vCPU, 15 GiB RAM) |
| **Intérprete Python** | Python 3.12.3 (`/home/ubuntu/CaseFlow (Dev)/backend/venv/bin/python3`) |
| **Framework de Pruebas** | `pytest 9.2.0`, `pytest-cov 7.1.0`, `anyio 4.16.0` |
| **Cliente HTTP de Prueba** | `fastapi.testclient.TestClient` |
| **Aislamiento de BD** | SQLite limpia inicializada por `backend/tests/conftest.py` |
| **Comando Exacto Ejecutado** | `PYTHONDONTWRITEBYTECODE=1 ./venv/bin/pytest --cov=app --cov-report=term-missing -v` |

## 6\. Casos de Prueba Automatizados Ejecutados (27 Pruebas)

| \# | Archivo (`backend/tests/`) | Nombre de la Función de Prueba | Propósito Técnico Verificado | Resultado |
| :---: | :---- | :---- | :---- | :---: |
| 1 | `test_ai_context.py` | `test_context_and_retrospective_ingest` | Consulta/edición de memoria, ingesta retrospectiva (version \+1) y refinamiento de tickets | **PASSED** |
| 2 | `test_ai_vault.py` | `test_get_vault_status_empty` | Estado desconectado por defecto cuando no existen credenciales BYOK | **PASSED** |
| 3 | `test_ai_vault.py` | `test_ai_test_mock_key` | Validación controlada con clave sintética (`test-*`) y medición de latencia en ms | **PASSED** |
| 4 | `test_ai_vault.py` | `test_connect_ai_key` | Conexión, cifrado Fernet en BD y confirmación de estado conectado | **PASSED** |
| 5 | `test_ai_vault.py` | `test_disconnect_ai_key` | Desconexión segura y limpieza del estado de credenciales | **PASSED** |
| 6 | `test_auth.py` | `test_register_success` | Registro válido (HTTP 201), hash Bcrypt y emisión de JWT | **PASSED** |
| 7 | `test_auth.py` | `test_register_duplicate_email` | Rechazo de correo electrónico duplicado (HTTP 400\) | **PASSED** |
| 8 | `test_auth.py` | `test_login_success` | Verificación de credenciales válidas y entrega de token Bearer (HTTP 200\) | **PASSED** |
| 9 | `test_auth.py` | `test_login_wrong_password` | Rechazo seguro ante contraseña inválida (HTTP 401\) | **PASSED** |
| 10 | `test_auth.py` | `test_get_me_authenticated` | Lectura de perfil autenticado vía cabecera Bearer | **PASSED** |
| 11 | `test_auth.py` | `test_get_me_unauthorized` | Bloqueo de ruta protegida sin token (HTTP 401\) | **PASSED** |
| 12 | `test_copilot_and_gov.py` | `test_ai_toggles_and_governance` | Inicialización y persistencia de los 5 toggles de IA y políticas RBAC | **PASSED** |
| 13 | `test_copilot_and_gov.py` | `test_copilot_endpoints_and_dynamic_learning` | Sugerencia de respuesta, diagnóstico, resumen y aprendizaje dinámico al resolver | **PASSED** |
| 14 | `test_copilot_and_gov.py` | `test_ticket_assignment_and_sla_filtering` | Toma de caso (`PATCH /assign`) y filtros SLA (`on_time`, `at_risk`, `breached`) | **PASSED** |
| 15 | `test_crypto_and_health.py` | `test_crypto_roundtrip` | Integridad bidireccional `encrypt_key` / `decrypt_key` con Fernet | **PASSED** |
| 16 | `test_crypto_and_health.py` | `test_health_check` | Disponibilidad de sonda `/api/health` (HTTP 200\) | **PASSED** |
| 17 | `test_crypto_and_health.py` | `test_root_endpoint` | Metadatos de aplicación y listado de proveedores BYOK en `/` | **PASSED** |
| 18 | `test_desk_ai_vault.py` | `test_desk_isolated_ai_vault` | Aislamiento estricto de claves API BYOK independientes por `desk_slug` | **PASSED** |
| 19 | `test_help_desks.py` | `test_create_help_desk_wizard` | Creación atómica de mesa \+ categorías \+ prioridades SLA \+ contexto inicial | **PASSED** |
| 20 | `test_help_desks.py` | `test_create_help_desk_duplicate_slug` | Validación de unicidad del identificador `slug` (HTTP 400\) | **PASSED** |
| 21 | `test_help_desks.py` | `test_list_my_help_desks` | Listado multi-tenant con métricas operativas y rol del usuario | **PASSED** |
| 22 | `test_help_desks.py` | `test_get_help_desk_by_slug` | Consulta detallada de mesa, categorías y matriz de prioridades | **PASSED** |
| 23 | `test_help_desks.py` | `test_toggle_ai_help_desk` | Activación y desactivación del interruptor maestro de IA por administrador | **PASSED** |
| 24 | `test_members_and_invitations.py` | `test_members_and_custom_invitations_flow` | Invitaciones multi-rol, preview, `/join`, cambio de rol, bloqueo 403 y guardia de propietario | **PASSED** |
| 25 | `test_role_permissions.py` | `test_role_based_permissions_matrix` | Matriz completa RBAC (`admin` vs `agent` vs `requester`) y ocultamiento de notas internas | **PASSED** |
| 26 | `test_tickets.py` | `test_create_and_list_tickets` | Ciclo completo de tickets, filtros, comentarios, estados y diagnóstico de cierre | **PASSED** |
| 27 | `test_tickets.py` | `test_update_ticket_priority_and_unassigned_flow` | Radicación sin prioridad en mesa manual, triaje staff vía `PATCH /priority` y 403 a solicitante | **PASSED** |

## 7\. Evidencia Real de Ejecución (Salida Verificada en VPS — 21/11/2026)

```
============================= test session starts ==============================
platform linux -- Python 3.12.3, pytest-9.2.0, pluggy-1.7.0
rootdir: /home/ubuntu/CaseFlow (Dev)/backend
configfile: pytest.ini
testpaths: tests
plugins: anyio-4.16.0, cov-7.1.0
collected 27 items

tests/test_ai_context.py::test_context_and_retrospective_ingest PASSED    [  3%]
tests/test_ai_vault.py::test_get_vault_status_empty PASSED                [  7%]
...
tests/test_role_permissions.py::test_role_based_permissions_matrix PASSED [ 92%]
tests/test_tickets.py::test_create_and_list_tickets PASSED                [ 96%]
tests/test_tickets.py::test_update_ticket_priority_and_unassigned_flow PASSED [100%]

TOTAL: 1345 statements, 196 missed -> 85% coverage
======================= 27 passed, 177 warnings in 8.73s =======================
```

## 8\. Incidencias Identificadas Durante la Ejecución y Análisis

- **Cero fallos funcionales:** Las 27 pruebas ejecutadas aprobaron en 8.73 segundos sin errores ni pruebas omitidas (`0 failed, 0 skipped`).  
- **Advertencias registradas (`DEF-20`, no bloqueantes):** La salida reportó **177 warnings** provenientes principalmente de `class Config` (sintaxis Pydantic v1 en `config.py` y `schemas.py`), `sqlalchemy.ext.declarative.declarative_base()` en `database.py`, `datetime.datetime.utcnow()` en Python 3.12 y un aviso de `StarletteDeprecationWarning` en `TestClient`. Ninguna advertencia afecta el comportamiento funcional actual, pero quedan registradas formalmente para su migración técnica.

## 9\. Diferenciación: Pruebas Ejecutadas vs. Pruebas Pendientes

| Categoría | Estado Real | Evidencia |
| :---- | :---- | :---- |
| **Pruebas unitarias e integración Backend (Pytest)** | **Ejecutadas y Aprobadas (27/27)** | Salida verificada en VPS el 21/11/2026 (85% cobertura) |
| **Validación estática Frontend (`tsc && vite build`)** | **Ejecutada y Aprobada** | Build limpio en 2.24s sin errores TypeScript |
| **Pruebas unitarias de componentes React (Vitest/RTL)** | **Pendiente / No Implementada** | Sin suite automatizada en `frontend/` actualmente |
| **Pruebas HTTPX mockeadas para errores de red externa en `ai_service.py`** | **Pendiente / Planificada** | Cobertura actual de `ai_service.py`: 25% |

## 10\. Conclusiones y Recomendaciones

La suite backend de CaseFlow AI demuestra madurez técnica, estabilidad tras la migración a VPS y cumplimiento pleno de los criterios de la rúbrica (100% de pruebas aprobadas y 85% de cobertura). Se recomienda como siguientes pasos: (1) añadir pruebas con mocks HTTPX para las ramas de red de `ai_service.py`, (2) incorporar una suite automatizada de componentes frontend con Vitest/Playwright, y (3) eliminar los 177 warnings de deprecación (`DEF-20`).