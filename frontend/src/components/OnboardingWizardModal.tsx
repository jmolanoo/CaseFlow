import React, { useState } from 'react';
import { ArrowLeft, ArrowRight, Check, Folder, Key, Plus, Trash2, X } from 'lucide-react';
import { api, AIStatus, Category, HelpDeskDetails, Priority } from '../api';
import { ModalWrapper } from './ModalWrapper';
import { toSlug } from '../utils/format';

interface OnboardingWizardModalProps {
  globalAIStatus?: AIStatus | null;
  onClose: () => void;
  onSuccess: (newDesk: HelpDeskDetails) => void;
}

export const OnboardingWizardModal: React.FC<OnboardingWizardModalProps> = ({
  globalAIStatus,
  onClose,
  onSuccess,
}) => {
  const [step, setStep] = useState<1 | 2 | 3 | 4>(1);
  const [name, setName] = useState('');
  const [slug, setSlug] = useState('');
  const [description, setDescription] = useState('');
  const hasGlobalKey = Boolean(globalAIStatus?.is_connected);
  const [enableAI, setEnableAI] = useState(hasGlobalKey);
  const [useGlobalKey, setUseGlobalKey] = useState(hasGlobalKey);

  const [categories, setCategories] = useState<Category[]>([
    { name: 'Hardware & Equipos', description: 'Fallas físicas y periféricos', color: '#f43f5e', icon: 'Cpu' },
    { name: 'Software & Licencias', description: 'Sistemas operativos y programas', color: '#e11d48', icon: 'Layers' },
    { name: 'Redes & Conectividad', description: 'Acceso a internet y VPN', color: '#fb7185', icon: 'Wifi' },
  ]);
  const [newCatName, setNewCatName] = useState('');

  const [priorities, setPriorities] = useState<Priority[]>([
    { name: 'Baja', level: 1, color: '#71717a', sla_response_hours: 24, sla_resolution_hours: 72 },
    { name: 'Media', level: 2, color: '#a1a1aa', sla_response_hours: 8, sla_resolution_hours: 24 },
    { name: 'Alta', level: 3, color: '#fb7185', sla_response_hours: 4, sla_resolution_hours: 12 },
    { name: 'Crítica', level: 4, color: '#f43f5e', sla_response_hours: 1, sla_resolution_hours: 4 },
  ]);

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleNameChange = (val: string) => {
    setName(val);
    if (step === 1) {
      setSlug(toSlug(val));
    }
  };

  const addCategory = () => {
    if (!newCatName.trim()) return;
    setCategories([...categories, { name: newCatName.trim(), color: '#f43f5e', icon: 'Folder' }]);
    setNewCatName('');
  };

  const removeCategory = (index: number) => {
    setCategories(categories.filter((_, i) => i !== index));
  };

  const updatePrioritySLA = (index: number, field: 'sla_response_hours' | 'sla_resolution_hours', val: number) => {
    const updated = [...priorities];
    updated[index] = { ...updated[index], [field]: Math.max(1, val || 1) };
    setPriorities(updated);
  };

  const handleFinish = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await api.createHelpDeskWizard({
        name: name.trim(),
        slug: slug.trim(),
        description: description.trim() || undefined,
        enable_ai: enableAI,
        use_global_ai_key: enableAI && hasGlobalKey && useGlobalKey,
        categories,
        priorities,
      });

      onSuccess(res);
      onClose();
    } catch (err: any) {
      setError(err.message || 'Error al crear la mesa de ayuda');
    } finally {
      setLoading(false);
    }
  };

  return (
    <ModalWrapper onClose={onClose} maxWidthClass="max-w-xl" className="p-7" ariaLabel="Crear Mesa de Ayuda">
      <div className="flex items-center justify-between pb-4 border-b border-hairline">
        <div>
          <div className="flex items-center gap-2">
            <span className="text-xs font-semibold px-3 py-1 rounded-full bg-surface border border-hairline text-rose-500">
              Paso {step} de 4
            </span>
            <h3 className="text-sm font-bold text-primary">
              {step === 1 && 'Identidad de la Mesa de Ayuda'}
              {step === 2 && 'Catálogo de Categorías de Servicio'}
              {step === 3 && 'Tiempos de Respuesta y Acuerdos de Nivel (SLA)'}
              {step === 4 && 'Confirmación y Despliegue'}
            </h3>
          </div>
          <p className="text-xs text-secondary mt-1">
            Asistente de configuración guiado para poner en marcha tu mesa de soporte.
          </p>
        </div>
        <button
          type="button"
          onClick={onClose}
          className="p-2 rounded-full text-secondary hover:text-primary hover:bg-canvas cursor-pointer transition-all"
          aria-label="Cerrar"
        >
          <X className="w-4 h-4" />
        </button>
      </div>

      {error && (
        <div className="mt-4 p-3 rounded-2xl bg-rose-500/10 border border-rose-500/20 text-rose-500 text-xs">
          {error}
        </div>
      )}

      {step === 1 && (
        <div className="space-y-4 py-4">
          <div>
            <label className="block text-xs font-semibold text-secondary mb-1.5">Nombre de la Mesa</label>
            <input
              type="text"
              required
              value={name}
              onChange={(e) => handleNameChange(e.target.value)}
              placeholder="ej. Soporte Técnico Corporativo"
              className="craft-input w-full"
            />
          </div>

          <div>
            <label className="block text-xs font-semibold text-secondary mb-1.5">Identificador de Acceso (Slug URL)</label>
            <input
              type="text"
              required
              value={slug}
              onChange={(e) => setSlug(toSlug(e.target.value))}
              placeholder="ej. soporte-tecnico-corporativo"
              className="craft-input w-full font-mono"
            />
          </div>

          <div>
            <label className="block text-xs font-semibold text-secondary mb-1.5">Descripción Operativa</label>
            <textarea
              rows={2}
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              placeholder="Alcance de atención, horarios y canales..."
              className="craft-input w-full"
            />
          </div>

          <div className="space-y-2.5 p-3.5 rounded-2xl bg-canvas border border-hairline text-xs">
            <label className="flex items-center gap-2.5 cursor-pointer">
              <input
                type="checkbox"
                checked={enableAI}
                onChange={(e) => {
                  const next = e.target.checked;
                  if (next && !hasGlobalKey) {
                    setError(
                      "No puedes activar la IA al crear la mesa sin configurar primero una API Key Global en 'Mis Mesas de Ayuda'. Puedes crearla en modo manual y conectar una API Key después."
                    );
                    setEnableAI(false);
                    return;
                  }
                  setError(null);
                  setEnableAI(next);
                  setUseGlobalKey(next && hasGlobalKey);
                }}
                className="accent-rose-500 w-4 h-4"
              />
              <div>
                <span className="font-bold text-primary block">Habilitar Asistencia Inteligente BYOK</span>
                <span className="text-[11px] text-secondary">
                  Requiere una API Key real configurada (sin simulaciones).
                </span>
              </div>
            </label>

            {!hasGlobalKey && (
              <p className="text-[11px] text-rose-500 pt-2 border-t border-hairline">
                Sin API Key Global configurada: la mesa iniciará en operación manual hasta que vincules una API Key en su Bóveda BYOK.
              </p>
            )}

            {enableAI && globalAIStatus?.is_connected && (
              <label className="flex items-center gap-2.5 pt-2 border-t border-hairline cursor-pointer">
                <input
                  type="checkbox"
                  checked={useGlobalKey}
                  onChange={(e) => {
                    const next = e.target.checked;
                    setUseGlobalKey(next);
                    if (!next) setEnableAI(false);
                  }}
                  className="accent-rose-500 w-4 h-4"
                />
                <div className="flex items-center gap-1.5">
                  <Key className="w-3.5 h-3.5 text-rose-500 shrink-0" />
                  <span className="text-primary font-semibold">
                    Usar mi API Key Global ({globalAIStatus.provider_label || globalAIStatus.provider} • {globalAIStatus.model_name})
                  </span>
                </div>
              </label>
            )}
          </div>
        </div>
      )}

      {step === 2 && (
        <div className="space-y-4 py-4">
          <div className="flex gap-2">
            <input
              type="text"
              value={newCatName}
              onChange={(e) => setNewCatName(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === 'Enter') {
                  e.preventDefault();
                  addCategory();
                }
              }}
              placeholder="Nueva categoría (ej. Facturación, Cloud)..."
              className="craft-input flex-1"
            />
            <button type="button" onClick={addCategory} className="craft-btn-secondary text-xs rounded-full">
              <Plus className="w-3.5 h-3.5" /> Agregar
            </button>
          </div>

          <div className="space-y-2 max-h-56 overflow-y-auto pr-1">
            {categories.map((cat, idx) => (
              <div
                key={idx}
                className="flex items-center justify-between p-3 rounded-2xl bg-canvas border border-hairline text-xs"
              >
                <div className="flex items-center gap-2.5">
                  <span className="w-3 h-3 rounded-full" style={{ backgroundColor: cat.color }} />
                  <Folder className="w-3.5 h-3.5 text-secondary" />
                  <span className="font-semibold text-primary">{cat.name}</span>
                </div>
                <button
                  type="button"
                  onClick={() => removeCategory(idx)}
                  className="text-secondary hover:text-rose-500 p-1 cursor-pointer"
                  aria-label={`Eliminar ${cat.name}`}
                >
                  <Trash2 className="w-3.5 h-3.5" />
                </button>
              </div>
            ))}
          </div>
        </div>
      )}

      {step === 3 && (
        <div className="space-y-3 py-4">
          <div className="grid grid-cols-12 gap-2 text-[10px] font-bold uppercase tracking-wider text-secondary px-2">
            <div className="col-span-4">Prioridad</div>
            <div className="col-span-4">1.ª Respuesta (h)</div>
            <div className="col-span-4">Resolución (h)</div>
          </div>
          {priorities.map((p, idx) => (
            <div key={p.level} className="grid grid-cols-12 gap-2 items-center p-2.5 rounded-2xl bg-canvas border border-hairline">
              <div className="col-span-4 flex items-center gap-2 text-xs font-bold text-primary">
                <span className="w-2.5 h-2.5 rounded-full" style={{ backgroundColor: p.color }} />
                {p.name}
              </div>
              <div className="col-span-4">
                <input
                  type="number"
                  min={1}
                  value={p.sla_response_hours}
                  onChange={(e) => updatePrioritySLA(idx, 'sla_response_hours', parseInt(e.target.value, 10))}
                  className="craft-input w-full text-xs py-1.5"
                />
              </div>
              <div className="col-span-4">
                <input
                  type="number"
                  min={1}
                  value={p.sla_resolution_hours}
                  onChange={(e) => updatePrioritySLA(idx, 'sla_resolution_hours', parseInt(e.target.value, 10))}
                  className="craft-input w-full text-xs py-1.5"
                />
              </div>
            </div>
          ))}
        </div>
      )}

      {step === 4 && (
        <div className="space-y-4 py-4 text-xs">
          <div className="p-4 rounded-2xl bg-canvas border border-hairline space-y-2">
            <div className="flex justify-between">
              <span className="text-secondary">Nombre:</span>
              <strong className="text-primary">{name}</strong>
            </div>
            <div className="flex justify-between">
              <span className="text-secondary">Slug URL:</span>
              <strong className="font-mono text-rose-500">/{slug}</strong>
            </div>
            <div className="flex justify-between">
              <span className="text-secondary">Categorías configuradas:</span>
              <strong className="text-primary">{categories.length}</strong>
            </div>
            <div className="flex justify-between">
              <span className="text-secondary">Niveles SLA:</span>
              <strong className="text-primary">{priorities.length}</strong>
            </div>
            <div className="flex justify-between">
              <span className="text-secondary">Asistencia IA BYOK:</span>
              <strong className={enableAI ? 'text-rose-500' : 'text-secondary'}>
                {enableAI && globalAIStatus?.is_connected
                  ? `Habilitada (Copia de IA Global: ${globalAIStatus.provider_label || globalAIStatus.provider})`
                  : 'Operación Manual (Sin API Key)'}
              </strong>
            </div>
          </div>
        </div>
      )}

      <div className="flex items-center justify-between pt-4 border-t border-hairline">
        {step > 1 ? (
          <button
            type="button"
            onClick={() => setStep((step - 1) as 1 | 2 | 3 | 4)}
            className="craft-btn-secondary text-xs rounded-full"
          >
            <ArrowLeft className="w-3.5 h-3.5" /> Anterior
          </button>
        ) : (
          <div />
        )}

        {step < 4 ? (
          <button
            type="button"
            disabled={step === 1 && (name.trim().length < 3 || slug.trim().length < 3)}
            onClick={() => setStep((step + 1) as 1 | 2 | 3 | 4)}
            className="craft-btn-primary text-xs rounded-full disabled:opacity-50"
          >
            Siguiente <ArrowRight className="w-3.5 h-3.5" />
          </button>
        ) : (
          <button
            type="button"
            disabled={loading}
            onClick={handleFinish}
            className="craft-btn-primary text-xs rounded-full"
          >
            <Check className="w-3.5 h-3.5" />
            {loading ? 'Desplegando...' : 'Desplegar Mesa de Ayuda'}
          </button>
        )}
      </div>
    </ModalWrapper>
  );
};
