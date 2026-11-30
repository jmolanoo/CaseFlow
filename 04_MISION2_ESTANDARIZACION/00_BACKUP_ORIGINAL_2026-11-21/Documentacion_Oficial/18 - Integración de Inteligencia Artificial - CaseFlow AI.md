# Documento 18: Integración de Inteligencia Artificial — CaseFlow AI (Apartado Obligatorio)

| Campo | Detalle |
| :---- | :---- |
| **Proyecto** | CaseFlow AI — Plataforma Inteligente Multi-Tenant de Mesas de Ayuda (BYOK) |
| **Institución** | Universidad Surcolombiana (USCO) — Programa de Ingeniería de Software |
| **Asignatura** | Ingeniería de Software – Electiva 1 (Requisito Obligatorio Numeral 9 de Rúbrica) |
| **Docente Supervisor y Product Owner** | Ing. Eduardo Martínez Vidal |
| **Equipo de Desarrollo** | Danna Nerieth Palencia & Jairo Molano Salgado |
| **Evento de Sustentación** | INNOVASOFT IX Versión |
| **Fecha de Actualización** | 21 de noviembre de 2026 |
| **Versión Documental** | 2.0 (Alineada 100% con el código fuente real y puntos `a`–`o` de la rúbrica) |

---

## 1\. Introducción y Transparencia Arquitectónica

En cumplimiento estricto del numeral 9 de la rúbrica oficial de **Ingeniería de Software – Electiva 1**, este documento detalla tanto la **arquitectura de Inteligencia Artificial integrada en el producto CaseFlow AI** (modelo BYOK aislado por mesa, bóveda cifrada, memoria `Help Desk Context`, catálogo de prompts y gobernanza RBAC) como las **prácticas de ingeniería asistida por IA empleadas durante el desarrollo del software** (SDD, TDD, Gherkin, agentes, skills, MCP e higiene de contexto).

> **Declaración de Rigor y Estado Real en Código (21/11/2026):**  
> 

> - **Integración Saliente HTTPS Real (`backend/app/services/ai_service.py`):** La validación de claves API, la medición de latencia en milisegundos y el listado de modelos contra **Google Gemini** (`generativelanguage.googleapis.com/v1beta/models`), **OpenAI** (`api.openai.com/v1/models`) y **Anthropic Claude** (`api.anthropic.com/v1/models`) ejecutan peticiones HTTPS salientes reales mediante `httpx.AsyncClient` (con fallback controlado únicamente para claves de prueba `test-*`/`demo-*`), y el almacenamiento en `user_ai_credentials` cifra cada clave en reposo con **Fernet (AES-128-CBC \+ HMAC-SHA256 con clave derivada SHA-256)** de forma aislada por `help_desk_id`.  
> - **Motor Contextual de Asistencia (`backend/app/routers/ai_context.py`):** Los endpoints `/ai/refine-ticket`, `/context/ingest` y `/tickets/{code}/copilot/{suggest-reply,diagnose,summary}` operan actualmente mediante un **motor contextual determinista/heurístico grounded en los datos reales de BD** (`HelpDeskContext`, `Category`, `Priority` y tickets históricos resueltos) sujeto a los permisos reales de `AIFeatureToggle`. La arquitectura de prompts y la bóveda cifrada quedan listas para conectar el despacho generativo en vivo contra los LLMs en la siguiente iteración sin cambiar los contratos OpenAPI ni el frontend.

---

## 2\. Arquitectura de la Solución de IA en CaseFlow AI (BYOK Aislado por Mesa)

### 2.1. Justificación Económica y Soberanía de Datos

El modelo **BYOK (Bring Your Own Key / Account)** resuelve la fricción de costos de las plataformas SaaS tradicionales:

- **Costo de Inferencia para CaseFlow AI:** **\$0.00 USD**.  
- **Aislamiento Multi-Tenant:** Desde el Sprint 4, cada mesa de ayuda almacena y opera su propia credencial en `user_ai_credentials.help_desk_id`. Una organización puede conectar Google Gemini Free Tier en su mesa interna y OpenAI o Claude en una mesa externa sin colisiones.  
- **Operación Autónoma Sin IA (Fallback Elegante):** Si una mesa no conecta ninguna API Key, opera al 100% en modo manual (Onboarding Wizard, radicación sin prioridad asignada y triaje manual por personal técnico).

### 2.2. Diagrama de Flujo de Arquitectura IA (Notación Mermaid)

