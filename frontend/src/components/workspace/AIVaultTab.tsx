import React, { useEffect, useState } from 'react';
import { AlertCircle, Key, Power, Sparkles } from 'lucide-react';
import { api, AIStatus, HelpDeskDetails } from '../../api';
import { UniversalBYOKPanel } from '../UniversalBYOKPanel';
import { useToast } from '../ToastContext';

interface AIVaultTabProps {
  slug: string;
  desk: HelpDeskDetails;
  deskAIStatus: AIStatus | null;
  onRefresh: () => void;
}

export const AIVaultTab: React.FC<AIVaultTabProps> = ({
  slug,
  desk,
  deskAIStatus,
  onRefresh,
}) => {
  const { showToast } = useToast();
  const [globalAIStatus, setGlobalAIStatus] = useState<AIStatus | null>(null);
  const [cloningGlobal, setCloningGlobal] = useState(false);
  const [togglingMaster, setTogglingMaster] = useState(false);

  useEffect(() => {
    api.getAIStatus().then(setGlobalAIStatus).catch(() => {});
  }, []);

  const handleUseGlobalKey = async () => {
    setCloningGlobal(true);
    try {
      const res = await api.useGlobalAIKey(slug);
      showToast(res.message, 'success');
      onRefresh();
    } catch (err: any) {
      showToast(err.message || 'No se pudo aplicar tu API Key Global', 'error');
    } finally {
      setCloningGlobal(false);
    }
  };

  const handleToggleMasterAI = async () => {
    if (!desk.is_ai_enabled && !deskAIStatus?.is_connected) {
      showToast('Debes configurar una API Key válida en esta bóveda antes de activar la IA en la mesa.', 'error');
      return;
    }
    setTogglingMaster(true);
    try {
      await api.toggleDeskAI(slug);
      showToast(
        desk.is_ai_enabled ? 'Asistencia de IA pausada en la mesa' : 'Asistencia de IA habilitada en la mesa',
        'info'
      );
      onRefresh();
    } catch (err: any) {
      showToast(err.message || 'Error al cambiar estado maestro de IA', 'error');
    } finally {
      setTogglingMaster(false);
    }
  };

  return (
    <div className="space-y-6 animate-in fade-in duration-200">
      <div className="rounded-3xl border border-hairline bg-surface p-7 space-y-6 shadow-sm">
        <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-4 pb-4 border-b border-hairline">
          <div className="space-y-1">
            <div className="flex items-center gap-2">
              <Key className="w-5 h-5 text-rose-500" />
              <h2 className="text-base font-bold text-primary">Bóveda Criptográfica BYOK de la Mesa</h2>
            </div>
            <p className="text-xs text-secondary">
              Configura una API Key exclusiva para esta mesa o reutiliza tu API Key Global de forma independiente.
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            <button
              type="button"
              disabled={togglingMaster}
              onClick={handleToggleMasterAI}
              className="craft-btn-secondary text-xs rounded-full py-1.5 px-3.5"
            >
              <Power className={`w-3.5 h-3.5 ${desk.is_ai_enabled ? 'text-rose-500' : 'text-secondary'}`} />
              {desk.is_ai_enabled ? 'IA Mesa: Encendida' : 'IA Mesa: Apagada'}
            </button>

            <span
              className={`px-3 py-1.5 rounded-full text-xs font-bold border ${
                deskAIStatus?.is_connected
                  ? 'text-rose-500 border-rose-500/25 bg-rose-500/10'
                  : 'text-secondary border-hairline bg-canvas'
              }`}
            >
              {deskAIStatus?.is_connected
                ? `Conectada • ${deskAIStatus.provider_label || deskAIStatus.provider?.toUpperCase()} (${deskAIStatus.model_name})`
                : 'Bóveda Sin Configurar'}
            </span>
          </div>
        </div>

        {/* Strict BYOK notice when no key is configured */}
        {!deskAIStatus?.is_connected && (
          <div className="p-4 rounded-2xl bg-rose-500/10 border border-rose-500/25 flex items-start gap-2.5 text-xs">
            <AlertCircle className="w-4 h-4 text-rose-500 shrink-0 mt-0.5" />
            <div className="space-y-0.5">
              <span className="font-bold text-primary block">IA bloqueada hasta configurar API Key real</span>
              <span className="text-secondary block">
                Todas las funciones de asistencia (radicación, copiloto, diagnóstico, resumen y síntesis) están deshabilitadas porque no existe una API Key conectada y verificada para esta mesa.
              </span>
            </div>
          </div>
        )}

        {/* One-Click Clone Global Key Banner */}
        {globalAIStatus?.is_connected && (
          <div className="p-4 rounded-2xl bg-canvas border border-hairline flex flex-col sm:flex-row sm:items-center justify-between gap-3">
            <div className="space-y-0.5 text-xs">
              <span className="font-bold text-primary flex items-center gap-1.5">
                <Sparkles className="w-3.5 h-3.5 text-rose-500" />
                API Key Global Disponible
              </span>
              <span className="text-secondary block">
                Actualmente configurada: <strong className="text-primary">{globalAIStatus.provider_label || globalAIStatus.provider}</strong> •{' '}
                <span className="font-mono text-rose-500">{globalAIStatus.model_name}</span>
              </span>
            </div>
            <button
              type="button"
              disabled={cloningGlobal}
              onClick={handleUseGlobalKey}
              className="craft-btn-secondary text-xs rounded-full shrink-0"
            >
              <Key className="w-3.5 h-3.5 text-rose-500" />
              {cloningGlobal ? 'Aplicando...' : 'Usar mi API Key Global'}
            </button>
          </div>
        )}

        <UniversalBYOKPanel
          deskSlug={slug}
          currentStatus={deskAIStatus}
          onUpdated={onRefresh}
        />
      </div>
    </div>
  );
};
