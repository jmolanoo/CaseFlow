import React, { useId, useState, useEffect } from 'react';

export interface CaseFlowIconProps {
  size?: number | string;
  className?: string;
  isLight?: boolean;
  animated?: boolean;
}

/**
 * CaseFlow Official 3D Duo-Tone Isotipo (Vector Web Puro)
 * Construcción isométrica de 2 capas (Tenancy Base + Flow Surface)
 * con hoja de documento 3D flotante, pliegue dog-ear y líneas de ticket táctiles.
 */
export const CaseFlowIcon: React.FC<CaseFlowIconProps> = ({
  size = 40,
  className = '',
  isLight: explicitIsLight,
  animated = false,
}) => {
  const rawId = useId();
  const id = 'cf-iso-' + rawId.replace(/[^a-zA-Z0-9_-]/g, '');

  // Detección reactiva de modo claro si no se especifica explícitamente
  const [detectedLight, setDetectedLight] = useState(false);

  useEffect(() => {
    if (explicitIsLight !== undefined) return;
    const checkMode = () => {
      const isDark = document.documentElement.classList.contains('dark');
      setDetectedLight(!isDark);
    };
    checkMode();

    const observer = new MutationObserver(checkMode);
    observer.observe(document.documentElement, {
      attributes: true,
      attributeFilter: ['class'],
    });
    return () => observer.disconnect();
  }, [explicitIsLight]);

  const lightMode = explicitIsLight !== undefined ? explicitIsLight : detectedLight;

  // Parámetros de sombra y contraste adaptativos Duo-Tone
  const shadowBottomColor = lightMode ? '#64748B' : '#000000';
  const shadowBottomOpacity = lightMode ? 0.22 : 0.6;
  const shadowTopColor = lightMode ? '#9F1239' : '#BE123C';
  const shadowTopOpacity = lightMode ? 0.25 : 0.5;
  const contactOpacity = lightMode ? 0.35 : 0.48;

  return (
    <svg
      xmlns="http://www.w3.org/2000/svg"
      viewBox="0 0 100 100"
      fill="none"
      width={size}
      height={size}
      className={`inline-block select-none overflow-visible ${animated ? 'transition-transform duration-200 ease-out group-hover:scale-105' : ''} ${className}`}
      aria-label="CaseFlow Isotipo"
      role="img"
    >
      <defs>
        {/* Gradiente Capa Base 1 (Inferior - Tenancy Base) */}
        <linearGradient id={`${id}-layer-base`} x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" stopColor="#FF2E55" />
          <stop offset="45%" stopColor="#F43F5E" />
          <stop offset="100%" stopColor="#9F1239" />
        </linearGradient>

        {/* Gradiente Capa Base 2 (Superior - Flow Surface Cristal Lente) */}
        <linearGradient id={`${id}-layer-top`} x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" stopColor="#FFFFFF" />
          <stop offset="22%" stopColor="#FECDD3" />
          <stop offset="68%" stopColor="#FB7185" />
          <stop offset="100%" stopColor="#F43F5E" />
        </linearGradient>

        <linearGradient id={`${id}-layer-rim`} x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" stopColor="#FFFFFF" stopOpacity="0.95" />
          <stop offset="100%" stopColor="#FDA4AF" stopOpacity="0.3" />
        </linearGradient>

        {/* Gradientes de la Hoja 3D Flotante */}
        <linearGradient id={`${id}-paper-face`} x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" stopColor="#FFFFFF" />
          <stop offset="65%" stopColor="#FFF5F6" />
          <stop offset="100%" stopColor="#FFE4E8" />
        </linearGradient>

        <linearGradient id={`${id}-fold-grad`} x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" stopColor="#FFFFFF" />
          <stop offset="50%" stopColor="#FFE4E6" />
          <stop offset="100%" stopColor="#FECDD3" />
        </linearGradient>

        {/* Filtros de Sombra y Profundidad 3D */}
        <filter id={`${id}-shadow-bottom`} x="-40%" y="-40%" width="180%" height="180%">
          <feDropShadow
            dx="0"
            dy="6"
            stdDeviation="5.5"
            floodColor={shadowBottomColor}
            floodOpacity={shadowBottomOpacity}
          />
        </filter>

        <filter id={`${id}-shadow-top`} x="-40%" y="-40%" width="180%" height="180%">
          <feDropShadow
            dx="0"
            dy="6"
            stdDeviation="4.5"
            floodColor={shadowTopColor}
            floodOpacity={shadowTopOpacity}
          />
        </filter>

        <filter id={`${id}-contact-blur`}>
          <feGaussianBlur stdDeviation="2.4" />
        </filter>

        <filter id={`${id}-fold-shadow`} x="-50%" y="-50%" width="200%" height="200%">
          <feDropShadow
            dx="0.5"
            dy="1.2"
            stdDeviation="0.8"
            floodColor="#881337"
            floodOpacity="0.4"
          />
        </filter>
      </defs>

      {/* CAPA 1: Base Tenancy (Inferior) y=58 */}
      <g filter={`url(#${id}-shadow-bottom)`}>
        {/* Bisel de grosor 3D de la loseta base */}
        <g transform="translate(50, 60.5) scale(1, 0.52) rotate(45)">
          <rect x="-24" y="-24" width="48" height="48" rx="13" fill="#881337" />
        </g>
        {/* Superficie Loseta Base */}
        <g transform="translate(50, 58) scale(1, 0.52) rotate(45)">
          <rect x="-24" y="-24" width="48" height="48" rx="13" fill={`url(#${id}-layer-base)`} />
          <rect
            x="-23"
            y="-23"
            width="46"
            height="46"
            rx="12"
            fill="none"
            stroke="rgba(255,255,255,0.25)"
            strokeWidth="1"
          />
        </g>
      </g>

      {/* CAPA 2: Flow Surface (Superior) y=38 */}
      <g filter={`url(#${id}-shadow-top)`}>
        {/* Bisel de grosor 3D de la loseta superior */}
        <g transform="translate(50, 40) scale(1, 0.52) rotate(45)">
          <rect x="-24" y="-24" width="48" height="48" rx="13" fill="#BE123C" />
        </g>
        {/* Superficie Loseta Superior */}
        <g transform="translate(50, 38) scale(1, 0.52) rotate(45)">
          <rect x="-24" y="-24" width="48" height="48" rx="13" fill={`url(#${id}-layer-top)`} />
          <rect
            x="-22.5"
            y="-22.5"
            width="45"
            height="45"
            rx="11.5"
            fill="none"
            stroke={`url(#${id}-layer-rim)`}
            strokeWidth="1.5"
          />
        </g>
      </g>

      {/* SOMBRA DE CONTACTO DE LA HOJA SOBRE LA LOSETA */}
      <ellipse
        cx="50"
        cy="40.8"
        rx="14.5"
        ry="7.8"
        fill="#4C0519"
        opacity={contactOpacity}
        filter={`url(#${id}-contact-blur)`}
      />

      {/* HOJA 3D CON RELIEVE Y LÍNEAS TÁCTILES */}
      <g transform="translate(50, 34.5)">
        {/* Biseles de Grosor 3D Vertical Seamless */}
        <g transform="translate(0, 2.4) scale(1, 0.52) rotate(45)">
          <rect x="-13" y="-15" width="26" height="30" rx="4" fill="#94A3B8" />
        </g>
        <g transform="translate(0, 1.6) scale(1, 0.52) rotate(45)">
          <rect x="-13" y="-15" width="26" height="30" rx="4" fill="#CBD5E1" />
        </g>
        <g transform="translate(0, 0.8) scale(1, 0.52) rotate(45)">
          <rect x="-13" y="-15" width="26" height="30" rx="4" fill="#E2E8F0" />
        </g>

        {/* Cara Superior de la Hoja */}
        <g transform="scale(1, 0.52) rotate(45)">
          {/* Superficie Principal */}
          <rect
            x="-13"
            y="-15"
            width="26"
            height="30"
            rx="4"
            fill={`url(#${id}-paper-face)`}
            stroke="#FFFFFF"
            strokeWidth="1.2"
          />

          {/* Esquina Superior Doblada (Dog-Ear Fold) en 3D */}
          <polygon points="6,-15 13,-8 13,-15" fill="#F43F5E" opacity="0.12" />
          <g filter={`url(#${id}-fold-shadow)`}>
            <polygon
              points="6,-15 13,-8 6,-8"
              fill={`url(#${id}-fold-grad)`}
              stroke="#FFFFFF"
              strokeWidth="0.75"
            />
          </g>
          <line x1="6" y1="-15" x2="13" y2="-8" stroke="#FDA4AF" strokeWidth="0.8" />
          <line
            x1="5.5"
            y1="-14.5"
            x2="12.5"
            y2="-7.5"
            stroke="#FFFFFF"
            strokeWidth="0.4"
            opacity="0.8"
          />

          {/* 3 LÍNEAS DE TICKET CON RELIEVE 3D TÁCTIL */}
          {/* Línea 1 (Rose #F43F5E con luz superior y sombra inferior) */}
          <g>
            <rect x="-8.5" y="-7.8" width="11" height="2.4" rx="1.2" fill="#BE123C" opacity="0.4" />
            <rect x="-8.5" y="-8.5" width="11" height="2.4" rx="1.2" fill="#F43F5E" />
            <rect x="-8.5" y="-8.5" width="11" height="0.8" rx="0.4" fill="#FFFFFF" opacity="0.75" />
          </g>

          {/* Línea 2 (Slate Profundo #1E293B) */}
          <g>
            <rect x="-8.5" y="-1.8" width="17" height="2.3" rx="1.15" fill="#0F172A" opacity="0.35" />
            <rect x="-8.5" y="-2.5" width="17" height="2.3" rx="1.15" fill="#1E293B" />
            <rect x="-8.5" y="-2.5" width="17" height="0.7" rx="0.35" fill="#FFFFFF" opacity="0.5" />
          </g>

          {/* Línea 3 (Slate Medio #475569) */}
          <g>
            <rect x="-8.5" y="4.2" width="13" height="2.3" rx="1.15" fill="#334155" opacity="0.3" />
            <rect x="-8.5" y="3.5" width="13" height="2.3" rx="1.15" fill="#475569" />
            <rect x="-8.5" y="3.5" width="13" height="0.7" rx="0.35" fill="#FFFFFF" opacity="0.4" />
          </g>
        </g>
      </g>
    </svg>
  );
};

