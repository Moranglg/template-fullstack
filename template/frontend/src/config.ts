function required(name: string, value: string | undefined): string {
  if (value === undefined || value === '') {
    throw new Error(`Variable d'environnement manquante : ${name} (voir frontend/.env)`);
  }
  return value;
}

export const config = {
  appTitle: import.meta.env.VITE_APP_TITLE || 'Application',
  keycloak: {
    url: required('VITE_KEYCLOAK_URL', import.meta.env.VITE_KEYCLOAK_URL),
    realm: required('VITE_KEYCLOAK_REALM', import.meta.env.VITE_KEYCLOAK_REALM),
    clientId: required('VITE_KEYCLOAK_CLIENT_ID', import.meta.env.VITE_KEYCLOAK_CLIENT_ID),
  },
} as const;
