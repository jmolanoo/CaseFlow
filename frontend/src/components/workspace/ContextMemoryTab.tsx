import React, { useState } from 'react';
import { BookOpen, Sparkles } from 'lucide-react';
import { api } from '../../api';
import { MarkdownContent } from '../MarkdownContent';
import { useToast } from '../ToastContext';

interface ContextMemoryTabProps {
  slug: string;
  isAIActive: boolean;
  content: string;
  version: number;
  onUpdated: (content: string, version: number) => void;
  onOpenIngestion: () => void;
}

export const ContextMemoryTab: React.FC<ContextMemoryTabProps> = ({
  slug,
  isAIActive,
  content,
  version,
  onUpdated,
  onOpenIngestion,
}) => {
  const { showToast } = useToast();
  const [editing, setEditing] = useState(false);
  const [draft, setDraft] = useState(content);
  const [saving, setSaving] = useState(false);

  const handleStartEdit = () => {
    setDraft(content);
    setEditing(true);
  };

  const handleSave = async () => {
    setSaving(true);
    try {
      const res = await api.updateDeskContext(slug, draft);
      onUpdated(res.content, res.version);
      setEditing(false);
      showToast(`Memoria actualizada a v${res.version}`, 'success');
    } catch (err: any) {
      showToast(err.message || 'Error al guardar la memoria contextual', 'error');
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="space-y-6 animate-in fade-in duration-200">
      <div className="rounded-3xl border border-hairline bg-surface p-7 space-y-5 shadow-sm">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-hairline">
          <div>
            <h2 className="text-base font-bold text-primary flex items-center gap-2">
              <BookOpen className="w-5 h-5 text-rose-500" />
              Memoria Técnica Colectiva del Help Desk
            </h2>
            <p className="text-xs text-secondary mt-0.5">
              Versión actual: <strong className="font-mono text-primary">v{version}</strong> • Se enriquece con cada caso resuelto e ingesta retrospectiva
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            <button
              type="button"
              onClick={() => {
                if (!isAIActive) {
                  showToast(
                    'No hay una API Key activa en esta mesa. Configura una API Key real en la Bóveda BYOK para ejecutar la síntesis con IA.',
                    'error'
                  );
                  return;
                }
                onOpenIngestion();
              }}
              className="craft-btn-secondary text-xs rounded-full"
            >
              <Sparkles className="w-3.5 h-3.5 text-rose-500" />
              Sintetizar Casos Resueltos
            </button>

            {!editing ? (
              <button type="button" onClick={handleStartEdit} className="craft-btn-primary text-xs rounded-full">
                Editar Memoria
              </button>
            ) : (
              <>
                <button
                  type="button"
                  onClick={() => setEditing(false)}
                  className="craft-btn-secondary text-xs rounded-full"
                >
                  Cancelar
                </button>
                <button
                  type="button"
                  disabled={saving}
                  onClick={handleSave}
                  className="craft-btn-primary text-xs rounded-full"
                >
                  {saving ? 'Guardando...' : 'Guardar Cambios'}
                </button>
              </>
            )}
          </div>
        </div>

        {editing ? (
          <textarea
            rows={14}
            value={draft}
            onChange={(e) => setDraft(e.target.value)}
            className="craft-input w-full text-xs font-mono leading-relaxed"
          />
        ) : (
          <div className="p-5 rounded-2xl bg-canvas border border-hairline shadow-xs">
            <MarkdownContent content={content || 'No hay memoria contextual definida aún en esta mesa.'} />
          </div>
        )}
      </div>
    </div>
  );
};
