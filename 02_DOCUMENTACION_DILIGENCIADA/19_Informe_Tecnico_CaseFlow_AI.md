# Documento 19: Informe Técnico Integral de Arquitectura y Continuidad — CaseFlow AI

| Campo | Detalle |
| :--- | :--- |
| **Proyecto** | CaseFlow AI — Plataforma Inteligente Multi-Tenant de Mesas de Ayuda (BYOK) |
| **Institución** | Universidad Surcolombiana (USCO) — Programa de Ingeniería de Software |
| **Asignatura** | Ingeniería de Software – Electiva 1 |
| **Docente Supervisor y Product Owner** | Ing. Eduardo Martínez Vidal |
| **Equipo de Desarrollo** | Danna Nerieth Palencia & Jairo Molano Salgado (Trabajo horizontal conjunto) |
| **Evento Objetivo** | INNOVASOFT IX Versión |
| **Fecha de Emisión** | 21 de noviembre de 2026 |
| **Versión del Software / Documento** | Software v1.0.0 (`88ab061`) | Documento v2.0 (Normalización Integral) |

---

## 1. Resumen Ejecutivo

**CaseFlow AI** es una plataforma web **Cliente-Servidor no monolítica** diseñada para centralizar la gestión de solicitudes, incidencias y mesas de ayuda multi-departamento bajo el principio de Punto Único de Contacto (**SPOC**). A lo largo de cuatro sprints incrementales, una auditoría de seguridad RBAC, una fase de consolidación de experiencia de usuario y marca (Fase 1) y la migración completa del entorno de desarrollo al servidor VPS Linux tras el agotamiento de cuota en GitHub Codespaces, el sistema evolucionó desde un prototipo SPA demostrativo hasta una solución contenerizada, probada y verificada.

Al corte del 21 de noviembre de 2026, el repositorio oficial (`https://github.com/jmolanoo/CaseFlow`, rama `main`, commit `88ab061`) se encuentra plenamente operativo en el servidor VPS (`nihon-server`), con **27/27 pruebas automatizadas aprobadas**, **85% de cobertura de código backend**, compilación frontend limpia (`tsc && vite build` en 2.24s) y contenedores Docker (`caseflow-backend` y `caseflow-frontend`) en estado **healthy**.

---

## 2. Arquitectura del Sistema y Decisiones Tecnológicas

### 2.1. Arquitectura Cliente-Servidor Desacoplada

| Capa | Tecnología Implementada | Responsabilidad Principal |
| :--- | :--- | :--- |
| **Frontend SPA** | React 18.3, TypeScript 5.6, Vite 5.4, Tailwind CSS 3.4, Framer Motion 11.11, Lucide React | Interfaz comercial trimodal (Claro, Oscuro Neutro, AMOLED), paleta Duo-Tone, 14 componentes modulares, enrutamiento reactivo por rol y cliente HTTP tipado (`src/api.ts`). |
| **Proxy / Servidor Web** | Nginx 1.31 Alpine (multi-stage Docker) | Entrega de bundle estático comprimido con Gzip en puertos `80` y `5173`, y proxy inverso `/api/* -> backend:8000`. |
| **Backend API REST** | Python 3.12, FastAPI >=0.115, Uvicorn ASGI, Pydantic v2 | 32 endpoints REST stateless bajo OpenAPI 3.1 (`/api/docs`), autenticación JWT HS256, autorización RBAC estricta y lógica de negocio. |
| **Persistencia ORM** | SQLAlchemy 2.0 + SQLite WAL (compatible PostgreSQL) | 11 tablas normalizadas con llaves foráneas `ON DELETE CASCADE`, persistidas en volumen Docker `/app/data/caseflow.db`. |
| **Seguridad y Criptografía** | Passlib + Bcrypt, PyJWT, Cryptography (`Fernet`) | Hashing de contraseñas, tokens Bearer firmados y cifrado simétrico de credenciales BYOK con clave derivada SHA-256. |
| **Conectividad IA (BYOK)** | `httpx.AsyncClient` (saliente TLS) + `ai_context.py` | Validación HTTPS real y medición de latencia contra Google Gemini, OpenAI y Anthropic Claude; motor contextual determinista sobre `HelpDeskContext` gobernado por `AIFeatureToggle`. |

### 2.2. Inventario Real de Endpoints REST Implementados (32 Endpoints)

| Enrutador (`backend/app/routers/`) | Prefijo | Cantidad | Operaciones Implementadas |
| :--- | :--- | :---: | :--- |
| `main.py` | `/` y `/api` | 2 | `GET /` (metadatos y proveedores BYOK), `GET /api/health` (sonda operativa) |
| `auth.py` | `/api/auth` | 3 | `POST /register`, `POST /login`, `GET /me` |
| `ai_vault.py` | `/api/ai/vault` | 4 | `GET /status`, `POST /test`, `POST /connect`, `DELETE /disconnect` (aislados por `desk_slug`) |
| `help_desks.py` | `/api/desks` | 12 | `GET ""`, `POST /wizard`, `GET /{slug}`, `PATCH /{slug}/ai-toggle`, `GET/PATCH/DELETE /{slug}/members/{user_id}`, `POST/GET/PATCH/DELETE /{slug}/invitations`, `GET /invitations/{code}/preview`, `POST /join` |
| `tickets.py` | `/api/desks/{slug}/tickets` | 7 | `POST ""`, `GET ""`, `GET /{code}`, `PATCH /{code}/priority`, `PATCH /{code}/status`, `PATCH /{code}/assign`, `POST /{code}/comments` |
| `ai_context.py` | `/api/desks/{slug}` | 9 | `GET/PUT /context`, `POST /context/ingest`, `POST /ai/refine-ticket`, `GET/PUT /ai/toggles`, `POST /tickets/{code}/copilot/{suggest-reply,diagnose,summary}` |

