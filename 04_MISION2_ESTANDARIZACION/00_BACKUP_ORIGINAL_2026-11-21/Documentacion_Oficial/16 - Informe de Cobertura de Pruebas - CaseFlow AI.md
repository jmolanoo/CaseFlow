# Documento 16: Informe de Cobertura de Pruebas — CaseFlow AI

| Campo | Detalle |
| :---- | :---- |
| **Proyecto** | CaseFlow AI — Plataforma Inteligente Multi-Tenant de Mesas de Ayuda (BYOK) |
| **Institución** | Universidad Surcolombiana (USCO) — Programa de Ingeniería de Software |
| **Asignatura** | Ingeniería de Software – Electiva 1 |
| **Docente Supervisor y Product Owner** | Ing. Eduardo Martínez Vidal |
| **Equipo de Desarrollo** | Danna Nerieth Palencia & Jairo Molano Salgado |
| **Fecha de Medición Verificada** | 21 de noviembre de 2026 (Entorno VPS Linux `nihon-server`) |
| **Meta de la Rúbrica** | Cobertura de código \> 80% |
| **Resultado Real Verificado** | **85% de Cobertura de Líneas (1,149 cubiertas / 1,345 totales — 196 no cubiertas)** |
| **Versión Documental** | 2.0 (Actualizada desde Sprint 1 / 90% con 18 pruebas hacia base completa de 1,345 sentencias) |

---

## 1\. Introducción y Objetivo

Este informe presenta la medición real y verificada de la **cobertura de sentencias (Statement Coverage)** alcanzada por la suite automatizada de pruebas (`pytest --cov=app --cov-report=term-missing`) sobre el código fuente integral del backend de **CaseFlow AI** (`backend/app/`). Reemplaza la versión desactualizada de Google Drive (que solo reflejaba el Sprint 1\) con los resultados reales medidos el 21 de noviembre de 2026 en el servidor VPS.

## 2\. Resultado Exacto de Cobertura por Módulo (Medición Real VPS)

| Módulo (`backend/app/`) | Sentencias (`Stmts`) | Omitidas (`Miss`) | Cobertura | Líneas No Cubiertas / Justificación Técnica |
| :---- | :---: | :---: | :---: | :---- |
| `app/__init__.py` | 0 | 0 | **100%** | Inicializador de paquete |
| `app/config.py` | 14 | 0 | **100%** | Configuración de variables y constantes verificada al 100% |
| `app/main.py` | 19 | 0 | **100%** | Montaje de routers, CORS, `/` y `/api/health` |
| `app/models.py` | 137 | 0 | **100%** | Las 11 entidades SQLAlchemy y sus relaciones cubiertas al 100% |
| `app/schemas.py` | 259 | 0 | **100%** | Todos los contratos Pydantic v2 cubiertos al 100% |
| `app/routers/__init__.py` | 0 | 0 | **100%** | Inicializador de paquete |
| `app/routers/auth.py` | 29 | 0 | **100%** | Registro, login y `/me` totalmente cubiertos |
| `app/services/__init__.py` | 0 | 0 | **100%** | Inicializador de paquete |
| `app/services/crypto_service.py` | 14 | 0 | **100%** | Derivación SHA-256 \+ cifrado/descifrado Fernet al 100% |
| `app/auth.py` | 39 | 5 | **87%** | Ramas excepcionales de token malformado o usuario inexistente (líneas 25, 42, 44–45, 49\) |
| `app/routers/ai_vault.py` | 85 | 14 | **84%** | Rutas de error ante proveedor inválido o desconexión sin registro previo |
| `app/routers/help_desks.py` | 261 | 49 | **81%** | Ramas defensivas de 404/403 secundarios y casos borde en invitaciones/miembros |
| `app/routers/tickets.py` | 197 | 40 | **80%** | Ramas de error por categoría/ticket inexistente y cálculo en casos borde de SLA |
| `app/routers/ai_context.py` | 216 | 45 | **79%** | Ramas heurísticas alternativas por palabras clave no disparadas simultáneamente |
| `app/database.py` | 31 | 10 | **68%** | Ramas de migración defensiva `ALTER TABLE` sobre bases SQLite heredadas |
| `app/services/ai_service.py` | 44 | 33 | **25%** | Llamadas HTTPX reales salientes hacia APIs externas (`gemini`, `openai`, `claude`, líneas 31–76) |
| **TOTAL (`backend/app/`)** | **1,345** | **196** | **85%** | **1,149 sentencias cubiertas — Supera el mínimo exigido (\>80%)** |

