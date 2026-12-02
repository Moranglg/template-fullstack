import { getAccessToken } from '../auth/keycloak';

export class ApiError extends Error {
  readonly status: number;

  constructor(status: number, message: string) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
  }
}

/** Appel à l'API du backend (préfixe /api, proxifié par Vite en dev). */
export async function apiRequest<T>(path: string, init: RequestInit = {}): Promise<T> {
  const headers = new Headers(init.headers);
  headers.set('Authorization', `Bearer ${await getAccessToken()}`);
  if (init.body !== undefined) {
    headers.set('Content-Type', 'application/json');
  }

  const response = await fetch(`/api${path}`, { ...init, headers });
  if (!response.ok) {
    throw new ApiError(response.status, await readErrorMessage(response));
  }
  if (response.status === 204) {
    return undefined as T;
  }
  return (await response.json()) as T;
}

async function readErrorMessage(response: Response): Promise<string> {
  try {
    const body: unknown = await response.json();
    if (typeof body === 'object' && body !== null && 'detail' in body) {
      const { detail } = body;
      if (typeof detail === 'string') {
        return detail;
      }
      // Erreurs de validation FastAPI : [{ loc, msg, type }, ...]
      if (Array.isArray(detail)) {
        return detail
          .map((entry: unknown) =>
            typeof entry === 'object' && entry !== null && 'msg' in entry
              ? String(entry.msg)
              : String(entry),
          )
          .join(' ; ');
      }
    }
  } catch {
    // Corps absent ou non JSON : message générique ci-dessous.
  }
  return `Erreur ${response.status}`;
}
