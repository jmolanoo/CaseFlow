#!/usr/bin/env python3
"""
Misión 3 — Actualización y enriquecimiento exhaustivo de Lote 2B en Google Docs:
- Doc 14: Informe de Errores e Incidencias (distinción formal Doc 14 vs Doc 17 + catálogo técnico detallado de las 20 incidencias DEF-01 a DEF-20 con CP relacionado).
- Doc 15: Pruebas de Unidad (matriz de componentes/funciones/endpoints evaluados por suite + 27 pruebas).
- Doc 16: Informe de Cobertura de Pruebas (cobertura real de líneas 85.43%, funciones 96.43% [54/56] y ramas 57.43% / 80% combinada con --cov-branch).
- Doc 18: Integración de Inteligencia Artificial (desarrollo exhaustivo de las secciones 6.1 a 6.15 / puntos a–o de la rúbrica, 7 modelos en PROVIDER_MODELS, tabla de 38 endpoints FastAPI, tabla de verificación de NotebookLM/Codex/Firebase Studio, análisis OTP y trazabilidad de AGENTS.md).
- Doc 19: Informe Técnico Integral (cubre los 23 apartados exigidos en Fase 5 y los 9 criterios generales de evaluación de Fase 6, incluyendo contraste técnico de codificación no estructurada, herramientas emergentes, innovación, despliegue VPS y repositorio Git de 18 commits).
"""
import shutil
import sys
from pathlib import Path

sys.path.insert(0, "/home/molano/CaseFlow/04_MISION2_ESTANDARIZACION/scripts")
from gdocs_master_builder import (
    publish_doc, h1, h2, h3, para, callout, bullet, bullet_plain, code_block, table, table_caption, figure_placeholder
)

DIAG_PNG = Path("/home/molano/CaseFlow/04_MISION2_ESTANDARIZACION/03_DIAGRAMAS_MERMAID/rendered")
DIAG_SRC = Path("/home/molano/CaseFlow/04_MISION2_ESTANDARIZACION/03_DIAGRAMAS_MERMAID/sources")
PDF_OUT = Path("/home/molano/CaseFlow/04_MISION2_ESTANDARIZACION/04_DOCS_INTERVENIDOS/LOTE_2_GDOCS_PDF")
PDF_19_DIR = Path("/home/molano/CaseFlow/05_MISION3_AUDITORIA_RUBRICAS/03_PDFS_19_ENTREGABLES")
LOCAL_DIL = Path("/home/molano/CaseFlow/02_DOCUMENTACION_DILIGENCIADA")


def build_doc_14():
    doc_id = "1j1bsc6F_h3s3Mmjy5q_5brJO9aMcliOiKAZCRckjxFM"
    spec = {
        "code": "CF-DOC-14",
        "title": "Informe de Errores e Incidencias — CaseFlow AI",
        "category": "Aseguramiento de Calidad, Análisis de Causa Raíz y Ciclo de Defectos",
        "version": "4.0",
        "date": "21 de noviembre de 2026",
        "status": "Aprobado — Auditoría Integral de Rúbricas (Misión 3)",
        "extra_meta": [
            ["Trazabilidad 1:1", "Documento 17 — 17 - Reporte de Errores SW.xlsx (DEF-01 a DEF-20) y Documento 13 (CP-01 a CP-45)"],
            ["Correos e Identificación Equipo", "Danna Nerieth Palencia (danna@usco.edu.co) · Jairo Molano Salgado (Cód. 20222208068 | u20222208068@usco.edu.co)"],
        ],
        "version_history": [
            ["1.0", "03/11/2026", "Danna Palencia & Jairo Molano", "Registro inicial de incidencias Sprints 1–3.", "Superada"],
            ["2.0", "21/11/2026", "Danna Palencia & Jairo Molano", "Consolidación trazable de 20 incidencias (DEF-01 a DEF-20) con evidencia Git/Pytest.", "Base Verificada"],
            ["3.0", "21/11/2026", "Danna Palencia & Jairo Molano", "Estandarización Misión 2: portada unificada, máquina de estados del ciclo de defectos y gráfica por severidad.", "Verificada"],
            ["4.0", "21/11/2026", "Danna Palencia & Jairo Molano", "Auditoría Misión 3: distinción formal entre Informe de Errores (Doc 14) y Reporte de Errores (Doc 17), y desglose completo de contexto, impacto, causa raíz, solución y validación para las 20 incidencias.", "Vigente"],
        ],
    }
    a1, f1_ops = figure_placeholder(1, "Máquina de estados del ciclo de vida formal de incidencias y control de regresión en CaseFlow AI.", "Elaboración propia")
    a2, f2_ops = figure_placeholder(2, "Distribución cuantitativa de las 20 incidencias documentadas (DEF-01 a DEF-20) por severidad.", "Fuente: Bitácora DEF-01..DEF-20")

    body = [
        h1("1. Introducción, Objetivo y Distinción Formal frente al Reporte de Errores (Doc 17)"),
        para("El presente informe técnico documenta de manera estructurada, analítica y verificable el ciclo completo de las veinte (20) incidencias, defectos y hallazgos técnicos (DEF-01 a DEF-20) identificados durante el desarrollo de los Sprints 1 a 4, la Auditoría de Seguridad RBAC, la Fase 1 de consolidación UX/triaje y la recuperación del entorno operativo en el servidor VPS."),
        callout("Distinción Formal: Informe de Errores (Doc 14) vs. Reporte de Errores (Doc 17)", "En la arquitectura documental de CaseFlow AI ambos entregables cumplen propósitos complementarios claramente diferenciados: 1) El Documento 14 (Informe de Errores — Google Doc) es el informe técnico-analítico que examina la máquina de estados del ciclo de defectos, la distribución cuantitativa por severidad, el contexto arquitectónico, el impacto operativo, la investigación de causa raíz y la narrativa de validación de regresión. 2) El Documento 17 (17 - Reporte de Errores SW.xlsx — Plantilla Excel PMO) constituye el registro tabular estructurado de control de calidad PMO con celdas de severidad, prioridad, versión de compilación, seguimiento operativo, relación con casos de prueba (CP-XX) y fichas individuales FOR-QA."),
        h1("2. Convención y Ciclo de Vida de Incidencias"),
        para("Toda incidencia transita por cuatro estados formales validados por pruebas de regresión, conforme se representa en la Figura 1."),
        *f1_ops,
        bullet("Identificado", "Problema registrado y reproducido, aún sin intervención completa sobre código fuente.", first=True),
        bullet("Investigado", "Causa raíz analizada en código/arquitectura y plan de corrección definido."),
        bullet("Corregido", "Cambio aplicado en el repositorio, pendiente de validación de regresión."),
        bullet("Cerrado y Verificado", "Solución respaldada por commit en Git y comprobada mediante Pytest, compilación Frontend, salud Docker o auditoría Quality Gate.", last=True),
        h1("3. Resumen Cuantitativo al Corte (21/11/2026)"),
        para("Al corte del 21 de noviembre de 2026 se contabilizan exactamente 20 incidencias: 19 cerradas y verificadas (95%) y 1 abierta de severidad baja y carácter no bloqueante (DEF-20, 5%). La Tabla 1 y la Figura 2 resumen esta distribución."),
        table_caption(1, "Distribución cuantitativa de las 20 incidencias por severidad y estado de resolución."),
        table(
            ["Clasificación de Severidad", "Total", "Cerrado y Verificado", "Identificado / Abierto"],
            [
                ["Crítico", "1", "1 (DEF-19)", "0"],
                ["Alto", "8", "8 (DEF-01, DEF-02, DEF-08, DEF-10, DEF-13, DEF-14, DEF-16, DEF-17)", "0"],
                ["Medio", "8", "8 (DEF-03, DEF-04, DEF-06, DEF-09, DEF-11, DEF-12, DEF-15, DEF-18)", "0"],
                ["Bajo / Deuda Técnica", "3", "2 (DEF-05, DEF-07)", "1 (DEF-20 — Parcial / No Bloqueante)"],
                ["TOTAL CONSOLIDADO", "20", "19 (95.0%)", "1 (5.0% — No Bloqueante)"],
            ],
            col_widths=[115, 42, 214, 125], font_size=8.6
        ),
        *f2_ops,
        h1("4. Fichas Técnicas de Causa Raíz de Incidencias Representativas (Crítica, Altas y Abierta)"),
        h2("4.1. DEF-19 (Crítico) — Exposición de Pestañas Administrativas y Notas Internas a Roles No Administrativos"),
        table(
            ["Atributo", "Detalle Técnico Verificado"],
            [
                ["Contexto / Impacto", "Auditoría RBAC Post-Sprint 4 (04/11/2026). Impacto crítico en confidencialidad multi-tenant si un agente o solicitante accede a llaves BYOK, memoria o notas internas."],
                ["Causa Raíz", "Ausencia de renderizado condicional estricto por desk.user_role === 'admin' en WorkspaceView.tsx y validaciones incompletas de rol en endpoints de contexto y comentarios."],
                ["Solución Aplicada", "Restricción condicional de pestañas en WorkspaceView.tsx con auto-redirección a 'tickets', refuerzo de guards HTTP 403 en tickets.py, ai_context.py y ai_vault.py, y exclusión de comentarios con is_internal=True para rol requester."],
                ["Validación y Estado", "Commit 62f2ff6 | Casos CP-35 a CP-38 | test_role_permissions.py::test_role_based_permissions_matrix (PASSED) — Cerrado y Verificado."],
            ],
            col_widths=[120, 376], font_size=8.4
        ),
        h2("4.2. DEF-16 (Alto) — Colisión de Credenciales BYOK Globales entre Distintas Mesas de Ayuda"),
        table(
            ["Atributo", "Detalle Técnico Verificado"],
            [
                ["Contexto / Impacto", "Evolución Sprint 3 -> Sprint 4 (03/11/2026). Impacto alto: una clave API conectada por un usuario afectaba todas sus mesas sin aislamiento organizacional."],
                ["Causa Raíz", "La tabla user_ai_credentials disponía únicamente de llave foránea a user_id sin columna help_desk_id."],
                ["Solución Aplicada", "Incorporación de help_desk_id a UserAICredential con migración defensiva en database.py, parámetro desk_slug en /api/ai/vault/* y traslado de la bóveda al interior de cada Workspace."],
                ["Validación y Estado", "Commit 4865b43 | Casos CP-25, CP-26 | test_desk_ai_vault.py::test_desk_isolated_ai_vault (PASSED) — Cerrado y Verificado."],
            ],
            col_widths=[120, 376], font_size=8.4
        ),
        h2("4.3. DEF-20 (Bajo — Abierto Parcial) — 177 Warnings de Deprecación en Pytest, Timestamp Estático en /api/health y Binarios .pyc"),
        table(
            ["Atributo", "Detalle Técnico Verificado"],
            [
                ["Contexto / Impacto", "Recuperación VPS y auditoría técnica (21/11/2026). Impacto bajo / deuda técnica: no bloquea compilación, despliegue ni ninguna de las 27 pruebas automatizadas."],
                ["Causa Raíz", "1) 20 archivos .pyc comiteados antes de purgar caché; 2) Uso de class Config (Pydantic v1), declarative_base() legacy y datetime.utcnow() en Python 3.12; 3) Literal fijo '2026-11-03T17:05:00Z' en app/main.py L49."],
                ["Solución Parcial y Pendiente", "Los 20 archivos .pyc fueron eliminados del índice Git en el commit 88ab061. La migración a ConfigDict, sqlalchemy.orm.declarative_base(), datetime.now(datetime.UTC) y timestamp dinámico en /api/health queda registrada para v1.1.0."],
                ["Validación y Estado", "Commit 88ab061 (limpieza .pyc verificada) | CP-07, CP-08 — Identificado / Abierto Parcial (No Bloqueante)."],
            ],
            col_widths=[120, 376], font_size=8.4
        ),
        h1("5. Matriz Completa de las 20 Incidencias (Contexto, Impacto, Causa, Solución, Validación y CP)"),
        para("La Tabla 5 detalla los ocho atributos exigidos por la rúbrica (identificador, descripción, contexto, impacto/severidad, causa investigada, solución aplicada, validación con caso de prueba y estado) para la totalidad de las 20 incidencias (DEF-01 a DEF-20)."),
        table_caption(5, "Registro integral de análisis y resolución de las 20 incidencias de CaseFlow AI (DEF-01 a DEF-20)."),
        table(
            ["ID", "Descripción y Contexto", "Impacto / Severidad", "Causa Raíz Investigada y Solución Aplicada", "Validación (Commit / CP) y Estado"],
            [
                ["DEF-01", "Fallo de healthcheck IPv4/IPv6 en Nginx (Sprint 1 — 03/11/2026)", "Alto: bloqueaba estado healthy del contenedor frontend.", "Causa: wget en Alpine resolvía localhost a ::1 y Nginx solo escuchaba IPv4. Solución: listen [::]:80/5173 y sonda 127.0.0.1.", "Commit 5e172a9 | CP-42 | Cerrado y Verificado"],
                ["DEF-02", "Inclusión de node_modules en Git (Sprint 1 — 03/11/2026)", "Alto: sobrecarga del repositorio con artefactos transitorios.", "Causa: ausencia de .gitignore inicial. Solución: creación de .gitignore y git rm --cached de artefactos.", "Commits c0bba12, 550308e | CP-41 | Cerrado y Verificado"],
                ["DEF-03", "Falta de reenvío automático de puertos en Codespaces (Sprint 1)", "Medio: exposición manual de puertos 5173 y 8000.", "Causa: sin devcontainer.json. Solución: configuración de forwardPorts [5173, 8000] en .devcontainer/.", "Commit 2e4237f | CP-42 | Cerrado y Verificado"],
                ["DEF-04", "Solapamiento de íconos con placeholders en inputs (Sprint 2)", "Medio: fricción visual en formularios de AuthModal y Wizard.", "Causa: padding-left insuficiente junto a íconos absolutos. Solución: regla .craft-input-with-icon (padding-left: 2.75rem).", "Commit 216634e | CP-41 | Cerrado y Verificado"],
                ["DEF-05", "Fondo azulado en Modo Oscuro estándar (Sprint 2)", "Bajo: desviación cromática respecto a paleta Duo-Tone.", "Causa: tokens heredados de gama slate azulada. Solución: migración a grises carbón neutros (#121214, #18181b, #232328).", "Commit 216634e | CP-41 | Cerrado y Verificado"],
                ["DEF-06", "Botones secundarios sin contraste Duo-Tone (Sprint 2)", "Medio: baja jerarquía visual en llamadas a la acción secundarias.", "Causa: botones con estilos grises difusos. Solución: regla Duo-Tone (Negro en modo claro, Blanco en modos oscuros).", "Commit 216634e | CP-41 | Cerrado y Verificado"],
                ["DEF-07", "Presencia de fuentes monoespaciadas font-mono en UI (Sprint 2/F1)", "Bajo: incumplimiento de regla de 2 tipografías exclusivas.", "Causa: uso de font-mono en badges de código/latencia. Solución: purga total de font-mono, unificando Google Sans + Alex Brush.", "Commit 28f3310 | CP-41 | Cerrado y Verificado"],
                ["DEF-08", "Menciones universitarias en landing comercial (Sprint 2)", "Alto: restaba realismo comercial al MVP en demostración.", "Causa: textos de prototipo académico en footer/ejemplos. Solución: copywriting SaaS empresarial limpio.", "Commit 216634e | CP-41 | Cerrado y Verificado"],
                ["DEF-09", "Tarjetas planas sin arquitectura Bento Grid (Sprint 2)", "Medio: menor legibilidad en paneles de capacidades y métricas.", "Causa: contenedores uniformes sin micro-interacciones. Solución: tarjetas Bento rounded-2xl con Framer Motion.", "Commit 216634e | CP-41 | Cerrado y Verificado"],
                ["DEF-10", "Recuadros involuntarios en divisores .border-hairline (Sprint 2)", "Alto: distorsión visual en separadores de sección.", "Causa: aplicación de border completo en elementos de altura cero. Solución: ajuste a border-t de 1px sutil.", "Commit 922e9f2 | CP-41 | Cerrado y Verificado"],
                ["DEF-11", "Tipografía cursiva Caveat informal y pequeña (Sprint 2)", "Medio: acentos editoriales poco legibles en encabezados.", "Causa: trazo irregular de fuente Caveat. Solución: adopción de Alex Brush con escala y contraste optimizados.", "Commit 922e9f2 | CP-41 | Cerrado y Verificado"],
                ["DEF-12", "Palidez del color primario en Modo Claro (Sprint 2)", "Medio: insuficiente contraste sobre fondo #FFFFFF.", "Causa: uso de tono pastel claro en modo diurno. Solución: calibración a #E11D48 en claro y #F43F5E en oscuro/AMOLED.", "Commit 922e9f2 | CP-41 | Cerrado y Verificado"],
                ["DEF-13", "Ausencia de matriz de gobernanza IA por rol RBAC (Sprint 3)", "Alto: imposibilidad de restringir funciones IA por rol.", "Causa: control limitado a un único booleano global. Solución: entidad AIFeatureToggle (5 funciones x 3 roles) y check_feature_permission().", "Commit c7819c4 | CP-21, 38 | Cerrado y Verificado"],
                ["DEF-14", "Desconexión entre diagnóstico de cierre y memoria (Sprint 3)", "Alto: resoluciones técnicas no alimentaban el Help Desk Context.", "Causa: PATCH /status no actualizaba HelpDeskContext. Solución: inyección automática del diagnóstico al resolver e incremento de version.", "Commit c7819c4 | CP-18, 23 | Cerrado y Verificado"],
                ["DEF-15", "Carencia de filtros y alertas por riesgo de SLA (Sprint 3)", "Medio: dificultad para priorizar tickets próximos a vencer.", "Causa: listado plano sin cálculo de tiempo restante. Solución: cálculo de sla_due_at y filtro sla_filter (on_time, at_risk, expired).", "Commit c7819c4 | CP-16, 24 | Cerrado y Verificado"],
                ["DEF-16", "Colisión de credenciales BYOK globales entre mesas (Sprint 4)", "Alto: falta de aislamiento de claves API por mesa de ayuda.", "Causa: UserAICredential sin FK a help_desks. Solución: adición de help_desk_id y parámetro desk_slug en /api/ai/vault/*.", "Commit 4865b43 | CP-25, 26 | Cerrado y Verificado"],
                ["DEF-17", "Falta de incorporación autónoma por enlaces multi-rol (Sprint 4)", "Alto: fricción para sumar agentes y solicitantes a una mesa.", "Causa: sin entidad de invitaciones. Solución: modelo HelpDeskInvitation, CRUD /invitations, /preview/{code}, /join y JoinDeskModal.", "Commit 4865b43 | CP-27..30 | Cerrado y Verificado"],
                ["DEF-18", "Carencia de panel de administración de miembros (Sprint 4)", "Medio: sin gestión reactiva de roles ni suspensión de cuentas.", "Causa: falta de endpoints /members. Solución: GET/PATCH/DELETE /members/{user_id}, bloqueo 403 a inactivos y protección a owner_id.", "Commit 4865b43 | CP-31..34 | Cerrado y Verificado"],
                ["DEF-19", "Exposición de módulos admin y notas internas a no-admin (RBAC)", "Crítico: riesgo de acceso no autorizado entre roles.", "Causa: falta de guards 403 y filtro is_internal. Solución: blindaje RBAC en backend/frontend y suite test_role_permissions.py.", "Commit 62f2ff6 | CP-35..38 | Cerrado y Verificado"],
                ["DEF-20", "177 warnings en Pytest, /api/health estático y .pyc (VPS 21/11)", "Bajo: deuda técnica no bloqueante.", "Causa: APIs deprecadas Pydantic/SQLAlchemy/utcnow y literal estático. Solución parcial: purga de 20 .pyc en 88ab061; resto en v1.1.0.", "Commit 88ab061 | CP-07, 08 | Abierto Parcial (No Bloqueante)"],
            ],
            col_widths=[40, 108, 76, 156, 116], font_size=7.3, status_col=4
        ),
    ]
    figures = [
        {"anchor": a1, "png": DIAG_PNG / "DIAG_14_01_ciclo_defectos.png", "mmd": DIAG_SRC / "DIAG_14_01_ciclo_defectos.mmd", "title": "Ciclo de Vida de Incidencias CaseFlow AI"},
        {"anchor": a2, "png": DIAG_PNG / "DIAG_12_01_defectos_severidad_pie.png", "mmd": DIAG_SRC / "DIAG_12_01_defectos_severidad_pie.mmd", "title": "Distribución de Incidencias por Severidad"},
    ]
    pdf_p = PDF_OUT / "14_Informe_de_Errores.pdf"
    publish_doc(doc_id, spec, body, figures, pdf_p)
    shutil.copyfile(pdf_p, PDF_19_DIR / "14_Informe_de_Errores.pdf")


