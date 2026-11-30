# Documento 07: Diagrama de Clases UML — CaseFlow AI

| Campo | Detalle |
| :---- | :---- |
| **Proyecto** | CaseFlow AI — Plataforma Inteligente Multi-Tenant de Mesas de Ayuda (BYOK) |
| **Institución** | Universidad Surcolombiana (USCO) — Programa de Ingeniería de Software |
| **Asignatura** | Ingeniería de Software – Electiva 1 |
| **Docente Supervisor y Product Owner** | Ing. Eduardo Martínez Vidal |
| **Equipo de Desarrollo** | Danna Nerieth Palencia & Jairo Molano Salgado |
| **Fecha de Normalización** | 21 de noviembre de 2026 |
| **Versión Documental** | 2.0 (Sincronizado 100% con `backend/app/models.py` y `backend/app/services/`) |
| **Anexo Editable** | `07_Diagrama_Clases_CaseFlow_AI_Estructurado.drawio` (conservado en `Anexos_Diagramas_Editables`) |

---

## 1\. Introducción y Objetivo

Este documento presenta el modelo estático orientado a objetos (Diagrama de Clases UML) de **CaseFlow AI**, actualizado exactamente contra el código fuente vigente en `backend/app/models.py`, `backend/app/services/crypto_service.py` y `backend/app/services/ai_service.py`. Sustituye la versión conceptual inicial del prototipo (limitada a datos en memoria) por las **once (11) clases de entidad persistentes SQLAlchemy ORM** y las clases de servicio reales que soportan la operación multi-tenant, la bóveda BYOK aislada por mesa, las invitaciones personalizadas y la gobernanza RBAC.

## 2\. Diagrama de Clases UML (Notación Mermaid)

> **Nota para Renderizado Visual:** El bloque siguiente contiene el código fuente Mermaid exacto del diagrama de clases para su exportación e inserción gráfica en la entrega final.

```
classDiagram
    class User {
        +int id PK
        +str email UK
        +str full_name
        +str hashed_password
        +datetime created_at
    }

    class HelpDesk {
        +int id PK
        +str name
        +str slug UK
        +str description
        +int owner_id FK
        +bool is_ai_enabled
        +datetime created_at
    }

    class HelpDeskMember {
        +int id PK
        +int help_desk_id FK
        +int user_id FK
        +str role
        +bool is_active
        +datetime created_at
    }

    class HelpDeskInvitation {
        +int id PK
        +int help_desk_id FK
        +str code UK
        +str role
        +str label
        +int created_by_id FK
        +bool is_active
        +int max_uses
        +int uses_count
        +datetime expires_at
        +datetime created_at
    }

    class UserAICredential {
        +int id PK
        +int user_id FK
        +int help_desk_id FK
        +str provider
        +str encrypted_api_key
        +str model_name
        +float latency_ms
        +bool is_active
        +datetime created_at
        +datetime updated_at
    }

    class Category {
        +int id PK
        +int help_desk_id FK
        +str name
        +str description
        +str color
        +str icon
    }

    class Priority {
        +int id PK
        +int help_desk_id FK
        +str name
        +int level
        +str color
        +int sla_response_hours
        +int sla_resolution_hours
    }

    class HelpDeskContext {
        +int id PK
        +int help_desk_id FK UK
        +str content
        +int version
        +datetime updated_at
    }

    class AIFeatureToggle {
        +int id PK
        +int help_desk_id FK
        +str feature_name
        +bool role_requester
        +bool role_agent
        +bool role_admin
        +bool is_enabled
    }

    class Ticket {
        +int id PK
        +int help_desk_id FK
        +int requester_id FK
        +int assignee_id FK
        +int category_id FK
        +int priority_id FK
        +str ticket_code UK
        +str title
        +str description
        +str status
        +datetime created_at
        +datetime resolved_at
    }

    class TicketComment {
        +int id PK
        +int ticket_id FK
        +int user_id FK
        +str message
        +bool is_internal
        +datetime created_at
    }

    class CryptoService {
        +encrypt_key(plain_key: str) str
        +decrypt_key(encrypted_key: str) str
    }

    class AIService {
        +PROVIDER_MODELS: Dict
        +test_ai_connection(provider, api_key, selected_model) Tuple
    }

    User "1" --> "0..*" HelpDesk : owns (owner_id)
    User "1" --> "0..*" HelpDeskMember : participates
    User "1" --> "0..*" UserAICredential : registers
    User "1" --> "0..*" HelpDeskInvitation : creates
    User "1" --> "0..*" Ticket : requests / assigned
    User "1" --> "0..*" TicketComment : authors

    HelpDesk "1" *-- "0..*" HelpDeskMember : members
    HelpDesk "1" *-- "0..*" HelpDeskInvitation : invitations
    HelpDesk "1" *-- "0..*" UserAICredential : ai_credentials
    HelpDesk "1" *-- "0..*" Category : categories
    HelpDesk "1" *-- "0..*" Priority : priorities
    HelpDesk "1" *-- "0..1" HelpDeskContext : context
    HelpDesk "1" *-- "0..*" AIFeatureToggle : toggles
    HelpDesk "1" *-- "0..*" Ticket : tickets

    Category "0..1" <-- "0..*" Ticket : classifies
    Priority "0..1" <-- "0..*" Ticket : prioritizes
    Ticket "1" *-- "0..*" TicketComment : comments

    UserAICredential ..> CryptoService : encrypted via Fernet
    UserAICredential ..> AIService : validated via HTTPS
```

## 3\. Responsabilidades por Paquete y Clase

| Paquete / Dominio | Clases Incluidas | Propósito Arquitectónico |
| :---- | :---- | :---- |
| **Identidad y Acceso** | `User`, `HelpDeskMember`, `HelpDeskInvitation` | Autenticación JWT/Bcrypt, membresía multi-tenant por rol (`admin`, `agent`, `requester`), suspensión lógica (`is_active`) e invitaciones autónomas con caducidad y límite de usos. |
| **Núcleo Multi-Tenant** | `HelpDesk`, `Category`, `Priority` | Aislamiento por `help_desk_id`, catálogos propios y matrices SLA de primera respuesta y resolución. |
| **Ciclo de Vida de Casos** | `Ticket`, `TicketComment` | Trazabilidad de incidencias, prioridad opcional (`priority_id` nullable en mesas manuales), asignación, cierre (`resolved_at`) y segregación de notas internas (`is_internal`). |
| **Bóveda BYOK y Gobernanza IA** | `UserAICredential`, `HelpDeskContext`, `AIFeatureToggle` | Credenciales cifradas aisladas por mesa, memoria Markdown versionada y matriz granular de 5 capacidades por rol. |
| **Capa de Servicios** | `CryptoService`, `AIService` | Cifrado simétrico Fernet (derivación SHA-256) y verificación saliente HTTPS de claves/latencia contra Gemini, OpenAI y Claude. |

## 4\. Trazabilidad y Coherencia con el Código Fuente

- **Archivo verificado:** `backend/app/models.py` (137 sentencias, **100% de cobertura** en Pytest).  
- **Esquemas de transferencia (DTOs):** `backend/app/schemas.py` (259 sentencias Pydantic v2, **100% de cobertura** en Pytest).  
- **Nota de evolución:** Respecto al archivo histórico `.drawio` del prototipo (que modelaba 2 roles sin multi-tenancy ni invitaciones), el modelo actual incorpora `HelpDesk`, `HelpDeskMember`, `HelpDeskInvitation`, `UserAICredential`, `HelpDeskContext` y `AIFeatureToggle`.