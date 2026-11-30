# Documento 10: Diagrama y Arquitectura de Despliegue — CaseFlow AI

| Campo | Detalle |
| :---- | :---- |
| **Proyecto** | CaseFlow AI — Plataforma Inteligente Multi-Tenant de Mesas de Ayuda (BYOK) |
| **Institución** | Universidad Surcolombiana (USCO) — Programa de Ingeniería de Software |
| **Asignatura** | Ingeniería de Software – Electiva 1 |
| **Docente Supervisor y Product Owner** | Ing. Eduardo Martínez Vidal |
| **Equipo de Desarrollo** | Danna Nerieth Palencia & Jairo Molano Salgado |
| **Fecha de Actualización** | 21 de noviembre de 2026 |
| **Versión Documental** | 2.0 (Actualizado a Operación Verificada en Servidor VPS \+ Docker Compose) |

---

## 1\. Introducción y Objetivo

Este documento describe la topología física y lógica de despliegue de **CaseFlow AI**, evidenciando su naturaleza **Cliente-Servidor no monolítica** y documentando el entorno real verificado tras la migración del entorno de desarrollo desde GitHub Codespaces (descontinuado por agotamiento de cuota) hacia el servidor **VPS Linux (`nihon-server`)**.

## 2\. Arquitectura de Despliegue por Capas

1. **Capa Cliente (Navegador Web):** Ejecuta la SPA compilada en React 18 \+ TypeScript \+ Tailwind CSS \+ Framer Motion con soporte trimodal (Claro, Oscuro Neutro, AMOLED).  
2. **Capa de Presentación y Proxy Inverso (`caseflow-frontend` — Nginx 1.31 Alpine):** Contenedor multi-stage (construido con `node:20-alpine` y servido con `nginx:alpine`) que expone los puertos `5173` y `80`, sirve activos estáticos con compresión Gzip y enruta transparentemente `/api/*` hacia `http://backend:8000/api/` eliminando fricciones de CORS.  
3. **Capa de Lógica de Negocio (`caseflow-backend` — FastAPI \+ Uvicorn ASGI):** Contenedor `python:3.12-slim` expuesto en el puerto `8000`, con 32 endpoints REST, documentación OpenAPI (`/api/docs`) y sonda de salud integrada (`/api/health`).  
4. **Capa de Persistencia (`caseflow-data`):** Volumen persistente Docker montado en `/app/data/caseflow.db` (SQLite WAL a través de SQLAlchemy ORM), listo para conmutar a PostgreSQL modificando `DATABASE_URL`.  
5. **Capa Externa de Proveedores IA (BYOK — Zero Ingress):** Comunicación estrictamente saliente vía HTTPS/TLS hacia Google Gemini API, OpenAI API y Anthropic Claude API utilizando la clave cifrada de cada mesa de ayuda.

## 3\. Diagrama de Despliegue UML (Notación Mermaid)

> **Nota para Renderizado Visual:** El bloque siguiente contiene el código fuente Mermaid actualizado al entorno VPS \+ Docker Compose para su renderizado e inserción gráfica en la entrega final.

