# ENTREGABLE C: Auditoría Documental Inicial e Inventario de Respaldo

**Proyecto:** CaseFlow AI — Plataforma Inteligente Multi-Tenant de Mesas de Ayuda (BYOK)  
**Fecha de Auditoría y Respaldo:** 21 de noviembre de 2026  
**Respaldo en Google Drive:** `00_PROYECT_CONTEXT/Respaldo_Documentacion_Pre_Mision2_2026-11-21` (`ID: 1tD-Ex70aixMbkufVqFCeEYZr28LlLL3_`)  
**Respaldo Local Verificado:** `/home/molano/CaseFlow/04_MISION2_ESTANDARIZACION/00_BACKUP_ORIGINAL_2026-11-21/`  

---

## 1. Resumen del Inventario Auditado (Sin Excepciones)

Se inspeccionaron individualmente **45 archivos** del proyecto:
- **10 Plantillas Institucionales PMO originales** (`01_DOCUMENTACION_FORMATOS/` / `Plantillas_Institucionales_PMO/`).
- **19 Documentos Oficiales** en `Documentación Oficial/` (5 Word `.docx` PMO, 5 Excel `.xlsx` PMO, 9 Google Docs técnicos).
- **14 Entregables de Desarrollo** en `Entregables del desarrollo/` (4 Google Docs de Sprints 1–4, 4 Word `.docx`, 6 PDFs incluyendo Informe de Auditoría RBAC).
- **2 Documentos Raíz en Drive** (`Guión y Showcase Técnico de Triggers en PostgreSQL` y `plan.md`).
- **Verificación de Comentarios Colaborativos:** Los 14 Google Docs auditados registraron **0 comentarios abiertos/sin resolver**, habilitando actualización editorial integral limpia con respaldo completo previo.

---

## 2. Inventario Exhaustivo de Códigos Mermaid Existentes (17 Bloques Detectados y Respaldados)

Todos los códigos fuente originales fueron extraídos y respaldados intactos en `/home/molano/CaseFlow/04_MISION2_ESTANDARIZACION/01_ORIGINAL_MERMAID_BACKUP/`:

| ID Respaldo | Documento de Origen | Tipo Detectado | Estado Original | Diagnóstico y Plan de Acción |
|---|---|---|---|---|
| `ORIG_MMD_01` | `02 - Prototipo Bajo Componentes` (GDoc) | `flowchart TD` (18L) | Código visible sin imagen | Reemplazar por `DIAG_02_01_componentes_spa` (ELK + subgraphs) + enriquecer con `DIAG_02_02_journey_soporte`. |
| `ORIG_MMD_02` | `07 - Diagrama de Clases` (GDoc) | `classDiagram` (149L) | Código visible sin imagen; 13 clases en un bloque gigante ilegible | Reemplazar por vista panorámica `DIAG_07_01` + 2 vistas detalladas (`DIAG_07_02`, `DIAG_07_03`). |
| `ORIG_MMD_03` | `09 - Modelo Relacional` (GDoc) | `erDiagram` (136L) | Código visible sin imagen; 11 tablas en un bloque gigante | Reemplazar por ER panorámico `DIAG_09_01` + 2 subesquemas detallados (`DIAG_09_02`, `DIAG_09_03`). |
| `ORIG_MMD_04` | `10 - Diagrama de Despliegue` (GDoc) | `flowchart TB` (44L) | Código visible sin imagen; dice "32 Endpoints" (real: 38 rutas) | Corregir cifra real (38 rutas / 36 negocio + 2 sondas), renderizar `DIAG_10_01` + añadir `DIAG_10_02` (`architecture-beta`). |
| `ORIG_MMD_05` | `18 - Integración de IA` (GDoc) | `flowchart LR` (11L) | Código visible sin imagen | Reemplazar por `DIAG_18_01` + añadir `DIAG_18_02` (`sequenceDiagram` BYOK) y `DIAG_18_03` (`flowchart` gobernanza RBAC). |
| `ORIG_MMD_06` | `08 - PMO-Casos de Uso.docx` (Word) | `flowchart LR` (110L) | Código crudo en `Consolas` dentro del DOCX | Reemplazar por `DIAG_08_01_casos_de_uso` (ELK por módulos) + añadir `DIAG_08_02_secuencia_ticket_byok`. |
| `ORIG_MMD_07..12` | `Entregable Sprint 2` (GDoc + DOCX + 2 PDFs) | 2 `flowchart` (LR y TD) | Código crudo y caracteres escapados `\\` visibles en GDoc, DOCX y PDFs | Reemplazar en GDoc, DOCX y regenerar PDFs con `DIAG_ENT2_01` y `DIAG_ENT2_02`. |
| `ORIG_MMD_13..16` | `Guión Triggers PostgreSQL` (Root GDoc) | 4 `erDiagram` | 4 bloques de código ER visibles | Reemplazar los 4 bloques por `DIAG_TRIG_01`..`04` renderizados manteniendo intacto el guión técnico SQL. |
| `ORIG_MMD_17` | `plan.md` (Root) | `graph TD` (49L) | Código Markdown fuente | Renderizar copia visual `DIAG_PLAN_01` para repositorio de diagramas (sin romper `plan.md` histórico). |

