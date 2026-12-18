export function toSlug(raw: string): string {
  return raw
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .toLowerCase()
    .replace(/[^a-z0-9\s_-]/g, '')
    .trim()
    .replace(/[\s_-]+/g, '-')
    .replace(/^-+|-+$/g, '');
}

export const STATUS_LABELS: Record<string, string> = {
  open: 'Abierto',
  in_progress: 'En Progreso',
  waiting: 'En Espera',
  resolved: 'Resuelto',
  closed: 'Cerrado',
};

export function statusBadgeClass(status: string): string {
  switch (status) {
    case 'open':
      return 'text-primary border-hairline bg-canvas';
    case 'in_progress':
      return 'text-rose-500 border-rose-500/30 bg-rose-500/10';
    case 'waiting':
      return 'text-secondary border-strong bg-canvas';
    case 'resolved':
      return 'text-white bg-rose-500 border-rose-500';
    case 'closed':
      return 'text-secondary border-hairline bg-canvas opacity-80';
    default:
      return 'text-secondary border-hairline bg-canvas';
  }
}

export function slaBadgeInfo(slaStatus: string): { label: string; className: string } {
  switch (slaStatus) {
    case 'on_time':
      return { label: 'En Plazo', className: 'text-primary border-hairline bg-canvas' };
    case 'at_risk':
      return { label: 'Por Vencer', className: 'text-rose-500 border-rose-500/35 bg-rose-500/10' };
    case 'expired':
      return { label: 'SLA Vencido', className: 'text-white border-rose-500 bg-rose-500' };
    case 'paused':
      return { label: 'SLA Pausado', className: 'text-secondary border-strong bg-canvas' };
    case 'met':
      return { label: 'SLA Cumplido', className: 'text-primary border-hairline bg-canvas' };
    case 'breached':
      return { label: 'SLA Incumplido', className: 'text-rose-500 border-rose-500/40 bg-rose-500/10' };
    default:
      return { label: 'Sin SLA', className: 'text-secondary border-hairline bg-canvas' };
  }
}

export function formatBytes(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
}

export function formatSlaCountdown(slaDueAt: string | null, status: string): string {
  if (!slaDueAt) return 'Sin prioridad asignada';
  if (status === 'resolved' || status === 'closed') return 'Caso cerrado / resuelto';
  if (status === 'waiting') return 'Reloj SLA pausado (en espera del usuario)';

  const diffMs = new Date(slaDueAt).getTime() - Date.now();
  const absMin = Math.floor(Math.abs(diffMs) / 60000);
  const hours = Math.floor(absMin / 60);
  const mins = absMin % 60;

  if (diffMs < 0) {
    return hours > 0 ? `Vencido hace ${hours}h ${mins}m` : `Vencido hace ${mins}m`;
  }
  return hours > 0 ? `Restan ${hours}h ${mins}m` : `Restan ${mins}m`;
}
