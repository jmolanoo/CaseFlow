#!/usr/bin/env python3
"""
Lote 2B — Publicación estandarizada en Google Docs de los documentos de QA, IA e Informe Técnico:
- Doc 14: Informe de Errores e Incidencias - CaseFlow AI
- Doc 15: Pruebas de Unidad - CaseFlow AI
- Doc 16: Informe de Cobertura de Pruebas - CaseFlow AI
- Doc 18: Integración de Inteligencia Artificial - CaseFlow AI
- Doc 19: Informe Técnico - CaseFlow AI
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gdocs_master_builder import (
    publish_doc, h1, h2, h3, para, callout, bullet, code_block, table, table_caption, figure_placeholder
)

DIAG_PNG = Path("/home/molano/CaseFlow/04_MISION2_ESTANDARIZACION/03_DIAGRAMAS_MERMAID/rendered")
DIAG_SRC = Path("/home/molano/CaseFlow/04_MISION2_ESTANDARIZACION/03_DIAGRAMAS_MERMAID/sources")
PDF_OUT = Path("/home/molano/CaseFlow/04_MISION2_ESTANDARIZACION/04_DOCS_INTERVENIDOS/LOTE_2_GDOCS_PDF")


def build_doc_14():
    doc_id = "1j1bsc6F_h3s3Mmjy5q_5brJO9aMcliOiKAZCRckjxFM"
    spec = {
        "code": "CF-DOC-14",
        "title": "Informe de Errores e Incidencias — CaseFlow AI",
        "category": "Aseguramiento de Calidad y Gestión de Defectos",
        "version": "3.0",
        "date": "21 de noviembre de 2026",
        "extra_meta": [["Trazabilidad 1:1", "Documento 17 — 17 - Reporte de Errores SW.xlsx (DEF-01 a DEF-20)"]],
        "version_history": [
            ["1.0", "03/11/2026", "Danna Palencia & Jairo Molano", "Registro inicial de incidencias Sprints 1–3.", "Superada"],
            ["2.0", "21/11/2026", "Danna Palencia & Jairo Molano", "Consolidación trazable de 20 incidencias (DEF-01 a DEF-20) con evidencia Git/Pytest.", "Base Verificada"],
            ["3.0", "21/11/2026", "Danna Palencia & Jairo Molano", "Estandarización Misión 2: portada unificada, máquina de estados del ciclo de defectos y gráfica real por severidad.", "Vigente"],
        ],
    }
    a1, f1_ops = figure_placeholder(1, "Máquina de estados del ciclo de vida formal de incidencias y control de regresión en CaseFlow AI.", "Elaboración propia")
    a2, f2_ops = figure_placeholder(2, "Distribución cuantitativa de las 20 incidencias documentadas (DEF-01 a DEF-20) por severidad.", "Fuente: Bitácora DEF-01..DEF-20")

    body = [
        h1("1. Introducción y Objetivo"),
        para("El presente informe técnico documenta de manera estructurada, trazable y verificable el ciclo completo de las veinte (20) incidencias, defectos y hallazgos técnicos (DEF-01 a DEF-20) identificados durante el desarrollo de los Sprints 1 a 4, la Auditoría de Seguridad RBAC, la Fase 1 de consolidación UX/triaje y la recuperación del entorno operativo en el servidor VPS."),
        para("Su propósito es permitir a evaluadores, docentes e integrantes del equipo comprender con total transparencia qué ocurrió en cada incidencia, cuál fue su causa raíz, qué solución técnica se aplicó, cuál es la evidencia verificable de cierre y qué hallazgo menor permanece abierto."),
        h1("2. Convención y Ciclo de Vida de Incidencias"),
        para("Para garantizar rigor documental sin declarar falsamente resuelto ningún defecto sin respaldo empírico, toda incidencia transita por cuatro estados formales validados por pruebas de regresión, conforme se representa en la Figura 1."),
        *f1_ops,
        bullet("Identificado", "Problema registrado y reproducido, aún sin intervención sobre código fuente.", first=True),
        bullet("Investigado", "Causa raíz analizada en código/arquitectura y plan de corrección definido."),
        bullet("Corregido", "Cambio aplicado en el repositorio, pendiente de validación de regresión."),
        bullet("Cerrado y Verificado", "Solución respaldada por commit en Git y comprobada mediante Pytest, compilación Frontend, salud Docker o auditoría Quality Gate.", last=True),
        h1("3. Resumen Cuantitativo al Corte (21/11/2026)"),
        para("Al corte del 21 de noviembre de 2026 se contabilizan exactamente 20 incidencias: 19 cerradas y verificadas (95%) y 1 abierta de severidad baja y carácter no bloqueante (DEF-20, 5%). La Tabla 1 y la Figura 2 resumen esta distribución."),
        table(
            ["Clasificación", "Total", "Cerrado y Verificado", "Identificado / Abierto"],
            [
                ["Crítico", "1", "1 (DEF-19)", "0"],
                ["Alto", "8", "8 (DEF-01, DEF-02, DEF-08, DEF-10, DEF-13, DEF-14, DEF-16, DEF-17)", "0"],
                ["Medio", "8", "8 (DEF-03, DEF-04, DEF-06, DEF-09, DEF-11, DEF-12, DEF-15, DEF-18)", "0"],
                ["Bajo / Deuda Técnica", "3", "2 (DEF-05, DEF-07)", "1 (DEF-20 — Parcial / No Bloqueante)"],
                ["TOTAL", "20", "19 (95%)", "1 (5% — No Bloqueante)"],
            ],
            col_widths=[105, 42, 224, 125], font_size=8.8
        ),
        *f2_ops,
        callout("Verificación de Cero Defectos Bloqueantes", "El 100% de las incidencias de severidad Crítica (1) y Alta (8) fueron resueltas y validadas con pruebas de regresión y commits verificables en la rama main."),
        h1("4. Fichas Técnicas Detalladas de Incidencias Críticas, Altas y Abiertas"),
        h2("4.1. DEF-19 — Exposición de Pestañas Administrativas y Notas Internas a Roles No Administrativos"),
        table(
            ["Atributo", "Detalle Técnico Verificado"],
            [
                ["Contexto / Fecha", "Auditoría de Seguridad y Roles Post-Sprint 4 (04/11/2026)."],
                ["Componentes Afectados", "frontend/src/components/WorkspaceView.tsx, backend/app/routers/tickets.py, ai_context.py, ai_vault.py."],
                ["Comportamiento Esperado", "Los roles agent y requester no visualizan ni invocan módulos administrativos; los solicitantes solo ven sus propios tickets y nunca acceden a notas internas (is_internal=True)."],
                ["Comportamiento Observado", "Pestañas de configuración sensible eran accesibles en vistas no administrativas y se requería endurecimiento de filtros y códigos HTTP 403 en servidor."],
                ["Causa Raíz", "Ausencia de renderizado condicional estricto por desk.user_role === 'admin' y validaciones incompletas de rol en endpoints de contexto y tickets."],
                ["Severidad / Prioridad", "Crítico / Crítica (Alto impacto en privacidad y seguridad multi-tenant)."],
                ["Solución Aplicada", "Restricción condicional de pestañas en WorkspaceView.tsx con auto-redirección a 'tickets', refuerzo de guards HTTP 403 en tickets.py, ai_context.py y ai_vault.py, y filtrado estricto de comentarios con is_internal=True."],
                ["Evidencia y Estado", "Commit 62f2ff6 + tests/test_role_permissions.py::test_role_based_permissions_matrix (PASSED) — Cerrado y Verificado."],
            ],
            col_widths=[130, 366], font_size=8.6
        ),
        h2("4.2. DEF-16 — Colisión de Credenciales BYOK Globales entre Distintas Mesas de Ayuda"),
        table(
            ["Atributo", "Detalle Técnico Verificado"],
            [
                ["Contexto / Fecha", "Evolución arquitectónica Sprint 3 -> Sprint 4 (03/11/2026)."],
                ["Componentes Afectados", "backend/app/models.py (UserAICredential), backend/app/routers/ai_vault.py, Dashboard.tsx, WorkspaceView.tsx."],
                ["Comportamiento Esperado", "Cada mesa de ayuda debe operar con su propia clave API y proveedor sin afectar otras mesas del mismo usuario."],
                ["Causa Raíz", "La tabla user_ai_credentials disponía únicamente de llave foránea a user_id sin columna help_desk_id."],
                ["Severidad / Prioridad", "Alto / Alta (Limitación multi-tenant)."],
                ["Solución Aplicada", "Incorporación de help_desk_id a UserAICredential, adaptación de /api/ai/vault/* con parámetro desk_slug y reubicación de la bóveda dentro de cada Workspace."],
                ["Evidencia y Estado", "Commit 4865b43 + tests/test_desk_ai_vault.py::test_desk_isolated_ai_vault (PASSED) — Cerrado y Verificado."],
            ],
            col_widths=[130, 366], font_size=8.6
        ),
        h2("4.3. DEF-01 — Fallo de Healthcheck IPv4/IPv6 en Contenedor Frontend Nginx"),
        table(
            ["Atributo", "Detalle Técnico Verificado"],
            [
                ["Contexto / Fecha", "Contenerización Docker Sprint 1 (03/11/2026)."],
                ["Componentes Afectados", "frontend/nginx.conf, frontend/Dockerfile."],
                ["Causa Raíz", "En Alpine, wget resolvía localhost a IPv6 ::1 mientras Nginx escuchaba solo en IPv4; faltaban listen [::]:80 y listen [::]:5173."],
                ["Severidad / Prioridad", "Alto / Alta (Bloqueo de despliegue Docker)."],
                ["Solución y Evidencia", "Se habilitaron listeners IPv6 y sonda explícita http://127.0.0.1:80/ (commit 5e172a9; contenedor healthy en VPS) — Cerrado y Verificado."],
            ],
            col_widths=[130, 366], font_size=8.6
        ),
        h2("4.4. DEF-20 — Advertencias de Deprecación en Pytest, Timestamp Estático en /api/health y Binarios .pyc"),
        table(
            ["Atributo", "Detalle Técnico Verificado"],
            [
                ["Contexto / Fecha", "Recuperación de entorno VPS y auditoría técnica integral (21/11/2026)."],
                ["Componentes Afectados", "backend/app/config.py, schemas.py, database.py, main.py, routers/*.py e índice Git."],
                ["Comportamiento Observado", "1) 20 archivos .pyc rastreados en Git; 2) 177 warnings de deprecación en Pytest (class Config Pydantic v2, declarative_base(), datetime.utcnow()); 3) GET /api/health retorna timestamp estático '2026-11-03T17:05:00Z'."],
                ["Severidad / Prioridad", "Bajo / Baja (No bloquea operación ni pruebas)."],
                ["Solución Parcial y Estado", "Los 20 archivos .pyc fueron purgados del índice Git en el commit 88ab061. La refactorización de los 177 warnings y del timestamp dinámico permanece planificada para v1.1.0 — Identificado / Abierto (No Bloqueante)."],
            ],
            col_widths=[130, 366], font_size=8.6
        ),
        h1("5. Catálogo Consolidado de Todas las Incidencias (DEF-01 a DEF-20)"),
        para("La Tabla 6 consolida la trazabilidad completa de las 20 incidencias del proyecto, alineada 1:1 con el libro Excel oficial 17 - Reporte de Errores SW.xlsx."),
        table(
            ["ID", "Descripción Resumida", "Módulo", "Severidad", "Estado y Evidencia de Cierre"],
            [
                ["DEF-01", "Fallo de healthcheck IPv4/IPv6 en Nginx", "Docker / Nginx", "Alto", "Cerrado y Verificado (5e172a9, VPS healthy)"],
                ["DEF-02", "node_modules y artefactos rastreados en Git", "Repositorio / Git", "Alto", "Cerrado y Verificado (c0bba12, 550308e)"],
                ["DEF-03", "Falta de reenvío automático de puertos en Codespaces", ".devcontainer", "Medio", "Cerrado y Verificado (2e4237f)"],
                ["DEF-04", "Solapamiento de iconos con placeholders en inputs", "Frontend CSS", "Medio", "Cerrado y Verificado (.craft-input-with-icon)"],
                ["DEF-05", "Fondo azulado disonante en Modo Oscuro estándar", "Frontend Tema", "Bajo", "Cerrado y Verificado (216634e, grises neutros)"],
                ["DEF-06", "Botones secundarios sin regla Duo-Tone", "Frontend UX", "Medio", "Cerrado y Verificado (216634e)"],
                ["DEF-07", "Presencia de fuentes monoespaciadas (font-mono)", "Frontend Tipografía", "Bajo", "Cerrado y Verificado (28f3310, Google Sans + Alex Brush)"],
                ["DEF-08", "Referencias universitarias en interfaz comercial", "Frontend Copy", "Alto", "Cerrado y Verificado (216634e)"],
                ["DEF-09", "Tarjetas planas sin estructura Bento Grid", "Frontend UI", "Medio", "Cerrado y Verificado (216634e)"],
                ["DEF-10", "Recuadros involuntarios en divisores .border-hairline", "Frontend CSS", "Alto", "Cerrado y Verificado (922e9f2)"],
                ["DEF-11", "Tipografía cursiva Caveat informal y pequeña", "Frontend Tipografía", "Medio", "Cerrado y Verificado (922e9f2, Alex Brush)"],
                ["DEF-12", "Palidez excesiva del color primario en Modo Claro", "Frontend Paleta", "Medio", "Cerrado y Verificado (922e9f2, #e11d48/#f43f5e)"],
                ["DEF-13", "Ausencia de matriz de gobernanza de IA RBAC", "Backend / IA", "Alto", "Cerrado y Verificado (c7819c4, test_copilot_and_gov.py)"],
                ["DEF-14", "Desconexión entre diagnóstico de cierre y memoria", "Backend / Tickets", "Alto", "Cerrado y Verificado (c7819c4, aprendizaje dinámico)"],
                ["DEF-15", "Carencia de filtros y alertas de riesgo SLA", "Frontend / Backend", "Medio", "Cerrado y Verificado (c7819c4, sla_status)"],
                ["DEF-16", "Colisión de credenciales BYOK globales entre mesas", "Arquitectura BYOK", "Alto", "Cerrado y Verificado (4865b43, test_desk_ai_vault.py)"],
                ["DEF-17", "Falta de incorporación autónoma por enlaces multi-rol", "Invitaciones", "Alto", "Cerrado y Verificado (4865b43, test_members_and_invitations.py)"],
                ["DEF-18", "Carencia de panel de administración de miembros", "Seguridad Miembros", "Medio", "Cerrado y Verificado (4865b43, guards owner_id)"],
                ["DEF-19", "Exposición de módulos admin y notas internas a no-admin", "Seguridad RBAC", "Crítico", "Cerrado y Verificado (62f2ff6, test_role_permissions.py)"],
                ["DEF-20", "177 warnings de deprecación, /api/health estático y .pyc", "Backend / Git", "Bajo", "Abierto Parcial (.pyc resuelto en 88ab061; resto v1.1.0)"],
            ],
            col_widths=[44, 152, 78, 52, 170], font_size=7.8, status_col=4
        ),
        h1("6. Conclusiones y Acciones Pendientes"),
        bullet("Cero defectos críticos o altos abiertos", "El 100% de las 9 incidencias críticas y altas cuenta con solución verificada mediante commits trazables y pruebas automatizadas.", first=True),
        bullet("Acción programada (v1.1.0)", "Completar la remediación de DEF-20 migrando esquemas a ConfigDict, sqlalchemy.orm.declarative_base(), datetime.now(datetime.UTC) y generando un timestamp UTC dinámico en GET /api/health.", last=True),
    ]
    figures = [
        {"anchor": a1, "png": DIAG_PNG / "DIAG_14_01_ciclo_defectos.png", "mmd": DIAG_SRC / "DIAG_14_01_ciclo_defectos.mmd", "title": "Ciclo de Vida de Incidencias CaseFlow AI"},
        {"anchor": a2, "png": DIAG_PNG / "DIAG_12_01_defectos_severidad_pie.png", "mmd": DIAG_SRC / "DIAG_12_01_defectos_severidad_pie.mmd", "title": "Distribución de Incidencias por Severidad"},
    ]
    publish_doc(doc_id, spec, body, figures, PDF_OUT / "14_Informe_de_Errores.pdf")


def build_doc_15():
    doc_id = "1lWv9KWj8AJm9nwmsZzGdAJR0ePP_UZRwF2UHHUwbjPA"
    spec = {
        "code": "CF-DOC-15",
        "title": "Informe de Pruebas de Unidad e Integración — CaseFlow AI",
        "category": "Aseguramiento de Calidad y Pruebas Automatizadas",
        "version": "3.0",
        "date": "21 de noviembre de 2026",
        "extra_meta": [["Resultado Verificado", "27 / 27 Pruebas Aprobadas (100% éxito, 0 fallidas, 85% cobertura en VPS)"]],
        "version_history": [
            ["1.0", "03/11/2026", "Danna Palencia & Jairo Molano", "Evidencia inicial de Sprint 1 (18 pruebas unitarias).", "Superada"],
            ["2.0", "21/11/2026", "Danna Palencia & Jairo Molano", "Actualización a suite consolidada de 27 pruebas en 10 archivos verificada en VPS.", "Base Verificada"],
            ["3.0", "21/11/2026", "Danna Palencia & Jairo Molano", "Estandarización Misión 2: portada unificada, diagrama de arquitectura Pytest y gráfica de pruebas por suite.", "Vigente"],
        ],
    }
    a1, f1_ops = figure_placeholder(1, "Arquitectura de ejecución determinista de la suite de pruebas Pytest + TestClient ASGI + pytest-cov.", "Fuente: backend/tests/conftest.py")
    a2, f2_ops = figure_placeholder(2, "Distribución de las 27 pruebas automatizadas aprobadas por archivo de prueba en backend/tests/.", "Fuente: ejecución real Pytest 21/11/2026")

    body = [
        h1("1. Introducción"),
        para("Este documento consolida el informe técnico de las Pruebas de Unidad e Integración Automatizadas de CaseFlow AI ejecutadas sobre el núcleo backend FastAPI (backend/tests/). Refleja íntegramente los archivos de prueba vigentes en el repositorio oficial (https://github.com/jmolanoo/CaseFlow) y su re-ejecución real verificada el 21 de noviembre de 2026 en el servidor VPS Linux (nihon-server)."),
        h1("2. Objetivos"),
        bullet("Objetivo General", "Verificar de forma automatizada, reproducible y determinista el comportamiento correcto de cada módulo backend de CaseFlow AI (autenticación, criptografía, bóveda BYOK aislada, mesas multi-tenant, invitaciones, miembros, RBAC, tickets, SLAs, memoria contextual y copiloto).", first=True),
        bullet("Validación de Seguridad Crítica", "Asegurar la integridad de hashing Bcrypt, tokens JWT, cifrado Fernet, aislamiento de claves por mesa y rechazos HTTP 400/401/403."),
        bullet("Transparencia de Alcance", "Diferenciar con rigor las pruebas automatizadas efectivamente ejecutadas en el backend de las suites pendientes de automatización en el frontend.", last=True),
        h1("3. Alcance, Estrategia y Arquitectura de Ejecución"),
        para("La metodología combina Desarrollo Guiado por Pruebas (TDD) con validación de contratos HTTP sobre esquemas Pydantic v2. Se ejecutan tres tipos complementarios de verificación: pruebas unitarias puras (test_crypto_roundtrip), pruebas de integración API + Base de Datos (TestClient ASGI + SQLite aislada gestionada por conftest.py) y pruebas de autorización y seguridad RBAC (test_role_based_permissions_matrix y test_members_and_custom_invitations_flow)."),
        para("La Figura 1 ilustra la arquitectura de aislamiento empleada para ejecutar las 27 pruebas sin contaminar la base de datos operativa ni depender de servicios externos en red."),
        *f1_ops,
        h1("4. Entorno y Herramientas Verificadas"),
        table(
            ["Componente", "Versión / Especificación Verificada"],
            [
                ["Servidor de Ejecución", "VPS nihon-server — Ubuntu 24.04.5 LTS x86_64 (12 vCPU, 15 GiB RAM)"],
                ["Intérprete Python", "Python 3.12.3 (backend/venv/bin/python3)"],
                ["Framework de Pruebas", "pytest 9.2.0, pytest-cov 7.1.0, anyio 4.16.0"],
                ["Cliente HTTP ASGI", "fastapi.testclient.TestClient"],
                ["Aislamiento de Persistencia", "Base SQLite limpia inicializada por backend/tests/conftest.py"],
                ["Comando Exacto Ejecutado", "PYTHONDONTWRITEBYTECODE=1 ./venv/bin/pytest --cov=app --cov-report=term-missing -v"],
            ],
            col_widths=[165, 331], font_size=9.0
        ),
        h1("5. Catálogo de Casos de Prueba Automatizados (27 Pruebas)"),
        para("La Figura 2 muestra la distribución de las 27 funciones de prueba aprobadas entre los diez módulos de prueba de backend/tests/, seguida del detalle individual en la Tabla 2."),
        *f2_ops,
        table(
            ["#", "Archivo (backend/tests/)", "Función de Prueba", "Propósito Técnico Verificado", "Resultado"],
            [
                ["1", "test_ai_context.py", "test_context_and_retrospective_ingest", "Edición de memoria, ingesta retrospectiva (version+1) y refinamiento", "PASSED"],
                ["2", "test_ai_vault.py", "test_get_vault_status_empty", "Estado desconectado por defecto sin credenciales BYOK", "PASSED"],
                ["3", "test_ai_vault.py", "test_ai_test_mock_key", "Validación con clave sintética (test-*) y latencia en ms", "PASSED"],
                ["4", "test_ai_vault.py", "test_connect_ai_key", "Conexión, cifrado Fernet en BD y confirmación activa", "PASSED"],
                ["5", "test_ai_vault.py", "test_disconnect_ai_key", "Desconexión segura y limpieza de credenciales", "PASSED"],
                ["6", "test_auth.py", "test_register_success", "Registro válido (HTTP 201), hash Bcrypt y JWT", "PASSED"],
                ["7", "test_auth.py", "test_register_duplicate_email", "Rechazo de correo duplicado (HTTP 400)", "PASSED"],
                ["8", "test_auth.py", "test_login_success", "Credenciales válidas y emisión de Bearer JWT (HTTP 200)", "PASSED"],
                ["9", "test_auth.py", "test_login_wrong_password", "Rechazo seguro por contraseña inválida (HTTP 401)", "PASSED"],
                ["10", "test_auth.py", "test_get_me_authenticated", "Lectura de perfil autenticado con cabecera Bearer", "PASSED"],
                ["11", "test_auth.py", "test_get_me_unauthorized", "Bloqueo de ruta protegida sin token (HTTP 401)", "PASSED"],
                ["12", "test_copilot_and_gov.py", "test_ai_toggles_and_governance", "Inicialización y persistencia de los 5 toggles IA y RBAC", "PASSED"],
                ["13", "test_copilot_and_gov.py", "test_copilot_endpoints_and_dynamic_learning", "Sugerencia, diagnóstico, resumen y aprendizaje al resolver", "PASSED"],
                ["14", "test_copilot_and_gov.py", "test_ticket_assignment_and_sla_filtering", "Toma de caso (PATCH /assign) y filtros SLA", "PASSED"],
                ["15", "test_crypto_and_health.py", "test_crypto_roundtrip", "Integridad bidireccional encrypt_key/decrypt_key Fernet", "PASSED"],
                ["16", "test_crypto_and_health.py", "test_health_check", "Disponibilidad de sonda /api/health (HTTP 200)", "PASSED"],
                ["17", "test_crypto_and_health.py", "test_root_endpoint", "Metadatos de aplicación y proveedores BYOK en /", "PASSED"],
                ["18", "test_desk_ai_vault.py", "test_desk_isolated_ai_vault", "Aislamiento estricto de claves API BYOK por desk_slug", "PASSED"],
                ["19", "test_help_desks.py", "test_create_help_desk_wizard", "Creación atómica de mesa + categorías + SLAs + contexto", "PASSED"],
                ["20", "test_help_desks.py", "test_create_help_desk_duplicate_slug", "Unicidad del slug de mesa (HTTP 400)", "PASSED"],
                ["21", "test_help_desks.py", "test_list_my_help_desks", "Listado multi-tenant con métricas operativas y rol", "PASSED"],
                ["22", "test_help_desks.py", "test_get_help_desk_by_slug", "Consulta detallada de mesa, categorías y matriz SLA", "PASSED"],
                ["23", "test_help_desks.py", "test_toggle_ai_help_desk", "Alternancia del interruptor maestro de IA por admin", "PASSED"],
                ["24", "test_members_and_invitations.py", "test_members_and_custom_invitations_flow", "Invitaciones multi-rol, preview, /join, roles, 403 y guardia owner", "PASSED"],
                ["25", "test_role_permissions.py", "test_role_based_permissions_matrix", "Matriz completa RBAC y ocultamiento de notas internas", "PASSED"],
                ["26", "test_tickets.py", "test_create_and_list_tickets", "Ciclo completo de tickets, filtros, comentarios y cierre", "PASSED"],
                ["27", "test_tickets.py", "test_update_ticket_priority_and_unassigned_flow", "Radicación sin prioridad, triaje PATCH /priority y 403", "PASSED"],
            ],
            col_widths=[20, 108, 134, 184, 50], font_size=7.6, status_col=4
        ),
        h1("6. Evidencia Real de Ejecución y Hallazgos"),
        para("La ejecución completa verificada en el VPS el 21 de noviembre de 2026 arrojó 27 pruebas aprobadas, 0 fallidas, 0 omitidas y 85% de cobertura (1,345 sentencias totales, 196 no cubiertas) en 8.61–8.73 segundos."),
        *code_block([
            "============================= test session starts ==============================",
            "platform linux -- Python 3.12.3, pytest-9.2.0, pluggy-1.7.0",
            "plugins: anyio-4.16.0, cov-7.1.0  |  collected 27 items",
            "tests/test_ai_context.py ... tests/test_tickets.py  [100% PASSED]",
            "TOTAL: 1345 statements, 196 missed -> 85% coverage",
            "======================= 27 passed, 177 warnings in 8.61s =======================",
        ]),
        callout("Advertencias No Bloqueantes (DEF-20)", "Los 177 warnings corresponden a sintaxis heredada de Pydantic v1 (class Config), sqlalchemy.ext.declarative.declarative_base(), datetime.datetime.utcnow() en Python 3.12 y un aviso de Starlette TestClient. No afectan el comportamiento funcional y están trazados en DEF-20."),
        h1("7. Diferenciación: Pruebas Ejecutadas vs. Pruebas Pendientes"),
        table(
            ["Categoría de Verificación", "Estado Real", "Evidencia / Observación"],
            [
                ["Pruebas unitarias e integración Backend (Pytest)", "Ejecutadas y Aprobadas (27/27)", "Salida verificada en VPS el 21/11/2026 (85% cobertura)."],
                ["Validación estática Frontend (tsc && vite build)", "Ejecutada y Aprobada", "Compilación limpia en 2.24 s con 0 errores TypeScript."],
                ["Pruebas unitarias de componentes React (Vitest/RTL)", "Pendiente / No Implementada", "Sin suite automatizada en frontend/ en v1.0.0."],
                ["Pruebas HTTPX mockeadas para errores externos en ai_service.py", "Pendiente / Planificada", "Cobertura actual de ai_service.py: 25% (llamadas externas)."],
            ],
            col_widths=[180, 128, 188], font_size=8.6, status_col=1
        ),
        h1("8. Conclusiones y Recomendaciones"),
        para("La suite automatizada backend demuestra estabilidad integral tras la migración al VPS y supera los criterios de calidad de la rúbrica (100% de pruebas aprobadas y 85% de cobertura > 80%). Se recomienda como evolución inmediata: (1) añadir mocks AsyncMock/respx para las ramas de red de ai_service.py, (2) incorporar una suite automatizada de componentes frontend con Vitest/Playwright, y (3) resolver los 177 warnings de deprecación registrados en DEF-20."),
    ]
    figures = [
        {"anchor": a1, "png": DIAG_PNG / "DIAG_15_01_arquitectura_pytest.png", "mmd": DIAG_SRC / "DIAG_15_01_arquitectura_pytest.mmd", "title": "Arquitectura de Ejecución Pytest"},
        {"anchor": a2, "png": DIAG_PNG / "DIAG_12_02_estado_pruebas_bar.png", "mmd": DIAG_SRC / "DIAG_12_02_estado_pruebas_bar.mmd", "title": "Distribución de 27 Pruebas por Módulo"},
    ]
    publish_doc(doc_id, spec, body, figures, PDF_OUT / "15_Pruebas_de_Unidad.pdf")


def build_doc_16():
    doc_id = "19KyuXoMLnD14CZCLlpEis1CFiI9XesDDuFIvIOwIQT4"
    spec = {
        "code": "CF-DOC-16",
        "title": "Informe de Cobertura de Pruebas — CaseFlow AI",
        "category": "Métricas de Calidad y Cobertura de Código",
        "version": "3.0",
        "date": "21 de noviembre de 2026",
        "extra_meta": [
            ["Meta de Rúbrica", "Cobertura de código > 80%"],
            ["Resultado Real Verificado", "85% de Cobertura de Líneas (1,149 cubiertas / 1,345 totales — 196 omitidas)"],
        ],
        "version_history": [
            ["1.0", "03/11/2026", "Danna Palencia & Jairo Molano", "Medición inicial Sprint 1 (90% sobre ~450 sentencias).", "Superada"],
            ["2.0", "21/11/2026", "Danna Palencia & Jairo Molano", "Medición integral real sobre 1,345 sentencias en VPS (85% global).", "Base Verificada"],
            ["3.0", "21/11/2026", "Danna Palencia & Jairo Molano", "Estandarización Misión 2: portada unificada, gráfica de cobertura por módulo y curva histórica de evolución S1–VPS.", "Vigente"],
        ],
    }
    a1, f1_ops = figure_placeholder(1, "Cobertura real de sentencias (%) por módulo de backend/app/ frente al umbral mínimo exigido del 80%.", "Fuente: pytest-cov 21/11/2026")
    a2, f2_ops = figure_placeholder(2, "Evolución acumulada de pruebas automatizadas aprobadas a lo largo de Sprints 1–4, Auditoría RBAC y Fase 1/VPS.", "Fuente: histórico verificado de suites")

    body = [
        h1("1. Introducción y Objetivo"),
        para("Este informe documenta la medición real y verificada de la cobertura de sentencias (Statement Coverage) alcanzada por la suite automatizada de pruebas (pytest --cov=app --cov-report=term-missing) sobre la totalidad del backend de CaseFlow AI (backend/app/). Reemplaza cualquier reporte histórico parcial del Sprint 1 con los resultados empíricos obtenidos el 21 de noviembre de 2026 en el servidor VPS Linux."),
        h1("2. Resultado Visual y Tabular por Módulo (Medición Real VPS)"),
        para("La Figura 1 permite identificar de un vistazo qué módulos alcanzan el 100% de cobertura (modelos, esquemas, autenticación, criptografía y configuración) y dónde se concentran las líneas pendientes (ramas de migración en database.py y llamadas externas HTTPX en ai_service.py)."),
        *f1_ops,
        table_caption(1, "Cobertura exacta de sentencias por módulo en backend/app/ (medición real en VPS, 21/11/2026)."),
        table(
            ["Módulo (backend/app/)", "Stmts", "Miss", "Cobertura", "Líneas No Cubiertas / Justificación Técnica"],
            [
                ["app/__init__.py", "0", "0", "100%", "Inicializador de paquete."],
                ["app/config.py", "14", "0", "100%", "Configuración de variables y constantes verificada al 100%."],
                ["app/main.py", "19", "0", "100%", "Montaje de routers, CORS, / y /api/health."],
                ["app/models.py", "137", "0", "100%", "Las 11 entidades SQLAlchemy y relaciones cubiertas al 100%."],
                ["app/schemas.py", "259", "0", "100%", "Todos los contratos Pydantic v2 cubiertos al 100%."],
                ["app/routers/__init__.py", "0", "0", "100%", "Inicializador de paquete."],
                ["app/routers/auth.py", "29", "0", "100%", "Registro, login y /me totalmente cubiertos."],
                ["app/services/__init__.py", "0", "0", "100%", "Inicializador de paquete."],
                ["app/services/crypto_service.py", "14", "0", "100%", "Derivación SHA-256 y cifrado/descifrado Fernet al 100%."],
                ["app/auth.py", "39", "5", "87%", "Ramas excepcionales de token malformado o usuario inexistente (L25, 42, 44-45, 49)."],
                ["app/routers/ai_vault.py", "85", "14", "84%", "Rutas de error por proveedor inválido o desconexión sin registro previo (L23, 31, 72, 97, 104, 110, 133-137, 176, 183, 185)."],
                ["app/routers/help_desks.py", "261", "49", "81%", "Ramas defensivas 404/403 secundarios y casos borde en invitaciones/miembros (L67-71, 216-678)."],
                ["app/routers/tickets.py", "197", "40", "80%", "Ramas de error por categoría/ticket inexistente y casos borde de SLA (L22-427)."],
                ["app/routers/ai_context.py", "216", "45", "79%", "Ramas heurísticas alternativas por palabras clave no disparadas simultáneamente (L62-493)."],
                ["app/database.py", "31", "10", "68%", "Ramas de migración defensiva ALTER TABLE sobre bases SQLite heredadas (L23-24, 30-33, 36-40)."],
                ["app/services/ai_service.py", "44", "33", "25%", "Llamadas HTTPX reales salientes hacia APIs externas Gemini, OpenAI y Claude (L31-76)."],
                ["TOTAL (backend/app/)", "1,345", "196", "85%", "1,149 sentencias cubiertas — Supera el umbral mínimo (>80%)."],
            ],
            col_widths=[126, 36, 34, 52, 248], font_size=7.9, status_col=3
        ),
        h1("3. Evidencia Textual de pytest-cov (Ejecución Real en VPS — 21/11/2026)"),
        para("A continuación se preserva íntegra la salida verificable de pytest --cov=app --cov-report=term-missing obtenida en el servidor VPS Linux (Python 3.12.3, pytest 9.2.0, pytest-cov 7.1.0):"),
        *code_block([
            "================================ tests coverage ================================",
            "_______________ coverage: platform linux, python 3.12.3-final-0 ________________",
            "Name                             Stmts   Miss  Cover   Missing",
            "--------------------------------------------------------------------------------",
            "app/__init__.py                      0      0   100%",
            "app/auth.py                         39      5    87%   25, 42, 44-45, 49",
            "app/config.py                       14      0   100%",
            "app/database.py                     31     10    68%   23-24, 30-33, 36-40",
            "app/main.py                         19      0   100%",
            "app/models.py                      137      0   100%",
            "app/routers/__init__.py              0      0   100%",
            "app/routers/ai_context.py          216     45    79%   62, 76, 107-118, 157-173...",
            "app/routers/ai_vault.py             85     14    84%   23, 31, 72, 97-110, 133-137...",
            "app/routers/auth.py                 29      0   100%",
            "app/routers/help_desks.py          261     49    81%   67-71, 216-279, 306-678...",
            "app/routers/tickets.py             197     40    80%   22-36, 89, 109-123, 159-427...",
            "app/schemas.py                     259      0   100%",
            "app/services/__init__.py             0      0   100%",
            "app/services/ai_service.py          44     33    25%   31-76",
            "app/services/crypto_service.py      14      0   100%",
            "--------------------------------------------------------------------------------",
            "TOTAL                             1345    196    85%",
            "======================= 27 passed, 177 warnings in 8.61s =======================",
        ]),
        h1("4. Evolución Histórica de Cobertura y Escala del Código"),
        para("Conforme creció la base de código desde ~450 sentencias en Sprint 1 hasta 1,345 sentencias en la versión consolidada de VPS (casi triplicando su tamaño), el equipo sostuvo la cobertura global por encima del 85% ampliando progresivamente la suite de 18 a 27 pruebas, como ilustra la Figura 2 y detalla la Tabla 2."),
        *f2_ops,
        table_caption(2, "Evolución histórica verificada de pruebas automatizadas, sentencias evaluadas y cobertura global (S1–VPS)."),
        table(
            ["Hito / Iteración", "Fecha", "Pruebas", "Sentencias", "Cobertura", "Observación Técnica"],
            [
                ["Sprint 1", "03/11/2026", "18 / 18", "~450", "90%", "Base inicial (Auth, Wizard, Bóveda básica)."],
                ["Sprint 2", "03/11/2026", "20 / 20", "790", "88%", "Tickets, comentarios e ingesta retrospectiva."],
                ["Sprint 3", "03/11/2026", "23 / 23", "973", "88%", "Copiloto contextual y matriz RBAC de toggles."],
                ["Sprint 4", "03/11/2026", "25 / 25", "1,273", "86%", "Invitaciones multi-rol, miembros y BYOK por mesa."],
                ["Auditoría RBAC", "04/11/2026", "26 / 26", "~1,280", "86%", "Incorporación de test_role_permissions.py."],
                ["Fase 1 y VPS", "06/11–21/11/2026", "27 / 27", "1,345", "85%", "Triaje manual PATCH /priority y consistencia IA."],
            ],
            col_widths=[78, 72, 48, 56, 52, 190], font_size=8.5
        ),
        h1("5. Análisis de Brechas y Recomendaciones"),
        bullet("Núcleo de Dominio y Seguridad Blindado (80%–100%)", "models.py, schemas.py, auth.py, crypto_service.py, main.py, help_desks.py, tickets.py y ai_vault.py superan todos el umbral mínimo del 80%.", first=True),
        bullet("Zona de Menor Cobertura (ai_service.py — 25%)", "Las líneas 31–76 corresponden a bloques httpx.AsyncClient hacia APIs externas reales. Inyectar pruebas con unittest.mock.AsyncMock o respx (HTTP 200, 401, 429 y RequestError) elevaría la cobertura global por encima del 88% sin depender de internet."),
        bullet("Transparencia sobre Frontend SPA", "No se reporta porcentaje de cobertura de líneas para frontend/src/ al no contar aún con una suite Vitest/Istanbul; su calidad estática se verifica con tsc && vite build (0 errores).", last=True),
        callout("Dictamen de Cumplimiento de Rúbrica", "APROBADO — 85% de cobertura real sobre 1,345 sentencias evaluadas (> 80% exigido) con 27/27 pruebas aprobadas y 0 fallidas."),
    ]
    figures = [
        {"anchor": a1, "png": DIAG_PNG / "DIAG_16_01_cobertura_modulos.png", "mmd": DIAG_SRC / "DIAG_16_01_cobertura_modulos.mmd", "title": "Cobertura de Líneas por Módulo Backend"},
        {"anchor": a2, "png": DIAG_PNG / "DIAG_16_02_evolucion_cobertura.png", "mmd": DIAG_SRC / "DIAG_16_02_evolucion_cobertura.mmd", "title": "Evolución de Pruebas Aprobadas S1-VPS"},
    ]
    publish_doc(doc_id, spec, body, figures, PDF_OUT / "16_Informe_de_Cobertura.pdf")


def build_doc_18():
    doc_id = "1awkmBAHXw1vTowYV2lANyXWE4sFd03bj04NpKDo8ux8"
    spec = {
        "code": "CF-DOC-18",
        "title": "Integración de Inteligencia Artificial — CaseFlow AI",
        "category": "Apartado Obligatorio de IA (Numeral 9 de la Rúbrica)",
        "version": "3.0",
        "date": "21 de noviembre de 2026",
        "version_history": [
            ["1.0", "03/11/2026", "Danna Palencia & Jairo Molano", "Especificación inicial de arquitectura BYOK y prácticas de ingeniería con IA.", "Superada"],
            ["2.0", "21/11/2026", "Danna Palencia & Jairo Molano", "Alineación integral con código real (ai_service.py, ai_context.py) y puntos a–o de la rúbrica.", "Base Verificada"],
            ["3.0", "21/11/2026", "Danna Palencia & Jairo Molano", "Estandarización Misión 2: reemplazo de código Mermaid por 3 diagramas renderizados (Arquitectura BYOK, Secuencia de Conexión y Gobernanza RBAC), actualización a 38 rutas HTTP y 8 skills.", "Vigente"],
        ],
    }
    a1, f1_ops = figure_placeholder(1, "Arquitectura desacoplada de Inteligencia Artificial (BYOK aislado por mesa, cifrado Fernet y tráfico TLS saliente).", "Fuente: backend/app/routers/ai_vault.py, ai_context.py y services/")
    a2, f2_ops = figure_placeholder(2, "Diagrama de Secuencia de validación HTTPS real, medición de latencia y almacenamiento cifrado en Bóveda BYOK.", "Fuente: backend/app/services/ai_service.py y crypto_service.py")
    a3, f3_ops = figure_placeholder(3, "Flujo de decisión de Gobernanza de IA RBAC (is_ai_enabled, AIFeatureToggle, grounding y confirmación humana).", "Fuente: backend/app/routers/ai_context.py")

    body = [
        h1("1. Introducción y Transparencia Arquitectónica"),
        para("En cumplimiento estricto del numeral 9 de la rúbrica oficial de Ingeniería de Software – Electiva 1, este documento detalla tanto la arquitectura de Inteligencia Artificial integrada en el producto CaseFlow AI (modelo BYOK aislado por mesa, bóveda cifrada, memoria Help Desk Context, catálogo de prompts y matriz de gobernanza RBAC) como las prácticas de ingeniería asistida por IA empleadas durante todo el desarrollo (SDD, TDD, Gherkin, agentes, skills, MCP e higiene de contexto)."),
        callout("Declaración de Rigor y Estado Real en Código (21/11/2026)", "1) Integración Saliente HTTPS Real (ai_service.py): La validación de claves API, medición de latencia (ms) y listado de modelos contra Google Gemini, OpenAI y Anthropic Claude ejecutan peticiones HTTPS salientes reales mediante httpx.AsyncClient (con fallback controlado únicamente para claves de prueba test-*/demo-*), almacenando cada clave cifrada con Fernet aislada por help_desk_id. 2) Motor Contextual (ai_context.py): Los endpoints /ai/refine-ticket, /context/ingest y /tickets/{code}/copilot/* operan actualmente mediante un motor contextual determinista/heurístico grounded en los datos reales de BD y gobernado por AIFeatureToggle, dejando la bóveda y prompts listos para despacho generativo en vivo en v1.1.0 sin romper contratos."),
        h1("2. Arquitectura de la Solución de IA (BYOK Aislado por Mesa)"),
        h2("2.1. Justificación Económica y Soberanía de Datos"),
        bullet("Costo de Inferencia para CaseFlow AI ($0.00 USD)", "El modelo Bring Your Own Key / Account elimina costos fijos de API para el servidor central de la plataforma.", first=True),
        bullet("Aislamiento Multi-Tenant por Mesa", "Desde el Sprint 4 cada mesa almacena su propia credencial en user_ai_credentials.help_desk_id, permitiendo combinar Google Gemini Free Tier en una mesa interna con OpenAI o Claude en otra."),
        bullet("Operación Autónoma Sin IA (Fallback Elegante)", "Si una mesa no conecta ninguna clave API, opera al 100% en modo manual (Onboarding Wizard, radicación sin prioridad asignada y triaje rápido por personal técnico).", last=True),
        h2("2.2. Vista Arquitectónica y Secuencia de Validación BYOK"),
        para("La Figura 1 representa los componentes internos y fronteras de seguridad de la integración BYOK en CaseFlow AI."),
        *f1_ops,
        para("El flujo exacto de validación HTTPS saliente, medición dinámica de latencia y cifrado simétrico en reposo al conectar una credencial BYOK se detalla en la secuencia temporal de la Figura 2."),
        *f2_ops,
        h1("3. Modelos LLM Soportados y Comparativa Técnica (Puntos k y l de Rúbrica)"),
        para("La Tabla 1 compara los seis modelos declarados en PROVIDER_MODELS (backend/app/services/ai_service.py) conforme a los criterios de ventana de contexto, multimodalidad, perfil Fast vs. Razonamiento, costos, latencia y mitigación de alucinaciones."),
        table(
            ["Parámetro", "Gemini 2.0 Flash (Rec.)", "Gemini 1.5 Pro", "GPT-4o Mini", "GPT-4o", "Claude 3.5 Haiku", "Claude 3.5 Sonnet"],
            [
                ["ID en código", "gemini-2.0-flash", "gemini-1.5-pro", "gpt-4o-mini", "gpt-4o", "claude-3-5-haiku-20241022", "claude-3-5-sonnet-20241022"],
                ["Perfil", "Fast / Baja latencia", "Razonamiento extenso", "Fast balanceado", "Razonamiento multimodal", "Fast / Triaje rápido", "Razonamiento y redacción"],
                ["Ventana Contexto", "1,048,576 tok.", "2,097,152 tok.", "128,000 tok.", "128,000 tok.", "200,000 tok.", "200,000 tok."],
                ["Multimodalidad", "Texto, Img, Audio, Video, PDF", "Texto, Img, Audio, Video, PDF", "Texto, Imagen", "Texto, Imagen, Audio", "Texto, Imagen", "Texto, Código, Imagen"],
                ["Costo Ref. (1M tok)", "$0 (Free Tier) / Payg bajo", "Payg / Tier limitado", "~$0.15 / $0.60", "~$2.50 / $10.00", "~$0.80 / $4.00", "~$3.00 / $15.00"],
                ["Costo CaseFlow", "$0.00 (BYOK)", "$0.00 (BYOK)", "$0.00 (BYOK)", "$0.00 (BYOK)", "$0.00 (BYOK)", "$0.00 (BYOK)"],
                ["Uso Recomendado", "Triaje diario sin tarjeta", "Auditoría historiales largos", "Mesas con cuota OpenAI", "Casos multimodales", "Clasificación instantánea", "Síntesis y diagnósticos"],
                ["Riesgo Alucinación", "Bajo con grounding", "Muy bajo en docs largos", "Bajo con JSON Schema", "Muy bajo con system prompt", "Bajo en salidas estructuradas", "Muy bajo en análisis técnico"],
            ],
            col_widths=[68, 72, 72, 68, 70, 72, 74], font_size=7.4
        ),
        callout("Medición Real de Latencia", "En ai_service.py la latencia (latency_ms) se mide dinámicamente mediante time.time() sobre el endpoint /models del proveedor seleccionado; únicamente para pruebas sintéticas controladas (test-*/demo-*) se retorna una latencia de referencia de ~45 ms."),
        h1("4. Catálogo de Prompts del Sistema, Gobernanza RBAC y Control de Alucinaciones"),
        h2("4.1. Prompt de Refinamiento de Solicitudes (radicacion_asistida)"),
        *code_block([
            'SYSTEM: Eres el motor de triaje de CaseFlow para la mesa "{help_desk_name}".',
            "Analiza la solicitud basándote exclusivamente en las categorías y políticas vigentes:",
            "{help_desk_context}  |  Categorías disponibles: {categories_json}",
            "Reglas: 1) Título claro máx. 80 chars. 2) Sugerir solo categorías existentes.",
            "3) Señalar datos faltantes. 4) Responder en JSON válido (AIRefineTicketResponse).",
        ]),
        h2("4.2. Prompt de Copiloto de Respuestas y Diagnóstico (copiloto_respuestas / diagnostico_casos)"),
        *code_block([
            "SYSTEM: Eres el copiloto técnico de atención de incidentes de CaseFlow AI.",
            "Contexto histórico aprobado de la mesa (versión {context_version}): {help_desk_context}",
            "Hilo del ticket {ticket_code}: {ticket_thread}",
            "Reglas de grounding: Tono institucional; fundamentar pasos únicamente en contexto y casos",
            "resueltos; si falta sustento, sugerir escalación técnica; confirmación humana obligatoria.",
        ]),
        h2("4.3. Mecanismos de Control y Matriz de Gobernanza Implementada"),
        para("Cada invocación de asistencia atraviesa el árbol de validación RBAC y grounding representado en la Figura 3 antes de entregar sugerencias al usuario."),
        *f3_ops,
        bullet("Matriz RBAC de 5 Capacidades (AIFeatureToggle)", "radicacion_asistida (solicitante/agente/admin), copiloto_respuestas (agente/admin), diagnostico_casos (agente/admin), aprendizaje_resolucion (agente/admin) y resumen_ejecutivo (solicitante/agente/admin). Toda invocación ejecuta check_feature_permission() devolviendo HTTP 403 ante permisos denegados.", first=True),
        bullet("Higiene de Contexto (Help Desk Context)", "Memoria Markdown versionada (help_desk_contexts.version), editable por el administrador con vista previa y enriquecible vía ingesta retrospectiva (POST /context/ingest) o cierre con diagnóstico (PATCH /status)."),
        bullet("Supervisión Humana Obligatoria (Human-in-the-Loop)", "Ningún endpoint del copiloto modifica estados ni publica mensajes automáticamente; el personal técnico revisa, edita y confirma explícitamente.", last=True),
        h1("5. Metodología y Buenas Prácticas de Ingeniería con IA Aplicadas (Puntos a–o de Rúbrica)"),
        para("La Tabla 2 documenta la aplicación real y verificable de los quince puntos de estudio establecidos en la rúbrica oficial."),
        table(
            ["Punto", "Práctica / Tecnología", "Aplicación Real y Verificable en CaseFlow AI"],
            [
                ["a", "Spec-Driven Development (SDD)", "Contratos OpenAPI 3.1 y esquemas Pydantic v2 (backend/app/schemas.py, 259 sentencias, 100% cubiertas), consultables en /api/docs."],
                ["b, o", "SDD + Agentes y Multiagentes", "Separación formal de responsabilidades mediante subagentes especializados: arquitectura, procesos, datos, requisitos/QA, diseño editorial y auditoría documental independiente (independent-doc-auditor)."],
                ["c", "Uso de MCP / Plugins de Integración", "Integración operativa con Google Drive (gdrive), Google Docs (gdocs) y GitHub CLI (gh) para sincronización directa de código y documentación oficial."],
                ["d", "TDD aplicado a IA y Backend", "Suite de 27 pruebas automatizadas en backend/tests/ cubriendo bóveda BYOK, aislamiento por mesa, contexto/ingesta, copiloto/toggles y matriz RBAC."],
                ["e, f", "Herramientas de Apoyo y Notas", "Síntesis documental estructurada, plan.md, entregables incrementales por sprint y trazabilidad continua de decisiones técnicas."],
                ["g", "Reglas de Proyecto (GEMINI.md)", "Archivo /home/molano/CaseFlow/GEMINI.md definiendo aislamiento de contexto, reglas institucionales, arquitectura no monolítica, BYOK, VPS y normas documentales."],
                ["h", "Criterios de Aceptación Gherkin", "46 Historias de Usuario (HU-CF-001 a HU-CF-046) con escenarios formales Dado / Cuando / Entonces en 04 - Historias de Usuario.xlsx."],
                ["i", "Skills Especializados (.agents/skills/)", "8 skills reutilizables versionados: caseflow-qa-gate, caseflow-spec-docs y los 6 skills especializados de Misión 2 (arquitectura, procesos, datos, requisitos/QA, diseño editorial/renderizado Mermaid y auditoría documental)."],
                ["j", "Reglas de Buenas Prácticas", "Cero secretos en código (.gitignore, .env.example), cifrado Fernet, hashing Bcrypt, validación RBAC en servidor y respaldo previo a cambios en Drive."],
                ["m", "FastAPI & Endpoints REST", "38 rutas HTTP operativas (36 endpoints de negocio en 5 routers — auth, ai_vault, help_desks, tickets, ai_context — más 2 sondas / y /api/health)."],
                ["n", "Higiene de Contexto", "Aislamiento estricto de memoria de CaseFlow, verificación empírica previa a cada cierre y versionamiento limpio del Help Desk Context."],
            ],
            col_widths=[36, 134, 326], font_size=8.3
        ),
    ]
    figures = [
        {"anchor": a1, "png": DIAG_PNG / "DIAG_18_01_arquitectura_byok.png", "mmd": DIAG_SRC / "DIAG_18_01_arquitectura_byok.mmd", "title": "Arquitectura Desacoplada BYOK de CaseFlow AI"},
        {"anchor": a2, "png": DIAG_PNG / "DIAG_18_02_secuencia_validacion_byok.png", "mmd": DIAG_SRC / "DIAG_18_02_secuencia_validacion_byok.mmd", "title": "Secuencia de Validación y Cifrado BYOK"},
        {"anchor": a3, "png": DIAG_PNG / "DIAG_18_03_gobernanza_ia_flujo.png", "mmd": DIAG_SRC / "DIAG_18_03_gobernanza_ia_flujo.mmd", "title": "Flujo de Gobernanza RBAC de IA"},
    ]
    publish_doc(doc_id, spec, body, figures, PDF_OUT / "18_Integracion_de_IA.pdf")


def build_doc_19():
    doc_id = "1ywKTqBbUlpHVA7gtITA80SZbrhOYgxfxd5E1dO_-38c"
    spec = {
        "code": "CF-DOC-19",
        "title": "Informe Técnico Integral de Arquitectura y Continuidad — CaseFlow AI",
        "category": "Informe Técnico Final de Ingeniería de Software",
        "version": "3.0",
        "date": "21 de noviembre de 2026",
        "extra_meta": [["Versión del Software", "v1.0.0 (rama main, commit 88ab061 — operativo en VPS nihon-server)"]],
        "version_history": [
            ["1.0", "03/11/2026", "Danna Palencia & Jairo Molano", "Informe técnico inicial de Sprints 1–3.", "Superada"],
            ["2.0", "21/11/2026", "Danna Palencia & Jairo Molano", "Consolidación de Sprints 1–4, Auditoría RBAC, Fase 1 y continuidad en VPS.", "Base Verificada"],
            ["3.0", "21/11/2026", "Danna Palencia & Jairo Molano", "Estandarización Misión 2: corrección exacta a 38 rutas HTTP, diagrama C4 Container, máquina de estados de tickets y línea de tiempo evolutiva.", "Vigente"],
        ],
    }
    a1, f1_ops = figure_placeholder(1, "Arquitectura de Contenedores (C4 Container) de la plataforma Cliente-Servidor no monolítica CaseFlow AI.", "Fuente: repositorio oficial CaseFlow")
    a2, f2_ops = figure_placeholder(2, "Máquina de estados del ciclo de vida de un Ticket (Ticket.status) con sello SLA y aprendizaje dinámico.", "Fuente: backend/app/models.py y tickets.py")
    a3, f3_ops = figure_placeholder(3, "Línea de tiempo evolutiva de hitos de ingeniería y calidad de CaseFlow AI (octubre – noviembre de 2026).", "Fuente: historial Git y entregables")

    body = [
        h1("1. Resumen Ejecutivo"),
        para("CaseFlow AI es una plataforma web Cliente-Servidor no monolítica diseñada para centralizar la gestión de solicitudes, incidencias y mesas de ayuda multi-departamento bajo el principio de Punto Único de Contacto (SPOC). A lo largo de cuatro sprints incrementales, una auditoría de seguridad RBAC, una fase de consolidación de experiencia de usuario y marca (Fase 1) y la migración completa del entorno de desarrollo al servidor VPS Linux tras el agotamiento de cuota en GitHub Codespaces, el sistema evolucionó desde un prototipo SPA demostrativo hasta una solución contenerizada, probada y verificada."),
        para("Al corte del 21 de noviembre de 2026, el repositorio oficial (https://github.com/jmolanoo/CaseFlow, rama main, commit 88ab061) opera plenamente en el servidor VPS (nihon-server) con 27/27 pruebas automatizadas aprobadas, 85% de cobertura de código backend, compilación frontend limpia (tsc && vite build en 2.24 s) y contenedores Docker (caseflow-backend y caseflow-frontend) en estado healthy."),
        h1("2. Arquitectura del Sistema y Decisiones Tecnológicas"),
        h2("2.1. Vista de Contenedores Cliente-Servidor No Monolítica"),
        para("La Figura 1 expone la arquitectura de contenedores (modelo C4 nivel 2) de CaseFlow AI, evidenciando la separación física y lógica entre presentación SPA, proxy inverso Nginx, API REST FastAPI, persistencia SQLAlchemy y proveedores externos BYOK."),
        *f1_ops,
        table(
            ["Capa", "Tecnología Implementada", "Responsabilidad Principal"],
            [
                ["Frontend SPA", "React 18.3, TypeScript 5.6, Vite 5.4, Tailwind CSS 3.4, Framer Motion 11.11, Lucide React", "Interfaz comercial trimodal (Claro, Oscuro Neutro, AMOLED), paleta Duo-Tone, 14 componentes modulares, vistas reactivas por rol y cliente HTTP tipado (src/api.ts)."],
                ["Proxy / Servidor Web", "Nginx 1.31 Alpine (multi-stage Docker)", "Entrega de bundle estático comprimido con Gzip en puertos 80 y 5173, y proxy inverso /api/* -> backend:8000."],
                ["Backend API REST", "Python 3.12, FastAPI >=0.115, Uvicorn ASGI, Pydantic v2", "38 rutas HTTP stateless bajo OpenAPI 3.1 (/api/docs), autenticación JWT HS256, autorización RBAC estricta y reglas de negocio."],
                ["Persistencia ORM", "SQLAlchemy 2.0 + SQLite WAL (compatible PostgreSQL)", "11 tablas normalizadas con claves foráneas ON DELETE CASCADE, persistidas en volumen Docker /app/data/caseflow.db."],
                ["Seguridad y Criptografía", "Passlib + Bcrypt, PyJWT, Cryptography (Fernet)", "Hashing de contraseñas, tokens Bearer firmados y cifrado simétrico de credenciales BYOK con clave derivada SHA-256."],
                ["Conectividad IA (BYOK)", "httpx.AsyncClient (saliente TLS) + ai_context.py", "Validación HTTPS real y medición de latencia contra Gemini, OpenAI y Claude; motor contextual determinista sobre HelpDeskContext gobernado por AIFeatureToggle."],
            ],
            col_widths=[96, 152, 248], font_size=8.4
        ),
        h2("2.2. Inventario Exacto de Rutas HTTP Implementadas (38 Rutas Verificadas)"),
        para("La auditoría directa sobre los decoradores de ruta en backend/app/ confirma exactamente treinta y ocho (38) rutas HTTP operativas: treinta y seis (36) endpoints de negocio organizados en cinco enrutadores REST y dos (2) sondas de servicio raíz y salud (Tabla 2)."),
        table(
            ["Enrutador (backend/app/)", "Prefijo", "Rutas", "Operaciones Implementadas"],
            [
                ["main.py", "/ y /api", "2", "GET / (metadatos y proveedores BYOK), GET /api/health (sonda operativa)."],
                ["routers/auth.py", "/api/auth", "3", "POST /register, POST /login, GET /me."],
                ["routers/ai_vault.py", "/api/ai/vault", "4", "GET /status, POST /test, POST /connect, DELETE /disconnect (aislados por desk_slug)."],
                ["routers/help_desks.py", "/api/desks", "13", "GET '', POST /wizard, GET /{slug}, PATCH /{slug}/ai-toggle, GET/PATCH/DELETE /{slug}/members/{user_id}, POST/GET /{slug}/invitations, PATCH /{slug}/invitations/{id}/toggle, DELETE /{slug}/invitations/{id}, GET /invitations/preview/{code}, POST /join."],
                ["routers/tickets.py", "/api/desks/{slug}/tickets", "7", "POST '', GET '', GET /{code}, PATCH /{code}/priority, PATCH /{code}/status, PATCH /{code}/assign, POST /{code}/comments."],
                ["routers/ai_context.py", "/api/desks/{slug}", "9", "GET/PUT /context, POST /context/ingest, POST /ai/refine-ticket, GET/PUT /ai/toggles, POST /tickets/{code}/copilot/{suggest-reply,diagnose,summary}."],
                ["TOTAL VERIFICADO", "OpenAPI 3.1", "38", "36 endpoints de negocio bajo /api/* + 2 sondas base (/ y /api/health)."],
            ],
            col_widths=[108, 92, 36, 260], font_size=8.2
        ),
        h2("2.3. Ciclo de Vida Operativo del Ticket"),
        para("El núcleo transaccional de soporte sigue la máquina de estados implementada en backend/app/models.py y backend/app/routers/tickets.py, representada en la Figura 2."),
        *f2_ops,
        h1("3. Evolución Técnica Consolidada (Sprints 1–4, RBAC, Fase 1 y VPS)"),
        para("La Figura 3 sintetiza la cronología de hitos técnicos verificados desde el prototipo inicial hasta la estandarización documental integral de la Misión 2."),
        *f3_ops,
        bullet("Sprint 1 — Fundaciones y Contenerización", "Registro/login JWT, Bóveda BYOK cifrada, Onboarding Wizard en 4 pasos, sistema trimodal y Docker Compose (commits 1f4da5f, 439d255, 5e172a9).", first=True),
        bullet("Sprint 2 — Tickets, Contexto y Estética Software Craft", "Ciclo de vida de tickets, SLAs, comentarios, ingesta retrospectiva y purga de clichés visuales hacia Google Sans + Alex Brush + Duo-Tone (0de81a6, 216634e, 922e9f2)."),
        bullet("Sprint 3 — Consola de Agente, Copiloto y Gobernanza IA", "Filtros por riesgo de SLA (on_time, at_risk, breached), asignación rápida, Copiloto, aprendizaje dinámico al resolver y matriz de 5 toggles RBAC (c7819c4)."),
        bullet("Sprint 4 — Multi-Tenancy Completo y Bóveda Aislada por Mesa", "Enlaces de invitación multi-rol (HelpDeskInvitation), JoinDeskModal (?join=), gestión integral de miembros con bloqueo 403 y protección owner_id, y aislamiento BYOK por help_desk_id (4865b43)."),
        bullet("Auditoría RBAC y Fase 1 — Triaje Manual y Marca Oficial", "Cierre de DEF-19, segregación estricta de notas internas y pestañas admin (62f2ff6), separación TicketViewModal / TicketAttendModal, botones pill y logotipo 3D vectorial oficial (28f3310, a34c18d)."),
        bullet("Continuidad en VPS y Estandarización Documental (21/11/2026)", "Traslado completo al VPS nihon-server, purga de 20 .pyc (88ab061), verificación integral y estandarización visual Misión 2 sobre los 19 documentos oficiales y entregables.", last=True),
        h1("4. Métricas Técnicas Verificadas en Entorno VPS (21/11/2026)"),
        table(
            ["Indicador Técnico", "Meta / Umbral", "Resultado Real Medido", "Estado"],
            [
                ["Suite Backend (pytest)", "100% Aprobadas", "27 / 27 PASSED (0 fallidas, 8.61 s)", "Aprobado"],
                ["Cobertura de Líneas (backend/app/)", "> 80%", "85% (1,149 / 1,345 sentencias)", "Superado"],
                ["Compilación Frontend (tsc && vite build)", "0 Errores", "0 Errores en 2.24 s (423 kB JS / 115 kB gzip)", "Aprobado"],
                ["Salud Docker Compose (VPS)", "Contenedores healthy", "caseflow-backend y caseflow-frontend healthy", "Aprobado"],
                ["Proxy Inverso Nginx (/api/health)", "HTTP 200", "HTTP 200 confirmado en puertos 8000 y 5173", "Aprobado"],
                ["Sincronización GitHub (origin/main)", "Sin conflictos", "Commit 88ab061 publicado y verificado", "Aprobado"],
            ],
            col_widths=[140, 86, 198, 72], font_size=8.6, status_col=3
        ),
        h1("5. Limitaciones Identificadas, Deuda Técnica y Hoja de Ruta"),
        bullet("Despacho Generativo en Vivo (ai_context.py)", "Conectar llamadas generativas salientes hacia Gemini/OpenAI/Claude usando las claves ya descifrables de la bóveda BYOK, conservando el motor determinista actual como fallback offline.", first=True),
        bullet("Endurecimiento de Seguridad para Exposición Pública", "Inyectar SECRET_KEY y ENCRYPTION_KEY desde secretos reales de entorno, restringir CORS allow_origins a dominios autorizados y publicar tras terminación TLS/HTTPS."),
        bullet("Remediación de DEF-20", "Migrar los 177 warnings de deprecación (ConfigDict, sqlalchemy.orm.declarative_base, datetime.now(datetime.UTC)) y generar timestamp dinámico en /api/health."),
        bullet("Cobertura Adicional y Validación Externa", "Añadir mocks HTTPX para elevar cobertura de ai_service.py (25% -> >90%), implementar pruebas E2E frontend (Playwright/Vitest), ejecutar pruebas de carga, monitorear el disco del VPS (77% usado, 11 GiB libres) y formalizar el acta de validación con cliente piloto externo.", last=True),
    ]
    figures = [
        {"anchor": a1, "png": DIAG_PNG / "DIAG_19_01_c4_container.png", "mmd": DIAG_SRC / "DIAG_19_01_c4_container.mmd", "title": "Arquitectura de Contenedores C4 CaseFlow AI"},
        {"anchor": a2, "png": DIAG_PNG / "DIAG_19_02_ciclo_vida_ticket.png", "mmd": DIAG_SRC / "DIAG_19_02_ciclo_vida_ticket.mmd", "title": "Máquina de Estados del Ciclo de Vida del Ticket"},
        {"anchor": a3, "png": DIAG_PNG / "DIAG_19_03_timeline_evolucion.png", "mmd": DIAG_SRC / "DIAG_19_03_timeline_evolucion.mmd", "title": "Línea de Tiempo de Evolución CaseFlow AI"},
    ]
    publish_doc(doc_id, spec, body, figures, PDF_OUT / "19_Informe_Tecnico.pdf")


if __name__ == "__main__":
    build_doc_14()
    build_doc_15()
    build_doc_16()
    build_doc_18()
    build_doc_19()
    print("LOTE 2B (DOCS 14, 15, 16, 18, 19) COMPLETED.")
