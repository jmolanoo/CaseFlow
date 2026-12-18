import React, { useState } from 'react';
import { Check, Copy, Link2, PauseCircle, PlayCircle, Plus, Trash2, Users, X } from 'lucide-react';
import { api, HelpDeskInvitationItem, HelpDeskMemberItem, User } from '../../api';
import { ModalWrapper } from '../ModalWrapper';
import { ConfirmModal } from '../ConfirmModal';
import { useToast } from '../ToastContext';

interface MembersTabProps {
  slug: string;
  currentUser: User | null;
  members: HelpDeskMemberItem[];
  invitations: HelpDeskInvitationItem[];
  onRefresh: () => void;
}

export const MembersTab: React.FC<MembersTabProps> = ({
  slug,
  currentUser,
  members,
  invitations,
  onRefresh,
}) => {
  const { showToast } = useToast();
  const [memberSearch, setMemberSearch] = useState('');
  const [showCreateInviteModal, setShowCreateInviteModal] = useState(false);
  const [inviteRole, setInviteRole] = useState<'requester' | 'agent' | 'admin'>('requester');
  const [inviteLabel, setInviteLabel] = useState('');
  const [inviteMaxUses, setInviteMaxUses] = useState<number | undefined>(undefined);
  const [inviteExpiresDays, setInviteExpiresDays] = useState<number | undefined>(7);
  const [creatingInvite, setCreatingInvite] = useState(false);
  const [copiedCode, setCopiedCode] = useState<string | null>(null);

  const [confirmAction, setConfirmAction] = useState<{
    title: string;
    description: string;
    onConfirm: () => Promise<void>;
  } | null>(null);
  const [confirmLoading, setConfirmLoading] = useState(false);

  const handleCreateInvitation = async (e: React.FormEvent) => {
    e.preventDefault();
    setCreatingInvite(true);
    try {
      await api.createDeskInvitation(slug, {
        role: inviteRole,
        label: inviteLabel.trim() || undefined,
        max_uses: inviteMaxUses || undefined,
        expires_days: inviteExpiresDays || undefined,
      });
      setShowCreateInviteModal(false);
      setInviteLabel('');
      setInviteMaxUses(undefined);
      showToast('Enlace de invitación creado', 'success');
      onRefresh();
    } catch (err: any) {
      showToast(err.message || 'Error al crear invitación', 'error');
    } finally {
      setCreatingInvite(false);
    }
  };

  const handleToggleInvitation = async (invId: number) => {
    try {
      await api.toggleDeskInvitation(slug, invId);
      showToast('Estado de invitación actualizado', 'success');
      onRefresh();
    } catch (err: any) {
      showToast(err.message || 'Error al alternar invitación', 'error');
    }
  };

  const handleDeleteInvitation = (inv: HelpDeskInvitationItem) => {
    setConfirmAction({
      title: 'Eliminar enlace de invitación',
      description: `¿Seguro que deseas eliminar permanentemente el enlace "${inv.label || inv.code}"? Nadie podrá volver a usarlo.`,
      onConfirm: async () => {
        await api.deleteDeskInvitation(slug, inv.id);
        showToast('Enlace eliminado', 'info');
        onRefresh();
      },
    });
  };

  const handleUpdateRole = async (userId: number, newRole: string) => {
    try {
      await api.updateDeskMember(slug, userId, { role: newRole });
      showToast('Rol actualizado correctamente', 'success');
      onRefresh();
    } catch (err: any) {
      showToast(err.message || 'Error al actualizar rol', 'error');
    }
  };

  const handleToggleMemberActive = async (userId: number, currentActive: boolean) => {
    try {
      await api.updateDeskMember(slug, userId, { is_active: !currentActive });
      showToast(currentActive ? 'Miembro desactivado' : 'Miembro reactivado', 'success');
      onRefresh();
    } catch (err: any) {
      showToast(err.message || 'Error al actualizar estado del usuario', 'error');
    }
  };

  const handleRemoveMember = (m: HelpDeskMemberItem) => {
    setConfirmAction({
      title: 'Remover miembro de la mesa',
      description: `¿Seguro que deseas remover a ${m.full_name} (${m.email}) de esta mesa de ayuda?`,
      onConfirm: async () => {
        await api.removeDeskMember(slug, m.user_id);
        showToast('Miembro eliminado de la mesa', 'info');
        onRefresh();
      },
    });
  };

  const handleCopyLink = (code: string) => {
    const fullUrl = `${window.location.origin}/join/${code}`;
    navigator.clipboard.writeText(fullUrl);
    setCopiedCode(code);
    showToast('Enlace copiado al portapapeles', 'info');
    setTimeout(() => setCopiedCode(null), 2500);
  };

  const filteredMembers = members.filter(
    (m) =>
      m.full_name.toLowerCase().includes(memberSearch.toLowerCase()) ||
      m.email.toLowerCase().includes(memberSearch.toLowerCase())
  );

  return (
    <div className="space-y-8 animate-in fade-in duration-200">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-hairline">
        <div>
          <h2 className="text-lg font-bold text-primary tracking-tight">Gestión de Equipo & Invitaciones</h2>
          <p className="text-xs text-secondary mt-0.5">
            Control de acceso, roles institucionales y enlaces de invitación compartibles
          </p>
        </div>
        <button
          type="button"
          onClick={() => setShowCreateInviteModal(true)}
          className="craft-btn-primary text-xs rounded-full"
        >
          <Plus className="w-4 h-4" />
          Generar Enlace de Invitación
        </button>
      </div>

      {/* Invitations */}
      <div className="space-y-4">
        <div className="flex items-center justify-between">
          <h3 className="text-sm font-bold text-primary flex items-center gap-2">
            <Link2 className="w-4 h-4 text-rose-500" />
            Enlaces de Invitación ({invitations.length})
          </h3>
          <span className="text-[11px] text-secondary">Comparte estos enlaces para otorgar acceso por rol</span>
        </div>

        {invitations.length === 0 ? (
          <div className="p-8 rounded-3xl border border-hairline bg-surface text-center space-y-2">
            <p className="text-xs text-secondary">No hay enlaces de invitación creados en esta mesa.</p>
            <button
              type="button"
              onClick={() => setShowCreateInviteModal(true)}
              className="craft-btn-secondary text-xs rounded-full"
            >
              Generar Primer Enlace
            </button>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {invitations.map((inv) => {
              const roleLabel =
                inv.role === 'admin' ? 'Administrador' : inv.role === 'agent' ? 'Soporte / Agente' : 'Usuario / Empleado';

              return (
                <div
                  key={inv.id}
                  className={`rounded-3xl border p-5 space-y-3 transition-all ${
                    inv.is_active ? 'border-hairline bg-surface shadow-xs' : 'border-zinc-500/20 bg-canvas opacity-75'
                  }`}
                >
                  <div className="flex items-start justify-between gap-2">
                    <div>
                      <span className="text-xs font-bold text-primary block">{inv.label || 'Invitación de Acceso'}</span>
                      <span className="text-[11px] text-rose-500 font-semibold block mt-0.5">{roleLabel}</span>
                    </div>
                    <span
                      className={`text-[10px] font-bold px-2.5 py-0.5 rounded-full border uppercase tracking-wider ${
                        inv.is_active
                          ? 'text-rose-500 border-rose-500/25 bg-rose-500/10'
                          : 'text-zinc-400 border-hairline bg-canvas'
                      }`}
                    >
                      {inv.is_active ? 'Activa' : 'Pausada'}
                    </span>
                  </div>

                  <div className="p-2.5 rounded-2xl bg-canvas border border-hairline flex items-center justify-between gap-2 text-xs">
                    <span className="truncate text-secondary select-all font-mono text-[11px]">
                      {window.location.origin}/join/{inv.code}
                    </span>
                    <button
                      type="button"
                      onClick={() => handleCopyLink(inv.code)}
                      className="craft-btn-secondary text-xs py-1 px-3 shrink-0 rounded-full"
                    >
                      {copiedCode === inv.code ? (
                        <>
                          <Check className="w-3.5 h-3.5 text-rose-500" />
                          <span>¡Copiado!</span>
                        </>
                      ) : (
                        <>
                          <Copy className="w-3.5 h-3.5 text-rose-500" />
                          <span>Copiar</span>
                        </>
                      )}
                    </button>
                  </div>

                  <div className="flex items-center justify-between text-[11px] text-secondary pt-1 border-t border-hairline">
                    <span>
                      Usos: <strong>{inv.uses_count}</strong>
                      {inv.max_uses ? ` / ${inv.max_uses}` : ' (Ilimitados)'}
                    </span>
                    <div className="flex items-center gap-3">
                      <button
                        type="button"
                        onClick={() => handleToggleInvitation(inv.id)}
                        className="text-secondary hover:text-primary transition-colors flex items-center gap-1 cursor-pointer"
                      >
                        {inv.is_active ? <PauseCircle className="w-3.5 h-3.5" /> : <PlayCircle className="w-3.5 h-3.5" />}
                        {inv.is_active ? 'Pausar' : 'Reactivar'}
                      </button>
                      <button
                        type="button"
                        onClick={() => handleDeleteInvitation(inv)}
                        className="text-secondary hover:text-rose-500 transition-colors flex items-center gap-1 cursor-pointer"
                      >
                        <Trash2 className="w-3.5 h-3.5" /> Eliminar
                      </button>
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </div>

      {/* Members Table */}
      <div className="space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <h3 className="text-sm font-bold text-primary flex items-center gap-2">
            <Users className="w-4 h-4 text-rose-500" />
            Miembros Vinculados ({members.length})
          </h3>
          <input
            type="text"
            value={memberSearch}
            onChange={(e) => setMemberSearch(e.target.value)}
            placeholder="Buscar por nombre o correo..."
            className="craft-input text-xs py-1.5 px-3 rounded-full max-w-xs"
          />
        </div>

        <div className="rounded-3xl border border-hairline bg-surface overflow-x-auto shadow-xs">
          <table className="w-full text-left text-xs">
            <thead className="bg-canvas border-b border-hairline text-secondary uppercase tracking-wider text-[10px]">
              <tr>
                <th className="py-3 px-4">Usuario</th>
                <th className="py-3 px-4">Rol Asignado</th>
                <th className="py-3 px-4">Estado</th>
                <th className="py-3 px-4 text-right">Acciones</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-hairline">
              {filteredMembers.map((m) => (
                <tr key={m.id} className="hover:bg-canvas/50 transition-colors">
                  <td className="py-3.5 px-4">
                    <div className="flex items-center gap-3">
                      <div className="w-8 h-8 rounded-full bg-canvas border border-hairline flex items-center justify-center font-bold text-primary shadow-xs">
                        {m.full_name.charAt(0).toUpperCase()}
                      </div>
                      <div>
                        <span className="font-bold text-primary block">{m.full_name}</span>
                        <span className="text-[11px] text-secondary">{m.email}</span>
                      </div>
                    </div>
                  </td>

                  <td className="py-3.5 px-4">
                    <select
                      value={m.role}
                      disabled={m.user_id === currentUser?.id}
                      onChange={(e) => handleUpdateRole(m.user_id, e.target.value)}
                      className="craft-input py-1 px-3 text-xs rounded-full cursor-pointer bg-canvas"
                    >
                      <option value="requester">Usuario / Empleado</option>
                      <option value="agent">Soporte / Agente</option>
                      <option value="admin">Administrador</option>
                    </select>
                  </td>

                  <td className="py-3.5 px-4">
                    <span
                      className={`inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-[10px] font-bold border ${
                        m.is_active
                          ? 'text-rose-500 border-rose-500/25 bg-rose-500/10'
                          : 'text-zinc-400 border-hairline bg-canvas'
                      }`}
                    >
                      <span className={`w-1.5 h-1.5 rounded-full ${m.is_active ? 'bg-rose-500' : 'bg-zinc-400'}`} />
                      {m.is_active ? 'Activo' : 'Desactivado'}
                    </span>
                  </td>

                  <td className="py-3.5 px-4 text-right">
                    {m.user_id !== currentUser?.id && (
                      <div className="inline-flex items-center gap-2">
                        <button
                          type="button"
                          onClick={() => handleToggleMemberActive(m.user_id, m.is_active)}
                          className="craft-btn-secondary text-[11px] rounded-full py-1 px-3"
                        >
                          {m.is_active ? 'Desactivar' : 'Reactivar'}
                        </button>
                        <button
                          type="button"
                          onClick={() => handleRemoveMember(m)}
                          className="p-1.5 rounded-full text-secondary hover:text-rose-500 hover:bg-canvas cursor-pointer"
                          title="Eliminar miembro"
                        >
                          <Trash2 className="w-3.5 h-3.5" />
                        </button>
                      </div>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Create Custom Invitation Modal */}
      {showCreateInviteModal && (
        <ModalWrapper
          onClose={() => setShowCreateInviteModal(false)}
          maxWidthClass="max-w-md"
          className="p-7"
          ariaLabel="Generar Enlace de Invitación"
        >
          <div className="flex items-start justify-between pb-4 border-b border-hairline">
            <div className="flex items-center gap-2.5">
              <div className="w-9 h-9 rounded-full bg-canvas border border-hairline text-rose-500 flex items-center justify-center shadow-xs">
                <Link2 className="w-4 h-4" />
              </div>
              <div>
                <h3 className="text-base font-bold text-primary">Generar Enlace de Invitación</h3>
                <p className="text-[11px] text-secondary">Configura el rol y condiciones del link</p>
              </div>
            </div>
            <button
              type="button"
              onClick={() => setShowCreateInviteModal(false)}
              className="p-1.5 rounded-full text-secondary hover:text-primary hover:bg-canvas cursor-pointer"
            >
              <X className="w-4 h-4" />
            </button>
          </div>

          <form onSubmit={handleCreateInvitation} className="mt-5 space-y-4">
            <div>
              <label className="block text-xs font-semibold text-secondary uppercase tracking-wider mb-1.5">
                Rol de Acceso Otorgado
              </label>
              <div className="grid grid-cols-3 gap-2">
                {[
                  { id: 'requester', label: 'Solicitante', desc: 'Radica casos' },
                  { id: 'agent', label: 'Agente', desc: 'Atiende casos' },
                  { id: 'admin', label: 'Admin', desc: 'Control total' },
                ].map((r) => (
                  <button
                    key={r.id}
                    type="button"
                    onClick={() => setInviteRole(r.id as any)}
                    className={`p-2.5 rounded-2xl border text-xs font-bold text-left transition-all cursor-pointer ${
                      inviteRole === r.id
                        ? 'border-rose-500 bg-rose-500/10 text-rose-500 shadow-xs'
                        : 'border-hairline bg-canvas text-secondary hover:text-primary'
                    }`}
                  >
                    {r.label}
                    <span className="block font-normal text-[10px] text-secondary mt-0.5">{r.desc}</span>
                  </button>
                ))}
              </div>
            </div>

            <div>
              <label className="block text-xs font-semibold text-secondary uppercase tracking-wider mb-1.5">
                Etiqueta Descriptiva
              </label>
              <input
                type="text"
                value={inviteLabel}
                onChange={(e) => setInviteLabel(e.target.value)}
                placeholder="ej. Enlace para equipo de Ventas"
                className="craft-input text-xs w-full py-2"
              />
            </div>

            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="block text-xs font-semibold text-secondary uppercase tracking-wider mb-1.5">
                  Límite de Usos
                </label>
                <input
                  type="number"
                  min={1}
                  value={inviteMaxUses ?? ''}
                  onChange={(e) => setInviteMaxUses(e.target.value ? parseInt(e.target.value, 10) : undefined)}
                  placeholder="Sin límite"
                  className="craft-input text-xs w-full py-2"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-secondary uppercase tracking-wider mb-1.5">
                  Días de Expiración
                </label>
                <input
                  type="number"
                  min={1}
                  value={inviteExpiresDays ?? ''}
                  onChange={(e) => setInviteExpiresDays(e.target.value ? parseInt(e.target.value, 10) : undefined)}
                  placeholder="7 días"
                  className="craft-input text-xs w-full py-2"
                />
              </div>
            </div>

            <div className="flex items-center justify-end gap-2.5 pt-4 border-t border-hairline">
              <button
                type="button"
                onClick={() => setShowCreateInviteModal(false)}
                className="craft-btn-secondary text-xs rounded-full"
              >
                Cancelar
              </button>
              <button type="submit" disabled={creatingInvite} className="craft-btn-primary text-xs shadow-sm rounded-full">
                {creatingInvite ? 'Creando...' : 'Crear Enlace'}
              </button>
            </div>
          </form>
        </ModalWrapper>
      )}

      {confirmAction && (
        <ConfirmModal
          title={confirmAction.title}
          description={confirmAction.description}
          loading={confirmLoading}
          onCancel={() => setConfirmAction(null)}
          onConfirm={async () => {
            setConfirmLoading(true);
            try {
              await confirmAction.onConfirm();
              setConfirmAction(null);
            } catch (err: any) {
              showToast(err.message || 'Error al ejecutar acción', 'error');
            } finally {
              setConfirmLoading(false);
            }
          }}
        />
      )}
    </div>
  );
};
