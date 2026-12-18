import React, { useEffect, useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { AnimatePresence } from 'framer-motion';
import { AlertCircle, ArrowLeft, BookOpen, Bot, Settings, ShieldCheck, Sparkles, Users } from 'lucide-react';
import {
  api,
  AIFeatureToggle,
  AIStatus,
  DeskMetrics,
  HelpDeskDetails,
  HelpDeskInvitationItem,
  HelpDeskMemberItem,
  TicketItem,
  User as UserModel,
} from '../api';
import { TicketCreateModal } from './TicketCreateModal';
import { RetrospectiveIngestionModal } from './RetrospectiveIngestionModal';
import { TicketWorkspaceModal } from './workspace/TicketWorkspaceModal';
import { TicketsTab } from './workspace/TicketsTab';
import { MembersTab } from './workspace/MembersTab';
import { AIVaultTab } from './workspace/AIVaultTab';
import { ContextMemoryTab } from './workspace/ContextMemoryTab';
import { GovernanceTab } from './workspace/GovernanceTab';
import { DeskSettingsTab } from './workspace/DeskSettingsTab';
import { useToast } from './ToastContext';

type WorkspaceTab = 'tickets' | 'members' | 'ai' | 'context' | 'governance' | 'settings';
const VALID_TABS: WorkspaceTab[] = ['tickets', 'members', 'ai', 'context', 'governance', 'settings'];

interface WorkspaceViewProps {
  currentUser: UserModel | null;
  onBackToDashboard: () => void;
}

export const WorkspaceView: React.FC<WorkspaceViewProps> = ({
  currentUser,
  onBackToDashboard,
}) => {
  const { slug = '', tab, ticketCode } = useParams<{ slug: string; tab?: string; ticketCode?: string }>();
  const navigate = useNavigate();
  const { showToast } = useToast();

  const activeTab: WorkspaceTab =
    tab && VALID_TABS.includes(tab as WorkspaceTab) ? (tab as WorkspaceTab) : 'tickets';

  const [desk, setDesk] = useState<HelpDeskDetails | null>(null);
  const [deskMetrics, setDeskMetrics] = useState<DeskMetrics | null>(null);
  const [loading, setLoading] = useState(true);

  // Tickets & Filters
  const [tickets, setTickets] = useState<TicketItem[]>([]);
  const [statusFilter, setStatusFilter] = useState<string>('all');
  const [catFilter, setCatFilter] = useState<number | undefined>(undefined);
  const [priorityFilter, setPriorityFilter] = useState<number | undefined>(undefined);
  const [slaFilter, setSlaFilter] = useState<string>('all');
  const [searchQuery, setSearchQuery] = useState<string>('');
  const [assigneeFilter, setAssigneeFilter] = useState<string>('all');

  // Modals
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [showIngestionModal, setShowIngestionModal] = useState(false);

  // Staff / Admin data
  const [members, setMembers] = useState<HelpDeskMemberItem[]>([]);
  const [invitations, setInvitations] = useState<HelpDeskInvitationItem[]>([]);
  const [deskAIStatus, setDeskAIStatus] = useState<AIStatus | null>(null);
  const [contextContent, setContextContent] = useState('');
  const [contextVersion, setContextVersion] = useState(1);
  const [toggles, setToggles] = useState<AIFeatureToggle[]>([]);

  const fetchTickets = async () => {
    try {
      const data = await api.getTickets(
        slug,
        statusFilter === 'all' ? undefined : statusFilter,
        catFilter,
        priorityFilter,
        slaFilter === 'all' ? undefined : slaFilter,
        searchQuery,
        assigneeFilter
      );
      setTickets(data);
    } catch (err: any) {
      showToast(err.message || 'Error al cargar tickets', 'error');
    }
  };

  const fetchDeskAndBase = async () => {
    try {
      const [deskData, metricsData, aiData] = await Promise.all([
        api.getDeskDetails(slug),
        api.getDeskMetrics(slug),
        api.getDeskAIStatus(slug).catch(() => null),
      ]);
      setDesk(deskData);
      setDeskMetrics(metricsData);
      setDeskAIStatus(aiData);

      // Load members only for staff (prevents 403 for requesters)
      if (deskData.user_role === 'admin' || deskData.user_role === 'agent') {
        api.getDeskMembers(slug).then(setMembers).catch(() => {});
      }

      // Load admin-only resources strictly when admin
      if (deskData.user_role === 'admin') {
        api.getDeskInvitations(slug).then(setInvitations).catch(() => {});
        api
          .getDeskContext(slug)
          .then((ctx) => {
            setContextContent(ctx.content);
            setContextVersion(ctx.version);
          })
          .catch(() => {});
        api.getAIToggles(slug).then(setToggles).catch(() => {});
      }
    } catch {
      setDesk(null);
    }
  };

  useEffect(() => {
    setLoading(true);
    Promise.all([fetchDeskAndBase(), fetchTickets()]).finally(() => setLoading(false));
  }, [slug]);

  useEffect(() => {
    if (!desk) return;
    const timer = setTimeout(() => {
      fetchTickets();
    }, 180);
    return () => clearTimeout(timer);
  }, [statusFilter, catFilter, priorityFilter, slaFilter, searchQuery, assigneeFilter]);

  // Redirect non-admins away from admin tabs
  useEffect(() => {
    if (desk && desk.user_role !== 'admin' && activeTab !== 'tickets') {
      navigate(`/desks/${slug}`, { replace: true });
    }
  }, [desk, activeTab, slug, navigate]);

  const setTab = (nextTab: WorkspaceTab) => {
    if (nextTab === 'tickets') {
      navigate(`/desks/${slug}`);
    } else {
      navigate(`/desks/${slug}/${nextTab}`);
    }
  };

  const handleQuickAssignPriority = async (code: string, priorityId: number) => {
    try {
      await api.updateTicketPriority(slug, code, priorityId);
      showToast('Prioridad asignada en triaje', 'success');
      fetchTickets();
      api.getDeskMetrics(slug).then(setDeskMetrics).catch(() => {});
    } catch (err: any) {
      showToast(err.message || 'Error al asignar prioridad', 'error');
    }
  };

  const handleExportCsv = async () => {
    try {
      await api.exportTicketsCsv(
        slug,
        statusFilter === 'all' ? undefined : statusFilter,
        catFilter,
        priorityFilter,
        slaFilter === 'all' ? undefined : slaFilter,
        searchQuery,
        assigneeFilter
      );
      showToast('Exportación CSV generada', 'success');
    } catch (err: any) {
      showToast(err.message || 'Error al exportar CSV', 'error');
    }
  };

  if (loading) {
    return (
      <div className="max-w-6xl mx-auto px-4 py-20 text-center text-xs text-secondary space-y-3">
        <div className="w-6 h-6 border-2 border-rose-500 border-t-transparent rounded-full animate-spin mx-auto" />
        <p>Cargando espacio de trabajo...</p>
      </div>
    );
  }

  if (!desk) {
    return (
      <div className="max-w-6xl mx-auto px-4 py-20 text-center space-y-4">
        <AlertCircle className="w-10 h-10 mx-auto text-rose-500" />
        <h2 className="text-base font-bold text-primary">No se encontró la mesa de ayuda</h2>
        <button onClick={onBackToDashboard} className="craft-btn-secondary text-xs rounded-full">
          Volver al Panel
        </button>
      </div>
    );
  }

  const isStaff = desk.user_role === 'admin' || desk.user_role === 'agent';

  return (
    <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-7 animate-in fade-in duration-200">
      {/* Breadcrumb & Status */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-5 border-b border-hairline">
        <div className="flex items-center gap-3 min-w-0">
          <button
            type="button"
            onClick={onBackToDashboard}
            className="craft-btn-secondary text-xs rounded-full py-1.5 px-3.5 shrink-0"
          >
            <ArrowLeft className="w-3.5 h-3.5" />
            Panel Principal
          </button>
          <span className="text-secondary text-xs">/</span>
          <div className="flex items-baseline gap-2 min-w-0">
            <h1 className="text-xl font-extrabold tracking-tight text-primary truncate">{desk.name}</h1>
            <span className="font-mono text-xs text-rose-500 font-semibold shrink-0">/{desk.slug}</span>
          </div>
        </div>

        <div className="flex items-center gap-2.5 shrink-0">
          <span className="px-3 py-1 rounded-full text-xs font-semibold bg-surface border border-hairline text-secondary uppercase tracking-wider">
            {desk.user_role === 'admin'
              ? 'Administrador'
              : desk.user_role === 'agent'
              ? 'Soporte / Agente'
              : 'Usuario / Solicitante'}
          </span>

          {desk.is_ai_active ? (
            <span className="px-3 py-1 rounded-full text-xs font-semibold flex items-center gap-1.5 border bg-rose-500/10 border-rose-500/25 text-rose-500">
              <Bot className="w-3.5 h-3.5" />
              IA BYOK Activa
            </span>
          ) : (
            <span className="px-3 py-1 rounded-full text-xs font-semibold flex items-center gap-1.5 border bg-surface border-hairline text-secondary">
              <Bot className="w-3.5 h-3.5" />
              Operación Manual
            </span>
          )}
        </div>
      </div>

      {/* Tabs */}
      <div className="flex items-center gap-2 border-b border-hairline pb-2 overflow-x-auto">
        <button
          type="button"
          onClick={() => setTab('tickets')}
          className={`px-4 py-1.5 text-xs font-bold rounded-full cursor-pointer transition-all duration-200 whitespace-nowrap ${
            activeTab === 'tickets'
              ? 'bg-rose-500 text-white shadow-xs'
              : 'text-secondary hover:text-primary hover:bg-surface'
          }`}
        >
          {desk.user_role === 'requester' ? 'Mis Incidencias' : 'Tickets e Incidencias'} ({tickets.length})
        </button>

        {desk.user_role === 'admin' && (
          <>
            <button
              type="button"
              onClick={() => setTab('members')}
              className={`px-4 py-1.5 text-xs font-bold rounded-full cursor-pointer transition-all duration-200 flex items-center gap-1.5 whitespace-nowrap ${
                activeTab === 'members'
                  ? 'bg-rose-500 text-white shadow-xs'
                  : 'text-secondary hover:text-primary hover:bg-surface'
              }`}
            >
              <Users className="w-3.5 h-3.5" />
              Equipo e Invitaciones
            </button>

            <button
              type="button"
              onClick={() => setTab('ai')}
              className={`px-4 py-1.5 text-xs font-bold rounded-full cursor-pointer transition-all duration-200 flex items-center gap-1.5 whitespace-nowrap ${
                activeTab === 'ai'
                  ? 'bg-rose-500 text-white shadow-xs'
                  : 'text-secondary hover:text-primary hover:bg-surface'
              }`}
            >
              <Sparkles className="w-3.5 h-3.5" />
              Bóveda IA (BYOK)
            </button>

            <button
              type="button"
              onClick={() => setTab('context')}
              className={`px-4 py-1.5 text-xs font-bold rounded-full cursor-pointer transition-all duration-200 flex items-center gap-1.5 whitespace-nowrap ${
                activeTab === 'context'
                  ? 'bg-rose-500 text-white shadow-xs'
                  : 'text-secondary hover:text-primary hover:bg-surface'
              }`}
            >
              <BookOpen className="w-3.5 h-3.5" />
              Memoria Viva
            </button>

            <button
              type="button"
              onClick={() => setTab('governance')}
              className={`px-4 py-1.5 text-xs font-bold rounded-full cursor-pointer transition-all duration-200 flex items-center gap-1.5 whitespace-nowrap ${
                activeTab === 'governance'
                  ? 'bg-rose-500 text-white shadow-xs'
                  : 'text-secondary hover:text-primary hover:bg-surface'
              }`}
            >
              <ShieldCheck className="w-3.5 h-3.5" />
              Gobernanza RBAC
            </button>

            <button
              type="button"
              onClick={() => setTab('settings')}
              className={`px-4 py-1.5 text-xs font-bold rounded-full cursor-pointer transition-all duration-200 flex items-center gap-1.5 whitespace-nowrap ${
                activeTab === 'settings'
                  ? 'bg-rose-500 text-white shadow-xs'
                  : 'text-secondary hover:text-primary hover:bg-surface'
              }`}
            >
              <Settings className="w-3.5 h-3.5" />
              Configuración
            </button>
          </>
        )}
      </div>

      {/* Tab Content */}
      {activeTab === 'tickets' && (
        <TicketsTab
          desk={desk}
          metrics={deskMetrics}
          tickets={tickets}
          isStaff={isStaff}
          statusFilter={statusFilter}
          setStatusFilter={setStatusFilter}
          catFilter={catFilter}
          setCatFilter={setCatFilter}
          priorityFilter={priorityFilter}
          setPriorityFilter={setPriorityFilter}
          slaFilter={slaFilter}
          setSlaFilter={setSlaFilter}
          searchQuery={searchQuery}
          setSearchQuery={setSearchQuery}
          assigneeFilter={assigneeFilter}
          setAssigneeFilter={setAssigneeFilter}
          onQuickAssignPriority={handleQuickAssignPriority}
          onOpenTicket={(code) => navigate(`/desks/${slug}/tickets/${code}`)}
          onOpenCreate={() => setShowCreateModal(true)}
          onExportCsv={handleExportCsv}
        />
      )}

      {activeTab === 'members' && desk.user_role === 'admin' && (
        <MembersTab
          slug={slug}
          currentUser={currentUser}
          members={members}
          invitations={invitations}
          onRefresh={() => {
            api.getDeskMembers(slug).then(setMembers).catch(() => {});
            api.getDeskInvitations(slug).then(setInvitations).catch(() => {});
          }}
        />
      )}

      {activeTab === 'ai' && desk.user_role === 'admin' && (
        <AIVaultTab
          slug={slug}
          desk={desk}
          deskAIStatus={deskAIStatus}
          onRefresh={fetchDeskAndBase}
        />
      )}

      {activeTab === 'context' && desk.user_role === 'admin' && (
        <ContextMemoryTab
          slug={slug}
          isAIActive={Boolean(desk.is_ai_active)}
          content={contextContent}
          version={contextVersion}
          onUpdated={(c, v) => {
            setContextContent(c);
            setContextVersion(v);
          }}
          onOpenIngestion={() => setShowIngestionModal(true)}
        />
      )}

      {activeTab === 'governance' && desk.user_role === 'admin' && (
        <GovernanceTab
          slug={slug}
          isAIActive={Boolean(desk.is_ai_active)}
          toggles={toggles}
          onUpdated={setToggles}
        />
      )}

      {activeTab === 'settings' && desk.user_role === 'admin' && (
        <DeskSettingsTab
          desk={desk}
          onRefresh={fetchDeskAndBase}
          onDeleted={() => navigate('/dashboard')}
        />
      )}

      {/* Unified Split-View Ticket Modal */}
      <AnimatePresence>
        {ticketCode && (
          <TicketWorkspaceModal
            slug={slug}
            ticketCode={ticketCode}
            userRole={desk.user_role}
            isAIEnabled={Boolean(desk.is_ai_active)}
            priorities={desk.priorities}
            staffMembers={members}
            currentUser={currentUser}
            onClose={() => navigate(`/desks/${slug}`)}
            onTicketUpdated={() => {
              fetchTickets();
              api.getDeskMetrics(slug).then(setDeskMetrics).catch(() => {});
            }}
          />
        )}
      </AnimatePresence>

      {/* Ticket Create Modal */}
      <AnimatePresence>
        {showCreateModal && (
          <TicketCreateModal
            slug={slug}
            isAIEnabled={Boolean(desk.is_ai_active)}
            categories={desk.categories}
            onClose={() => setShowCreateModal(false)}
            onSuccess={(created) => {
              showToast(`Caso ${created.ticket_code} radicado`, 'success');
              fetchTickets();
              api.getDeskMetrics(slug).then(setDeskMetrics).catch(() => {});
            }}
          />
        )}
      </AnimatePresence>

      {/* Retrospective Ingestion Modal */}
      <AnimatePresence>
        {showIngestionModal && (
          <RetrospectiveIngestionModal
            slug={slug}
            deskName={desk.name}
            totalTickets={tickets.length}
            onClose={() => setShowIngestionModal(false)}
            onSuccess={() => {
              api
                .getDeskContext(slug)
                .then((ctx) => {
                  setContextContent(ctx.content);
                  setContextVersion(ctx.version);
                })
                .catch(() => {});
            }}
          />
        )}
      </AnimatePresence>
    </div>
  );
};
