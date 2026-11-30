---
name: caseflow-diagram-architecture
description: >-
  Especialista en diagramación de arquitectura de software para CaseFlow AI con Mermaid v11.
  Usar al diseñar, auditar o regenerar diagramas C4 (Context, Container, Component, Dynamic, Deployment),
  architecture-beta, block-beta, topologías de infraestructura, comunicación entre servicios e integraciones BYOK IA.
---

# Especialización: Arquitectura de Software (CaseFlow AI)

## 1. Propósito y Alcance
Garantizar que todas las vistas arquitectónicas de **CaseFlow AI** comuniquen con precisión la arquitectura desacoplada (SPA React/TypeScript + API REST FastAPI + PostgreSQL/SQLite + Bóveda BYOK Multi-Proveedor IA + VPS Ubuntu/Docker), respetando los niveles de abstracción y el estándar visual obligatorio del proyecto.

## 2. Selección del Tipo de Diagrama Mermaid

| Necesidad Arquitectónica | Tipo Mermaid | Cuándo Usarlo | Cuándo NO Usarlo |
|---|---|---|---|
| Panorama global: actores externos, CaseFlow AI y proveedores LLM | `C4Context` | Propuesta, Informe Técnico, visión ejecutiva | No incluir tablas BD ni clases internas |
| Contenedores ejecutables (SPA, API, BD, Nginx, Docker) | `C4Container` | Informe Técnico, Despliegue, Integración IA | No mezclar métodos de clase |
| Módulos internos de backend/frontend (routers, servicios, contextos) | `C4Component` | Prototipo Bajo Componentes, Informe Técnico | Evitar >10 componentes por vista |
| Recorrido numerado de una petición a través de contenedores | `C4Dynamic` | Flujos críticos arquitectónicos (p. ej., triage BYOK) | Si se requiere alta precisión temporal usa `sequenceDiagram` |
| Infraestructura física/virtual (VPS, Docker Compose, volúmenes, HTTPS) | `C4Deployment` | Diagrama de Despliegue | No duplicar lógica de negocio |
| Topología de servicios e infraestructura con íconos semánticos | `architecture-beta` | Topologías cloud/VPS compactas con grupos y puertos | Evitar si se requieren descripciones extensas por nodo |
| Vista estructural por capas y bloques funcionales | `block-beta` o `flowchart` + `layout: elk` | Arquitectura en capas, dependencias entre módulos | Evitar `block-beta` para grafos complejos con muchas aristas cruzadas |

## 3. Estándar Visual Obligatorio
Todo archivo `.mmd` DEBE iniciar exactamente con:

```yaml
---
config:
  theme: neutral
  fontFamily: '''Merriweather Variable'', serif'
---
```

Reglas de composición arquitectónica:
- Usar **subgraphs / boundaries** con etiquetas claras por capa o nodo de despliegue.
- Preferir dirección `LR` o `TB` coherente con el ancho de página (evitar diagramas excesivamente anchos o extremadamente altos).
- En `flowchart` arquitectónico complejo, activar `layout: elk` para enrutamiento ortogonal sin cruces innecesarios.
- Diferenciar responsabilidades mediante paleta neutral discreta (rellenos `#FFFFFF`, `#F4F4F5`, `#E4E4E7`, bordes `#52525B` / `#27272A`, nunca colores estridentes ni arbitrarios).
- Máximo 12–16 nodos por vista; si la arquitectura supera ese umbral, dividir en vistas por nivel de abstracción (Contexto -> Contenedores -> Componentes).

## 4. Criterios de Calidad Arquitectónica
1. **Fidelidad al código real:** Todo contenedor, servicio, puerto, protocolo y dependencia debe existir en `/home/molano/CaseFlow` (FastAPI en `:8000`, React/Vite en `:5173`/estático, SQLAlchemy + PostgreSQL/SQLite, Fernet AES-128 + PBKDF2, proveedores Gemini/OpenAI/Anthropic).
2. **Coherencia de abstracción:** No mezclar nodos de despliegue (Nginx/Docker) con entidades de base de datos dentro de un `C4Context`.
3. **Protocolos explícitos:** Cada relación debe indicar tecnología o protocolo (`HTTPS/JSON`, `JWT Bearer`, `SQL/ORM`, `TLS 1.3 API`).
4. **Inspección visual obligatoria:** Renderizar con `.agents/skills/caseflow-editorial-visual-design/scripts/render_mermaid.py` y revisar el PNG resultante para confirmar cero recortes de texto y legibilidad en documento.

## 5. Ejemplo de Referencia (`C4Container`)

```mermaid
---
config:
  theme: neutral
  fontFamily: '''Merriweather Variable'', serif'
---
C4Container
    title Arquitectura de Contenedores — CaseFlow AI

    Person(admin, "Administrador / Agente", "Gestiona mesas, tickets, SLAs y bóveda BYOK.")
    Person(req, "Solicitante", "Radica peticiones y consulta seguimiento.")

    System_Boundary(cf, "Plataforma CaseFlow AI") {
        Container(spa, "Aplicación Web SPA", "React 18, TypeScript, Tailwind", "Interfaz desacoplada multi-tenant con vistas RBAC.")
        Container(api, "API REST Backend", "FastAPI, Python 3.12, SQLAlchemy", "Lógica de negocio, RBAC, SLA, orquestación BYOK y memoria.")
        ContainerDb(db, "Base de Datos Relacional", "PostgreSQL / SQLite", "Persistencia de usuarios, mesas, tickets, bóveda cifrada y auditoría.")
    }

    System_Ext(llm, "Proveedores LLM (BYOK)", "Gemini, OpenAI, Anthropic")

    Rel(admin, spa, "Opera", "HTTPS")
    Rel(req, spa, "Radica casos", "HTTPS")
    Rel(spa, api, "Consume API", "REST / JSON + JWT")
    Rel(api, db, "Lee y persiste", "SQL / ORM")
    Rel(api, llm, "Clasifica y sugiere", "HTTPS / API Key cifrada")
```
