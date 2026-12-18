import React, { useEffect, useRef, useState } from 'react';
import { api, User } from '../api';

declare global {
  interface Window {
    google?: {
      accounts?: {
        id?: {
          initialize: (cfg: { client_id: string; callback: (res: { credential: string }) => void }) => void;
          renderButton: (el: HTMLElement, opts: Record<string, unknown>) => void;
        };
      };
    };
  }
}

let gsiScriptPromise: Promise<void> | null = null;

function loadGoogleIdentityScript(): Promise<void> {
  if (typeof window === 'undefined') return Promise.reject();
  if (window.google?.accounts?.id) return Promise.resolve();
  if (!gsiScriptPromise) {
    gsiScriptPromise = new Promise((resolve, reject) => {
      const script = document.createElement('script');
      script.src = 'https://accounts.google.com/gsi/client';
      script.async = true;
      script.defer = true;
      script.onload = () => resolve();
      script.onerror = () => reject(new Error('Google script load failed'));
      document.head.appendChild(script);
    });
  }
  return gsiScriptPromise;
}

interface GoogleAuthButtonProps {
  mode?: 'login' | 'register';
  onSuccess: (user: User, token: string) => void;
  onError: (msg: string) => void;
}

export const GoogleAuthButton: React.FC<GoogleAuthButtonProps> = ({
  mode = 'login',
  onSuccess,
  onError,
}) => {
  const btnContainerRef = useRef<HTMLDivElement>(null);
  const [config, setConfig] = useState<{ loaded: boolean; googleEnabled: boolean; googleClientId: string }>({
    loaded: false,
    googleEnabled: false,
    googleClientId: '',
  });

  useEffect(() => {
    let active = true;
    api
      .getAuthProviders()
      .then((data) => {
        if (!active) return;
        setConfig({
          loaded: true,
          googleEnabled: Boolean(data.google_enabled),
          googleClientId: data.google_client_id || '',
        });
      })
      .catch(() => {
        if (active) setConfig({ loaded: true, googleEnabled: false, googleClientId: '' });
      });
    return () => {
      active = false;
    };
  }, []);

  useEffect(() => {
    if (!config.googleEnabled || !config.googleClientId || !btnContainerRef.current) {
      return undefined;
    }

    let cancelled = false;
    loadGoogleIdentityScript()
      .then(() => {
        if (cancelled || !window.google?.accounts?.id || !btnContainerRef.current) return;
        btnContainerRef.current.innerHTML = '';
        window.google.accounts.id.initialize({
          client_id: config.googleClientId,
          callback: async (response: { credential: string }) => {
            try {
              onError('');
              const res = await api.loginWithGoogle(response.credential);
              localStorage.setItem('caseflow_token', res.access_token);
              onSuccess(res.user, res.access_token);
            } catch (err: any) {
              onError(err.message || 'No se pudo autenticar con Google.');
            }
          },
        });

        window.google.accounts.id.renderButton(btnContainerRef.current, {
          type: 'standard',
          theme: 'outline',
          size: 'large',
          shape: 'pill',
          text: mode === 'register' ? 'signup_with' : 'signin_with',
          locale: 'es',
          width: Math.min(340, btnContainerRef.current.offsetWidth || 320),
        });
      })
      .catch(() => {
        if (!cancelled) {
          onError('No se pudo cargar el script oficial de Google Identity Services.');
        }
      });

    return () => {
      cancelled = true;
    };
  }, [config, mode, onSuccess, onError]);

  if (!config.loaded) return null;

  return (
    <div className="mt-4">
      <div className="flex items-center gap-2.5 my-3">
        <div className="flex-1 h-px bg-hairline" />
        <span className="text-[11px] font-semibold text-secondary">o continúa con</span>
        <div className="flex-1 h-px bg-hairline" />
      </div>

      {config.googleEnabled && config.googleClientId ? (
        <div className="flex justify-center" ref={btnContainerRef} />
      ) : (
        <button
          type="button"
          disabled
          aria-disabled="true"
          title="Configura GOOGLE_CLIENT_ID en .env para habilitar el acceso con Google"
          className="craft-btn-secondary w-full rounded-full py-2.5 opacity-50 cursor-not-allowed text-xs"
        >
          <svg width="18" height="18" viewBox="0 0 48 48" aria-hidden="true">
            <path fill="#FFC107" d="M43.611 20.083H42V20H24v8h11.303c-1.649 4.657-6.08 8-11.303 8-6.627 0-12-5.373-12-12s5.373-12 12-12c3.059 0 5.842 1.154 7.961 3.039l5.657-5.657C34.046 6.053 29.268 4 24 4 12.955 4 4 12.955 4 24s8.955 20 20 20 20-8.955 20-20c0-1.341-.138-2.65-.389-3.917z" />
            <path fill="#FF3D00" d="M6.306 14.691l6.571 4.819C14.655 15.108 18.961 12 24 12c3.059 0 5.842 1.154 7.961 3.039l5.657-5.657C34.046 6.053 29.268 4 24 4 16.318 4 9.656 8.337 6.306 14.691z" />
            <path fill="#4CAF50" d="M24 44c5.166 0 9.86-1.977 13.409-5.192l-6.19-5.238A11.91 11.91 0 0 1 24 36c-5.202 0-9.619-3.317-11.283-7.946l-6.522 5.025C9.505 39.556 16.227 44 24 44z" />
            <path fill="#1976D2" d="M43.611 20.083H42V20H24v8h11.303a12.04 12.04 0 0 1-4.087 5.571l.003-.002 6.19 5.238C36.971 39.205 44 34 44 24c0-1.341-.138-2.65-.389-3.917z" />
          </svg>
          <span>{mode === 'register' ? 'Registrarse con Google' : 'Continuar con Google'}</span>
        </button>
      )}
    </div>
  );
};
