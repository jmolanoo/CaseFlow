import React, { useState } from 'react';
import { AlertCircle, CheckCircle2, KeyRound, Lock, Mail, X } from 'lucide-react';
import { api, User } from '../api';
import { ModalWrapper } from './ModalWrapper';
import { useToast } from './ToastContext';

interface ChangePasswordModalProps {
  user: User;
  onClose: () => void;
}

export const ChangePasswordModal: React.FC<ChangePasswordModalProps> = ({ user, onClose }) => {
  const { showToast } = useToast();
  const [step, setStep] = useState<1 | 2>(1);
  const [maskedEmail, setMaskedEmail] = useState('');
  const [devCode, setDevCode] = useState<string | null>(null);
  const [code, setCode] = useState('');
  const [newPassword, setNewPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSendCode = async () => {
    setError(null);
    setLoading(true);
    try {
      const res = await api.startChangePassword();
      setMaskedEmail(res.masked_email);
      setDevCode(res.dev_code || null);
      setStep(2);
      showToast('Código de verificación enviado a tu correo', 'info');
    } catch (err: any) {
      setError(err.message || 'Error al enviar código');
    } finally {
      setLoading(false);
    }
  };

  const handleComplete = async (e: React.FormEvent) => {
    e.preventDefault();
    if (newPassword !== confirmPassword) {
      setError('Las contraseñas no coinciden');
      return;
    }
    setError(null);
    setLoading(true);
    try {
      await api.completeChangePassword(code, newPassword, confirmPassword);
      showToast('Contraseña actualizada correctamente', 'success');
      onClose();
    } catch (err: any) {
      setError(err.message || 'No se pudo cambiar la contraseña');
    } finally {
      setLoading(false);
    }
  };

  return (
    <ModalWrapper onClose={onClose} maxWidthClass="max-w-md" className="p-7" ariaLabel="Cambiar Contraseña">
      <div className="flex items-start justify-between pb-4 border-b border-hairline">
        <div className="flex items-center gap-2.5">
          <div className="w-9 h-9 rounded-full bg-canvas border border-hairline text-rose-500 flex items-center justify-center">
            <KeyRound className="w-4 h-4" />
          </div>
          <div>
            <h3 className="text-base font-bold text-primary">Cambiar Contraseña</h3>
            <p className="text-[11px] text-secondary">Verificación segura mediante código por correo</p>
          </div>
        </div>
        <button
          type="button"
          onClick={onClose}
          className="p-1.5 rounded-full text-secondary hover:text-primary hover:bg-canvas cursor-pointer"
        >
          <X className="w-4 h-4" />
        </button>
      </div>

      {error && (
        <div className="mt-4 p-3 rounded-2xl bg-rose-500/10 border border-rose-500/25 text-rose-500 text-xs flex items-center gap-2">
          <AlertCircle className="w-4 h-4 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {step === 1 ? (
        <div className="space-y-4 pt-5">
          <div className="p-4 rounded-2xl bg-canvas border border-hairline text-xs space-y-1.5">
            <div className="flex items-center gap-2 text-primary font-semibold">
              <Mail className="w-4 h-4 text-rose-500" />
              <span>{user.email}</span>
            </div>
            <p className="text-secondary leading-relaxed">
              Para proteger tu cuenta, enviaremos un código temporal de 6 dígitos a tu correo antes de aplicar la nueva contraseña.
            </p>
          </div>

          <div className="flex justify-end gap-2.5 pt-2">
            <button type="button" onClick={onClose} className="craft-btn-secondary text-xs rounded-full">
              Cancelar
            </button>
            <button type="button" disabled={loading} onClick={handleSendCode} className="craft-btn-primary text-xs rounded-full">
              {loading ? 'Enviando...' : 'Enviar Código al Correo'}
            </button>
          </div>
        </div>
      ) : (
        <form onSubmit={handleComplete} className="space-y-4 pt-4">
          <p className="text-xs text-secondary">
            Código enviado a <strong className="text-primary">{maskedEmail}</strong>.
          </p>

          {devCode && (
            <div className="p-3 rounded-2xl bg-canvas border border-rose-500/35 text-xs space-y-1">
              <div className="flex items-center gap-1.5 font-bold text-rose-500">
                <CheckCircle2 className="w-3.5 h-3.5" />
                Código de verificación (modo local sin SMTP)
              </div>
              <div className="font-mono text-sm font-extrabold text-primary tracking-widest select-all">
                {devCode}
              </div>
            </div>
          )}

          <div>
            <label className="block text-xs font-medium text-secondary mb-1">Código de 6 dígitos</label>
            <div className="relative">
              <KeyRound className="w-4 h-4 text-secondary absolute left-3.5 top-1/2 -translate-y-1/2 pointer-events-none" />
              <input
                type="text"
                required
                minLength={6}
                maxLength={6}
                value={code}
                onChange={(e) => setCode(e.target.value.replace(/\D/g, '').slice(0, 6))}
                placeholder="000000"
                className="craft-input craft-input-with-icon w-full font-mono tracking-widest"
              />
            </div>
          </div>

          <div>
            <label className="block text-xs font-medium text-secondary mb-1">Nueva Contraseña</label>
            <div className="relative">
              <Lock className="w-4 h-4 text-secondary absolute left-3.5 top-1/2 -translate-y-1/2 pointer-events-none" />
              <input
                type="password"
                required
                minLength={6}
                value={newPassword}
                onChange={(e) => setNewPassword(e.target.value)}
                placeholder="Mínimo 6 caracteres"
                className="craft-input craft-input-with-icon w-full"
              />
            </div>
          </div>

          <div>
            <label className="block text-xs font-medium text-secondary mb-1">Confirmar Nueva Contraseña</label>
            <div className="relative">
              <Lock className="w-4 h-4 text-secondary absolute left-3.5 top-1/2 -translate-y-1/2 pointer-events-none" />
              <input
                type="password"
                required
                minLength={6}
                value={confirmPassword}
                onChange={(e) => setConfirmPassword(e.target.value)}
                placeholder="Repite la nueva contraseña"
                className="craft-input craft-input-with-icon w-full"
              />
            </div>
          </div>

          <div className="flex justify-end gap-2.5 pt-2 border-t border-hairline">
            <button type="button" onClick={onClose} className="craft-btn-secondary text-xs rounded-full">
              Cancelar
            </button>
            <button type="submit" disabled={loading} className="craft-btn-primary text-xs rounded-full">
              {loading ? 'Guardando...' : 'Actualizar Contraseña'}
            </button>
          </div>
        </form>
      )}
    </ModalWrapper>
  );
};
