import { beforeEach, describe, expect, it, vi } from 'vitest';

import { ApiError, apiRequest } from './client';

vi.mock('../auth/keycloak', () => ({
  getAccessToken: vi.fn(() => Promise.resolve('jeton-de-test')),
}));

const fetchMock = vi.fn<typeof fetch>();

function jsonResponse(status: number, body: unknown): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  });
}

function lastRequest(): { url: string; init: RequestInit } {
  const call = fetchMock.mock.lastCall;
  if (!call) {
    throw new Error("fetch n'a pas été appelé");
  }
  return { url: String(call[0]), init: call[1] ?? {} };
}

describe('apiRequest', () => {
  beforeEach(() => {
    vi.stubGlobal('fetch', fetchMock);
  });

  it("préfixe par /api et envoie le token d'accès", async () => {
    fetchMock.mockResolvedValue(jsonResponse(200, { ok: true }));

    const result = await apiRequest<{ ok: boolean }>('/items');

    expect(result).toEqual({ ok: true });
    const { url, init } = lastRequest();
    expect(url).toBe('/api/items');
    const headers = new Headers(init.headers);
    expect(headers.get('Authorization')).toBe('Bearer jeton-de-test');
    expect(headers.has('Content-Type')).toBe(false);
  });

  it('déclare un corps JSON quand il y en a un', async () => {
    fetchMock.mockResolvedValue(jsonResponse(201, {}));

    await apiRequest('/items', { method: 'POST', body: '{}' });

    expect(new Headers(lastRequest().init.headers).get('Content-Type')).toBe('application/json');
  });

  it('renvoie undefined pour une réponse 204', async () => {
    fetchMock.mockResolvedValue(new Response(null, { status: 204 }));

    await expect(apiRequest('/items/1', { method: 'DELETE' })).resolves.toBeUndefined();
  });

  it('expose le message `detail` du backend', async () => {
    fetchMock.mockResolvedValue(jsonResponse(404, { detail: 'Item introuvable' }));

    await expect(apiRequest('/items/1')).rejects.toEqual(new ApiError(404, 'Item introuvable'));
  });

  it('assemble les erreurs de validation FastAPI', async () => {
    fetchMock.mockResolvedValue(
      jsonResponse(422, { detail: [{ msg: 'trop long' }, { msg: 'obligatoire' }] }),
    );

    await expect(apiRequest('/items')).rejects.toThrow('trop long ; obligatoire');
  });

  it('a un message générique si le corps est illisible', async () => {
    fetchMock.mockResolvedValue(new Response('<html>', { status: 502 }));

    await expect(apiRequest('/items')).rejects.toThrow('Erreur 502');
  });
});
