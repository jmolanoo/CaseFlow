<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./docs/assets/hero-brand-dark.png">
    <source media="(prefers-color-scheme: light)" srcset="./docs/assets/hero-brand-light.png">
    <img src="./docs/assets/hero-brand-light.png" alt="CaseFlow — Plataforma Multi-Tenant de Mesas de Ayuda y BYOK IA" width="100%">
  </picture>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/React-18_%2B_TypeScript-18181b?style=for-the-badge&logo=react&logoColor=f43f5e" alt="React 18 TypeScript"/>
  <img src="https://img.shields.io/badge/FastAPI-Python_3.12-f43f5e?style=for-the-badge&logo=fastapi&logoColor=ffffff" alt="FastAPI Python 3.12"/>
  <img src="https://img.shields.io/badge/SQLite-SQLAlchemy_2-18181b?style=for-the-badge&logo=sqlite&logoColor=f43f5e" alt="SQLite SQLAlchemy"/>
  <img src="https://img.shields.io/badge/Docker-Compose-f43f5e?style=for-the-badge&logo=docker&logoColor=ffffff" alt="Docker Compose"/>
  <img src="https://img.shields.io/badge/IA_Real-BYOK_Universal-18181b?style=for-the-badge&logo=openai&logoColor=f43f5e" alt="IA BYOK Universal"/>
  <img src="https://img.shields.io/badge/Auth-Google_OAuth_%2B_OTP-f43f5e?style=for-the-badge&logo=google&logoColor=ffffff" alt="Google OAuth y OTP"/>
  <a href="https://github.com/jmolanoo/CaseFlow/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/jmolanoo/CaseFlow/ci.yml?branch=main&style=for-the-badge&logo=githubactions&logoColor=white&label=CI" alt="CI Status"/></a>
  <a href="https://github.com/jmolanoo/CaseFlow/actions/workflows/ci.yml"><img src="https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/jmolanoo/CaseFlow/badges/coverage.json&style=for-the-badge" alt="Cobertura"/></a>
</p>

<p align="center">
  <strong>CaseFlow</strong> es una plataforma multi-tenant de mesas de ayuda diseñada para llevar la operación de soporte de principio a fin: múltiples organizaciones aisladas por espacio (<code>slug</code>), acuerdos <strong>SLA reales</strong> con pausa automática, consola unificada <em>Split-View</em>, <strong>bóveda BYOK universal agnóstica de proveedor</strong> (solo IA real con clave verificada, cero simulaciones), memoria organizacional viva, <strong>Google OAuth 2.0</strong>, verificación <strong>OTP por correo</strong> y temas Duo-Tone (<strong>Claro</strong>, <strong>Oscuro</strong> y <strong>Oled</strong>).
</p>

---

## Demo en Acción

<p align="center">
  <img src="./docs/assets/demo.gif" alt="Recorrido completo de CaseFlow en vivo" width="100%">
</p>

<p align="center">
  <a href="./docs/demo-caseflow.mp4"><strong>▶ Ver recorrido completo en HD (MP4 · 46 s)</strong></a>
  <br>
  <sub>Landing Duo-Tone y selector Claro / Oscuro / Oled · Acceso y Google OAuth · Dashboard y Bóveda Global BYOK · Consola Split-View de tickets (`CF-002`) · Equipo, Memoria Viva y Gobernanza RBAC</sub>
</p>

---

## Funcionalidades Insignia

