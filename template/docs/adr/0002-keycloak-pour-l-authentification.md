---
status: accepted
date: 2026-12-02
---

# Keycloak pour l'authentification

## Contexte et problème

Le template génère plusieurs applications. Chacune a besoin d'une authentification réelle dès le
premier `docker compose up`, sans configuration manuelle, et l'API ne doit pas gérer elle-même de
mots de passe.

## Facteurs de décision

- Plusieurs applications : un seul fournisseur d'identité, et du SSO entre elles.
- Un protocole standard (OpenID Connect) : pas de code d'authentification maison à sécuriser.
- Gratuit et auto-hébergé.
- Un outil déjà utilisé en projet par l'auteur du template.

## Options envisagées

- Keycloak.
- Authentification maison en JWT.
- Auth0 ou Clerk (SaaS).
- Authentik ou Zitadel (auto-hébergés).

## Décision

Option retenue : **Keycloak**.

- `docker-compose.yml` lance Keycloak et importe au démarrage le realm du projet, ses clients et un
  utilisateur `demo` / `demo` (`keycloak/realm-*.json`) : rien à configurer à la main.
- Le frontend se connecte avec keycloak-js (flux standard avec PKCE S256), confiné à `src/auth/`.
- L'API vérifie les access tokens : signature RS256 avec les clés publiques du realm (JWKS), `iss`,
  `aud` et `exp` obligatoires. C'est l'adapter `KeycloakTokenVerifier` du port `TokenVerifier` :
  le reste du code ne connaît pas Keycloak (ADR 0001).
- Les clés sont mises en cache après le premier appel : l'API démarre même si Keycloak n'est pas
  prêt ; s'il est injoignable, elle répond 503 et non 401.

### Options écartées

- **Authentification maison en JWT** : risque de sécurité (stockage des mots de passe,
  réinitialisation, révocation, rotation des clés) et code à maintenir dans chaque application.
- **Auth0 / Clerk** : payants au-delà d'un seuil, et dépendance à un SaaS pour une brique centrale.
- **Authentik / Zitadel** : alternatives auto-hébergées crédibles, mais moins connues de l'auteur.

### Conséquences

- Bien : authentification et SSO standards, sans mot de passe stocké par les applications ;
  rôles du realm disponibles dans `AuthenticatedUser`.
- Bien : changer de fournisseur OIDC revient à écrire un autre adapter du port `TokenVerifier`.
- Inconvénient assumé : Keycloak est lourd en mémoire (Java) dans `docker compose`, et son
  premier démarrage prend environ une minute (import du realm).
- Inconvénient assumé : la configuration du realm doit être versionnée. Une modification faite dans
  la console d'administration est perdue au prochain `docker compose down -v` si elle n'est pas
  reportée dans `keycloak/realm-*.json`.
- Le `docker-compose.yml` fourni (`start-dev`, HTTP, mots de passe en clair) ne sert qu'au
  développement.