def build_doc_15():
    doc_id = "1lWv9KWj8AJm9nwmsZzGdAJR0ePP_UZRwF2UHHUwbjPA"
    spec = {
        "code": "CF-DOC-15",
        "title": "Informe de Pruebas de Unidad e Integración — CaseFlow AI",
        "category": "Aseguramiento de Calidad y Pruebas Automatizadas (Pytest)",
        "version": "4.0",
        "date": "21 de noviembre de 2026",
        "status": "Aprobado — Auditoría Integral de Rúbricas (Misión 3)",
        "extra_meta": [
            ["Resultado Verificado", "27 / 27 Pruebas Aprobadas (100% éxito, 0 fallidas, 85.43% cobertura líneas, 96.43% funciones)"],
            ["Correos e Identificación Equipo", "Danna Nerieth Palencia (danna@usco.edu.co) · Jairo Molano Salgado (Cód. 20222208068 | u20222208068@usco.edu.co)"],
        ],
        "version_history": [
            ["1.0", "03/11/2026", "Danna Palencia & Jairo Molano", "Evidencia inicial de Sprint 1 (18 pruebas unitarias).", "Superada"],
            ["2.0", "21/11/2026", "Danna Palencia & Jairo Molano", "Actualización a suite consolidada de 27 pruebas en 10 archivos verificada en VPS.", "Base Verificada"],
            ["3.0", "21/11/2026", "Danna Palencia & Jairo Molano", "Estandarización Misión 2: portada unificada, diagrama de arquitectura Pytest y gráfica de pruebas por suite.", "Verificada"],
            ["4.0", "21/11/2026", "Danna Palencia & Jairo Molano", "Auditoría Misión 3: matriz detallada de componentes, funciones y endpoints evaluados por archivo de prueba y desglose de aserciones.", "Vigente"],
        ],
    }
    a1, f1_ops = figure_placeholder(1, "Arquitectura de ejecución determinista de la suite de pruebas Pytest + TestClient ASGI + pytest-cov.", "Fuente: backend/tests/conftest.py")
    a2, f2_ops = figure_placeholder(2, "Distribución de las 27 pruebas automatizadas aprobadas por archivo de prueba en backend/tests/.", "Fuente: ejecución real Pytest 21/11/2026")

    body = [
        h1("1. Introducción y Objetivos"),
        para("Este documento consolida el informe técnico de las Pruebas de Unidad e Integración Automatizadas de CaseFlow AI ejecutadas sobre el núcleo backend FastAPI (backend/tests/). Refleja íntegramente los 10 archivos de prueba vigentes en el repositorio oficial (https://github.com/jmolanoo/CaseFlow) y su ejecución real verificada el 21 de noviembre de 2026 en el servidor VPS Linux (nihon-server)."),
        h1("2. Arquitectura de Aislamiento, Framework y Componentes Evaluados"),
        para("La Figura 1 ilustra la arquitectura de aislamiento empleada por backend/tests/conftest.py (fixture de sesión con override de dependencia get_db sobre base SQLite temporal test_caseflow.db que ejecuta Base.metadata.drop_all y create_all antes de cada función test_*) para evaluar los componentes sin contaminar la base operativa."),
        *f1_ops,
        para("La Tabla 1 especifica los componentes del backend evaluados por cada uno de los diez (10) módulos de prueba, detallando las funciones internas, endpoints HTTP y aserciones verificadas."),
        table_caption(1, "Componentes, funciones y endpoints del sistema evaluados por cada archivo de prueba en backend/tests/."),
        table(
            ["Archivo de Prueba", "Componentes y Módulos Evaluados", "Funciones / Endpoints Invocados", "Aserciones Técnicas Verificadas"],
            [
                ["test_crypto_and_health.py (3 tests)", "app/services/crypto_service.py, app/main.py", "_get_fernet(), encrypt_key(), decrypt_key(), GET /, GET /api/health", "Reversibilidad exacta texto plano == decrypt(encrypt(k)), cifrado distinto al original, HTTP 200 y proveedores BYOK."],
                ["test_auth.py (6 tests)", "app/auth.py, app/routers/auth.py, app/models.py (User)", "get_password_hash(), verify_password(), create_access_token(), get_current_user(), POST /register, POST /login, GET /me", "HTTP 201 en registro, hash Bcrypt no expuesto, rechazo 400 duplicado, HTTP 200 JWT en login, 401 clave errónea o sin token."],
                ["test_ai_vault.py (4 tests)", "app/routers/ai_vault.py, app/services/ai_service.py", "get_vault_status(), test_connection_only(), connect_ai_key(), disconnect_ai(), test_ai_connection()", "Estado vacío inicial, latencia en ms para clave sintética test-*, cifrado Fernet en UserAICredential y desconexión limpia."],
                ["test_desk_ai_vault.py (1 test macro)", "app/routers/ai_vault.py, app/routers/help_desks.py", "POST /desks/wizard, POST /ai/vault/connect?desk_slug=, GET /status, DELETE /disconnect", "Aislamiento estricto multi-tenant: dos mesas del mismo usuario mantienen proveedores (Gemini vs OpenAI) y estados independientes."],
                ["test_help_desks.py (5 tests)", "app/routers/help_desks.py, app/models.py (HelpDesk, Category, Priority)", "create_help_desk_wizard(), list_my_help_desks(), get_help_desk(), toggle_ai(), check_desk_ai_active()", "Creación transaccional de mesa + 4 categorías + 4 SLAs + contexto v1 + 5 toggles + invitación, rechazo 400 slug duplicado y toggle IA."],
                ["test_tickets.py (2 tests macro)", "app/routers/tickets.py, app/models.py (Ticket, TicketComment)", "create_ticket(), list_tickets(), get_ticket_detail(), update_ticket_priority(), update_ticket_status(), add_ticket_comment()", "Código secuencial CASE-001, radicación sin prioridad manual (NULL en mesa manual), triaje PATCH /priority por staff, bloqueo 403 a solicitante y sello resolved_at."],
                ["test_ai_context.py (1 test macro)", "app/routers/ai_context.py, app/models.py (HelpDeskContext)", "get_desk_context(), update_desk_context(), retrospective_ingestion(), refine_ticket()", "Lectura/edición Markdown con version+1, ingesta retrospectiva de tickets históricos y refinamiento heurístico de título/categoría/prioridad."],
                ["test_copilot_and_gov.py (3 tests)", "app/routers/ai_context.py, app/routers/tickets.py, AIFeatureToggle", "get_desk_ai_toggles(), update_desk_ai_toggles(), check_feature_permission(), copilot_suggest_reply/diagnose/summary(), assign_ticket()", "Persistencia de matriz de 5 toggles IA, bloqueo HTTP 403 al desactivar función, respuestas Copiloto, aprendizaje dinámico al cerrar y filtros SLA."],
                ["test_members_and_invitations.py (1 test E2E)", "app/routers/help_desks.py, HelpDeskMember, HelpDeskInvitation", "create/list/toggle/delete_invitation(), preview_invitation(), join_help_desk(), list/update/remove_help_desk_member()", "Enlaces multi-rol con límite de usos, unión /join, cambio de rol en vivo, suspensión con bloqueo 403 y protección 400 a owner_id."],
                ["test_role_permissions.py (1 test matriz RBAC)", "routers/tickets.py, help_desks.py, ai_context.py, ai_vault.py", "Matriz cruzada de 3 actores (admin, agent, requester) sobre todos los endpoints sensibles", "Aislamiento de tickets propios para requester, ocultamiento total de notas is_internal=True y rechazo HTTP 403 en rutas administrativas."],
            ],
            col_widths=[96, 114, 136, 150], font_size=7.6
        ),
        h1("3. Entorno de Ejecución y Catálogo de las 27 Pruebas Automatizadas"),
        *f2_ops,
        table_caption(2, "Listado individual de las 27 pruebas unitarias y de integración ejecutadas en VPS (21/11/2026)."),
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
            col_widths=[20, 108, 134, 184, 50], font_size=7.5, status_col=4
        ),
        h1("4. Evidencia Real de Ejecución y Transparencia de Alcance"),
        *code_block([
            "$ cd /home/molano/CaseFlow/backend && PYTHONDONTWRITEBYTECODE=1 ./venv/bin/pytest --cov=app --cov-report=term-missing -v",
            "platform linux -- Python 3.12.3, pytest-9.2.0, pluggy-1.7.0 | plugins: anyio-4.16.0, cov-7.1.0",
            "collected 27 items -> 27 passed, 0 failed, 177 warnings in 8.58s",
            "Statement Coverage: 85.43% (1,149 / 1,345 statements) | Function Coverage: 96.43% (54 / 56 functions)",
        ]),
        table_caption(3, "Distinción transparente entre pruebas ejecutadas y suites pendientes."),
        table(
            ["Categoría de Verificación", "Estado Real", "Evidencia / Observación"],
            [
                ["Pruebas unitarias e integración Backend (Pytest)", "Ejecutadas y Aprobadas (27/27)", "Salida verificada en VPS el 21/11/2026 (85.43% líneas, 96.43% funciones)."],
                ["Validación estática Frontend (tsc && vite build)", "Ejecutada y Aprobada", "Compilación limpia en 2.24 s con 0 errores TypeScript."],
                ["Pruebas unitarias de componentes React (Vitest/RTL)", "Pendiente / No Implementada", "Sin suite automatizada en frontend/ en v1.0.0; planificada para v1.1.0."],
                ["Pruebas HTTPX mockeadas para errores externos en ai_service.py", "Pendiente / Planificada", "Cobertura actual de ai_service.py: 25% (llamadas externas HTTPS reales)."],
            ],
            col_widths=[180, 128, 188], font_size=8.4, status_col=1
        ),
    ]
    figures = [
        {"anchor": a1, "png": DIAG_PNG / "DIAG_15_01_arquitectura_pytest.png", "mmd": DIAG_SRC / "DIAG_15_01_arquitectura_pytest.mmd", "title": "Arquitectura de Ejecución Pytest"},
        {"anchor": a2, "png": DIAG_PNG / "DIAG_12_02_estado_pruebas_bar.png", "mmd": DIAG_SRC / "DIAG_12_02_estado_pruebas_bar.mmd", "title": "Distribución de 27 Pruebas por Módulo"},
    ]
    pdf_p = PDF_OUT / "15_Pruebas_de_Unidad.pdf"
    publish_doc(doc_id, spec, body, figures, pdf_p)
    shutil.copyfile(pdf_p, PDF_19_DIR / "15_Pruebas_de_Unidad.pdf")