```
flowchart LR
    UI["Frontend SPA\n(Workspace / TicketAttendModal / TicketCreateModal)"] --> API["FastAPI REST API\n(RBAC + AIFeatureToggle Guards)"]
    API --> Vault["Bóveda BYOK por Mesa\n(crypto_service.py: Fernet + SHA-256)"]
    API --> ContextDB[("Help Desk Context (Markdown)\n+ Historial de Tickets")]
    API --> Outbound["AIService (httpx.AsyncClient)\nTLS 1.3 Saliente (Zero Ingress)"]
    Outbound -- "Validación HTTPS & Latencia (ms)" --> Gemini["Google Gemini API"]
    Outbound -- "Validación HTTPS & Latencia (ms)" --> OpenAI["OpenAI API"]
    Outbound -- "Validación HTTPS & Latencia (ms)" --> Claude["Anthropic Claude API"]
```

---

## 3\. Modelos LLM Soportados y Comparativa Técnica (Puntos `k` y `l` de la Rúbrica)

Los modelos configurados en `PROVIDER_MODELS` (`backend/app/services/ai_service.py`) se comparan bajo los parámetros técnicos solicitados por la rúbrica:

| Parámetro Técnico | Google Gemini 2.0 Flash (Recomendado) | Google Gemini 1.5 Pro | OpenAI GPT-4o Mini | OpenAI GPT-4o | Anthropic Claude 3.5 Haiku | Anthropic Claude 3.5 Sonnet |
| :---- | :---- | :---- | :---- | :---- | :---- | :---- |
| **ID en `ai_service.py`** | `gemini-2.0-flash` | `gemini-1.5-pro` | `gpt-4o-mini` | `gpt-4o` | `claude-3-5-haiku-20241022` | `claude-3-5-sonnet-20241022` |
| **Perfil (Fast vs Razonamiento)** | Fast / Baja latencia | Razonamiento / Contexto extenso | Fast balanceado | Razonamiento multimodal | Fast / Triaje rápido | Razonamiento técnico y redacción |
| **Ventana de Contexto (Ref.)** | 1,048,576 tokens | 2,097,152 tokens | 128,000 tokens | 128,000 tokens | 200,000 tokens | 200,000 tokens |
| **Multimodalidad** | Texto, Imagen, Audio, Video, PDF | Texto, Imagen, Audio, Video, PDF | Texto, Imagen | Texto, Imagen, Audio | Texto, Imagen | Texto, Código, Imagen |
| **Costo Ref. Input / Output (1M tok.)** | \$0.00 (Free Tier AI Studio) / Payg bajo | Payg / Tier gratuito limitado | \~\$0.15 / \$0.60 USD | \~\$2.50 / \$10.00 USD | \~\$0.80 / \$4.00 USD | \~\$3.00 / \$15.00 USD |
| **Costo para Plataforma CaseFlow** | **\$0.00 USD (BYOK)** | **\$0.00 USD (BYOK)** | **\$0.00 USD (BYOK)** | **\$0.00 USD (BYOK)** | **\$0.00 USD (BYOK)** | **\$0.00 USD (BYOK)** |
| **Uso Recomendado en CaseFlow** | Triaje y uso diario sin tarjeta | Auditoría de historiales largos | Mesas con cuota OpenAI | Casos complejos multimodales | Clasificación instantánea | Síntesis contextual y diagnósticos |
| **Riesgo de Alucinación y Mitigación** | Bajo con grounding estricto | Muy bajo en documentos largos | Bajo con JSON Schema | Muy bajo con system prompt | Bajo en tareas estructuradas | Muy bajo en análisis técnico |

> **Nota sobre Latencia:** En el código real (`ai_service.py`), la latencia (`latency_ms`) se mide dinámicamente en cada prueba real con `time.time()` sobre el endpoint `/models` del proveedor seleccionado; para pruebas sintéticas (`test-*`/`demo-*`) se retorna una latencia controlada de \~45 ms.

---

## 4\. Catálogo de Prompts del Sistema, Controles y Mitigación de Alucinaciones

### 4.1. Prompt de Refinamiento de Solicitudes (`radicacion_asistida`)

```
SYSTEM: Eres el motor de triaje de CaseFlow para la mesa "{help_desk_name}".
Analiza la solicitud basándote exclusivamente en las categorías y políticas vigentes:
{help_desk_context}
Categorías disponibles: {categories_json}
Reglas:
1. Propón un título claro de máximo 80 caracteres.
2. Sugiere la categoría más pertinente del catálogo existente (no inventes categorías).
3. Señala si faltan datos críticos para diagnosticar el incidente.
4. Responde estrictamente en JSON válido conforme al esquema AIRefineTicketResponse.
```

### 4.2. Prompt de Copiloto de Respuestas y Diagnóstico (`copiloto_respuestas` / `diagnostico_casos`)

