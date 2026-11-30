---
name: caseflow-document-audit
description: >-
  Especialista independiente en auditoría documental, revisión técnica, coherencia inter-documental y control de calidad
  visual para CaseFlow AI. Aplicar rúbrica ponderada 0–100 (7 dimensiones) y condiciones críticas obligatorias antes de aprobar cualquier documento.
---

# Especialización: Auditoría Documental y Control de Calidad Independiente (CaseFlow AI)

## 1. Propósito y Alcance
Actuar como auditor independiente de calidad técnica, editorial y visual sobre cada documento de **CaseFlow AI**. Ningún documento intervenido puede marcarse como finalizado sin superar esta auditoría — incluyendo inspección visual real de las páginas renderizadas.

## 2. Rúbrica Ponderada Obligatoria (0–100)

| Dimensión | Peso | Qué Evaluar |
|---|---:|---|
| Integridad de la información | 20 % | Cero pérdida de datos relevantes respecto al original; cero información inventada; datos verificables contra código/tests reales. |
| Coherencia técnica | 20 % | Consistencia arquitectónica, de modelo de datos, endpoints, métricas de pruebas y terminología con el repositorio y con los demás documentos. |
| Claridad y comprensión | 15 % | Narrativa precisa, eliminación de muros de texto, explicaciones que introducen e interpretan tablas y figuras. |
| Organización y estructura | 15 % | Jerarquía lógica de secciones, tablas de control documental, portada unificada, referencias y flujo de lectura natural. |
| Calidad visual y diagramación | 15 % | Diagramas con estándar `theme: neutral` + `Merriweather Variable`, alta resolución, sin recortes ni cruces innecesarios, ubicación contextual y pie de figura numerado. |
| Cumplimiento del estándar documental | 10 % | Alineación con la Plantilla Maestra y preservación íntegra de plantillas institucionales PMO donde corresponda. |
| Redacción y ortografía | 5 % | Español técnico profesional, ortografía y tildes impecables, ausencia de placeholders (`[Nombre...]`, `TBD`, `TODO`). |
| **Total** | **100 %** | **Puntuación ponderada final** |

### Escala de Clasificación
- **95–100:** Excelente.
- **90–94:** Muy bueno.
- **80–89:** Aceptable con mejoras menores.
- **70–79:** Requiere correcciones.
- **< 70:** No aprobado.

## 3. Condiciones Críticas Eliminatorias (Veto Automático)
Un documento **REGRESA A CORRECCIÓN INMEDIATAMENTE** (independientemente de su puntaje) si presenta cualquiera de estas fallas:
1. Pérdida de información técnica o documental relevante respecto al respaldo original.
2. Presencia de cualquier bloque de código Mermaid visible en el documento final (` ```mermaid `, `flowchart`, `sequenceDiagram`, `erDiagram`, `classDiagram`, `C4Context`, etc. como texto plano/código).
3. Presencia de diagramas conceptualmente erróneos, con texto recortado, pixelados, deformados o con errores de renderizado.
4. Incumplimiento o alteración arbitraria de una plantilla institucional PMO aplicable.
5. Información, métricas, pruebas o componentes inventados no respaldados por el código o documentación original.
6. Falta de inspección visual real de las páginas renderizadas (PDF -> PNG).

## 4. Procedimiento de Auditoría por Lote
1. **Comparación contra respaldo original:** Verificar que todos los requisitos, casos de uso, entidades, defectos, pruebas y decisiones del archivo en `00_BACKUP_ORIGINAL_2026-11-21/` estén preservados.
2. **Escaneo automatizado de defectos:** Comprobar ausencia de bloques Mermaid residuales, placeholders (`[...]`, `TBD`), caracteres rotos y verificación de inventario de imágenes.
3. **Inspección visual página por página:** Convertir el documento final (`.docx` vía LibreOffice o Google Doc vía `gdrive readonly export --format pdf`) a PDF, rasterizar páginas a PNG con `pymupdf`, e inspeccionar visualmente portada, tablas, diagramas, saltos de página, encabezados/pies y legibilidad.
4. **Cruce inter-documental:** Validar consistencia de cifras clave (n.º de tests, cobertura, entidades BD, casos de uso, roles, integrantes del equipo horizontal, docente Product Owner Eduardo Martínez Vidal, INNOVASOFT IX).
5. **Emisión de dictamen:** Reportar puntuación por cada una de las 7 dimensiones, puntaje total ponderado, lista de hallazgos críticos/menores y veredicto explícito (`APROBADO` o `DEVUELTO A CORRECCIÓN`).
