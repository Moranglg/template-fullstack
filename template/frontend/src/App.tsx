import { currentUsername, logout } from './auth/keycloak';
import { config } from './config';
import { ItemsPage } from './features/items/ItemsPage';

export function App() {
  return (
    <>
      <header className="app-header">
        <h1>{config.appTitle}</h1>
        <div className="user">
          <span>{currentUsername() ?? 'Utilisateur'}</span>
          <button type="button" className="secondary" onClick={() => void logout()}>
            Se déconnecter
          </button>
        </div>
      </header>
      <main>
        <ItemsPage />
      </main>
    </>
  );
}
