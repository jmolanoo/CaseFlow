import React, { useEffect, useState } from 'react';
import { AlertCircle, ArrowLeft, ArrowRight, CheckCircle2, KeyRound, Lock, Mail, RefreshCw, User, X } from 'lucide-react';
import { CaseFlowLogo } from './CaseFlowLogo';
import { ModalWrapper } from './ModalWrapper';
import { GoogleAuthButton } from './GoogleAuthButton';
import { api, User as UserType } from '../api';
import { useToast } from './ToastContext';

interface AuthModalProps {
  initialTab: 'login' | 'register';
  onClose: () => void;
  onSuccess: (user: UserType, token: string) => void;
}

export const AuthModal: React.FC<AuthModalProps> = ({ initialTab, onClose, onSuccess }) => {
  const { showToast } = useToast();
  const [mode, setMode] = useState<'login' | 'register' | 'forgot'>(initialTab);
  const [step, setStep] = useState<1 | 2>(1);

  const [email, setEmail] = useState('');
  const [fullName, setFullName] = useState('');
  const [password, setPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [otpCode, setOtpCode] = useState('');
  const [maskedEmail, setMaskedEmail] = useState('');
  const [devCode, setDevCode] = useState<string | null>(null);
  const [cooldown, setCooldown] = useState(0);

  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (cooldown <= 0) return;
    const t = setTimeout(() => setCooldown((c) => c - 1), 1000);
    return () => clearTimeout(t);
  }, [cooldown]);

  const switchMode = (nextMode: 'login' | 'register' | 'forgot') => {
    setMode(nextMode);
    setStep(1);
    setError(null);
    setOtpCode('');
    setPassword('');
    setConfirmPassword('');
    setDevCode(null);
  };

  const handleLoginSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setLoading(true);
    try {
      const res = await api.login(email, password);
      localStorage.setItem('caseflow_token', res.access_token);
      onSuccess(res.user, res.access_token);
    } catch (err: any) {
      setError(err.message || 'Credenciales inválidas');
    } finally {
      setLoading(false);
    }
  };

  const handleStartRegister = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setLoading(true);
    try {
      const res = await api.startRegistration(email, fullName);
      setMaskedEmail(res.masked_email);
      setDevCode(res.dev_code || null);
      setCooldown(60);
      setStep(2);
      showToast('Código de verificación enviado', 'info');
    } catch (err: any) {
      setError(err.message || 'No se pudo iniciar el registro');
    } finally {
      setLoading(false);
    }
  };

  const handleResendRegister = async () => {
    if (cooldown > 0) return;
    setError(null);
    setLoading(true);
    try {
      const res = await api.resendRegistrationCode(email);
      setMaskedEmail(res.masked_email);
      setDevCode(res.dev_code || null);
      setCooldown(60);
      showToast('Nuevo código enviado', 'info');
    } catch (err: any) {
      setError(err.message || 'Error al reenviar código');
    } finally {
      setLoading(false);
    }
  };

  const handleCompleteRegister = async (e: React.FormEvent) => {
    e.preventDefault();
    if (password !== confirmPassword) {
      setError('Las contraseñas no coinciden');
      return;
    }
    setError(null);
    setLoading(true);
    try {
      const res = await api.completeRegistration(email, fullName, otpCode, password, confirmPassword);
      localStorage.setItem('caseflow_token', res.access_token);
      showToast('Cuenta verificada y creada exitosamente', 'success');
      onSuccess(res.user, res.access_token);
    } catch (err: any) {
      setError(err.message || 'No se pudo completar el registro');
    } finally {
      setLoading(false);
    }
  };

  const handleStartForgot = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setLoading(true);
    try {
      const res = await api.startForgotPassword(email);
      setMaskedEmail(res.masked_email);
      setDevCode(res.dev_code || null);
      setCooldown(60);
      setStep(2);
      showToast('Código de recuperación enviado', 'info');
    } catch (err: any) {
      setError(err.message || 'No se pudo iniciar la recuperación');
    } finally {
      setLoading(false);
    }
  };

  const handleResetPassword = async (e: React.FormEvent) => {
    e.preventDefault();
    if (password !== confirmPassword) {
      setError('Las contraseñas no coinciden');
      return;
    }
    setError(null);
    setLoading(true);
    try {
      await api.resetPassword(email, otpCode, password, confirmPassword);
      showToast('Contraseña restablecida. Ya puedes iniciar sesión.', 'success');
      switchMode('login');
    } catch (err: any) {
      setError(err.message || 'No se pudo restablecer la contraseña');
    } finally {
      setLoading(false);
    }
  };

  return (
    <ModalWrapper onClose={onClose} maxWidthClass="max-w-sm" className="p-7" ariaLabel="Acceso a CaseFlow">
      <button
        type="button"
        onClick={onClose}
        className="absolute top-4 right-4 p-2 rounded-full text-secondary hover:text-primary hover:bg-canvas cursor-pointer transition-all"
        aria-label="Cerrar"
      >
        <X className="w-4 h-4" />
      </button>

      <div className="flex flex-col items-center justify-center mb-5 pt-1 text-center">
        <CaseFlowLogo
          size="sm"
          showTagline
          taglineText={mode === 'forgot' ? 'Recuperar Acceso' : 'Acceso a la Plataforma'}
          taglineStyle="caps"
        />
      </div>

      {mode !== 'forgot' && (
        <div className="flex p-1 bg-canvas rounded-full border border-hairline mb-5">
          <button
            type="button"
            onClick={() => switchMode('login')}
            className={`flex-1 py-1.5 rounded-full text-xs font-semibold tracking-tight transition-all duration-200 cursor-pointer ${
              mode === 'login' ? 'bg-rose-500 text-white shadow-sm' : 'text-secondary hover:text-primary'
            }`}
          >
            Iniciar Sesión
          </button>
          <button
            type="button"
            onClick={() => switchMode('register')}
            className={`flex-1 py-1.5 rounded-full text-xs font-semibold tracking-tight transition-all duration-200 cursor-pointer ${
              mode === 'register' ? 'bg-rose-500 text-white shadow-sm' : 'text-secondary hover:text-primary'
            }`}
          >
            Crear Cuenta
          </button>
        </div>
      )}

      {error && (
        <div className="mb-4 p-3 rounded-2xl bg-rose-500/10 border border-rose-500/25 text-rose-500 text-xs flex items-center gap-2.5">
          <AlertCircle className="w-4 h-4 shrink-0" />
          <span className="leading-snug">{error}</span>
        </div>
      )}

      {devCode && step === 2 && (
        <div className="mb-4 p-3 rounded-2xl bg-canvas border border-rose-500/35 text-xs space-y-1">
          <div className="flex items-center gap-1.5 font-bold text-rose-500">
            <CheckCircle2 className="w-3.5 h-3.5" />
            Código de verificación (modo local sin SMTP)
          </div>
          <div className="font-mono text-sm font-extrabold text-primary tracking-widest select-all">
            {devCode}
          </div>
        </div>
      )}

      {/* LOGIN */}
      {mode === 'login' && (
        <>
          <form onSubmit={handleLoginSubmit} className="space-y-4">
            <div>
              <label className="block text-xs font-medium text-secondary mb-1.5">Correo Electrónico</label>
              <div className="relative">
                <Mail className="w-4 h-4 text-secondary absolute left-3.5 top-1/2 -translate-y-1/2 pointer-events-none" />
                <input
                  type="email"
                  required
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="nombre@empresa.com"
                  className="craft-input craft-input-with-icon w-full"
                />
              </div>
            </div>

            <div>
              <div className="flex items-center justify-between mb-1.5">
                <label className="block text-xs font-medium text-secondary">Contraseña</label>
                <button
                  type="button"
                  onClick={() => switchMode('forgot')}
                  className="text-[11px] font-semibold text-rose-500 hover:underline cursor-pointer"
                >
                  ¿Olvidaste tu contraseña?
                </button>
              </div>
              <div className="relative">
                <Lock className="w-4 h-4 text-secondary absolute left-3.5 top-1/2 -translate-y-1/2 pointer-events-none" />
                <input
                  type="password"
                  required
                  minLength={6}
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="••••••••"
                  className="craft-input craft-input-with-icon w-full"
                />
              </div>
            </div>

            <button type="submit" disabled={loading} className="craft-btn-primary w-full py-3 shadow-md rounded-full">
              {loading ? 'Procesando...' : 'Acceder al Sistema'}
              <ArrowRight className="w-4 h-4" />
            </button>
          </form>

          <GoogleAuthButton
            mode="login"
            onSuccess={onSuccess}
            onError={(msg) => setError(msg || null)}
          />
        </>
      )}

      {/* REGISTER STEP 1 */}
      {mode === 'register' && step === 1 && (
        <>
          <form onSubmit={handleStartRegister} className="space-y-4">
            <div>
              <label className="block text-xs font-medium text-secondary mb-1.5">Nombre Completo</label>
              <div className="relative">
                <User className="w-4 h-4 text-secondary absolute left-3.5 top-1/2 -translate-y-1/2 pointer-events-none" />
                <input
                  type="text"
                  required
                  minLength={2}
                  value={fullName}
                  onChange={(e) => setFullName(e.target.value)}
                  placeholder="Tu nombre completo"
                  className="craft-input craft-input-with-icon w-full"
                />
              </div>
            </div>

            <div>
              <label className="block text-xs font-medium text-secondary mb-1.5">Correo Electrónico</label>
              <div className="relative">
                <Mail className="w-4 h-4 text-secondary absolute left-3.5 top-1/2 -translate-y-1/2 pointer-events-none" />
                <input
                  type="email"
                  required
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="nombre@empresa.com"
                  className="craft-input craft-input-with-icon w-full"
                />
              </div>
            </div>

            <button type="submit" disabled={loading} className="craft-btn-primary w-full py-3 shadow-md rounded-full">
              {loading ? 'Enviando código...' : 'Enviar Código de Verificación'}
              <ArrowRight className="w-4 h-4" />
            </button>
          </form>

          <GoogleAuthButton
            mode="register"
            onSuccess={onSuccess}
            onError={(msg) => setError(msg || null)}
          />
        </>
      )}

      {/* REGISTER STEP 2 */}
      {mode === 'register' && step === 2 && (
        <form onSubmit={handleCompleteRegister} className="space-y-3.5">
          <div className="text-xs text-secondary text-center">
            Enviamos un código de 6 dígitos a <strong className="text-primary">{maskedEmail}</strong>
          </div>

          <div>
            <div className="flex items-center justify-between mb-1">
              <label className="text-xs font-medium text-secondary">Código de Verificación</label>
              <button
                type="button"
                disabled={cooldown > 0 || loading}
                onClick={handleResendRegister}
                className="text-[11px] font-semibold text-rose-500 hover:underline disabled:opacity-50 inline-flex items-center gap-1 cursor-pointer"
              >
                <RefreshCw className="w-3 h-3" />
                {cooldown > 0 ? `Reenviar (${cooldown}s)` : 'Reenviar código'}
              </button>
            </div>
            <div className="relative">
              <KeyRound className="w-4 h-4 text-secondary absolute left-3.5 top-1/2 -translate-y-1/2 pointer-events-none" />
              <input
                type="text"
                required
                minLength={6}
                maxLength={6}
                value={otpCode}
                onChange={(e) => setOtpCode(e.target.value.replace(/\D/g, '').slice(0, 6))}
                placeholder="000000"
                className="craft-input craft-input-with-icon w-full font-mono tracking-widest"
              />
            </div>
          </div>

          <div>
            <label className="block text-xs font-medium text-secondary mb-1">Contraseña</label>
            <div className="relative">
              <Lock className="w-4 h-4 text-secondary absolute left-3.5 top-1/2 -translate-y-1/2 pointer-events-none" />
              <input
                type="password"
                required
                minLength={6}
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="Mínimo 6 caracteres"
                className="craft-input craft-input-with-icon w-full"
              />
            </div>
          </div>

          <div>
            <label className="block text-xs font-medium text-secondary mb-1">Confirmar Contraseña</label>
            <div className="relative">
              <Lock className="w-4 h-4 text-secondary absolute left-3.5 top-1/2 -translate-y-1/2 pointer-events-none" />
              <input
                type="password"
                required
                minLength={6}
                value={confirmPassword}
                onChange={(e) => setConfirmPassword(e.target.value)}
                placeholder="Repite tu contraseña"
                className="craft-input craft-input-with-icon w-full"
              />
            </div>
          </div>

          <div className="flex gap-2 pt-1">
            <button
              type="button"
              onClick={() => setStep(1)}
              className="craft-btn-secondary text-xs rounded-full px-4"
            >
              <ArrowLeft className="w-3.5 h-3.5" />
            </button>
            <button type="submit" disabled={loading} className="craft-btn-primary flex-1 py-2.5 shadow-md rounded-full">
              {loading ? 'Verificando...' : 'Confirmar y Crear Cuenta'}
            </button>
          </div>
        </form>
      )}

      {/* FORGOT PASSWORD STEP 1 */}
      {mode === 'forgot' && step === 1 && (
        <form onSubmit={handleStartForgot} className="space-y-4">
          <p className="text-xs text-secondary leading-relaxed text-center">
            Ingresa tu correo registrado y te enviaremos un código de verificación para crear una nueva contraseña.
          </p>
          <div>
            <label className="block text-xs font-medium text-secondary mb-1.5">Correo Electrónico</label>
            <div className="relative">
              <Mail className="w-4 h-4 text-secondary absolute left-3.5 top-1/2 -translate-y-1/2 pointer-events-none" />
              <input
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="nombre@empresa.com"
                className="craft-input craft-input-with-icon w-full"
              />
            </div>
          </div>
          <div className="flex gap-2">
            <button
              type="button"
              onClick={() => switchMode('login')}
              className="craft-btn-secondary text-xs rounded-full px-4"
            >
              Volver
            </button>
            <button type="submit" disabled={loading} className="craft-btn-primary flex-1 py-2.5 rounded-full">
              {loading ? 'Enviando...' : 'Enviar Código'}
              <ArrowRight className="w-3.5 h-3.5" />
            </button>
          </div>
        </form>
      )}

      {/* FORGOT PASSWORD STEP 2 */}
      {mode === 'forgot' && step === 2 && (
        <form onSubmit={handleResetPassword} className="space-y-3.5">
          <div className="text-xs text-secondary text-center">
            Código enviado a <strong className="text-primary">{maskedEmail}</strong>
          </div>

          <div>
            <label className="block text-xs font-medium text-secondary mb-1">Código de 6 dígitos</label>
            <div className="relative">
              <KeyRound className="w-4 h-4 text-secondary absolute left-3.5 top-1/2 -translate-y-1/2 pointer-events-none" />
              <input
                type="text"
                required
                minLength={6}
                maxLength={6}
                value={otpCode}
                onChange={(e) => setOtpCode(e.target.value.replace(/\D/g, '').slice(0, 6))}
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
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="Mínimo 6 caracteres"
                className="craft-input craft-input-with-icon w-full"
              />
            </div>
          </div>

          <div>
            <label className="block text-xs font-medium text-secondary mb-1">Confirmar Contraseña</label>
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

          <div className="flex gap-2 pt-1">
            <button
              type="button"
              onClick={() => switchMode('login')}
              className="craft-btn-secondary text-xs rounded-full px-4"
            >
              Cancelar
            </button>
            <button type="submit" disabled={loading} className="craft-btn-primary flex-1 py-2.5 rounded-full">
              {loading ? 'Actualizando...' : 'Restablecer Contraseña'}
            </button>
          </div>
        </form>
      )}
    </ModalWrapper>
  );
};