export interface CaseFlowLogoProps {
  size?: 'xs' | 'sm' | 'md' | 'lg' | 'xl';
  variant?: 'full' | 'lockup' | 'icon';
  showTagline?: boolean;
  taglineText?: string;
  taglineStyle?: 'cursive' | 'caps';
  isLight?: boolean;
  className?: string;
  onClick?: () => void;
}

const SIZE_CONFIGS = {
  xs: { iconSize: 24, textSize: 'text-base', tracking: '-tracking-[0.02em]', gap: 'gap-2', taglineClass: 'text-[10px]' },
  sm: { iconSize: 34, textSize: 'text-lg', tracking: '-tracking-[0.03em]', gap: 'gap-2.5', taglineClass: 'text-xs' },
  md: { iconSize: 44, textSize: 'text-2xl', tracking: '-tracking-[0.035em]', gap: 'gap-3', taglineClass: 'text-xs' },
  lg: { iconSize: 60, textSize: 'text-4xl', tracking: '-tracking-[0.04em]', gap: 'gap-4', taglineClass: 'text-sm' },
  xl: { iconSize: 84, textSize: 'text-6xl', tracking: '-tracking-[0.045em]', gap: 'gap-5', taglineClass: 'text-base' },
};

/**
 * Componente Oficial CaseFlow Logo (Lockup Completo e Isotipo)
 * Totalmente vectorial en la web, sin dependencias de mapas de bits externos.
 */