<table>
  <tr>
    <td width="50%" valign="top">
      <h3>🤖 Bóveda BYOK Universal &amp; Copiloto IA Real</h3>
      <ul>
        <li><strong>Detección automática de proveedor:</strong> conecta cualquier API Key real (OpenAI, Google Gemini, Anthropic Claude, OpenRouter, Groq, DeepSeek, xAI, Mistral, Together, Fireworks, Cerebras, HuggingFace, Cohere, Perplexity o endpoints compatibles).</li>
        <li><strong>Reutilización por mesa en 1 clic:</strong> guarda una <em>API Key Global</em> cifrada con Fernet (AES) y aplícala o reemplázala de forma independiente en cada mesa de ayuda.</li>
        <li><strong>Cero simulaciones ni fallbacks:</strong> la IA y el Copiloto (triaje asistido, respuesta sugerida, diagnóstico de causa raíz, resumen ejecutivo e ingesta retrospectiva) solo se habilitan cuando existe una API Key real verificada.</li>
      </ul>
    </td>
    <td width="50%" valign="top">
      <h3>🎫 Consola Split-View de Tickets &amp; SLA Real</h3>
      <ul>
        <li><strong>Gestión integral en un panel:</strong> descripción en Markdown, hilo cronológico público, notas internas confidenciales y adjuntos validados (<code>PNG/JPG/WEBP/GIF/PDF/TXT/CSV</code>).</li>
        <li><strong>Cálculo SLA exacto:</strong> medición real de primera respuesta, resolución objetivo, pausa automática en estado <code>En Espera</code> y encuesta de satisfacción <strong>CSAT (1–5 ★)</strong>.</li>
        <li><strong>Productividad operativa:</strong> búsqueda instantánea, filtros por estado, categoría, prioridad, cumplimiento SLA, especialista asignado y exportación a <strong>CSV</strong>.</li>
      </ul>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>🏢 Multi-Tenant, Memoria Viva &amp; Gobernanza RBAC</h3>
      <ul>
        <li><strong>Aislamiento estricto por mesa:</strong> códigos secuenciales independientes por espacio, categorías y prioridades SLA configurables y control de acceso para Administrador, Agente y Solicitante.</li>
        <li><strong>Memoria Organizacional:</strong> base de conocimiento viva en Markdown alimentada por diagnósticos resueltos e ingesta retrospectiva asistida.</li>
        <li><strong>Matriz RBAC e invitaciones:</strong> habilita o restringe módulos de IA por rol y gestiona enlaces de invitación (<code>/join/:code</code>) con límite de usos y expiración.</li>
      </ul>
    </td>
    <td width="50%" valign="top">
      <h3>🔐 Google OAuth 2.0, Verificación OTP &amp; Temas Duo-Tone</h3>
      <ul>
        <li><strong>Acceso con Google y correo OTP:</strong> validación criptográfica de tokens Google <code>RS256</code> (JWKS), registro en 2 pasos con código de 6 dígitos por SMTP, recuperación y cambio de contraseña autenticado.</li>
        <li><strong>Métricas e historial en tiempo real:</strong> dashboard con KPIs globales, tendencia real de 7 días (ingresados vs. resueltos) y campana de notificaciones in-app.</li>
        <li><strong>Estética Duo-Tone Trimodal:</strong> alterna al instante entre <strong>Claro</strong>, <strong>Oscuro</strong> y <strong>Oled</strong> (<code>#000000</code> puro) con acento salmón consistente.</li>
      </ul>
    </td>
  </tr>
</table>

---

## Galería Visual de la Aplicación

<p align="center">
  <img src="./docs/assets/screen-landing.png" alt="Página de inicio de CaseFlow" width="100%">
  <br>
  <sub><strong>Página de Inicio</strong> — Selector de tema Claro / Oscuro / Oled, propuesta de valor Duo-Tone y acceso inmediato.</sub>
</p>

<table>
  <tr>
    <td width="50%" align="center">
      <img src="./docs/assets/screen-dashboard.png" alt="Dashboard Mis Mesas de Ayuda" width="100%">
      <br>
      <sub><strong>Dashboard Central</strong> — KPIs en vivo, cumplimiento SLA, tendencia de 7 días y configuración rápida de Bóveda Global.</sub>
    </td>
    <td width="50%" align="center">
      <img src="./docs/assets/screen-workspace.png" alt="Espacio de trabajo y listado de tickets" width="100%">
      <br>
      <sub><strong>Espacio de Trabajo</strong> — Consola multi-tenant de tickets con filtros avanzados, estado SLA y exportación CSV.</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="./docs/assets/screen-ticket-detail.png" alt="Consola Split-View de detalle de ticket" width="100%">
      <br>
      <sub><strong>Consola Split-View</strong> — Hilo público y notas internas, adjuntos, SLA en vivo, triaje de prioridad y panel Copiloto BYOK.</sub>
    </td>
    <td width="50%" align="center">
      <img src="./docs/assets/screen-byok-vault.png" alt="Bóveda criptográfica BYOK universal" width="100%">
      <br>
      <sub><strong>Bóveda Criptográfica BYOK</strong> — Detección universal de proveedor y bloqueo estricto de IA hasta conectar una API Key real.</sub>
    </td>
  </tr>
</table>

---

## Tecnologías Principales

| Capa | Stack |
| :--- | :--- |
| **Frontend** | React 18, TypeScript, Vite 5, Tailwind CSS 3, React Router 7, Framer Motion, Lucide React |
| **Backend** | Python 3.12, FastAPI, SQLAlchemy 2, Pydantic 2, PyJWT (`RS256` JWKS + `HS256`), Cryptography Fernet |
| **Base de Datos** | SQLite en modo WAL con llaves foráneas activas (`PRAGMA foreign_keys=ON`) y migraciones seguras |
| **Integraciones** | Bóveda BYOK universal (Gemini, Anthropic, OpenAI-compatible), Google Identity Services, SMTP OTP |
| **Despliegue** | Docker Compose (`frontend` Nginx proxy/SPA, `backend` FastAPI + Uvicorn) |

---

## Pruebas y Cobertura

La plataforma cuenta con **41 pruebas automatizadas** (**36 en backend** y **5 en frontend**) verificadas automáticamente en cada `push` mediante **GitHub Actions**, junto con `ESLint`, compilación `TypeScript` y reportes de cobertura (`pytest-cov` y `Vitest V8`):

| Capa | Cantidad | Herramientas y alcance |
| :--- | :--- | :--- |
| **Backend (API, Auth & BYOK)** | **36 pruebas** (`15` archivos) | `Pytest` + `pytest-cov` + SQLite en memoria (multi-tenant, SLA, RBAC, cifrado Fernet BYOK, Google OAuth, OTP y adjuntos) |
| **Frontend (UI & Flujos)** | **5 pruebas** (`2` archivos) | `Vitest` + `Testing Library` + `@vitest/coverage-v8` + `ESLint` + `tsc && vite build` |

```bash
# Backend: ejecutar las 36 pruebas con cobertura (terminal + HTML en backend/htmlcov)
cd backend
pytest --cov=app --cov-report=term-missing --cov-report=html

# Frontend: lint, 5 pruebas con cobertura y build de producción
cd frontend
npm run lint && npm run test:coverage && npm run build
```

---

## Arranque Rápido con Docker

Levanta toda la plataforma (aplicación web, API REST y persistencia automática) en pocos comandos:

```bash
git clone https://github.com/jmolanoo/CaseFlow.git
cd CaseFlow
cp .env.example .env
docker compose up --build -d
```

Una vez iniciados los contenedores, abre en tu navegador:

- **Aplicación Web (Frontend):** http://localhost:5173
- **Documentación Interactiva API (Swagger):** http://localhost:8000/api/docs
- **Health Check Backend:** http://localhost:8000/api/health

### Cargar Datos de Ejemplo y Cuentas de Prueba (Opcional)

Puedes poblar una mesa de ayuda realista (`Centro de Servicios Tecnológicos` con 6 tickets, categorías, prioridades SLA, invitaciones y memoria organizacional) ejecutando:

```bash
docker exec caseflow-backend python seed_db.py
```

| Rol | Correo | Contraseña |
| :--- | :--- | :--- |
| **Administrador** | `admin@caseflow.co` | `CaseFlow2026!` |
| **Agente (Soporte)** | `soporte@caseflow.co` | `CaseFlow2026!` |
| **Solicitante** | `usuario@caseflow.co` | `CaseFlow2026!` |

<details>
<summary><strong>Configuración opcional (.env), ejecución local sin Docker y pruebas</strong></summary>

<br>

#### 1. Variables configurables en `.env`
El archivo `.env.example` incluye la base lista para entorno local (`.env` está excluido de Git):
- **Seguridad y cifrado BYOK:** `SECRET_KEY`, `ENCRYPTION_KEY`.
- **Persistencia y adjuntos:** `DATABASE_URL`, `UPLOAD_DIR`, `MAX_UPLOAD_MB`, `CORS_ORIGINS`, `RATE_LIMIT_ENABLED`.
- **Google OAuth 2.0 (opcional):** define `GOOGLE_CLIENT_ID` para activar el acceso con un clic mediante Google Identity Services.
- **Correo SMTP OTP (opcional):** configura `MAIL_SERVER`, `MAIL_PORT`, `MAIL_USERNAME`, `MAIL_PASSWORD`, `MAIL_FROM`. Si `MAIL_USERNAME` o `MAIL_PASSWORD` quedan vacíos, la plataforma muestra el código de verificación en modo local para pruebas inmediatas.

#### 2. Ejecución local sin Docker
1. **Backend FastAPI:**
   ```bash
   cd backend
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
   ```
2. **Frontend React + Vite:**
   ```bash
   cd frontend
   npm install
   npm run dev
   ```

#### 3. Pruebas automatizadas
- **Backend (`pytest`):**
  ```bash
  docker exec caseflow-backend pytest -v
  ```
- **Frontend (`ESLint` + `Vitest` + `Build`):**
  ```bash
  cd frontend
  npm run lint && npm test && npm run build
  ```

</details>
