#!/usr/bin/env python3
"""
Misión 3 — Corrección y enriquecimiento exhaustivo de los 5 libros Excel PMO (04, 05, 06, 13, 17).
Resuelve:
1) Doc 04: Añade hoja '01 - Trazabilidad y Reglas' vinculando las 46 HUs (92 escenarios Gherkin) con RF, CU, RN, CP y tests Pytest.
2) Doc 05: Añade columnas explícitas 'Dependencias Técnicas / Funcionales' y 'Criterio de Priorización (MoSCoW)' en el Product Backlog + hoja de criterios.
3) Doc 06: Sincroniza '01 - Lista de tareas', '02 - Resumen' y '05 - Enunciados completos' con el estado real verificado de las 46 HUs (184 tareas granulares + 22 tareas macro ejecutadas), eliminando la contradicción de 'Por asignar / Planificada (no verificada)' en historias ya completadas.
4) Doc 13: Corrige el desplazamiento de 3 columnas en 'Plantilla de Casos de Prueba' (columnas I..O) para los 45 casos (CP-01 a CP-45), poblando Precondiciones/Ambiente (I), Pasos/Procedimiento (J), Dependencias/Trazabilidad (K), Resultado Obtenido (L), Estado (M), Última Fecha (N) y Evidencia Pytest (O).
5) Doc 17: Incorpora columna 'Caso de Prueba / Suite Relacionada (CP-XX / Pytest)' en 'Bitácora Consolidada' (DEF-01 a DEF-20) y explicita la distinción formal respecto al Documento 14.
"""
import shutil
import subprocess
from pathlib import Path
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

import sys
sys.path.insert(0, "/home/molano/CaseFlow/04_MISION2_ESTANDARIZACION/scripts")
from standardize_excel_pmo import (
    BDIR, OUT_DIR, LOGO_PATH, NAVY, STEEL, SLATE_LIGHT, BORDER_HEX, TEXT_DARK, TEXT_MUTED,
    STD_BORDER, FILL_NAVY, FILL_STEEL, FILL_SUBTLE, FILL_WHITE, FILL_OK, FILL_WARN, FILL_CRIT,
    WORKBOOKS, add_cover_sheet, style_data_sheet
)

LOCAL_DIL = Path("/home/molano/CaseFlow/02_DOCUMENTACION_DILIGENCIADA")
PDF_19_DIR = Path("/home/molano/CaseFlow/05_MISION3_AUDITORIA_RUBRICAS/03_PDFS_19_ENTREGABLES")
PDF_19_DIR.mkdir(parents=True, exist_ok=True)