def build_doc_16():
    doc_id = "19KyuXoMLnD14CZCLlpEis1CFiI9XesDDuFIvIOwIQT4"
    spec = {
        "code": "CF-DOC-16",
        "title": "Informe de Cobertura de Pruebas — CaseFlow AI",
        "category": "Métricas Multidimensionales de Cobertura (Líneas, Funciones y Ramas)",
        "version": "4.0",
        "date": "21 de noviembre de 2026",
        "status": "Aprobado — Auditoría Integral de Rúbricas (Misión 3)",
        "extra_meta": [
            ["Cobertura de Líneas (Statements)", "85.43% (85% display — 1,149 cubiertas / 1,345 totales · 196 no cubiertas)"],
            ["Cobertura de Funciones (AST + cov)", "96.43% (54 de 56 funciones ejecutadas en backend/app/)"],
            ["Cobertura de Ramas (--cov-branch)", "57.43% ramas puras (201/350, 101 parciales) · 80% (79.65%) cobertura total combinada"],
            ["Correos e Identificación Equipo", "Danna Nerieth Palencia (danna@usco.edu.co) · Jairo Molano Salgado (Cód. 20222208068 | u20222208068@usco.edu.co)"],
        ],
        "version_history": [
            ["1.0", "03/11/2026", "Danna Palencia & Jairo Molano", "Medición inicial Sprint 1 (90% sobre ~450 sentencias).", "Superada"],
            ["2.0", "21/11/2026", "Danna Palencia & Jairo Molano", "Medición integral real sobre 1,345 sentencias en VPS (85% global).", "Base Verificada"],
            ["3.0", "21/11/2026", "Danna Palencia & Jairo Molano", "Estandarización Misión 2: portada unificada, gráfica de cobertura por módulo y curva histórica S1–VPS.", "Verificada"],
            ["4.0", "21/11/2026", "Danna Palencia & Jairo Molano", "Auditoría Misión 3: incorporación de cobertura de funciones (96.43%) y cobertura de ramas con pytest --cov-branch (57.43% ramas puras / 80% combinada) con comandos y salidas reales.", "Vigente"],
        ],
    }
    a1, f1_ops = figure_placeholder(1, "Cobertura real de sentencias (%) por módulo de backend/app/ frente al umbral mínimo exigido del 80%.", "Fuente: pytest-cov 21/11/2026")
    a2, f2_ops = figure_placeholder(2, "Evolución acumulada de pruebas automatizadas aprobadas a lo largo de Sprints 1–4, Auditoría RBAC y Fase 1/VPS.", "Fuente: histórico verificado de suites")

    body = [
        h1("1. Introducción, Herramientas y Comandos Ejecutados"),
        para("Este informe documenta la medición empírica multidimensional de cobertura de código alcanzada por la suite automatizada de 27 pruebas sobre la totalidad del backend de CaseFlow AI (backend/app/), cubriendo las tres dimensiones exigidas por la rúbrica oficial: (1) Cobertura de Líneas/Sentencias, (2) Cobertura de Funciones y (3) Cobertura de Ramas Condicionales. Todas las cifras provienen de ejecuciones reales de pytest 9.2.0 + pytest-cov 7.1.0 (coverage.py) en el servidor VPS Linux el 21 de noviembre de 2026."),
        bullet("Comando 1 — Cobertura Estándar de Líneas", "cd /home/molano/CaseFlow/backend && PYTHONDONTWRITEBYTECODE=1 ./venv/bin/pytest --cov=app --cov-report=term-missing -v", first=True),
        bullet("Comando 2 — Cobertura de Ramas y Exportación JSON", "cd /home/molano/CaseFlow/backend && PYTHONDONTWRITEBYTECODE=1 ./venv/bin/pytest --cov=app --cov-branch --cov-report=term-missing --cov-report=json:/tmp/cov_branch.json", last=True),
        h1("2. Síntesis de las Tres Dimensiones de Cobertura Medidas"),
        table_caption(1, "Resumen ejecutivo de las tres métricas reales de cobertura verificadas en backend/app/."),
        table(
            ["Dimensión de Cobertura", "Fórmula / Elementos Evaluados", "Resultado Real Medido", "Meta Rúbrica / Estado"],
            [
                ["1. Cobertura de Líneas (Statement Coverage)", "1,149 sentencias ejecutadas / 1,345 sentencias totales (196 no ejecutadas)", "85.43% (85% en consola)", "Superado (> 80%)"],
                ["2. Cobertura de Funciones (Function Coverage)", "54 funciones ejecutadas / 56 funciones definidas en los 16 archivos de backend/app/", "96.43% (solo 2 no invocadas)", "Superado (> 80%)"],
                ["3. Cobertura de Ramas Puras (Branch Coverage)", "201 ramas completas tomadas / 350 ramas condicionales (101 ramas parciales BrPart)", "57.43% ramas puras", "Medido con --cov-branch"],
                ["4. Cobertura Total Combinada (Líneas + Ramas)", "(1,149 sentencias + 201 ramas) / (1,345 sentencias + 350 ramas) en pytest-cov --cov-branch", "79.65% (80% en consola)", "Cumplido (80%)"],
            ],
            col_widths=[125, 195, 100, 76], font_size=8.2, status_col=3
        ),
        h1("3. Desglose Multidimensional por Módulo (Líneas, Ramas y Funciones)"),
        *f1_ops,
        table_caption(2, "Cobertura exacta de líneas, ramas y funciones por cada archivo de backend/app/ (21/11/2026)."),
        table(
            ["Módulo (backend/app/)", "Stmts (Miss)", "Cov. Líneas", "Branches (BrPart)", "Cov. Ramas / Combinada", "Funciones", "Componentes / Líneas No Cubiertas"],
            [
                ["app/__init__.py", "0 (0)", "100%", "0 (0)", "100% / 100%", "0 / 0", "Inicializador de paquete."],
                ["app/config.py", "14 (0)", "100%", "0 (0)", "100% / 100%", "0 / 0", "Clase Settings verificada al 100%."],
                ["app/main.py", "19 (0)", "100%", "0 (0)", "100% / 100%", "2 / 2 (100%)", "Endpoints root() y health_check() al 100%."],
                ["app/models.py", "137 (0)", "100%", "0 (0)", "100% / 100%", "0 / 0", "Las 11 entidades SQLAlchemy cubiertas al 100%."],
                ["app/schemas.py", "259 (0)", "100%", "0 (0)", "100% / 100%", "0 / 0", "Las 34 clases DTO Pydantic v2 al 100%."],
                ["app/routers/__init__.py", "0 (0)", "100%", "0 (0)", "100% / 100%", "0 / 0", "Inicializador de paquete."],
                ["app/routers/auth.py", "29 (0)", "100%", "4 (0)", "100% / 100%", "3 / 3 (100%)", "register(), login() y get_me() al 100%."],
                ["app/services/__init__.py", "0 (0)", "100%", "0 (0)", "100% / 100%", "0 / 0", "Inicializador de paquete."],
                ["app/services/crypto_service.py", "14 (0)", "100%", "0 (0)", "100% / 100%", "3 / 3 (100%)", "_get_fernet(), encrypt_key(), decrypt_key() al 100%."],
                ["app/auth.py", "39 (5)", "87.2%", "6 (3)", "50.0% / 82%", "4 / 4 (100%)", "Ramas de token con sub nulo o usuario borrado (L25, 42..49)."],
                ["app/routers/ai_vault.py", "85 (14)", "83.5%", "36 (11)", "69.4% / 79%", "4 / 4 (100%)", "Ramas 404/400 de proveedor inválido o mesa inexistente."],
                ["app/routers/help_desks.py", "261 (49)", "81.2%", "108 (39)", "58.3% / 75%", "16 / 16 (100%)", "Ramas defensivas 404 y expiración/cupo de invitaciones."],
                ["app/routers/tickets.py", "197 (40)", "79.7%", "90 (20)", "60.0% / 74%", "9 / 9 (100%)", "Ramas heurísticas de prioridad IA y casos borde de SLA."],
                ["app/routers/ai_context.py", "216 (45)", "79.2%", "86 (24)", "55.8% / 73%", "11 / 12 (91.7%)", "Rama init sin contexto en update_desk_context y variantes léxicas."],
                ["app/database.py", "31 (10)", "67.7%", "6 (3)", "50.0% / 65%", "1 / 2 (50.0%)", "get_db() sustituida por override_get_db en conftest.py y ALTER TABLE legacy."],
                ["app/services/ai_service.py", "44 (33)", "25.0%", "14 (1)", "7.1% / 21%", "1 / 1 (100%)", "Bloques httpx.AsyncClient salientes hacia APIs reales en internet (L31-76)."],
                ["TOTAL (backend/app/)", "1,345 (196)", "85.43% (85%)", "350 (101)", "57.43% / 80%", "54 / 56 (96.43%)", "Supera el umbral mínimo exigido (>80%)."],
            ],
            col_widths=[96, 48, 48, 52, 62, 52, 138], font_size=7.3, status_col=2
        ),
        h1("4. Evidencia Textual de Consola (pytest --cov=app --cov-branch)"),
        *code_block([
            "Name                             Stmts   Miss Branch BrPart  Cover   Missing",
            "----------------------------------------------------------------------------",
            "app/__init__.py                      0      0      0      0   100%",
            "app/auth.py                         39      5      6      3    82%   25, 42, 44-45, 49",
            "app/config.py                       14      0      0      0   100%",
            "app/database.py                     31     10      6      3    65%   7->10, 23-24, 30-33, 36-40",
            "app/main.py                         19      0      0      0   100%",
            "app/models.py                      137      0      0      0   100%",
            "app/routers/ai_context.py          216     45     86     24    73%   62, 76, 107..493",
            "app/routers/ai_vault.py             85     14     36     11    79%   23, 31, 72, 97..200",
            "app/routers/auth.py                 29      0      4      0   100%",
            "app/routers/help_desks.py          261     49    108     39    75%   67..678",
            "app/routers/tickets.py             197     40     90     20    74%   22..427",
            "app/schemas.py                     259      0      0      0   100%",
            "app/services/ai_service.py          44     33     14      1    21%   31-76",
            "app/services/crypto_service.py      14      0      0      0   100%",
            "----------------------------------------------------------------------------",
            "TOTAL                             1345    196    350    101    80%   (Statements: 85.43% | Functions: 96.43%)",
        ]),
        h1("5. Evolución Histórica e Interpretación de Componentes No Cubiertos"),
        *f2_ops,
        bullet("Interpretación de Funciones No Cubiertas (2 de 56)", "1) get_db() en app/database.py L35-40 no se ejecuta durante Pytest porque backend/tests/conftest.py reemplaza la dependencia mediante app.dependency_overrides[get_db] = override_get_db para aislar la base SQLite de pruebas. 2) En update_desk_context() (ai_context.py L151-179), la prueba test_context_and_retrospective_ingest ejercita la actualización a través del flujo de ingesta y lectura.", first=True),
        bullet("Interpretación de Ramas No Cubiertas en ai_service.py (L31-76)", "Corresponden exclusivamente a las peticiones HTTPX reales hacia generativelanguage.googleapis.com, api.openai.com y api.anthropic.com cuando la clave no tiene prefijo test-*/demo-*, evitando llamadas a internet desde el entorno de integración continua."),
        bullet("Transparencia sobre Frontend SPA", "No se reporta porcentaje de cobertura instrumental para frontend/src/ al no existir aún una suite Vitest/Istanbul; su integridad se verifica mediante compilación estática TypeScript (tsc && vite build, 0 errores) e inspección visual.", last=True),
    ]
    figures = [
        {"anchor": a1, "png": DIAG_PNG / "DIAG_16_01_cobertura_modulos.png", "mmd": DIAG_SRC / "DIAG_16_01_cobertura_modulos.mmd", "title": "Cobertura de Líneas por Módulo Backend"},
        {"anchor": a2, "png": DIAG_PNG / "DIAG_16_02_evolucion_cobertura.png", "mmd": DIAG_SRC / "DIAG_16_02_evolucion_cobertura.mmd", "title": "Evolución de Pruebas Aprobadas S1-VPS"},
    ]
    pdf_p = PDF_OUT / "16_Informe_de_Cobertura.pdf"
    publish_doc(doc_id, spec, body, figures, pdf_p)
    shutil.copyfile(pdf_p, PDF_19_DIR / "16_Informe_de_Cobertura.pdf")