```
flowchart TB
    subgraph ClientDevice ["Nodo Cliente (Navegador Web Escritorio / Móvil)"]
        Browser["Navegador Moderno (Chrome / Edge / Firefox / Safari)"]
        SPABundle["SPA React 18 + TypeScript + Tailwind + Framer Motion"]
        Browser --> SPABundle
    end

    subgraph VPS ["Servidor VPS Linux (nihon-server — Ubuntu 24.04.5 LTS | 12 vCPU | 15 GiB RAM)"]
        subgraph DockerNet ["Red Interna Docker: caseflow-network (Bridge)"]
            subgraph FEContainer ["Contenedor: caseflow-frontend (nginx:alpine)"]
                Nginx["Nginx 1.31 Reverse Proxy (Puertos 80 y 5173)"]
                StaticDist["Bundle Estático /usr/share/nginx/html (dist/)"]
                Nginx --> StaticDist
            end

            subgraph BEContainer ["Contenedor: caseflow-backend (python:3.12-slim)"]
                Uvicorn["Uvicorn ASGI (Puerto 8000)"]
                FastAPI["FastAPI REST API (32 Endpoints + OpenAPI)"]
                AuthSvc["JWT HS256 + Bcrypt + RBAC Guards"]
                VaultSvc["CryptoService (Fernet) + AIService (HTTPX)"]
                ContextSvc["Motor Help Desk Context & Copiloto"]
                Uvicorn --> FastAPI
                FastAPI --> AuthSvc
                FastAPI --> VaultSvc
                FastAPI --> ContextSvc
            end

            Volume[("Volumen Docker: caseflow-data\n/app/data/caseflow.db (SQLite WAL)")]
        end
    end

    subgraph ExternalAI ["Proveedores Externos de IA (BYOK — Tráfico Saliente TLS)"]
        Gemini["Google AI Studio (generativelanguage.googleapis.com)"]
        OpenAI["OpenAI API (api.openai.com)"]
        Claude["Anthropic API (api.anthropic.com)"]
    end

    SPABundle -- "HTTP/HTTPS (Puerto 5173 / 80)" --> Nginx
    Nginx -- "Proxy /api/* -> backend:8000" --> Uvicorn
    FastAPI --> Volume
    VaultSvc -- "HTTPS TLS 443 (Outbound)" --> Gemini
    VaultSvc -- "HTTPS TLS 443 (Outbound)" --> OpenAI
    VaultSvc -- "HTTPS TLS 443 (Outbound)" --> Claude
```

## 4\. Especificación de Puertos, Protocolos y Healthchecks Verificados

| Componente / Servicio | Contenedor / Proceso | Protocolo | Puerto | Endpoint de Verificación | Estado en VPS (21/11/2026) |
| :---- | :---- | :---- | :---: | :---- | :---- |
| **Frontend SPA \+ Reverse Proxy** | `caseflow-frontend` (Nginx 1.31) | HTTP | `5173`, `80` | `http://127.0.0.1:5173/` | **Healthy (HTTP 200\)** |
| **Proxy API hacia Backend** | `caseflow-frontend -> backend` | HTTP | `5173 -> 8000` | `http://127.0.0.1:5173/api/health` | **Verificado (HTTP 200\)** |
| **Backend API REST** | `caseflow-backend` (Uvicorn) | HTTP | `8000` | `http://127.0.0.1:8000/api/health` | **Healthy (HTTP 200\)** |
| **Documentación OpenAPI** | `caseflow-backend` | HTTP | `8000` | `http://127.0.0.1:8000/api/docs` | **Operativo** |
| **Proveedores BYOK Externos** | Saliente (`httpx.AsyncClient`) | HTTPS (TLS) | `443` | `/v1beta/models`, `/v1/models` | **Saliente bajo demanda** |

## 5\. Modos de Operación y Variables de Entorno

- **Modo Contenedores (Recomendado):** `docker compose up -d --build` (o `./start.sh`). Construye y levanta `caseflow-backend` y `caseflow-frontend` con reinicio automático `unless-stopped` y condición `depends_on: condition: service_healthy`.  
- **Modo Desarrollo Nativo (VPS):** `./start.sh native` utiliza `backend/venv` (Python 3.12.3 \+ Uvicorn `--reload`) y `frontend/node_modules` (Vite Dev Server en puerto 5173).  
- **Variables de Entorno Clave (`.env.example`):** `DATABASE_URL`, `SECRET_KEY`, `ENCRYPTION_KEY` y `PORT`.

## 6\. Consideraciones de Seguridad y Recomendaciones de Producción

1. **Zero Ingress AI:** El servidor no recibe conexiones entrantes desde proveedores de IA; toda consulta es iniciada por el backend con timeout de 8 segundos.  
2. **Aislamiento de Red Interna:** El contenedor frontend se comunica con el backend a través de la red privada `caseflow-network`.  
3. **Endurecimiento Pendiente Antes de Exposición Pública:** Sustituir los valores por defecto de `SECRET_KEY` y `ENCRYPTION_KEY` en `docker-compose.yml` por secretos inyectados vía `.env`, restringir `allow_origins` en el middleware CORS de `backend/app/main.py` y publicar tras un terminador HTTPS/TLS (como Cloudflare Tunnel o Nginx con certificado Let's Encrypt).