export const CaseFlowLogo: React.FC<CaseFlowLogoProps> = ({
  size = 'sm',
  variant = 'full',
  showTagline = false,
  taglineText,
  taglineStyle = 'cursive',
  isLight,
  className = '',
  onClick,
}) => {
  const config = SIZE_CONFIGS[size];

  if (variant === 'icon') {
    return (
      <div
        onClick={onClick}
        className={`inline-flex items-center justify-center ${onClick ? 'cursor-pointer' : ''} ${className}`}
      >
        <CaseFlowIcon size={config.iconSize} isLight={isLight} animated={!!onClick} />
      </div>
    );
  }

  const defaultTagline = taglineStyle === 'cursive' 
    ? 'gestión inteligente' 
    : 'Help Desk Multi-Tenant Inteligente';
  const resolvedTagline = taglineText || defaultTagline;

  return (
    <div
      onClick={onClick}
      className={`inline-flex items-center ${config.gap} select-none group ${onClick ? 'cursor-pointer' : ''} ${className}`}
    >
      <div className="flex-shrink-0 flex items-center justify-center">
        <CaseFlowIcon size={config.iconSize} isLight={isLight} animated />
      </div>

      <div className="flex flex-col leading-none">
        <div className="flex items-baseline gap-1.5">
          <span
            className={`${config.textSize} ${config.tracking} font-extrabold text-primary font-sans group-hover:opacity-95 transition-opacity`}
          >
            Case<span className="text-rose-500">Flow</span>
          </span>

          {showTagline && taglineStyle === 'cursive' && (
            <span className="text-rose-500 font-cursive text-sm hidden sm:inline font-normal pl-0.5">
              {resolvedTagline}
            </span>
          )}
        </div>

        {showTagline && taglineStyle === 'caps' && (
          <span className="text-[10.5px] font-bold tracking-[0.18em] uppercase text-secondary mt-1 block">
            {resolvedTagline}
          </span>
        )}
      </div>
    </div>
  );
};

export default CaseFlowLogo;
