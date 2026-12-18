import React, { useEffect, useState } from 'react';
import { AnimatePresence } from 'framer-motion';
import {
  ArrowUpRight,
  BarChart3,
  Bot,
  Key,
  Layers,
  Link2,
  Plus,
  ShieldCheck,
  Star,
  Ticket,
  TrendingUp,
  Users,
  X,
} from 'lucide-react';
import { api, AIStatus, HelpDeskListItem, OverviewMetrics, User } from '../api';
import { OnboardingWizardModal } from './OnboardingWizardModal';
import { JoinDeskModal } from './JoinDeskModal';
import { ModalWrapper } from './ModalWrapper';
import { UniversalBYOKPanel } from './UniversalBYOKPanel';
import { useToast } from './ToastContext';

interface DashboardProps {
  user: User;
  onSelectDesk: (desk: HelpDeskListItem) => void;
}

export const Dashboard: React.FC<DashboardProps> = ({ user, onSelectDesk }) => {
  const { showToast } = useToast();

  const [helpDesks, setHelpDesks] = useState<HelpDeskListItem[]>([]);
  const [overview, setOverview] = useState<OverviewMetrics | null>(null);
  const [globalAI, setGlobalAI] = useState<AIStatus | null>(null);
  const [loadingDesks, setLoadingDesks] = useState(true);
  const [showWizard, setShowWizard] = useState(false);
  const [showJoinModal, setShowJoinModal] = useState(false);
  const [showGlobalAIModal, setShowGlobalAIModal] = useState(false);
  const [joinCodeParam, setJoinCodeParam] = useState('');

  const fetchAll = async () => {
    setLoadingDesks(true);
    try {
      const [desksData, metricsData, aiData] = await Promise.all([
        api.getMyHelpDesks(),
        api.getOverviewMetrics(),
        api.getAIStatus().catch(() => null),
      ]);
      setHelpDesks(desksData);
      setOverview(metricsData);
      setGlobalAI(aiData);
    } catch (err: any) {
      showToast(err.message || 'Error al cargar el panel', 'error');
    } finally {
      setLoadingDesks(false);
    }
  };

  useEffect(() => {
    fetchAll();

    const params = new URLSearchParams(window.location.search);
    const joinCode = params.get('join') || sessionStorage.getItem('caseflow_pending_join');
    if (joinCode) {
      sessionStorage.removeItem('caseflow_pending_join');
      setJoinCodeParam(joinCode);
      setShowJoinModal(true);
      if (params.has('join')) {
        window.history.replaceState({}, '', '/dashboard');
      }
    }
  }, []);

  const totalTickets = overview ? overview.total_tickets : helpDesks.reduce((acc, d) => acc + d.tickets_count, 0);
  const totalMembers = helpDesks.reduce((acc, d) => acc + d.members_count, 0);
  const aiDesksCount = helpDesks.filter((d) => d.is_ai_active).length;
  const avgSla = overview ? overview.sla_compliance_rate.toFixed(1) : '100.0';

  const weeklyTrend = overview?.weekly_trend || [];
  const maxVal = Math.max(1, ...weeklyTrend.map((d) => Math.max(d.received, d.resolved)));

  return (
    <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-8 animate-in fade-in duration-200">
      {/* Top Welcome Banner */}
      <div className="flex flex-col lg:flex-row items-start lg:items-center justify-between gap-4 pb-6 border-b border-hairline">
        <div>
          <div className="flex items-center gap-2">
            <h1 className="text-2xl sm:text-3xl font-extrabold tracking-tight text-primary">
              Mis Mesas de Ayuda
            </h1>
            <span className="text-rose-500 font-cursive text-xl hidden sm:inline">
              control central
            </span>
          </div>
          <p className="text-xs sm:text-sm text-secondary mt-1">
            Organización: <strong className="text-primary">{user.full_name}</strong> • Espacios de soporte y gestión de incidencias
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2.5 w-full lg:w-auto">
          <button
            type="button"
            onClick={() => setShowGlobalAIModal(true)}
            className="craft-btn-secondary shadow-xs rounded-full"
          >
            <Key className="w-4 h-4 text-rose-500" />
            <span>
              {globalAI?.is_connected
                ? `IA Global: ${globalAI.provider_label || globalAI.provider}`
                : 'Configurar IA Global'}
            </span>
          </button>

          <button
            type="button"
            onClick={() => {
              setJoinCodeParam('');
              setShowJoinModal(true);
            }}
            className="craft-btn-secondary shadow-xs rounded-full"
          >
            <Link2 className="w-4 h-4 text-rose-500" />
            Unirme a una Mesa
          </button>

          <button
            type="button"
            onClick={() => setShowWizard(true)}
            className="craft-btn-primary shadow-sm rounded-full"
          >
            <Plus className="w-4 h-4" />
            Nueva Mesa de Ayuda
          </button>
        </div>
      </div>

      {/* 4 Enhanced Bento Metric Strip (Strict Duo-Tone) */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="craft-card flex items-center justify-between">
          <div>
            <span className="text-[11px] font-bold text-secondary uppercase tracking-wider block">
              Mesas de Ayuda
            </span>
            <span className="text-2xl font-black text-primary mt-1 block">{helpDesks.length}</span>
            <span className="text-[11px] text-secondary mt-0.5 flex items-center gap-1">
              <span className="text-rose-500 font-semibold">{aiDesksCount} con IA</span> • {helpDesks.length - aiDesksCount} manuales
            </span>
          </div>
          <div className="w-12 h-12 rounded-full bg-canvas border border-hairline flex items-center justify-center text-rose-500 shadow-xs">
            <Layers className="w-6 h-6" />
          </div>
        </div>

        <div className="craft-card flex items-center justify-between">
          <div>
            <span className="text-[11px] font-bold text-secondary uppercase tracking-wider block">
              Volumen de Tickets
            </span>
            <span className="text-2xl font-black text-primary mt-1 block">{totalTickets}</span>
            <span className="text-[11px] text-secondary mt-0.5 flex items-center gap-1">
              <TrendingUp className="w-3 h-3 text-rose-500" />
              <span>{overview ? `${overview.open_tickets} activos` : 'Flujo operativo'}</span>
            </span>
          </div>
          <div className="w-12 h-12 rounded-full bg-canvas border border-hairline flex items-center justify-center text-rose-500 shadow-xs">
            <Ticket className="w-6 h-6" />
          </div>
        </div>

        <div className="craft-card flex items-center justify-between">
          <div>
            <span className="text-[11px] font-bold text-secondary uppercase tracking-wider block">
              Cumplimiento SLA Real
            </span>
            <span className="text-2xl font-black text-rose-500 mt-1 block">{avgSla}%</span>
            <span className="text-[11px] text-secondary mt-0.5 block">
              {overview?.avg_csat ? `CSAT promedio: ${overview.avg_csat}/5 ★` : 'Índice global de resolución'}
            </span>
          </div>
          <div className="w-12 h-12 rounded-full bg-canvas border border-hairline flex items-center justify-center text-rose-500 shadow-xs">
            <ShieldCheck className="w-6 h-6" />
          </div>
        </div>

        <div className="craft-card flex items-center justify-between">
          <div>
            <span className="text-[11px] font-bold text-secondary uppercase tracking-wider block">
              Comunidad y Miembros
            </span>
            <span className="text-2xl font-black text-primary mt-1 block">{totalMembers}</span>
            <span className="text-[11px] text-secondary mt-0.5 flex items-center gap-1">
              {overview?.avg_csat ? <Star className="w-3 h-3 text-rose-500 fill-rose-500" /> : null}
              <span>Agentes y solicitantes</span>
            </span>
          </div>
          <div className="w-12 h-12 rounded-full bg-canvas border border-hairline flex items-center justify-center text-rose-500 shadow-xs">
            <Users className="w-6 h-6" />
          </div>
        </div>
      </div>

      {/* Real 7-Day Activity Chart (Original Duo-Tone Salmon Palette) */}
      <div className="rounded-3xl border border-hairline bg-surface p-6 sm:p-7 shadow-sm space-y-5">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-4 border-b border-hairline">
          <div>
            <div className="flex items-center gap-2">
              <BarChart3 className="w-4 h-4 text-rose-500" />
              <h3 className="text-sm font-bold text-primary tracking-tight">
                Flujo Operativo Real (Últimos 7 Días)
              </h3>
            </div>
            <p className="text-xs text-secondary mt-0.5">
              Comparativa en tiempo real de tickets ingresados vs incidencias resueltas
            </p>
          </div>

          <div className="flex items-center gap-4 text-xs font-semibold">
            <span className="flex items-center gap-1.5 text-secondary">
              <span className="w-2.5 h-2.5 rounded-full bg-rose-500/30 border border-rose-500" />
              Ingresados
            </span>
            <span className="flex items-center gap-1.5 text-primary">
              <span className="w-2.5 h-2.5 rounded-full bg-rose-500" />
              Resueltos
            </span>
          </div>
        </div>

        <div className="pt-2">
          <div className="grid grid-cols-7 gap-2 sm:gap-4 h-44 items-end px-2">
            {weeklyTrend.map((t) => {
              const recHeight = t.received > 0 ? Math.max(8, (t.received / maxVal) * 100) : 4;
              const resHeight = t.resolved > 0 ? Math.max(8, (t.resolved / maxVal) * 100) : 4;

              return (
                <div key={t.date} className="flex flex-col items-center gap-2 h-full justify-end group">
                  <div className="text-[10px] text-secondary font-mono opacity-80">
                    {t.received}/{t.resolved}
                  </div>
                  <div className="w-full flex items-end justify-center gap-1 sm:gap-1.5 h-28">
                    <div
                      style={{ height: `${recHeight}%` }}
                      className="w-1/2 max-w-[14px] bg-rose-500/25 group-hover:bg-rose-500/45 rounded-full transition-all duration-300"
                      title={`${t.date} — Ingresados: ${t.received}`}
                    />
                    <div
                      style={{ height: `${resHeight}%` }}
                      className="w-1/2 max-w-[14px] bg-rose-500 group-hover:bg-rose-600 rounded-full transition-all duration-300 shadow-xs"
                      title={`${t.date} — Resueltos: ${t.resolved}`}
                    />
                  </div>
                  <span className="text-[11px] font-bold text-secondary group-hover:text-primary transition-colors">
                    {t.day}
                  </span>
                </div>
              );
            })}
          </div>
        </div>
      </div>

      {/* Help Desks Grid */}
      <div className="space-y-4">
        <div className="flex items-center justify-between">
          <h2 className="text-base font-bold text-primary">Tus Espacios de Soporte</h2>
          <span className="text-xs text-secondary">{helpDesks.length} mesas activas</span>
        </div>

        {loadingDesks ? (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
            {[1, 2, 3].map((i) => (
              <div key={i} className="craft-card h-44 animate-pulse bg-surface/60" />
            ))}
          </div>
        ) : helpDesks.length === 0 ? (
          <div className="rounded-3xl border border-hairline bg-surface p-12 text-center space-y-4">
            <Layers className="w-10 h-10 mx-auto text-rose-500" />
            <div className="space-y-1">
              <h3 className="text-base font-bold text-primary">Aún no perteneces a ninguna mesa de ayuda</h3>
              <p className="text-xs text-secondary max-w-md mx-auto">
                Crea tu primera mesa multi-tenant con el asistente guiado o únete mediante un enlace de invitación.
              </p>
            </div>
            <div className="flex items-center justify-center gap-3">
              <button type="button" onClick={() => setShowJoinModal(true)} className="craft-btn-secondary text-xs rounded-full">
                Unirme con Código
              </button>
              <button type="button" onClick={() => setShowWizard(true)} className="craft-btn-primary text-xs rounded-full">
                Crear Mesa de Ayuda
              </button>
            </div>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
            {helpDesks.map((desk) => (
              <button
                key={desk.id}
                type="button"
                onClick={() => onSelectDesk(desk)}
                className="craft-card text-left flex flex-col justify-between gap-4 cursor-pointer group"
              >
                <div className="space-y-2.5">
                  <div className="flex items-start justify-between gap-2">
                    <span className="text-[10px] font-bold uppercase tracking-wider px-2.5 py-0.5 rounded-full bg-canvas border border-hairline text-secondary">
                      {desk.role === 'admin' ? 'Administrador' : desk.role === 'agent' ? 'Agente' : 'Solicitante'}
                    </span>
                    <span
                      className={`inline-flex items-center gap-1 text-[10px] font-bold px-2.5 py-0.5 rounded-full border ${
                        desk.is_ai_active
                          ? 'text-rose-500 border-rose-500/25 bg-rose-500/10'
                          : 'text-secondary border-hairline bg-canvas'
                      }`}
                    >
                      <Bot className="w-3 h-3" />
                      {desk.is_ai_active ? 'IA BYOK Activa' : 'Manual'}
                    </span>
                  </div>

                  <div>
                    <h3 className="text-base font-bold text-primary group-hover:text-rose-500 transition-colors flex items-center justify-between gap-2">
                      <span className="truncate">{desk.name}</span>
                      <ArrowUpRight className="w-4 h-4 shrink-0 opacity-60 group-hover:opacity-100 group-hover:translate-x-0.5 group-hover:-translate-y-0.5 transition-all" />
                    </h3>
                    <span className="font-mono text-[11px] text-rose-500">/{desk.slug}</span>
                  </div>

                  <p className="text-xs text-secondary line-clamp-2 leading-relaxed">
                    {desk.description || 'Mesa de ayuda técnica y gestión operativa de casos.'}
                  </p>
                </div>

                <div className="pt-3 border-t border-hairline flex items-center justify-between text-[11px] text-secondary">
                  <span>
                    <strong className="text-primary">{desk.tickets_count}</strong> tickets
                  </span>
                  <span>
                    <strong className="text-primary">{desk.members_count}</strong> miembros
                  </span>
                  <span className="text-rose-500 font-semibold">
                    SLA {desk.sla_compliance_rate}%
                  </span>
                </div>
              </button>
            ))}
          </div>
        )}
      </div>

      {/* Global BYOK Modal */}
      <AnimatePresence>
        {showGlobalAIModal && (
          <ModalWrapper
            onClose={() => setShowGlobalAIModal(false)}
            maxWidthClass="max-w-2xl"
            className="p-7"
            ariaLabel="Bóveda Global de IA (BYOK)"
          >
            <div className="flex items-start justify-between pb-4 border-b border-hairline mb-5">
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-full bg-canvas border border-hairline text-rose-500 flex items-center justify-center">
                  <Key className="w-5 h-5" />
                </div>
                <div>
                  <h2 className="text-lg font-bold text-primary">Bóveda Global de IA (BYOK)</h2>
                  <p className="text-xs text-secondary">
                    Conecta cualquier API Key aquí para reutilizarla en un clic al crear o configurar tus mesas de ayuda.
                  </p>
                </div>
              </div>
              <button
                type="button"
                onClick={() => setShowGlobalAIModal(false)}
                className="p-1.5 rounded-full text-secondary hover:text-primary hover:bg-canvas cursor-pointer"
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            <UniversalBYOKPanel
              currentStatus={globalAI}
              onUpdated={() => {
                api.getAIStatus().then(setGlobalAI).catch(() => {});
              }}
            />
          </ModalWrapper>
        )}
      </AnimatePresence>

      <AnimatePresence>
        {showWizard && (
          <OnboardingWizardModal
            globalAIStatus={globalAI}
            onClose={() => setShowWizard(false)}
            onSuccess={(newDesk) => {
              showToast(`Mesa '${newDesk.name}' creada correctamente.`, 'success');
              fetchAll();
            }}
          />
        )}
      </AnimatePresence>

      <AnimatePresence>
        {showJoinModal && (
          <JoinDeskModal
            initialCode={joinCodeParam}
            onClose={() => setShowJoinModal(false)}
            onSuccess={(joinedDesk) => {
              showToast(`¡Te uniste exitosamente a ${joinedDesk.name}!`, 'success');
              fetchAll();
            }}
          />
        )}
      </AnimatePresence>
    </div>
  );
};