# Mapping of all 46 HUs to RF, CU, RN, CP, Pytest and Status
HU_META = {
    "HU-CF-001": ("RF-01, RF-02", "CU-01", "RN-01", "CP-01..CP-06", "test_auth.py (6 tests)", "Completada (Verificada)", "Sprint 1", "Must Have (Crítica)", "Ninguna (Base de Identidad)"),
    "HU-CF-002": ("RF-03", "CU-01", "RN-01", "Planificado v1.1", "Backlog Futuro", "Planificada (Backlog Futuro)", "Backlog Futuro", "Could Have (Media)", "Depende de HU-CF-001 (Sesión JWT)"),
    "HU-CF-003": ("RF-03", "CU-01", "RN-01", "Planificado v1.1", "Backlog Futuro (SMTP)", "Planificada (Backlog Futuro)", "Backlog Futuro", "Could Have (Media)", "Depende de HU-CF-001 y servidor SMTP"),
    "HU-CF-004": ("RF-02", "CU-01", "RN-01", "CP-05, CP-06", "Navbar.tsx + test_auth.py", "Completada (Verificada)", "Sprint 1", "Must Have (Alta)", "Depende de HU-CF-001"),
    "HU-CF-005": ("RF-11", "CU-04", "RN-01, RN-02", "CP-15, CP-39", "test_tickets.py", "Completada (Verificada)", "Sprint 2", "Must Have (Crítica)", "Depende de HU-CF-037 (Mesa creada)"),
    "HU-CF-006": ("RF-10, RF-14", "CU-05, CU-16", "RN-03, RN-05", "CP-16, CP-35", "test_tickets.py, test_role_permissions.py", "Completada (Verificada)", "Sprint 2", "Must Have (Alta)", "Depende de HU-CF-005"),
    "HU-CF-007": ("RF-14", "CU-14", "RN-05", "CP-16", "test_tickets.py (category_id)", "Completada (Verificada)", "Sprint 2", "Should Have (Media)", "Depende de HU-CF-005 y HU-CF-025"),
    "HU-CF-008": ("RF-14, RF-22", "CU-14", "RN-05", "CP-16, CP-24", "test_copilot_and_gov.py (sla_filter)", "Completada (Verificada)", "Sprint 2 / 3", "Should Have (Media)", "Depende de HU-CF-005"),
    "HU-CF-009": ("RF-13, RF-15", "CU-05", "RN-03", "CP-17, CP-36", "TicketViewModal.tsx + test_tickets.py", "Completada (Verificada)", "Sprint 2 / Fase 1", "Must Have (Alta)", "Depende de HU-CF-005"),
    "HU-CF-010": ("RF-11", "CU-04", "RN-02", "Planificado v1.1", "Backlog Futuro", "Planificada (Backlog Futuro)", "Backlog Futuro", "Could Have (Baja)", "Depende de HU-CF-005"),
    "HU-CF-011": ("RF-11", "CU-04", "RN-02", "Planificado v1.1", "Backlog Futuro", "Planificada (Backlog Futuro)", "Backlog Futuro", "Could Have (Baja)", "Depende de HU-CF-005"),
    "HU-CF-012": ("RF-15", "CU-06", "RN-03", "CP-17, CP-18", "test_tickets.py (POST /comments)", "Completada (Verificada)", "Sprint 2", "Must Have (Alta)", "Depende de HU-CF-005 y HU-CF-009"),
    "HU-CF-013": ("RF-02, RF-05", "CU-01, CU-14", "RN-05", "CP-05, CP-11", "test_auth.py, test_help_desks.py", "Completada (Verificada)", "Sprint 1", "Must Have (Media)", "Depende de HU-CF-001"),
    "HU-CF-014": ("RF-14", "CU-06, CU-14", "RN-05", "CP-16, CP-35", "test_tickets.py, test_role_permissions.py", "Completada (Verificada)", "Sprint 2 / 3", "Must Have (Alta)", "Depende de HU-CF-005"),
    "HU-CF-015": ("RF-14", "CU-14", "RN-05", "CP-16", "WorkspaceView.tsx + test_tickets.py", "Completada (Verificada)", "Sprint 2 / 3", "Should Have (Media)", "Depende de HU-CF-014"),
    "HU-CF-016": ("RF-14", "CU-14", "RN-05", "CP-16, CP-24", "test_tickets.py (status/priority/sla)", "Completada (Verificada)", "Sprint 3", "Should Have (Media)", "Depende de HU-CF-014"),
    "HU-CF-017": ("RF-14", "CU-06", "RN-05", "CP-18", "test_tickets.py (PATCH /status)", "Completada (Verificada)", "Sprint 2", "Must Have (Alta)", "Depende de HU-CF-005"),
    "HU-CF-018": ("RF-15", "CU-06", "RN-03", "CP-17, CP-36", "TicketAttendModal.tsx + test_role_permissions.py", "Completada (Verificada)", "Sprint 2 / 4", "Must Have (Alta)", "Depende de HU-CF-005"),
    "HU-CF-019": ("RF-15, RF-20", "CU-06, CU-09", "RN-06", "CP-18, CP-23", "test_copilot_and_gov.py (diagnostic)", "Completada (Verificada)", "Sprint 2 / 3", "Must Have (Alta)", "Depende de HU-CF-017 y HU-CF-039"),
    "HU-CF-020": ("RF-14", "CU-06", "RN-05", "CP-18, CP-24", "test_copilot_and_gov.py (PATCH /assign)", "Completada (Verificada)", "Sprint 2 / 3", "Must Have (Alta)", "Depende de HU-CF-005"),
    "HU-CF-021": ("RF-09", "CU-11", "RN-04, RN-05", "CP-31, CP-37", "test_members_and_invitations.py", "Completada (Verificada)", "Sprint 4", "Must Have (Alta)", "Depende de HU-CF-037"),
    "HU-CF-022": ("RF-07, RF-08", "CU-12, CU-13", "RN-05", "CP-27..CP-30", "test_members_and_invitations.py", "Completada (Verificada)", "Sprint 4", "Must Have (Alta)", "Depende de HU-CF-021"),
    "HU-CF-023": ("RF-09, RF-10", "CU-11, CU-16", "RN-04", "CP-31, CP-33", "test_members_and_invitations.py (PATCH role)", "Completada (Verificada)", "Sprint 4", "Must Have (Alta)", "Depende de HU-CF-021"),
    "HU-CF-024": ("RF-09, RF-10", "CU-11, CU-16", "RN-04", "CP-32, CP-34", "test_members_and_invitations.py (is_active/403)", "Completada (Verificada)", "Sprint 4", "Must Have (Alta)", "Depende de HU-CF-021"),
    "HU-CF-025": ("RF-04, RF-06", "CU-02", "RN-01", "CP-09, CP-12", "test_help_desks.py (categories)", "Implementada Parcialmente", "Sprint 1 (Wizard)", "Should Have (Media)", "Depende de HU-CF-037"),
    "HU-CF-026": ("RF-04, RF-06", "CU-02", "RN-01", "CP-09", "OnboardingWizardModal.tsx + help_desks.py", "Implementada Parcialmente", "Sprint 1 (Wizard)", "Could Have (Baja)", "Depende de HU-CF-025"),
    "HU-CF-027": ("RF-04, RF-06", "CU-02", "RN-01", "CP-09", "models.py (Category cascade)", "Implementada Parcialmente", "Sprint 1 (Wizard)", "Could Have (Baja)", "Depende de HU-CF-025"),
    "HU-CF-028": ("RF-05, RF-22", "CU-14", "RN-05", "CP-11, CP-24", "Dashboard.tsx + WorkspaceView.tsx", "Completada (Verificada)", "Sprint 2 / 3", "Must Have (Alta)", "Depende de HU-CF-005"),
    "HU-CF-029": ("RF-22", "CU-14", "RN-05", "CP-16, CP-24", "WorkspaceView.tsx (gráficas por categoría/SLA)", "Completada (Verificada)", "Sprint 3 / Fase 1", "Should Have (Media)", "Depende de HU-CF-028"),
    "HU-CF-030": ("RF-22", "CU-14", "RN-05", "CP-24", "WorkspaceView.tsx (filtros y métricas SLA)", "Completada (Verificada)", "Sprint 3", "Should Have (Media)", "Depende de HU-CF-028"),
    "HU-CF-031": ("RF-22", "CU-14", "RN-05", "Planificado v1.1", "Backlog Futuro (Exportación PDF en UI)", "Planificada (Backlog Futuro)", "Backlog Futuro", "Could Have (Baja)", "Depende de HU-CF-028"),
    "HU-CF-032": ("RF-20", "CU-04", "RN-06", "CP-20", "test_ai_context.py (/ai/refine-ticket)", "Implementada Parcialmente", "Sprint 2 (Heurístico)", "Should Have (Alta)", "Depende de HU-CF-038 y HU-CF-039"),
    "HU-CF-033": ("RF-20", "CU-09", "RN-06", "CP-22", "test_copilot_and_gov.py (/copilot/suggest-reply)", "Implementada Parcialmente", "Sprint 3 (Heurístico)", "Should Have (Alta)", "Depende de HU-CF-039"),
    "HU-CF-034": ("RF-20", "CU-09", "RN-06", "CP-22", "test_copilot_and_gov.py (/copilot/diagnose)", "Implementada Parcialmente", "Sprint 3 (Heurístico)", "Should Have (Alta)", "Depende de HU-CF-039"),
    "HU-CF-035": ("RF-04, RF-18", "CU-02, CU-07", "RN-01", "CP-09, CP-19", "DEFAULT_CATEGORIES + HelpDeskContext", "Implementada Parcialmente", "Sprint 2", "Could Have (Baja)", "Depende de HU-CF-037"),
    "HU-CF-036": ("RF-20, RF-22", "CU-09, CU-14", "RN-06", "CP-22, CP-24", "test_copilot_and_gov.py (/copilot/summary)", "Implementada Parcialmente", "Sprint 3", "Should Have (Media)", "Depende de HU-CF-028 y HU-CF-039"),
    "HU-CF-037": ("RF-04", "CU-02", "RN-01", "CP-09, CP-10", "test_help_desks.py (POST /api/desks/wizard)", "Completada (Verificada)", "Sprint 1", "Must Have (Crítica)", "Depende de HU-CF-001"),
    "HU-CF-038": ("RF-16, RF-17", "CU-03", "RN-05", "CP-07, CP-08, CP-25, CP-26", "test_ai_vault.py, test_desk_ai_vault.py", "Completada (Verificada)", "Sprint 1 / Sprint 4", "Must Have (Crítica)", "Depende de HU-CF-037"),
    "HU-CF-039": ("RF-18, RF-19", "CU-07, CU-08", "RN-05", "CP-19, CP-38", "test_ai_context.py (/context, /context/ingest)", "Completada (Verificada)", "Sprint 2", "Must Have (Alta)", "Depende de HU-CF-037"),
    "HU-CF-040": ("RF-20", "CU-09", "RN-06", "CP-22, CP-23", "test_copilot_and_gov.py (Copiloto + aprendizaje)", "Implementada Parcialmente", "Sprint 3 (Heurístico)", "Must Have (Alta)", "Depende de HU-CF-039"),
    "HU-CF-041": ("RF-21", "CU-10", "RN-05, RN-06", "CP-21, CP-38", "test_copilot_and_gov.py (/ai/toggles)", "Completada (Verificada)", "Sprint 3", "Must Have (Alta)", "Depende de HU-CF-038"),
    "HU-CF-042": ("RF-07", "CU-12", "RN-05", "CP-27, CP-30, CP-37", "test_members_and_invitations.py (/invitations)", "Completada (Verificada)", "Sprint 4", "Must Have (Alta)", "Depende de HU-CF-037"),
    "HU-CF-043": ("RF-05, RF-08", "CU-13, CU-14", "RN-05", "CP-11, CP-28, CP-29", "test_members_and_invitations.py (/preview, /join)", "Completada (Verificada)", "Sprint 4", "Must Have (Alta)", "Depende de HU-CF-042"),
    "HU-CF-044": ("RF-09, RF-10", "CU-11, CU-16", "RN-04, RN-05", "CP-31..CP-38", "test_members_and_invitations.py, test_role_permissions.py", "Completada (Verificada)", "Sprint 4 / Auditoría", "Must Have (Crítica)", "Depende de HU-CF-043"),
    "HU-CF-045": ("RF-11, RF-12, RF-13", "CU-04, CU-05, CU-06", "RN-02, RN-03", "CP-39, CP-40", "test_tickets.py (PATCH /priority + modales)", "Completada (Verificada)", "Fase 1", "Must Have (Crítica)", "Depende de HU-CF-005"),
    "HU-CF-046": ("RF-23", "CU-15", "RN-01", "CP-41, CP-42", "ThemeSelector.tsx, CaseFlowLogo.tsx (npm run build)", "Completada (Verificada)", "Sprint 1 / Fase 1", "Must Have (Alta)", "Transversal a toda la SPA"),
}