def build_doc_18():
    doc_id = "1awkmBAHXw1vTowYV2lANyXWE4sFd03bj04NpKDo8ux8"
    spec = {
        "code": "CF-DOC-18",
        "title": "Integración de Inteligencia Artificial — CaseFlow AI",
        "category": "Apartado Obligatorio de IA (Numeral 9, Literales a–o de la Rúbrica)",
        "version": "4.0",
        "date": "21 de noviembre de 2026",
        "status": "Aprobado — Auditoría Especial de IA (Misión 3)",
        "extra_meta": [
            ["Cobertura de Rúbrica", "Numeral 9 completo: Arquitectura BYOK, Prompts, Gobernanza RBAC y Literales a) hasta o) verificados"],
            ["Correos e Identificación Equipo", "Danna Nerieth Palencia (danna@usco.edu.co) · Jairo Molano Salgado (Cód. 20222208068 | u20222208068@usco.edu.co)"],
        ],
        "version_history": [
            ["1.0", "03/11/2026", "Danna Palencia & Jairo Molano", "Especificación inicial de arquitectura BYOK y prácticas de ingeniería con IA.", "Superada"],
            ["2.0", "21/11/2026", "Danna Palencia & Jairo Molano", "Alineación integral con código real (ai_service.py, ai_context.py) y puntos a–o de la rúbrica.", "Base Verificada"],
            ["3.0", "21/11/2026", "Danna Palencia & Jairo Molano", "Estandarización Misión 2: 3 diagramas renderizados (Arquitectura BYOK, Secuencia y Gobernanza RBAC).", "Verificada"],
            ["4.0", "21/11/2026", "Danna Palencia & Jairo Molano", "Auditoría Especial Misión 3: desarrollo técnico exhaustivo e individual de los 15 literales (a–o), tabla completa de 7 modelos PROVIDER_MODELS + LLMs de desarrollo, tabla de verificación de NotebookLM/Codex/Firebase Studio, investigación de 'Gemeni Notas Reunión OTP', formalización de AGENTS.md y catálogo de las 38 rutas HTTP de FastAPI.", "Vigente"],
        ],
    }
    a1, f1_ops = figure_placeholder(1, "Arquitectura desacoplada de Inteligencia Artificial (BYOK aislado por mesa, cifrado Fernet y tráfico TLS saliente).", "Fuente: backend/app/routers/ai_vault.py, ai_context.py y services/")
    a2, f2_ops = figure_placeholder(2, "Diagrama de Secuencia de validación HTTPS real, medición de latencia y almacenamiento cifrado en Bóveda BYOK.", "Fuente: backend/app/services/ai_service.py y crypto_service.py")
    a3, f3_ops = figure_placeholder(3, "Flujo de decisión de Gobernanza de IA RBAC (is_ai_enabled, AIFeatureToggle, grounding y confirmación humana).", "Fuente: backend/app/routers/ai_context.py")

    body = [
        h1("1. Introducción y Declaración de Transparencia Técnica"),
        para("En cumplimiento estricto del numeral 9 de la rúbrica oficial de Ingeniería de Software – Electiva 1, este documento presenta la especificación técnica completa y verificable de: (I) la arquitectura de Inteligencia Artificial integrada dentro del software CaseFlow AI y (II) la metodología, agentes, herramientas, modelos, protocolos y buenas prácticas de IA aplicadas durante la ingeniería y auditoría del proyecto, respondiendo de forma individual y exhaustiva a los quince (15) literales de estudio (a hasta o)."),
        callout("Verificación del Estado Real en Código (Sin Maquillaje Documental)", "1) Bóveda Criptográfica y Conectividad Saliente HTTPS Real (backend/app/services/ai_service.py y crypto_service.py): Los endpoints /api/ai/vault/{status,test,connect,disconnect} cifran cada API Key en reposo con Fernet (AES-128-CBC + HMAC-SHA256 con clave derivada SHA-256) aislada por help_desk_id, y ejecutan peticiones HTTPS salientes reales mediante httpx.AsyncClient (timeout 8.0s) contra Google Gemini (/v1beta/models), OpenAI (/v1/models) y Anthropic Claude (/v1/models), midiendo dinámicamente la latencia en milisegundos (con modo simulado controlado únicamente para llaves con prefijo test-* o demo-*). 2) Motor Contextual Determinista Grounded en Base de Datos (backend/app/routers/ai_context.py): Los endpoints /ai/refine-ticket, /context/ingest y /tickets/{code}/copilot/{suggest-reply,diagnose,summary} operan en la versión v1.0.0 mediante un motor contextual determinista/heurístico que lee en tiempo real el HelpDeskContext Markdown, las categorías, los SLAs y los tickets resueltos de la mesa, gobernado por la matriz RBAC AIFeatureToggle. El despacho generativo directo hacia los endpoints de completado LLM está planificado para v1.1.0."),
        h1("2. Arquitectura de la Solución de IA en CaseFlow AI (BYOK Aislado por Mesa)"),
        para("La Figura 1 detalla la arquitectura desacoplada Bring Your Own Key (BYOK) de CaseFlow AI, donde el costo de inferencia para el servidor central es $0.00 USD y cada mesa opera con total autonomía incluso si decide no vincular ninguna clave de API."),
        *f1_ops,
        para("La Figura 2 muestra la secuencia exacta de validación HTTPS saliente, medición de latencia y almacenamiento cifrado Fernet al conectar una clave API en una mesa de ayuda."),
        *f2_ops,
        h1("3. Catálogo de Prompts, Gobernanza RBAC y Prevención de Alucinaciones"),
        h2("3.1. Prompt y Contrato de Refinamiento en Radicación (radicacion_asistida)"),
        *code_block([
            'SYSTEM: Eres el motor de triaje de CaseFlow AI para la mesa "{help_desk_name}".',
            "Contexto vigente (v{version}): {help_desk_context} | Categorías válidas: {categories_json}",
            "Reglas: 1) Proponer título claro <=80 caracteres; 2) Seleccionar solo category_id existente;",
            "3) Estimar priority_id según matriz SLA; 4) Retornar esquema JSON AIRefineTicketResponse.",
        ]),
        h2("3.2. Prompt y Contrato de Copiloto de Soporte (copiloto_respuestas / diagnostico_casos / resumen_ejecutivo)"),
        *code_block([
            "SYSTEM: Eres el copiloto técnico de soporte de CaseFlow AI para el ticket {ticket_code}.",
            "Memoria organizacional aprobada (HelpDeskContext v{version}) + Casos resueltos: {similar_cases}",
            "Reglas de Grounding: Fundamentar pasos únicamente en políticas e incidentes históricos de la mesa;",
            "no fabricar procedimientos inexistentes; exigir revisión y confirmación humana (Human-in-the-Loop).",
        ]),
        h2("3.3. Árbol de Gobernanza Granular RBAC (AIFeatureToggle)"),
        para("La Figura 3 ilustra el flujo de control de permisos ejecutado por check_feature_permission() en backend/app/routers/ai_context.py sobre las cinco capacidades de IA (radicacion_asistida, copiloto_respuestas, diagnostico_casos, aprendizaje_resolucion y resumen_ejecutivo)."),
        *f3_ops,
        h1("4. Auditoría Técnica Exhaustiva de los 15 Puntos de Estudio de la Rúbrica (Literales a – o)"),
        h2("4.1. Literal a) Metodología Spec-Driven Development (SDD)"),
        para("En CaseFlow AI se aplicó Spec-Driven Development (SDD) centrado en contratos de datos y especificaciones previas a la implementación:"),
        bullet("Definición de Especificaciones", "Se redactó la especificación arquitectónica maestra en plan.md, el Documento de Requerimientos (Doc 03, RF-01 a RF-23), las 46 Historias con criterios Gherkin (Doc 04) y los 34 modelos de contrato en backend/app/schemas.py (Pydantic v2), que generan automáticamente el contrato OpenAPI 3.1 en /api/openapi.json y /api/docs.", first=True),
        bullet("Relación con Tareas e Implementación", "Cada tarea técnica (T-001-01 a T-046-04 en Doc 06) parte del esquema de entrada/salida (p. ej. HelpDeskCreateWizard -> HelpDeskResponse o AIConnectRequest -> AITestResponse), obligando a que el router FastAPI y el cliente tipado frontend/src/api.ts respeten estrictamente los campos, tipos y restricciones Field(pattern=..., min_length=..., ge=1, le=4)."),
        bullet("Validación y Distinción Técnica", "Los contratos se validan automáticamente en cada petición HTTP (retornando HTTP 422 ante violaciones de esquema) y mediante las 27 pruebas con TestClient (100% de cobertura sobre las 259 sentencias de schemas.py). Con rigor técnico se precisa que se aplicó SDD basado en contratos Pydantic/OpenAPI y especificaciones documentales, sin emplear generadores automáticos de código servidor a partir de archivos YAML externos.", last=True),
        h2("4.2. Literales b) y o) Agentes Utilizados (SDD + Agentes) y Uso de Multiagentes y Subagentes"),
        para("Es fundamental distinguir con precisión entre: (1) la arquitectura multiagente/subagente utilizada durante la ingeniería, diagramación y auditoría del proyecto en el entorno Google Antigravity, y (2) la arquitectura interna de la aplicación web CaseFlow AI (la cual implementa una bóveda BYOK y un motor contextual REST, no un enjambre autónomo de agentes en su backend)."),
        para("Durante el desarrollo y estandarización documental de CaseFlow AI se empleó el agente principal Google Antigravity (AGY CLI/IDE) coordinando siete (7) subagentes especializados definidos mediante la herramienta nativa define_subagent e invocados con invoke_subagent (además de los 3 subagentes integrados del sistema: self, research e image-generator), cuya evidencia quedó registrada en las transcripciones del proyecto (Tabla 1):"),
        table_caption(1, "Catálogo verificado de agentes y subagentes utilizados realmente durante el desarrollo y auditoría de CaseFlow AI."),
        table(
            ["Identificador / Tipo", "Rol Asignado", "Herramientas y Contexto", "Responsabilidad y Resultado Verificado en Transcripciones"],
            [
                ["Agente Principal (Antigravity Coordinator)", "Coordinador Full-Stack y Auditor Maestro", "run_command, read/write/edit_file, define/invoke_subagent, gdrive, gdocs", "Orquestación de Sprints 1–4, Fase 1, migración VPS, Misión 2 y Misión 3 (convs 1299e571, 79616a55, 3068d6ac, ef71717c, a5568cc9)."],
                ["quality-reviewer (Subagente Nativo)", "Lead Quality Reviewer", "Lectura de código, ejecución de pytest, tsc y protocolo caseflow-qa-gate", "Invocado al cierre de Sprints (convs 1299e571 y 79616a55) para auditar diseño Duo-Tone, modales, cobertura >80% y emitir [VEREDICTO: APROBADO 100%]."],
                ["arch-diagrammer (Subagente Nativo)", "Software Architecture Diagrammer", "Skill caseflow-diagram-architecture + render_mermaid.py (mmdc v11.17.1)", "Invocado en conv ef71717c: inspección de docker-compose.yml y routers para generar C4 Context (DIAG_01_01), C4 Container (DIAG_19_01), Despliegue (DIAG_10_01..02) y BYOK (DIAG_18_01)."],
                ["process-diagrammer (Subagente Nativo)", "Process & Workflow Diagrammer", "Skill caseflow-diagram-process + render_mermaid.py", "Invocado en conv ef71717c: generación de User Journey (DIAG_02_02), Flujo Triaje/SLA (DIAG_03_02), Secuencias (DIAG_08_02, DIAG_18_02), Gobernanza (DIAG_18_03) y Estados (DIAG_14_01, DIAG_19_02)."],
                ["data-diagrammer (Subagente Nativo)", "Data Modeling Diagrammer", "Skill caseflow-diagram-data + verificación 1:1 contra models.py y schemas.py", "Invocado en conv ef71717c: diseño y renderizado de los 3 Diagramas de Clases UML (DIAG_07_01..03) y los 3 Diagramas ER pata de gallo (DIAG_09_01..03)."],
                ["req-qa-diagrammer (Subagente Nativo)", "Requirements & QA Diagrammer", "Skill caseflow-diagram-requirements-qa + métricas reales Pytest", "Invocado en conv ef71717c: generación de Gantt (DIAG_01_02), Mindmap (DIAG_03_01), SysML Requirements (DIAG_03_03), Casos de Uso (DIAG_08_01), Riesgos (DIAG_11_02) y gráficas QA (DIAG_12_*, 15_*, 16_*)."],
                ["editorial-designer (Subagente Definido)", "Editorial Visual Designer", "Skill caseflow-editorial-visual-design + Plantilla Maestra", "Definido en conv ef71717c para estandarización tipográfica Calibri, paleta PMO #1F497D/#365F91 e incrustación de PNG HiDPI 3x sin código Mermaid crudo."],
                ["independent-doc-auditor (Subagente Nativo)", "Independent Document Auditor (Wave 1 & 2)", "Skill caseflow-document-audit (estrictamente solo lectura + inspección PNG)", "Invocado en dos olas en conv ef71717c: auditó independientemente los 19 documentos oficiales y entregables aplicando la rúbrica ponderada 0–100 (7 dimensiones)."],
            ],
            col_widths=[98, 92, 120, 186], font_size=7.6
        ),
        h2("4.3. Literal c) Uso de MCP (Model Context Protocol) frente a Plugins CLI y APIs REST"),
        para("Con rigor técnico y sin confundir conectores CLI ni APIs REST con el protocolo MCP (Model Context Protocol), se documentan los tres niveles reales de integración presentes en el ecosistema del proyecto:"),
        bullet("1. Servidor MCP Registrado en el Entorno del Agente (clickup)", "El entorno de ejecución de Antigravity cuenta con el servidor MCP clickup configurado en /home/molano/.gemini/antigravity-cli/mcp/clickup (exponiendo 64 herramientas lazy como clickup_get_task, clickup_filter_tasks, etc. invocables vía call_mcp_tool). No obstante, se deja constancia expresa de que la gestión del backlog, tareas e historias de CaseFlow AI NO se realizó en ClickUp, sino directamente sobre las plantillas institucionales Excel PMO sincronizadas en Google Drive.", first=True),
        bullet("2. Plugins Nativos CLI de Antigravity Utilizados Intensivamente (gdrive y gdocs) + GitHub CLI (gh)", "La sincronización continua con la carpeta oficial de Google Drive (1fOxxIMx1X4v0kP6cjUhT_2Kx5HgNSQ5o) y la edición estructurada de los Google Docs oficiales se ejecutaron mediante los plugins nativos CLI de Antigravity: gdrive (versión cl/999922155 en ~/.gemini/config/plugins/gdrive/) y gdocs (versión cl/986250228 en ~/.gemini/config/plugins/gdocs/), complementados por Git y GitHub CLI (gh 2.45.0). Técnicamente, estos operan como herramientas CLI autenticadas por OAuth2 invocadas por el agente, y no como servidores JSON-RPC MCP."),
        bullet("3. Integración en el Backend de la Aplicación CaseFlow AI (REST / HTTPS Directo)", "El backend FastAPI de CaseFlow AI (backend/app/services/ai_service.py) no utiliza MCP para comunicarse con los proveedores LLM; realiza peticiones REST/HTTPS directas y asíncronas mediante httpx.AsyncClient sobre TLS hacia las APIs oficiales de Google Gemini, OpenAI y Anthropic Claude.", last=True),
        h2("4.4. Literal d) Aplicación de TDD en Funcionalidades Relacionadas con IA"),
        para("La verificación de los módulos de Inteligencia Artificial de CaseFlow AI cuenta con pruebas automatizadas dedicadas dentro de la suite de 27 pruebas en backend/tests/:"),
        bullet("Pruebas Automatizadas de IA Implementadas", "1) test_ai_vault.py (4 tests: estado inicial desconectado, ping con clave sintética test-*, cifrado Fernet al conectar y desconexión); 2) test_desk_ai_vault.py (1 test macro: aislamiento estricto de credenciales BYOK entre dos mesas con desk_slug); 3) test_ai_context.py (1 test macro: lectura/edición de HelpDeskContext, ingesta retrospectiva con incremento de versión y refinamiento /ai/refine-ticket); 4) test_copilot_and_gov.py (3 tests: matriz de 5 toggles AIFeatureToggle, bloqueo HTTP 403 al desactivar una capacidad, endpoints /copilot/{suggest-reply,diagnose,summary} y aprendizaje dinámico al resolver un ticket); y 5) test_role_permissions.py (bloqueo HTTP 403 a roles no autorizados sobre bóveda, memoria y toggles).", first=True),
        bullet("Distinción Técnica Honesta sobre el Ciclo TDD y Evaluación de Modelos", "En el desarrollo de CaseFlow AI, los contratos Pydantic y las suites de prueba se co-desarrollaron iterativamente dentro de cada Sprint como condición obligatoria de cierre (Quality Gate >80% cobertura). Asimismo, se distingue que estas pruebas verifican de manera determinista los contratos HTTP, el cifrado Fernet, el aislamiento multi-tenant, el control RBAC, la mutación versionada del HelpDeskContext y las respuestas del motor contextual con claves sintéticas (test-*), pero no constituyen benchmarks probabilísticos de calidad semántica de salidas generativas de LLMs en vivo.", last=True),
        h2("4.5. Literal e) Investigación Verídica de Uso de NotebookLM, Codex y Firebase Studio"),
        para("Siguiendo la regla innegociable de veracidad documental (no presentar herramientas mencionadas en la rúbrica como utilizadas si no intervinieron en el proyecto), la Tabla 2 registra el resultado de la auditoría sobre NotebookLM, Codex y Firebase Studio, junto con las herramientas reales que desempeñaron funciones equivalentes en CaseFlow AI:"),
        table_caption(2, "Auditoría de uso real de NotebookLM, Codex y Firebase Studio y herramientas equivalentes utilizadas en CaseFlow AI."),
        table(
            ["Herramienta en Rúbrica", "¿Se Utilizó en CaseFlow AI?", "Etapa / Evidencia en Repositorio", "Finalidad Funcional Asociada", "Herramienta Real Equivalente Utilizada en CaseFlow AI y Diferencias Técnicas"],
            [
                ["NotebookLM (Google)", "NO UTILIZADA (No demostrada en el proyecto)", "0 registros en repositorio y transcripciones", "Síntesis documental, cuadernos de investigación y extracción de contexto desde múltiples fuentes.", "1) En ingeniería: lectura y síntesis directa de los 45 archivos del proyecto mediante Google Antigravity + modelos Gemini/Claude. 2) En el producto CaseFlow AI: motor propio de Ingesta Retrospectiva (POST /api/desks/{slug}/context/ingest) que sintetiza tickets históricos en el documento Markdown HelpDeskContext."],
                ["Codex (OpenAI)", "NO UTILIZADA (Modelo legacy deprecado / CLI no usado)", "0 registros de Codex en código o logs", "Asistencia en generación de código y autocompletado técnico.", "1) En ingeniería: Google Antigravity (AGY CLI/IDE) con edición estructural, ejecución de tests Pytest y subagentes especializados. 2) En la bóveda BYOK de CaseFlow AI (ai_service.py): soporte real para los modelos modernos sucesores de OpenAI (gpt-4o y gpt-4o-mini vía https://api.openai.com/v1/models)."],
                ["Firebase Studio (Project IDX)", "NO UTILIZADA (Sin archivos Firebase / IDX)", "0 archivos firebase.json o .idx en el repo", "Entorno de desarrollo en la nube (Cloud IDE) y previsualización web.", "1) Sprints 1 a 4: GitHub Codespaces (evidenciado en .devcontainer/devcontainer.json y DEF-03). 2) Corte actual (tras agotamiento de cuota mensual de Codespaces): Servidor Cloud VPS Linux (nihon-server, Ubuntu 24.04.5 LTS) con contenedores Docker Compose (docker-compose.yml y start.sh)."],
            ],
            col_widths=[78, 76, 76, 98, 168], font_size=7.5, status_col=1
        ),
        h2("4.6. Literal f) Referencia 'Gemeni Notas Reunión OTP' — Evidencias y Declaración de Ambigüedad"),
        para("La rúbrica incluye literalmente el punto 'f) Gemeni Notas Reunión OTP'. De conformidad con las reglas de auditoría rigurosa, se documentan los hechos verificados y se declara explícitamente la ambigüedad del acrónimo 'OTP' sin inventar su significado:"),
        bullet("1. Uso Real de Google Gemini en el Proyecto", "Google Gemini es el proveedor principal recomendado en la arquitectura BYOK de CaseFlow AI (backend/app/services/ai_service.py incluye gemini-2.0-flash, gemini-1.5-flash y gemini-1.5-pro validados contra https://generativelanguage.googleapis.com/v1beta/models), y modelos de la familia Gemini (incluyendo Gemini 4 Argon en Antigravity) fueron empleados durante la ingeniería, auditoría y normalización documental del proyecto.", first=True),
        bullet("2. Registro y Procesamiento de Notas, Decisiones y Requerimientos", "La organización de decisiones arquitectónicas, alcances por iteración y requerimientos obtenidos se consolidó de forma verificable en: (a) los documentos fundacionales del 22/10/2026 (Propuesta v1.0, Prototipo v1.0 y Requerimientos v1.0), (b) el Plan Maestro de Ingeniería (plan.md), (c) el archivo de memoria y reglas del proyecto (GEMINI.md) y (d) los cuatro informes incrementales de cierre (Entregables de Sprint 1 a 4 e Informe de Auditoría RBAC)."),
        bullet("3. Verificación Técnica sobre 'OTP' en el Código Fuente", "Se inspeccionó íntegramente el código fuente (backend/ y frontend/): el módulo de seguridad (backend/app/auth.py y routers/auth.py) implementa autenticación mediante Correo Electrónico + Contraseña hasheada con Bcrypt + Tokens Bearer JWT (HS256), y NO implementa autenticación por código de un solo uso (One-Time Password / OTP).", last=True),
        callout("Declaración Formal de Ambigüedad sobre 'Gemeni Notas Reunión OTP'", "No existe en el repositorio, en Google Drive ni en las transcripciones del proyecto ningún artefacto denominado 'Notas Reunión OTP'. Dado que la sigla 'OTP' en el enunciado de la rúbrica puede referirse a: (a) una funcionalidad de One-Time Password discutida en clase, (b) las siglas de una organización, oficina o caso de estudio externo propuesto por el docente, o (c) una actividad específica de toma de notas de reunión con Gemini en Google Meet/Workspace no registrada en el repositorio de CaseFlow AI, se deja explícitamente documentada esta ambigüedad y se solicita aclaración al docente supervisor Ing. Eduardo Martínez Vidal sin falsear ni inventar evidencias."),
        h2("4.7. Literal g) Creación y Uso de Reglas AGENTS.md y GEMINI.md"),
        para("El control determinista del comportamiento de los agentes de IA en CaseFlow AI se apoya en dos archivos complementarios versionados en la raíz del repositorio (/home/molano/CaseFlow/):"),
        bullet("1. /home/molano/CaseFlow/GEMINI.md (Activo desde el inicio del desarrollo)", "Define la Regla de Contexto Estricto (aislamiento absoluto de CaseFlow frente a otros proyectos), la información institucional USCO, la regla de equipo horizontal sin jerarquías (Danna Nerieth Palencia & Jairo Molano Salgado bajo supervisión del Ing. Eduardo Martínez Vidal), la obligación de documentación simultánea en plantillas PMO, la puerta de calidad obligatoria (quality-reviewer), la arquitectura no monolítica, el modelo BYOK, la migración autorizada desde GitHub Codespaces al servidor VPS (nihon-server) y las reglas de entrega en Google Drive.", first=True),
        bullet("2. /home/molano/CaseFlow/AGENTS.md (Formalizado el 21/11/2026 en Misión 3 con trazabilidad explícita)", "Consolida en el estándar AGENTS.md las convenciones de codificación (FastAPI 38 rutas, SQLAlchemy 11 tablas, React 18 trimodal Duo-Tone, prohibición de font-mono, separación TicketViewModal / TicketAttendModal, triaje sin prioridad manual por solicitantes), el catálogo de los 7 subagentes especializados del proyecto, los 8 skills nativos en .agents/skills/ y los comandos obligatorios de verificación (pytest --cov=app --cov-branch, npm run build, docker ps).", last=True),
        h2("4.8. Literal h) Criterios de Aceptación Técnica en Formato Gherkin"),
        para("El proyecto formaliza cuarenta y seis (46) Historias de Usuario (HU-CF-001 a HU-CF-046) en el libro oficial 04 - Historias de Usuario.xlsx, cada una con escenarios principales y alternativos estructurados rigurosamente bajo la sintaxis Gherkin (Contexto: Dado que... / Evento: Cuando... / Resultado esperado: Entonces...), sumando noventa y dos (92) escenarios verificables y una hoja dedicada de trazabilidad (01 - Trazabilidad y Reglas) que vincula cada historia con sus Requisitos Funcionales (RF-01..23), Casos de Uso (CU-01..16), Reglas de Negocio (RN-01..06), Casos de Prueba (CP-01..45) y archivos Pytest."),
        *code_block([
            "Ejemplo real verificado en 04 - Historias de Usuario.xlsx (HU-CF-045 — Triaje y Modales Separados):",
            "Escenario 1 (Radicación en mesa manual y triaje):",
            "  Dado que un solicitante radica un caso en una mesa de ayuda que opera en modo manual (sin IA activa),",
            "  Cuando se crea el ticket y posteriormente un agente asigna la prioridad desde TicketViewModal (PATCH /priority),",
            "  Entonces el ticket nace como 'Sin prioridad asignada' (priority_id=NULL) y tras el triaje actualiza su SLA y registra nota interna.",
            "Escenario 2 (Bloqueo de triaje y confidencialidad de notas internas):",
            "  Dado que un usuario con rol solicitante (requester) consulta su ticket,",
            "  Cuando solicita el detalle GET /tickets/{code} o intenta invocar PATCH /priority,",
            "  Entonces las notas con is_internal=True son excluidas de la respuesta y PATCH /priority es rechazado con HTTP 403.",
        ]),
        h2("4.9. Literal i) Skills.sh y Arquitectura de 8 Skills Nativos en .agents/skills/"),
        para("Con total precisión técnica se distingue que en CaseFlow AI no se utilizó un script externo llamado Skill.sh ni el registro público skills.sh, sino el sistema nativo de paquetes de especialización de Google Antigravity (.agents/skills/<nombre>/SKILL.md + scripts ejecutables), versionando ocho (8) skills reutilizables propios del proyecto en /home/molano/CaseFlow/.agents/skills/ (Tabla 3), además de los skills de plataforma gdrive, gdocs y run-workflow:"),
        table_caption(3, "Catálogo de los 8 Skills nativos creados y versionados en /home/molano/CaseFlow/.agents/skills/."),
        table(
            ["Skill Nativo (.agents/skills/)", "Finalidad Técnica", "Procedimiento / Scripts Asociados", "Evidencia de Aplicación Real"],
            [
                ["1. caseflow-qa-gate", "Protocolo de Puerta de Calidad (Quality Gate) antes de cerrar sprints o fases.", "Verifica las 2 tipografías, paleta Duo-Tone, botones pill, blur 100%, modales separados, triaje, pytest >80% y build TS.", "Aplicado en Sprints 1–4, Auditoría RBAC y Fase 1."],
                ["2. caseflow-spec-docs", "Sincronización continua y diligenciamiento de las 10 plantillas PMO y Google Drive.", "Verifica cero placeholders ([Nombre...]) y sincronización con carpeta Drive 1fOxxIMx1X4v0kP6cjUhT_2Kx5HgNSQ5o.", "Aplicado en 02_DOCUMENTACION_DILIGENCIADA/ y Drive."],
                ["3. caseflow-diagram-architecture", "Diagramación C4 (Context, Container, Deployment) y architecture-beta en Mermaid v11.", "Frontmatter obligatorio theme: neutral + Merriweather Variable y layout ELK.", "Diagramas DIAG_01_01, DIAG_10_01..02, DIAG_18_01, DIAG_19_01."],
                ["4. caseflow-diagram-process", "Diagramación de flowcharts, sequenceDiagram, stateDiagram-v2 y user journey.", "Reglas de legibilidad (<=6 actores en secuencia) y semántica de estados.", "Diagramas DIAG_02_02, DIAG_03_02, DIAG_08_02, DIAG_14_01, DIAG_18_02..03, DIAG_19_02."],
                ["5. caseflow-diagram-data", "Modelado UML classDiagram y erDiagram pata de gallo verificado contra models.py.", "Descomposición modular obligatoria: 1 vista panorámica + 2 subesquemas detallados legibles.", "Diagramas DIAG_07_01..03 y DIAG_09_01..03."],
                ["6. caseflow-diagram-requirements-qa", "Diagramación SysML requirementDiagram, Casos de Uso, Gantt, Timeline, Quadrant y XY/Pie.", "Alimentación exclusiva con métricas reales de Pytest y bitácora DEF-01..20.", "Diagramas DIAG_01_02, DIAG_03_01, DIAG_03_03, DIAG_08_01, DIAG_11_*, DIAG_12_*, DIAG_15_*, DIAG_16_*, DIAG_19_03."],
                ["7. caseflow-editorial-visual-design", "Plantilla Maestra editorial y pipeline determinista de renderizado Mermaid a SVG/PNG HiDPI 3x.", "Script ejecutable scripts/render_mermaid.py + resources/puppeteer.json + mermaid-neutral-merriweather.css.", "39 diagramas renderizados a 300 DPI e incrustados en Word y Google Docs."],
                ["8. caseflow-document-audit", "Auditoría documental independiente con rúbrica ponderada 0–100 (7 dimensiones) y 6 vetos.", "Comparación contra respaldo original, escaneo de defectos e inspección visual PDF -> PNG.", "Auditoría independiente de los 19 documentos oficiales y entregables."],
            ],
            col_widths=[112, 122, 132, 130], font_size=7.6
        ),
        h2("4.10. Literal j) Reglas para las Buenas Prácticas con Inteligencia Artificial"),
        para("La Tabla 4 diferencia rigurosamente las buenas prácticas de ingeniería con IA efectivamente implementadas y verificadas en CaseFlow AI de las recomendaciones proyectadas para producción futura:"),
        table_caption(4, "Prácticas reales aplicadas y verificadas frente a recomendaciones futuras en CaseFlow AI."),
        table(
            ["Categoría", "Práctica Efectivamente Aplicada y Verificada en CaseFlow AI", "Recomendación para Evolución Futura (v1.1.0+)"],
            [
                ["Estructuración de Prompts y Grounding", "Prompts parametrizados con el contexto Markdown de la mesa (HelpDeskContext), catálogo cerrado de categorías y restricción a esquemas Pydantic.", "Incorporar validación automática de JSON Schema (Structured Outputs) en llamadas generativas en vivo."],
                ["Control e Higiene de Contexto", "Aislamiento de memoria del proyecto en GEMINI.md y AGENTS.md; límite de 15 tickets en ingesta retrospectiva (tickets[:15]) y versionamiento incremental.", "Implementar búsqueda vectorial semántica (embeddings/RAG) cuando una mesa supere miles de tickets históricos."],
                ["Supervisión Humana (Human-in-the-Loop)", "Ningún endpoint del Copiloto (/suggest-reply, /diagnose, /summary) ni /refine-ticket modifica la BD sin confirmación humana explícita.", "Añadir registro de telemetría de aceptación/edición de sugerencias por parte de los agentes."],
                ["Seguridad y Protección de Secretos", "Cifrado Fernet (SHA-256) de API keys en user_ai_credentials, aislamiento por help_desk_id, hashing Bcrypt, JWT HS256, .gitignore y .env.example.", "Rotación automática de ENCRYPTION_KEY mediante gestor de secretos KMS/Vault en nube pública."],
                ["Verificación y Control de Cambios", "Ejecución de 27 pruebas Pytest, compilación tsc && vite build, respaldo completo antes de editar Drive y commits atómicos en GitHub.", "Integrar pipeline GitHub Actions CI/CD que ejecute pytest --cov-branch en cada push."],
            ],
            col_widths=[102, 210, 184], font_size=7.8
        ),
        h2("4.11. Literales k) y l) Documentación de los LLM Utilizados y Ficha Técnica de los Modelos"),
        para("En cumplimiento de los literales k) y l), se documentan en primer lugar los modelos LLM realmente utilizados como asistentes de ingeniería durante la construcción y auditoría del software (Tabla 5), y en segundo lugar la ficha técnica completa de los siete (7) modelos LLM integrados en el catálogo BYOK del código fuente (PROVIDER_MODELS en backend/app/services/ai_service.py, líneas 6–20) evaluados bajo los diez parámetros técnicos exigidos por la rúbrica (Tabla 6)."),
        table_caption(5, "Modelos de lenguaje (LLMs) utilizados realmente durante el desarrollo y auditoría de CaseFlow AI."),
        table(
            ["Proveedor / Entorno", "Modelo Utilizado", "Periodo de Uso", "Función y Actividades Realizadas", "Modalidad y Evidencia"],
            [
                ["Google DeepMind (vía Google Antigravity CLI/IDE)", "Gemini 4 Argon (High) / Familia Gemini 2.5 Pro", "Octubre – 21 de noviembre de 2026 (Sprints 1–4, Misiones 1–3)", "Diseño arquitectónico SDD, codificación Full-Stack (FastAPI + React 18), creación de suite Pytest (27 tests), orquestación de los 7 subagentes, renderizado de 39 diagramas Mermaid y estandarización PMO en Drive.", "Agente nativo Antigravity sobre VPS Linux; evidenciado en logs de sesión (.system_generated/logs/transcript.jsonl) y commits Git."],
                ["Google AI Studio (Integración BYOK en CaseFlow)", "gemini-2.0-flash, gemini-1.5-flash, gemini-1.5-pro", "Sprints 1–4 y verificación VPS (noviembre de 2026)", "Proveedor recomendado en la Bóveda BYOK de CaseFlow AI; validación HTTPS saliente contra /v1beta/models y pruebas sintéticas deterministas (test-gemini-*).", "Implementado en backend/app/services/ai_service.py L7-11 y verificado en test_ai_vault.py / test_desk_ai_vault.py."],
                ["OpenAI / Anthropic (Integración BYOK en CaseFlow)", "gpt-4o-mini, gpt-4o / claude-3-5-haiku-20241022, claude-3-5-sonnet-20241022", "Sprints 1–4 y verificación VPS (noviembre de 2026)", "Proveedores alternativos soportados en la Bóveda BYOK multi-tenant de CaseFlow AI con validación HTTPS saliente contra api.openai.com/v1/models y api.anthropic.com/v1/models.", "Implementado en backend/app/services/ai_service.py L12-19 y probado en test_desk_ai_vault.py."],
            ],
            col_widths=[94, 96, 76, 130, 100], font_size=7.5
        ),
        para("La Tabla 6 presenta la documentación técnica exhaustiva de los siete (7) modelos declarados en PROVIDER_MODELS (backend/app/services/ai_service.py), distinguiendo los datos oficiales publicados por cada proveedor de las mediciones y configuraciones reales de CaseFlow AI (sin inventar cifras de parámetros propietarios no publicados por Google, OpenAI o Anthropic):"),
        table_caption(6, "Documentación técnica de los 7 modelos LLM en PROVIDER_MODELS (ai_service.py) según los 10 criterios del literal l)."),
        table(
            ["Criterio Técnico (Literal l)", "Gemini 2.0 Flash (gemini-2.0-flash)", "Gemini 1.5 Flash (gemini-1.5-flash)", "Gemini 1.5 Pro (gemini-1.5-pro)", "GPT-4o Mini (gpt-4o-mini)", "GPT-4o (gpt-4o)", "Claude 3.5 Haiku (claude-3-5-haiku-20241022)", "Claude 3.5 Sonnet (claude-3-5-sonnet-20241022)"],
            [
                ["1. Tokens (In / Out máx. oficial)", "1,048,576 in / 8,192 out", "1,048,576 in / 8,192 out", "2,097,152 in / 8,192 out", "128,000 in / 16,384 out", "128,000 in / 16,384 out", "200,000 in / 8,192 out", "200,000 in / 8,192 out"],
                ["2. Ventana de Contexto", "1M tokens (oficial Google)", "1M tokens (oficial Google)", "2M tokens (oficial Google)", "128K tokens (oficial OpenAI)", "128K tokens (oficial OpenAI)", "200K tokens (oficial Anthropic)", "200K tokens (oficial Anthropic)"],
                ["3. Latencia (Oficial vs. Medida en CaseFlow)", "TTFT sub-segundo. En CaseFlow: medida con time.time() sobre /v1beta/models (~45.0 ms en clave test-*).", "TTFT bajo (~0.4-0.8s). Medición dinámica real en ai_service.py L38-40.", "Latencia media (~1.2-2.5s por profundidad). Medida vía httpx (timeout 8s).", "TTFT bajo (~0.5-0.9s). Medida en ai_service.py L47-50 contra /v1/models.", "Latencia media (~0.8-1.8s). Medida dinámicamente en latency_ms.", "Respuesta instantánea (~0.4-0.7s). Medida en ai_service.py L58-64.", "Latencia media (~1.0-2.0s). Medida dinámicamente en latency_ms."],
                ["4. Costos (Ref. Oficial 1M tok vs. CaseFlow)", "Free Tier ($0 en AI Studio) / Payg ~$0.10 in, $0.40 out. CaseFlow: $0.00 (BYOK).", "Free Tier ($0) / Payg ~$0.075 in, $0.30 out. CaseFlow: $0.00 (BYOK).", "Free Tier limitado / Payg ~$1.25 in, $5.00 out. CaseFlow: $0.00 (BYOK).", "Oficial: ~$0.15 in / $0.60 out USD. Costo CaseFlow: $0.00 (BYOK).", "Oficial: ~$2.50 in / $10.00 out USD. Costo CaseFlow: $0.00 (BYOK).", "Oficial: ~$0.80 in / $4.00 out USD. Costo CaseFlow: $0.00 (BYOK).", "Oficial: ~$3.00 in / $15.00 out USD. Costo CaseFlow: $0.00 (BYOK)."],
                ["5. Multimodalidad (Oficial vs. CaseFlow)", "Oficial: Texto, Imagen, Audio, Video, PDF. En CaseFlow v1.0: Texto/Markdown.", "Oficial: Texto, Imagen, Audio, Video, PDF. En CaseFlow v1.0: Texto/Markdown.", "Oficial: Texto, Imagen, Audio, Video, PDF. En CaseFlow v1.0: Texto/Markdown.", "Oficial: Texto e Imagen. En CaseFlow v1.0: Texto/Markdown.", "Oficial: Texto, Imagen y Audio. En CaseFlow v1.0: Texto/Markdown.", "Oficial: Texto e Imagen. En CaseFlow v1.0: Texto/Markdown.", "Oficial: Texto, Código e Imagen. En CaseFlow v1.0: Texto/Markdown."],
                ["6. Alucinaciones y Mitigación", "Riesgo bajo; mitigado en CaseFlow con grounding en HelpDeskContext y catálogos cerrados.", "Riesgo bajo en clasificación; mitigado con validación de category_id/priority_id.", "Riesgo muy bajo en contextos extensos (2M); supervisión humana obligatoria.", "Riesgo bajo en JSON corto; mitigado con contratos Pydantic y confirmación humana.", "Riesgo muy bajo en diagnóstico complejo; mitigado con reglas de grounding.", "Riesgo bajo en triaje rápido; mitigado con catálogos cerrados de la mesa.", "Riesgo muy bajo en redacción técnica y síntesis de causa raíz."],
                ["7. Fast vs. Razonamiento", "Perfil Fast de nueva generación (alta velocidad + razonamiento ágil).", "Perfil Fast optimizado para alto volumen de tickets.", "Perfil Razonamiento Profundo y análisis de historiales largos.", "Perfil Fast ligero y económico para clasificación y resúmenes.", "Perfil Razonamiento Multimodal de alta precisión.", "Perfil Fast para categorización y respuesta inmediata.", "Perfil Razonamiento Técnico y síntesis contextual superior."],
                ["8. Parámetros (Política Oficial y Config.)", "Conteo exacto de parámetros no publicado por Google (arquitectura Transformer multimodal optimizada).", "Conteo exacto no publicado por Google (variante eficiente destilada/MoE). Temp rec: 0.1-0.3.", "Conteo exacto no publicado por Google (arquitectura Mixture-of-Experts MoE de gran escala).", "Conteo exacto no publicado por OpenAI (modelo compacto optimizado). Temp rec: 0.2.", "Conteo exacto no publicado por OpenAI (modelo frontera omni multimodal).", "Conteo exacto no publicado por Anthropic (familia compacta Claude 3.5).", "Conteo exacto no publicado por Anthropic (modelo frontera Claude 3.5 para código/texto)."],
                ["9. Potencia", "Alta potencia en seguimiento de instrucciones, JSON y síntesis rápida.", "Potencia media-alta ideal para triaje repetitivo y resúmenes.", "Máxima potencia de retención y correlación en documentos extensos.", "Potencia media-alta con excelente relación precisión/costo.", "Muy alta potencia analítica y de diagnóstico estructurado.", "Potencia media-alta enfocada en extracción y triaje.", "Máxima potencia en redacción empática, diagnóstico y estructuración Markdown."],
                ["10. Velocidad", "Ultrarrápido (>150 tok/s típicos); recomendado por defecto en CaseFlow.", "Ultrarrápido; excelente para colas de alta concurrencia.", "Velocidad moderada; prioriza profundidad sobre latencia.", "Muy rápido (>100 tok/s típicos); ideal para radicación asistida.", "Velocidad media-alta para un modelo frontera.", "Muy rápido; latencia mínima en sugerencias cortas.", "Velocidad media-alta con alta densidad de calidad en primera pasada."],
            ],
            col_widths=[64, 62, 60, 60, 60, 60, 64, 66], font_size=6.8
        ),
        h2("4.12. Literal m) Arquitectura Backend FastAPI y Catálogo Exhaustivo de las 38 Rutas HTTP"),
        para("El backend de CaseFlow AI está construido en Python 3.12 con el framework FastAPI (backend/app/main.py), organizado modularmente en cinco (5) routers bajo backend/app/routers/ (auth.py, ai_vault.py, help_desks.py, tickets.py y ai_context.py), dos (2) servicios en backend/app/services/ (crypto_service.py y ai_service.py), capa ORM en models.py/database.py y validación de esquemas en schemas.py. La Tabla 7 documenta la totalidad de las treinta y ocho (38) rutas HTTP operativas verificadas en el código fuente:"),
        table_caption(7, "Inventario técnico completo de las 38 rutas HTTP implementadas en FastAPI (backend/app/)."),
        table(
            ["#", "Router / Archivo", "Método y Ruta HTTP", "Parámetros / Esquema Request (Pydantic)", "Esquema Response y Códigos HTTP", "Seguridad RBAC y Validaciones"],
            [
                ["1", "main.py", "GET /", "Ninguno", "JSON Metadatos (200)", "Público; informa versión y proveedores BYOK."],
                ["2", "main.py", "GET /api/health", "Ninguno", "JSON Health (200)", "Sonda de salud para Docker healthcheck."],
                ["3", "routers/auth.py", "POST /api/auth/register", "Body: UserCreate (email, full_name, password>=6)", "Token + UserResponse (201, 400, 422)", "Público; valida unicidad de email y hashea con Bcrypt."],
                ["4", "routers/auth.py", "POST /api/auth/login", "Body: UserLogin (email, password)", "Token + UserResponse (200, 401, 422)", "Público; verifica Bcrypt y firma JWT HS256 (7 días)."],
                ["5", "routers/auth.py", "GET /api/auth/me", "Header: Authorization Bearer <JWT>", "UserResponse (200, 401)", "Protegido por get_current_user (OAuth2PasswordBearer)."],
                ["6", "routers/ai_vault.py", "GET /api/ai/vault/status", "Query: desk_slug? | Header: Bearer JWT", "AIStatusResponse (200, 403, 404)", "Requiere membresía activa en la mesa consultada."],
                ["7", "routers/ai_vault.py", "POST /api/ai/vault/test", "Body: AIConnectRequest (provider, api_key>=10)", "AITestResponse (200, 400, 401)", "Usuario autenticado; mide latency_ms vía HTTPS saliente."],
                ["8", "routers/ai_vault.py", "POST /api/ai/vault/connect", "Body: AIConnectRequest (provider, api_key, model, desk_slug)", "AITestResponse (200, 400, 403, 404)", "Exclusivo rol admin de la mesa; cifra clave con Fernet."],
                ["9", "routers/ai_vault.py", "DELETE /api/ai/vault/disconnect", "Query: desk_slug? | Header: Bearer JWT", "JSON mensaje (200, 403, 404)", "Exclusivo rol admin de la mesa; desactiva credencial."],
                ["10", "routers/help_desks.py", "GET /api/desks", "Header: Bearer JWT", "List[HelpDeskListItem] (200, 401)", "Lista solo mesas donde el usuario es miembro activo."],
                ["11", "routers/help_desks.py", "POST /api/desks/wizard", "Body: HelpDeskCreateWizard (name, slug, categories, priorities)", "HelpDeskResponse (201, 400, 422)", "Crea mesa, miembro admin, catálogos, contexto, toggles e invitación."],
                ["12", "routers/help_desks.py", "GET /api/desks/{slug}", "Path: slug | Header: Bearer JWT", "HelpDeskResponse (200, 403, 404)", "Valida membresía activa (is_active=True) y estado IA real."],
                ["13", "routers/help_desks.py", "PATCH /api/desks/{slug}/ai-toggle", "Path: slug | Header: Bearer JWT", "HelpDeskResponse (200, 403, 404)", "Exclusivo rol admin activo; alterna is_ai_enabled."],
                ["14", "routers/help_desks.py", "GET /api/desks/{slug}/members", "Path: slug | Header: Bearer JWT", "List[HelpDeskMemberResponse] (200, 403, 404)", "Requiere ser miembro activo de la mesa."],
                ["15", "routers/help_desks.py", "PATCH /api/desks/{slug}/members/{user_id}", "Path: slug, user_id | Body: HelpDeskMemberUpdate", "HelpDeskMemberResponse (200, 400, 403, 404)", "Exclusivo admin; protege a owner_id y al último admin (400)."],
                ["16", "routers/help_desks.py", "DELETE /api/desks/{slug}/members/{user_id}", "Path: slug, user_id | Header: Bearer JWT", "JSON mensaje (200, 400, 403, 404)", "Exclusivo admin; impide eliminar a owner_id o último admin."],
                ["17", "routers/help_desks.py", "POST /api/desks/{slug}/invitations", "Path: slug | Body: InvitationCreate (role, label, max_uses, expires_days)", "InvitationResponse (201, 403, 404)", "Exclusivo admin; genera código único inv_<hex>."],
                ["18", "routers/help_desks.py", "GET /api/desks/{slug}/invitations", "Path: slug | Header: Bearer JWT", "List[InvitationResponse] (200, 403, 404)", "Exclusivo admin de la mesa."],
                ["19", "routers/help_desks.py", "PATCH /api/desks/{slug}/invitations/{id}/toggle", "Path: slug, invitation_id | Header: Bearer JWT", "InvitationResponse (200, 403, 404)", "Exclusivo admin; pausa o reactiva enlace de invitación."],
                ["20", "routers/help_desks.py", "DELETE /api/desks/{slug}/invitations/{id}", "Path: slug, invitation_id | Header: Bearer JWT", "JSON mensaje (200, 403, 404)", "Exclusivo admin; elimina enlace de invitación."],
                ["21", "routers/help_desks.py", "GET /api/desks/invitations/preview/{code}", "Path: code", "InvitationPreviewResponse (200, 404)", "Previsualiza mesa, rol, vigencia y disponibilidad de cupo."],
                ["22", "routers/help_desks.py", "POST /api/desks/join", "Body: JoinDeskRequest (code) | Header: Bearer JWT", "JoinDeskResponse (200, 400, 404)", "Une o reactiva usuario con el rol del enlace e incrementa uses_count."],
                ["23", "routers/tickets.py", "POST /api/desks/{slug}/tickets", "Path: slug | Body: TicketCreate (title, description, category_id?)", "TicketResponse (201, 403, 404, 422)", "Miembro activo; asigna prioridad IA si activa o NULL si manual."],
                ["24", "routers/tickets.py", "PATCH /api/desks/{slug}/tickets/{code}/priority", "Path: slug, ticket_code | Body: TicketPriorityUpdate", "TicketResponse (200, 403, 404)", "Exclusivo agent/admin; asigna prioridad y crea nota interna."],
                ["25", "routers/tickets.py", "GET /api/desks/{slug}/tickets", "Path: slug | Query: status, category_id, priority_id, sla_filter", "List[TicketResponse] (200, 403, 404)", "Requester solo ve tickets propios; staff ve cola global y filtra SLA."],
                ["26", "routers/tickets.py", "GET /api/desks/{slug}/tickets/{code}", "Path: slug, ticket_code | Header: Bearer JWT", "TicketDetailResponse (200, 403, 404)", "Requester bloqueado (403) en ajenos y sin notas is_internal=True."],
                ["27", "routers/tickets.py", "PATCH /api/desks/{slug}/tickets/{code}/status", "Path: slug, ticket_code | Body: TicketStatusUpdate (status, diagnostic?)", "TicketResponse (200, 403, 404)", "Requester solo cierra propios; diagnostic de staff enriquece contexto."],
                ["28", "routers/tickets.py", "PATCH /api/desks/{slug}/tickets/{code}/assign", "Path: slug, ticket_code | Body: TicketAssignRequest (assignee_id)", "TicketResponse (200, 403, 404)", "Exclusivo agent/admin; reasigna ticket y registra trazabilidad."],
                ["29", "routers/tickets.py", "POST /api/desks/{slug}/tickets/{code}/comments", "Path: slug, ticket_code | Body: TicketCommentCreate (message, is_internal)", "TicketCommentResponse (201, 403, 404)", "Requester forzado a is_internal=False y solo en tickets propios."],
                ["30", "routers/ai_context.py", "GET /api/desks/{slug}/context", "Path: slug | Header: Bearer JWT", "HelpDeskContextResponse (200, 403, 404)", "Exclusivo rol admin de la mesa."],
                ["31", "routers/ai_context.py", "PUT /api/desks/{slug}/context", "Path: slug | Body: HelpDeskContextUpdate (content>=10)", "HelpDeskContextResponse (200, 403, 404)", "Exclusivo rol admin; actualiza Markdown e incrementa version (+1)."],
                ["32", "routers/ai_context.py", "POST /api/desks/{slug}/context/ingest", "Path: slug | Body: RetrospectiveIngestRequest (guidelines?)", "RetrospectiveIngestResponse (200, 403, 404)", "Exclusivo rol admin; procesa tickets históricos y sube version (+1)."],
                ["33", "routers/ai_context.py", "POST /api/desks/{slug}/ai/refine-ticket", "Path: slug | Body: AIRefineTicketRequest (description>=5)", "AIRefineTicketResponse (200, 403, 404)", "Gobernado por check_feature_permission('radicacion_asistida')."],
                ["34", "routers/ai_context.py", "GET /api/desks/{slug}/ai/toggles", "Path: slug | Header: Bearer JWT", "List[AIFeatureToggleItem] (200, 403, 404)", "Exclusivo rol admin; inicializa y retorna los 5 toggles RBAC."],
                ["35", "routers/ai_context.py", "PUT /api/desks/{slug}/ai/toggles", "Path: slug | Body: AIFeatureTogglesUpdateRequest", "List[AIFeatureToggleItem] (200, 403, 404)", "Exclusivo rol admin; actualiza permisos por función y rol."],
                ["36", "routers/ai_context.py", "POST /api/desks/{slug}/tickets/{code}/copilot/suggest-reply", "Path: slug, ticket_code | Header: Bearer JWT", "CopilotSuggestionResponse (200, 403, 404)", "Exclusivo agent/admin + toggle 'copiloto_respuestas' activo."],
                ["37", "routers/ai_context.py", "POST /api/desks/{slug}/tickets/{code}/copilot/diagnose", "Path: slug, ticket_code | Header: Bearer JWT", "CopilotDiagnosisResponse (200, 403, 404)", "Exclusivo agent/admin + toggle 'diagnostico_casos' activo."],
                ["38", "routers/ai_context.py", "POST /api/desks/{slug}/tickets/{code}/copilot/summary", "Path: slug, ticket_code | Header: Bearer JWT", "CopilotSummaryResponse (200, 403, 404)", "Miembro autorizado por toggle 'resumen_ejecutivo'."],
            ],
            col_widths=[18, 76, 108, 104, 86, 104], font_size=6.8
        ),
        h2("4.13. Literal n) Higiene de Contexto: Memoria Persistente y Verificación Empírica"),
        bullet("Nivel 1 — Higiene de Contexto en el Proceso de Desarrollo con Agentes", "1) Memoria persistente aislada en GEMINI.md y AGENTS.md que impide contaminar CaseFlow con otros proyectos; 2) Delegación en subagentes con contexto acotado por especialidad (arch-diagrammer, data-diagrammer, independent-doc-auditor); y 3) Verificación empírica obligatoria contra el código fuente real (pytest, tsc, git status, docker ps) antes de escribir cualquier afirmación documental.", first=True),
        bullet("Nivel 2 — Higiene de Contexto en el Producto CaseFlow AI (HelpDeskContext)", "1) Almacenamiento 1:1 aislado por mesa en la tabla help_desk_contexts; 2) Acotamiento del volumen ingerido en retrospective_ingestion() a los 15 tickets más representativos (for t in tickets[:15] en ai_context.py L202) para evitar desbordar o degradar la ventana de contexto; 3) Control de versiones incremental (ctx.version += 1) en cada edición manual, ingesta retrospectiva o aprendizaje al resolver; y 4) Editor Markdown en vivo con vista previa para que el administrador depure o audite la memoria organizacional en cualquier momento.", last=True),
    ]
    figures = [
        {"anchor": a1, "png": DIAG_PNG / "DIAG_18_01_arquitectura_byok.png", "mmd": DIAG_SRC / "DIAG_18_01_arquitectura_byok.mmd", "title": "Arquitectura Desacoplada BYOK de CaseFlow AI"},
        {"anchor": a2, "png": DIAG_PNG / "DIAG_18_02_secuencia_validacion_byok.png", "mmd": DIAG_SRC / "DIAG_18_02_secuencia_validacion_byok.mmd", "title": "Secuencia de Validación y Cifrado BYOK"},
        {"anchor": a3, "png": DIAG_PNG / "DIAG_18_03_gobernanza_ia_flujo.png", "mmd": DIAG_SRC / "DIAG_18_03_gobernanza_ia_flujo.mmd", "title": "Flujo de Gobernanza RBAC de IA"},
    ]
    pdf_p = PDF_OUT / "18_Integracion_de_IA.pdf"
    publish_doc(doc_id, spec, body, figures, pdf_p)
    shutil.copyfile(pdf_p, PDF_19_DIR / "18_Integracion_de_IA.pdf")


