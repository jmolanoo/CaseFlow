# Documento 09: Modelo Relacional y Diccionario de Datos — CaseFlow AI

| Campo | Detalle |
| :---- | :---- |
| **Proyecto** | CaseFlow AI — Plataforma Inteligente Multi-Tenant de Mesas de Ayuda (BYOK) |
| **Institución** | Universidad Surcolombiana (USCO) — Programa de Ingeniería de Software |
| **Asignatura** | Ingeniería de Software – Electiva 1 |
| **Docente Supervisor y Product Owner** | Ing. Eduardo Martínez Vidal |
| **Equipo de Desarrollo** | Danna Nerieth Palencia & Jairo Molano Salgado |
| **Fecha de Normalización** | 21 de noviembre de 2026 |
| **Versión Documental** | 2.0 (Sincronizado 100% con el esquema SQLAlchemy en `backend/app/models.py`) |
| **Anexo Editable** | `09_Modelo_Relacional_CaseFlow_AI_Bien_Estructurado.drawio` (conservado en `Anexos_Diagramas_Editables`) |

---

## 1\. Introducción y Motor de Persistencia

Este documento especifica el **Modelo Entidad-Relación (ER) y Diccionario de Datos** real de la plataforma **CaseFlow AI**, construido sobre **SQLAlchemy 2.0 ORM**. En el entorno operativo actual (contenedores Docker y desarrollo en VPS) persiste sobre **SQLite 3 en modo WAL** (volumen `/app/data/caseflow.db`) con inicialización automática y migraciones defensivas en `backend/app/database.py`, manteniendo compatibilidad directa con **PostgreSQL** mediante el cambio de la variable de entorno `DATABASE_URL`.

## 2\. Diagrama Entidad-Relación (Notación Mermaid)

> **Nota para Renderizado Visual:** El bloque siguiente contiene el código fuente Mermaid exacto de las 11 tablas relacionales para su renderizado e inserción gráfica en la entrega final.

```
erDiagram
    users ||--o{ help_desks : "owner_id"
    users ||--o{ help_desk_members : "user_id"
    users ||--o{ user_ai_credentials : "user_id"
    users ||--o{ help_desk_invitations : "created_by_id"
    users ||--o{ tickets : "requester_id / assignee_id"
    users ||--o{ ticket_comments : "user_id"

    help_desks ||--o{ help_desk_members : "ON DELETE CASCADE"
    help_desks ||--o{ help_desk_invitations : "ON DELETE CASCADE"
    help_desks ||--o{ user_ai_credentials : "ON DELETE CASCADE"
    help_desks ||--o{ categories : "ON DELETE CASCADE"
    help_desks ||--o{ priorities : "ON DELETE CASCADE"
    help_desks ||--|| help_desk_contexts : "UNIQUE help_desk_id"
    help_desks ||--o{ ai_feature_toggles : "ON DELETE CASCADE"
    help_desks ||--o{ tickets : "ON DELETE CASCADE"

    categories ||--o{ tickets : "category_id"
    priorities ||--o{ tickets : "priority_id (nullable)"
    tickets ||--o{ ticket_comments : "ON DELETE CASCADE"

    users {
        int id PK
        varchar email UK
        varchar full_name
        varchar hashed_password
        datetime created_at
    }

    help_desks {
        int id PK
        varchar name
        varchar slug UK
        text description
        int owner_id FK
        bool is_ai_enabled
        datetime created_at
    }

    help_desk_members {
        int id PK
        int help_desk_id FK
        int user_id FK
        varchar role
        bool is_active
        datetime created_at
    }

    help_desk_invitations {
        int id PK
        int help_desk_id FK
        varchar code UK
        varchar role
        varchar label
        int created_by_id FK
        bool is_active
        int max_uses
        int uses_count
        datetime expires_at
        datetime created_at
    }

    user_ai_credentials {
        int id PK
        int user_id FK
        int help_desk_id FK
        varchar provider
        text encrypted_api_key
        varchar model_name
        float latency_ms
        bool is_active
        datetime created_at
        datetime updated_at
    }

    categories {
        int id PK
        int help_desk_id FK
        varchar name
        varchar description
        varchar color
        varchar icon
    }

    priorities {
        int id PK
        int help_desk_id FK
        varchar name
        int level
        varchar color
        int sla_response_hours
        int sla_resolution_hours
    }

    help_desk_contexts {
        int id PK
        int help_desk_id FK UK
        text content
        int version
        datetime updated_at
    }

    ai_feature_toggles {
        int id PK
        int help_desk_id FK
        varchar feature_name
        bool role_requester
        bool role_agent
        bool role_admin
        bool is_enabled
    }

    tickets {
        int id PK
        int help_desk_id FK
        int requester_id FK
        int assignee_id FK
        int category_id FK
        int priority_id FK
        varchar ticket_code UK
        varchar title
        text description
        varchar status
        datetime created_at
        datetime resolved_at
    }

    ticket_comments {
        int id PK
        int ticket_id FK
        int user_id FK
        text message
        bool is_internal
        datetime created_at
    }
```

