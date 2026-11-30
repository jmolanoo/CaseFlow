#!/usr/bin/env python3
"""
Misión 3 — Actualización y enriquecimiento exhaustivo de Lote 2A en Google Docs:
- Doc 02: Prototipo Bajo Componentes (con 4 figuras incluyendo evidencias visuales reales de la UI en vivo y matriz de correspondencia RF/CU/HU).
- Doc 07: Diagrama de Clases UML (con catálogo detallado de atributos, métodos, relaciones, multiplicidades y 7 modelos PROVIDER_MODELS).
- Doc 09: Modelo Relacional (con diccionario de datos columna por columna de las 11 tablas y matriz de constraints PK/FK/UK/NOT NULL/DEFAULT/CASCADE).
- Doc 10: Diagrama de Despliegue (con análisis del nivel de despliegue Local vs Cloud VPS nihon-server, procedimiento, evidencias docker ps y limitaciones).
"""
import shutil
import sys
from pathlib import Path

sys.path.insert(0, "/home/molano/CaseFlow/04_MISION2_ESTANDARIZACION/scripts")
import gdocs_master_builder as gmb
from gdocs_master_builder import (
    publish_doc, h1, h2, h3, para, callout, bullet, bullet_plain, code_block, table, table_caption, figure_placeholder
)

DIAG_PNG = Path("/home/molano/CaseFlow/04_MISION2_ESTANDARIZACION/03_DIAGRAMAS_MERMAID/rendered")
DIAG_SRC = Path("/home/molano/CaseFlow/04_MISION2_ESTANDARIZACION/03_DIAGRAMAS_MERMAID/sources")
PDF_OUT = Path("/home/molano/CaseFlow/04_MISION2_ESTANDARIZACION/04_DOCS_INTERVENIDOS/LOTE_2_GDOCS_PDF")
PDF_19_DIR = Path("/home/molano/CaseFlow/05_MISION3_AUDITORIA_RUBRICAS/03_PDFS_19_ENTREGABLES")