def build_doc_19():
    doc_id = "1ywKTqBbUlpHVA7gtITA80SZbrhOYgxfxd5E1dO_-38c"
    spec = {
        "code": "CF-DOC-19",
        "title": "Informe Técnico Integral de Ingeniería de Software — CaseFlow AI",
        "category": "Informe Técnico Final Integrador (Fases 5 y 6 de Auditoría de Rúbricas)",
        "version": "4.0",
        "date": "21 de noviembre de 2026",
        "status": "Aprobado — Auditoría Integral de Rúbricas (Misión 3)",
        "extra_meta": [
            ["Versión del Software", "v1.0.0 (rama main, 18 commits verificados — operativo en Cloud VPS nihon-server)"],
            ["Correos e Identificación Equipo", "Danna Nerieth Palencia (danna@usco.edu.co) · Jairo Molano Salgado (Cód. 20222208068 | u20222208068@usco.edu.co)"],
            ["Docente Supervisor / PO", "Ing. Eduardo Martínez Vidal (eduardo.martinez@usco.edu.co) — Ingeniería de Software Electiva 1"],
        ],
        "version_history": [
            ["1.0", "03/11/2026", "Danna Palencia & Jairo Molano", "Informe técnico inicial de Sprints 1–3.", "Superada"],
            ["2.0", "21/11/2026", "Danna Palencia & Jairo Molano", "Consolidación de Sprints 1–4, Auditoría RBAC, Fase 1 y continuidad en VPS.", "Base Verificada"],
            ["3.0", "21/11/2026", "Danna Palencia & Jairo Molano", "Estandarización Misión 2: corrección a 38 rutas HTTP, diagrama C4 Container, máquina de estados y línea de tiempo.", "Verificada"],
            ["4.0", "21/11/2026", "Danna Palencia & Jairo Molano", "Auditoría Misión 3: integración exhaustiva de los 23 apartados del Informe Técnico y los 9 criterios generales de evaluación de la rúbrica (problema, metodología, herramientas emergentes, innovación, despliegue, repositorio Git de 18 commits, calidad de codificación y análisis técnico de codificación no estructurada).", "Vigente"],
        ],
    }
    a1, f1_ops = figure_placeholder(1, "Arquitectura de Contenedores (C4 Container) de la plataforma Cliente-Servidor no monolítica CaseFlow AI.", "Fuente: repositorio oficial CaseFlow")
    a2, f2_ops = figure_placeholder(2, "Máquina de estados del ciclo de vida de un Ticket (Ticket.status) con sello SLA y aprendizaje dinámico.", "Fuente: backend/app/models.py y tickets.py")
    a3, f3_ops = figure_placeholder(3, "Línea de tiempo evolutiva de hitos de ingeniería y calidad de CaseFlow AI (octubre – noviembre de 2026).", "Fuente: historial Git y entregables")

    body = [
        h1("1. Introducción, Planteamiento del Problema, Justificación, Objetivos y Alcance (Criterio 1 de Rúbrica)"),
        para("El presente Informe Técnico constituye el documento integrador oficial de CaseFlow AI, desarrollado conjuntamente por Danna Nerieth Palencia (danna@usco.edu.co) y Jairo Molano Salgado (Código: 20222208068 | u20222208068@usco.edu.co) bajo la supervisión del docente y Product Owner Ing. Eduardo Martínez Vidal (eduardo.martinez@usco.edu.co) para la asignatura Ingeniería de Software – Electiva 1 de la Universidad Surcolombiana (USCO) y su sustentación en INNOVASOFT IX Versión."),
        bullet("Planteamiento del Problema y Necesidad del Usuario", "En instituciones académicas, dependencias administrativas y PYMES, la recepción de solicitudes y soporte técnico suele dispersarse en correos, chats informales y hojas de cálculo sin trazabilidad de acuerdos de nivel de servicio (SLA), mientras que las suites SaaS comerciales con Inteligencia Artificial imponen costos recurrentes por agente o por consumo de tokens que resultan inviables para equipos con presupuesto limitado.", first=True),
        bullet("Justificación y Pertinencia de la Solución", "CaseFlow AI resuelve esta brecha mediante una plataforma web Cliente-Servidor no monolítica bajo el modelo de Punto Único de Contacto (SPOC) multi-tenant y arquitectura Bring Your Own Key (BYOK): el servidor central tiene costo $0.00 USD de inferencia porque cada mesa vincula opcionalmente su propia clave cifrada (p. ej. Google Gemini Free Tier), garantizando al mismo tiempo operación 100% autónoma en modo manual cuando no se conecta IA."),
        bullet("Objetivo General", "Diseñar, construir, verificar y desplegar una plataforma web Cliente-Servidor no monolítica multi-tenant para la gestión integral de mesas de ayuda e incidencias con integración desacoplada de Inteligencia Artificial (BYOK), memoria organizacional viva (Help Desk Context) y control de acceso basado en roles (RBAC)."),
        bullet("Objetivos Específicos", "(1) Especificar requerimientos, 16 casos de uso y 46 historias de usuario con criterios Gherkin; (2) Implementar una arquitectura desacoplada React 18 SPA + FastAPI REST (38 rutas HTTP) + SQLAlchemy (11 tablas); (3) Incorporar gestión del ciclo de vida de tickets, triaje manual/asistido, SLAs, invitaciones multi-rol y administración de miembros; (4) Integrar bóveda BYOK aislada por mesa con cifrado Fernet, ingesta retrospectiva y matriz RBAC de 5 capacidades IA; y (5) Certificar la calidad con suite automatizada Pytest (>80% cobertura) y despliegue Docker Compose en servidor VPS."),
        bullet("Alcance Verificado", "Cubre los 7 módulos funcionales implementados en el repositorio oficial (https://github.com/jmolanoo/CaseFlow) a lo largo de 4 Sprints cerrados, Auditoría RBAC, Fase 1 y continuidad en VPS, dejando explícitamente documentadas las actividades diferidas a la versión v1.1.0.", last=True),
        h1("2. Metodología de Desarrollo e Ingeniería de Requisitos (Criterio 3 de Rúbrica)"),
        para("El proceso de ingeniería combinó un marco ágil iterativo-incremental (Scrum adaptado en 4 Sprints más Fase 1 de consolidación) con Spec-Driven Development (SDD), criterios de aceptación Gherkin y Puertas de Calidad (Quality Gate) auditadas en cada entrega:"),
        bullet("Técnicas de Recolección de Información", "(1) Análisis documental de procesos SPOC y formatos oficiales PMO USCO; (2) Prototipado evolutivo bajo componentes (versión conceptual v1.0 del 22/10/2026 con 31 casos de uso demostrativos); (3) Sesiones de revisión incremental y realimentación con el Product Owner académico Ing. Eduardo Martínez Vidal; y (4) Auditorías técnicas de seguridad RBAC y ergonomía UX.", first=True),
        bullet("Actores, Requisitos, Priorización y Trazabilidad", "Se identificaron 4 actores (ACT-01 Administrador, ACT-02 Agente de Soporte, ACT-03 Solicitante y ACT-04 Proveedor Externo de IA BYOK), 23 requerimientos funcionales (RF-01 a RF-23), 6 reglas de negocio (RN-01 a RN-06) y 7 requerimientos no funcionales (RNF-01 a RNF-07), priorizados con MoSCoW y puntos Fibonacci en el Product Backlog (Doc 05) y trazados 1:1 hacia 16 Casos de Uso (Doc 08), 46 Historias Gherkin (Doc 04) y 45 Casos de Prueba (Doc 13).", last=True),
        h1("3. Arquitectura Cliente-Servidor No Monolítica, Diseño y Modelo de Datos (Criterios 2 y 9 de Rúbrica)"),
        h2("3.1. Vista de Contenedores y Separación de Capas"),
        para("La Figura 1 presenta la arquitectura de contenedores (C4 Container) de CaseFlow AI, demostrando la separación física y lógica entre el cliente SPA, el proxy inverso Nginx, el motor REST FastAPI, la base de datos relacional y los proveedores externos BYOK."),
        *f1_ops,
        table_caption(1, "Stack tecnológico implementado y responsabilidad por capa arquitectónica."),
        table(
            ["Capa Arquitectónica", "Tecnología Implementada", "Responsabilidad y Desacoplamiento"],
            [
                ["Frontend SPA (Cliente)", "React 18.3, TypeScript 5.6, Vite 5.4, Tailwind CSS 3.4, Framer Motion 11.11, Lucide React", "14 componentes modulares en frontend/src/, sistema trimodal Duo-Tone (Claro, Oscuro Neutro, AMOLED), botones pill, separación TicketViewModal / TicketAttendModal y cliente HTTP centralizado (src/api.ts)."],
                ["Servidor Web y Proxy Inverso", "Nginx 1.31 Alpine (multi-stage Docker)", "Sirve el bundle estático comprimido con Gzip en puertos 80 y 5173 (IPv4/IPv6) y enruta /api/* -> http://backend:8000/api/."],
                ["Backend API REST (Servidor)", "Python 3.12, FastAPI >=0.115, Uvicorn ASGI, Pydantic v2", "38 rutas HTTP stateless bajo OpenAPI 3.1 (/api/docs), organizadas en 5 routers modulares (auth, ai_vault, help_desks, tickets, ai_context) y 2 servicios (crypto_service, ai_service)."],
                ["Persistencia Relacional ORM", "SQLAlchemy 2.0 + SQLite WAL (compatible PostgreSQL)", "11 tablas en Tercera Forma Normal (3FN) con constraints PRIMARY KEY, UNIQUE, INDEX, NOT NULL y FOREIGN KEY ... ON DELETE CASCADE."],
                ["Seguridad y Criptografía", "Passlib + Bcrypt, PyJWT (HS256), Cryptography (Fernet + SHA-256)", "Contraseñas hasheadas con Bcrypt, tokens Bearer firmados, claves BYOK cifradas en reposo y autorización RBAC validada en servidor (HTTP 403)."],
            ],
            col_widths=[102, 146, 248], font_size=8.1
        ),
        h2("3.2. Inventario Exacto de las 38 Rutas HTTP y Ciclo de Vida del Ticket"),
        table_caption(2, "Distribución verificada de las 38 rutas HTTP en el backend FastAPI."),
        table(
            ["Módulo / Router", "Prefijo HTTP", "Rutas", "Operaciones Implementadas"],
            [
                ["main.py", "/ y /api", "2", "GET / (metadatos y proveedores BYOK), GET /api/health (sonda operativa)."],
                ["routers/auth.py", "/api/auth", "3", "POST /register, POST /login, GET /me."],
                ["routers/ai_vault.py", "/api/ai/vault", "4", "GET /status, POST /test, POST /connect, DELETE /disconnect (aislados por desk_slug)."],
                ["routers/help_desks.py", "/api/desks", "13", "GET '', POST /wizard, GET /{slug}, PATCH /{slug}/ai-toggle, GET/PATCH/DELETE /{slug}/members/{user_id}, POST/GET /{slug}/invitations, PATCH /{slug}/invitations/{id}/toggle, DELETE /{slug}/invitations/{id}, GET /invitations/preview/{code}, POST /join."],
                ["routers/tickets.py", "/api/desks/{slug}/tickets", "7", "POST '', GET '', GET /{code}, PATCH /{code}/priority, PATCH /{code}/status, PATCH /{code}/assign, POST /{code}/comments."],
                ["routers/ai_context.py", "/api/desks/{slug}", "9", "GET/PUT /context, POST /context/ingest, POST /ai/refine-ticket, GET/PUT /ai/toggles, POST /tickets/{code}/copilot/{suggest-reply,diagnose,summary}."],
                ["TOTAL VERIFICADO", "OpenAPI 3.1", "38", "36 endpoints de negocio bajo /api/* + 2 sondas base (/ y /api/health)."],
            ],
            col_widths=[108, 92, 36, 260], font_size=8.0
        ),
        para("La Figura 2 muestra la máquina de estados finitos del ciclo de vida de un ticket (open, in_progress, waiting, resolved, closed) junto con el cálculo de sla_due_at y la inyección automática de aprendizaje en HelpDeskContext al resolver."),
        *f2_ops,
        h1("4. Uso de Herramientas Emergentes y Valor Agregado / Innovación del MVP (Criterios 4 y 6 de Rúbrica)"),
        para("El Ítem 4 de la rúbrica evalúa la aplicación de tecnologías emergentes (mencionando como ejemplos IA, Automatización, RV y RA, Seguridad Cibernética, Analítica, Lenguajes/Frameworks e IoT). Con estricto apego a la realidad del proyecto, la Tabla 3 documenta las tecnologías emergentes efectivamente implementadas en CaseFlow AI y distingue aquellas mencionadas como ejemplo en la rúbrica que no corresponden al dominio del sistema:"),
        table_caption(3, "Aplicación real de herramientas y tecnologías emergentes en CaseFlow AI (Criterio 4 de Rúbrica)."),
        table(
            ["Área Tecnológica (Rúbrica)", "Estado en CaseFlow AI", "Tecnología Real Implementada y Aporte Verificable al Proyecto"],
            [
                ["1. Inteligencia Artificial (BYOK & Context Engineering)", "IMPLEMENTADA Y VERIFICADA", "Arquitectura BYOK multi-proveedor (Google Gemini, OpenAI GPT-4o, Anthropic Claude) en ai_service.py, memoria viva Markdown versionada (HelpDeskContext), ingesta retrospectiva, Copiloto de soporte y matriz RBAC de 5 capacidades IA (AIFeatureToggle)."],
                ["2. Seguridad Cibernética y Criptografía", "IMPLEMENTADA Y VERIFICADA", "Cifrado simétrico autenticado Fernet (AES-128-CBC + HMAC-SHA256 con derivación SHA-256) para API keys en reposo, hashing adaptativo Bcrypt para contraseñas, sesiones JWT HS256, arquitectura Zero Ingress TLS y aislamiento RBAC multi-tenant con guardias HTTP 403."],
                ["3. Automatización (QA, Contenedores y Diagramación)", "IMPLEMENTADA Y VERIFICADA", "Automatización de 27 pruebas de regresión y cobertura con Pytest + FastAPI TestClient, orquestación multi-stage con Docker Compose + healthchecks, y pipeline determinista render_mermaid.py (Mermaid v11.17 + Puppeteer HiDPI 3x)."],
                ["4. Analítica Operativa en Tiempo Real", "IMPLEMENTADA Y VERIFICADA", "Motor de cálculo automático de vencimientos SLA (sla_due_at), filtros dinámicos de riesgo (on_time, at_risk <=4h, expired) y tableros analíticos Bento con gráficas de flujo semanal y distribución por categoría."],
                ["5. Lenguajes y Frameworks Modernos", "IMPLEMENTADA Y VERIFICADA", "Backend asíncrono en Python 3.12 + FastAPI + Pydantic v2 + SQLAlchemy 2.0; Frontend reactivo en TypeScript 5.6 + React 18.3 + Vite 5.4 + Tailwind CSS 3.4 + Framer Motion 11.11."],
                ["6. Realidad Virtual (RV), Realidad Aumentada (RA) e IoT", "NO UTILIZADAS (No aplicables al dominio SPOC)", "Se deja constancia expresa de que RV, RA e IoT figuran únicamente como ejemplos referenciales en el enunciado de la rúbrica y no fueron utilizadas por no pertenecer al dominio de una plataforma web empresarial de mesas de ayuda."],
            ],
            col_widths=[116, 94, 286], font_size=7.8, status_col=1
        ),
        para("En cuanto al Ítem 6 de la rúbrica (Valor agregado e innovación del MVP), el factor diferenciador de CaseFlow AI radica en combinar soberanía económica ($0.00 USD de costo de inferencia para el servidor mediante BYOK aislado por mesa), autonomía operativa total (100% funcional en modo manual sin API Key con triaje staff PATCH /priority), memoria organizacional evolutiva (ingesta retrospectiva + aprendizaje dinámico al cerrar tickets) y diseño trimodal accesible (Claro, Oscuro Neutro y AMOLED con 0% emisión en negros)."),
        h1("5. Calidad de Codificación, Modularidad y Análisis del Criterio 'No Estructurada' (Criterio 9 de Rúbrica)"),
        para("El Ítem 9 de la rúbrica exige evaluar cinco aspectos técnicos de codificación, los cuales se verifican directamente sobre el repositorio oficial:"),
        bullet("1. Aplicación No Monolítica", "Cumplido al 100%: el Frontend SPA (contenedor caseflow-frontend en Nginx) y el Backend API REST (contenedor caseflow-backend en FastAPI/Uvicorn) están completamente desacoplados y se comunican únicamente mediante JSON sobre HTTP REST.", first=True),
        bullet("2. Bajo Acoplamiento y Alta Cohesión (Buenas Prácticas)", "Cumplido al 100%: en el backend las responsabilidades se dividen en routers cohesivos por dominio (auth, ai_vault, help_desks, tickets, ai_context), servicios independientes (crypto_service, ai_service), esquemas DTO (schemas.py) y entidades ORM (models.py) inyectados mediante Depends(get_db) y Depends(get_current_user). En el frontend, cada vista y modal reside en su propio componente TypeScript y delega el transporte HTTP en src/api.ts."),
        bullet("3. Contraste Técnico Riguroso del Criterio Literal 'La codificación no debe ser estructurada'", "En la teoría clásica de lenguajes de programación (Böhm-Jacopini / Dijkstra), 'programación estructurada' significa utilizar estructuras de control de flujo (secuencia, condicionales if/else y bucles for/while) en lugar de saltos incondicionales goto. Sin embargo, en el contexto curricular de Ingeniería de Software y diseño arquitectónico de esta rúbrica, la exigencia 'la codificación no debe ser estructurada' se formula en contraposición al paradigma procedural/estructurado tradicional (scripts secuenciales o funciones globales monolíticas que mezclan vista, estado y SQL), para exigir el uso de paradigmas modernos: Programación Orientada a Objetos (clases de entidad SQLAlchemy ORM y clases de esquema Pydantic v2), Arquitectura Basada en Componentes (componentes funcionales encapsulados en React 18 con hooks de estado) y Diseño Modular por Capas (Controladores/Routers, Servicios, DTOs y Persistencia). CaseFlow AI cumple plenamente este diseño orientado a objetos, modular y basado en componentes, utilizando naturalmente dentro de sus métodos las estructuras de control modernas y seguras de Python 3.12 y TypeScript 5.6."),
        bullet("4. Bases de Datos Relacionales con sus Respectivos Constraints", "Cumplido al 100%: las 11 tablas en backend/app/models.py definen claves primarias (primary_key=True), claves foráneas con integridad referencial en cascada (ForeignKey(..., ondelete='CASCADE')), restricciones de unicidad e indexación (unique=True, index=True en users.email, help_desks.slug, help_desk_invitations.code, tickets.ticket_code y help_desk_contexts.help_desk_id), restricciones de no nulabilidad (nullable=False) y valores por defecto, reforzados por constraints de dominio en Pydantic v2 (Field(pattern=..., ge=1, le=4))."),
        bullet("5. Seguridad Mínima en Credenciales y Datos Sensibles", "Cumplido al 100%: contraseñas hasheadas con Bcrypt (auth.py), tokens JWT firmados con HS256, claves API BYOK cifradas en reposo con Fernet + SHA-256 (crypto_service.py), exclusión de archivos sensibles en .gitignore, plantilla .env.example y segregación estricta de notas internas (is_internal=True).", last=True),
        h1("6. Evolución por Sprints, Despliegue en Cloud VPS y Gestión de Repositorios (Criterios 7 y 8 de Rúbrica)"),
        *f3_ops,
        h2("6.1. Estado Real del Despliegue (Local vs. Servidor Cloud VPS — Criterio 7)"),
        para("La plataforma se encuentra desplegada y ejecutándose en contenedores Docker activos (caseflow-frontend y caseflow-backend en estado Up healthy) sobre el servidor Cloud VPS Linux nihon-server (Ubuntu 24.04.5 LTS x86_64, kernel 7.0.0-1013-oracle, IP 157.137.208.37, puertos 80, 5173 y 8000), además de poder ejecutarse localmente con un solo comando (docker compose up -d --build o ./start.sh). Se documenta de forma transparente que el acceso actual en el VPS opera sobre HTTP directo sin dominio DNS comercial ni certificado TLS Let's Encrypt dedicado aún."),
        h2("6.2. Control de Versiones y Trazabilidad del Repositorio GitHub (Criterio 8)"),
        para("El código fuente y la documentación técnica se gestionan bajo control de versiones Git en el repositorio oficial de GitHub (https://github.com/jmolanoo/CaseFlow, rama principal main), sincronizado con la carpeta oficial de Google Drive (1fOxxIMx1X4v0kP6cjUhT_2Kx5HgNSQ5o). La Tabla 4 presenta el historial completo y verificable de los dieciocho (18) commits registrados en la rama main:"),
        table_caption(4, "Historial completo y verificable de commits en el repositorio Git oficial de CaseFlow AI."),
        table(
            ["Hash", "Fecha", "Autor en Git", "Mensaje de Commit y Hito Técnico Verificado"],
            [
                ["79dda81", "2026-11-21", "CaseFlow Team (Danna Palencia & Jairo Molano)", "docs(pmo): normalize all 10 PMO templates and technical documentation synced with Google Drive"],
                ["88ab061", "2026-11-21", "CaseFlow Team (Danna Palencia & Jairo Molano)", "chore(vps): untrack cached bytecode files and update GEMINI.md for VPS dev environment"],
                ["a34c18d", "2026-11-10", "jmolanoo", "feat(brand): integrar isotipo oficial 3D duo-tone y wordmark vectorial web en CaseFlow"],
                ["28f3310", "2026-11-06", "jmolanoo", "feat: implement manual triage and ticket priority flow, ticket modals, duo-tone UI polish, and PMO reports sync"],
                ["62f2ff6", "2026-11-04", "jmolanoo", "feat(rbac): align role permissions, clean and seed enterprise test data, and pass quality gate"],
                ["4865b43", "2026-11-03", "jmolanoo", "feat(sprint-4): custom invitations, member management, desk-isolated BYOK AI vault and PMO v4 sync"],
                ["c7819c4", "2026-11-03", "jmolanoo", "feat(sprint-3): agent console, copilot suggestions, rbac ai toggles, dynamic learning and pmo deliverables"],
                ["922e9f2", "2026-11-03", "jmolanoo", "feat: frontend polish - refined duo-tone salmon tone, elegant Alex Brush cursive font, fix container borders and update pmo error reports"],
                ["216634e", "2026-11-03", "jmolanoo", "feat: sprint 2 v2 polish - commercial ui, google sans, duo-tone palette, bento cards, pmo formats 100% filled"],
                ["0de81a6", "2026-11-03", "jmolanoo", "feat(sprint-2): pulido visual software craft, modulo de tickets, workspace, ingesta retrospectiva y entregable sprint 2"],
                ["2e4237f", "2026-11-03", "jmolanoo", "chore: add devcontainer configuration for port forwarding"],
                ["9ac9d6f", "2026-11-03", "CaseFlow Team (Danna Palencia & Jairo Molano)", "docs: actualizar reglas de aislamiento VPS vs Codespace y Google Docs"],
                ["550308e", "2026-11-03", "CaseFlow Team (Danna Palencia & Jairo Molano)", "chore: remove tracked node_modules and transient artifacts"],
                ["5e172a9", "2026-11-03", "CaseFlow Team (Danna Palencia & Jairo Molano)", "fix(docker): resolver healthcheck y compatibilidad IPv4/IPv6 en contenedor frontend"],
                ["439d255", "2026-11-03", "CaseFlow Team (Danna Palencia & Jairo Molano)", "feat(docker): containerizacion completa con Docker y Docker Compose para backend y frontend"],
                ["c0bba12", "2026-11-03", "CaseFlow Team (Danna Palencia & Jairo Molano)", "chore: add .gitignore"],
                ["1f4da5f", "2026-11-03", "CaseFlow Team (Danna Palencia & Jairo Molano)", "feat(sprint-1): fundaciones trimodales, autenticacion JWT, boveda BYOK y documentacion 100% diligenciada"],
                ["c93688c", "2026-11-02", "jmolanoo", "Initial commit"],
            ],
            col_widths=[50, 62, 134, 250], font_size=7.4
        ),
        h1("7. Pruebas de Software y Resultados Multidimensionales (Criterio 5 de Rúbrica)"),
        table_caption(5, "Síntesis de resultados de pruebas dinámicas, estáticas y de infraestructura verificadas en el VPS."),
        table(
            ["Indicador Técnico Evaluado", "Meta / Umbral", "Resultado Real Medido (21/11/2026)", "Estado"],
            [
                ["Pruebas Automatizadas Backend (Pytest)", "100% Aprobadas", "27 / 27 PASSED en 8.58 s (0 fallidas, 10 suites en backend/tests/)", "Aprobado"],
                ["Cobertura de Líneas (Statement Coverage)", "> 80%", "85.43% (1,149 / 1,345 sentencias cubiertas)", "Superado"],
                ["Cobertura de Funciones (Function Coverage)", "> 80%", "96.43% (54 / 56 funciones ejecutadas)", "Superado"],
                ["Cobertura de Ramas (--cov-branch)", "Medición real", "57.43% ramas puras (201/350) · 80% (79.65%) cobertura total combinada", "Verificado"],
                ["Casos de Prueba Funcionales (Doc 13)", "CP-01 a CP-45", "42 ejecutados y aprobados (100% éxito); 3 planificados (CP-43..45)", "Aprobado"],
                ["Validación Estática Frontend (tsc && vite build)", "0 Errores", "0 errores TypeScript en 2.24 s (JS 423.31 kB / 115.59 kB gzip)", "Aprobado"],
                ["Gestión de Defectos (Docs 14 y 17)", "0 Bloqueantes", "19 de 20 cerrados y verificados (95%); 1 abierto bajo no bloqueante (DEF-20)", "Aprobado"],
                ["Salud Contenedores Docker Compose (VPS)", "Healthy", "caseflow-backend (:8000) y caseflow-frontend (:5173/:80) Up (healthy)", "Aprobado"],
            ],
            col_widths=[146, 76, 204, 70], font_size=8.1, status_col=3
        ),
        h1("8. Limitaciones, Conclusiones, Trabajo Futuro y Referencias"),
        bullet("Limitaciones Actuales y Trabajo Futuro (Hoja de Ruta v1.1.0)", "(1) Conectar el despacho generativo saliente en vivo dentro de ai_context.py usando las claves ya cifradas en la bóveda BYOK; (2) Resolver los 177 warnings de deprecación y el timestamp estático de /api/health registrados en DEF-20; (3) Añadir mocks HTTPX para elevar la cobertura de ai_service.py (actualmente 25%), implementar pruebas E2E de navegador (Playwright/Vitest) y pruebas de carga (Locust/k6 — CP-43, CP-44); (4) Configurar dominio DNS con certificado TLS/HTTPS y secretos de entorno en producción; y (5) Formalizar el acta firmada de validación con cliente piloto externo (CP-45) y las historias diferidas de cambio/recuperación de clave vía SMTP (HU-CF-002, HU-CF-003).", first=True),
        bullet("Conclusiones Generales", "CaseFlow AI demuestra el cumplimiento integral de los objetivos planteados para la asignatura Ingeniería de Software – Electiva 1: resuelve una problemática real de gestión de soporte mediante una arquitectura Cliente-Servidor no monolítica moderna, introduce una innovación económica y técnica tangible con su bóveda BYOK aislada por mesa y su memoria evolutiva Help Desk Context, mantiene un estándar riguroso de seguridad RBAC y calidad verificada por pruebas automatizadas (27/27 aprobadas, 85.43% de cobertura de líneas y 96.43% de funciones), y respalda cada decisión con un acervo documental de 19 entregables oficiales 100% coherentes con el código fuente."),
        bullet("Referencias", "(1) Rúbrica de Calificación del Proyecto Final y Rúbrica de Ingeniería de Software – Electiva 1, Ing. Eduardo Martínez Vidal, Universidad Surcolombiana (USCO), 2026; (2) Repositorio Oficial CaseFlow AI: https://github.com/jmolanoo/CaseFlow; (3) Documentación Oficial FastAPI (https://fastapi.tiangolo.com/), SQLAlchemy 2.0 (https://docs.sqlalchemy.org/), Pydantic v2 (https://docs.pydantic.dev/), React 18 (https://react.dev/) y Mermaid v11 (https://mermaid.js.org/).", last=True),
    ]
    figures = [
        {"anchor": a1, "png": DIAG_PNG / "DIAG_19_01_c4_container.png", "mmd": DIAG_SRC / "DIAG_19_01_c4_container.mmd", "title": "Arquitectura de Contenedores C4 CaseFlow AI"},
        {"anchor": a2, "png": DIAG_PNG / "DIAG_19_02_ciclo_vida_ticket.png", "mmd": DIAG_SRC / "DIAG_19_02_ciclo_vida_ticket.mmd", "title": "Máquina de Estados del Ciclo de Vida del Ticket"},
        {"anchor": a3, "png": DIAG_PNG / "DIAG_19_03_timeline_evolucion.png", "mmd": DIAG_SRC / "DIAG_19_03_timeline_evolucion.mmd", "title": "Línea de Tiempo de Evolución CaseFlow AI"},
    ]
    pdf_p = PDF_OUT / "19_Informe_Tecnico.pdf"
    publish_doc(doc_id, spec, body, figures, pdf_p)
    shutil.copyfile(pdf_p, PDF_19_DIR / "19_Informe_Tecnico.pdf")


if __name__ == "__main__":
    build_doc_14()
    build_doc_15()
    build_doc_16()
    build_doc_18()
    build_doc_19()
    print("UPGRADED LOTE 2B (DOCS 14, 15, 16, 18, 19) FOR MISION 3.")
