import React, { useState } from 'react';
import { Folder, Plus, Save, Settings, ShieldAlert, Trash2 } from 'lucide-react';
import { api, HelpDeskDetails } from '../../api';
import { ConfirmModal } from '../ConfirmModal';
import { useToast } from '../ToastContext';

interface DeskSettingsTabProps {
  desk: HelpDeskDetails;
  onRefresh: () => void;
  onDeleted: () => void;
}

export const DeskSettingsTab: React.FC<DeskSettingsTabProps> = ({ desk, onRefresh, onDeleted }) => {
  const { showToast } = useToast();

  // Desk Info
  const [name, setName] = useState(desk.name);
  const [description, setDescription] = useState(desk.description || '');
  const [savingDesk, setSavingDesk] = useState(false);

  // New Category
  const [catName, setCatName] = useState('');
  const [catDesc, setCatDesc] = useState('');
  const [catColor, setCatColor] = useState('#f43f5e');
  const [addingCat, setAddingCat] = useState(false);

  // New Priority
  const [prioName, setPrioName] = useState('');
  const [prioLevel, setPrioLevel] = useState(2);
  const [prioColor, setPrioColor] = useState('#f43f5e');
  const [prioResp, setPrioResp] = useState(8);
  const [prioRes, setPrioRes] = useState(24);
  const [addingPrio, setAddingPrio] = useState(false);

  const [confirmDeleteDesk, setConfirmDeleteDesk] = useState(false);

  const handleSaveDesk = async (e: React.FormEvent) => {
    e.preventDefault();
    setSavingDesk(true);
    try {
      await api.updateDesk(desk.slug, { name: name.trim(), description: description.trim() });
      showToast('Configuración de mesa actualizada', 'success');
      onRefresh();
    } catch (err: any) {
      showToast(err.message || 'Error al actualizar mesa', 'error');
    } finally {
      setSavingDesk(false);
    }
  };

  const handleAddCategory = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!catName.trim()) return;
    setAddingCat(true);
    try {
      await api.createCategory(desk.slug, {
        name: catName.trim(),
        description: catDesc.trim() || undefined,
        color: catColor,
        icon: 'Folder',
      });
      setCatName('');
      setCatDesc('');
      showToast('Categoría añadida', 'success');
      onRefresh();
    } catch (err: any) {
      showToast(err.message || 'Error al crear categoría', 'error');
    } finally {
      setAddingCat(false);
    }
  };

  const handleDeleteCategory = async (catId: number) => {
    try {
      await api.deleteCategory(desk.slug, catId);
      showToast('Categoría eliminada', 'info');
      onRefresh();
    } catch (err: any) {
      showToast(err.message || 'Error al eliminar categoría', 'error');
    }
  };

  const handleAddPriority = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!prioName.trim()) return;
    setAddingPrio(true);
    try {
      await api.createPriority(desk.slug, {
        name: prioName.trim(),
        level: prioLevel,
        color: prioColor,
        sla_response_hours: prioResp,
        sla_resolution_hours: prioRes,
      });
      setPrioName('');
      showToast('Prioridad SLA añadida', 'success');
      onRefresh();
    } catch (err: any) {
      showToast(err.message || 'Error al crear prioridad', 'error');
    } finally {
      setAddingPrio(false);
    }
  };

  const handleDeletePriority = async (prioId: number) => {
    try {
      await api.deletePriority(desk.slug, prioId);
      showToast('Prioridad eliminada', 'info');
      onRefresh();
    } catch (err: any) {
      showToast(err.message || 'Error al eliminar prioridad', 'error');
    }
  };

  return (
    <div className="space-y-6 animate-in fade-in duration-200">
      {/* General Settings */}
      <form onSubmit={handleSaveDesk} className="rounded-3xl border border-hairline bg-surface p-7 space-y-4 shadow-sm">
        <div className="flex items-center gap-2 pb-3 border-b border-hairline">
          <Settings className="w-5 h-5 text-rose-500" />
          <h2 className="text-base font-bold text-primary">Configuración General de la Mesa</h2>
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div>
            <label className="block text-xs font-semibold text-secondary mb-1.5">Nombre de la Mesa</label>
            <input
              type="text"
              required
              value={name}
              onChange={(e) => setName(e.target.value)}
              className="craft-input w-full text-xs"
            />
          </div>
          <div>
            <label className="block text-xs font-semibold text-secondary mb-1.5">Slug (Solo lectura)</label>
            <input
              type="text"
              disabled
              value={`/${desk.slug}`}
              className="craft-input w-full text-xs font-mono opacity-60"
            />
          </div>
        </div>
        <div>
          <label className="block text-xs font-semibold text-secondary mb-1.5">Descripción</label>
          <textarea
            rows={2}
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            className="craft-input w-full text-xs"
          />
        </div>
        <div className="flex justify-end">
          <button type="submit" disabled={savingDesk} className="craft-btn-primary text-xs rounded-full">
            <Save className="w-3.5 h-3.5" />
            {savingDesk ? 'Guardando...' : 'Guardar Cambios'}
          </button>
        </div>
      </form>

      {/* Categories CRUD */}
      <div className="rounded-3xl border border-hairline bg-surface p-7 space-y-4 shadow-sm">
        <h3 className="text-sm font-bold text-primary flex items-center gap-2 pb-3 border-b border-hairline">
          <Folder className="w-4 h-4 text-rose-500" />
          Catálogo de Categorías ({desk.categories.length})
        </h3>

        <form onSubmit={handleAddCategory} className="grid grid-cols-1 sm:grid-cols-12 gap-2.5 items-end">
          <div className="sm:col-span-4">
            <label className="block text-[11px] font-semibold text-secondary mb-1">Nombre</label>
            <input
              type="text"
              required
              value={catName}
              onChange={(e) => setCatName(e.target.value)}
              placeholder="Ej. Base de Datos"
              className="craft-input w-full text-xs"
            />
          </div>
          <div className="sm:col-span-5">
            <label className="block text-[11px] font-semibold text-secondary mb-1">Descripción</label>
            <input
              type="text"
              value={catDesc}
              onChange={(e) => setCatDesc(e.target.value)}
              placeholder="Alcance opcional..."
              className="craft-input w-full text-xs"
            />
          </div>
          <div className="sm:col-span-1">
            <label className="block text-[11px] font-semibold text-secondary mb-1">Color</label>
            <input
              type="color"
              value={catColor}
              onChange={(e) => setCatColor(e.target.value)}
              className="w-full h-9 rounded-xl border border-hairline bg-canvas cursor-pointer p-1"
            />
          </div>
          <div className="sm:col-span-2">
            <button type="submit" disabled={addingCat} className="craft-btn-secondary w-full text-xs rounded-full">
              <Plus className="w-3.5 h-3.5" /> Agregar
            </button>
          </div>
        </form>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-3 pt-2">
          {desk.categories.map((c) => (
            <div key={c.id} className="p-3.5 rounded-2xl bg-canvas border border-hairline flex items-center justify-between gap-2 text-xs">
              <div className="flex items-center gap-2.5 min-w-0">
                <span className="w-3 h-3 rounded-full shrink-0" style={{ backgroundColor: c.color }} />
                <div className="min-w-0">
                  <strong className="text-primary block truncate">{c.name}</strong>
                  {c.description && <span className="text-[11px] text-secondary block truncate">{c.description}</span>}
                </div>
              </div>
              {c.id && (
                <button
                  type="button"
                  onClick={() => handleDeleteCategory(c.id!)}
                  className="p-1.5 rounded-full text-secondary hover:text-rose-500 cursor-pointer shrink-0"
                  title="Eliminar categoría"
                >
                  <Trash2 className="w-3.5 h-3.5" />
                </button>
              )}
            </div>
          ))}
        </div>
      </div>

      {/* Priorities CRUD */}
      <div className="rounded-3xl border border-hairline bg-surface p-7 space-y-4 shadow-sm">
        <h3 className="text-sm font-bold text-primary pb-3 border-b border-hairline">
          Niveles de Prioridad y Acuerdos SLA ({desk.priorities.length})
        </h3>

        <form onSubmit={handleAddPriority} className="grid grid-cols-2 sm:grid-cols-12 gap-2.5 items-end">
          <div className="col-span-2 sm:col-span-4">
            <label className="block text-[11px] font-semibold text-secondary mb-1">Nombre</label>
            <input
              type="text"
              required
              value={prioName}
              onChange={(e) => setPrioName(e.target.value)}
              placeholder="Ej. Urgente"
              className="craft-input w-full text-xs"
            />
          </div>
          <div className="sm:col-span-2">
            <label className="block text-[11px] font-semibold text-secondary mb-1">Nivel (1-4)</label>
            <input
              type="number"
              min={1}
              max={4}
              value={prioLevel}
              onChange={(e) => setPrioLevel(parseInt(e.target.value, 10) || 1)}
              className="craft-input w-full text-xs"
            />
          </div>
          <div className="sm:col-span-2">
            <label className="block text-[11px] font-semibold text-secondary mb-1">Resp. (h)</label>
            <input
              type="number"
              min={1}
              value={prioResp}
              onChange={(e) => setPrioResp(parseInt(e.target.value, 10) || 1)}
              className="craft-input w-full text-xs"
            />
          </div>
          <div className="sm:col-span-2">
            <label className="block text-[11px] font-semibold text-secondary mb-1">Res. (h)</label>
            <input
              type="number"
              min={1}
              value={prioRes}
              onChange={(e) => setPrioRes(parseInt(e.target.value, 10) || 1)}
              className="craft-input w-full text-xs"
            />
          </div>
          <div className="col-span-2 sm:col-span-2 flex gap-2 items-center">
            <input
              type="color"
              value={prioColor}
              onChange={(e) => setPrioColor(e.target.value)}
              className="w-10 h-9 rounded-xl border border-hairline bg-canvas cursor-pointer p-1 shrink-0"
            />
            <button type="submit" disabled={addingPrio} className="craft-btn-secondary flex-1 text-xs rounded-full">
              <Plus className="w-3.5 h-3.5" />
            </button>
          </div>
        </form>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-3 pt-2">
          {desk.priorities.map((p) => (
            <div key={p.id} className="p-3.5 rounded-2xl bg-canvas border border-hairline flex items-center justify-between gap-2 text-xs">
              <div className="flex items-center gap-2.5">
                <span className="w-3 h-3 rounded-full" style={{ backgroundColor: p.color }} />
                <div>
                  <strong className="text-primary">
                    {p.name} (Nivel {p.level})
                  </strong>
                  <span className="text-[11px] text-secondary block">
                    1.ª Respuesta: {p.sla_response_hours}h • Resolución: {p.sla_resolution_hours}h
                  </span>
                </div>
              </div>
              {p.id && (
                <button
                  type="button"
                  onClick={() => handleDeletePriority(p.id!)}
                  className="p-1.5 rounded-full text-secondary hover:text-rose-500 cursor-pointer"
                  title="Eliminar prioridad"
                >
                  <Trash2 className="w-3.5 h-3.5" />
                </button>
              )}
            </div>
          ))}
        </div>
      </div>

      {/* Danger Zone */}
      {desk.is_owner && (
        <div className="rounded-3xl border border-rose-500/30 bg-rose-500/5 p-6 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div className="flex items-start gap-3">
            <ShieldAlert className="w-5 h-5 text-rose-500 shrink-0 mt-0.5" />
            <div>
              <h3 className="text-sm font-bold text-rose-500">Zona de Peligro</h3>
              <p className="text-xs text-secondary mt-0.5">
                Eliminar esta mesa borrará todos sus tickets, adjuntos, miembros y memoria organizacional de forma irreversible.
              </p>
            </div>
          </div>
          <button
            type="button"
            onClick={() => setConfirmDeleteDesk(true)}
            className="craft-btn-primary text-xs rounded-full shrink-0"
          >
            Eliminar Mesa
          </button>
        </div>
      )}

      {confirmDeleteDesk && (
        <ConfirmModal
          title="Eliminar Mesa de Ayuda"
          description={`Esta acción eliminará permanentemente '${desk.name}' (/${desk.slug}) junto con todos sus tickets e historial. ¿Deseas continuar?`}
          confirmLabel="Sí, eliminar mesa"
          onCancel={() => setConfirmDeleteDesk(false)}
          onConfirm={async () => {
            await api.deleteDesk(desk.slug);
            setConfirmDeleteDesk(false);
            showToast('Mesa de ayuda eliminada', 'info');
            onDeleted();
          }}
        />
      )}
    </div>
  );
};
