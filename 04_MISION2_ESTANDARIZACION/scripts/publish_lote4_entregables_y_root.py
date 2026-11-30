#!/usr/bin/env python3
"""
Lote 4 — Estandarización integral de Entregables de Desarrollo (Sprints 1–4 + Informe Auditoría RBAC)
y reemplazo quirúrgico de los 4 bloques Mermaid en el documento raíz 'Guión y Showcase Técnico de Triggers en PostgreSQL'.
- Elimina 100% de sintaxis Markdown cruda en Sprint 1 y 100% de código Mermaid en Sprint 2 (GDoc, DOCX y PDFs).
- Convierte tablas ASCII en tablas reales en Informe de Auditoría RBAC e integra DIAG_AUD_01_flujo_rbac.png.
- Exporta versiones DOCX y PDF coherentes y las actualiza en sitio en Google Drive y en 03_ENTREGABLES_PDF/.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gdocs_master_builder import (
    publish_doc, h1, h2, h3, para, callout, bullet, bullet_plain, code_block, table, figure_placeholder, run_cmd
)

DIAG_PNG = Path("/home/molano/CaseFlow/04_MISION2_ESTANDARIZACION/03_DIAGRAMAS_MERMAID/rendered")
DIAG_SRC = Path("/home/molano/CaseFlow/04_MISION2_ESTANDARIZACION/03_DIAGRAMAS_MERMAID/sources")
BKP_ENT = Path("/home/molano/CaseFlow/04_MISION2_ESTANDARIZACION/00_BACKUP_ORIGINAL_2026-11-21/Entregables")
OUT_L4 = Path("/home/molano/CaseFlow/04_MISION2_ESTANDARIZACION/04_DOCS_INTERVENIDOS/LOTE_4_ENTREGABLES")
LOCAL_ENT = Path("/home/molano/CaseFlow/03_ENTREGABLES_PDF")
OUT_L4.mkdir(parents=True, exist_ok=True)


def export_and_sync_gdoc(doc_id: str, stem: str, drive_pdf_ids: list[str], drive_docx_ids: list[str], local_pdf_names: list[str] | None = None, local_docx_names: list[str] | None = None):
    pdf_p = OUT_L4 / f"{stem}.pdf"
    docx_p = OUT_L4 / f"{stem}.docx"
    run_cmd(["gdrive", "readonly", "export", doc_id, str(pdf_p), "--format", "pdf"])
    run_cmd(["gdrive", "readonly", "export", doc_id, str(docx_p), "--format", "docx"])
    for pid in drive_pdf_ids:
        run_cmd(["gdrive", "mutate", "update", pid, str(pdf_p)])
    for did in drive_docx_ids:
        run_cmd(["gdrive", "mutate", "update", did, str(docx_p)])
    for ln in (local_pdf_names or []):
        shutil.copyfile(pdf_p, LOCAL_ENT / ln)
    for ln in (local_docx_names or []):
        shutil.copyfile(docx_p, LOCAL_ENT / ln)
    print(f"SYNCED ENTREGABLE {stem}: pdfs={len(drive_pdf_ids)}, docxs={len(drive_docx_ids)}")


def build_sprint_1():
    doc_id = "1JdxlqW_zX7cEbprsIGQ0SMUpK-NPQrAAZWQjPlXH9fA"
    spec = {
        "code": "CF-ENT-S1",
        "title": "Entregable Oficial Sprint 1 — Fundaciones y Bóveda BYOK",
        "category": "Entregable Incremental de Desarrollo (Sprint 1)",
        "version": "2.0",
        "date": "21 de noviembre de 2026 (Cierre técnico: 03/11/2026)",
        "status": "Aprobado — Quality Gate [VEREDICTO: APROBADO 100%]",
        "version_history": [
            ["1.0", "03/11/2026", "Danna Palencia & Jairo Molano", "Cierre técnico Sprint 1: Autenticación JWT, Onboarding Wizard, Bóveda BYOK y Docker Compose.", "Base Verificada"],
            ["2.0", "21/11/2026", "Danna Palencia & Jairo Molano", "Estandarización Misión 2: corrección de formato Markdown crudo escapado hacia Plantilla Maestra unificada y diagrama C4 Context.", "Vigente"],
        ],
    }
    a1, f1_ops = figure_placeholder(1, "Diagrama de Contexto del Sistema (C4 Context) de la plataforma multi-tenant CaseFlow AI.", "Elaboración propia")
    body = [
        h1("1. Guía de Ejecución y Visualización en Contenedores Docker"),
        para("Para levantar la plataforma completa en contenedores de forma inmediata y visualizarla en el navegador se dispone de orquestación nativa mediante Docker Compose y un modo alternativo local sin contenedores."),
        h2("1.1. Comando Único Docker Compose (Recomendado)"),
        para("Desde la raíz del repositorio CaseFlow, ejecutar:"),
        *code_block(["docker compose up -d --build", "# Equivalente mediante script de arranque:", "./start.sh"]),
        para("Este comando construye y orquesta automáticamente los dos microservicios desacoplados:"),
        bullet("Contenedor caseflow-backend (FastAPI + Uvicorn + Python 3.12-slim)", "Expuesto en el puerto 8000; inicializa la base de datos SQLite y la Bóveda Criptográfica Fernet/AES, integrando sonda de salud en /api/health.", first=True),
        bullet("Contenedor caseflow-frontend (Nginx Alpine + React 18 SPA + Vite)", "Expuesto en los puertos 5173 y 80; actúa como proxy inverso nativo hacia /api/ eliminando conflictos de CORS.", last=True),
        table(
            ["Punto de Acceso Operativo", "URL de Referencia", "Descripción"],
            [
                ["Interfaz Web SPA Trimodal", "http://localhost:5173", "Aplicación cliente React 18 (Claro / Oscuro / AMOLED)."],
                ["Documentación Swagger / OpenAPI", "http://localhost:8000/api/docs", "Contratos interactivos OpenAPI 3.1."],
                ["Sonda de Salud Operativa", "http://localhost:8000/api/health", "Verificación de estado de servicio (HTTP 200)."],
            ],
            col_widths=[145, 165, 186], font_size=8.8
        ),
        h2("1.2. Ejecución Local Nativa y Flujo Guiado de Demostración"),
        para("Como alternativa sin Docker, ./start.sh native levanta Uvicorn (--reload en :8000) y Vite Dev Server (:5173). La Figura 1 contextualiza la arquitectura general entregada en este primer incremento."),
        *f1_ops,
        bullet("1. Exploración de la Landing Page Trimodal", "Conmutación en vivo entre Modo Claro (#FFFFFF), Oscuro Neutro y AMOLED (#000000) con diseño Software Craft.", first=True),
        bullet("2. Registro e Inicio de Sesión Real (JWT + Bcrypt)", "Creación de cuenta corporativa con hashing Bcrypt y emisión de token Bearer JWT."),
        bullet("3. Prueba de Bóveda de Conexión IA (BYOK Vault)", "Selección de proveedor (Google Gemini recomendado), validación con clave real o sintética test-gemini-demo-key, medición de latencia en ms y cifrado en reposo."),
        bullet("4. Creación de Mesa mediante Onboarding Wizard (4 Pasos)", "Identidad y slug único, catálogo de categorías, matriz de prioridades con horas límite SLA y confirmación atómica.", last=True),
        h1("2. Avances Realizados en la Documentación (Matriz de 19 Entregables — Corte Sprint 1)"),
        table(
            ["#", "Documento de la Rúbrica", "Artefacto Base Sprint 1", "Avance Verificado en Sprint 1"],
            [
                ["01", "Propuesta", "CF - PMO-Modelo Propuesta.docx", "Justificación SPOC multi-tenant, BYOK y alcance a noviembre de 2026."],
                ["02", "Prototipo bajo componentes", "02 - Prototipo Bajo Componentes", "Arquitectura de componentes React, sistema trimodal y Bento Grid."],
                ["03", "Documento de requerimientos", "CF - PMOI-Documento de requerimientos.docx", "Línea base RF-01 a RF-15 y RNF-01 a RNF-10."],
                ["04", "Historias de usuario & Gherkin", "CF - Historias Usuario.xls.xlsx", "36 historias iniciales con criterios Dado / Cuando / Entonces."],
                ["05", "Product Backlog", "CF - Product Backlog.xlsx", "Estimaciones en puntos de historia y plan de 4 sprints."],
                ["06", "Lista de tareas", "CF - Lista de tareas.xlsx", "Tareas de Sprint 1 marcadas como terminadas."],
                ["07", "Diagrama de clases", "07 - Diagrama de Clases", "Clases de dominio, ORM SQLAlchemy y DTOs Pydantic."],
                ["08", "Casos de uso", "CF - PMO-Casos de Uso.docx", "Especificación tabular y textual por módulos."],
                ["09", "Modelo Relacional", "09 - Modelo Relacional", "Esquema relacional con claves foráneas e índices."],
                ["10", "Diagrama de despliegue", "10 - Diagrama de Despliegue", "Topología cliente-servidor, puertos y nodos BYOK."],
                ["11–13", "Plan, Informe y Casos de Prueba", "Formatos PMO QA", "Estrategia TDD y 18 casos iniciales (CP-01 a CP-18 PASSED)."],
                ["14–17", "Errores, Pruebas Unidad y Cobertura", "Documentos QA Sprint 1", "18/18 pruebas Pytest aprobadas en 4.35 s, 90% cobertura, DEF-01 cerrado."],
                ["18–19", "Integración IA e Informe Técnico", "Documentos 18 y 19", "Análisis BYOK, prompts, costo $0 USD, SDD y TDD."],
            ],
            col_widths=[34, 118, 134, 210], font_size=8.1
        ),
        h1("3. Certificación de Calidad (Quality Gate Sprint 1)"),
        callout("Veredicto Quality Gate — Sprint 1", "Suite de Pruebas: 18/18 aprobadas (0 fallidas) · Cobertura Backend: 90% (>80%) · Equipo: Danna Nerieth Palencia & Jairo Molano Salgado · Product Owner: Ing. Eduardo Martínez Vidal · [VEREDICTO: APROBADO 100%]."),
    ]
    figs = [{"anchor": a1, "png": DIAG_PNG / "DIAG_01_01_c4_context.png", "mmd": DIAG_SRC / "DIAG_01_01_c4_context.mmd", "title": "C4 Context CaseFlow AI"}]
    publish_doc(doc_id, spec, body, figs)
    export_and_sync_gdoc(doc_id, "Entregable_Sprint_1_CaseFlow", ["1HGKtxuQSPyAY1OlQBkqt_LWoQsJ6t6dn"], [], ["entregable sprint 1.pdf"], [])


def build_sprint_2():
    doc_id = "1FiQEO-1Qv-XeMtAvxmr3TIkd774FWDr_A8rue14zTHE"
    spec = {
        "code": "CF-ENT-S2",
        "title": "Entregable Oficial Sprint 2 (v2.0) — Pulido UX, Tickets y Memoria Viva",
        "category": "Entregable Incremental de Desarrollo (Sprint 2)",
        "version": "3.0",
        "date": "21 de noviembre de 2026 (Cierre técnico: 03/11/2026)",
        "status": "Aprobado — Quality Gate v2 [VEREDICTO: APROBADO 100%]",
        "version_history": [
            ["1.0", "03/11/2026", "Danna Palencia & Jairo Molano", "Cierre inicial Sprint 2: ciclo de tickets, SLAs y Help Desk Context.", "Superada"],
            ["2.0", "03/11/2026", "Danna Palencia & Jairo Molano", "Ciclo de pulido integral Software Craft, tipografía Google Sans y sincronización PMO.", "Base Verificada"],
            ["3.0", "21/11/2026", "Danna Palencia & Jairo Molano", "Estandarización Misión 2: eliminación total de bloques Mermaid crudos (GDoc, DOCX y PDFs) y reemplazo por imágenes renderizadas 3x.", "Vigente"],
        ],
    }
    a1, f1_ops = figure_placeholder(1, "Flujo operativo del Ciclo de Vida del Ticket, cálculo automático de SLAs e ingesta a la Memoria Viva.", "Reemplaza bloque Mermaid original de Sprint 2")
    a2, f2_ops = figure_placeholder(2, "Arquitectura desacoplada de Memoria de Soporte (Help Desk Context) y Bóveda BYOK del Sprint 2.", "Reemplaza bloque Mermaid original de Sprint 2")

    body = [
        h1("1. Resumen Ejecutivo del Sprint 2"),
        para("El presente entregable documenta el cierre consolidado y el ciclo exhaustivo de pulido realizado sobre la plataforma CaseFlow AI. Durante esta iteración se completó la transición hacia un producto comercial de clase profesional, erradicando etiquetas académicas de la interfaz de usuario, adoptando tipografía Google Sans con acentos cursivos, estandarizando la paleta Duo-Tone trimodal y sincronizando el 100% de las plantillas PMO sin marcadores de posición."),
        h1("2. Pulido de Producto y Excelencia en la Experiencia de Usuario"),
        bullet("2.1. Eliminación de Etiquetas Académicas", "Se limpió integralmente la interfaz pública y los placeholders de formularios ('Tu nombre completo', 'nombre@empresa.com'), incorporando un footer comercial SaaS.", first=True),
        bullet("2.2. Propuesta de Valor Comercial", "Se sustituyó la jerga técnica visible al cliente por beneficios operativos claros: 'Conexión de Modelos de IA Privados', 'Memoria de Soporte Viva' y 'Cumplimiento de SLAs'."),
        bullet("2.3. Tipografía Unificada", "Purga estricta de fuentes monoespaciadas (font-mono) en la interfaz general, adoptando Google Sans y tipografía cursiva estética para acentos."),
        bullet("2.4. Paleta Trimodal y Duo-Tone", "Corrección del fondo azulado en Modo Oscuro hacia grises neutros (#121214/#18181b) con acento Salmón (#F43F5E) y regla Duo-Tone (Negro en claro, Blanco en oscuro/AMOLED)."),
        bullet("2.5. Ergonomía de Formularios", "Creación de .craft-input-with-icon (padding izquierdo 2.75rem e íconos centrados) resolviendo el solapamiento con placeholders (DEF-04)."),
        bullet("2.6. Estética Bento Grid y Micro-interacciones", "Tarjetas con esquinas rounded-2xl, bordes hairline precisos, cursor-pointer y transiciones suaves (duration-200).", last=True),
        h1("3. Estado de Formatos Oficiales PMO en Google Drive (Corte Sprint 2)"),
        table(
            ["Entregable Rúbrica", "Plantilla Oficial PMO", "Estado en Corte Sprint 2"],
            [
                ["01. Propuesta de Servicios", "01 - PMO-Modelo Propuesta.docx", "100% Diligenciado (Sin placeholders)"],
                ["03. Requerimientos de SW", "03 - PMOI-Documento de requerimientos.docx", "100% Diligenciado (RF y RNF actualizados)"],
                ["04. Historias de Usuario", "04 - Historias de Usuario.xlsx", "100% Diligenciado (36 HUs con Gherkin)"],
                ["05. Product Backlog", "05 - Product Backlog.xlsx", "100% Diligenciado (Backlog clasificado)"],
                ["06. Lista de Tareas Iteración", "06 - Lista de Tareas de la Iteración.xlsx", "100% Diligenciado (144 tareas trazadas)"],
                ["08. Casos de Uso", "08 - PMO-Casos de Uso.docx", "100% Diligenciado (CU-01 a CU-08)"],
                ["11–12. Plan e Informe de Pruebas", "11 y 12 - Formatos PMO QA", "100% Diligenciado (20 tests passed, 88% cov)"],
                ["13 y 17. Casos de Prueba y Errores", "13 y 17 - Libros Excel PMO", "100% Diligenciado (CP-01..26 OK; DEF-01..09 cerrados)"],
            ],
            col_widths=[145, 185, 166], font_size=8.4, status_col=2
        ),
        h1("4. Arquitectura de Pruebas y Diagramas del Sprint 2"),
        h2("4.1. Resumen de Pruebas Automatizadas (Pytest + FastAPI)"),
        table(
            ["Indicador Sprint 2", "Resultado Verificado", "Estado"],
            [
                ["Total de Pruebas Ejecutadas", "20 passed / 0 failed (6.23 segundos)", "Aprobado"],
                ["Declaraciones Analizadas", "790 sentencias de código backend", "Verificado"],
                ["Cobertura de Código Alcanzada", "88% (supera límite exigido >80%)", "Superado"],
                ["Módulos al 100%", "main.py, models.py, schemas.py, routers/auth.py, crypto_service.py", "Aprobado"],
            ],
            col_widths=[155, 265, 76], font_size=8.8, status_col=2
        ),
        h2("4.2. Diagrama de Flujo: Ciclo de Vida del Ticket y SLA"),
        para("La Figura 1 ilustra el flujo end-to-end del ciclo de vida del ticket incorporado en el Sprint 2, integrando la ramificación entre asistencia IA y clasificación manual, el cálculo automático de SLAs y la retroalimentación hacia la memoria viva."),
        *f1_ops,
        h2("4.3. Diagrama de Arquitectura: Memoria de Soporte y BYOK"),
        para("La Figura 2 muestra el acoplamiento limpio entre el cliente SPA trimodal, los módulos del servidor FastAPI (REST/RBAC, bóveda cifrada, temporizadores SLA y memoria Markdown) y los proveedores privados BYOK."),
        *f2_ops,
        h1("5. Guía de Despliegue y Acta de Certificación Quality Gate"),
        *code_block(["docker compose up -d --build   # o ./start.sh", "# SPA: http://localhost:5173 | OpenAPI: http://localhost:8000/api/docs | Salud: /api/health"]),
        callout("Acta de Certificación Quality Gate (Sprint 2)", "Certificamos que la plataforma CaseFlow AI y su acervo documental satisfacen el 100% de los criterios funcionales, Gherkin, estética Duo-Tone y arquitectura del Sprint 2. Product Owner: Ing. Eduardo Martínez Vidal [APROBADO] · Equipo: Danna Nerieth Palencia & Jairo Molano Salgado [APROBADO] · [VEREDICTO: APROBADO 100%]."),
    ]
    figs = [
        {"anchor": a1, "png": DIAG_PNG / "DIAG_ENT2_01_flujo_ticket_sla_s2.png", "mmd": DIAG_SRC / "DIAG_ENT2_01_flujo_ticket_sla_s2.mmd", "title": "Ciclo de Vida del Ticket y SLA Sprint 2"},
        {"anchor": a2, "png": DIAG_PNG / "DIAG_ENT2_02_arq_byok_sprint2.png", "mmd": DIAG_SRC / "DIAG_ENT2_02_arq_byok_sprint2.mmd", "title": "Arquitectura Memoria de Soporte y BYOK Sprint 2"},
    ]
    publish_doc(doc_id, spec, body, figs)
    export_and_sync_gdoc(
        doc_id, "Entregable_Sprint_2_CaseFlow",
        ["1ZaQxV1cZ6CwOvP8O9IS7jb_N8L0CnCNC", "1xLIigZEnmCUD1Nw8dkXDO88QOWTongOV"],
        ["1HUaXWLubT8NG2HwGVRF8yUHpLE_PEaQd"],
        ["entregable sprint 2.pdf", "entregable_sprint_2_v2.pdf"],
        []
    )


def build_sprint_3():
    doc_id = "1m2B4J8hRHFOaCIRTaSRlIM4X3k5Me9SEC0LLbRSK24A"
    spec = {
        "code": "CF-ENT-S3",
        "title": "Entregable Oficial Sprint 3 — Consola de Agente, Copiloto y Gobernanza IA",
        "category": "Entregable Incremental de Desarrollo (Sprint 3)",
        "version": "2.0",
        "date": "21 de noviembre de 2026 (Cierre técnico: 03/11/2026)",
        "status": "Aprobado — Quality Gate [VEREDICTO: APROBADO 100%]",
        "version_history": [
            ["1.0", "03/11/2026", "Danna Palencia & Jairo Molano", "Cierre técnico Sprint 3: Copiloto contextual, filtros SLA, aprendizaje dinámico y matriz de 5 toggles RBAC.", "Base Verificada"],
            ["2.0", "21/11/2026", "Danna Palencia & Jairo Molano", "Estandarización Misión 2: Plantilla Maestra unificada, preservación íntegra de los 6 flujos guiados y matriz de 19 entregables, y diagrama de Gobernanza IA RBAC.", "Vigente"],
        ],
    }
    a1, f1_ops = figure_placeholder(1, "Árbol de decisión de Gobernanza de IA RBAC y control Human-in-the-Loop implementado en Sprint 3.", "Fuente: backend/app/routers/ai_context.py")
    body = [
        h1("1. Guía de Ejecución y Demostración en Contenedores Docker (GitHub Codespaces / Linux)"),
        para("Para levantar la plataforma completa con la totalidad de capacidades de los Sprints 1, 2 y 3:"),
        h2("1.1. Comando Único Docker Compose (Recomendado)"),
        para("Desde la raíz del proyecto (CaseFlow), ejecuta:"),
        *code_block(["docker compose up -d --build", "# Equivalente mediante script de arranque:", "./start.sh"]),
        para("Este comando orquesta automáticamente la construcción y ejecución de los dos microservicios:"),
        bullet("1. Contenedor caseflow-backend (FastAPI + Uvicorn + Python 3.12-slim)", "Expuesto en el puerto 8000. Inicializa la base de datos relacional SQLite y la Bóveda Criptográfica (Fernet/AES) con sonda de salud integrada (/api/health). Enrutadores activos: /api/auth (autenticación JWT con Bcrypt), /api/desks (mesas multi-tenant, catálogos y membresías), /api/desks/{slug}/tickets (ciclo de vida, reasignación, filtros avanzados y temporizadores SLA), /api/desks/{slug}/context (Help Desk Context, ingesta retrospectiva y aprendizaje dinámico al resolver), /api/desks/{slug}/ai/toggles (matriz de gobierno IA RBAC) y /api/desks/{slug}/tickets/{code}/copilot/* (sugerencia de respuestas, diagnóstico con incidentes similares y resumen ejecutivo).", first=True),
        bullet("2. Contenedor caseflow-frontend (Nginx Alpine + React 18 SPA + Vite)", "Expuesto en el puerto 5173 (y mapeado al puerto 80). Servidor web Nginx con proxy inverso optimizado hacia /api/ en el backend e interfaz con fidelidad estética Software Craft / Linear trimodal (Claro, Oscuro Neutro y AMOLED).", last=True),
        table(
            ["Punto de Acceso Operativo", "URL Verificada", "Propósito"],
            [
                ["Interfaz Web del Usuario (SPA Trimodal)", "http://localhost:5173", "Aplicación cliente React 18 (o puerto redirigido)."],
                ["Documentación Swagger / OpenAPI Interactiva", "http://localhost:8000/api/docs", "Especificación OpenAPI 3.1 interactiva."],
                ["Sonda de Salud Operativa", "http://localhost:8000/api/health", "Healthcheck de disponibilidad del backend."],
            ],
            col_widths=[165, 160, 171], font_size=8.6
        ),
        h2("1.2. Flujo Guiado de Demostración del Sprint 3"),
        para("Una vez abierta la aplicación en el navegador (http://localhost:5173), la demostración cubre seis (6) escenarios interactivos:"),
        bullet("Paso 1 — Consola del Agente de Soporte con Métricas y Filtros de SLA", "Inicia sesión e ingresa al Workspace. Visualiza el Panel de Métricas Operativas (Total de Casos, En Atención, Casos Resueltos y Cumplimiento SLA) y prueba los filtros multifacéticos por Estado (Todos, Abiertos, En Progreso, En Espera, Resueltos), Categoría, Prioridad y Evaluación SLA: A Tiempo, En Riesgo (< 4 horas restantes) y Vencidos.", first=True),
        bullet("Paso 2 — Reasignación Rápida de Tickets ('Tomar Caso / Asignarme')", "Abre cualquier ticket sin asignar y pulsa 'Tomar Caso (Asignarme)'; el sistema asigna el ticket al especialista actual y registra un evento de trazabilidad en el hilo cronológico."),
        bullet("Paso 3 — Copiloto de Soporte Contextual en el Detalle del Ticket", "Utiliza la barra de acción del Copiloto: (a) Sugerir Respuesta (grounded en la categoría y Help Desk Context, con botón 'Insertar en Respuesta'); (b) Diagnóstico Técnico y Casos Similares (causa raíz probable, lista de verificación numerada e incidentes históricos similares); y (c) Resumen Ejecutivo (síntesis en viñetas de hilos extensos)."),
        bullet("Paso 4 — Flujo de Resolución con Aprendizaje Dinámico en Memoria", "Selecciona el estado 'Resuelto y Cerrado' para desplegar 'Diagnóstico de Cierre y Aprendizaje Activo', ingresa la causa y solución aplicada (ej. 'Se reconfiguró el servidor proxy y se renovaron los certificados TLS') y pulsa 'Confirmar Cierre y Enriquecer Memoria', inyectando el aprendizaje en Help Desk Context e incrementando su versión automáticamente."),
        bullet("Paso 5 — Consola de Administración con Editor y Vista Previa de Memoria", "En la pestaña 'Memoria de Soporte', alterna entre Editor Markdown y Vista Previa Formateada; como administrador, utiliza 'Re-indexar Casos' para lanzar la síntesis retrospectiva."),
        bullet("Paso 6 — Matriz de Gobernanza de IA y Control por Rol (RBAC)", "En la pestaña 'Gobernanza & SLAs', administra la matriz bento para las 5 capacidades: (1) Sugerencia en Radicación, (2) Copiloto de Respuestas Técnicas, (3) Diagnóstico y Casos Similares, (4) Aprendizaje Dinámico al Resolver y (5) Resumen Ejecutivo de Casos, activando o pausando permisos por rol (Solicitante, Agente, Administrador) con persistencia atómica.", last=True),
        para("La Figura 1 detalla la arquitectura de control RBAC y supervisión humana obligatoria que protege cada capacidad de IA implementada en el Sprint 3."),
        *f1_ops,
        h1("2. Avances Realizados en la Documentación (Matriz Completa de 19 Entregables — Sprint 3)"),
        para("De acuerdo con la rúbrica oficial de Ingeniería de Software – Electiva 1 supervisada por el docente Ing. Eduardo Martínez Vidal, se sincronizaron los 19 artefactos documentales:"),
        table(
            ["#", "Documento de la Rúbrica", "Archivo Oficial Diligenciado", "Estado y Avances en Sprint 3"],
            [
                ["01", "Propuesta", "CF - PMO-Modelo Propuesta.docx", "Completado: Alcance consolidado del sistema multi-tenant y arquitectura BYOK sin costos de servidor."],
                ["02", "Prototipo bajo componentes", "02_Prototipo_Bajo_Componentes_CaseFlow_AI.docx", "Actualizado: Componentes de consola de agente, copiloto contextual y matriz RBAC de gobierno."],
                ["03", "Documento de requerimientos", "CF - PMOI-Documento de requerimientos.docx", "Actualizado: RF-10 (Copiloto Contextual), RF-11 (Gobernanza RBAC), RF-12 (Aprendizaje Dinámico)."],
                ["04", "Historias de usuario & Gherkin", "CF - Historias Usuario.xls.xlsx", "Actualizado: Criterios formales Dado / Cuando / Entonces para Copiloto, Matriz RBAC y Reasignación."],
                ["05", "Pila del producto (Backlog)", "CF - PMOInformatica Plantilla de Product Backlog.xlsx", "Actualizado: Historias de Sprint 3 marcadas como terminadas tras validación integral."],
                ["06", "Lista de tareas de iteración", "CF - PMOInformatica Plantilla Scrum Lista de tareas...xlsx", "Actualizado: Tareas de Sprint 3 completadas al 100% por el equipo conjunto."],
                ["07", "Diagrama de clases", "07_Diagrama_Clases_CaseFlow_AI_Estructurado.drawio", "Actualizado: Entidad AIFeatureToggle, esquemas de Copiloto y relaciones con HelpDeskContext."],
                ["08", "Casos de uso", "CF - PMO-Casos de Uso.docx", "Actualizado: Casos de uso de Asistencia por Copiloto, Configuración RBAC y Cierre con Aprendizaje."],
                ["09", "Modelo Relacional", "09_Modelo_Relacional_CaseFlow_AI_Bien_Estructurado.drawio", "Actualizado: Tabla ai_feature_toggles y llaves foráneas asociadas."],
                ["10", "Diagrama de despliegue", "10_Diagrama_Despliegue_CaseFlow_AI.md", "Completado: Topología contenerizada con orquestación Docker Compose y proxy Nginx."],
                ["11", "Plan de pruebas", "CF - PMO-Plan de Pruebas de Software.docx", "Actualizado a v3.0: Cobertura de Copiloto, Matriz RBAC, Aprendizaje Dinámico y filtros SLA."],
                ["12", "Informe de pruebas", "CF - Informe-Pruebas-SW.docx", "Actualizado a v3.0: 23/23 pruebas unitarias y de integración aprobadas (100% passing)."],
                ["13", "Casos de prueba", "CF - PMO- Casos de Prueba.xls.xlsx", "Actualizado: Casos CP-21 a CP-30 incorporados para Copiloto, RBAC y monitoreo de SLA."],
                ["14", "Informe de errores", "CF - Reporte_Errores_SW.xlsx", "Actualizado: Defectos DEF-13 a DEF-15 tabulados y marcados como cerrados/resueltos."],
                ["15", "Pruebas de unidad", "15_Pruebas_de_Unidad_CaseFlow_AI.md", "Actualizado: Evidencia formal de ejecución de Pytest con suite test_copilot_and_gov.py."],
                ["16", "Informe de cobertura", "16_Informe_Cobertura_CaseFlow_AI.md", "Actualizado: Cobertura certificada en 88% sobre 973 sentencias de código."],
                ["17", "Reporte de errores", "CF - Reporte_Errores_SW.xlsx", "Actualizado: Cierre total de defectos y trazabilidad verificada."],
                ["18", "Integración IA (Obligatorio)", "18_Integracion_IA_CaseFlow_AI.md", "Actualizado: Arquitectura BYOK, prompts de sugerencia, higiene de contexto, mitigación de alucinaciones y costo $0."],
                ["19", "Informe técnico", "19_Informe_Tecnico_CaseFlow_AI.md", "Actualizado: Arquitectura Cliente-Servidor desacoplada, TDD, SDD y diseño Software Craft trimodal."],
            ],
            col_widths=[24, 98, 146, 228], font_size=7.6
        ),
        h1("3. Certificación de Calidad (Quality Gate Sprint 3)"),
        bullet("Docente Supervisor y Product Owner", "Ing. Eduardo Martínez Vidal | Equipo de Desarrollo: Danna Nerieth Palencia & Jairo Molano Salgado (Ingeniería conjunta).", first=True),
        bullet("Suite de Pruebas Automatizadas", "23/23 pruebas aprobadas (0 fallidas, 100% de éxito) incluyendo test_copilot_and_gov.py."),
        bullet("Cobertura de Código Backend", "88% verificado (973 sentencias analizadas con Pytest)."),
        bullet("Compilación Frontend", "TypeScript strict + Vite build limpio (0 errores, 0 advertencias)."),
        bullet("Control de Roles (RBAC) y Aprendizaje Continuo", "Verificación estricta de permisos para Solicitantes, Agentes y Administradores; enriquecimiento automático de la base de conocimiento con cada diagnóstico de cierre."),
        bullet("Estética Visual Software Craft", "Sistema trimodal Duo-Tone estricto, 100% libre de clichés de IA y sin referencias universitarias en la UI comercial.", last=True),
        callout("Veredicto Final — Quality Gate Sprint 3", "[VEREDICTO: APROBADO 100%] — Todos los criterios funcionales, técnicos y documentales del Sprint 3 verificados."),
    ]
    figs = [{"anchor": a1, "png": DIAG_PNG / "DIAG_18_03_gobernanza_ia_flujo.png", "mmd": DIAG_SRC / "DIAG_18_03_gobernanza_ia_flujo.mmd", "title": "Flujo de Gobernanza IA RBAC Sprint 3"}]
    publish_doc(doc_id, spec, body, figs)
    export_and_sync_gdoc(
        doc_id, "Entregable_Sprint_3_CaseFlow",
        ["1eoteSBJ5mbMVb1npWVil3chPz0PNlVFC"],
        ["1ChwM46WlPRVYUTq5RekJBVpMSsvUVzA5"],
        ["entregable_sprint_3.pdf"],
        ["Entregable_Sprint_3_CaseFlow.docx"]
    )


def build_sprint_4():
    doc_id = "1Zb91rsV8seAur2ug9ykbO4T-ziooWYl44bebGGzw7F0"
    spec = {
        "code": "CF-ENT-S4",
        "title": "Entregable Oficial Sprint 4 — Multi-Tenancy, Invitaciones y BYOK por Mesa",
        "category": "Entregable Incremental de Desarrollo (Sprint 4)",
        "version": "2.0",
        "date": "21 de noviembre de 2026 (Cierre técnico: 03/11/2026)",
        "status": "Aprobado — Quality Gate v2 [VEREDICTO: APROBADO 100%]",
        "version_history": [
            ["1.0", "03/11/2026", "Danna Palencia & Jairo Molano", "Cierre técnico Sprint 4: Mis Mesas de Ayuda, invitaciones multi-rol, gestión de miembros y Bóveda BYOK aislada por mesa.", "Base Verificada"],
            ["2.0", "21/11/2026", "Danna Palencia & Jairo Molano", "Estandarización Misión 2: Plantilla Maestra unificada y diagrama arquitectónico de Bóveda BYOK aislada.", "Vigente"],
        ],
    }
    a1, f1_ops = figure_placeholder(1, "Arquitectura desacoplada de Bóveda BYOK aislada por Mesa de Ayuda introducida en Sprint 4.", "Fuente: backend/app/routers/ai_vault.py")
    body = [
        h1("1. Guía de Ejecución y Despliegue Consolidado (Sprints 1–4)"),
        para("El comando único docker compose up -d --build (o ./start.sh) levanta la plataforma integral con todas las capacidades acumuladas de los cuatro sprints: autenticación JWT, mesas multi-tenant, enlaces de invitación personalizados (/api/desks/join y /invitations), administración granular de miembros (/members), bóveda BYOK aislada por mesa (?desk_slug=), motor de tickets/SLAs, memoria contextual y matriz RBAC de IA."),
        h1("2. Nuevas Funcionalidades Clave del Sprint 4"),
        h2("2.1. Panel Principal Desacoplado: 'Mis Mesas de Ayuda'"),
        bullet("Eliminación de Bóveda Global", "Se eliminó la configuración centralizada de IA en el Dashboard general para evitar colisiones de claves y presupuestos entre organizaciones.", first=True),
        bullet("Conmutador Reactivo y Flujo ?join=", "Listado de todas las mesas del usuario con rol y métricas SLA, más JoinDeskModal con previsualización en vivo de mesa y rol antes de confirmar.", last=True),
        h2("2.2. Sistema de Enlaces de Invitación Personalizados Multi-Rol"),
        para("Los administradores crean enlaces independientes por rol (requester, agent, admin) con etiqueta descriptiva, límite opcional de usos (max_uses), caducidad configurable (expires_at) y controles de pausa, copiado al portapapeles o revocación."),
        h2("2.3. Gestión Integral de Miembros y Salvaguardas de Seguridad"),
        para("Directorio reactivo con cambio de rol en caliente, activación/desactivación inmediata (HTTP 403 a miembros suspendidos sin borrar historial) y salvaguardas que impiden degradar o eliminar al propietario (owner_id) o al último administrador activo."),
        h2("2.4. Bóveda BYOK Aislada por Mesa de Ayuda (Tenant-Isolated AI Vault)"),
        para("Cada mesa gestiona independientemente su proveedor LLM y clave API cifrada (user_ai_credentials.help_desk_id). La Figura 1 presenta la arquitectura BYOK multi-tenant resultante."),
        *f1_ops,
        h1("3. Suite de Pruebas Automatizadas y Cobertura (Corte Sprint 4)"),
        table(
            ["Métrica de Verificación Sprint 4", "Resultado Medido en Contenedor", "Estado"],
            [
                ["Pruebas Automatizadas (Pytest)", "25 / 25 PASSED (0 fallidas, 9.62 s)", "Aprobado"],
                ["Cobertura de Código Backend", "86% (1,273 sentencias evaluadas, 181 no cubiertas)", "Superado"],
                ["Nuevas Suites Incorporadas", "test_desk_ai_vault.py y test_members_and_invitations.py", "Verificado"],
                ["Documentación PMO en Drive", "Formatos PMO sincronizados con Sprint 4 (DEF-16 a DEF-19 trazados)", "Aprobado"],
            ],
            col_widths=[160, 255, 81], font_size=8.6, status_col=2
        ),
        h1("4. Veredicto Final de Calidad (Quality Gate v2 — Sprint 4)"),
        callout("Veredicto Definitivo Sprint 4", "Multi-Tenancy verificado · Aislamiento BYOK por mesa · Invitaciones multi-rol y salvaguardas de propietario · 25/25 pruebas PASSED (86% cobertura) · [VEREDICTO: APROBADO 100%]."),
    ]
    figs = [{"anchor": a1, "png": DIAG_PNG / "DIAG_18_01_arquitectura_byok.png", "mmd": DIAG_SRC / "DIAG_18_01_arquitectura_byok.mmd", "title": "Arquitectura BYOK Aislada por Mesa Sprint 4"}]
    publish_doc(doc_id, spec, body, figs)
    export_and_sync_gdoc(
        doc_id, "Entregable_Sprint_4_CaseFlow",
        ["1bx0yMPKC0as3ZfUzBGg3L7pmD21XNRWZ"],
        ["12W1rbq8Ihuy23vopYqUUYo7AP6fd4sZK"],
        ["entregable_sprint_4.pdf"],
        ["Entregable_Sprint_4_CaseFlow.docx"]
    )


def build_informe_auditoria_rbac():
    """Reconstruye Informe_Auditoria_Roles_y_Calidad_CaseFlow.docx preservando el 100% íntegro del respaldo original + Plantilla Maestra + tabla Word nativa 14 filas + DIAG_AUD_01."""
    import docx
    from docx.shared import Inches, Pt, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from standardize_word_pmo import (
        set_cell_shading, set_cell_margins, set_table_borders, set_row_cant_split, set_row_header,
        NAVY_HEX, ZEBRA_HEX, BORDER_HEX, NAVY_RGB, STEEL_RGB, SLATE_RGB, BODY_RGB, MUTED_RGB, LOGO_PATH
    )

    doc = docx.Document()
    for sec in doc.sections:
        sec.top_margin = Inches(0.75)
        sec.bottom_margin = Inches(0.75)
        sec.left_margin = Inches(0.8)
        sec.right_margin = Inches(0.8)
        # Unified institutional header & footer with page numbers
        hp = sec.header.paragraphs[0]
        hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        hr = hp.add_run("CaseFlow AI  |  CF-AUD-RBAC  |  Universidad Surcolombiana (USCO) — Electiva 1")
        hr.font.name = "Calibri"; hr.font.size = Pt(8.5); hr.font.color.rgb = MUTED_RGB
        fp = sec.footer.paragraphs[0]
        fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        fr = fp.add_run("Informe de Auditoría Técnica RBAC y Puerta de Calidad · Versión 2.0 · INNOVASOFT IX (2026) · Página ")
        fr.font.name = "Calibri"; fr.font.size = Pt(8.5); fr.italic = True; fr.font.color.rgb = MUTED_RGB
        fld = OxmlElement("w:fldSimple")
        fld.set(qn("w:instr"), "PAGE")
        fp._p.append(fld)

    def add_p(text="", size=10.2, bold=False, italic=False, color=BODY_RGB, align=WD_ALIGN_PARAGRAPH.LEFT, sb=0, sa=4, keep_next=False):
        p = doc.add_paragraph()
        p.alignment = align
        p.paragraph_format.space_before = Pt(sb)
        p.paragraph_format.space_after = Pt(sa)
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.keep_with_next = keep_next
        if text:
            r = p.add_run(text)
            r.font.name = "Calibri"; r.font.size = Pt(size); r.bold = bold; r.italic = italic; r.font.color.rgb = color
        return p

    def add_bullet(lead, rest):
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.line_spacing = 1.13
        r1 = p.add_run(lead)
        r1.font.name = "Calibri"; r1.font.size = Pt(10); r1.bold = True; r1.font.color.rgb = BODY_RGB
        r2 = p.add_run(rest)
        r2.font.name = "Calibri"; r2.font.size = Pt(10); r2.font.color.rgb = BODY_RGB
        return p

    def add_styled_table(headers, rows, status_col=None):
        t = doc.add_table(rows=1 + len(rows), cols=len(headers))
        set_table_borders(t, BORDER_HEX, sz="4")
        set_row_header(t.rows[0])
        set_row_cant_split(t.rows[0])
        for ci, h in enumerate(headers):
            c = t.rows[0].cells[ci]
            set_cell_shading(c, NAVY_HEX)
            set_cell_margins(c, 65, 65, 95, 95)
            r = c.paragraphs[0].add_run(h)
            r.font.name = "Calibri"; r.font.size = Pt(9.2); r.bold = True; r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        for ri, rdata in enumerate(rows):
            row = t.rows[ri + 1]
            set_row_cant_split(row)
            bg = ZEBRA_HEX if ri % 2 == 0 else "FFFFFF"
            for ci, val in enumerate(rdata):
                c = row.cells[ci]
                cell_bg = "E6F4EA" if (status_col == ci and "APROBADO" in val.upper()) else bg
                set_cell_shading(c, cell_bg)
                set_cell_margins(c, 55, 55, 90, 90)
                p = c.paragraphs[0]
                p.paragraph_format.space_before = Pt(1); p.paragraph_format.space_after = Pt(1); p.paragraph_format.line_spacing = 1.1
                r = p.add_run(val)
                r.font.name = "Calibri"; r.font.size = Pt(8.8)
                r.font.color.rgb = RGBColor(0x13, 0x73, 0x33) if (status_col == ci and "APROBADO" in val.upper()) else BODY_RGB
                if ci == 0 or status_col == ci:
                    r.bold = True
        return t

    # PAGE 1: Unified Cover Page
    add_p("UNIVERSIDAD SURCOLOMBIANA (USCO) · PROGRAMA DE INGENIERÍA DE SOFTWARE · ELECTIVA 1", size=9.5, bold=True, color=STEEL_RGB, align=WD_ALIGN_PARAGRAPH.CENTER, sb=0, sa=14)
    p_logo = add_p("", align=WD_ALIGN_PARAGRAPH.CENTER, sb=6, sa=12)
    p_logo.add_run().add_picture(str(LOGO_PATH), width=Inches(2.8))
    add_p("DOCUMENTO OFICIAL DE AUDITORÍA · CF-AUD-RBAC", size=10, bold=True, color=STEEL_RGB, align=WD_ALIGN_PARAGRAPH.CENTER, sb=4, sa=4)
    add_p("Informe Oficial de Auditoría Técnica, Alineación de Permisos RBAC y Puerta de Calidad", size=20, bold=True, color=NAVY_RGB, align=WD_ALIGN_PARAGRAPH.CENTER, sb=4, sa=8)
    add_p("CaseFlow AI — Plataforma Inteligente Multi-Tenant de Mesas de Ayuda con Arquitectura BYOK", size=12, bold=True, italic=True, color=STEEL_RGB, align=WD_ALIGN_PARAGRAPH.CENTER, sb=0, sa=16)
    add_styled_table(
        ["Atributo Documental", "Especificación Oficial"],
        [
            ["Código y Versión", "CF-AUD-RBAC · Versión 2.0 (Estandarizada Misión 2 — 21/11/2026)"],
            ["Fecha de Auditoría Original", "04 de noviembre de 2026 (Commit 62f2ff6 — Cierre DEF-19)"],
            ["Equipo de Co-Desarrollo", "Danna Nerieth Palencia & Jairo Molano Salgado (Ingeniería conjunta sin jerarquías)"],
            ["Docente Supervisor / PO", "Ing. Eduardo Martínez Vidal"],
            ["Evento de Sustentación", "INNOVASOFT IX Versión (Noviembre 2026)"],
            ["Veredicto Quality Gate", "APROBADO 100% — APTO PARA DEMOSTRACIÓN COMERCIAL"],
        ],
        status_col=1
    )
    doc.add_page_break()

    # PAGE 2: Información del Proyecto + Control de Versiones
    add_p("Información del Proyecto", size=14.5, bold=True, color=NAVY_RGB, sb=2, sa=5, keep_next=True)
    add_styled_table(
        ["Campo", "Detalle Institucional y Técnico"],
        [
            ["Institución / Programa", "Universidad Surcolombiana (USCO) — Programa de Ingeniería de Software"],
            ["Asignatura", "Ingeniería de Software – Electiva 1"],
            ["Plataforma", "CaseFlow AI — Multi-Tenant Help Desk con Arquitectura BYOK AI"],
            ["Modalidad de Trabajo", "Co-desarrollo e Ingeniería Conjunta (Sin asignación jerárquica)"],
            ["Vigencia Técnica", "Auditoría RBAC 04/11/2026 (26/26 tests, 86% cov) · Re-verificada en VPS 21/11/2026 (27/27 tests, 85% cov)"],
        ]
    )
    add_p("Control de Versiones", size=14.5, bold=True, color=NAVY_RGB, sb=14, sa=5, keep_next=True)
    add_styled_table(
        ["Versión", "Fecha", "Responsables", "Descripción del Cambio", "Estado"],
        [
            ["1.0", "04/11/2026", "Danna Palencia & Jairo Molano", "Auditoría técnica RBAC, corrección de DEF-19, siembra de usuarios modelo y suite test_role_permissions.py / test_e2e_roles.py.", "Base Verificada"],
            ["2.0", "21/11/2026", "Danna Palencia & Jairo Molano", "Estandarización Misión 2: portada unificada, preservación íntegra de las 5 secciones, conversión de matriz RBAC de 14 filas a tabla nativa e inclusión de Figura 1.", "APROBADO"],
        ],
        status_col=4
    )
    doc.add_page_break()

    # SECTION 1 (100% Verbatim preserved)
    add_p("1. Resumen Ejecutivo", size=14.5, bold=True, color=NAVY_RGB, sb=4, sa=5, keep_next=True)
    add_p("En atención a la revisión técnica sobre las interfaces y permisos del software, se identificó que roles no administrativos (como Soporte/Agente y Solicitante) tenían acceso visual y funcional a módulos de configuración sensible que corresponden exclusivamente al rol de Administrador (gestión de llaves de IA en Bóveda BYOK, edición directa de la memoria de soporte/contexto organizacional, matriz de gobierno de IA y generación de enlaces de invitación).")
    add_p("Se ejecutó una intervención exhaustiva de ingeniería que abarcó:")
    add_bullet("1. Reestructuración de la Matriz de Control de Acceso Basada en Roles (RBAC): ", "Alineación estricta de vistas tanto a nivel frontend como en las políticas de autorización de la API FastAPI.")
    add_bullet("2. Depuración y Siembra de Datos Empresariales: ", "Eliminación de usuarios de prueba temporales y creación de tres usuarios modelo pertenecientes a una misma mesa de ayuda institucional, acompañados de un conjunto enriquecido de datos reales (incidentes, categorización, SLAs y notas internas).")
    add_bullet("3. Auditoría Integral de Calidad y Pruebas Automatizadas: ", "Creación de una suite de regresión y seguridad (test_role_permissions.py y test_e2e_roles.py) logrando 26 pruebas automáticas aprobadas al 100% con 86% de cobertura al corte del 04/11/2026 (y re-verificada el 21/11/2026 en VPS con 27/27 pruebas aprobadas y 85% de cobertura sobre 1,345 sentencias).")

    # SECTION 2: FULL 14-ROW RBAC MATRIX IN NATIVE WORD TABLE (replacing ASCII art!)
    add_p("2. Matriz de Roles y Permisos Alineada (14 Capacidades Verificadas)", size=14.5, bold=True, color=NAVY_RGB, sb=12, sa=5, keep_next=True)
    add_p("Tabla 1. Matriz completa de permisos RBAC por rol en CaseFlow AI (convertida de tabla textual a formato tabular institucional).", size=9.5, italic=True, color=SLATE_RGB, sb=0, sa=4, keep_next=True)
    add_styled_table(
        ["Módulo / Funcionalidad", "Administrador", "Soporte / Agente", "Usuario / Solicitante"],
        [
            ["Cola de Tickets Global de la Mesa", "Total (Ver/Asig/Mod)", "Total (Ver/Asig/Mod)", "Solo Propios (Lectura)"],
            ["Radicación Asistida de Casos", "Sí", "Sí", "Sí"],
            ["Cambio de Estado del Ticket", "Libre", "Libre", "Solo Confirmar Cierre"],
            ['Asignación de Caso ("Tomar Caso")', "Sí", "Sí", "Bloqueado / Oculto"],
            ["Inserción de Diagnóstico de Cierre", "Sí", "Sí", "Bloqueado / Oculto"],
            ["Visualización de Notas Internas", "Sí", "Sí", "Bloqueado / Oculto"],
            ["Creación de Notas Internas", "Sí", "Sí", "Bloqueado / Oculto"],
            ["Copiloto: Sugerencia de Respuestas", "Sí", "Sí", "Bloqueado / Oculto"],
            ["Copiloto: Diagnóstico y Similares", "Sí", "Sí", "Bloqueado / Oculto"],
            ["Copiloto: Resumen Ejecutivo", "Sí", "Sí", "Según Toggle"],
            ["Gestión de Usuarios e Invitaciones", "Total", "Oculto (403)", "Oculto (403)"],
            ["Bóveda BYOK (Configuración IA)", "Total", "Oculto (403)", "Oculto (403)"],
            ["Memoria de Soporte (Edición/Ing.)", "Total", "Oculto (403)", "Oculto (403)"],
            ["Matriz de Gobernanza y SLAs", "Total", "Oculto (403)", "Oculto (403)"],
        ]
    )

    # SECTION 3: FULL TECHNICAL DETAILS + FIGURE 1
    add_p("3. Acciones de Corrección Implementadas y Defensa en Profundidad", size=14.5, bold=True, color=NAVY_RGB, sb=12, sa=5, keep_next=True)
    add_p("La Figura 1 ilustra el flujo de defensa en profundidad RBAC que valida cada petición desde las pestañas condicionales del cliente hasta las guardas de rol y filtrado de notas internas en FastAPI.")
    p_img = add_p("", align=WD_ALIGN_PARAGRAPH.CENTER, sb=4, sa=2, keep_next=True)
    p_img.add_run().add_picture(str(DIAG_PNG / "DIAG_AUD_01_flujo_rbac.png"), width=Inches(4.0))
    p_cap = add_p("", align=WD_ALIGN_PARAGRAPH.CENTER, sb=1, sa=6)
    rc1 = p_cap.add_run("Figura 1. "); rc1.font.name = "Calibri"; rc1.font.size = Pt(9.2); rc1.bold = True; rc1.italic = True; rc1.font.color.rgb = SLATE_RGB
    rc2 = p_cap.add_run("Flujo de validación multicapa RBAC en frontend (WorkspaceView) y backend FastAPI.")
    rc2.font.name = "Calibri"; rc2.font.size = Pt(9.2); rc2.italic = True; rc2.font.color.rgb = MUTED_RGB

    add_p("A. Consola del Espacio de Trabajo (WorkspaceView.tsx)", size=11.5, bold=True, color=STEEL_RGB, sb=8, sa=3, keep_next=True)
    add_bullet("Pestañas Condicionales: ", "Se restringieron las pestañas Usuarios e Invitaciones, Conexión de IA (BYOK), Memoria de Soporte y Gobernanza & SLAs para renderizarse únicamente cuando desk.user_role === 'admin'.")
    add_bullet("Vista Especializada para Solicitante: ", 'El encabezado de tickets muestra automáticamente "Mis Incidencias Radicadas" y la barra de métricas refleja el estado personal (Mis Tickets Radicados, En Atención Activa, Casos Resueltos, SLA Promedio).')
    add_bullet("Protección de Enrutamiento en Cliente: ", "Se agregó un efecto de auto-corrección que restablece activeTab a 'tickets' si un usuario no administrador intenta acceder a pestañas restringidas.")

    add_p("B. Modal de Detalle de Incidencias (TicketDetailModal.tsx -> evolucionado en Fase 1 a TicketViewModal / TicketAttendModal)", size=11.5, bold=True, color=STEEL_RGB, sb=8, sa=3, keep_next=True)
    add_bullet("Control de Flujo de Estados: ", 'Se reemplazó el selector editable de estados por un badge de solo lectura para el Solicitante, añadiendo el botón directo "Dar por Resuelto" para validar conformidad sin alterar flujos técnicos internos.')
    add_bullet("Aislamiento de Asignación y Copiloto: ", 'Los botones "Tomar Caso (Asignarme)", "Sugerir Respuesta" y "Diagnóstico y Casos Similares" se ocultan automáticamente para el rol solicitante.')
    add_bullet("Notas Internas Confidenciales: ", 'Agentes y administradores disponen de un selector entre "Respuesta Pública al Usuario" y "Nota Interna (solo equipo)" con indicador visual distintivo; los solicitantes nunca reciben ni visualizan estas notas.')

    add_p("C. Fortalecimiento de la API REST (Backend FastAPI)", size=11.5, bold=True, color=STEEL_RGB, sb=8, sa=3, keep_next=True)
    add_bullet("tickets.py — GET /desks/{slug}/tickets: ", "Aplica filtro estricto Ticket.requester_id == current_user.id para rol solicitante.")
    add_bullet("tickets.py — GET /desks/{slug}/tickets/{ticket_code}: ", "Responde HTTP 403 si un solicitante consulta un caso ajeno y excluye comentarios con is_internal == True.")
    add_bullet("tickets.py — PATCH /status y PATCH /assign: ", "Impide a solicitantes modificar casos ajenos o aplicar diagnósticos; /assign exige membresía activa admin o agent (HTTP 403 a solicitantes).")
    add_bullet("ai_context.py — /context, /ai/toggles y /copilot/*: ", "GET/PUT /context y /ai/toggles exigen rol Administrador; los endpoints de Copiloto técnico (suggest-reply, diagnose) exigen rol admin o agent.")
    add_bullet("ai_vault.py — POST /connect y DELETE /disconnect: ", "Exigen rol Administrador al operar sobre una mesa de ayuda específica.")

    # SECTION 4: FULL DEMO USERS, DESK, 5 SLA CATEGORIES, 6 PRELOADED TICKETS
    add_p("4. Usuarios de Demostración y Datos Sembrados", size=14.5, bold=True, color=NAVY_RGB, sb=12, sa=5, keep_next=True)
    add_p("Se eliminaron los tres usuarios de prueba preliminares y se aprovisionaron tres usuarios corporativos vinculados a la mesa unificada Centro de Servicios Tecnológicos (slug: centro-de-servicios, Estado de IA: Activa — Arquitectura BYOK):")
    add_p("Tabla 2. Credenciales corporativas sembradas en la mesa Centro de Servicios Tecnológicos.", size=9.5, italic=True, color=SLATE_RGB, sb=2, sa=3, keep_next=True)
    add_styled_table(
        ["Rol", "Nombre Completo", "Correo Electrónico", "Contraseña", "Alcance Operativo"],
        [
            ["Administrador", "Carlos Mendoza", "admin@caseflow.co", "CaseFlow2026!", "Control total de la mesa, invitaciones, IA BYOK, memoria viva y SLAs."],
            ["Soporte / Agente", "Valeria Ríos", "soporte@caseflow.co", "CaseFlow2026!", "Atención de cola, reasignación, copiloto, diagnóstico y notas internas."],
            ["Usuario / Solicitante", "Santiago Torres", "usuario@caseflow.co", "CaseFlow2026!", "Radicación asistida, seguimiento exclusivo a casos propios y cierre por conformidad."],
        ]
    )
    add_p("Catálogo de Categorías y SLAs Precargados", size=11.5, bold=True, color=STEEL_RGB, sb=8, sa=3, keep_next=True)
    add_bullet("Hardware & Estaciones: ", "SLA 8h resp / 24h res (Fallas físicas, dockings, monitores).")
    add_bullet("Software & Licencias: ", "SLA 8h resp / 24h res (Docker Desktop, JetBrains, ofimática).")
    add_bullet("Redes & Conectividad: ", "SLA 4h resp / 12h res (Túneles VPN, WiFi, switches).")
    add_bullet("Accesos & Ciberseguridad: ", "SLA 1h resp / 4h res (MFA, directorio activo, firewalls).")
    add_bullet("Infraestructura Cloud: ", "SLA 24h resp / 72h res (Buckets S3, Kubernetes, bases de datos).")

    add_p("Casos de Prueba Precargados con Hilos de Conversación (CF-001 a CF-006)", size=11.5, bold=True, color=STEEL_RGB, sb=8, sa=3, keep_next=True)
    add_bullet("CF-001 (Crítica — Resuelto): ", "Bloqueo masivo de autenticación MFA tras rotación de certificados. Incluye diagnóstico técnico inyectado a la memoria organizacional y nota interna del equipo.")
    add_bullet("CF-002 (Alta — En Progreso): ", "Intermitencia en túnel VPN corporativo sede Bogotá y desconexiones VoIP. Asignado a Valeria Ríos con diálogo activo.")
    add_bullet("CF-003 (Media — Abierto / Sin Asignar): ", 'Falla de encendido en docking station USB-C y parpadeo en segundo monitor. Disponible para que el agente use "Tomar Caso".')
    add_bullet("CF-004 (Media — En Espera): ", "Solicitud de provisión de licencia Docker Desktop y JetBrains Suite. Con mensaje de confirmación hacia el solicitante.")
    add_bullet("CF-005 (Baja — Resuelto): ", "Ajuste de cuota de almacenamiento en bucket S3 de respaldos analíticos. Resuelto por Carlos Mendoza con política de transición a Glacier.")
    add_bullet("CF-006 (Alta — Resuelto): ", "Alerta de acceso sospechoso detectado desde IP no reconocida. Validación de batch nocturno y whitelist perimetral.")

    # SECTION 5: FULL 8-ROW QUALITY GATE V2 TABLE
    add_p("5. Resultados de Auditoría y Puerta de Calidad (Quality Gate v2)", size=14.5, bold=True, color=NAVY_RGB, sb=12, sa=5, keep_next=True)
    add_p("Tabla 3. Matriz completa de verificación de los ocho criterios de Quality Gate v2.", size=9.5, italic=True, color=SLATE_RGB, sb=0, sa=3, keep_next=True)
    add_styled_table(
        ["Criterio Evaluado", "Estado", "Evidencia de Verificación"],
        [
            ["Aislamiento de Roles RBAC", "APROBADO 100%", "Validación automatizada en test_role_permissions.py y test_e2e_roles.py."],
            ["Privacidad de Tickets por Solicitante", "APROBADO 100%", "Pruebas de consulta cruzada retornan HTTP 403 e ignoran registros de terceros."],
            ["Ocultamiento de Notas Internas", "APROBADO 100%", "Respuestas HTTP a solicitantes excluyen registros con is_internal == True."],
            ["Bloqueo de IA/Contexto a no Administradores", "APROBADO 100%", "Intentos de consulta o edición por agentes y solicitantes devuelven HTTP 403."],
            ["Suite de Pruebas Unitarias e Integración", "APROBADO 100%", "26 pruebas automáticas pasando (0 fallos, 86% cov) en corte 04/11/2026; ampliada a 27/27 (85% cov) en VPS 21/11/2026."],
            ["Fidelidad Estética Duo-Tone Trimodal", "APROBADO 100%", "Verificación en modos Claro, Oscuro Carbón y AMOLED sin desajustes de contraste."],
            ["Ergonomía de Formularios", "APROBADO 100%", "Iconos alineados verticalmente sin solapamiento con textos de entrada."],
            ["Construcción Limpia Frontend", "APROBADO 100%", "Bundle generado en 2.34 s (2.24 s en VPS) sin errores de tipado TypeScript ni dependencias rotas."],
        ],
        status_col=1
    )
    add_p("Veredicto Final: [APROBADO 100% — APTO PARA DEMOSTRACIÓN COMERCIAL]", size=11, bold=True, color=RGBColor(0x13, 0x73, 0x33), sb=10, sa=4)

    docx_p = OUT_L4 / "Informe_Auditoria_Roles_y_Calidad_CaseFlow.docx"
    doc.save(docx_p)
    run_cmd(["soffice", "-env:UserInstallation=file:///tmp/lo_l4", "--headless", "--convert-to", "pdf", "--outdir", str(OUT_L4), str(docx_p)])
    pdf_p = OUT_L4 / "Informe_Auditoria_Roles_y_Calidad_CaseFlow.pdf"
    run_cmd(["gdrive", "mutate", "update", "1NHuwi3WOxVUs19PBsWSADBZXzMpQwynv", str(docx_p)])
    run_cmd(["gdrive", "mutate", "update", "1D9JKnzurAEpaGfZt2OKWNmBb5cdD5JAO", str(pdf_p)])
    shutil.copyfile(docx_p, LOCAL_ENT / "Informe_Auditoria_Roles_y_Calidad_CaseFlow.docx")
    print("UPDATED & SYNCED (100% FULL VERBATIM): Informe_Auditoria_Roles_y_Calidad_CaseFlow (DOCX + PDF)")


def patch_guion_triggers_mermaids():
    """
    Reemplazo quirúrgico de los 4 bloques Mermaid crudos en el Google Doc raíz
    'Guión y Showcase Técnico de Triggers en PostgreSQL (INSERT, UPDATE, DELETE)'
    por las 4 imágenes ER renderizadas (DIAG_TRIG_01..04), preservando el 100% del guión SQL.
    """
    doc_id = "1LOk2qGH65XyQYBYCnBRXk7dqa1C46PsxgK5ejfwJ9K0"
    raw = run_cmd(["gdocs", "readonly", "dump-body", doc_id, "--json"]).stdout
    body_json = json.loads(raw)

    # Locate the exact start/end indices of each of the 4 erDiagram blocks in the Google Doc body!
    content = body_json.get("body", body_json).get("content", [])
    blocks = []
    in_block = False
    cur_start = None
    cur_end = None
    cur_text = []

    for elem in content:
        p = elem.get("paragraph")
        if not p:
            if in_block:
                blocks.append((cur_start, cur_end, "\n".join(cur_text)))
                in_block = False
            continue
        txt = "".join(pe.get("textRun", {}).get("content", "") for pe in p.get("elements", []))
        s = txt.strip()
        s_clean = s.lstrip("\ue907").strip()
        if not in_block and (s_clean.startswith("```mermaid") or s_clean.startswith("erDiagram")):
            in_block = True
            cur_start = elem["startIndex"]
            cur_end = elem["endIndex"]
            cur_text = [s_clean]
        elif in_block:
            if s == "\ue907" or s == "```" or s_clean == "```":
                cur_end = elem["endIndex"]
                blocks.append((cur_start, cur_end, "\n".join(cur_text)))
                in_block = False
            elif s.endswith("\ue907") and len(s) > 1:
                cur_end = elem["endIndex"]
                cur_text.append(s_clean)
                blocks.append((cur_start, cur_end, "\n".join(cur_text)))
                in_block = False
            else:
                cur_end = elem["endIndex"]
                cur_text.append(s_clean)
    if in_block:
        blocks.append((cur_start, cur_end, "\n".join(cur_text)))

    print(f"Guion Triggers: detected {len(blocks)} Mermaid ER blocks")
    assert len(blocks) == 4, f"Expected 4 Mermaid blocks in Guion Triggers, found {len(blocks)}"

    trig_specs = [
        ("DIAG_TRIG_01_automotriz", "Figura 1. Modelo Entidad-Relación — Caso 1: Industria Automotriz (db_automotriz)."),
        ("DIAG_TRIG_02_maquinaria", "Figura 2. Modelo Entidad-Relación — Caso 2: Mantenimiento de Maquinaria Pesada (db_maquinaria)."),
        ("DIAG_TRIG_03_logistica", "Figura 3. Modelo Entidad-Relación — Caso 3: Carga Multimodal y Logística (db_carga_multimodal)."),
        ("DIAG_TRIG_04_transporte", "Figura 4. Modelo Entidad-Relación — Caso 4: Programación de Transporte Urbano (db_transporte_urbano)."),
    ]

    # Replace in reverse index order so upstream indices never shift!
    ops = []
    for idx in range(3, -1, -1):
        st, en, _ = blocks[idx]
        anchor = f"[[TRIG_FIG_{idx+1:02d}]]"
        caption = trig_specs[idx][1]
        ops.append({"op": "delete-range", "start": st, "end": en - 1})
        ops.append({"op": "insert", "start": st, "text": f"{anchor}\n{caption}"})

    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as tf:
        json.dump(ops, tf, ensure_ascii=False)
        bf = tf.name
    try:
        run_cmd(["gdocs", "mutate", "batch", doc_id, "-f", bf])
    finally:
        os.unlink(bf)

    # Insert the 4 rendered PNGs after each anchor, then remove anchors
    cleanup = []
    for idx, (stem, caption) in enumerate(trig_specs, 1):
        anchor = f"[[TRIG_FIG_{idx:02d}]]"
        run_cmd([
            "gdocs", "mutate", "insert-image-from-file", doc_id,
            str(DIAG_PNG / f"{stem}.png"),
            "--after", anchor,
        ])
        cleanup.append({"op": "delete-paragraph-by-text", "find": anchor})
        cleanup.append({"op": "style-text", "find": caption, "italic": True, "font_size": 9.5, "text_color": "#475569"})

    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as tf:
        json.dump(cleanup, tf, ensure_ascii=False)
        cf = tf.name
    try:
        run_cmd(["gdocs", "mutate", "batch", doc_id, "-f", cf])
    finally:
        os.unlink(cf)

    run_cmd(["gdrive", "readonly", "export", doc_id, str(OUT_L4 / "Guion_Triggers_PostgreSQL.pdf"), "--format", "pdf"])
    print("PATCHED GUION TRIGGERS POSTGRESQL: 4/4 Mermaid ER blocks replaced by rendered PNGs!")


import json

if __name__ == "__main__":
    build_sprint_1()
    build_sprint_2()
    build_sprint_3()
    build_sprint_4()
    build_informe_auditoria_rbac()
    patch_guion_triggers_mermaids()
    print("LOTE 4 (ENTREGABLES + ROOT TRIGGERS) 100% COMPLETED.")
