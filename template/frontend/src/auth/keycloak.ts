import Keycloak from 'keycloak-js';

import { config } from '../config';

export const keycloak = new Keycloak({
  url: config.keycloak.url,
  realm: config.keycloak.realm,
  clientId: config.keycloak.clientId,
});

/** À appeler une seule fois, avant le rendu : redirige vers Keycloak si besoin. */
export async function initAuth(): Promise<void> {
  await keycloak.init({
    onLoad: 'login-required',
    pkceMethod: 'S256',
    checkLoginIframe: false,
  });
}

/** Renvoie un access token valide encore au moins 30 s (rafraîchi si nécessaire). */
export async function getAccessToken(): Promise<string> {
  try {
    await keycloak.updateToken(30);
  } catch {
    void keycloak.login();
    throw new Error('Session expirée, reconnexion…');
  }
  if (!keycloak.token) {
    throw new Error('Utilisateur non authentifié');
  }
  return keycloak.token;
}

export function currentUsername(): string | undefined {
  const value: unknown = keycloak.tokenParsed?.preferred_username;
  return typeof value === 'string' ? value : undefined;
}

export function logout(): Promise<void> {
  return keycloak.logout({ redirectUri: window.location.origin });
}
