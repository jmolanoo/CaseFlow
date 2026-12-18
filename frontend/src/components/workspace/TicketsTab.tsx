import React from 'react';
import {
  ChevronRight,
  Download,
  MessageSquare,
  Paperclip,
  Plus,
  Search,
  Ticket as TicketIcon,
} from 'lucide-react';
import { DeskMetrics, HelpDeskDetails, TicketItem } from '../../api';
import { slaBadgeInfo, statusBadgeClass, STATUS_LABELS } from '../../utils/format';

interface TicketsTabProps {
  desk: HelpDeskDetails;
  metrics: DeskMetrics | null;
  tickets: TicketItem[];
  isStaff: boolean;
  statusFilter: string;
  setStatusFilter: (val: string) => void;
  catFilter: number | undefined;
  setCatFilter: (val: number | undefined) => void;
  priorityFilter: number | undefined;
  setPriorityFilter: (val: number | undefined) => void;
  slaFilter: string;
  setSlaFilter: (val: string) => void;
  searchQuery: string;
  setSearchQuery: (val: string) => void;
  assigneeFilter: string;
  setAssigneeFilter: (val: string) => void;
  onQuickAssignPriority: (ticketCode: string, priorityId: number) => void;
  onOpenTicket: (ticketCode: string) => void;
  onOpenCreate: () => void;
  onExportCsv: () => void;
}

