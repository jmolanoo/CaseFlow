import { describe, expect, it } from 'vitest';
import { formatBytes, slaBadgeInfo, STATUS_LABELS, toSlug } from '../utils/format';

describe('format utilities', () => {
  it('normalizes Spanish accents and spaces into valid slugs', () => {
    expect(toSlug('Soporte Técnico Académico')).toBe('soporte-tecnico-academico');
    expect(toSlug('Mesa_de_Ayuda #1!')).toBe('mesa-de-ayuda-1');
  });

  it('formats file sizes cleanly', () => {
    expect(formatBytes(512)).toBe('512 B');
    expect(formatBytes(2048)).toBe('2.0 KB');
    expect(formatBytes(2 * 1024 * 1024)).toBe('2.00 MB');
  });

  it('maps SLA statuses and ticket statuses to Spanish labels', () => {
    expect(STATUS_LABELS.waiting).toBe('En Espera');
    expect(slaBadgeInfo('expired').label).toBe('SLA Vencido');
    expect(slaBadgeInfo('paused').label).toBe('SLA Pausado');
  });
});