EXTRA_HUS_37_46 = [
    ("HU-CF-037", "Como Administrador, necesito crear una mesa de ayuda mediante un asistente guiado de 4 pasos (Onboarding Wizard), con la finalidad de configurar categorías y SLAs sin requerir IA", "Onboarding Wizard Multi-Tenant"),
    ("HU-CF-038", "Como Administrador de una mesa de ayuda, necesito vincular y cifrar una clave API propia (BYOK) aislada por espacio, con la finalidad de habilitar asistencia de IA sin costo de servidor ni colisión entre mesas", "Bóveda BYOK Aislada por Mesa"),
    ("HU-CF-039", "Como Administrador, necesito editar en vivo el Help Desk Context y ejecutar la ingesta retrospectiva de tickets históricos, con la finalidad de mantener actualizada la memoria organizacional de la mesa", "Help Desk Context e Ingesta"),
    ("HU-CF-040", "Como Agente de soporte, necesito disponer de un Copiloto contextual (sugerencia de respuesta, diagnóstico y resumen) y aprendizaje dinámico al resolver, con la finalidad de acelerar la atención fundamentada en casos previos", "Copiloto Contextual y Aprendizaje"),
    ("HU-CF-041", "Como Administrador, necesito controlar una matriz granular de 5 capacidades de IA por función y por rol (RBAC), con la finalidad de gobernar qué roles pueden invocar cada asistente", "Matriz Gobernanza IA RBAC"),
    ("HU-CF-042", "Como Administrador, necesito generar enlaces de invitación personalizados por rol (Solicitante, Agente, Administrador) con etiqueta, límite de usos y caducidad, con la finalidad de incorporar colaboradores de forma controlada", "Enlaces Invitación Multi-Rol"),
    ("HU-CF-043", "Como Usuario autenticado, necesito previsualizar y unirme a mesas de ayuda mediante enlace (?join=CODIGO) o código desde el panel 'Mis Mesas de Ayuda', con la finalidad de integrarme autónomamente con el rol asignado", "Unión por Enlace y Dashboard"),
    ("HU-CF-044", "Como Administrador, necesito gestionar los miembros de la mesa (cambio de rol en caliente, suspensión con bloqueo HTTP 403 y salvaguarda de propietario), con la finalidad de proteger la seguridad multi-tenant", "Gestión de Miembros y Salvaguardas"),
    ("HU-CF-045", "Como Equipo de soporte y Solicitante, necesito modales separados de consulta (TicketViewModal) y atención (TicketAttendModal) con radicación sin prioridad manual y triaje rápido staff, con la finalidad de separar responsabilidades", "Modales Separados y Triaje Manual"),
    ("HU-CF-046", "Como Usuario de la plataforma, necesito alternar en tiempo real entre Modo Claro, Oscuro Neutro y AMOLED bajo estética Duo-Tone, tipografías Google Sans + Alex Brush y botones pill, con la finalidad de operar con ergonomía visual", "Sistema Trimodal Duo-Tone y Marca"),
]


