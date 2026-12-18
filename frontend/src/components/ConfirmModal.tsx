import React from 'react';
import { AlertTriangle, X } from 'lucide-react';
import { ModalWrapper } from './ModalWrapper';

interface ConfirmModalProps {
  title: string;
  description: string;
  confirmLabel?: string;
  cancelLabel?: string;
  danger?: boolean;
  loading?: boolean;
  onConfirm: () => void;
  onCancel: () => void;
}

export const ConfirmModal: React.FC<ConfirmModalProps> = ({
  title,
  description,
  confirmLabel = 'Confirmar',
  cancelLabel = 'Cancelar',
  danger = true,
  loading = false,
  onConfirm,
  onCancel,
}) => {
  return (
    <ModalWrapper onClose={onCancel} maxWidthClass="max-w-md" className="p-6" ariaLabel={title}>
      <div className="flex items-start justify-between gap-3 pb-4 border-b border-hairline">
        <div className="flex items-center gap-3">
          <div className={`w-10 h-10 rounded-full flex items-center justify-center border ${danger ? 'bg-rose-500/10 border-rose-500/25 text-rose-500' : 'bg-canvas border-strong text-primary'}`}>
            <AlertTriangle className="w-5 h-5" />
          </div>
          <h3 className="text-base font-bold text-primary">{title}</h3>
        </div>
        <button
          type="button"
          onClick={onCancel}
          className="p-1.5 rounded-full text-secondary hover:text-primary hover:bg-canvas cursor-pointer"
          aria-label="Cerrar"
        >
          <X className="w-4 h-4" />
        </button>
      </div>

      <p className="text-xs text-secondary leading-relaxed py-5">{description}</p>

      <div className="flex items-center justify-end gap-2.5 pt-4 border-t border-hairline">
        <button
          type="button"
          onClick={onCancel}
          disabled={loading}
          className="craft-btn-secondary text-xs rounded-full"
        >
          {cancelLabel}
        </button>
        <button
          type="button"
          onClick={onConfirm}
          disabled={loading}
          className="craft-btn-primary text-xs rounded-full"
        >
          {loading ? 'Procesando...' : confirmLabel}
        </button>
      </div>
    </ModalWrapper>
  );
};