## 3\. Diccionario de Tablas, Restricciones e Integridad Referencial

| \# | Tabla | Clave Primaria / Índices Únicos | Claves Foráneas y Reglas de Integridad | Propósito en el Dominio |
| :---: | :---- | :---- | :---- | :---- |
| 1 | **`users`** | `id` (PK), `email` (UNIQUE, INDEX) | — | Cuentas registradas con contraseña hasheada en Bcrypt (`hashed_password`). |
| 2 | **`help_desks`** | `id` (PK), `slug` (UNIQUE, INDEX) | `owner_id -> users.id` | Espacios multi-tenant independientes con bandera maestra `is_ai_enabled`. |
| 3 | **`help_desk_members`** | `id` (PK) | `help_desk_id -> help_desks.id` (CASCADE), `user_id -> users.id` (CASCADE) | Relación N:M usuario–mesa con rol RBAC (`admin`, `agent`, `requester`) y suspensión lógica `is_active`. |
| 4 | **`help_desk_invitations`** | `id` (PK), `code` (UNIQUE, INDEX) | `help_desk_id -> help_desks.id` (CASCADE), `created_by_id -> users.id` (CASCADE) | Enlaces de invitación personalizados con rol, etiqueta, `max_uses`, `uses_count` y `expires_at`. |
| 5 | **`user_ai_credentials`** | `id` (PK) | `user_id -> users.id` (CASCADE), `help_desk_id -> help_desks.id` (CASCADE, nullable) | Bóveda BYOK aislada por mesa con `encrypted_api_key` (Fernet) y latencia medida (`latency_ms`). |
| 6 | **`categories`** | `id` (PK) | `help_desk_id -> help_desks.id` (CASCADE) | Catálogo de áreas/servicios propio de cada mesa de ayuda. |
| 7 | **`priorities`** | `id` (PK) | `help_desk_id -> help_desks.id` (CASCADE) | Matriz de urgencia (niveles 1 a 4\) con `sla_response_hours` y `sla_resolution_hours`. |
| 8 | **`help_desk_contexts`** | `id` (PK), `help_desk_id` (UNIQUE) | `help_desk_id -> help_desks.id` (CASCADE) | Relación 1:1 con la mesa para almacenar la memoria Markdown (`content`) y su `version` incremental. |
| 9 | **`ai_feature_toggles`** | `id` (PK) | `help_desk_id -> help_desks.id` (CASCADE) | Políticas granulares para las 5 capacidades de IA con banderas por rol y activación global. |
| 10 | **`tickets`** | `id` (PK), `ticket_code` (UNIQUE, INDEX) | `help_desk_id` (CASCADE), `requester_id`, `assignee_id` (nullable), `category_id` (nullable), `priority_id` (nullable) | Incidencias del SPOC; `priority_id` admite `NULL` para mesas manuales antes del triaje staff. |
| 11 | **`ticket_comments`** | `id` (PK) | `ticket_id -> tickets.id` (CASCADE), `user_id -> users.id` | Hilo cronológico de respuestas públicas (`is_internal=False`) y notas técnicas confidenciales (`is_internal=True`). |

## 4\. Consideraciones de Normalización y Seguridad de Datos

1. **Tercera Forma Normal (3FN):** Las entidades separan atributos de identidad, pertenencia multi-tenant, catálogos configurables, reglas de gobierno y trazabilidad operativa sin redundancias.  
2. **Protección de Secretos en Base de Datos:** Ninguna contraseña ni API Key se almacena en texto plano (`hashed_password` usa Bcrypt y `encrypted_api_key` usa Fernet con clave derivada SHA-256).  
3. **Preservación de Historial:** Desactivar un miembro (`help_desk_members.is_active = False`) revoca el acceso inmediatamente (HTTP 403\) sin eliminar sus tickets ni comentarios históricos.