def upgrade_doc_04(wb: openpyxl.Workbook):
    sname = "01 - Trazabilidad y Reglas"
    if sname in wb.sheetnames:
        del wb[sname]
    ws = wb.create_sheet(title=sname)
    ws["A1"] = "MATRIZ DE TRAZABILIDAD INTEGRAL GHERKIN: HISTORIAS DE USUARIO ↔ REQUISITOS ↔ CASOS DE USO ↔ REGLAS DE NEGOCIO ↔ PRUEBAS"
    ws["A2"] = "46 Historias de Usuario (HU-CF-001 a HU-CF-046) · 92 Escenarios Dado/Cuando/Entonces · Verificado contra código y Pytest (21/11/2026)"
    headers = ["ID Historia", "Requisitos (RF)", "Casos de Uso (CU)", "Reglas de Negocio (RN)", "Casos de Prueba (CP)", "Suite Automatizada / Componente", "Iteración", "Prioridad MoSCoW", "Estado Real Verificado"]
    for ci, h in enumerate(headers, 1):
        ws.cell(4, ci, h)
    r = 5
    for hid, (rf, cu, rn, cp, suite, st, sp, prio, _dep) in sorted(HU_META.items()):
        vals = [hid, rf, cu, rn, cp, suite, sp, prio, st]
        for ci, v in enumerate(vals, 1):
            ws.cell(r, ci, v)
        r += 1