def build_doc_02():
    doc_id = "1fYlfljKoRNIiwJBD42nbeaRC19JeQwpiXin7TzHB8ok"
    spec = {
        "code": "CF-DOC-02",
        "title": "Prototipo Bajo Componentes — CaseFlow AI",
        "category": "Arquitectura de Interfaz, Navegación y Evidencias Visuales SPA",
        "version": "4.0",
        "date": "21 de noviembre de 2026",
        "status": "Aprobado — Auditoría Integral de Rúbricas (Misión 3)",
        "extra_meta": [
            ["Correos e Identificación Equipo", "Danna Nerieth Palencia (danna@usco.edu.co) · Jairo Molano Salgado (Cód. 20222208068 | u20222208068@usco.edu.co)"],
            ["Docente Supervisor / PO", "Ing. Eduardo Martínez Vidal (eduardo.martinez@usco.edu.co)"],
        ],
        "version_history": [
            ["1.0", "22/10/2026", "Danna Palencia & Jairo Molano", "Prototipo navegable inicial en memoria (6 módulos conceptuales y motor heurístico).", "Superada"],
            ["2.0", "21/11/2026", "Danna Palencia & Jairo Molano", "Evolución verificada hacia SPA React 18 + FastAPI REST con 14 componentes y sistema trimodal.", "Base Verificada"],
            ["3.0", "21/11/2026", "Danna Palencia & Jairo Molano", "Estandarización Misión 2: portada unificada, diagrama ELK de componentes y User Journey.", "Verificada"],
            ["4.0", "21/11/2026", "Danna Palencia & Jairo Molano", "Auditoría Misión 3: incorporación de evidencias visuales reales capturadas de la aplicación en vivo (3 modos, Dashboard, Workspace, TicketAttendModal y Bóveda BYOK) y matriz de correspondencia con requisitos RF/CU/HU.", "Vigente"],
        ],
    }

    a1, f1_ops = figure_placeholder(1, "Arquitectura jerárquica de componentes React SPA de CaseFlow AI agrupada por capas funcionales.", "Fuente: frontend/src/")
    a2, f2_ops = figure_placeholder(2, "Recorrido de experiencia de usuario (User Journey) desde el acceso trimodal hasta la atención formal de tickets.", "Elaboración propia")
    a3, f3_ops = figure_placeholder(3, "Evidencia visual real del prototipo en producción — Landing Page en Modo Claro, Oscuro Neutro, AMOLED y Dashboard Central 'Mis Mesas de Ayuda'.", "Captura real en vivo http://127.0.0.1:5173")
    a4, f4_ops = figure_placeholder(4, "Evidencia visual real del prototipo en producción — Conmutador Multi-Tenant, Workspace Operativo SLA, Modal de Atención Formal (TicketAttendModal) y Bóveda BYOK Aislada por Mesa.", "Captura real en vivo http://127.0.0.1:5173")

    body = [
        h1("1. Introducción"),
        para("El presente documento consolida la arquitectura de interfaz, la descomposición modular basada en componentes, los flujos de navegación, la correspondencia con los requisitos y las evidencias visuales reales de CaseFlow AI. Recupera íntegramente el diseño conceptual documentado en la versión 1.0 del 22 de octubre de 2026 y formaliza su materialización real y verificable en el repositorio oficial (frontend/src/) como una aplicación web de página única (SPA) construida con React 18.3, TypeScript 5.6, Tailwind CSS 3.4 y Framer Motion 11.11, acoplada exclusivamente vía API REST al backend FastAPI."),
        h1("2. Objetivos"),
        bullet("Objetivo General", "Documentar de manera precisa la descomposición de componentes de interfaz de CaseFlow AI, sus flujos de navegación, contratos HTTP con el backend REST, reglas de diseño UX/UI, correspondencia con requisitos y evidencias visuales en ejecución real.", first=True),
        bullet("Trazabilidad Evolutiva y de Requisitos", "Vincular explícitamente cada componente React de frontend/src/components/ con los requerimientos funcionales (RF-01 a RF-23), casos de uso (CU-01 a CU-16) e historias de usuario (HU-CF-001 a HU-CF-046)."),
        bullet("Estándar de Diseño Visual UX/UI", "Especificar y demostrar visualmente el sistema trimodal (Claro, Oscuro Neutro y AMOLED), la paleta Duo-Tone, las dos tipografías exclusivas (Google Sans y Alex Brush) y la geometría de botones pill."),
        bullet("Separación de Flujos Críticos", "Detallar la separación de responsabilidades en los flujos clave: autenticación, creación de mesas, incorporación por enlace, radicación sin prioridad manual, inspección íntegra y atención técnica especializada.", last=True),
        h1("3. Evolución del Prototipo Conceptual a la Implementación Real"),
        para("La Tabla 1 sintetiza la transformación arquitectónica y funcional desde el prototipo inicial en memoria hasta la plataforma Cliente-Servidor operativa verificada en servidor VPS."),
        table_caption(1, "Comparativa evolutiva entre el prototipo conceptual v1.0 y la aplicación SPA en producción v4.0."),
        table(
            ["Dimensión", "Prototipo Inicial (22/10/2026 — v1.0)", "Implementación Verificada (21/11/2026 — v4.0)"],
            [
                ["Arquitectura", "SPA demostrativa aislada con mockData.ts en memoria.", "Aplicación Cliente-Servidor no monolítica: SPA React + FastAPI REST (38 rutas HTTP) + SQLite WAL (Docker / VPS)."],
                ["Roles y Multi-Tenancy", "2 roles en un único espacio (Usuario Regular / Soporte).", "Modelo Multi-Tenant por Mesa de Ayuda con 3 roles RBAC por espacio (admin, agent, requester)."],
                ["Autenticación", "Simulada localmente en AuthContext.", "Autenticación real con JWT (HS256), hashing Bcrypt y validación de sesión en servidor."],
                ["Modales de Tickets", "Modal único acoplado de detalle y edición.", "Separación estricta: TicketViewModal (inspección íntegra y triaje) y TicketAttendModal (atención formal, notas internas y Copiloto)."],
                ["Identidad Visual", "Prototipo base Tailwind.", "Sistema Trimodal (Claro / Oscuro Neutro / AMOLED), Duo-Tone (#E11D48/#F43F5E + Negro/Blanco), tipografías Google Sans + Alex Brush, botones pill (rounded-full) e isotipo 3D (CaseFlowLogo.tsx)."],
                ["Integración IA", "Heurísticas locales aisladas en cliente.", "Bóveda BYOK cifrada en backend con validación HTTPS real (ai_service.py) y motor contextual sobre HelpDeskContext persistido (ai_context.py)."],
            ],
            col_widths=[96, 180, 220], font_size=8.6
        ),
        h1("4. Arquitectura de Componentes React y Flujos de Navegación"),
        para("La SPA se organiza de manera jerárquica desde el punto de entrada main.tsx y el contenedor raíz App.tsx hacia vistas de nivel superior, modales transaccionales especializados y una capa centralizada de comunicación tipada (api.ts). La Figura 1 presenta la descomposición oficial de componentes verificada en código fuente."),
        *f1_ops,
        para("La arquitectura de navegación implementa cuatro flujos principales desacoplados:"),
        bullet("Flujo 1 — Acceso Público y Autenticación", "LandingPage.tsx -> ThemeSelector.tsx (conmutación trimodal en vivo) -> AuthModal.tsx (POST /api/auth/login o /register) -> redirección reactiva al Dashboard Central.", first=True),
        bullet("Flujo 2 — Gestión e Incorporación Multi-Tenant", "Dashboard.tsx ('Mis Mesas de Ayuda') -> OnboardingWizardModal.tsx (creación atómica en 4 pasos sin requerir IA) o JoinDeskModal.tsx (detección automática de ?join=CODIGO, previsualización y unión con rol asignado)."),
        bullet("Flujo 3 — Radicación e Inspección Segura", "WorkspaceView.tsx -> TicketCreateModal.tsx (radicación sin elección manual de prioridad; refinamiento opcional si IA activa) -> TicketViewModal.tsx (lectura íntegra sin recortes, ocultamiento de notas internas a solicitantes y triaje rápido PATCH /priority para staff)."),
        bullet("Flujo 4 — Atención Técnica Formal y Gobernanza IA", "TicketViewModal.tsx / WorkspaceView.tsx -> TicketAttendModal.tsx (exclusivo agent/admin: toma de caso, respuesta pública o nota interna, sugerencias Copiloto con confirmación humana y diagnóstico de cierre con aprendizaje dinámico) + pestañas administrativas exclusivas para role === 'admin' (Usuarios e Invitaciones, Conexión de IA BYOK, Memoria y Aprendizaje, Gobernanza RBAC).", last=True),
        h1("5. Catálogo Detallado y Matriz de Correspondencia con Requisitos"),
        para("La Tabla 2 documenta las responsabilidades técnicas, endpoints consumidos, controles RBAC/UX y la trazabilidad exacta hacia Requerimientos Funcionales (RF), Casos de Uso (CU) e Historias de Usuario (HU) de cada componente en frontend/src/components/."),
        table_caption(2, "Catálogo de componentes React SPA y matriz de correspondencia con requisitos (RF, CU, HU)."),
        table(
            ["Componente (frontend/src/)", "Responsabilidad yFuncionalidad Principal", "Endpoints Consumidos", "Correspondencia RF / CU / HU"],
            [
                ["CaseFlowLogo.tsx", "Isotipo vectorial oficial 3D duo-tone y wordmark web escalable.", "N/A (Vectorial SVG)", "RF-23 | CU-15 | HU-CF-046"],
                ["ThemeSelector.tsx", "Conmutador interactivo en vivo entre Claro, Oscuro Neutro y AMOLED.", "localStorage (theme)", "RF-23 | CU-15 | HU-CF-046"],
                ["Navbar.tsx", "Barra superior con marca, selector trimodal, perfil y cierre de sesión.", "GET /api/auth/me", "RF-02, 23 | CU-01, 15 | HU-CF-004, 013"],
                ["LandingPage.tsx", "Presentación comercial en 4 macro-secciones con mockups nativos.", "N/A (Pública)", "RF-23 | CU-15 | HU-CF-046"],
                ["AuthModal.tsx", "Registro e inicio de sesión con gestión de errores HTTP 400/401 y blur.", "POST /api/auth/login, /register", "RF-01, 02 | CU-01 | HU-CF-001"],
                ["Dashboard.tsx", "Conmutador central 'Mis Mesas de Ayuda' con tarjetas Bento y analítica.", "GET /api/desks", "RF-05, 22 | CU-14 | HU-CF-028, 043"],
                ["OnboardingWizardModal.tsx", "Asistente en 4 pasos (Identidad, Categorías, Prioridades/SLA, Confirmación).", "POST /api/desks/wizard", "RF-04, 06 | CU-02 | HU-CF-025..027, 037"],
                ["JoinDeskModal.tsx", "Previsualización de mesa/rol e incorporación autónoma por enlace o código.", "GET /invitations/preview/{code}, POST /join", "RF-08 | CU-13 | HU-CF-022, 043"],
                ["WorkspaceView.tsx", "Consola principal: cola de tickets, filtros SLA, usuarios, bóveda BYOK, memoria y toggles RBAC.", "/api/desks/{slug}/*, /api/ai/vault/*", "RF-07..10, 14, 16..22 | CU-03, 07, 10..12, 14, 16 | HU-CF-014..016, 021..024, 038, 039, 041..044"],
                ["TicketCreateModal.tsx", "Radicación sin prioridad manual por solicitante y botón opcional de refinamiento IA.", "POST /tickets, POST /ai/refine-ticket", "RF-11, 20 | CU-04 | HU-CF-005, 032, 045"],
                ["TicketViewModal.tsx", "Inspección íntegra sin truncamiento, hilo público y triaje rápido staff.", "GET /tickets/{code}, PATCH /priority", "RF-12, 13, 15 | CU-05, 16 | HU-CF-006, 009, 045"],
                ["TicketAttendModal.tsx", "Atención formal staff: asignación, respuesta/nota interna, Copiloto y cierre con aprendizaje.", "PATCH /assign, POST /comments, PATCH /status, /copilot/*", "RF-13..15, 20 | CU-06, 09 | HU-CF-012, 017..020, 033, 034, 036, 040, 045"],
                ["RetrospectiveIngestionModal.tsx", "Ingesta retrospectiva de tickets históricos y directrices para sintetizar Help Desk Context.", "POST /api/desks/{slug}/context/ingest", "RF-19 | CU-08 | HU-CF-039"],
            ],
            col_widths=[102, 144, 114, 136], font_size=7.9
        ),
        h1("6. Recorrido de Experiencia de Usuario (User Journey)"),
        para("Para evaluar la fluidez ergonómica del diseño basado en componentes desde la perspectiva de los actores reales, la Figura 2 representa el recorrido completo de experiencia de usuario a través de las cuatro etapas principales de interacción."),
        *f2_ops,
        h1("7. Evidencias Visuales Reales del Prototipo en Ejecución (Servidor VPS)"),
        para("En cumplimiento estricto del requisito de evidencias visuales del prototipo bajo componentes, las Figuras 3 y 4 muestran capturas reales en alta resolución obtenidas directamente de la aplicación web CaseFlow AI ejecutándose en contenedores Docker sobre el servidor VPS (http://127.0.0.1:5173)."),
        para("La Figura 3 evidencia la conmutación en tiempo real entre los tres modos visuales (Modo Claro #FFFFFF, Modo Oscuro Neutro #121214 y Modo AMOLED #000000) junto con el Dashboard Central 'Mis Mesas de Ayuda' y su gráfica de flujo semanal de incidencias."),
        *f3_ops,
        para("La Figura 4 muestra la operación interna del sistema multi-tenant: el conmutador de espacios asignados, la cola operativa de tickets con clasificación de prioridad y estado de IA verídico ('Asistencia IA Activa'), el modal de atención formal (TicketAttendModal) con desenfoque de pantalla completa y barra de Copiloto, y la Bóveda Criptográfica BYOK aislada por mesa de ayuda."),
        *f4_ops,
        h1("8. Sistema de Diseño Visual (Software Craft Trimodal) y Verificación de Build"),
        bullet("Dos Tipografías Exclusivas", "Google Sans para toda la lectura, tablas y formularios; Alex Brush exclusivamente para acentos editoriales cursivos ('gestión inteligente', 'equipos exigentes'). Se prohíbe el uso de fuentes monoespaciadas (font-mono) en la interfaz.", first=True),
        bullet("Paleta Duo-Tone Estricta", "Acento primario Salmón/Fucsia (#E11D48 en modo claro, #F43F5E en modos oscuros); alto contraste estructural Negro carbón (#09090B) en modo claro y Blanco puro (#FFFFFF) en modos oscuros; superficies neutras sin tinte azulado."),
        bullet("Geometría, Ergonomía y Movimiento", "Botones en forma de píldora (rounded-full) con micro-animaciones (hover:scale-105), bordes hairline de 1 px, alineación de íconos .craft-input-with-icon y modales con AnimatePresence + desenfoque de pantalla completa (fixed inset-0 z-[100] backdrop-blur-md).", last=True),
        table_caption(3, "Verificación empírica de compilación de producción Frontend SPA en servidor VPS."),
        table(
            ["Métrica de Compilación", "Resultado Verificado en VPS (Node.js v20.20.2)", "Estado"],
            [
                ["Errores TypeScript (tsc 5.6.3)", "0 errores y 0 advertencias críticas", "Aprobado"],
                ["Tiempo de empaquetado (vite build 5.4.21)", "2.24 segundos", "Aprobado"],
                ["dist/index.html", "1.04 kB", "Verificado"],
                ["dist/assets/index-*.css", "36.44 kB (6.81 kB gzip)", "Verificado"],
                ["dist/assets/index-*.js", "423.31 kB (115.59 kB gzip)", "Verificado"],
            ],
            col_widths=[180, 220, 96], font_size=8.8, status_col=2
        ),
    ]
    figures = [
        {"anchor": a1, "png": DIAG_PNG / "DIAG_02_01_componentes_spa.png", "mmd": DIAG_SRC / "DIAG_02_01_componentes_spa.mmd", "title": "Arquitectura de Componentes SPA React"},
        {"anchor": a2, "png": DIAG_PNG / "DIAG_02_02_journey_soporte.png", "mmd": DIAG_SRC / "DIAG_02_02_journey_soporte.mmd", "title": "User Journey de Soporte CaseFlow AI"},
        {"anchor": a3, "png": DIAG_PNG / "UI_02_03_evidencia_trimodal_dashboard.png", "title": "Evidencia Visual Trimodal y Dashboard CaseFlow AI"},
        {"anchor": a4, "png": DIAG_PNG / "UI_02_04_evidencia_workspace_modales.png", "title": "Evidencia Visual Workspace, TicketAttendModal y Bóveda BYOK"},
    ]
    pdf_p = PDF_OUT / "02_Prototipo_Bajo_Componentes.pdf"
    publish_doc(doc_id, spec, body, figures, pdf_p)
    shutil.copyfile(pdf_p, PDF_19_DIR / "02_Prototipo_Bajo_Componentes.pdf")


