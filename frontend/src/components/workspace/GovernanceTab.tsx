import React, { useState } from 'react';
import { AlertCircle, ShieldCheck } from 'lucide-react';
import { api, AIFeatureToggle } from '../../api';
import { useToast } from '../ToastContext';

interface GovernanceTabProps {
  slug: string;
  isAIActive: boolean;
  toggles: AIFeatureToggle[];
  onUpdated: (updated: AIFeatureToggle[]) => void;
}

export const GovernanceTab: React.FC<GovernanceTabProps> = ({ slug, isAIActive, toggles, onUpdated }) => {
  const { showToast } = useToast();
  const [updatingKey, setUpdatingKey] = useState<string | null>(null);

  const handleUpdate = async (
    featureName: string,
    patch: {
      is_enabled?: boolean;
      role_requester?: boolean;
      role_agent?: boolean;
      role_admin?: boolean;
    }
  ) => {
    setUpdatingKey(featureName);
    try {
      const updated = await api.updateAIToggles(slug, [{ feature_name: featureName, ...patch }]);
      onUpdated(updated);
      showToast('Política de gobernanza actualizada', 'success');
    } catch (err: any) {
      showToast(err.message || 'Error al actualizar gobernanza de IA', 'error');
    } finally {
      setUpdatingKey(null);
    }
  };

  return (
    <div className="space-y-6 animate-in fade-in duration-200">
      <div className="rounded-3xl border border-hairline bg-surface p-7 space-y-6 shadow-sm">
        <div className="pb-4 border-b border-hairline">
          <h2 className="text-base font-bold text-primary flex items-center gap-2">
            <ShieldCheck className="w-5 h-5 text-rose-500" />
            Matriz de Gobernanza RBAC de Inteligencia Artificial
          </h2>
          <p className="text-xs text-secondary mt-0.5">
            Controla de forma granular qué capacidades de IA están habilitadas globalmente y por cada rol institucional.
          </p>
        </div>

        {!isAIActive && (
          <div className="p-4 rounded-2xl bg-rose-500/10 border border-rose-500/25 flex items-start gap-2.5 text-xs">
            <AlertCircle className="w-4 h-4 text-rose-500 shrink-0 mt-0.5" />
            <span className="text-secondary">
              <strong className="text-primary">API Key no configurada:</strong> los módulos de IA no pueden ejecutarse ni activarse hasta vincular una API Key real en la Bóveda BYOK de esta mesa.
            </span>
          </div>
        )}

        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="border-b border-hairline text-[10px] uppercase tracking-wider text-secondary">
              <tr>
                <th className="py-3 pr-4">Módulo de IA</th>
                <th className="py-3 px-3 text-center">Solicitante</th>
                <th className="py-3 px-3 text-center">Agente</th>
                <th className="py-3 px-3 text-center">Admin</th>
                <th className="py-3 pl-3 text-right">Estado Global</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-hairline">
              {toggles.map((tog) => {
                const busy = updatingKey === tog.feature_name;
                return (
                  <tr key={tog.feature_name} className="hover:bg-canvas/40 transition-colors">
                    <td className="py-4 pr-4">
                      <span className="font-bold text-xs text-primary block">{tog.feature_label}</span>
                      <span className="text-[11px] text-secondary block mt-0.5">{tog.description}</span>
                    </td>

                    <td className="py-4 px-3 text-center">
                      <input
                        type="checkbox"
                        disabled={busy}
                        checked={tog.role_requester}
                        onChange={() => handleUpdate(tog.feature_name, { role_requester: !tog.role_requester })}
                        className="accent-rose-500 w-4 h-4 cursor-pointer"
                        aria-label={`${tog.feature_label} para solicitante`}
                      />
                    </td>

                    <td className="py-4 px-3 text-center">
                      <input
                        type="checkbox"
                        disabled={busy}
                        checked={tog.role_agent}
                        onChange={() => handleUpdate(tog.feature_name, { role_agent: !tog.role_agent })}
                        className="accent-rose-500 w-4 h-4 cursor-pointer"
                        aria-label={`${tog.feature_label} para agente`}
                      />
                    </td>

                    <td className="py-4 px-3 text-center">
                      <input
                        type="checkbox"
                        disabled={busy}
                        checked={tog.role_admin}
                        onChange={() => handleUpdate(tog.feature_name, { role_admin: !tog.role_admin })}
                        className="accent-rose-500 w-4 h-4 cursor-pointer"
                        aria-label={`${tog.feature_label} para admin`}
                      />
                    </td>

                    <td className="py-4 pl-3 text-right">
                      <button
                        type="button"
                        disabled={busy}
                        onClick={() => handleUpdate(tog.feature_name, { is_enabled: !tog.is_enabled })}
                        className={`inline-flex w-11 h-6 items-center rounded-full p-1 cursor-pointer transition-colors duration-200 ${
                          tog.is_enabled ? 'bg-rose-500' : 'bg-canvas border border-hairline'
                        }`}
                        aria-label={`Activar ${tog.feature_label}`}
                      >
                        <div
                          className={`bg-white w-4 h-4 rounded-full shadow-md transform transition-transform duration-200 ${
                            tog.is_enabled ? 'translate-x-5' : 'translate-x-0'
                          }`}
                        />
                      </button>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