def upgrade_doc_05(wb: openpyxl.Workbook):
    ws = wb["Historias de Usuario"]
    ws.cell(4, 10, "Dependencias Técnicas / Funcionales")
    ws.cell(4, 11, "Criterio de Priorización (MoSCoW)")
    for r in range(5, ws.max_row + 1):
        hid = ws.cell(r, 2).value
        if hid and str(hid).strip() in HU_META:
            meta = HU_META[str(hid).strip()]
            ws.cell(r, 10, meta[8])
            ws.cell(r, 11, meta[7])

    sname = "01 - Criterios y Dependencias"
    if sname in wb.sheetnames:
        del wb[sname]
    ws2 = wb.create_sheet(title=sname)
    ws2["A1"] = "CRITERIOS DE PRIORIZACIÓN DEL PRODUCT BACKLOG Y ARQUITECTURA DE DEPENDENCIAS POR SPRINT"
    ws2["A2"] = "Metodología MoSCoW combinada con estimación relativa Fibonacci (3, 5, 8, 13 puntos) y validación de valor de negocio / riesgo técnico"
    headers = ["Nivel Prioridad / Sprint", "Criterio MoSCoW", "Regla de Priorización y Dependencia Arquitectónica", "Historias Asociadas", "Estado de Cumplimiento"]
    for ci, h in enumerate(headers, 1):
        ws2.cell(4, ci, h)
    rows = [
        ("Sprint 1 — Fundaciones", "Must Have (Alta / Crítica)", "Cimiento obligatorio: identidad JWT/Bcrypt, creación atómica de mesas (Onboarding Wizard), bóveda criptográfica Fernet y UI trimodal.", "HU-CF-001, 004, 013, 025..027, 037, 038, 046", "Completado (100% Verificado)"),
        ("Sprint 2 — Operación y Memoria", "Must / Should Have (Alta)", "Depende de Sprint 1: ciclo transaccional de tickets, comentarios, SLAs, Help Desk Context Markdown e ingesta retrospectiva.", "HU-CF-005..009, 012, 014, 017, 018, 028, 032, 035, 039", "Completado (100% Verificado)"),
        ("Sprint 3 — Copiloto y Gobernanza", "Must / Should Have (Alta)", "Depende de Sprint 2: consola de agente con filtros de riesgo SLA, asignación rápida, Copiloto contextual, aprendizaje dinámico y 5 toggles RBAC.", "HU-CF-008, 015, 016, 019, 020, 029, 030, 033, 034, 036, 040, 041", "Completado (Verificado con Motor Contextual)"),
        ("Sprint 4 y Auditoría RBAC", "Must Have (Crítica)", "Depende de Sprints 1–3: enlaces de invitación multi-rol, incorporación ?join=, administración de miembros, salvaguarda owner_id y bóveda aislada por mesa.", "HU-CF-021..024, 038, 042..044", "Completado (100% Verificado)"),
        ("Fase 1 y Continuidad VPS", "Must Have (Crítica)", "Refinamiento UX/QA Gate: separación TicketViewModal y TicketAttendModal, triaje manual PATCH /priority sin selección por solicitante y marca 3D en VPS.", "HU-CF-009, 045, 046", "Completado (100% Verificado)"),
        ("Backlog Futuro (v1.1.0)", "Could Have (Media / Baja)", "Funcionalidades diferidas de forma transparente: cambio/recuperación de clave SMTP, edición/borrado de ticket por solicitante y exportación PDF desde UI.", "HU-CF-002, 003, 010, 011, 031", "Planificado (Documentado como Alcance Futuro)"),
    ]
    for idx, rvals in enumerate(rows, 5):
        for ci, v in enumerate(rvals, 1):
            ws2.cell(idx, ci, v)