def build_doc_07():
    doc_id = "1L8-X9yc0GNYX-8mFOK0r9cWNXB2doDqDoZ2oQUt-Sxg"
    spec = {
        "code": "CF-DOC-07",
        "title": "Diagrama de Clases UML — CaseFlow AI",
        "category": "Diseño Orientado a Objetos y Modelo de Dominio",
        "version": "4.0",
        "date": "21 de noviembre de 2026",
        "status": "Aprobado — Auditoría Integral de Rúbricas (Misión 3)",
        "extra_meta": [
            ["Anexo Editable", "07_Diagrama_Clases_CaseFlow_AI_Estructurado.drawio (Anexos_Diagramas_Editables)"],
            ["Correos e Identificación Equipo", "Danna Nerieth Palencia (danna@usco.edu.co) · Jairo Molano Salgado (Cód. 20222208068 | u20222208068@usco.edu.co)"],
        ],
        "version_history": [
            ["1.0", "22/10/2026", "Danna Palencia & Jairo Molano", "Modelo conceptual inicial en draw.io correspondiente al prototipo en memoria.", "Superada"],
            ["2.0", "21/11/2026", "Danna Palencia & Jairo Molano", "Sincronización 100% con 11 entidades SQLAlchemy (models.py) y 2 servicios.", "Base Verificada"],
            ["3.0", "21/11/2026", "Danna Palencia & Jairo Molano", "Estandarización Misión 2: 3 diagramas UML renderizados (panorámico + 2 subdominios).", "Verificada"],
            ["4.0", "21/11/2026", "Danna Palencia & Jairo Molano", "Auditoría Misión 3: catálogo exhaustivo de clases, atributos, métodos, relaciones, multiplicidades, 7 modelos en PROVIDER_MODELS y 34 clases DTO Pydantic v2.", "Vigente"],
        ],
    }
    a1, f1_ops = figure_placeholder(1, "Diagrama de Clases UML panorámico de CaseFlow AI — 11 entidades ORM y 2 servicios de dominio con multiplicidades.", "Fuente: backend/app/models.py y services/")
    a2, f2_ops = figure_placeholder(2, "Subdominio de Identidad, Multi-Tenancy, Invitaciones y Catálogos SLA (atributos y tipos exactos).", "Fuente: backend/app/models.py")
    a3, f3_ops = figure_placeholder(3, "Subdominio de Tickets, Comentarios, Bóveda BYOK, Gobernanza IA y Capa de Servicios.", "Fuente: backend/app/models.py y services/")

    body = [
        h1("1. Introducción y Objetivo"),
        para("Este documento formaliza el modelo estático orientado a objetos (Diagrama de Clases UML) de CaseFlow AI, verificado directamente contra el código fuente en backend/app/models.py, backend/app/schemas.py, backend/app/services/crypto_service.py y backend/app/services/ai_service.py. Documenta las once (11) clases de entidad persistente de SQLAlchemy ORM, las dos (2) clases/módulos de servicio de negocio y las treinta y cuatro (34) clases de transferencia de datos (DTOs) en Pydantic v2, incluyendo sus atributos, métodos, relaciones y multiplicidades exactas."),
        h1("2. Arquitectura Estática de Clases (Descomposición Modular)"),
        h2("2.1. Vista Panorámica del Modelo de Dominio y Servicios"),
        para("La Figura 1 ilustra la topología completa de composición (*--), asociación (-->) y dependencia (..>) entre el núcleo de identidad (User), el contenedor multi-tenant (HelpDesk), la operación de casos (Ticket) y los servicios criptográficos y de conectividad IA."),
        *f1_ops,
        h2("2.2. Subdominio de Identidad, Multi-Tenancy y Catálogos"),
        para("La Figura 2 detalla los atributos, restricciones de clave primaria/única/foránea y tipos exactos de las seis entidades que gobiernan la autenticación, pertenencia por rol, invitaciones con tope de uso/caducidad y matrices SLA."),
        *f2_ops,
        h2("2.3. Subdominio de Tickets, Bóveda BYOK, Gobernanza IA y Servicios"),
        para("La Figura 3 presenta las cinco entidades operativas de tickets e inteligencia artificial junto con las firmas de métodos de CryptoService (cifrado simétrico Fernet) y AIService (catálogo PROVIDER_MODELS de 7 modelos en 3 proveedores y validación HTTPS saliente)."),
        *f3_ops,
        h1("3. Especificación Detallada de Clases, Atributos, Métodos y Multiplicidades"),
        para("La Tabla 1 especifica de forma individual cada una de las 13 clases principales de dominio y servicio, detallando sus atributos, métodos/operaciones de negocio y relaciones UML con sus multiplicidades verificadas en código."),
        table_caption(1, "Especificación detallada de clases de entidad ORM y servicios de negocio en backend/app/."),
        table(
            ["Clase (Archivo)", "Atributos Principales (Tipo)", "Métodos / Operaciones Asociadas", "Relaciones UML y Multiplicidades"],
            [
                ["User (models.py L8)", "+id: int (PK), +email: str (UK), +full_name: str, +hashed_password: str, +created_at: datetime", "+register(), +login(), +get_me(), +verify_password(), +get_password_hash()", "1 User *-- 0..* HelpDeskMember; 1 User *-- 0..* UserAICredential; 1 User --> 0..* HelpDesk (owner)"],
                ["HelpDesk (models.py L40)", "+id: int (PK), +name: str, +slug: str (UK), +description: str?, +owner_id: int (FK), +is_ai_enabled: bool, +created_at: datetime", "+create_help_desk_wizard(), +list_my_help_desks(), +get_help_desk(), +toggle_ai(), +check_desk_ai_active()", "1 HelpDesk *-- 1..* HelpDeskMember; 1 HelpDesk *-- 0..* Category; 1 HelpDesk *-- 0..* Priority; 1 HelpDesk *-- 0..1 HelpDeskContext; 1 HelpDesk *-- 0..5 AIFeatureToggle; 1 HelpDesk *-- 0..* Ticket; 1 HelpDesk *-- 0..* HelpDeskInvitation; 1 HelpDesk *-- 0..* UserAICredential"],
                ["HelpDeskMember (models.py L62)", "+id: int (PK), +help_desk_id: int (FK), +user_id: int (FK), +role: str ('admin'|'agent'|'requester'), +is_active: bool, +created_at: datetime", "+list_help_desk_members(), +update_help_desk_member(), +remove_help_desk_member(), +get_membership()", "N:M asociativa entre User (1) y HelpDesk (1) con cascade delete-orphan"],
                ["HelpDeskInvitation (models.py L76)", "+id: int (PK), +help_desk_id: int (FK), +code: str (UK), +role: str, +label: str?, +created_by_id: int (FK), +is_active: bool, +max_uses: int?, +uses_count: int, +expires_at: datetime?", "+create_invitation(), +list_invitations(), +toggle_invitation(), +delete_invitation(), +preview_invitation(), +join_help_desk()", "0..* HelpDeskInvitation --* 1 HelpDesk; 0..* HelpDeskInvitation --> 1 User (created_by)"],
                ["UserAICredential (models.py L22)", "+id: int (PK), +user_id: int (FK), +help_desk_id: int? (FK), +provider: str, +encrypted_api_key: str, +model_name: str, +latency_ms: float?, +is_active: bool, +updated_at: datetime", "+get_vault_status(), +test_connection_only(), +connect_ai_key(), +disconnect_ai()", "0..* UserAICredential --* 1 User; 0..* UserAICredential --* 0..1 HelpDesk (aislamiento por mesa)"],
                ["Category (models.py L95)", "+id: int (PK), +help_desk_id: int (FK), +name: str, +description: str?, +color: str, +icon: str", "+ inicialización atómica en create_help_desk_wizard() (DEFAULT_CATEGORIES)", "0..* Category --* 1 HelpDesk; 0..1 Category <-- 0..* Ticket"],
                ["Priority (models.py L109)", "+id: int (PK), +help_desk_id: int (FK), +name: str, +level: int (1..4), +color: str, +sla_response_hours: int, +sla_resolution_hours: int", "+ inicialización atómica en create_help_desk_wizard() (DEFAULT_PRIORITIES) y cálculo sla_due_at", "0..* Priority --* 1 HelpDesk; 0..1 Priority <-- 0..* Ticket"],
                ["HelpDeskContext (models.py L124)", "+id: int (PK), +help_desk_id: int (FK, UK), +content: str (Markdown), +version: int, +updated_at: datetime", "+get_desk_context(), +update_desk_context(), +retrospective_ingestion()", "Relación estricta 1:1 (unique=True) con HelpDesk"],
                ["AIFeatureToggle (models.py L136)", "+id: int (PK), +help_desk_id: int (FK), +feature_name: str, +role_requester: bool, +role_agent: bool, +role_admin: bool, +is_enabled: bool", "+ensure_feature_toggles(), +check_feature_permission(), +get_desk_ai_toggles(), +update_desk_ai_toggles()", "0..5 AIFeatureToggle --* 1 HelpDesk (5 funciones IA gobernadas por rol)"],
                ["Ticket (models.py L150)", "+id: int (PK), +help_desk_id: int (FK), +requester_id: int (FK), +assignee_id: int? (FK), +category_id: int? (FK), +priority_id: int? (FK), +ticket_code: str (UK), +title: str, +description: str, +status: str, +created_at: datetime, +resolved_at: datetime?", "+create_ticket(), +list_tickets(), +get_ticket_detail(), +update_ticket_priority(), +update_ticket_status(), +assign_ticket(), +map_ticket_response()", "0..* Ticket --* 1 HelpDesk; 1 Ticket *-- 0..* TicketComment; 0..* Ticket --> 1 User (requester); 0..* Ticket --> 0..1 User (assignee)"],
                ["TicketComment (models.py L172)", "+id: int (PK), +ticket_id: int (FK), +user_id: int (FK), +message: str, +is_internal: bool, +created_at: datetime", "+add_ticket_comment() y registro automático en triaje/asignación/cierre", "0..* TicketComment --* 1 Ticket; 0..* TicketComment --> 1 User"],
                ["CryptoService (crypto_service.py)", "-ENCRYPTION_KEY: str (derivada con SHA-256 a 32 bytes URL-safe base64)", "-_get_fernet(): Fernet, +encrypt_key(plain_key: str): str, +decrypt_key(encrypted_key: str): str", "Utilizado por ai_vault.py para cifrar UserAICredential.encrypted_api_key"],
                ["AIService (ai_service.py)", "+PROVIDER_MODELS: Dict[str, List[ModelOption]] (7 modelos en 3 proveedores: gemini, openai, claude)", "+test_ai_connection(provider, api_key, selected_model): Tuple[bool, float, str, List[ModelOption]]", "Utilizado por ai_vault.py para validar conectividad HTTPS y medir latency_ms"],
            ],
            col_widths=[94, 134, 134, 134], font_size=7.6
        ),
        h1("4. Capa de Contratos DTO Orientados a Objetos (Pydantic v2 — backend/app/schemas.py)"),
        para("Además de las 11 clases de entidad ORM y los 2 servicios, el diseño orientado a objetos separa estrictamente las entidades de base de datos de los objetos de transferencia de datos (DTOs) mediante 34 clases Pydantic v2 agrupadas por subdominio en backend/app/schemas.py (259 sentencias con 100% de cobertura en Pytest):"),
        bullet("DTOs de Autenticación (5 clases)", "UserCreate, UserLogin, UserResponse, Token y TokenPayload.", first=True),
        bullet("DTOs de Bóveda BYOK (4 clases)", "AIConnectRequest (con validación regex ^(gemini|openai|claude)$), ModelOption, AIStatusResponse y AITestResponse."),
        bullet("DTOs de Mesas y Catálogos (7 clases)", "CategoryBase, CategoryCreate, CategoryResponse, PriorityBase (level 1..4), PriorityCreate, PriorityResponse, HelpDeskCreateWizard, HelpDeskResponse y HelpDeskListItem."),
        bullet("DTOs de Tickets y Comentarios (7 clases)", "TicketCreate, TicketPriorityUpdate, TicketStatusUpdate (regex de 5 estados), TicketCommentCreate, TicketCommentResponse, TicketResponse, TicketDetailResponse y TicketAssignRequest."),
        bullet("DTOs de Contexto IA, Gobernanza y Copiloto (11 clases)", "HelpDeskContextResponse, HelpDeskContextUpdate, RetrospectiveIngestRequest/Response, AIRefineTicketRequest/Response, AIFeatureToggleItem/Update/UpdateRequest, CopilotSuggestionResponse, CopilotDiagnosisResponse y CopilotSummaryResponse."),
        bullet("DTOs de Miembros e Invitaciones Multi-Rol (6 clases)", "HelpDeskMemberResponse, HelpDeskMemberUpdate, InvitationCreate, InvitationResponse, InvitationPreviewResponse y JoinDeskRequest/Response.", last=True),
    ]
    figures = [
        {"anchor": a1, "png": DIAG_PNG / "DIAG_07_01_clases_panoramico.png", "mmd": DIAG_SRC / "DIAG_07_01_clases_panoramico.mmd", "title": "Diagrama de Clases UML Panorámico"},
        {"anchor": a2, "png": DIAG_PNG / "DIAG_07_02_clases_nucleo_identidad.png", "mmd": DIAG_SRC / "DIAG_07_02_clases_nucleo_identidad.mmd", "title": "Diagrama de Clases Subdominio Identidad y Mesas"},
        {"anchor": a3, "png": DIAG_PNG / "DIAG_07_03_clases_tickets_ia.png", "mmd": DIAG_SRC / "DIAG_07_03_clases_tickets_ia.mmd", "title": "Diagrama de Clases Subdominio Tickets e IA"},
    ]
    pdf_p = PDF_OUT / "07_Diagrama_de_Clases.pdf"
    publish_doc(doc_id, spec, body, figures, pdf_p)
    shutil.copyfile(pdf_p, PDF_19_DIR / "07_Diagrama_de_Clases.pdf")


