import React, { useEffect, useState } from 'react';
import {
  AlertCircle,
  CheckCircle2,
  Eye,
  EyeOff,
  Globe,
  Key,
  RefreshCw,
  Search,
  Sparkles,
} from 'lucide-react';
import { api, AIStatus, ModelOption } from '../api';
import { ConfirmModal } from './ConfirmModal';
import { useToast } from './ToastContext';

interface UniversalBYOKPanelProps {
  deskSlug?: string;
  currentStatus: AIStatus | null;
  onUpdated: () => void;
}

export const UniversalBYOKPanel: React.FC<UniversalBYOKPanelProps> = ({
  deskSlug,
  currentStatus,
  onUpdated,
}) => {
  const { showToast } = useToast();

  const [apiKey, setApiKey] = useState('');
  const [showKey, setShowKey] = useState(false);
  const [showAdvanced, setShowAdvanced] = useState(false);
  const [baseUrl, setBaseUrl] = useState(currentStatus?.base_url || '');

  const [detectedProvider, setDetectedProvider] = useState<string>(currentStatus?.provider || 'auto');
  const [detectedLabel, setDetectedLabel] = useState<string>(currentStatus?.provider_label || '');
  const [models, setModels] = useState<ModelOption[]>(currentStatus?.available_models || []);
  const [selectedModel, setSelectedModel] = useState<string>(currentStatus?.model_name || '');
  const [modelSearch, setModelSearch] = useState('');

  const [discovering, setDiscovering] = useState(false);
  const [saving, setSaving] = useState(false);
  const [refreshingModels, setRefreshingModels] = useState(false);
  const [confirmDisconnect, setConfirmDisconnect] = useState(false);
  const [statusMsg, setStatusMsg] = useState<{ type: 'success' | 'error'; text: string } | null>(null);

  useEffect(() => {
    if (currentStatus?.is_connected) {
      setDetectedProvider(currentStatus.provider || 'auto');
      setDetectedLabel(currentStatus.provider_label || currentStatus.provider || '');
      if (currentStatus.model_name) setSelectedModel(currentStatus.model_name);
      if (currentStatus.available_models?.length) setModels(currentStatus.available_models);
      if (currentStatus.base_url) setBaseUrl(currentStatus.base_url);
    }
  }, [currentStatus]);

  const handleDiscover = async () => {
    if (!apiKey.trim()) return;
    setDiscovering(true);
    setStatusMsg(null);
    try {
      const res = await api.discoverAIKey(apiKey.trim(), 'auto', baseUrl.trim() || undefined);
      setDetectedProvider(res.provider);
      setDetectedLabel(res.provider_label || res.provider.toUpperCase());
      setModels(res.models || []);
      setSelectedModel(res.model_name || res.models?.[0]?.id || '');
      setStatusMsg({
        type: 'success',
        text: `${res.message} (${res.latency_ms} ms)`,
      });
      showToast(`Proveedor detectado: ${res.provider_label || res.provider}`, 'success');
    } catch (err: any) {
      setStatusMsg({ type: 'error', text: err.message || 'No se pudo validar la API Key' });
      showToast(err.message || 'No se pudo validar la API Key', 'error');
    } finally {
      setDiscovering(false);
    }
  };

  const handleConnect = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!apiKey.trim()) return;
    setSaving(true);
    setStatusMsg(null);
    try {
      const res = deskSlug
        ? await api.connectDeskAIKey(
            deskSlug,
            detectedProvider || 'auto',
            apiKey.trim(),
            selectedModel || undefined,
            baseUrl.trim() || undefined
          )
        : await api.connectAIKey(
            detectedProvider || 'auto',
            apiKey.trim(),
            selectedModel || undefined,
            baseUrl.trim() || undefined
          );
      setDetectedProvider(res.provider);
      setDetectedLabel(res.provider_label || res.provider);
      if (res.models?.length) setModels(res.models);
      setSelectedModel(res.model_name);
      setApiKey('');
      setStatusMsg({ type: 'success', text: `${res.message} • Modelo: ${res.model_name}` });
      showToast('API Key cifrada y vinculada exitosamente', 'success');
      onUpdated();
    } catch (err: any) {
      setStatusMsg({ type: 'error', text: err.message || 'Error al vincular la API Key' });
      showToast(err.message || 'Error al vincular la API Key', 'error');
    } finally {
      setSaving(false);
    }
  };

  const handleRefreshLiveModels = async () => {
    setRefreshingModels(true);
    try {
      const liveModels = await api.getVaultLiveModels(deskSlug);
      setModels(liveModels);
      if (liveModels.length > 0 && !liveModels.some((m) => m.id === selectedModel)) {
        setSelectedModel(liveModels[0].id);
      }
      showToast(`${liveModels.length} modelos actualizados desde tu API Key`, 'success');
    } catch (err: any) {
      showToast(err.message || 'No se pudieron consultar los modelos en vivo', 'error');
    } finally {
      setRefreshingModels(false);
    }
  };

  const handleSwitchSavedModel = async (newModelId: string) => {
    setSelectedModel(newModelId);
    if (!currentStatus?.is_connected || apiKey.trim()) return;
    try {
      await api.updateVaultModel(newModelId, deskSlug);
      showToast(`Modelo activo actualizado a ${newModelId}`, 'success');
      onUpdated();
    } catch (err: any) {
      showToast(err.message || 'No se pudo actualizar el modelo', 'error');
    }
  };

  const filteredModels = models.filter(
    (m) =>
      m.id.toLowerCase().includes(modelSearch.toLowerCase()) ||
      m.name.toLowerCase().includes(modelSearch.toLowerCase())
  );

  return (
    <div className="space-y-5">
      {/* Active status summary */}
      {currentStatus?.is_connected && (
        <div className="p-4 rounded-2xl bg-canvas border border-rose-500/30 space-y-3">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div className="flex items-center gap-2 text-xs">
              <CheckCircle2 className="w-4 h-4 text-rose-500 shrink-0" />
              <span className="font-bold text-primary">
                {currentStatus.provider_label || currentStatus.provider?.toUpperCase()}
              </span>
              <span className="font-mono text-[11px] px-2.5 py-0.5 rounded-full bg-surface border border-hairline text-rose-500">
                {currentStatus.model_name}
              </span>
            </div>

            <div className="flex items-center gap-2">
              <button
                type="button"
                disabled={refreshingModels}
                onClick={handleRefreshLiveModels}
                className="craft-btn-secondary text-[11px] py-1 px-3 rounded-full"
              >
                <RefreshCw className={`w-3 h-3 ${refreshingModels ? 'animate-spin' : ''}`} />
                {refreshingModels ? 'Cargando...' : 'Cargar Modelos en Vivo'}
              </button>
              <button
                type="button"
                onClick={() => setConfirmDisconnect(true)}
                className="craft-btn-secondary text-[11px] py-1 px-3 rounded-full"
              >
                Desvincular
              </button>
            </div>
          </div>

          {models.length > 0 && (
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 pt-2 border-t border-hairline">
              <div className="relative">
                <Search className="w-3.5 h-3.5 text-secondary absolute left-3 top-1/2 -translate-y-1/2 pointer-events-none" />
                <input
                  type="text"
                  value={modelSearch}
                  onChange={(e) => setModelSearch(e.target.value)}
                  placeholder="Filtrar modelos disponibles..."
                  className="craft-input craft-input-with-icon w-full text-xs py-1.5"
                />
              </div>
              <select
                value={selectedModel}
                onChange={(e) => handleSwitchSavedModel(e.target.value)}
                className="craft-input w-full text-xs py-1.5 cursor-pointer"
                aria-label="Cambiar modelo activo"
              >
                {filteredModels.map((m) => (
                  <option key={m.id} value={m.id}>
                    {m.name} ({m.id})
                  </option>
                ))}
              </select>
            </div>
          )}
        </div>
      )}

      {/* Universal API Key Input Form */}
      <form onSubmit={handleConnect} className="space-y-4">
        <div>
          <div className="flex items-center justify-between mb-1.5">
            <label className="text-xs font-semibold text-secondary uppercase tracking-wider flex items-center gap-1.5">
              <Key className="w-3.5 h-3.5 text-rose-500" />
              API Key Universal (Cualquier Proveedor)
            </label>
            {detectedLabel && (
              <span className="text-[11px] font-bold text-rose-500 px-2.5 py-0.5 rounded-full bg-rose-500/10 border border-rose-500/25">
                {detectedLabel}
              </span>
            )}
          </div>

          <div className="flex flex-col sm:flex-row gap-2">
            <div className="relative flex-1">
              <input
                type={showKey ? 'text' : 'password'}
                required={!currentStatus?.is_connected}
                value={apiKey}
                onChange={(e) => {
                  setApiKey(e.target.value);
                  if (!e.target.value.trim()) {
                    setDetectedProvider('auto');
                    setDetectedLabel('');
                  }
                }}
                placeholder="Pega cualquier API Key (OpenAI, Gemini, Claude, OpenRouter, Groq, DeepSeek, xAI, Mistral, HF...)"
                className="craft-input w-full pr-10 text-xs font-mono"
              />
              <button
                type="button"
                onClick={() => setShowKey(!showKey)}
                className="absolute right-3 top-1/2 -translate-y-1/2 text-secondary hover:text-primary cursor-pointer"
                aria-label="Mostrar u ocultar clave"
              >
                {showKey ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
              </button>
            </div>

            <button
              type="button"
              disabled={discovering || !apiKey.trim()}
              onClick={handleDiscover}
              className="craft-btn-secondary text-xs rounded-full shrink-0 disabled:opacity-50"
            >
              <Sparkles className="w-3.5 h-3.5 text-rose-500" />
              {discovering ? 'Detectando...' : 'Detectar y Listar Modelos'}
            </button>
          </div>
        </div>

        {/* Optional Custom Endpoint */}
        <div>
          <button
            type="button"
            onClick={() => setShowAdvanced(!showAdvanced)}
            className="text-[11px] font-semibold text-secondary hover:text-primary flex items-center gap-1.5 cursor-pointer"
          >
            <Globe className="w-3.5 h-3.5 text-rose-500" />
            {showAdvanced ? 'Ocultar Endpoint Personalizado' : 'Usar Endpoint Personalizado (Ollama, Azure, Proxy OpenAI-Compatible)'}
          </button>

          {showAdvanced && (
            <input
              type="url"
              value={baseUrl}
              onChange={(e) => setBaseUrl(e.target.value)}
              placeholder="https://mi-servidor-llm.com/v1"
              className="craft-input w-full text-xs font-mono mt-2"
            />
          )}
        </div>

        {/* Discovered Models Selector when entering a new key */}
        {apiKey.trim() && models.length > 0 && (
          <div className="p-4 rounded-2xl bg-canvas border border-hairline space-y-2.5">
            <div className="flex items-center justify-between text-xs">
              <span className="font-bold text-primary">
                Modelos disponibles para esta API Key ({models.length})
              </span>
              <input
                type="text"
                value={modelSearch}
                onChange={(e) => setModelSearch(e.target.value)}
                placeholder="Buscar modelo..."
                className="craft-input py-1 px-3 text-[11px] rounded-full max-w-[180px]"
              />
            </div>

            <select
              value={selectedModel}
              onChange={(e) => setSelectedModel(e.target.value)}
              className="craft-input w-full text-xs cursor-pointer"
            >
              {filteredModels.map((m) => (
                <option key={m.id} value={m.id}>
                  {m.name} ({m.id})
                </option>
              ))}
            </select>
          </div>
        )}

        {statusMsg && (
          <div
            className={`p-3.5 rounded-2xl text-xs flex items-center gap-2 border ${
              statusMsg.type === 'success'
                ? 'border-rose-500/30 bg-rose-500/10 text-primary'
                : 'border-rose-500/40 bg-rose-500/10 text-rose-500'
            }`}
          >
            {statusMsg.type === 'success' ? (
              <CheckCircle2 className="w-4 h-4 text-rose-500 shrink-0" />
            ) : (
              <AlertCircle className="w-4 h-4 text-rose-500 shrink-0" />
            )}
            <span>{statusMsg.text}</span>
          </div>
        )}

        <div className="flex justify-end pt-2">
          <button
            type="submit"
            disabled={saving || !apiKey.trim()}
            className="craft-btn-primary text-xs rounded-full shadow-md disabled:opacity-50"
          >
            {saving ? 'Cifrando y Vinculando...' : 'Cifrar y Guardar API Key'}
          </button>
        </div>
      </form>

      {confirmDisconnect && (
        <ConfirmModal
          title="Desvincular API Key"
          description={
            deskSlug
              ? '¿Deseas desvincular la API Key configurada en esta mesa de ayuda?'
              : '¿Deseas desvincular tu API Key Global? Las mesas que ya tengan su propia copia seguirán funcionando independientemente.'
          }
          confirmLabel="Desvincular"
          onCancel={() => setConfirmDisconnect(false)}
          onConfirm={async () => {
            if (deskSlug) {
              await api.disconnectDeskAI(deskSlug);
            } else {
              await api.disconnectAI();
            }
            setConfirmDisconnect(false);
            setModels([]);
            setSelectedModel('');
            setDetectedLabel('');
            setStatusMsg({ type: 'success', text: 'API Key desvinculada correctamente.' });
            showToast('API Key desvinculada', 'info');
            onUpdated();
          }}
        />
      )}
    </div>
  );
};
