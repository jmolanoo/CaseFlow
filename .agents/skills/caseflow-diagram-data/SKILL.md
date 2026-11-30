---
name: caseflow-diagram-data
description: >-
  Especialista en modelado de datos conceptual, lógico y orientado a objetos para CaseFlow AI con Mermaid v11.
  Usar para diagramas entidad-relación (erDiagram), diagramas de clases (classDiagram), cardinalidades, claves PK/FK y esquemas Pydantic/SQLAlchemy.
---

# Especialización: Modelado de Datos (CaseFlow AI)

## 1. Propósito y Alcance
Modelar con total fidelidad las entidades persistentes, relaciones, cardinalidades, claves primarias/foráneas, clases de dominio, esquemas de validación y servicios del backend de **CaseFlow AI** (`backend/app/models.py`, `backend/app/schemas.py`, `backend/app/services/`), garantizando consistencia entre el Modelo Relacional (Doc 09), Diagrama de Clases (Doc 07) y el código real.

## 2. Selección del Tipo de Diagrama Mermaid

| Nivel / Propósito | Tipo Mermaid | Reglas Clave |
|---|---|---|
| Modelo Relacional / Entidad-Relación (tablas, PK, FK, UK, cardinalidades) | `erDiagram` | Usar notación pata de gallo (`\|\|--o{`, `\|\|--\|{`, `}o--\|\|`), declarar tipos de datos reales (`int`, `varchar`, `text`, `boolean`, `timestamp`) y restricciones `PK`, `FK`, `UK`. |
| Diagrama de Clases de Dominio / Servicios / ORM | `classDiagram` | Usar estereotipos (`<<Entity>>`, `<<Service>>`, `<<Schema>>`, `<<Enum>>`), visibilidad (`+`, `-`, `#`), tipos exactos y relaciones UML (`<\|--`, `*--`, `o--`, `-->`, `..>`). |
| Descomposición modular de grandes modelos | Múltiples `erDiagram` o `classDiagram` por dominio | Si el modelo supera 8–10 entidades con muchos atributos, crear: (1) Vista Panorámica completa simplificada y (2) Vistas detalladas por subdominio (Identidad & Mesas, Tickets & SLA, Bóveda BYOK & Memoria IA). |

## 3. Estándar Visual Obligatorio
```yaml
---
config:
  theme: neutral
  fontFamily: '''Merriweather Variable'', serif'
---
```

Reglas de composición de modelado de datos:
- Validar siempre los nombres exactos de tablas, columnas, relaciones y clases directamente contra `backend/app/models.py` y `backend/app/schemas.py` — **prohibido inventar tablas o atributos**.
- En `erDiagram`, mantener etiquetas de relación cortas en minúscula y verbo activo (`contiene`, `asigna`, `registra`, `pertenece_a`).
- En `classDiagram`, configurar `direction TB` o `direction LR` según la proporción del grafo para evitar diagramas excesivamente alargados.
- En modelos extensos, usar una vista general de relaciones (sin saturar atributos) seguida de vistas detalladas por módulo con todos sus atributos y métodos.

## 4. Criterios de Calidad
1. **Integridad referencial:** Toda `FK` mostrada debe corresponder a una relación dibujada con su cardinalidad correcta.
2. **Alineación código-documento:** Coincidencia 100% con los modelos SQLAlchemy reales del repositorio.
3. **Legibilidad en impresión:** Ningún diagrama de datos debe quedar con letra microscópica al encajarse en el ancho útil de una hoja (16.5 cm / 6.5 in).
4. **Verificación visual:** Renderizar con `.agents/skills/caseflow-editorial-visual-design/scripts/render_mermaid.py` y comprobar legibilidad real en PNG.

## 5. Ejemplo de Referencia (`erDiagram`)

```mermaid
---
config:
  theme: neutral
  fontFamily: '''Merriweather Variable'', serif'
---
erDiagram
    USERS ||--o{ HELP_DESK_MEMBERS : participa_en
    HELP_DESKS ||--o{ HELP_DESK_MEMBERS : integra
    HELP_DESKS ||--o{ TICKETS : gestiona
    USERS ||--o{ TICKETS : solicita_o_atiende
    TICKETS ||--o{ TICKET_MESSAGES : contiene

    USERS {
        int id PK
        varchar email UK
        varchar full_name
        varchar hashed_password
        boolean is_active
    }
    HELP_DESKS {
        int id PK
        varchar name
        varchar slug UK
        text ai_context_md
        boolean ai_enabled
    }
    TICKETS {
        int id PK
        int help_desk_id FK
        int requester_id FK
        int assigned_to_id FK
        varchar status
        varchar priority
    }
```