def build_doc_09():
    doc_id = "1Adv30Q_y-flWddrrvaJ_dlmUvzbui4UgFN4ZO5WQp08"
    spec = {
        "code": "CF-DOC-09",
        "title": "Modelo Relacional y Diccionario de Datos — CaseFlow AI",
        "category": "Diseño de Base de Datos, Atributos y Constraints Relacionales",
        "version": "4.0",
        "date": "21 de noviembre de 2026",
        "status": "Aprobado — Auditoría Integral de Rúbricas (Misión 3)",
        "extra_meta": [
            ["Anexo Editable", "09_Modelo_Relacional_CaseFlow_AI_Bien_Estructurado.drawio (Anexos_Diagramas_Editables)"],
            ["Correos e Identificación Equipo", "Danna Nerieth Palencia (danna@usco.edu.co) · Jairo Molano Salgado (Cód. 20222208068 | u20222208068@usco.edu.co)"],
        ],
        "version_history": [
            ["1.0", "22/10/2026", "Danna Palencia & Jairo Molano", "Esquema relacional conceptual inicial del prototipo.", "Superada"],
            ["2.0", "21/11/2026", "Danna Palencia & Jairo Molano", "Sincronización 100% con las 11 tablas SQLAlchemy ORM en backend/app/models.py.", "Base Verificada"],
            ["3.0", "21/11/2026", "Danna Palencia & Jairo Molano", "Estandarización Misión 2: 3 diagramas ER renderizados (panorámico + 2 subesquemas detallados).", "Verificada"],
            ["4.0", "21/11/2026", "Danna Palencia & Jairo Molano", "Auditoría Misión 3: diccionario de datos columna por columna de las 11 tablas y matriz exhaustiva de constraints relacionales y de dominio (Ítem 9 de Rúbrica).", "Vigente"],
        ],
    }
    a1, f1_ops = figure_placeholder(1, "Diagrama Entidad-Relación (ER) panorámico de las 11 tablas relacionales con cardinalidades y reglas de integridad.", "Fuente: backend/app/models.py")
    a2, f2_ops = figure_placeholder(2, "Subesquema ER detallado — Identidad, Mesas Multi-Tenant, Membresías, Invitaciones y Catálogos SLA.", "Fuente: backend/app/models.py")
    a3, f3_ops = figure_placeholder(3, "Subesquema ER detallado — Tickets, Comentarios, Bóveda BYOK, Memoria Contextual y Toggles de IA.", "Fuente: backend/app/models.py")

    body = [
        h1("1. Introducción y Motor de Persistencia"),
        para("Este documento especifica el Modelo Entidad-Relación (ER), el Diccionario de Datos columna por columna y el catálogo completo de restricciones (constraints) de la base de datos relacional de CaseFlow AI, implementada sobre SQLAlchemy 2.0 ORM (backend/app/models.py y database.py). En el entorno operativo actual (contenedores Docker Compose y servidor VPS Linux) la persistencia utiliza SQLite 3 en modo WAL (volumen Docker /app/data/caseflow.db), conservando compatibilidad directa con PostgreSQL mediante la variable de entorno DATABASE_URL."),
        h1("2. Modelo Entidad-Relación (Notación Pata de Gallo)"),
        h2("2.1. Vista Panorámica del Esquema Relacional"),
        para("La Figura 1 muestra todas las relaciones referenciales, cardinalidades exactas y políticas ON DELETE CASCADE / UNIQUE definidas en el esquema de persistencia."),
        *f1_ops,
        h2("2.2. Subesquema de Identidad, Mesas, Invitaciones y Catálogos"),
        para("La Figura 2 detalla las columnas, tipos de datos e índices únicos de las seis tablas responsables de la autenticación, membresía RBAC, enlaces de invitación y parametrización de categorías y SLAs."),
        *f2_ops,
        h2("2.3. Subesquema de Tickets, Bóveda BYOK y Gobernanza de IA"),
        para("La Figura 3 expone en detalle las columnas de las tablas de operación de incidencias (tickets y ticket_comments) junto con la capa de IA aislada por mesa (user_ai_credentials, help_desk_contexts y ai_feature_toggles)."),
        *f3_ops,
        h1("3. Resumen de Tablas, Cardinalidades e Integridad Referencial"),
        table_caption(1, "Resumen estructural de las 11 tablas relacionales y sus relaciones de integridad."),
        table(
            ["#", "Tabla SQL", "PK / Índices Únicos (UK)", "Claves Foráneas (FK) y Cardinalidad", "Regla ON DELETE / Constraint"],
            [
                ["1", "users", "id (PK, INDEX), email (UK, INDEX)", "Raíz de identidad (1:N hacia membresías, credenciales, mesas, tickets)", "NOT NULL en email, full_name, hashed_password"],
                ["2", "help_desks", "id (PK, INDEX), slug (UK, INDEX)", "owner_id -> users.id (N:1)", "NOT NULL en name, slug, owner_id; default is_ai_enabled=False"],
                ["3", "help_desk_members", "id (PK, INDEX)", "help_desk_id -> help_desks.id (N:1), user_id -> users.id (N:1)", "ON DELETE CASCADE en ambas FK; default role='requester', is_active=True"],
                ["4", "help_desk_invitations", "id (PK, INDEX), code (UK, INDEX)", "help_desk_id -> help_desks.id (N:1), created_by_id -> users.id (N:1)", "ON DELETE CASCADE en ambas FK; default uses_count=0, is_active=True"],
                ["5", "user_ai_credentials", "id (PK, INDEX)", "user_id -> users.id (N:1), help_desk_id -> help_desks.id (N:1, nullable)", "ON DELETE CASCADE en ambas FK; encrypted_api_key NOT NULL"],
                ["6", "categories", "id (PK, INDEX)", "help_desk_id -> help_desks.id (N:1)", "ON DELETE CASCADE; default color='#f43f5e', icon='Folder'"],
                ["7", "priorities", "id (PK, INDEX)", "help_desk_id -> help_desks.id (N:1)", "ON DELETE CASCADE; default level=1, sla_response=24, sla_resolution=72"],
                ["8", "help_desk_contexts", "id (PK, INDEX), help_desk_id (UK)", "help_desk_id -> help_desks.id (1:1 estricto)", "ON DELETE CASCADE + UNIQUE(help_desk_id); default version=1"],
                ["9", "ai_feature_toggles", "id (PK, INDEX)", "help_desk_id -> help_desks.id (N:1)", "ON DELETE CASCADE; default booleans True en roles e is_enabled"],
                ["10", "tickets", "id (PK, INDEX), ticket_code (UK, INDEX)", "help_desk_id (CASCADE), requester_id, assignee_id?, category_id?, priority_id?", "ON DELETE CASCADE en help_desk_id; priority_id NULLABLE para mesas manuales"],
                ["11", "ticket_comments", "id (PK, INDEX)", "ticket_id -> tickets.id (N:1), user_id -> users.id (N:1)", "ON DELETE CASCADE en ticket_id; default is_internal=False"],
            ],
            col_widths=[20, 88, 96, 146, 146], font_size=7.9
        ),
        h1("4. Diccionario de Datos Exhaustivo Columna por Columna y Constraints (Ítem 9 de Rúbrica)"),
        para("En cumplimiento estricto de la exigencia de documentar todos los atributos, tipos de datos, restricciones de nulabilidad, valores por defecto y constraints relacionales y de dominio, la Tabla 2 presenta el diccionario columna por columna de las 11 tablas verificadas en backend/app/models.py."),
        table_caption(2, "Diccionario de datos columna por columna y constraints de las 11 tablas de CaseFlow AI."),
        table(
            ["Tabla", "Columna / Atributo", "Tipo SQL / ORM", "Constraints (PK / FK / UK / Null / Default)", "Regla de Dominio y Validación"],
            [
                ["users", "id / email / full_name / hashed_password / created_at", "INTEGER / VARCHAR(255)x3 / DATETIME", "id PK INDEX; email UNIQUE INDEX NOT NULL; full_name NOT NULL; hashed_password NOT NULL; created_at DEFAULT utcnow", "Email validado con EmailStr; password min_length=6 hasheado con Bcrypt (60 chars)."],
                ["user_ai_credentials", "id / user_id / help_desk_id / provider / encrypted_api_key / model_name / latency_ms / is_active / created_at / updated_at", "INTx3 / VARCHAR(50) / TEXT / VARCHAR(100) / FLOAT / BOOL / DATETIMEx2", "id PK; user_id FK(users.id) CASCADE NOT NULL INDEX; help_desk_id FK(help_desks.id) CASCADE NULLABLE INDEX; encrypted_api_key NOT NULL; is_active DEFAULT True", "provider restringido a ^(gemini|openai|claude)$; encrypted_api_key cifrado con Fernet."],
                ["help_desks", "id / name / slug / description / owner_id / is_ai_enabled / created_at", "INT / VARCHAR(150) / VARCHAR(100) / TEXT / INT / BOOL / DATETIME", "id PK; name NOT NULL; slug UNIQUE INDEX NOT NULL; owner_id FK(users.id) NOT NULL; is_ai_enabled DEFAULT False", "slug validado con regex ^[a-z0-9-]+$ (3..50 chars); owner_id protegido contra baja."],
                ["help_desk_members", "id / help_desk_id / user_id / role / is_active / created_at", "INTx3 / VARCHAR(50) / BOOL / DATETIME", "id PK; help_desk_id FK(help_desks.id) CASCADE NOT NULL INDEX; user_id FK(users.id) CASCADE NOT NULL INDEX; role DEFAULT 'requester'; is_active DEFAULT True", "role restringido a ^(admin|agent|requester)$; is_active=False bloquea acceso con HTTP 403."],
                ["help_desk_invitations", "id / help_desk_id / code / role / label / created_by_id / is_active / max_uses / uses_count / expires_at / created_at", "INTx2 / VARCHAR(64) / VARCHAR(50) / VARCHAR(150) / INT / BOOL / INTx2 / DATETIMEx2", "id PK; help_desk_id FK CASCADE NOT NULL; code UNIQUE INDEX NOT NULL; created_by_id FK(users.id) CASCADE NOT NULL; uses_count DEFAULT 0; is_active DEFAULT True", "code generado con secrets.token_hex(6) ('inv_*'); max_uses >= 1; control de caducidad expires_at."],
                ["categories", "id / help_desk_id / name / description / color / icon", "INTx2 / VARCHAR(100) / VARCHAR(255) / VARCHAR(50)x2", "id PK; help_desk_id FK(help_desks.id) CASCADE NOT NULL; name NOT NULL; color DEFAULT '#f43f5e'; icon DEFAULT 'Folder'", "Catálogo aislado por help_desk_id; color alineado a paleta institucional Salmón/Fucsia."],
                ["priorities", "id / help_desk_id / name / level / color / sla_response_hours / sla_resolution_hours", "INTx2 / VARCHAR(100) / INT / VARCHAR(50) / INTx2", "id PK; help_desk_id FK(help_desks.id) CASCADE NOT NULL; name NOT NULL; level DEFAULT 1; sla_response DEFAULT 24; sla_resolution DEFAULT 72", "Constraint de dominio Pydantic: level ge=1, le=4 (Baja..Crítica); horas SLA ge=1."],
                ["help_desk_contexts", "id / help_desk_id / content / version / updated_at", "INTx2 / TEXT / INT / DATETIME", "id PK; help_desk_id FK(help_desks.id) CASCADE UNIQUE NOT NULL; content NOT NULL; version DEFAULT 1; updated_at ONUPDATE utcnow", "Constraint UNIQUE en help_desk_id garantiza relación 1:1; version incrementa (+1) en cada edición/ingesta."],
                ["ai_feature_toggles", "id / help_desk_id / feature_name / role_requester / role_agent / role_admin / is_enabled", "INTx2 / VARCHAR(100) / BOOLx4", "id PK; help_desk_id FK(help_desks.id) CASCADE NOT NULL; feature_name NOT NULL; booleans DEFAULT True", "5 registros por mesa para las 5 capacidades IA; evaluados por check_feature_permission()."],
                ["tickets", "id / help_desk_id / requester_id / assignee_id / category_id / priority_id / ticket_code / title / description / status / created_at / resolved_at", "INTx6 / VARCHAR(50) / VARCHAR(255) / TEXT / VARCHAR(50) / DATETIMEx2", "id PK; help_desk_id FK CASCADE NOT NULL; requester_id FK(users.id) NOT NULL; assignee/category/priority FK NULLABLE; ticket_code UNIQUE INDEX NOT NULL; status DEFAULT 'open'", "status restringido a ^(open|in_progress|waiting|resolved|closed)$; priority_id NULL en mesas manuales hasta triaje."],
                ["ticket_comments", "id / ticket_id / user_id / message / is_internal / created_at", "INTx3 / TEXT / BOOL / DATETIME", "id PK; ticket_id FK(tickets.id) CASCADE NOT NULL; user_id FK(users.id) NOT NULL; message NOT NULL; is_internal DEFAULT False", "is_internal=True oculta la nota a usuarios con rol requester en GET /tickets/{code}."],
            ],
            col_widths=[74, 118, 86, 114, 104], font_size=7.4
        ),
    ]
    figures = [
        {"anchor": a1, "png": DIAG_PNG / "DIAG_09_01_er_panoramico.png", "mmd": DIAG_SRC / "DIAG_09_01_er_panoramico.mmd", "title": "Modelo Relacional ER Panorámico"},
        {"anchor": a2, "png": DIAG_PNG / "DIAG_09_02_er_identidad_mesas.png", "mmd": DIAG_SRC / "DIAG_09_02_er_identidad_mesas.mmd", "title": "Subesquema ER Identidad y Mesas"},
        {"anchor": a3, "png": DIAG_PNG / "DIAG_09_03_er_tickets_byok.png", "mmd": DIAG_SRC / "DIAG_09_03_er_tickets_byok.mmd", "title": "Subesquema ER Tickets y Bóveda BYOK"},
    ]
    pdf_p = PDF_OUT / "09_Modelo_Relacional.pdf"
    publish_doc(doc_id, spec, body, figures, pdf_p)
    shutil.copyfile(pdf_p, PDF_19_DIR / "09_Modelo_Relacional.pdf")


