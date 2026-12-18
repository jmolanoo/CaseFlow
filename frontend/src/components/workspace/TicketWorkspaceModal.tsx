import React, { useEffect, useState } from 'react';
import {
  Check,
  CheckCircle2,
  Clock,
  CornerDownLeft,
  Download,
  FileText,
  Lock,
  MessageSquare,
  Paperclip,
  Send,
  ShieldCheck,
  Sparkles,
  Star,
  Trash2,
  Upload,
  UserCheck,
  X,
} from 'lucide-react';
import {
  api,
  CopilotDiagnosis,
  CopilotSuggestion,
  CopilotSummary,
  HelpDeskMemberItem,
  Priority,
  TicketDetail,
  User,
} from '../../api';
import { ModalWrapper } from '../ModalWrapper';
import { MarkdownContent } from '../MarkdownContent';
import { useToast } from '../ToastContext';
import { formatBytes, formatSlaCountdown, slaBadgeInfo, statusBadgeClass, STATUS_LABELS } from '../../utils/format';

interface TicketWorkspaceModalProps {
  slug: string;
  ticketCode: string;
  userRole: string;
  isAIEnabled: boolean;
  priorities: Priority[];
  staffMembers: HelpDeskMemberItem[];
  currentUser: User | null;
  onClose: () => void;
  onTicketUpdated: () => void;
}