## 3\. Evidencia Textual de `pytest-cov` (Ejecución Real en VPS — 21/11/2026)

```
================================ tests coverage ================================
_______________ coverage: platform linux, python 3.12.3-final-0 ________________

Name                             Stmts   Miss  Cover   Missing
--------------------------------------------------------------
app/__init__.py                      0      0   100%
app/auth.py                         39      5    87%   25, 42, 44-45, 49
app/config.py                       14      0   100%
app/database.py                     31     10    68%   23-24, 30-33, 36-40
app/main.py                         19      0   100%
app/models.py                      137      0   100%
app/routers/__init__.py              0      0   100%
app/routers/ai_context.py          216     45    79%   62, 76, 107, 109, 114, 116, 118, 157-173...
app/routers/ai_vault.py             85     14    84%   23, 31, 72, 97, 104, 110, 133-137, 176...
app/routers/auth.py                 29      0   100%
app/routers/help_desks.py          261     49    81%   67, 69, 71, 216, 227, 244, 253, 271...
app/routers/tickets.py             197     40    80%   22, 31, 36, 89, 109-123, 159, 168...
app/schemas.py                     259      0   100%
app/services/__init__.py             0      0   100%
app/services/ai_service.py          44     33    25%   31-76
app/services/crypto_service.py      14      0   100%
--------------------------------------------------------------
TOTAL                             1345    196    85%
======================= 27 passed, 177 warnings in 8.73s =======================
```

## 4\. Evolución Histórica de Cobertura a lo Largo del Proyecto

| Hito / Iteración | Fecha | Pruebas Aprobadas | Sentencias Evaluadas | Cobertura Global | Observación Técnica |
| :---- | :---: | :---: | :---: | :---: | :---- |
| **Sprint 1** | 03/11/2026 | 18 / 18 | \~450 | 90% | Base inicial (Auth, Wizard, Bóveda básica) |
| **Sprint 2** | 03/11/2026 | 20 / 20 | 790 | 88% | Incorporación de tickets, comentarios e ingesta |
| **Sprint 3** | 03/11/2026 | 23 / 23 | 973 | 88% | Incorporación de Copiloto y matriz RBAC de toggles |
| **Sprint 4** | 03/11/2026 | 25 / 25 | 1,273 | 86% | Invitaciones multi-rol, miembros y BYOK por mesa |
| **Auditoría RBAC** | 04/11/2026 | 26 / 26 | \~1,280 | 86% | Adición de `test_role_permissions.py` |
| **Fase 1 y Verificación VPS** | 06/11 – 21/11/2026 | **27 / 27** | **1,345** | **85%** | Adición de triaje manual `PATCH /priority` y validación de consistencia IA |

## 5\. Análisis de Brechas y Cobertura Pendiente

1. **Núcleo de Dominio y Seguridad Blindado (80%–100%):** `models.py`, `schemas.py`, `auth.py`, `crypto_service.py`, `main.py`, `help_desks.py`, `tickets.py` y `ai_vault.py` superan todos el umbral del 80%.  
2. **Zona de Menor Cobertura (`ai_service.py` — 25%):** Las líneas 31–76 corresponden a los bloques `httpx.AsyncClient` que consultan endpoints externos reales de Gemini, OpenAI y Claude. Para evitar dependencias de red externa en la suite automatizada, las pruebas usan claves sintéticas (`test-*`). Esta brecha es conocida y fácil de elevar \>90% inyectando `respx` o `unittest.mock` sobre `httpx.AsyncClient`.  
3. **Frontend SPA (Sin Métrica de Cobertura de Líneas):** No se reporta ni inventa porcentaje de cobertura para `frontend/src/`, ya que el frontend no dispone actualmente de una suite Vitest/Istanbul; su verificación se realiza mediante compilación estricta TypeScript (`tsc && vite build`, 0 errores).

## 6\. Conclusiones y Recomendaciones

- **Cumplimiento de Rúbrica:** **APROBADO (85% \> 80%)** con 1,345 sentencias reales evaluadas y 0 pruebas fallidas.  
- **Recomendación Prioritaria:** Añadir pruebas unitarias con `AsyncMock` para `ai_service.py` (simulando respuestas HTTP 200, 401, 429 y `httpx.RequestError` para Gemini, OpenAI y Claude), lo cual elevaría la cobertura global del backend por encima del 88%.