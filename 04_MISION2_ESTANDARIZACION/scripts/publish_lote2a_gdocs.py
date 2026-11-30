#!/usr/bin/env python3
"""
Lote 2A — Publicación estandarizada en Google Docs de los documentos técnicos de arquitectura y modelado:
- Doc 02: Prototipo Bajo Componentes - CaseFlow AI
- Doc 07: Diagrama de Clases - CaseFlow AI
- Doc 09: Modelo Relacional - CaseFlow AI
- Doc 10: Diagrama de Despliegue - CaseFlow AI
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gdocs_master_builder import (
    publish_doc, h1, h2, h3, para, callout, bullet, bullet_plain, table, figure_placeholder
)

DIAG_PNG = Path("/home/molano/CaseFlow/04_MISION2_ESTANDARIZACION/03_DIAGRAMAS_MERMAID/rendered")
DIAG_SRC = Path("/home/molano/CaseFlow/04_MISION2_ESTANDARIZACION/03_DIAGRAMAS_MERMAID/sources")
PDF_OUT = Path("/home/molano/CaseFlow/04_MISION2_ESTANDARIZACION/04_DOCS_INTERVENIDOS/LOTE_2_GDOCS_PDF")


def build_doc_02():
    doc_id = "1fYlfljKoRNIiwJBD42nbeaRC19JeQwpiXin7TzHB8ok"
    spec = {
        "code": "CF-DOC-02",
        "title": "Prototipo Bajo Componentes — CaseFlow AI",
        "category": "Arquitectura de Interfaz y Componentes SPA",
        "version": "3.0",
        "date": "21 de noviembre de 2026",
        "version_history": [
            ["1.0", "22/10/2026", "Danna Palencia & Jairo Molano", "Prototipo navegable inicial en memoria (6 módulos conceptuales y motor heurístico).", "Superada"],
            ["2.0", "21/11/2026", "Danna Palencia & Jairo Molano", "Evolución verificada hacia SPA React 18 + FastAPI REST con 14 componentes y sistema trimodal.", "Base Verificada"],
            ["3.0", "21/11/2026", "Danna Palencia & Jairo Molano", "Estandarización Misión 2: portada unificada, reemplazo de código Mermaid por diagrama ELK renderizado y adición de User Journey.", "Vigente"],
        ],
    }

    a1, f1_ops = figure_placeholder(1, "Arquitectura jerárquica de componentes React SPA de CaseFlow AI agrupada por capas funcionales.", "Fuente: frontend/src/")
    a2, f2_ops = figure_placeholder(2, "Recorrido de experiencia de usuario (User Journey) desde el acceso trimodal hasta la atención formal de tickets.", "Elaboración propia")

    body = [
        h1("1. Introducción"),
        para("El presente documento consolida la arquitectura de interfaz y la descomposición modular basada en componentes de CaseFlow AI. Recupera íntegramente el diseño conceptual documentado en la versión 1.0 del 22 de octubre de 2026 (prototipo navegable demostrativo con seis módulos funcionales y un motor heurístico de asistencia) y formaliza su materialización real y verificable en el repositorio oficial (frontend/src/) como una aplicación web de página única (SPA) construida con React 18, TypeScript 5.6, Tailwind CSS 3.4 y Framer Motion 11, acoplada exclusivamente vía API REST al backend FastAPI."),
        h1("2. Objetivos"),
        bullet("Objetivo General", "Documentar de manera precisa la descomposición de componentes de interfaz de CaseFlow AI, sus responsabilidades técnicas, contratos de comunicación HTTP con el backend REST y reglas de diseño visual.", first=True),
        bullet("Trazabilidad Evolutiva", "Conservar la trazabilidad entre los siete conjuntos funcionales del prototipo inicial (31 casos de uso conceptuales y 5 capacidades de IA) y los 14 componentes React principales implementados en producción."),
        bullet("Estándar de Diseño Visual", "Especificar el sistema visual trimodal (Claro, Oscuro Neutro y AMOLED), la paleta Duo-Tone y los controles de ergonomía, animación y accesibilidad."),
        bullet("Separación de Flujos Críticos", "Detallar la separación de responsabilidades en los flujos clave: autenticación, creación de mesas, incorporación por enlace, radicación sin prioridad manual, inspección íntegra y atención técnica especializada.", last=True),
        h1("3. Evolución del Prototipo Conceptual a la Implementación Real"),
        para("La Tabla 1 sintetiza la transformación arquitectónica y funcional desde el prototipo inicial en memoria hasta la plataforma Cliente-Servidor operativa verificada en servidor VPS."),
        table(
            ["Dimensión", "Prototipo Inicial (22/10/2026 — v1.0)", "Implementación Verificada (21/11/2026 — v3.0)"],
            [
                ["Arquitectura", "SPA demostrativa aislada con mockData.ts en memoria.", "Aplicación Cliente-Servidor no monolítica: SPA React + FastAPI REST (38 rutas HTTP) + SQLite WAL (Docker / VPS)."],
                ["Roles y Multi-Tenancy", "2 roles en un único espacio (Usuario Regular / Soporte).", "Modelo Multi-Tenant por Mesa de Ayuda con 3 roles RBAC por espacio (admin, agent, requester)."],
                ["Autenticación", "Simulada localmente en AuthContext.", "Autenticación real con JWT (HS256), hashing Bcrypt y validación de sesión en servidor."],
                ["Modales de Tickets", "Modal único acoplado de detalle y edición.", "Separación estricta: TicketViewModal (inspección íntegra y triaje) y TicketAttendModal (atención formal, notas internas y Copiloto)."],
                ["Identidad Visual", "Prototipo base Tailwind.", "Sistema Trimodal (Claro / Oscuro Neutro / AMOLED), Duo-Tone (#E11D48/#F43F5E + Negro/Blanco), tipografías Google Sans + Alex Brush, botones pill (rounded-full) e isotipo 3D (CaseFlowLogo.tsx)."],
                ["Integración IA", "Heurísticas locales aisladas en cliente.", "Bóveda BYOK cifrada en backend con validación HTTPS real (ai_service.py) y motor contextual sobre HelpDeskContext persistido (ai_context.py)."],
            ],
            col_widths=[96, 180, 220], font_size=8.8
        ),
        h1("4. Arquitectura de Componentes React Implementada (frontend/src/)"),
        para("La SPA se organiza de manera jerárquica desde el punto de entrada main.tsx y el contenedor raíz App.tsx hacia vistas de nivel superior, modales transaccionales especializados y una capa centralizada de comunicación tipada (api.ts). La Figura 1 presenta la descomposición oficial de componentes verificada en código fuente."),
        *f1_ops,
        para("La arquitectura evita el acoplamiento directo entre componentes visuales y el transporte HTTP: todas las peticiones pasan por api.ts adjuntando automáticamente el token Bearer JWT y gestionando respuestas de error 400/401/403."),
        h1("5. Catálogo Detallado de Componentes de Interfaz"),
        para("A continuación se documentan las responsabilidades, endpoints consumidos y controles de acceso RBAC/UX de cada uno de los componentes activos en frontend/src/components/."),
        table(
            ["Componente", "Responsabilidad Técnica", "Endpoints Consumidos", "Controles RBAC / UX"],
            [
                ["CaseFlowLogo.tsx", "Isotipo vectorial oficial 3D duo-tone y wordmark web escalable.", "N/A", "Adaptación automática a modos Claro, Oscuro y AMOLED."],
                ["ThemeSelector.tsx", "Conmutador interactivo en vivo entre Claro, Oscuro Neutro y AMOLED.", "N/A (localStorage)", "Botones pill con retroalimentación táctil."],
                ["Navbar.tsx", "Barra superior con marca, selector de tema, perfil y cierre de sesión.", "/api/auth/me", "Libre de píldoras redundantes de estado de IA."],
                ["LandingPage.tsx", "Presentación comercial en 4 macro-secciones con mockups nativos.", "N/A", "Cero pruebas sintéticas públicas y cero etiquetas académicas."],
                ["AuthModal.tsx", "Registro e inicio de sesión con gestión de errores HTTP 400/401.", "/api/auth/login, /register", "AnimatePresence + backdrop-blur-md en 100% del viewport."],
                ["Dashboard.tsx", "Conmutador central 'Mis Mesas de Ayuda' con tarjetas Bento y métricas.", "/api/desks", "Sin bóveda global de IA; accesos directos a Crear y Unirse."],
                ["OnboardingWizardModal.tsx", "Asistente en 4 pasos (Identidad, Categorías, Prioridades/SLA, Confirmación).", "POST /api/desks/wizard", "Operación 100% autónoma sin requerir API Key."],
                ["JoinDeskModal.tsx", "Previsualización de mesa/rol e incorporación por enlace o código.", "GET /invitations/preview/{code}, POST /join", "Detección automática del parámetro ?join=CODIGO."],
                ["WorkspaceView.tsx", "Consola principal con pestañas condicionales, métricas Bento, gráficas y filtros SLA.", "/api/desks/{slug}/*", "Pestañas administrativas visibles solo si role === 'admin'."],
                ["TicketCreateModal.tsx", "Radicación de nuevas incidencias con botón opcional de refinamiento asistido.", "POST /tickets, /ai/refine-ticket", "Los solicitantes nunca seleccionan prioridad manualmente."],
                ["TicketViewModal.tsx", "Lectura íntegra sin truncamiento, línea de tiempo y triaje rápido staff.", "GET /tickets/{code}, PATCH /priority", "Notas internas excluidas para solicitantes; triaje solo staff/admin."],
                ["TicketAttendModal.tsx", "Atención técnica: toma de caso, respuesta pública/interna, diagnóstico y Copiloto.", "PATCH /assign, POST /comments, PATCH /status, /copilot/*", "Exclusivo para roles agent y admin."],
                ["RetrospectiveIngestionModal.tsx", "Ingesta de tickets históricos y directrices para sintetizar Help Desk Context.", "POST /context/ingest", "Exclusivo para rol admin."],
            ],
            col_widths=[108, 152, 118, 118], font_size=8.3
        ),
        callout("Nota de Mantenimiento", "El componente heredado TicketDetailModal.tsx fue sustituido funcionalmente en Fase 1 por la dupla TicketViewModal.tsx (inspección limpia) y TicketAttendModal.tsx (atención formal), reforzando la separación de responsabilidades."),
        h1("6. Recorrido de Experiencia de Usuario (User Journey)"),
        para("Para evaluar la fluidez ergonómica del diseño basado en componentes desde la perspectiva de los actores reales, la Figura 2 representa el recorrido completo de experiencia de usuario a través de las cuatro etapas principales de interacción."),
        *f2_ops,
        para("El recorrido minimiza la fricción en la incorporación por enlaces personalizados (?join=) y en la radicación de solicitudes sin exigir decisiones técnicas de prioridad al usuario final, concentrando la densidad operativa únicamente en el modal de atención del agente."),
        h1("7. Sistema de Diseño Visual (Software Craft Trimodal)"),
        bullet("Dos Tipografías Exclusivas", "Google Sans para toda la lectura, tablas y formularios; Alex Brush exclusivamente para acentos editoriales. Se prohíbe el uso de fuentes monoespaciadas (font-mono) en la interfaz de usuario.", first=True),
        bullet("Paleta Duo-Tone Estricta", "Acento primario Salmón/Fucsia (#E11D48 en modo claro, #F43F5E en modos oscuros); alto contraste estructural Negro carbón (#09090B) en modo claro y Blanco puro (#FFFFFF) en modos oscuros; superficies neutras sin tinte azulado (#FFFFFF/#F8F9FA en Claro, #121214/#18181B/#232328 en Oscuro Neutro y #000000/#0A0A0C en AMOLED)."),
        bullet("Geometría, Ergonomía y Movimiento", "Botones en forma de píldora (rounded-full) con micro-animaciones (hover:scale-105), bordes hairline de 1 px, alineación de íconos .craft-input-with-icon y modales con AnimatePresence + desenfoque de pantalla completa (fixed inset-0 z-[100] backdrop-blur-md).", last=True),
        h1("8. Verificación de Compilación del Prototipo de Producción"),
        para("La compilación estricta del paquete SPA fue verificada directamente en el servidor VPS (Node.js v20.20.2, TypeScript 5.6.3, Vite 5.4.21) mediante npm run build (tsc && vite build), arrojando los resultados de la Tabla 3."),
        table(
            ["Métrica de Compilación", "Resultado Verificado en VPS", "Estado"],
            [
                ["Errores TypeScript (tsc)", "0 errores y 0 advertencias críticas", "Aprobado"],
                ["Tiempo de empaquetado (vite build)", "2.24 segundos", "Aprobado"],
                ["dist/index.html", "1.04 kB", "Verificado"],
                ["dist/assets/index-*.css", "36.44 kB (6.81 kB gzip)", "Verificado"],
                ["dist/assets/index-*.js", "423.31 kB (115.59 kB gzip)", "Verificado"],
            ],
            col_widths=[180, 220, 96], font_size=9.0, status_col=2
        ),
    ]
    figures = [
        {"anchor": a1, "png": DIAG_PNG / "DIAG_02_01_componentes_spa.png", "mmd": DIAG_SRC / "DIAG_02_01_componentes_spa.mmd", "title": "Arquitectura de Componentes SPA React"},
        {"anchor": a2, "png": DIAG_PNG / "DIAG_02_02_journey_soporte.png", "mmd": DIAG_SRC / "DIAG_02_02_journey_soporte.mmd", "title": "User Journey de Soporte CaseFlow AI"},
    ]
    publish_doc(doc_id, spec, body, figures, PDF_OUT / "02_Prototipo_Bajo_Componentes.pdf")


def build_doc_07():
    doc_id = "1L8-X9yc0GNYX-8mFOK0r9cWNXB2doDqDoZ2oQUt-Sxg"
    spec = {
        "code": "CF-DOC-07",
        "title": "Diagrama de Clases UML — CaseFlow AI",
        "category": "Diseño Orientado a Objetos y Modelo de Dominio",
        "version": "3.0",
        "date": "21 de noviembre de 2026",
        "extra_meta": [["Anexo Editable", "07_Diagrama_Clases_CaseFlow_AI_Estructurado.drawio (carpeta Anexos_Diagramas_Editables)"]],
        "version_history": [
            ["1.0", "22/10/2026", "Danna Palencia & Jairo Molano", "Modelo conceptual inicial en draw.io correspondiente al prototipo en memoria.", "Superada"],
            ["2.0", "21/11/2026", "Danna Palencia & Jairo Molano", "Sincronización 100% con 11 entidades SQLAlchemy (models.py) y 2 servicios.", "Base Verificada"],
            ["3.0", "21/11/2026", "Danna Palencia & Jairo Molano", "Estandarización Misión 2: eliminación de código Mermaid visible y reemplazo por 3 diagramas UML renderizados (panorámico + 2 subdominios legibles).", "Vigente"],
        ],
    }
    a1, f1_ops = figure_placeholder(1, "Diagrama de Clases UML panorámico de CaseFlow AI — 11 entidades ORM y 2 servicios de dominio con multiplicidades.", "Fuente: backend/app/models.py y services/")
    a2, f2_ops = figure_placeholder(2, "Subdominio de Identidad, Multi-Tenancy, Invitaciones y Catálogos SLA (atributos y tipos exactos).", "Fuente: backend/app/models.py")
    a3, f3_ops = figure_placeholder(3, "Subdominio de Tickets, Comentarios, Bóveda BYOK, Gobernanza IA y Capa de Servicios.", "Fuente: backend/app/models.py y services/")

    body = [
        h1("1. Introducción y Objetivo"),
        para("Este documento formaliza el modelo estático orientado a objetos (Diagrama de Clases UML) de CaseFlow AI, verificado directamente contra el código fuente en backend/app/models.py, backend/app/services/crypto_service.py y backend/app/services/ai_service.py. Sustituye la aproximación conceptual inicial del prototipo en memoria por las once (11) clases persistentes de SQLAlchemy ORM y las dos (2) clases de servicio que sustentan la operación multi-tenant, la bóveda BYOK aislada por mesa, las invitaciones personalizadas y la matriz de gobernanza RBAC."),
        h1("2. Arquitectura Estática de Clases (Descomposición Modular)"),
        para("Para garantizar máxima legibilidad en lectura digital e impresión sin reducir el texto a tamaños microscópicos, el modelo orientado a objetos se presenta en tres vistas complementarias: una vista panorámica de relaciones y multiplicidades (Figura 1) y dos vistas detalladas con todos los atributos y operaciones por subdominio (Figuras 2 y 3)."),
        h2("2.1. Vista Panorámica del Modelo de Dominio y Servicios"),
        para("La Figura 1 ilustra la topología completa de composición, asociación y dependencia entre el núcleo de identidad (User), el contenedor multi-tenant (HelpDesk), la operación de casos (Ticket) y los servicios criptográficos y de conectividad IA."),
        *f1_ops,
        para("Obsérvese cómo HelpDesk actúa como raíz de agregado multi-tenant con relaciones de composición (cascade='all, delete-orphan') hacia membresías, invitaciones, credenciales BYOK, categorías, prioridades, contexto 1:1, toggles de IA y tickets."),
        h2("2.2. Subdominio de Identidad, Multi-Tenancy y Catálogos"),
        para("La Figura 2 detalla los atributos, restricciones de clave primaria/única/foránea y tipos exactos de las seis entidades que gobiernan la autenticación, pertenencia por rol, invitaciones con tope de uso/caducidad y matrices SLA."),
        *f2_ops,
        h2("2.3. Subdominio de Tickets, Bóveda BYOK, Gobernanza IA y Servicios"),
        para("La Figura 3 presenta las cinco entidades operativas de tickets e inteligencia artificial junto con las firmas de métodos de CryptoService (cifrado simétrico Fernet) y AIService (catálogo PROVIDER_MODELS y validación HTTPS saliente)."),
        *f3_ops,
        h1("3. Responsabilidades por Paquete y Clase"),
        para("La Tabla 1 agrupa las trece clases del sistema por dominio arquitectónico, detallando su responsabilidad exacta dentro de la aplicación."),
        table(
            ["Paquete / Dominio", "Clases Incluidas", "Propósito Arquitectónico Verificado"],
            [
                ["Identidad y Acceso", "User, HelpDeskMember, HelpDeskInvitation", "Autenticación JWT/Bcrypt, membresía multi-tenant por rol (admin, agent, requester), suspensión lógica (is_active) e invitaciones autónomas con caducidad y límite de usos."],
                ["Núcleo Multi-Tenant", "HelpDesk, Category, Priority", "Aislamiento por help_desk_id, catálogos configurables de categorías y matrices SLA de primera respuesta y resolución."],
                ["Ciclo de Vida de Casos", "Ticket, TicketComment", "Trazabilidad integral de incidencias, prioridad opcional (priority_id nullable en mesas manuales), asignación, cierre (resolved_at) y segregación de notas internas (is_internal)."],
                ["Bóveda BYOK y Gobernanza IA", "UserAICredential, HelpDeskContext, AIFeatureToggle", "Credenciales cifradas aisladas por mesa, memoria operativa Markdown versionada (1:1) y matriz granular de 5 capacidades IA por rol."],
                ["Capa de Servicios", "CryptoService, AIService", "Cifrado simétrico Fernet con clave derivada SHA-256 y validación HTTPS saliente de claves y latencia (ms) contra Gemini, OpenAI y Claude."],
            ],
            col_widths=[108, 138, 250], font_size=8.8
        ),
        h1("4. Trazabilidad y Coherencia con el Código Fuente"),
        bullet("Entidades ORM (backend/app/models.py)", "137 sentencias ejecutables con 100% de cobertura certificada en Pytest (21/11/2026).", first=True),
        bullet("Contratos DTO (backend/app/schemas.py)", "259 sentencias Pydantic v2 con 100% de cobertura certificada en Pytest."),
        bullet("Servicios Base", "crypto_service.py (14 sentencias, 100% cobertura) y ai_service.py (44 sentencias, catálogo PROVIDER_MODELS de 6 modelos en 3 proveedores)."),
        bullet("Evolución respecto al anexo histórico .drawio", "El diagrama inicial del prototipo modelaba únicamente 2 roles sin multi-tenancy ni invitaciones; la versión vigente incorpora HelpDesk, HelpDeskMember, HelpDeskInvitation, UserAICredential, HelpDeskContext y AIFeatureToggle.", last=True),
    ]
    figures = [
        {"anchor": a1, "png": DIAG_PNG / "DIAG_07_01_clases_panoramico.png", "mmd": DIAG_SRC / "DIAG_07_01_clases_panoramico.mmd", "title": "Diagrama de Clases UML Panorámico"},
        {"anchor": a2, "png": DIAG_PNG / "DIAG_07_02_clases_nucleo_identidad.png", "mmd": DIAG_SRC / "DIAG_07_02_clases_nucleo_identidad.mmd", "title": "Diagrama de Clases Subdominio Identidad y Mesas"},
        {"anchor": a3, "png": DIAG_PNG / "DIAG_07_03_clases_tickets_ia.png", "mmd": DIAG_SRC / "DIAG_07_03_clases_tickets_ia.mmd", "title": "Diagrama de Clases Subdominio Tickets e IA"},
    ]
    publish_doc(doc_id, spec, body, figures, PDF_OUT / "07_Diagrama_de_Clases.pdf")


def build_doc_09():
    doc_id = "1Adv30Q_y-flWddrrvaJ_dlmUvzbui4UgFN4ZO5WQp08"
    spec = {
        "code": "CF-DOC-09",
        "title": "Modelo Relacional y Diccionario de Datos — CaseFlow AI",
        "category": "Diseño de Base de Datos e Integridad Referencial",
        "version": "3.0",
        "date": "21 de noviembre de 2026",
        "extra_meta": [["Anexo Editable", "09_Modelo_Relacional_CaseFlow_AI_Bien_Estructurado.drawio (carpeta Anexos_Diagramas_Editables)"]],
        "version_history": [
            ["1.0", "22/10/2026", "Danna Palencia & Jairo Molano", "Esquema relacional conceptual inicial del prototipo.", "Superada"],
            ["2.0", "21/11/2026", "Danna Palencia & Jairo Molano", "Sincronización 100% con las 11 tablas SQLAlchemy ORM en backend/app/models.py.", "Base Verificada"],
            ["3.0", "21/11/2026", "Danna Palencia & Jairo Molano", "Estandarización Misión 2: reemplazo de código Mermaid por 3 diagramas ER renderizados (panorámico + 2 subesquemas detallados) y portada unificada.", "Vigente"],
        ],
    }
    a1, f1_ops = figure_placeholder(1, "Diagrama Entidad-Relación (ER) panorámico de las 11 tablas relacionales con cardinalidades y reglas de integridad.", "Fuente: backend/app/models.py")
    a2, f2_ops = figure_placeholder(2, "Subesquema ER detallado — Identidad, Mesas Multi-Tenant, Membresías, Invitaciones y Catálogos SLA.", "Fuente: backend/app/models.py")
    a3, f3_ops = figure_placeholder(3, "Subesquema ER detallado — Tickets, Comentarios, Bóveda BYOK, Memoria Contextual y Toggles de IA.", "Fuente: backend/app/models.py")

    body = [
        h1("1. Introducción y Motor de Persistencia"),
        para("Este documento especifica el Modelo Entidad-Relación (ER) y el Diccionario de Datos oficial de la plataforma CaseFlow AI, implementado sobre SQLAlchemy 2.0 ORM. En el entorno operativo actual (contenedores Docker Compose y servidor VPS Linux) la persistencia utiliza SQLite 3 en modo WAL (volumen Docker /app/data/caseflow.db) con inicialización automática y migraciones defensivas en backend/app/database.py, preservando compatibilidad directa con PostgreSQL mediante la variable de entorno DATABASE_URL."),
        h1("2. Modelo Entidad-Relación (Notación Pata de Gallo)"),
        para("Con el fin de ofrecer tanto una visión integral de las relaciones entre las 11 tablas como la lectura nítida de cada columna, tipo de dato y restricción PK/FK/UK, el modelo relacional se descompone en una vista panorámica (Figura 1) y dos subesquemas detallados por dominio (Figuras 2 y 3)."),
        h2("2.1. Vista Panorámica del Esquema Relacional"),
        para("La Figura 1 muestra todas las relaciones referenciales, cardinalidades exactas y políticas ON DELETE CASCADE / UNIQUE definidas en el esquema de persistencia."),
        *f1_ops,
        para("La tabla help_desks constituye el pivote de aislamiento multi-tenant: al eliminar una mesa se propagan de manera controlada las eliminaciones en cascada sobre sus miembros, invitaciones, credenciales BYOK, catálogos, contexto 1:1, toggles y tickets."),
        h2("2.2. Subesquema de Identidad, Mesas, Invitaciones y Catálogos"),
        para("La Figura 2 detalla las columnas, tipos de datos e índices únicos de las seis tablas responsables de la autenticación, membresía RBAC, enlaces de invitación y parametrización de categorías y SLAs."),
        *f2_ops,
        h2("2.3. Subesquema de Tickets, Bóveda BYOK y Gobernanza de IA"),
        para("La Figura 3 expone en detalle las columnas de las tablas de operación de incidencias (tickets y ticket_comments) junto con la capa de IA aislada por mesa (user_ai_credentials, help_desk_contexts y ai_feature_toggles)."),
        *f3_ops,
        h1("3. Diccionario de Tablas, Restricciones e Integridad Referencial"),
        para("La Tabla 1 consolida el diccionario oficial de las once (11) tablas verificadas en backend/app/models.py."),
        table(
            ["#", "Tabla", "Clave Primaria / Índices Únicos", "Claves Foráneas y Reglas", "Propósito en el Dominio"],
            [
                ["1", "users", "id (PK), email (UK, INDEX)", "—", "Cuentas registradas con contraseña hasheada en Bcrypt (hashed_password)."],
                ["2", "help_desks", "id (PK), slug (UK, INDEX)", "owner_id -> users.id", "Espacios multi-tenant independientes con bandera maestra is_ai_enabled."],
                ["3", "help_desk_members", "id (PK)", "help_desk_id (CASCADE), user_id (CASCADE)", "Relación N:M usuario–mesa con rol RBAC (admin, agent, requester) y suspensión lógica is_active."],
                ["4", "help_desk_invitations", "id (PK), code (UK, INDEX)", "help_desk_id (CASCADE), created_by_id (CASCADE)", "Enlaces personalizados con rol, etiqueta, max_uses, uses_count y expires_at."],
                ["5", "user_ai_credentials", "id (PK)", "user_id (CASCADE), help_desk_id (CASCADE, nullable)", "Bóveda BYOK aislada por mesa con encrypted_api_key (Fernet) y latency_ms."],
                ["6", "categories", "id (PK)", "help_desk_id -> help_desks.id (CASCADE)", "Catálogo de áreas/servicios propio de cada mesa de ayuda."],
                ["7", "priorities", "id (PK)", "help_desk_id -> help_desks.id (CASCADE)", "Matriz de urgencia (niveles 1 a 4) con sla_response_hours y sla_resolution_hours."],
                ["8", "help_desk_contexts", "id (PK), help_desk_id (UK)", "help_desk_id -> help_desks.id (CASCADE)", "Relación 1:1 para almacenar la memoria Markdown (content) y su version incremental."],
                ["9", "ai_feature_toggles", "id (PK)", "help_desk_id -> help_desks.id (CASCADE)", "Políticas granulares para las 5 capacidades IA con banderas por rol y activación global."],
                ["10", "tickets", "id (PK), ticket_code (UK, INDEX)", "help_desk_id (CASCADE), requester_id, assignee_id/category_id/priority_id (nullable)", "Incidencias SPOC; priority_id admite NULL en mesas manuales antes del triaje staff."],
                ["11", "ticket_comments", "id (PK)", "ticket_id (CASCADE), user_id -> users.id", "Hilo cronológico de respuestas públicas (is_internal=False) y notas internas (is_internal=True)."],
            ],
            col_widths=[22, 92, 98, 128, 156], font_size=8.2
        ),
        h1("4. Consideraciones de Normalización y Seguridad de Datos"),
        bullet("Tercera Forma Normal (3FN)", "Las entidades separan identidad, membresía multi-tenant, catálogos configurables, gobierno de IA y trazabilidad operativa sin dependencias transitivas ni redundancias.", first=True),
        bullet("Protección de Secretos en Reposo", "Ninguna contraseña ni API Key se almacena en texto plano: hashed_password utiliza Bcrypt y encrypted_api_key emplea Fernet (AES-128-CBC + HMAC-SHA256 con clave derivada SHA-256)."),
        bullet("Preservación de Historial Operativo", "La suspensión de un miembro (help_desk_members.is_active = False) revoca inmediatamente el acceso vía HTTP 403 sin borrar sus tickets ni comentarios históricos.", last=True),
    ]
    figures = [
        {"anchor": a1, "png": DIAG_PNG / "DIAG_09_01_er_panoramico.png", "mmd": DIAG_SRC / "DIAG_09_01_er_panoramico.mmd", "title": "Modelo Relacional ER Panorámico"},
        {"anchor": a2, "png": DIAG_PNG / "DIAG_09_02_er_identidad_mesas.png", "mmd": DIAG_SRC / "DIAG_09_02_er_identidad_mesas.mmd", "title": "Subesquema ER Identidad y Mesas"},
        {"anchor": a3, "png": DIAG_PNG / "DIAG_09_03_er_tickets_byok.png", "mmd": DIAG_SRC / "DIAG_09_03_er_tickets_byok.mmd", "title": "Subesquema ER Tickets y Bóveda BYOK"},
    ]
    publish_doc(doc_id, spec, body, figures, PDF_OUT / "09_Modelo_Relacional.pdf")


def build_doc_10():
    doc_id = "110DLIuv3HNBUhNc5n6aSf1Z8iuCU1NDVt4oM_OUMMUw"
    spec = {
        "code": "CF-DOC-10",
        "title": "Diagrama y Arquitectura de Despliegue — CaseFlow AI",
        "category": "Infraestructura, Contenerización y Topología de Red",
        "version": "3.0",
        "date": "21 de noviembre de 2026",
        "version_history": [
            ["1.0", "03/11/2026", "Danna Palencia & Jairo Molano", "Topología inicial contenerizada sobre GitHub Codespaces.", "Superada"],
            ["2.0", "21/11/2026", "Danna Palencia & Jairo Molano", "Actualización a operación verificada en servidor VPS Linux (nihon-server) + Docker Compose.", "Base Verificada"],
            ["3.0", "21/11/2026", "Danna Palencia & Jairo Molano", "Estandarización Misión 2: corrección a 38 rutas HTTP reales, reemplazo de código Mermaid por diagrama ELK + vista architecture-beta.", "Vigente"],
        ],
    }
    a1, f1_ops = figure_placeholder(1, "Diagrama de Despliegue de CaseFlow AI — Nodo Cliente, VPS Linux (nihon-server), contenedores Docker Compose y tráfico saliente BYOK.", "Fuente: docker-compose.yml y frontend/nginx.conf")
    a2, f2_ops = figure_placeholder(2, "Topología de servicios, puertos expuestos y enrutamiento de proxy inverso en caseflow-network.", "Fuente: docker-compose.yml")

    body = [
        h1("1. Introducción y Objetivo"),
        para("Este documento describe la topología física y lógica de despliegue de CaseFlow AI, evidenciando su arquitectura Cliente-Servidor no monolítica y documentando el entorno operativo real verificado tras la migración desde GitHub Codespaces (descontinuado por agotamiento de cuota mensual) hacia el servidor VPS Linux (nihon-server, Ubuntu 24.04.5 LTS x86_64)."),
        h1("2. Arquitectura de Despliegue por Capas"),
        bullet("Capa Cliente (Navegador Web)", "Ejecuta la SPA compilada en React 18 + TypeScript + Tailwind CSS + Framer Motion con soporte trimodal (Claro, Oscuro Neutro y AMOLED).", first=True),
        bullet("Capa de Presentación y Proxy Inverso (caseflow-frontend — Nginx 1.31 Alpine)", "Contenedor multi-stage (construido con node:20-alpine y servido con nginx:alpine) que expone puertos 5173 y 80, sirve activos estáticos con compresión Gzip y enruta transparentemente /api/* hacia http://backend:8000/api/ eliminando conflictos de CORS."),
        bullet("Capa de Lógica de Negocio (caseflow-backend — FastAPI + Uvicorn ASGI)", "Contenedor python:3.12-slim expuesto en el puerto 8000 con 38 rutas HTTP operativas (36 endpoints de negocio en 5 routers y 2 sondas), documentación OpenAPI (/api/docs) y sonda de salud integrada (/api/health)."),
        bullet("Capa de Persistencia (caseflow-data)", "Volumen persistente Docker montado en /app/data/caseflow.db (SQLite en modo WAL mediante SQLAlchemy ORM), preparado para conmutar a PostgreSQL ajustando DATABASE_URL."),
        bullet("Capa Externa de Proveedores IA (BYOK — Zero Ingress)", "Comunicación estrictamente saliente vía HTTPS/TLS (puerto 443) hacia Google Gemini API, OpenAI API y Anthropic Claude API usando la clave cifrada de cada mesa de ayuda.", last=True),
        h1("3. Diagrama de Despliegue y Topología de Servicios"),
        para("La Figura 1 detalla la distribución completa de nodos, contenedores, red puente interna, volumen persistente y enlaces salientes TLS hacia los proveedores BYOK verificados en el VPS."),
        *f1_ops,
        para("Para facilitar la consulta rápida de puertos y fronteras de red durante la sustentación y operación, la Figura 2 sintetiza la topología de servicios e infraestructura mediante un diagrama de arquitectura orientada a servicios."),
        *f2_ops,
        h1("4. Especificación de Puertos, Protocolos y Healthchecks Verificados"),
        para("La Tabla 1 resume los endpoints de verificación, puertos y estados de salud comprobados directamente en el servidor VPS el 21 de noviembre de 2026."),
        table(
            ["Componente / Servicio", "Contenedor / Proceso", "Protocolo", "Puerto", "Endpoint de Verificación", "Estado en VPS"],
            [
                ["Frontend SPA + Proxy Inverso", "caseflow-frontend (Nginx 1.31)", "HTTP", "5173, 80", "http://127.0.0.1:5173/", "Healthy (HTTP 200)"],
                ["Proxy API hacia Backend", "caseflow-frontend -> backend", "HTTP", "5173 -> 8000", "http://127.0.0.1:5173/api/health", "Verificado (HTTP 200)"],
                ["Backend API REST", "caseflow-backend (Uvicorn)", "HTTP", "8000", "http://127.0.0.1:8000/api/health", "Healthy (HTTP 200)"],
                ["Documentación OpenAPI", "caseflow-backend", "HTTP", "8000", "http://127.0.0.1:8000/api/docs", "Operativo"],
                ["Proveedores BYOK Externos", "Saliente (httpx.AsyncClient)", "HTTPS (TLS)", "443", "/v1beta/models, /v1/models", "Saliente bajo demanda"],
            ],
            col_widths=[108, 100, 48, 56, 112, 72], font_size=8.3, status_col=5
        ),
        h1("5. Modos de Operación y Variables de Entorno"),
        bullet("Modo Contenedores (Recomendado)", "docker compose up -d --build (o ./start.sh). Construye y levanta caseflow-backend y caseflow-frontend con política restart: unless-stopped y dependencia condicional service_healthy.", first=True),
        bullet("Modo Desarrollo Nativo (VPS)", "./start.sh native ejecuta backend/venv (Python 3.12.3 + Uvicorn --reload) y frontend/node_modules (Vite Dev Server en puerto 5173)."),
        bullet("Variables de Entorno Clave (.env.example)", "DATABASE_URL, SECRET_KEY, ENCRYPTION_KEY y PORT.", last=True),
        h1("6. Consideraciones de Seguridad y Endurecimiento de Producción"),
        bullet("Zero Ingress AI", "El servidor jamás recibe conexiones entrantes desde proveedores externos de IA; toda consulta es iniciada por el backend con timeout de 8 segundos.", first=True),
        bullet("Aislamiento de Red Interna", "El contenedor frontend se comunica con el backend exclusivamente a través de la red privada Docker caseflow-network."),
        bullet("Endurecimiento Previo a Exposición Pública", "Sustituir los valores por defecto de SECRET_KEY y ENCRYPTION_KEY en docker-compose.yml por secretos inyectados vía .env, restringir allow_origins en el middleware CORS de backend/app/main.py y publicar tras terminador HTTPS/TLS (Cloudflare Tunnel o Nginx con Let's Encrypt).", last=True),
    ]
    figures = [
        {"anchor": a1, "png": DIAG_PNG / "DIAG_10_01_despliegue_vps_docker.png", "mmd": DIAG_SRC / "DIAG_10_01_despliegue_vps_docker.mmd", "title": "Diagrama de Despliegue VPS y Docker Compose"},
        {"anchor": a2, "png": DIAG_PNG / "DIAG_10_02_architecture_services.png", "mmd": DIAG_SRC / "DIAG_10_02_architecture_services.mmd", "title": "Topología de Servicios caseflow-network"},
    ]
    publish_doc(doc_id, spec, body, figures, PDF_OUT / "10_Diagrama_de_Despliegue.pdf")


if __name__ == "__main__":
    build_doc_02()
    build_doc_07()
    build_doc_09()
    build_doc_10()
    print("LOTE 2A (DOCS 02, 07, 09, 10) COMPLETED.")
