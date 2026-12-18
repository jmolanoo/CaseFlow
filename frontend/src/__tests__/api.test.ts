import { beforeEach, describe, expect, it, vi } from 'vitest';
import { api } from '../api';

describe('api client contracts', () => {
  beforeEach(() => {
    vi.restoreAllMocks();
  });

  it('sends sla_filter, q and assignee params on getTickets', async () => {
    const fetchMock = vi.spyOn(globalThis, 'fetch').mockResolvedValue(
      new Response(JSON.stringify([]), { status: 200, headers: { 'Content-Type': 'application/json' } })
    );

    await api.getTickets('centro-de-servicios', 'open', 2, 3, 'at_risk', 'VPN', 'me');

    expect(fetchMock).toHaveBeenCalledTimes(1);
    const calledUrl = fetchMock.mock.calls[0][0] as string;
    expect(calledUrl).toContain('status=open');
    expect(calledUrl).toContain('category_id=2');
    expect(calledUrl).toContain('priority_id=3');
    expect(calledUrl).toContain('sla_filter=at_risk');
    expect(calledUrl).toContain('q=VPN');
    expect(calledUrl).toContain('assignee=me');
  });

  it('calls universal BYOK discover and use-global endpoints', async () => {
    const fetchMock = vi.spyOn(globalThis, 'fetch').mockImplementation(async () =>
      new Response(JSON.stringify({ success: true, provider: 'openrouter', models: [] }), {
        status: 200,
        headers: { 'Content-Type': 'application/json' },
      })
    );

    await api.discoverAIKey('sk-or-test-123456', 'auto');
    expect(fetchMock.mock.calls[0][0]).toBe('/api/ai/vault/discover');

    await api.useGlobalAIKey('centro-de-servicios');
    expect(fetchMock.mock.calls[1][0]).toBe('/api/ai/vault/use-global');
  });
});
