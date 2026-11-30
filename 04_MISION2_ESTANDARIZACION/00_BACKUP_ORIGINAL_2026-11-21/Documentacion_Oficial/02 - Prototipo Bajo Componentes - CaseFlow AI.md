# Documento 02: Prototipo Bajo Componentes — CaseFlow AI

| Campo | Detalle |
| :---- | :---- |
| **Proyecto** | CaseFlow AI — Plataforma Inteligente Multi-Tenant de Mesas de Ayuda (BYOK) |
| **Institución** | Universidad Surcolombiana (USCO) — Programa de Ingeniería de Software |
| **Asignatura** | Ingeniería de Software – Electiva 1 |
| **Docente Supervisor y Product Owner** | Ing. Eduardo Martínez Vidal |
| **Equipo de Desarrollo** | Danna Nerieth Palencia & Jairo Molano Salgado (Trabajo horizontal conjunto) |
| **Fecha de Normalización** | 21 de noviembre de 2026 (Versión inicial del prototipo: 22/10/2026) |
| **Versión Documental** | 2.0 (Evolución verificada de Prototipo Conceptual a SPA Cliente-Servidor en Producción) |

---

## 1\. Introducción

El presente documento consolida la arquitectura de interfaz y la descomposición modular basada en componentes de **CaseFlow AI**. Recupera íntegramente el diseño conceptual documentado en la versión 1.0 del 22 de octubre de 2026 (prototipo navegable demostrativo con seis módulos funcionales y un motor heurístico de asistencia) y documenta su materialización real y verificable en el repositorio oficial (`frontend/src/`) como una aplicación web de página única (**SPA**) en **React 18, TypeScript 5.6, Tailwind CSS 3.4 y Framer Motion 11**, conectada mediante API REST al backend FastAPI.

## 2\. Objetivos

- **Objetivo General:** Documentar de manera precisa la descomposición de componentes de interfaz de CaseFlow AI, sus responsabilidades, contratos de comunicación con el backend REST y reglas de diseño visual.  
- **Objetivos Específicos:**  
  1. Conservar la trazabilidad entre los siete conjuntos funcionales del prototipo inicial (31 casos de uso conceptuales y 5 capacidades de IA) y los 14 componentes React implementados.  
  2. Especificar el sistema visual trimodal (Claro, Oscuro Neutro y AMOLED), la paleta Duo-Tone y los controles de ergonomía y accesibilidad.  
  3. Detallar la separación de responsabilidades en los flujos críticos (autenticación, creación de mesas, incorporación por enlace, radicación, inspección limpia y atención formal de tickets).

## 3\. Evolución del Prototipo Conceptual a la Implementación Real

| Dimensión | Prototipo Inicial (22/10/2026 — v1.0) | Implementación Actual Verificada (21/11/2026 — v2.0) |
| :---- | :---- | :---- |
| **Arquitectura** | SPA demostrativa aislada con `mockData.ts` en memoria | Aplicación Cliente-Servidor no monolítica: SPA React \+ FastAPI REST \+ SQLite WAL (Docker / VPS) |
| **Roles y Multi-Tenancy** | 2 roles en un único espacio (Usuario Regular / Soporte) | Modelo Multi-Tenant por Mesa de Ayuda con 3 roles RBAC por espacio (`admin`, `agent`, `requester`) |
| **Autenticación** | Simulada en `AuthContext` local | Real con JWT (HS256), hashing Bcrypt y protección de endpoints en servidor |
| **Modales de Tickets** | Modal único de detalle y edición | Separación estricta: `TicketViewModal` (inspección y triaje) y `TicketAttendModal` (atención formal, notas internas y Copiloto) |
| **Identidad Visual** | Prototipo base Tailwind | Sistema Trimodal (Claro / Oscuro Neutro / AMOLED), Duo-Tone (`#F43F5E`/`#E11D48` \+ Negro/Blanco), tipografías Google Sans \+ Alex Brush, botones pill (`rounded-full`) e isotipo vectorial 3D (`CaseFlowLogo.tsx`) |
| **Integración IA** | Heurísticas locales en frontend | Bóveda BYOK cifrada en backend con ping HTTPS real (`ai_service.py`) \+ motor contextual sobre `HelpDeskContext` persistido (`ai_context.py`) |

## 4\. Arquitectura de Componentes React Implementada (`frontend/src/`)

```
flowchart TD
    Main["main.tsx"] --> App["App.tsx (Estado Global, Tema Trimodal, Sesión JWT, ?join=)"]
    App --> Nav["Navbar.tsx + CaseFlowLogo.tsx + ThemeSelector.tsx"]
    App --> Landing["LandingPage.tsx (Vista Pública Comercial)"]
    App --> Auth["AuthModal.tsx (Login / Registro JWT)"]
    App --> Dash["Dashboard.tsx ('Mis Mesas de Ayuda')"]
    App --> Work["WorkspaceView.tsx (Consola Multi-Pestaña RBAC)"]

    Dash --> Wiz["OnboardingWizardModal.tsx (4 Pasos)"]
    Dash --> Join["JoinDeskModal.tsx (Preview & Unión por Link/Código)"]

    Work --> Create["TicketCreateModal.tsx (Radicación sin Prioridad / Asistida)"]
    Work --> View["TicketViewModal.tsx (Lectura Íntegra + Triaje Staff)"]
    Work --> Attend["TicketAttendModal.tsx (Atención, Notas Internas, Copiloto)"]
    Work --> Ingest["RetrospectiveIngestionModal.tsx (Ingesta Histórica)"]

    App -.-> API["api.ts (Cliente HTTP Tipado -> /api/*)"]
```