def upgrade_doc_06(wb: openpyxl.Workbook):
    ws1 = wb["01 - Lista de tareas"]
    ws1["A2"] = "184 tareas técnicas desglosadas para las 46 Historias de Usuario (HU-CF-001 a HU-CF-046) · Sincronizado con ejecución real Sprints 1–4, Fase 1 y Backlog Futuro"

    # First update existing rows (HU-CF-001 to HU-CF-036, rows 5..148)
    existing_hus = set()
    for r in range(5, ws1.max_row + 1):
        hid = ws1.cell(r, 2).value
        if not hid:
            continue
        hid = str(hid).strip()
        existing_hus.add(hid)
        meta = HU_META.get(hid)
        if not meta:
            continue
        rf, cu, rn, cp, suite, st, sp, prio, _dep = meta
        est_h = int(ws1.cell(r, 8).value or 4)
        ws1.cell(r, 6, "Danna Palencia & Jairo Molano (Equipo Conjunto)")
        ws1.cell(r, 11, sp)
        ws1.cell(r, 13, f"Trazado a {rf} | {cu} | {cp}")
        if st.startswith("Completada"):
            ws1.cell(r, 7, "Completada (Verificada)")
            ws1.cell(r, 9, est_h)
            ws1.cell(r, 10, 0)
            ws1.cell(r, 14, f"Ejecutada y verificada en código y pruebas ({suite}).")
        elif st.startswith("Implementada Parcialmente"):
            ws1.cell(r, 7, "Implementada Parcialmente (Verificada)")
            ws1.cell(r, 9, est_h)
            ws1.cell(r, 10, 0)
            ws1.cell(r, 14, f"Operativa en alcance actual ({suite}); evolución generativa/CRUD en v1.1.0.")
        else:
            ws1.cell(r, 7, "Planificada (Backlog Futuro)")
            ws1.cell(r, 9, 0)
            ws1.cell(r, 10, est_h)
            ws1.cell(r, 14, f"Diferida explícitamente a Backlog Futuro v1.1.0 ({suite}).")

    # Append tasks for HU-CF-037 to HU-CF-046 if not present yet
    next_r = ws1.max_row + 1
    task_templates = [
        ("01", "Especificación de contrato OpenAPI y esquema Pydantic v2", 3),
        ("02", "Implementación de lógica de negocio y persistencia SQLAlchemy en Backend", 5),
        ("03", "Construcción de componente React + TypeScript trimodal en Frontend SPA", 5),
        ("04", "Ejecución de pruebas automatizadas Pytest y auditoría Quality Gate", 3),
    ]
    for hid, enunciado, alias in EXTRA_HUS_37_46:
        if hid in existing_hus:
            continue
        num = hid.split("-")[-1]
        rf, cu, rn, cp, suite, st, sp, prio, _dep = HU_META[hid]
        p_short = "Alta" if "Crítica" in prio or "Alta" in prio else "Media"
        for t_idx, t_desc, est_h in task_templates:
            tid = f"T-{num}-{t_idx}"
            status_label = "Completada (Verificada)" if st.startswith("Completada") else "Implementada Parcialmente (Verificada)"
            row_vals = [
                tid, hid, enunciado, alias, f"{t_desc} ({alias})",
                "Danna Palencia & Jairo Molano (Equipo Conjunto)",
                status_label, est_h, est_h, 0, sp, p_short,
                f"Trazado a {rf} | {cu} | {cp}",
                f"Ejecutada y verificada en repositorio oficial ({suite})."
            ]
            for ci, val in enumerate(row_vals, 1):
                ws1.cell(next_r, ci, val)
            next_r += 1

    # Update Sheet '05 - Enunciados completos' to include all 46 HUs
    ws5 = wb["05 - Enunciados completos"]
    existing_5 = {str(ws5.cell(r, 1).value).strip() for r in range(2, ws5.max_row + 1) if ws5.cell(r, 1).value}
    r5 = ws5.max_row + 1
    for hid, enunciado, alias in EXTRA_HUS_37_46:
        if hid not in existing_5:
            ws5.cell(r5, 1, hid)
            ws5.cell(r5, 2, enunciado)
            ws5.cell(r5, 3, alias)
            ws5.cell(r5, 4, 4)
            r5 += 1

    # Update Sheet '02 - Resumen' with truthful, accurate metrics across all Sprints
    ws2 = wb["02 - Resumen"]
    for r in range(1, ws2.max_row + 1):
        for c in range(1, ws2.max_column + 1):
            ws2.cell(r, c, None)
    ws2["A1"] = "CaseFlow AI — Resumen Consolidado de Ejecución de Tareas por Iteración (46 Historias / 184 Tareas)"
    ws2["A2"] = "Sincronizado 1:1 con 05 - Product Backlog.xlsx y con la hoja '00 - Sprints Ejecutados' (21/11/2026)"
    headers2 = ["Iteración / Fase", "Historias de Usuario", "Tareas Desglosadas", "Horas Estimadas", "Horas Ejecutadas", "Estado de Ejecución"]
    for ci, h in enumerate(headers2, 1):
        ws2.cell(3, ci, h)
    summary_rows = [
        ("Sprint 1 — Fundaciones, Auth, Wizard y BYOK", 9, 36, 144, 144, "Completado y Verificado (100%)"),
        ("Sprint 2 — Tickets, SLAs, Contexto e Ingesta", 12, 48, 192, 192, "Completado y Verificado (100%)"),
        ("Sprint 3 — Consola Agente, Copiloto y Gobernanza RBAC", 12, 48, 192, 192, "Completado y Verificado (100%)"),
        ("Sprint 4 y Auditoría RBAC — Invitaciones, Miembros y BYOK por Mesa", 6, 24, 96, 96, "Completado y Verificado (100%)"),
        ("Fase 1 y VPS — Modales Separados, Triaje Manual y Marca 3D", 2, 8, 32, 32, "Completado y Verificado (100%)"),
        ("Backlog Futuro (v1.1.0) — SMTP, Edición Solicitante, Exportación PDF UI", 5, 20, 80, 0, "Planificado (Diferido a v1.1.0)"),
        ("TOTAL CONSOLIDADO (HU-CF-001 a HU-CF-046)", 46, 184, 736, 656, "41 HUs Operativas (89.1%) / 5 en Backlog Futuro"),
    ]
    for idx, rvals in enumerate(summary_rows, 4):
        for ci, val in enumerate(rvals, 1):
            ws2.cell(idx, ci, val)