*(Total: 37 rutas HTTP registradas considerando endpoints base y routers bajo `/api`, de las cuales 35 corresponden a lógica de negocio bajo `/api/*` y 2 a sondas raíz/salud).*

---

## 3. Evolución Técnica Consolidada (Sprints 1–4, Auditoría RBAC, Fase 1 y VPS)

1. **Sprint 1 — Fundaciones y Contenerización:** Registro/login JWT, Bóveda BYOK cifrada, Onboarding Wizard en 4 pasos, sistema trimodal y Docker Compose (`1f4da5f`, `439d255`, `5e172a9`).
2. **Sprint 2 — Tickets, Contexto y Estética Software Craft:** Ciclo de vida de tickets, SLAs, comentarios, ingesta retrospectiva y purga de clichés visuales hacia Google Sans + Alex Brush + Duo-Tone (`0de81a6`, `216634e`, `922e9f2`).
3. **Sprint 3 — Consola de Agente, Copiloto y Gobernanza IA:** Filtros por riesgo de SLA (`on_time`, `at_risk`, `breached`), asignación rápida, Copiloto (sugerencia, diagnóstico, resumen), aprendizaje dinámico al resolver y matriz de 5 toggles RBAC (`c7819c4`).
4. **Sprint 4 — Multi-Tenancy Completo y Bóveda Aislada por Mesa:** Enlaces de invitación personalizados multi-rol (`HelpDeskInvitation`), flujo `JoinDeskModal` (`?join=`), gestión integral de miembros con bloqueo `403` y protección a `owner_id`, y migración de la bóveda BYOK a aislamiento por `help_desk_id` (`4865b43`).
5. **Auditoría RBAC y Siembra Empresarial:** Cierre de `DEF-19`, segregación estricta de pestañas administrativas y notas internas confidenciales, siembra de usuarios modelo (`admin@caseflow.co`, `soporte@caseflow.co`, `usuario@caseflow.co`) y suite `test_role_permissions.py` (`62f2ff6`).
6. **Fase 1 — Separación de Modales, Triaje Manual y Marca Oficial:** Reemplazo del modal monolítico por `TicketViewModal` (inspección íntegra y triaje staff `PATCH /priority`) y `TicketAttendModal` (atención formal), eliminación de elección de prioridad por solicitantes, botones pill (`rounded-full`), consistencia verídica del estado IA e integración del isotipo 3D vectorial oficial (`28f3310`, `a34c18d`).
7. **Continuidad en VPS y Normalización Documental (21/11/2026):** Traslado completo del entorno de desarrollo al VPS `nihon-server`, eliminación de 20 archivos `.pyc` rastreados en Git, actualización de `GEMINI.md` (`88ab061`), re-verificación de tests/build/Docker y normalización de los 19 documentos oficiales en Google Drive.

---

## 4. Métricas Técnicas Verificadas en Entorno VPS (21/11/2026)

| Indicador Técnico | Meta / Umbral | Resultado Real Medido | Estado |
| :--- | :---: | :---: | :---: |
| **Suite Backend (`pytest`)** | 100% Aprobadas | **27 / 27 PASSED (0 fallidas, 8.73s)** | **Aprobado** |
| **Cobertura de Líneas (`backend/app/`)** | > 80% | **85% (1,149 / 1,345 sentencias)** | **Superado** |
| **Compilación Frontend (`tsc && vite build`)** | 0 Errores | **0 Errores en 2.24s (423 kB JS / 115 kB gzip)** | **Aprobado** |
| **Salud Docker Compose (VPS)** | Contenedores `healthy` | `caseflow-backend` & `caseflow-frontend` **healthy** | **Aprobado** |
| **Proxy Inverso Nginx (`/api/health`)** | HTTP 200 | **HTTP 200 confirmado en puertos 8000 y 5173** | **Aprobado** |
| **Sincronización GitHub (`origin/main`)** | Push/Pull sin conflictos | Commit `88ab061` publicado y verificado | **Aprobado** |

---

## 5. Limitaciones Identificadas, Deuda Técnica y Hoja de Ruta

Con transparencia profesional, se documentan los elementos técnicos pendientes antes de un paso a producción masiva en internet:
1. **Despacho Generativo en Vivo en `ai_context.py`:** Conectar las llamadas generativas salientes contra Gemini/OpenAI/Claude usando las claves ya descifrables de la bóveda BYOK (manteniendo el motor determinista actual como fallback offline/manual).
2. **Endurecimiento de Seguridad para Exposición Pública:** Inyectar `SECRET_KEY` y `ENCRYPTION_KEY` desde secretos de entorno reales (no los defaults de `docker-compose.yml`), restringir `CORS allow_origins` a dominios autorizados y publicar tras terminación TLS/HTTPS.
3. **Remediación de `DEF-20`:** Migrar los 177 warnings de deprecación (`ConfigDict`, `sqlalchemy.orm.declarative_base`, `datetime.now(datetime.UTC)`) y hacer dinámico el timestamp de `/api/health`.
4. **Cobertura Adicional y Validación Externa:** Añadir mocks HTTPX para elevar cobertura de `ai_service.py` (actualmente 25%), implementar pruebas E2E frontend (Playwright/Vitest), ejecutar pruebas de carga, monitorear el espacio en disco del VPS (77% usado, 11 GiB libres) y formalizar el acta de validación con cliente piloto externo.