export const TicketsTab: React.FC<TicketsTabProps> = ({
  desk,
  metrics,
  tickets,
  isStaff,
  statusFilter,
  setStatusFilter,
  catFilter,
  setCatFilter,
  priorityFilter,
  setPriorityFilter,
  slaFilter,
  setSlaFilter,
  searchQuery,
  setSearchQuery,
  assigneeFilter,
  setAssigneeFilter,
  onQuickAssignPriority,
  onOpenTicket,
  onOpenCreate,
  onExportCsv,
}) => {
  const totalCount = metrics ? metrics.total_tickets : tickets.length;
  const activeCount = metrics
    ? metrics.open_count + metrics.in_progress_count + metrics.waiting_count
    : tickets.filter((t) => ['open', 'in_progress', 'waiting'].includes(t.status)).length;
  const resolvedCount = metrics
    ? metrics.resolved_count + metrics.closed_count
    : tickets.filter((t) => ['resolved', 'closed'].includes(t.status)).length;
  const slaRate = metrics ? `${metrics.sla_compliance_rate}%` : '100%';
  const unassignedPriorityCount = metrics
    ? metrics.unassigned_priority_count
    : tickets.filter((t) => !t.priority_id).length;

  return (
    <div className="space-y-6 animate-in fade-in duration-200">
      {/* Real Metrics Strip (independent of active filters) */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-3.5">
        <div className="craft-card p-4 space-y-1">
          <span className="text-[11px] font-bold text-secondary uppercase tracking-wider block">
            Total de Casos
          </span>
          <span className="text-xl font-extrabold text-primary block">{totalCount}</span>
          <span className="text-[10px] text-secondary block">Volumen en mesa</span>
        </div>

        <div className="craft-card p-4 space-y-1">
          <span className="text-[11px] font-bold text-secondary uppercase tracking-wider block">
            En Atención Activa
          </span>
          <span className="text-xl font-extrabold text-primary block">{activeCount}</span>
          <span className="text-[10px] text-secondary block">Abiertos / progreso / espera</span>
        </div>

        <div className="craft-card p-4 space-y-1">
          <span className="text-[11px] font-bold text-secondary uppercase tracking-wider block">
            Casos Resueltos
          </span>
          <span className="text-xl font-extrabold text-primary block">{resolvedCount}</span>
          <span className="text-[10px] text-secondary block">
            {metrics?.avg_csat ? `CSAT ${metrics.avg_csat}/5 ★` : 'Solución confirmada'}
          </span>
        </div>

        <div className="craft-card p-4 space-y-1">
          <span className="text-[11px] font-bold text-secondary uppercase tracking-wider block">
            Cumplimiento SLA
          </span>
          <span className="text-xl font-extrabold text-rose-500 block">{slaRate}</span>
          <span className="text-[10px] text-secondary block">
            {metrics?.avg_first_response_hours != null
              ? `1.ª resp. prom: ${metrics.avg_first_response_hours}h`
              : 'Índice real de SLA'}
          </span>
        </div>
      </div>

      {/* Controls Bar */}
      <div className="p-4 rounded-3xl border border-hairline bg-surface space-y-3.5 shadow-xs">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-1.5 overflow-x-auto pb-1 sm:pb-0">
            {[
              { id: 'all', label: 'Todos' },
              { id: 'open', label: 'Abiertos' },
              { id: 'in_progress', label: 'En Progreso' },
              { id: 'waiting', label: 'En Espera' },
              { id: 'resolved', label: 'Resueltos' },
              { id: 'closed', label: 'Cerrados' },
            ].map((filter) => (
              <button
                key={filter.id}
                type="button"
                onClick={() => setStatusFilter(filter.id)}
                className={`px-3.5 py-1 rounded-full text-xs font-semibold cursor-pointer transition-all duration-200 whitespace-nowrap ${
                  statusFilter === filter.id
                    ? 'bg-zinc-900 text-white dark:bg-white dark:text-zinc-950 oled:bg-rose-500 oled:text-white shadow-xs'
                    : 'bg-canvas border border-hairline text-secondary hover:text-primary'
                }`}
              >
                {filter.label}
              </button>
            ))}
          </div>

          <div className="flex items-center gap-2">
            {isStaff && (
              <button
                type="button"
                onClick={onExportCsv}
                className="craft-btn-secondary text-xs rounded-full py-1.5 px-3.5"
                title="Exportar lista filtrada a CSV"
              >
                <Download className="w-3.5 h-3.5" />
                Exportar CSV
              </button>
            )}
            <button
              type="button"
              onClick={onOpenCreate}
              className="craft-btn-primary text-xs shadow-sm whitespace-nowrap rounded-full"
            >
              <Plus className="w-3.5 h-3.5" />
              Radicar Caso
            </button>
          </div>
        </div>

        <div className="flex flex-wrap items-center gap-2.5 pt-2 border-t border-hairline">
          <div className="relative flex-1 min-w-[200px]">
            <Search className="w-3.5 h-3.5 text-secondary absolute left-3.5 top-1/2 -translate-y-1/2 pointer-events-none" />
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="Buscar por código, título, descripción o solicitante..."
              className="craft-input craft-input-with-icon w-full text-xs py-1.5 rounded-full"
            />
          </div>

          <select
            value={catFilter ?? ''}
            onChange={(e) => setCatFilter(e.target.value ? parseInt(e.target.value, 10) : undefined)}
            className="craft-input text-xs py-1.5 px-3 rounded-full cursor-pointer"
          >
            <option value="">Todas las Categorías</option>
            {desk.categories.map((c) => (
              <option key={c.id} value={c.id}>
                {c.name}
              </option>
            ))}
          </select>

          <select
            value={priorityFilter ?? ''}
            onChange={(e) => setPriorityFilter(e.target.value ? parseInt(e.target.value, 10) : undefined)}
            className="craft-input text-xs py-1.5 px-3 rounded-full cursor-pointer"
          >
            <option value="">Todas las Prioridades</option>
            {desk.priorities.map((p) => (
              <option key={p.id} value={p.id}>
                {p.name} ({p.sla_resolution_hours}h)
              </option>
            ))}
          </select>

          <select
            value={slaFilter}
            onChange={(e) => setSlaFilter(e.target.value)}
            className="craft-input text-xs py-1.5 px-3 rounded-full cursor-pointer"
          >
            <option value="all">Todos los SLAs</option>
            <option value="on_time">En Plazo / Cumplido</option>
            <option value="at_risk">Por Vencer (&le;4h)</option>
            <option value="breached">SLA Excedido</option>
            <option value="paused">En Pausa (Espera)</option>
            <option value="no_sla">Sin Prioridad / SLA</option>
          </select>

          {isStaff && (
            <select
              value={assigneeFilter}
              onChange={(e) => setAssigneeFilter(e.target.value)}
              className="craft-input text-xs py-1.5 px-3 rounded-full cursor-pointer"
            >
              <option value="all">Cualquier Asignación</option>
              <option value="me">Asignados a mí</option>
              <option value="unassigned">Sin asignar</option>
            </select>
          )}

          {unassignedPriorityCount > 0 && isStaff && (
            <span className="text-xs text-rose-500 font-semibold px-3 py-1 rounded-full bg-rose-500/10 border border-rose-500/20 ml-auto">
              {unassignedPriorityCount} {unassignedPriorityCount === 1 ? 'pendiente' : 'pendientes'} de triaje
            </span>
          )}
        </div>
      </div>

      {/* Tickets List */}
      {tickets.length === 0 ? (
        <div className="rounded-3xl border border-hairline bg-surface p-12 text-center space-y-3">
          <TicketIcon className="w-8 h-8 mx-auto text-secondary" />
          <div className="text-sm font-bold text-primary">No se encontraron tickets con los filtros actuales</div>
          <p className="text-xs text-secondary">Ajusta los criterios de búsqueda o radica un nuevo caso.</p>
        </div>
      ) : (
        <div className="space-y-3">
          {tickets.map((t) => {
            const isUnassignedPrio = !t.priority_id || t.priority_name === 'Sin prioridad asignada';
            const slaBadge = slaBadgeInfo(t.sla_status);

            return (
              <div
                key={t.id}
                onClick={() => onOpenTicket(t.ticket_code)}
                className="rounded-3xl border border-hairline bg-surface p-5 hover:border-rose-500/40 hover:shadow-md cursor-pointer transition-all duration-200 flex flex-col sm:flex-row sm:items-center justify-between gap-4 group"
              >
                <div className="space-y-2 flex-1 min-w-0">
                  <div className="flex flex-wrap items-center gap-2">
                    <span className="font-mono text-xs font-bold text-rose-500 px-2.5 py-0.5 rounded-full bg-rose-500/10 border border-rose-500/20">
                      {t.ticket_code}
                    </span>

                    <span className={`text-[10px] font-bold px-2.5 py-0.5 rounded-full border uppercase tracking-wider ${statusBadgeClass(t.status)}`}>
                      {STATUS_LABELS[t.status] || t.status}
                    </span>

                    <span className="text-xs text-secondary font-medium">• {t.category_name}</span>

                    {isUnassignedPrio ? (
                      isStaff ? (
                        <select
                          onClick={(e) => e.stopPropagation()}
                          onChange={(e) => {
                            e.stopPropagation();
                            if (e.target.value) {
                              onQuickAssignPriority(t.ticket_code, parseInt(e.target.value, 10));
                            }
                          }}
                          defaultValue=""
                          className="craft-input py-0.5 px-2.5 text-[10px] rounded-full border-rose-500/30 bg-canvas text-rose-500 font-semibold cursor-pointer"
                          title="Asignar prioridad inmediata"
                        >
                          <option value="" disabled>
                            Triaje de prioridad...
                          </option>
                          {desk.priorities.map((p) => (
                            <option key={p.id} value={p.id}>
                              {p.name} ({p.sla_resolution_hours}h)
                            </option>
                          ))}
                        </select>
                      ) : (
                        <span className="text-[10px] text-secondary italic px-2.5 py-0.5 rounded-full bg-canvas border border-hairline">
                          Sin prioridad asignada
                        </span>
                      )
                    ) : (
                      <span
                        className="text-[10px] font-semibold px-2.5 py-0.5 rounded-full border"
                        style={{
                          color: t.priority_color || '#f43f5e',
                          borderColor: `${t.priority_color || '#f43f5e'}40`,
                          backgroundColor: `${t.priority_color || '#f43f5e'}14`,
                        }}
                      >
                        {t.priority_name}
                      </span>
                    )}

                    <span className={`text-[10px] font-semibold px-2 py-0.5 rounded-full border ${slaBadge.className}`}>
                      {slaBadge.label}
                    </span>
                  </div>

                  <h4 className="text-sm font-bold text-primary group-hover:text-rose-500 transition-colors truncate">
                    {t.title}
                  </h4>

                  <p className="text-xs text-secondary line-clamp-1 leading-relaxed">{t.description}</p>
                </div>

                <div className="flex items-center gap-4 text-xs text-secondary shrink-0">
                  <div className="flex items-center gap-2.5 text-[11px]">
                    <span className="inline-flex items-center gap-1" title="Comentarios">
                      <MessageSquare className="w-3.5 h-3.5" />
                      {t.comments_count}
                    </span>
                    {(t.attachments_count || 0) > 0 && (
                      <span className="inline-flex items-center gap-1" title="Adjuntos">
                        <Paperclip className="w-3.5 h-3.5" />
                        {t.attachments_count}
                      </span>
                    )}
                  </div>

                  <div className="text-right">
                    <span className="block font-semibold text-primary">{t.requester_name}</span>
                    <span className="block text-[11px]">
                      {t.assignee_name ? `Asignado: ${t.assignee_name}` : 'Sin asignar'} •{' '}
                      {new Date(t.created_at).toLocaleDateString([], { month: 'short', day: 'numeric' })}
                    </span>
                  </div>

                  <ChevronRight className="w-4 h-4 text-secondary group-hover:text-primary group-hover:translate-x-1 transition-all" />
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
};