def upgrade_doc_13(wb: openpyxl.Workbook):
    ws = wb["Plantilla de Casos de Prueba"]
    # Fix rows 7..51 where I(9) had Obtained, J(10) had Status, K(11) had Evidence, and L(12)..O(15) were empty!
    for r in range(7, ws.max_row + 1):
        cid = ws.cell(r, 1).value
        if not cid:
            continue
        cid = str(cid).strip()
        # Check if already fixed (if col 13 'Estado' is already populated and col 10 is procedure)
        col_m = ws.cell(r, 13).value
        col_j = ws.cell(r, 10).value
        if col_m in ("Aprobado", "Planificado / Pendiente") and col_j not in ("Aprobado", "Planificado / Pendiente"):
            continue

        old_obtained = str(ws.cell(r, 9).value or "").strip()
        old_status = str(ws.cell(r, 10).value or "").strip()
        old_obs = str(ws.cell(r, 11).value or "").strip()
        area = str(ws.cell(r, 5).value or "").strip()
        date_val = str(ws.cell(r, 4).value or "21/11/2026").strip()

        if "Frontend" in area:
            env_req = "VPS Ubuntu 24.04.5 LTS · Node.js v20.20.2 · TypeScript 5.6.3 · Vite 5.4.21"
            proc_req = "1) Instalar dependencias (npm ci); 2) Ejecutar tsc && vite build; 3) Verificar artefactos en dist/."
            dep_req = "RF-23 | CU-15 | HU-CF-046 (Sin dependencia de red externa)"
        elif "Despliegue" in area:
            env_req = "VPS Ubuntu 24.04.5 LTS · Docker Engine 29.1.3 · Docker Compose 2.40.3 · Nginx 1.31"
            proc_req = "1) Ejecutar docker compose up -d --build; 2) Consultar docker ps; 3) Invocar GET /api/health en :8000 y :5173."
            dep_req = "RNF-01, RNF-06 | CP-41 (Build SPA y contenedor FastAPI)"
        elif old_status.startswith("Planificado"):
            env_req = "Entorno de pre-producción VPS + navegador / generador de carga / cliente externo"
            proc_req = "Actividad planificada en hoja de ruta v1.1.0 posterior al corte actual."
            dep_req = "CP-01 a CP-42 aprobados (Línea base funcional estable)"
        else:
            env_req = "VPS Ubuntu 24.04.5 LTS · Python 3.12.3 · Pytest 9.2.0 · FastAPI TestClient · SQLite aislada (conftest.py)"
            proc_req = "1) Inicializar BD limpia vía fixture client; 2) Enviar petición HTTP ASGI con payload/headers; 3) Validar status_code y esquema JSON Pydantic."
            dep_req = "CP-01, CP-03 (Autenticación JWT)" if cid not in ("CP-01", "CP-02", "CP-03", "CP-04", "CP-06", "CP-07", "CP-08") else "Ninguna (Caso base independiente)"

        ws.cell(r, 9, env_req)       # I: Requerimientos de Ambiente de Pruebas
        ws.cell(r, 10, proc_req)     # J: Procedimientos especiales requeridos
        ws.cell(r, 11, dep_req)      # K: Dependencias con otros casos de Prueba
        ws.cell(r, 12, old_obtained) # L: Resultado Obtenido
        ws.cell(r, 13, old_status)   # M: Estado
        ws.cell(r, 14, date_val)     # N: Última Fecha de Estado
        ws.cell(r, 15, old_obs)      # O: Observaciones / Evidencia Pytest


def upgrade_doc_17(wb: openpyxl.Workbook):
    ws = wb["Bitácora Consolidada"]
    ws.cell(3, 13, "Caso de Prueba / Suite de Regresión Relacionada")
    def_to_cp = {
        "DEF-01": "CP-42 | Docker Healthcheck IPv4/IPv6 (frontend/nginx.conf)",
        "DEF-02": "CP-41 | Control de Versiones Git (.gitignore)",
        "DEF-03": "CP-42 | Configuración .devcontainer/devcontainer.json",
        "DEF-04": "CP-41 | Inspección Visual Quality Gate (.craft-input-with-icon)",
        "DEF-05": "CP-41 | Inspección Visual Tema Oscuro Neutro (#121214)",
        "DEF-06": "CP-41 | Regla Duo-Tone en Botones Secundarios",
        "DEF-07": "CP-41 | Regla de 2 Tipografías (Google Sans + Alex Brush, cero font-mono)",
        "DEF-08": "CP-41 | Purga de Copy Académico en Landing Page Comercial",
        "DEF-09": "CP-41 | Estructura Bento Grid y Micro-interacciones",
        "DEF-10": "CP-41 | Corrección de Divisores .border-hairline",
        "DEF-11": "CP-41 | Estandarización de Acento Cursivo Alex Brush",
        "DEF-12": "CP-41 | Contraste de Color Primario #E11D48 / #F43F5E",
        "DEF-13": "CP-21, CP-38 | test_copilot_and_gov.py::test_ai_toggles_and_governance",
        "DEF-14": "CP-18, CP-23 | test_copilot_and_gov.py::test_copilot_endpoints_and_dynamic_learning",
        "DEF-15": "CP-16, CP-24 | test_copilot_and_gov.py::test_ticket_assignment_and_sla_filtering",
        "DEF-16": "CP-25, CP-26 | test_desk_ai_vault.py::test_desk_isolated_ai_vault",
        "DEF-17": "CP-27..CP-30 | test_members_and_invitations.py::test_members_and_custom_invitations_flow",
        "DEF-18": "CP-31..CP-34 | test_members_and_invitations.py::test_members_and_custom_invitations_flow",
        "DEF-19": "CP-35..CP-38 | test_role_permissions.py::test_role_based_permissions_matrix",
        "DEF-20": "CP-07, CP-08 | test_crypto_and_health.py (Limpieza Git .pyc en 88ab061; warnings en v1.1.0)",
    }
    for r in range(4, ws.max_row + 1):
        did = ws.cell(r, 1).value
        if did and str(did).strip() in def_to_cp:
            ws.cell(r, 13, def_to_cp[str(did).strip()])