```
SYSTEM: Eres el copiloto técnico de atención de incidentes de CaseFlow AI.
Contexto histórico aprobado de la mesa (versión {context_version}):
{help_desk_context}
Hilo del ticket {ticket_code}:
{ticket_thread}
Reglas de grounding y control:
- Mantén tono profesional, cordial e institucional.
- Fundamenta pasos únicamente en el contexto de la mesa y casos históricos resueltos.
- Si la solución no está sustentada en el contexto histórico, indícalo expresamente y sugiere escalación técnica; nunca fabriques procedimientos ni datos inexistentes.
- Toda salida requiere revisión y confirmación humana antes de enviarse al solicitante.
```

### 4.3. Mecanismos de Control y Gobernanza Implementados en Código

1. **Matriz RBAC de 5 Capacidades (`AIFeatureToggle` en `models.py` y `ai_context.py`):**  
   - `radicacion_asistida` (por defecto: solicitante, agente, admin).  
   - `copiloto_respuestas` (por defecto: solo agente y admin).  
   - `diagnostico_casos` (por defecto: solo agente y admin).  
   - `aprendizaje_resolucion` (por defecto: solo agente y admin).  
   - `resumen_ejecutivo` (por defecto: solicitante, agente, admin).  
   - Toda invocación pasa por `check_feature_permission()`, retornando `HTTP 403` si la función está desactivada globalmente o para el rol solicitante.  
2. **Higiene de Contexto (`Help Desk Context`):** La memoria de cada mesa se almacena en Markdown versionado (`help_desk_contexts.version`), editable por el administrador con vista previa y actualizable mediante ingesta retrospectiva (`POST /context/ingest`) o aprendizaje al resolver tickets (`PATCH /status`), limitando el volumen ingerido para prevenir saturación de la ventana de contexto.  
3. **Supervisión Humana Obligatoria (Human-in-the-Loop):** Ningún endpoint del copiloto modifica un ticket ni publica comentarios directamente; el agente revisa, edita y confirma explícitamente.

---

## 5\. Metodología y Buenas Prácticas de Ingeniería con IA Aplicadas al Proyecto (Puntos `a`–`o` de la Rúbrica)

| Punto Rúbrica | Práctica / Tecnología | Aplicación Real y Verificable en CaseFlow AI |
| :---: | :---- | :---- |
| **a** | **Spec-Driven Development (SDD)** | Contratos OpenAPI 3.1 y esquemas Pydantic v2 (`backend/app/schemas.py`, 259 sentencias, 100% cubiertas) definidos antes y durante la codificación, consultables en `/api/docs`. |
| **b, o** | **SDD \+ Agentes y Multiagentes** | Flujo de trabajo estructurado con separación de responsabilidades entre implementación, documentación PMO y revisión de calidad (Quality Gate). |
| **c** | **Uso de MCP / Plugins de Integración** | Integración operativa mediante herramientas CLI/plugins de Google Drive (`gdrive`) y Google Docs (`gdocs`) y GitHub CLI (`gh`) para sincronización directa de código y documentación oficial. |
| **d** | **TDD aplicado a IA y Backend** | Suite de 27 pruebas automatizadas en `backend/tests/` cubriendo bóveda BYOK (`test_ai_vault.py`, `test_desk_ai_vault.py`), contexto/ingesta (`test_ai_context.py`), copiloto/toggles (`test_copilot_and_gov.py`) y RBAC (`test_role_permissions.py`). |
| **e, f** | **Herramientas de Apoyo (NotebookLM / Notas / CLI)** | Uso de síntesis documental estructurada, `plan.md`, informes por sprint (`entregable sprint 1..4.md`) y trazabilidad continua de decisiones técnicas. |
| **g** | **Reglas de Proyecto (`GEMINI.md`)** | Archivo `/home/molano/CaseFlow/GEMINI.md` definiendo aislamiento de contexto, reglas institucionales, arquitectura no monolítica, BYOK, entorno VPS y normas de documentación en Drive. |
| **h** | **Criterios de Aceptación Gherkin** | 46 Historias de Usuario (`HU-CF-001` a `HU-CF-046`) documentadas con sintaxis formal *Dado / Cuando / Entonces* en `04 - Historias Usuario.xlsx`. |
| **i** | **Skills Especializados** | Dos skills propios versionados en `.agents/skills/`: `caseflow-qa-gate` (criterios de auditoría visual, funcional y técnica) y `caseflow-spec-docs` (reglas de sincronización PMO). |
| **j** | **Reglas de Buenas Prácticas** | Cero secretos en código fuente (`.gitignore`, `.env.example`), cifrado Fernet, hashing Bcrypt, validación RBAC en servidor y respaldo previo a cambios estructurales en Drive. |
| **m** | **FastAPI & Endpoints REST** | 32 endpoints estructurados en 5 routers (`auth`, `ai_vault`, `help_desks`, `tickets`, `ai_context`). |
| **n** | **Higiene de Contexto (Memoria y Verificación)** | Separación estricta de memoria del proyecto CaseFlow, verificación empírica antes de cerrar hitos y versionamiento limpio del `Help Desk Context`. |