def build_doc_10():
    doc_id = "110DLIuv3HNBUhNc5n6aSf1Z8iuCU1NDVt4oM_OUMMUw"
    spec = {
        "code": "CF-DOC-10",
        "title": "Diagrama y Arquitectura de Despliegue — CaseFlow AI",
        "category": "Infraestructura, Contenerización, Topología y Nivel de Despliegue",
        "version": "4.0",
        "date": "21 de noviembre de 2026",
        "status": "Aprobado — Auditoría Integral de Rúbricas (Misión 3)",
        "extra_meta": [
            ["Servidor Activo Verificado", "Cloud VPS Linux nihon-server (Ubuntu 24.04.5 LTS x86_64, kernel 7.0.0-1013-oracle, Docker 29.1.3)"],
            ["Correos e Identificación Equipo", "Danna Nerieth Palencia (danna@usco.edu.co) · Jairo Molano Salgado (Cód. 20222208068 | u20222208068@usco.edu.co)"],
        ],
        "version_history": [
            ["1.0", "03/11/2026", "Danna Palencia & Jairo Molano", "Topología inicial contenerizada sobre GitHub Codespaces.", "Superada"],
            ["2.0", "21/11/2026", "Danna Palencia & Jairo Molano", "Actualización a operación verificada en servidor VPS Linux (nihon-server) + Docker Compose.", "Base Verificada"],
            ["3.0", "21/11/2026", "Danna Palencia & Jairo Molano", "Estandarización Misión 2: corrección a 38 rutas HTTP reales, diagrama ELK + vista architecture-beta.", "Verificada"],
            ["4.0", "21/11/2026", "Danna Palencia & Jairo Molano", "Auditoría Misión 3: evaluación transparente del nivel de despliegue según Ítem 7 de la rúbrica (Local vs. Cloud VPS), procedimiento completo, evidencia docker ps y limitaciones.", "Vigente"],
        ],
    }
    a1, f1_ops = figure_placeholder(1, "Diagrama de Despliegue de CaseFlow AI — Nodo Cliente, VPS Linux (nihon-server), contenedores Docker Compose y tráfico saliente BYOK.", "Fuente: docker-compose.yml y frontend/nginx.conf")
    a2, f2_ops = figure_placeholder(2, "Topología de servicios, puertos expuestos y enrutamiento de proxy inverso en caseflow-network.", "Fuente: docker-compose.yml")

    body = [
        h1("1. Introducción y Evaluación del Nivel de Despliegue (Ítem 7 de la Rúbrica)"),
        para("Este documento describe la topología física y lógica de despliegue de CaseFlow AI, evidenciando su arquitectura Cliente-Servidor no monolítica y documentando el estado real de su infraestructura conforme a los niveles definidos en el Ítem 7 de la rúbrica de calificación (Bajo–Medio: Local vs. Alto: Nube)."),
        callout("Evaluación Transparente del Nivel de Despliegue (21/11/2026)", "CaseFlow AI cuenta con despliegue contenerizado activo en un servidor virtual privado en la nube (Cloud VPS Linux IaaS: instancia nihon-server con Ubuntu 24.04.5 LTS x86_64 sobre infraestructura Oracle Cloud, kernel 7.0.0-1013-oracle, IP pública 157.137.208.37), donde los contenedores caseflow-frontend (Nginx 1.31) y caseflow-backend (FastAPI/Uvicorn) operan en estado Up (healthy) escuchando en 0.0.0.0:80, 0.0.0.0:5173 y 0.0.0.0:8000, además de ser 100% reproducible en cualquier máquina local mediante docker compose up -d --build. Con total transparencia técnica, se registra como limitación actual que el despliegue en el VPS opera sobre HTTP directo / reenvío de puertos sin un dominio DNS comercial ni certificado TLS Let's Encrypt dedicado aún."),
        h1("2. Arquitectura de Despliegue por Capas"),
        bullet("Capa Cliente (Navegador Web)", "Ejecuta la SPA compilada en React 18 + TypeScript + Tailwind CSS + Framer Motion con soporte trimodal (Claro, Oscuro Neutro y AMOLED).", first=True),
        bullet("Capa de Presentación y Proxy Inverso (caseflow-frontend — Nginx 1.31 Alpine)", "Contenedor multi-stage (construido con node:20-alpine y servido con nginx:alpine) que expone puertos 5173 y 80 (IPv4 e IPv6 [::]), sirve activos estáticos con compresión Gzip y enruta transparentemente /api/* hacia http://backend:8000/api/ eliminando conflictos de CORS."),
        bullet("Capa de Lógica de Negocio (caseflow-backend — FastAPI + Uvicorn ASGI)", "Contenedor python:3.12-slim expuesto en el puerto 8000 con 38 rutas HTTP operativas (36 endpoints de negocio en 5 routers y 2 sondas), documentación OpenAPI (/api/docs) y sonda de salud integrada (/api/health)."),
        bullet("Capa de Persistencia (caseflow-data)", "Volumen persistente Docker montado en /app/data/caseflow.db (SQLite en modo WAL mediante SQLAlchemy ORM), preparado para conmutar a PostgreSQL ajustando DATABASE_URL."),
        bullet("Capa Externa de Proveedores IA (BYOK — Zero Ingress)", "Comunicación estrictamente saliente vía HTTPS/TLS (puerto 443) hacia Google Gemini API, OpenAI API y Anthropic Claude API usando la clave cifrada de cada mesa de ayuda.", last=True),
        h1("3. Diagrama de Despliegue y Topología de Servicios"),
        para("La Figura 1 detalla la distribución completa de nodos, contenedores, red puente interna, volumen persistente y enlaces salientes TLS hacia los proveedores BYOK verificados en el VPS."),
        *f1_ops,
        para("La Figura 2 sintetiza la topología de servicios e infraestructura mediante un diagrama de arquitectura orientada a servicios."),
        *f2_ops,
        h1("4. Especificación de Puertos, Protocolos y Evidencia Real en VPS"),
        table_caption(1, "Servicios desplegados, puertos, sondas de salud y estado real verificado en el servidor Cloud VPS."),
        table(
            ["Componente / Servicio", "Contenedor / Imagen", "Protocolo", "Mapeo de Puertos", "Endpoint de Verificación", "Estado Real en VPS"],
            [
                ["Frontend SPA + Proxy Inverso", "caseflow-frontend (Nginx 1.31.9)", "HTTP", "0.0.0.0:80->80, 0.0.0.0:5173->5173", "http://127.0.0.1:5173/", "Up (healthy) — HTTP 200"],
                ["Proxy API hacia Backend", "caseflow-frontend -> backend:8000", "HTTP", "5173/80 -> 8000 interno", "http://127.0.0.1:5173/api/health", "Verificado — HTTP 200"],
                ["Backend API REST", "caseflow-backend (python:3.12-slim)", "HTTP", "0.0.0.0:8000->8000", "http://127.0.0.1:8000/api/health", "Up (healthy) — HTTP 200"],
                ["Documentación OpenAPI 3.1", "caseflow-backend (Swagger / ReDoc)", "HTTP", "8000 (/api/docs, /api/redoc)", "http://127.0.0.1:8000/api/docs", "Operativo — HTTP 200"],
                ["Proveedores BYOK Externos", "Saliente (httpx.AsyncClient)", "HTTPS (TLS)", "443 saliente (Zero Ingress)", "/v1beta/models, /v1/models", "Saliente bajo demanda"],
            ],
            col_widths=[104, 104, 46, 84, 96, 62], font_size=8.0, status_col=5
        ),
        para("Evidencia real de contenedores en ejecución verificada mediante docker ps y sondas curl en el servidor VPS nihon-server el 21 de noviembre de 2026:"),
        *code_block([
            "$ docker ps --filter name=caseflow",
            "CONTAINER ID   IMAGE                      STATUS                 PORTS                                                              NAMES",
            "17f863d3d3f2   caseflow-frontend:latest   Up 3 hours (healthy)   0.0.0.0:80->80/tcp, [::]:80->80/tcp, 0.0.0.0:5173->5173/tcp       caseflow-frontend",
            "ca7e46c806f6   caseflow-backend:latest    Up 3 hours (healthy)   0.0.0.0:8000->8000/tcp, [::]:8000->8000/tcp                        caseflow-backend",
            "$ curl -s http://127.0.0.1:5173/api/health",
            '{"status":"ok","timestamp":"2026-11-03T17:05:00Z","service":"CaseFlow REST Engine","version":"1.0.0"}',
        ]),
        h1("5. Procedimiento Paso a Paso de Despliegue y Limitaciones Actuales"),
        bullet("1. Despliegue Contenerizado con Docker Compose (Cloud VPS o Local)", "Clonar el repositorio oficial (git clone https://github.com/jmolanoo/CaseFlow.git), ubicarse en la raíz del proyecto y ejecutar docker compose up -d --build (o ./start.sh). Docker construye ambas imágenes, crea la red caseflow-network y el volumen caseflow-data, e inicia frontend sólo cuando backend reporta service_healthy.", first=True),
        bullet("2. Ejecución Nativa de Desarrollo (Sin Contenedores)", "Ejecutar ./start.sh native para levantar Uvicorn ASGI con backend/venv en el puerto 8000 y Vite Dev Server con frontend/node_modules en el puerto 5173."),
        bullet("3. Limitaciones Identificadas y Endurecimiento Previo a Exposición Pública", "(a) Reemplazar los valores por defecto de SECRET_KEY y ENCRYPTION_KEY en docker-compose.yml por secretos de alta entropía inyectados desde .env; (b) Restringir allow_origins=['*'] en el middleware CORS de backend/app/main.py a los dominios autorizados; (c) Configurar un dominio DNS con terminación TLS/HTTPS (Cloudflare Tunnel o Nginx + Let's Encrypt); y (d) Monitorear el espacio en disco de la partición raíz del VPS (actualmente al 77% con 11 GiB disponibles).", last=True),
    ]
    figures = [
        {"anchor": a1, "png": DIAG_PNG / "DIAG_10_01_despliegue_vps_docker.png", "mmd": DIAG_SRC / "DIAG_10_01_despliegue_vps_docker.mmd", "title": "Diagrama de Despliegue VPS y Docker Compose"},
        {"anchor": a2, "png": DIAG_PNG / "DIAG_10_02_architecture_services.png", "mmd": DIAG_SRC / "DIAG_10_02_architecture_services.mmd", "title": "Topología de Servicios caseflow-network"},
    ]
    pdf_p = PDF_OUT / "10_Diagrama_de_Despliegue.pdf"
    publish_doc(doc_id, spec, body, figures, pdf_p)
    shutil.copyfile(pdf_p, PDF_19_DIR / "10_Diagrama_de_Despliegue.pdf")


if __name__ == "__main__":
    build_doc_02()
    build_doc_07()
    build_doc_09()
    build_doc_10()
    print("UPGRADED LOTE 2A (DOCS 02, 07, 09, 10) FOR MISION 3.")