## 5\. Catálogo Detallado de Componentes de Interfaz

| Componente (`frontend/src/components/`) | Responsabilidad Técnica | Endpoints Consumidos | Controles RBAC / UX |
| :---- | :---- | :---- | :---- |
| **`CaseFlowLogo.tsx`** | Isotipo vectorial oficial 3D duo-tone y wordmark web escalable | N/A | Adaptación automática a modos Claro, Oscuro y AMOLED |
| **`ThemeSelector.tsx`** | Conmutador interactivo en vivo entre Claro, Oscuro Neutro y AMOLED | N/A (`localStorage`) | Botones pill con feedback táctil |
| **`Navbar.tsx`** | Barra superior de navegación con marca, tema, perfil y cierre de sesión | `/api/auth/me` | Libre de píldoras de estado de IA redundantes |
| **`LandingPage.tsx`** | Presentación comercial de 4 macro-secciones con mockups nativos y acceso directo | N/A | Cero pruebas sintéticas públicas y cero texto académico |
| **`AuthModal.tsx`** | Registro e inicio de sesión con manejo de errores HTTP 400/401 | `/api/auth/login`, `/api/auth/register` | `AnimatePresence` \+ `backdrop-blur-md` pantalla completa |
| **`Dashboard.tsx`** | Conmutador central 'Mis Mesas de Ayuda' con tarjetas Bento y métricas | `/api/desks` | Sin bóveda global de IA; accesos directos a Crear y Unirse |
| **`OnboardingWizardModal.tsx`** | Asistente en 4 pasos (Identidad, Categorías, Prioridades/SLA, Confirmación) | `POST /api/desks/wizard` | Operación 100% autónoma sin requerir API Key |
| **`JoinDeskModal.tsx`** | Previsualización de mesa/rol e incorporación mediante enlace o código | `GET /invitations/{code}/preview`, `POST /desks/join` | Detección automática del parámetro `?join=CODIGO` |
| **`WorkspaceView.tsx`** | Consola principal con pestañas condicionales, métricas Bento, gráficas SVG y filtros SLA | `/api/desks/{slug}/*` | Pestañas administrativas visibles únicamente si `role === 'admin'` |
| **`TicketCreateModal.tsx`** | Radicación de nuevas incidencias con botón opcional de refinamiento asistido | `POST /tickets`, `POST /ai/refine-ticket` | Los solicitantes no eligen prioridad manualmente |
| **`TicketViewModal.tsx`** | Lectura íntegra sin truncamiento, línea de tiempo y triaje rápido de prioridad para staff | `GET /tickets/{code}`, `PATCH /priority` | Notas internas excluidas para solicitantes; triaje solo staff/admin |
| **`TicketAttendModal.tsx`** | Atención técnica: toma de caso, respuesta pública/interna, diagnóstico y Copiloto | `PATCH /assign`, `POST /comments`, `PATCH /status`, `/copilot/*` | Exclusivo para roles `agent` y `admin` |
| **`RetrospectiveIngestionModal.tsx`** | Ingesta de tickets históricos y directrices para sintetizar `Help Desk Context` | `POST /context/ingest` | Exclusivo para rol `admin` |

> **Nota de Mantenimiento:** El componente heredado `TicketDetailModal.tsx` fue reemplazado funcionalmente en Fase 1 por la dupla `TicketViewModal.tsx` y `TicketAttendModal.tsx` para garantizar la separación de responsabilidades entre consulta y atención.

## 6\. Sistema de Diseño Visual (Software Craft Trimodal)

1. **Dos Tipografías Exclusivas:** *Google Sans* para toda la lectura, tablas y formularios; *Alex Brush* para acentos editoriales. Se prohíben fuentes monoespaciadas (`font-mono`) en la interfaz de usuario.  
2. **Paleta Duo-Tone Estricta:**  
   - **Acento Primario:** Salmón / Fucsia (`#E11D48` en modo claro, `#F43F5E` en modos oscuros).  
   - **Alto Contraste Estructural:** Negro carbón en modo claro (`#09090B`) y Blanco puro (`#FFFFFF`) en modos oscuros.  
   - **Superficies Neutras (sin tinte azulado):** `#FFFFFF`/`#F8F9FA` (Claro), `#121214`/`#18181B`/`#232328` (Oscuro Neutro) y `#000000`/`#0A0A0C` (AMOLED).  
3. **Geometría y Movimiento:** Botones en forma de píldora (`rounded-full`) con micro-animaciones (`hover:scale-105`), bordes `hairline` de 1 px y modales con `AnimatePresence` \+ desenfoque completo (`fixed inset-0 z-[100] backdrop-blur-md`).

## 7\. Verificación de Compilación del Prototipo de Producción

La compilación del paquete SPA fue verificada directamente en el servidor VPS (`Node.js v20.20.2`, `TypeScript 5.6.3`, `Vite 5.4.21`) mediante `npm run build` (`tsc && vite build`):

- **Errores TypeScript:** 0\.  
- **Tiempo de compilación:** 2.24 segundos.  
- **Activos generados:** `dist/index.html` (1.04 kB), `dist/assets/index-*.css` (36.44 kB / 6.81 kB gzip) y `dist/assets/index-*.js` (423.31 kB / 115.59 kB gzip).