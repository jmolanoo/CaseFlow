import datetime
from app.database import SessionLocal, Base, engine
from app.models import (
    User, HelpDesk, HelpDeskMember, Category, Priority,
    Ticket, TicketComment, HelpDeskContext, AIFeatureToggle,
    HelpDeskInvitation, Notification
)
from app.auth import get_password_hash
from app.utils import utcnow


def seed_database():
    db = SessionLocal()
    try:
        print("Cleaning previous data...")
        Base.metadata.drop_all(bind=engine)
        Base.metadata.create_all(bind=engine)

        now = utcnow()
        print("Creating users...")
        pw_hash = get_password_hash("CaseFlow2026!")

        admin_user = User(
            email="admin@caseflow.co",
            full_name="Carlos Mendoza",
            hashed_password=pw_hash,
            created_at=now - datetime.timedelta(days=15),
        )
        agent_user = User(
            email="soporte@caseflow.co",
            full_name="Valeria Ríos",
            hashed_password=pw_hash,
            created_at=now - datetime.timedelta(days=14),
        )
        requester_user = User(
            email="usuario@caseflow.co",
            full_name="Santiago Torres",
            hashed_password=pw_hash,
            created_at=now - datetime.timedelta(days=10),
        )

        db.add_all([admin_user, agent_user, requester_user])
        db.commit()
        db.refresh(admin_user)
        db.refresh(agent_user)
        db.refresh(requester_user)

        print(f"Users created: Admin (ID {admin_user.id}), Agent (ID {agent_user.id}), Requester (ID {requester_user.id})")

        print("Creating Help Desk...")
        desk = HelpDesk(
            name="Centro de Servicios Tecnológicos",
            slug="centro-de-servicios",
            description="Mesa de ayuda unificada para la gestión integral de incidentes tecnológicos, soporte a usuarios, ciberseguridad e infraestructura de TI.",
            owner_id=admin_user.id,
            is_ai_enabled=False,
            created_at=now - datetime.timedelta(days=14),
        )
        db.add(desk)
        db.commit()
        db.refresh(desk)

        print("Adding members to Help Desk...")
        db.add_all([
            HelpDeskMember(help_desk_id=desk.id, user_id=admin_user.id, role="admin", is_active=True, created_at=now - datetime.timedelta(days=14)),
            HelpDeskMember(help_desk_id=desk.id, user_id=agent_user.id, role="agent", is_active=True, created_at=now - datetime.timedelta(days=14)),
            HelpDeskMember(help_desk_id=desk.id, user_id=requester_user.id, role="requester", is_active=True, created_at=now - datetime.timedelta(days=10)),
        ])
        db.commit()

        print("Creating Categories...")
        cat_hw = Category(help_desk_id=desk.id, name="Hardware & Estaciones", description="Fallas físicas en portátiles, monitores y periféricos", color="#f43f5e", icon="Cpu")
        cat_sw = Category(help_desk_id=desk.id, name="Software & Licencias", description="Sistemas operativos, ofimática y suite de productividad", color="#e11d48", icon="Layers")
        cat_net = Category(help_desk_id=desk.id, name="Redes & Conectividad", description="VPN corporativa, WiFi, switches y enlaces dedicados", color="#fb7185", icon="Wifi")
        cat_sec = Category(help_desk_id=desk.id, name="Accesos & Ciberseguridad", description="Gestión de identidades, MFA, credenciales y permisos", color="#71717a", icon="Shield")
        cat_cloud = Category(help_desk_id=desk.id, name="Infraestructura Cloud", description="Servidores virtuales, Docker, Kubernetes y bases de datos", color="#52525b", icon="Cloud")
        db.add_all([cat_hw, cat_sw, cat_net, cat_sec, cat_cloud])
        db.commit()
        for c in (cat_hw, cat_sw, cat_net, cat_sec, cat_cloud):
            db.refresh(c)

        print("Creating Priorities...")
        prio_baja = Priority(help_desk_id=desk.id, name="Baja", level=1, color="#71717a", sla_response_hours=24, sla_resolution_hours=72)
        prio_media = Priority(help_desk_id=desk.id, name="Media", level=2, color="#a1a1aa", sla_response_hours=8, sla_resolution_hours=24)
        prio_alta = Priority(help_desk_id=desk.id, name="Alta", level=3, color="#fb7185", sla_response_hours=4, sla_resolution_hours=12)
        prio_critica = Priority(help_desk_id=desk.id, name="Crítica", level=4, color="#f43f5e", sla_response_hours=1, sla_resolution_hours=4)
        db.add_all([prio_baja, prio_media, prio_alta, prio_critica])
        db.commit()
        for p in (prio_baja, prio_media, prio_alta, prio_critica):
            db.refresh(p)

        print("Creating Invitations...")
        inv_agent = HelpDeskInvitation(
            help_desk_id=desk.id,
            code="inv_soporte_2026",
            role="agent",
            label="Enlace Oficial para Especialistas de Soporte N2",
            created_by_id=admin_user.id,
            is_active=True,
            max_uses=20,
            uses_count=1,
            expires_at=now + datetime.timedelta(days=30),
            created_at=now - datetime.timedelta(days=14),
        )
        inv_requester = HelpDeskInvitation(
            help_desk_id=desk.id,
            code="inv_solicitantes_2026",
            role="requester",
            label="Enlace de Auto-Registro para Empleados y Solicitantes",
            created_by_id=admin_user.id,
            is_active=True,
            max_uses=100,
            uses_count=1,
            expires_at=now + datetime.timedelta(days=30),
            created_at=now - datetime.timedelta(days=10),
        )
        db.add_all([inv_agent, inv_requester])
        db.commit()

        print("Creating AI Feature Toggles...")
        db.add_all([
            AIFeatureToggle(help_desk_id=desk.id, feature_name="radicacion_asistida", role_requester=True, role_agent=True, role_admin=True, is_enabled=True),
            AIFeatureToggle(help_desk_id=desk.id, feature_name="copiloto_respuestas", role_requester=False, role_agent=True, role_admin=True, is_enabled=True),
            AIFeatureToggle(help_desk_id=desk.id, feature_name="diagnostico_casos", role_requester=False, role_agent=True, role_admin=True, is_enabled=True),
            AIFeatureToggle(help_desk_id=desk.id, feature_name="aprendizaje_resolucion", role_requester=False, role_agent=True, role_admin=True, is_enabled=True),
            AIFeatureToggle(help_desk_id=desk.id, feature_name="resumen_ejecutivo", role_requester=True, role_agent=True, role_admin=True, is_enabled=True),
        ])
        db.commit()

        print("Creating HelpDeskContext (Memoria Organizacional)...")
        context_md = f"""# Memoria Organizacional & Contexto Operativo: {desk.name}
> **Estado Operativo:** Operación Manual — Listo para activar BYOK al conectar tu API Key  
> **Arquitectura:** Asistencia Inteligente BYOK Multi-Tenant  
> **Última Actualización:** {now.strftime("%Y-%m-%d %H:%M:%S")} UTC  
> **Versión de Memoria:** 3

---

## 1. Directrices Fundacionales y Políticas de Atención
- Todo incidente con impacto sobre más de 10 usuarios o servicios de facturación/gateway se cataloga de prioridad **Crítica** (SLA 4 horas).
- Los diagnósticos de resolución deben documentar causa raíz y paso a paso exacto para alimentar el aprendizaje dinámico del copiloto.
- Se mantiene estricta privacidad de credenciales: ninguna contraseña o token debe quedar registrada en comentarios públicos o notas internas sin enmascarar.

---

## 2. Catálogo Oficial de Categorías y Especialistas
1. **Hardware & Estaciones:** Revisión física de conectores USB-C/HDMI, docking stations, laptops Lenovo ThinkPad y Dell Latitude.
2. **Software & Licencias:** Paquetería Windows 11 Enterprise, Docker Desktop corporativo, navegadores y certificados SSL.
3. **Redes & Conectividad:** Red WiFi corporativa (WPA3-Enterprise), túneles IPsec IKEv2 sede principal y VPN WireGuard.
4. **Accesos & Ciberseguridad:** Directorio activo, Microsoft Entra ID, rotación de MFA TOTP y políticas de contraseñas de 14+ caracteres.
5. **Infraestructura Cloud:** Clústeres Kubernetes, AWS S3, bases de datos PostgreSQL y pipelines CI/CD.

---

## 3. Incidentes Históricos Ingeridos y Causa Raíz
### ✦ Caso Resuelto [CF-001]: Bloqueo masivo de autenticación MFA tras rotación de certificados
- **Categoría:** Accesos & Ciberseguridad
- **Diagnóstico y Solución:** Resincronización del demonio chrony NTP en los servidores perimetrales auth-01 y auth-02 tras detectar desfase de 180 segundos. Los códigos TOTP se restablecieron de inmediato.

### ✦ Caso Resuelto [CF-005]: Ajuste de cuota en bucket S3 de respaldos analíticos
- **Categoría:** Infraestructura Cloud
- **Diagnóstico y Solución:** Incremento de cuota a 500GB en bucket stg-reports y configuración de regla de ciclo de vida para migración a Glacier tras 90 días.

### ✦ Caso Resuelto [CF-006]: Alerta de acceso sospechoso detectado desde IP no reconocida
- **Categoría:** Accesos & Ciberseguridad
- **Diagnóstico y Solución:** Validación de ejecución de batch nocturno programado desde servidor de integración. Se agregó la IP fija a la lista blanca del firewall de aplicaciones (WAF).
"""
        db.add(HelpDeskContext(help_desk_id=desk.id, content=context_md, version=3, updated_at=now - datetime.timedelta(days=1)))
        db.commit()

        print("Creating Tickets & Comments...")
        t1 = Ticket(
            help_desk_id=desk.id,
            requester_id=requester_user.id,
            assignee_id=agent_user.id,
            category_id=cat_sec.id,
            priority_id=prio_critica.id,
            ticket_code="CF-001",
            title="Bloqueo masivo de autenticación MFA tras rotación de certificados",
            description="Desde las 08:00 AM múltiples usuarios de operaciones no pueden validar el segundo factor de autenticación mediante la app corporativa. Se recibe error de token inválido en el gateway de acceso.",
            status="resolved",
            created_at=now - datetime.timedelta(days=3, hours=5),
            first_response_at=now - datetime.timedelta(days=3, hours=4, minutes=20),
            resolved_at=now - datetime.timedelta(days=3, hours=2),
            csat_rating=5,
            csat_comment="Excelente tiempo de respuesta y solución definitiva.",
        )
        db.add(t1)
        db.commit()
        db.refresh(t1)
        db.add_all([
            TicketComment(ticket_id=t1.id, user_id=requester_user.id, message="Adjunto información: el problema ocurre en dispositivos iOS y Android indistintamente.", is_internal=False, created_at=now - datetime.timedelta(days=3, hours=4, minutes=50)),
            TicketComment(ticket_id=t1.id, user_id=agent_user.id, message="Revisando registros del clúster de autenticación. Detectamos desfase horario de 3 minutos en el servidor NTP principal que causaba invalidación del TOTP.", is_internal=False, created_at=now - datetime.timedelta(days=3, hours=3)),
            TicketComment(ticket_id=t1.id, user_id=agent_user.id, message="Se forzó sincronización chrony en nodos auth-01 y auth-02.", is_internal=True, created_at=now - datetime.timedelta(days=3, hours=2, minutes=30)),
            TicketComment(ticket_id=t1.id, user_id=agent_user.id, message="**Diagnóstico de Resolución:** Resincronización de reloj con servidor NTP stratum-1. Los códigos MFA validaron al instante. Se configuró alerta de deriva temporal.", is_internal=False, created_at=now - datetime.timedelta(days=3, hours=2)),
        ])

        t2 = Ticket(
            help_desk_id=desk.id,
            requester_id=requester_user.id,
            assignee_id=agent_user.id,
            category_id=cat_net.id,
            priority_id=prio_alta.id,
            ticket_code="CF-002",
            title="Intermitencia en túnel VPN corporativo sede Bogotá y desconexiones VoIP",
            description="Durante llamadas con clientes por conmutador IP se presentan caídas aleatorias cada 15 minutos en el enlace VPN IPsec de la sede Bogotá.",
            status="in_progress",
            created_at=now - datetime.timedelta(hours=6),
            first_response_at=now - datetime.timedelta(hours=4),
        )
        db.add(t2)
        db.commit()
        db.refresh(t2)
        db.add_all([
            TicketComment(ticket_id=t2.id, user_id=requester_user.id, message="Las extensiones 402, 405 y 408 experimentan caída simultánea durante la renegociación de llaves.", is_internal=False, created_at=now - datetime.timedelta(hours=5)),
            TicketComment(ticket_id=t2.id, user_id=agent_user.id, message="Tomando el caso. Inicié captura de tráfico en interfaz tun0 para revisar lifetime del Security Association (SA).", is_internal=False, created_at=now - datetime.timedelta(hours=4)),
            TicketComment(ticket_id=t2.id, user_id=agent_user.id, message="Nota interna: El ISP secundario tiene pérdida de paquetes del 12%. Estamos conmutando a la fibra óptica primaria.", is_internal=True, created_at=now - datetime.timedelta(hours=2)),
        ])

        t3 = Ticket(
            help_desk_id=desk.id,
            requester_id=requester_user.id,
            assignee_id=None,
            category_id=cat_hw.id,
            priority_id=prio_media.id,
            ticket_code="CF-003",
            title="Falla de encendido en docking station USB-C y parpadeo en segundo monitor",
            description="Al conectar la laptop corporativa al replicador de puertos USB-C, el monitor secundario DisplayPort muestra pantalla negra intermitente y el teclado no recibe alimentación adecuada.",
            status="open",
            created_at=now - datetime.timedelta(hours=2),
        )
        db.add(t3)
        db.commit()
        db.refresh(t3)
        db.add(TicketComment(ticket_id=t3.id, user_id=requester_user.id, message="Probé intercambiando cables DisplayPort a HDMI y cambiando de tomacorriente sin éxito.", is_internal=False, created_at=now - datetime.timedelta(hours=1, minutes=45)))

        t4 = Ticket(
            help_desk_id=desk.id,
            requester_id=requester_user.id,
            assignee_id=agent_user.id,
            category_id=cat_sw.id,
            priority_id=prio_media.id,
            ticket_code="CF-004",
            title="Solicitud de provisión de licencia Docker Desktop y JetBrains Suite",
            description="Requiero activación de licencia corporativa para el entorno de desarrollo y contenedores del nuevo proyecto de microservicios financieros.",
            status="waiting",
            created_at=now - datetime.timedelta(days=1, hours=8),
            first_response_at=now - datetime.timedelta(hours=18),
            waiting_started_at=now - datetime.timedelta(hours=18),
        )
        db.add(t4)
        db.commit()
        db.refresh(t4)
        db.add(TicketComment(ticket_id=t4.id, user_id=agent_user.id, message="Hola Santiago, hemos asignado el seat de licencia en el portal empresarial. Por favor ingresa con tu correo corporativo y confirma si la activación fue exitosa.", is_internal=False, created_at=now - datetime.timedelta(hours=18)))

        t5 = Ticket(
            help_desk_id=desk.id,
            requester_id=requester_user.id,
            assignee_id=admin_user.id,
            category_id=cat_cloud.id,
            priority_id=prio_baja.id,
            ticket_code="CF-005",
            title="Ajuste de cuota de almacenamiento en bucket S3 de respaldos analíticos",
            description="El proceso de exportación mensual de reportes de auditoría alcanzó el 90% de la capacidad asignada en el bucket stg-reports.",
            status="resolved",
            created_at=now - datetime.timedelta(days=2, hours=10),
            first_response_at=now - datetime.timedelta(days=2, hours=6),
            resolved_at=now - datetime.timedelta(days=2, hours=3),
        )
        db.add(t5)
        db.commit()
        db.refresh(t5)
        db.add(TicketComment(ticket_id=t5.id, user_id=admin_user.id, message="**Diagnóstico de Resolución:** Se incrementó la cuota a 500GB y se configuró regla de ciclo de vida (Lifecycle Policy) para transición automática a Glacier tras 90 días.", is_internal=False, created_at=now - datetime.timedelta(days=2, hours=3)))

        t6 = Ticket(
            help_desk_id=desk.id,
            requester_id=requester_user.id,
            assignee_id=agent_user.id,
            category_id=cat_sec.id,
            priority_id=prio_alta.id,
            ticket_code="CF-006",
            title="Alerta de acceso sospechoso detectado desde IP no reconocida",
            description="El sistema de auditoría perimetral reportó intento de login fuera de horario laboral habitual para una de las cuentas de servicio.",
            status="resolved",
            created_at=now - datetime.timedelta(days=4, hours=12),
            first_response_at=now - datetime.timedelta(days=4, hours=10),
            resolved_at=now - datetime.timedelta(days=4, hours=8),
        )
        db.add(t6)
        db.commit()
        db.refresh(t6)
        db.add(TicketComment(ticket_id=t6.id, user_id=agent_user.id, message="**Diagnóstico de Resolución:** Se verificó que correspondía a tarea batch autorizada del pipeline de datos. Se agregó la IP estática a la lista blanca del firewall perimetral.", is_internal=False, created_at=now - datetime.timedelta(days=4, hours=8)))

        db.add(
            Notification(
                user_id=agent_user.id,
                help_desk_id=desk.id,
                ticket_code="CF-003",
                type="ticket_created",
                title="Nuevo caso [CF-003]",
                message="Santiago Torres radicó 'Falla de encendido en docking station USB-C y parpadeo en segundo monitor'.",
                is_read=False,
                created_at=now - datetime.timedelta(hours=2),
            )
        )

        db.commit()
        print("Database successfully seeded with realistic enterprise data!")

    except Exception as e:
        db.rollback()
        print(f"Error during seeding: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