export const TicketWorkspaceModal: React.FC<TicketWorkspaceModalProps> = ({
  slug,
  ticketCode,
  userRole,
  isAIEnabled,
  priorities,
  staffMembers,
  currentUser,
  onClose,
  onTicketUpdated,
}) => {
  const { showToast } = useToast();
  const isStaff = userRole === 'admin' || userRole === 'agent';

  const [ticket, setTicket] = useState<TicketDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Thread & composer
  const [message, setMessage] = useState('');
  const [isInternal, setIsInternal] = useState(false);
  const [sendingMsg, setSendingMsg] = useState(false);

  // Status & Resolution
  const [resolvingMode, setResolvingMode] = useState(false);
  const [diagnosticText, setDiagnosticText] = useState('');
  const [updatingMeta, setUpdatingMeta] = useState(false);

  // Attachments
  const [uploading, setUploading] = useState(false);

  // CSAT
  const [csatRating, setCsatRating] = useState(5);
  const [csatComment, setCsatComment] = useState('');
  const [submittingCsat, setSubmittingCsat] = useState(false);

  // Copilot
  const [copilotLoading, setCopilotLoading] = useState(false);
  const [copilotTone, setCopilotTone] = useState<'empathetic' | 'technical' | 'concise'>('empathetic');
  const [copilotMode, setCopilotMode] = useState<'suggestion' | 'diagnosis' | 'summary' | null>(null);
  const [suggestion, setSuggestion] = useState<CopilotSuggestion | null>(null);
  const [diagnosis, setDiagnosis] = useState<CopilotDiagnosis | null>(null);
  const [summary, setSummary] = useState<CopilotSummary | null>(null);

  const loadDetail = async (silent = false) => {
    if (!silent) setLoading(true);
    setError(null);
    try {
      const data = await api.getTicketDetail(slug, ticketCode);
      setTicket(data);
    } catch (err: any) {
      setError(err.message || 'No se pudo cargar el detalle del caso');
    } finally {
      if (!silent) setLoading(false);
    }
  };

  useEffect(() => {
    loadDetail();
  }, [slug, ticketCode]);

  const handleSendComment = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!message.trim()) return;
    setSendingMsg(true);
    try {
      await api.addTicketComment(slug, ticketCode, message.trim(), isStaff ? isInternal : false);
      setMessage('');
      setIsInternal(false);
      await loadDetail(true);
      onTicketUpdated();
      showToast(isInternal ? 'Nota interna registrada' : 'Respuesta enviada correctamente', 'success');
    } catch (err: any) {
      showToast(err.message || 'Error al registrar comentario', 'error');
    } finally {
      setSendingMsg(false);
    }
  };

  const handleStatusChange = async (newStatus: string, forceDiagnostic?: string) => {
    if (isStaff && newStatus === 'resolved' && forceDiagnostic === undefined) {
      setResolvingMode(true);
      return;
    }
    setUpdatingMeta(true);
    try {
      await api.updateTicketStatus(slug, ticketCode, newStatus, forceDiagnostic?.trim() || undefined);
      setResolvingMode(false);
      setDiagnosticText('');
      await loadDetail(true);
      onTicketUpdated();
      showToast(`Estado actualizado a ${STATUS_LABELS[newStatus] || newStatus}`, 'success');
    } catch (err: any) {
      showToast(err.message || 'Error al actualizar estado', 'error');
    } finally {
      setUpdatingMeta(false);
    }
  };

  const handlePriorityChange = async (priorityId: number) => {
    setUpdatingMeta(true);
    try {
      await api.updateTicketPriority(slug, ticketCode, priorityId);
      await loadDetail(true);
      onTicketUpdated();
      showToast('Prioridad y SLA actualizados', 'success');
    } catch (err: any) {
      showToast(err.message || 'Error al actualizar prioridad', 'error');
    } finally {
      setUpdatingMeta(false);
    }
  };

  const handleAssignChange = async (assigneeId: number | null) => {
    setUpdatingMeta(true);
    try {
      await api.assignTicket(slug, ticketCode, assigneeId);
      await loadDetail(true);
      onTicketUpdated();
      showToast(assigneeId ? 'Caso asignado correctamente' : 'Caso liberado a la cola', 'success');
    } catch (err: any) {
      showToast(err.message || 'Error al asignar caso', 'error');
    } finally {
      setUpdatingMeta(false);
    }
  };

  const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    e.target.value = '';
    if (!file) return;
    setUploading(true);
    try {
      await api.uploadAttachment(slug, ticketCode, file);
      await loadDetail(true);
      onTicketUpdated();
      showToast(`Archivo '${file.name}' adjuntado`, 'success');
    } catch (err: any) {
      showToast(err.message || 'No se pudo subir el archivo', 'error');
    } finally {
      setUploading(false);
    }
  };

  const handleDeleteAttachment = async (attId: number) => {
    try {
      await api.deleteAttachment(slug, ticketCode, attId);
      await loadDetail(true);
      onTicketUpdated();
      showToast('Adjunto eliminado', 'info');
    } catch (err: any) {
      showToast(err.message || 'No se pudo eliminar el adjunto', 'error');
    }
  };

  const handleSubmitCSAT = async (e: React.FormEvent) => {
    e.preventDefault();
    setSubmittingCsat(true);
    try {
      await api.submitTicketCSAT(slug, ticketCode, csatRating, csatComment.trim() || undefined);
      await loadDetail(true);
      onTicketUpdated();
      showToast('¡Gracias por calificar la atención!', 'success');
    } catch (err: any) {
      showToast(err.message || 'No se pudo guardar tu calificación', 'error');
    } finally {
      setSubmittingCsat(false);
    }
  };

  const runCopilot = async (mode: 'suggestion' | 'diagnosis' | 'summary') => {
    setCopilotLoading(true);
    setCopilotMode(mode);
    try {
      if (mode === 'suggestion') {
        setSuggestion(await api.getCopilotSuggestedReply(slug, ticketCode, copilotTone));
      } else if (mode === 'diagnosis') {
        setDiagnosis(await api.getCopilotDiagnosis(slug, ticketCode));
      } else {
        setSummary(await api.getCopilotSummary(slug, ticketCode));
      }
    } catch (err: any) {
      showToast(err.message || 'Error al ejecutar asistente de IA', 'error');
      setCopilotMode(null);
    } finally {
      setCopilotLoading(false);
    }
  };

  const slaBadge = ticket ? slaBadgeInfo(ticket.sla_status) : null;

  return (
    <ModalWrapper
      onClose={onClose}
      maxWidthClass="max-w-5xl"
      className="max-h-[92vh] flex flex-col overflow-hidden"
      ariaLabel={`Detalle del ticket ${ticketCode}`}
    >
      {/* Top Bar */}
      <div className="px-6 py-4 border-b border-hairline bg-canvas flex items-start justify-between gap-4">
        <div className="space-y-1.5 flex-1 min-w-0">
          <div className="flex flex-wrap items-center gap-2">
            <span className="font-mono text-xs font-bold text-rose-500 px-2.5 py-0.5 rounded-full bg-rose-500/10 border border-rose-500/20">
              {ticket?.ticket_code || ticketCode}
            </span>
            {ticket && (
              <>
                <span className={`text-[11px] font-bold px-2.5 py-0.5 rounded-full border ${statusBadgeClass(ticket.status)}`}>
                  {STATUS_LABELS[ticket.status] || ticket.status}
                </span>
                <span className="text-[11px] px-2.5 py-0.5 rounded-full bg-surface border border-hairline text-secondary font-semibold">
                  {ticket.category_name}
                </span>
                {slaBadge && (
                  <span className={`text-[11px] font-bold px-2.5 py-0.5 rounded-full border ${slaBadge.className}`}>
                    {slaBadge.label}
                  </span>
                )}
              </>
            )}
          </div>
          {ticket && <h2 className="text-lg font-bold text-primary truncate">{ticket.title}</h2>}
        </div>

        <button
          type="button"
          onClick={onClose}
          className="p-2 rounded-full text-secondary hover:text-primary hover:bg-surface cursor-pointer shrink-0"
          aria-label="Cerrar detalle"
        >
          <X className="w-5 h-5" />
        </button>
      </div>

      {loading ? (
        <div className="p-16 text-center text-xs text-secondary space-y-3">
          <div className="w-6 h-6 border-2 border-rose-500 border-t-transparent rounded-full animate-spin mx-auto" />
          <p>Cargando consola integral del caso...</p>
        </div>
      ) : error ? (
        <div className="p-12 text-center space-y-3">
          <p className="text-xs text-rose-500 font-semibold">{error}</p>
          <button type="button" onClick={onClose} className="craft-btn-secondary text-xs rounded-full">
            Cerrar
          </button>
        </div>
      ) : ticket ? (
        <div className="flex-1 overflow-y-auto grid grid-cols-1 lg:grid-cols-12 divide-y lg:divide-y-0 lg:divide-x divide-hairline">
          {/* LEFT COLUMN: Description, Attachments, Conversation & Composer */}
          <div className="lg:col-span-7 p-6 space-y-6 overflow-y-auto">
            {/* Description */}
            <div className="space-y-2">
              <div className="flex items-center justify-between text-xs font-bold text-primary">
                <span className="flex items-center gap-1.5">
                  <FileText className="w-4 h-4 text-rose-500" />
                  Descripción del Caso
                </span>
                <span className="text-[11px] font-normal text-secondary">
                  Radicado por <strong className="text-primary">{ticket.requester_name}</strong> •{' '}
                  {new Date(ticket.created_at).toLocaleString([], { dateStyle: 'short', timeStyle: 'short' })}
                </span>
              </div>
              <div className="p-4 rounded-2xl bg-canvas border border-hairline">
                <MarkdownContent content={ticket.description} />
              </div>
            </div>

            {/* Attachments */}
            <div className="space-y-2.5">
              <div className="flex items-center justify-between">
                <span className="text-xs font-bold text-primary flex items-center gap-1.5">
                  <Paperclip className="w-4 h-4 text-rose-500" />
                  Adjuntos ({ticket.attachments.length})
                </span>
                {ticket.status !== 'closed' && (
                  <label className="craft-btn-secondary text-[11px] py-1 px-3 rounded-full cursor-pointer">
                    <Upload className="w-3 h-3" />
                    {uploading ? 'Subiendo...' : 'Adjuntar Archivo'}
                    <input
                      type="file"
                      className="hidden"
                      disabled={uploading}
                      onChange={handleFileUpload}
                      accept=".png,.jpg,.jpeg,.gif,.webp,.pdf,.txt,.csv"
                    />
                  </label>
                )}
              </div>

              {ticket.attachments.length > 0 && (
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
                  {ticket.attachments.map((att) => (
                    <div
                      key={att.id}
                      className="p-2.5 rounded-xl bg-canvas border border-hairline flex items-center justify-between gap-2 text-xs"
                    >
                      <div className="min-w-0">
                        <span className="font-semibold text-primary block truncate">{att.filename}</span>
                        <span className="text-[10px] text-secondary">
                          {formatBytes(att.size_bytes)} • {att.user_name}
                        </span>
                      </div>
                      <div className="flex items-center gap-1 shrink-0">
                        <button
                          type="button"
                          onClick={() => api.downloadAttachment(slug, ticketCode, att.id, att.filename)}
                          className="p-1.5 rounded-full text-secondary hover:text-primary hover:bg-surface cursor-pointer"
                          title="Descargar"
                        >
                          <Download className="w-3.5 h-3.5" />
                        </button>
                        {(userRole === 'admin' || att.user_id === currentUser?.id) && (
                          <button
                            type="button"
                            onClick={() => handleDeleteAttachment(att.id)}
                            className="p-1.5 rounded-full text-secondary hover:text-rose-500 hover:bg-surface cursor-pointer"
                            title="Eliminar"
                          >
                            <Trash2 className="w-3.5 h-3.5" />
                          </button>
                        )}
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>

            {/* Conversation Thread */}
            <div className="space-y-3">
              <div className="flex items-center justify-between border-b border-hairline pb-2">
                <span className="text-xs font-bold text-primary flex items-center gap-1.5">
                  <MessageSquare className="w-4 h-4 text-rose-500" />
                  Hilo de Seguimiento ({ticket.comments.length})
                </span>
              </div>

              {ticket.comments.length === 0 ? (
                <div className="p-6 text-center text-xs text-secondary italic bg-canvas rounded-2xl border border-hairline">
                  Sin mensajes registrados aún.
                </div>
              ) : (
                <div className="space-y-3">
                  {ticket.comments.map((c) => (
                    <div
                      key={c.id}
                      className={`p-4 rounded-2xl border space-y-2 ${
                        c.is_internal
                          ? 'bg-rose-500/5 border-rose-500/25'
                          : 'bg-canvas border-hairline'
                      }`}
                    >
                      <div className="flex items-center justify-between text-[11px] text-secondary">
                        <div className="flex items-center gap-2">
                          <span className="font-bold text-primary">{c.user_name}</span>
                          {c.is_internal && (
                            <span className="px-2 py-0.5 rounded-full text-[10px] font-bold bg-rose-500/15 text-rose-500 border border-rose-500/25 inline-flex items-center gap-1">
                              <Lock className="w-2.5 h-2.5" /> Nota Interna
                            </span>
                          )}
                        </div>
                        <span>{new Date(c.created_at).toLocaleString([], { dateStyle: 'short', timeStyle: 'short' })}</span>
                      </div>
                      <MarkdownContent content={c.message} />
                    </div>
                  ))}
                </div>
              )}
            </div>

            {/* Composer */}
            {ticket.status !== 'closed' && (
              <form onSubmit={handleSendComment} className="p-4 rounded-2xl bg-canvas border border-hairline space-y-3">
                <textarea
                  rows={3}
                  required
                  value={message}
                  onChange={(e) => setMessage(e.target.value)}
                  placeholder={
                    isStaff
                      ? isInternal
                        ? 'Escribe una nota confidencial solo visible para agentes y administradores...'
                        : 'Redacta tu respuesta para el solicitante...'
                      : 'Escribe una actualización o comentario adicional...'
                  }
                  className="craft-input w-full text-xs"
                />
                <div className="flex flex-wrap items-center justify-between gap-2">
                  {isStaff ? (
                    <label className="flex items-center gap-2 text-xs text-secondary cursor-pointer select-none">
                      <input
                        type="checkbox"
                        checked={isInternal}
                        onChange={(e) => setIsInternal(e.target.checked)}
                        className="accent-rose-500 w-4 h-4"
                      />
                      <Lock className="w-3.5 h-3.5 text-rose-500" />
                      <span>Nota Interna (solo equipo)</span>
                    </label>
                  ) : (
                    <span className="text-[11px] text-secondary">Respuesta visible para soporte</span>
                  )}

                  <button
                    type="submit"
                    disabled={sendingMsg || !message.trim()}
                    className="craft-btn-primary text-xs rounded-full py-1.5 px-5 disabled:opacity-50"
                  >
                    <Send className="w-3.5 h-3.5" />
                    {sendingMsg ? 'Enviando...' : isInternal ? 'Guardar Nota' : 'Enviar Respuesta'}
                  </button>
                </div>
              </form>
            )}

            {/* CSAT Survey for Requester on Resolved/Closed tickets */}
            {(ticket.status === 'resolved' || ticket.status === 'closed') && (
              <div className="p-4 rounded-2xl bg-canvas border border-hairline space-y-3">
                <div className="flex items-center justify-between">
                  <span className="text-xs font-bold text-primary flex items-center gap-1.5">
                    <Star className="w-4 h-4 text-rose-500 fill-rose-500" />
                    Calificación de Atención (CSAT)
                  </span>
                  {ticket.csat_rating && (
                    <span className="text-xs font-bold text-rose-500">{ticket.csat_rating} / 5 ★</span>
                  )}
                </div>

                {ticket.csat_rating ? (
                  <p className="text-xs text-secondary">
                    {ticket.csat_comment || 'Calificación registrada correctamente.'}
                  </p>
                ) : ticket.requester_id === currentUser?.id ? (
                  <form onSubmit={handleSubmitCSAT} className="space-y-3">
                    <div className="flex items-center gap-1.5">
                      {[1, 2, 3, 4, 5].map((star) => (
                        <button
                          key={star}
                          type="button"
                          onClick={() => setCsatRating(star)}
                          className="p-1 cursor-pointer hover:scale-110 transition-transform"
                          aria-label={`${star} estrellas`}
                        >
                          <Star
                            className={`w-5 h-5 ${
                              star <= csatRating ? 'text-rose-500 fill-rose-500' : 'text-secondary'
                            }`}
                          />
                        </button>
                      ))}
                    </div>
                    <input
                      type="text"
                      value={csatComment}
                      onChange={(e) => setCsatComment(e.target.value)}
                      placeholder="Comentario opcional sobre la atención recibida..."
                      className="craft-input w-full text-xs"
                    />
                    <button
                      type="submit"
                      disabled={submittingCsat}
                      className="craft-btn-secondary text-xs rounded-full py-1.5 px-4"
                    >
                      {submittingCsat ? 'Enviando...' : 'Enviar Calificación'}
                    </button>
                  </form>
                ) : (
                  <p className="text-xs text-secondary italic">Pendiente de calificación por el solicitante.</p>
                )}
              </div>
            )}
          </div>

          {/* RIGHT COLUMN: Metadata, SLA, Assignment, Status & AI Copilot */}
          <div className="lg:col-span-5 p-6 space-y-5 bg-canvas/40 overflow-y-auto">
            {/* SLA Card */}
            <div className="p-4 rounded-2xl bg-surface border border-hairline space-y-2 text-xs">
              <div className="flex items-center justify-between">
                <span className="font-bold text-primary flex items-center gap-1.5">
                  <Clock className="w-4 h-4 text-rose-500" />
                  Acuerdo de Nivel (SLA)
                </span>
                {slaBadge && (
                  <span className={`text-[10px] font-bold px-2 py-0.5 rounded-full border ${slaBadge.className}`}>
                    {slaBadge.label}
                  </span>
                )}
              </div>
              <p className="text-[11px] text-secondary">{formatSlaCountdown(ticket.sla_due_at, ticket.status)}</p>
              <div className="grid grid-cols-2 gap-2 pt-2 border-t border-hairline text-[11px]">
                <div>
                  <span className="text-secondary block">1.ª Respuesta</span>
                  <strong className="text-primary">
                    {ticket.first_response_at ? 'Respondido' : `Meta: ${ticket.sla_response_hours}h`}
                  </strong>
                </div>
                <div>
                  <span className="text-secondary block">Resolución</span>
                  <strong className="text-primary">Meta: {ticket.sla_resolution_hours}h</strong>
                </div>
              </div>
            </div>

            {/* Staff Controls OR Requester Close Action */}
            {isStaff ? (
              <div className="p-4 rounded-2xl bg-surface border border-hairline space-y-4">
                <div>
                  <label className="block text-[11px] font-bold uppercase tracking-wider text-secondary mb-1.5">
                    Estado del Caso
                  </label>
                  <div className="flex flex-wrap gap-1.5">
                    {(['open', 'in_progress', 'waiting', 'resolved', 'closed'] as const).map((st) => (
                      <button
                        key={st}
                        type="button"
                        disabled={updatingMeta}
                        onClick={() => handleStatusChange(st)}
                        className={`px-3 py-1 rounded-full text-[11px] font-semibold cursor-pointer transition-all ${
                          ticket.status === st
                            ? 'bg-rose-500 text-white shadow-xs'
                            : 'bg-canvas border border-hairline text-secondary hover:text-primary'
                        }`}
                      >
                        {STATUS_LABELS[st]}
                      </button>
                    ))}
                  </div>
                </div>

                {resolvingMode && (
                  <div className="p-3 rounded-xl bg-canvas border border-rose-500/30 space-y-2">
                    <label className="block text-[11px] font-bold text-rose-500">
                      Diagnóstico de Resolución (alimenta Memoria Viva)
                    </label>
                    <textarea
                      rows={2}
                      value={diagnosticText}
                      onChange={(e) => setDiagnosticText(e.target.value)}
                      placeholder="Causa raíz y solución aplicada..."
                      className="craft-input w-full text-xs"
                    />
                    <div className="flex justify-end gap-2">
                      <button
                        type="button"
                        onClick={() => setResolvingMode(false)}
                        className="craft-btn-secondary text-[11px] py-1 px-3 rounded-full"
                      >
                        Cancelar
                      </button>
                      <button
                        type="button"
                        disabled={updatingMeta}
                        onClick={() => handleStatusChange('resolved', diagnosticText)}
                        className="craft-btn-primary text-[11px] py-1 px-3 rounded-full"
                      >
                        Confirmar Resolución
                      </button>
                    </div>
                  </div>
                )}

                <div>
                  <label className="block text-[11px] font-bold uppercase tracking-wider text-secondary mb-1.5">
                    Prioridad (Triaje)
                  </label>
                  <select
                    disabled={updatingMeta}
                    value={ticket.priority_id ?? ''}
                    onChange={(e) => e.target.value && handlePriorityChange(parseInt(e.target.value, 10))}
                    className="craft-input w-full text-xs cursor-pointer"
                  >
                    <option value="" disabled>
                      Sin prioridad asignada...
                    </option>
                    {priorities.map((p) => (
                      <option key={p.id} value={p.id}>
                        {p.name} (SLA {p.sla_resolution_hours}h)
                      </option>
                    ))}
                  </select>
                </div>

                <div>
                  <div className="flex items-center justify-between mb-1.5">
                    <label className="block text-[11px] font-bold uppercase tracking-wider text-secondary">
                      Especialista Asignado
                    </label>
                    {currentUser && ticket.assignee_id !== currentUser.id && (
                      <button
                        type="button"
                        disabled={updatingMeta}
                        onClick={() => handleAssignChange(currentUser.id)}
                        className="text-[11px] font-semibold text-rose-500 hover:underline flex items-center gap-1 cursor-pointer"
                      >
                        <UserCheck className="w-3 h-3" /> Asignarme a mí
                      </button>
                    )}
                  </div>
                  <select
                    disabled={updatingMeta}
                    value={ticket.assignee_id ?? ''}
                    onChange={(e) => handleAssignChange(e.target.value ? parseInt(e.target.value, 10) : null)}
                    className="craft-input w-full text-xs cursor-pointer"
                  >
                    <option value="">Sin asignar (en cola)</option>
                    {staffMembers
                      .filter((m) => m.is_active && (m.role === 'admin' || m.role === 'agent'))
                      .map((m) => (
                        <option key={m.user_id} value={m.user_id}>
                          {m.full_name} ({m.role === 'admin' ? 'Admin' : 'Agente'})
                        </option>
                      ))}
                  </select>
                </div>
              </div>
            ) : (
              <div className="p-4 rounded-2xl bg-surface border border-hairline space-y-3 text-xs">
                <div className="flex justify-between">
                  <span className="text-secondary">Prioridad:</span>
                  <strong className="text-primary">{ticket.priority_name}</strong>
                </div>
                <div className="flex justify-between">
                  <span className="text-secondary">Especialista:</span>
                  <strong className="text-primary">{ticket.assignee_name || 'Por asignar'}</strong>
                </div>
                {ticket.status !== 'closed' && (
                  <button
                    type="button"
                    disabled={updatingMeta}
                    onClick={() => handleStatusChange('closed', '')}
                    className="craft-btn-primary w-full text-xs rounded-full mt-2"
                  >
                    <CheckCircle2 className="w-4 h-4" />
                    Confirmar Solución y Cerrar Caso
                  </button>
                )}
              </div>
            )}

            {/* Copilot AI Panel */}
            {isAIEnabled ? (
              <div className="p-4 rounded-2xl bg-surface border border-hairline space-y-3">
                <div className="flex items-center justify-between">
                  <span className="text-xs font-bold text-primary flex items-center gap-1.5">
                    <Sparkles className="w-4 h-4 text-rose-500" />
                    Copiloto IA (BYOK)
                  </span>
                  {isStaff && (
                    <select
                      value={copilotTone}
                      onChange={(e) => setCopilotTone(e.target.value as any)}
                      className="craft-input py-1 px-2.5 text-[11px] rounded-full cursor-pointer"
                      aria-label="Tono de respuesta"
                    >
                      <option value="empathetic">Tono Empático</option>
                      <option value="technical">Tono Técnico</option>
                      <option value="concise">Tono Conciso</option>
                    </select>
                  )}
                </div>

                <div className="flex flex-wrap gap-2">
                  {isStaff && (
                    <>
                      <button
                        type="button"
                        disabled={copilotLoading}
                        onClick={() => runCopilot('suggestion')}
                        className="craft-btn-secondary text-[11px] py-1.5 px-3 rounded-full"
                      >
                        <Sparkles className="w-3 h-3 text-rose-500" /> Sugerir Respuesta
                      </button>
                      <button
                        type="button"
                        disabled={copilotLoading}
                        onClick={() => runCopilot('diagnosis')}
                        className="craft-btn-secondary text-[11px] py-1.5 px-3 rounded-full"
                      >
                        <ShieldCheck className="w-3 h-3 text-rose-500" /> Diagnóstico
                      </button>
                    </>
                  )}
                  <button
                    type="button"
                    disabled={copilotLoading}
                    onClick={() => runCopilot('summary')}
                    className="craft-btn-secondary text-[11px] py-1.5 px-3 rounded-full"
                  >
                    <FileText className="w-3 h-3 text-rose-500" /> Resumen Ejecutivo
                  </button>
                </div>

                {copilotLoading && (
                  <div className="p-3 rounded-xl bg-canvas border border-hairline text-xs text-secondary flex items-center gap-2">
                    <span className="w-3.5 h-3.5 border-2 border-rose-500 border-t-transparent rounded-full animate-spin" />
                    Consultando memoria organizacional y modelo...
                  </div>
                )}

                {copilotMode === 'suggestion' && suggestion && !copilotLoading && (
                  <div className="p-3.5 rounded-xl bg-canvas border border-rose-500/25 space-y-2.5 text-xs">
                    <div className="text-[10px] font-bold text-rose-500">{suggestion.source}</div>
                    <p className="text-[11px] text-secondary">{suggestion.explanation}</p>
                    <div className="p-3 rounded-lg bg-surface border border-hairline">
                      <MarkdownContent content={suggestion.suggested_reply} />
                    </div>
                    <button
                      type="button"
                      onClick={() => {
                        setMessage((prev) => (prev ? `${prev}\n\n${suggestion.suggested_reply}` : suggestion.suggested_reply));
                        showToast('Sugerencia insertada en el editor', 'info');
                      }}
                      className="craft-btn-primary text-[11px] py-1 px-3 rounded-full"
                    >
                      <CornerDownLeft className="w-3 h-3" /> Insertar en Respuesta
                    </button>
                  </div>
                )}

                {copilotMode === 'diagnosis' && diagnosis && !copilotLoading && (
                  <div className="p-3.5 rounded-xl bg-canvas border border-rose-500/25 space-y-2.5 text-xs">
                    <div className="font-bold text-primary">Diagnóstico de Causa Raíz</div>
                    <p className="text-secondary leading-relaxed">{diagnosis.diagnosis}</p>
                    {diagnosis.recommended_steps.length > 0 && (
                      <div className="space-y-1">
                        <span className="font-bold text-primary block">Pasos recomendados:</span>
                        {diagnosis.recommended_steps.map((step, i) => (
                          <div key={i} className="flex items-start gap-1.5 text-secondary">
                            <Check className="w-3 h-3 text-rose-500 shrink-0 mt-0.5" />
                            <span>{step}</span>
                          </div>
                        ))}
                      </div>
                    )}
                    {diagnosis.similar_cases.length > 0 && (
                      <div className="pt-2 border-t border-hairline space-y-1">
                        <span className="font-bold text-primary block">Casos similares históricos:</span>
                        {diagnosis.similar_cases.map((sc, i) => (
                          <div key={i} className="text-[11px] text-secondary font-mono">
                            • {sc}
                          </div>
                        ))}
                      </div>
                    )}
                  </div>
                )}

                {copilotMode === 'summary' && summary && !copilotLoading && (
                  <div className="p-3.5 rounded-xl bg-canvas border border-rose-500/25 space-y-2 text-xs">
                    <div className="font-bold text-primary">Resumen Ejecutivo</div>
                    <p className="text-secondary leading-relaxed">{summary.summary}</p>
                    <div className="space-y-1">
                      {summary.key_points.map((pt, i) => (
                        <div key={i} className="flex items-start gap-1.5 text-secondary">
                          <span className="text-rose-500 font-bold">•</span>
                          <span>{pt}</span>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            ) : (
              <div className="p-4 rounded-2xl bg-surface border border-hairline space-y-2.5 text-xs">
                <div className="flex items-center justify-between">
                  <span className="font-bold text-primary flex items-center gap-1.5">
                    <Sparkles className="w-4 h-4 text-secondary" />
                    Copiloto IA — Requiere API Key BYOK
                  </span>
                </div>
                <p className="text-[11px] text-secondary leading-relaxed">
                  No hay una API Key activa configurada para esta mesa. Configura una API Key real en la Bóveda BYOK para habilitar el Copiloto.
                </p>
                <div className="flex flex-wrap gap-2">
                  {isStaff && (
                    <>
                      <button
                        type="button"
                        onClick={() => runCopilot('suggestion')}
                        className="craft-btn-secondary text-[11px] py-1 px-3 rounded-full opacity-60"
                      >
                        Sugerir Respuesta
                      </button>
                      <button
                        type="button"
                        onClick={() => runCopilot('diagnosis')}
                        className="craft-btn-secondary text-[11px] py-1 px-3 rounded-full opacity-60"
                      >
                        Diagnóstico
                      </button>
                    </>
                  )}
                  <button
                    type="button"
                    onClick={() => runCopilot('summary')}
                    className="craft-btn-secondary text-[11px] py-1 px-3 rounded-full opacity-60"
                  >
                    Resumen Ejecutivo
                  </button>
                </div>
              </div>
            )}
          </div>
        </div>
      ) : null}
    </ModalWrapper>
  );
};