---

## 3. Hallazgos Críticos de Auditoría por Documento (19 Documentos Oficiales + Entregables)

### 3.1. Inconsistencias Técnicas y Editoriales Detectadas
1. **Inconsistencia en Conteo de Endpoints FastAPI:** Docs `03`, `10`, `11`, `18` y `19` reportaban alternativamente "32 endpoints" o "37 rutas". Auditoría directa del código (`backend/app/`) confirma **38 rutas HTTP operativas** (36 endpoints de negocio bajo `/api/*` en 5 routers + 2 sondas `/` y `/api/health`). Se corregirá uniformemente en todos los documentos.
2. **TOC con Placeholders Obsoletos en Doc `03` (`03 - PMOI-Documento de requerimientos.docx`):** La tabla de contenido en la página 1 todavía mostraba `9.1. (Nombre de la funcionalidad 1)`, `9.2. (Nombre de la funcionalidad 2)`, `9.3. (Nombre de la funcionalidad N)` y números de página desfasados.
3. **Cortes de Tabla en Portadas PMO (`01`, `03`, `08`, `11`):** `Historial de versiones` comienza al final de la página 1 y parte su primera fila hacia la página 2.
4. **Portada e Índices Desalineados en Doc `12` (`12 - Informe de Pruebas de Software.docx`):** Indentación irregular en la portada, referencia a `Imagen 1 - Gráfico de Incidentes por Criticidad` sin la gráfica real renderizada y minúscula en `ÍNDICE DE tablas`.
5. **Ausencia Total de Portada Unificada y Control de Versiones en los 9 Google Docs (`02`, `07`, `09`, `10`, `14`, `15`, `16`, `18`, `19`):** Arrancan directamente con H1 + tabla de 2 columnas sin logotipo, sin portada formal, sin historial de versiones, sin imágenes y con notas internas de borrador (`> Nota para Renderizado Visual...`).
6. **Falta de Enriquecimiento Gráfico en Documentos Clave:** Docs `01`, `03`, `11`, `12`, `14`, `15`, `16` y `19` contenían **0 diagramas técnicos/gráficas**, pese a describir arquitecturas, matrices de riesgo, 27 pruebas, cobertura por módulo (85%) y ciclos de vida de defectos/tickets.
7. **Configuración de Impresión y Tipografía Mixta en los 5 Excel PMO (`04`, `05`, `06`, `13`, `17`):** Hojas anchas (hasta 26 columnas) sin `fitToWidth=1` ni orientación horizontal (`landscape`), provocando cortes ilegibles al exportar a PDF, además de mezcla de fuentes (`Calibri`, `Carlito`, `Century Gothic`).
8. **Entregables de Desarrollo:**
   - `Entregable Sprint 1 - CaseFlow` (GDoc): Contenía sintaxis Markdown cruda escapada (`\#`, `\*\*`, `\>`) como texto literal.
   - `Entregable Sprint 2` (GDoc, DOCX y PDFs): Contenían bloques Mermaid crudos visibles.
   - `Informe_Auditoria_Roles_y_Calidad_CaseFlow.docx`: Contenía una tabla dibujada en arte ASCII (`+---+---+`) en lugar de una tabla Word nativa.
   - Portadas heterogéneas entre los entregables de Sprint 1, 2, 3, 4 y Auditoría.