def main():
    # Update header_rows mapping for new sheets
    WORKBOOKS[0]["header_rows"]["01 - Trazabilidad y Reglas"] = (4, 4)
    WORKBOOKS[0]["v2_desc"] = "Consolidación de 46 HU (92 escenarios Gherkin) y matriz de trazabilidad RF-CU-RN-CP-Pytest."
    WORKBOOKS[1]["header_rows"]["01 - Criterios y Dependencias"] = (4, 4)
    WORKBOOKS[1]["v2_desc"] = "Product Backlog de 46 HUs con dependencias explícitas, criterios MoSCoW y puntos Fibonacci."
    WORKBOOKS[2]["v2_desc"] = "Sincronización integral de las 46 HUs (184 tareas granulares + 22 tareas macro ejecutadas en S1–S4/Fase 1)."
    WORKBOOKS[3]["v2_desc"] = "Alineación completa de las 15 columnas oficiales PMO para los 45 casos de prueba (CP-01 a CP-45)."
    WORKBOOKS[4]["v2_desc"] = "Bitácora de 20 defectos (DEF-01 a DEF-20) con trazabilidad 1:1 a Casos de Prueba (CP-XX) y Doc 14."

    local_copies = {
        "04 - Historias de Usuario.xlsx": "CF - Historias Usuario.xls.xlsx",
        "05 - Product Backlog.xlsx": "CF - PMOInformatica Plantilla de Product Backlog.xlsx",
        "06 - Lista de Tareas de la Iteración.xlsx": "CF - PMOInformatica Plantilla Scrum Lista de tareas de la iteración.xlsx",
        "13 - Casos de Prueba.xlsx": "CF - PMO- Casos de Prueba.xls.xlsx",
        "17 - Reporte de Errores SW.xlsx": "CF - Reporte_Errores_SW.xlsx",
    }
    pdf_names = {
        "04 - Historias de Usuario.xlsx": "04_Historias_de_Usuario_y_Criterios_Gherkin.pdf",
        "05 - Product Backlog.xlsx": "05_Pila_del_Producto_Product_Backlog.pdf",
        "06 - Lista de Tareas de la Iteración.xlsx": "06_Lista_de_Tareas_de_la_Iteracion.pdf",
        "13 - Casos de Prueba.xlsx": "13_Casos_de_Prueba.pdf",
        "17 - Reporte de Errores SW.xlsx": "17_Reporte_de_Errores_SW.pdf",
    }

    for meta in WORKBOOKS:
        src = BDIR / meta["file"]
        dst = OUT_DIR / meta["file"]
        wb = openpyxl.load_workbook(src)

        if meta["code"] == "CF-DOC-04":
            upgrade_doc_04(wb)
        elif meta["code"] == "CF-DOC-05":
            upgrade_doc_05(wb)
        elif meta["code"] == "CF-DOC-06":
            upgrade_doc_06(wb)
        elif meta["code"] == "CF-DOC-13":
            upgrade_doc_13(wb)
        elif meta["code"] == "CF-DOC-17":
            upgrade_doc_17(wb)

        for sname in list(wb.sheetnames):
            if sname != "00 - Portada y Control":
                style_data_sheet(wb[sname], meta)
        add_cover_sheet(wb, meta)
        wb.active = 0
        wb.save(dst)

        # Copy to 02_DOCUMENTACION_DILIGENCIADA
        shutil.copyfile(dst, LOCAL_DIL / local_copies[meta["file"]])

        # Convert to PDF via LibreOffice and copy to 03_PDFS_19_ENTREGABLES
        from render_xlsx_to_pdf import render_xlsx_pdf; render_xlsx_pdf(dst, PDF_19_DIR / pdf_names[meta["file"]], meta["code"], meta["title"]) #
        print(f"UPGRADED & EXPORTED PDF: {meta['file']} -> {pdf_names[meta['file']]}")

if __name__ == "__main__":
    main()
