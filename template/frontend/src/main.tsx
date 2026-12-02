import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';

import { App } from './App';
import { initAuth } from './auth/keycloak';
import './index.css';

const container = document.getElementById('root');
if (!container) {
  throw new Error('Élément #root introuvable dans index.html');
}
const root = createRoot(container);

// Keycloak est initialisé une seule fois, hors de React (StrictMode monte les composants deux fois).
initAuth()
  .then(() => {
    root.render(
      <StrictMode>
        <App />
      </StrictMode>,
    );
  })
  .catch((error: unknown) => {
    console.error(error);
    root.render(
      <p className="error boot-error">
        Impossible de joindre Keycloak. Au premier démarrage il peut mettre une minute à être prêt :
        rechargez la page dans quelques instants.
      </p>,
    );
  });
