# template-fullstack

Template [Copier](https://copier.readthedocs.io) pour générer une application fullstack :

- **backend/** : FastAPI, SQLAlchemy 2 async, Pydantic v2, Alembic, géré avec uv, en architecture
  hexagonale (`domain` / `application` / `infrastructure` / `api`)
- **frontend/** : React, Vite, TypeScript strict, authentification keycloak-js
- **docker-compose.yml** : backend, frontend, PostgreSQL, Keycloak (realm et utilisateur de démo importés)
- Un module d'exemple **items** (CRUD complet, protégé par Keycloak), avec tests
- **Contrôles qualité** orchestrés par un `justfile` (`just check-fast`, `just check`) :
  - backend : Ruff (lint + format), Pyright strict, import-linter (couches hexagonales),
    pytest + pytest-cov (seuil de 90 % sur `domain/` et `application/`), tests d'intégration
    PostgreSQL avec testcontainers ;
  - frontend : Biome, TypeScript strict, dependency-cruiser (les composants passent par
    `src/api`), Vitest ;
  - `.pre-commit-config.yaml` (tout cela + gitleaks) et workflow GitHub Actions
    (`just check` bloquant + scan Trivy des images de production, relancé chaque semaine) ;
  - Renovate : dépendances uv, npm, actions GitHub et images Docker (épinglées par digest),
    une PR par écosystème, une fois par semaine.

Un projet généré démarre avec `docker compose up` sans aucune modification.

## Générer un projet

Copier n'a pas besoin d'être installé si vous avez [uv](https://docs.astral.sh/uv/) :

```bash
uvx copier copy --trust C:/Users/solou/template-fullstack mon-projet
cd mon-projet
docker compose up --build
just check        # pré-requis : just, uv, Node.js, Docker
```

`--trust` n'est pas obligatoire aujourd'hui (le template n'exécute aucune tâche), mais il le sera
si vous ajoutez des `_tasks`.

## Questions posées

| Variable        | Défaut               | Usage                                              |
|-----------------|----------------------|----------------------------------------------------|
| `project_name`  | —                    | Nom affiché (titre, Swagger, realm)                |
| `project_slug`  | dérivé du nom        | Realm Keycloak, clients, nom du projet Compose     |
| `python_module` | slug en snake_case   | Paquet Python du backend, nom de la base           |
| `backend_port`  | 8000                 | Port hôte de l'API                                 |
| `frontend_port` | 5173                 | Port hôte de Vite (et redirect URI Keycloak)       |
| `keycloak_port` | 8080                 | Port hôte de Keycloak (et `iss` des tokens)        |
| `postgres_port` | 5432                 | Port hôte de PostgreSQL                            |

Pour faire tourner deux projets générés en même temps, choisissez des ports différents.

## Mettre à jour un projet existant

Les réponses sont enregistrées dans `.copier-answers.yml` du projet généré. Après avoir taggé une
nouvelle version du template (`git tag v0.2.0`) :

```bash
cd mon-projet
uvx copier update --trust
```

## Structure du template

```
copier.yml                        Questions, validations, message final
template/                         Contenu du projet généré (*.jinja rendus, le reste copié tel quel)
renovate.json                     Renovate du dépôt du template (mêmes règles que template/renovate.json)
.github/workflows/template-ci.yml CI du dépôt du template
.github/scripts/                  Outillage de cette CI
AGENTS.md, CLAUDE.md              Consignes pour les agents IA qui travaillent sur le template
```

Le `justfile`, `scripts/`, `renovate.json`, `frontend/package.json` et
`.github/workflows/ci.yml` ne dépendent pas des réponses : ils ne sont pas des `.jinja` (la
syntaxe `${{ … }}` du workflow arrive ainsi intacte). `package.json` reste volontairement un
fichier JSON ordinaire : le gestionnaire npm de Renovate ignore les fichiers qui ne finissent
pas par `.json`.

Pour que Renovate puisse lire les fichiers `.jinja`, ils doivent rester syntaxiquement valides
avant rendu. Dans `docker-compose.yml.jinja`, toute valeur qui contient `{{ … }}` est entre
guillemets ; `pyproject.toml.jinja` et les Dockerfiles n'ont pas cette contrainte aujourd'hui.
Chaque recette du `justfile` est une commande simple, identique sous sh et PowerShell ; la logique
conditionnelle est dans `scripts/*.py`.

Les images Docker sont épinglées par digest, dans le template comme dans les projets générés.

## CI et mises à jour du dépôt du template

`.github/workflows/template-ci.yml` tourne sur chaque PR et chaque push sur `main` :

- **template-check** : vérifie que `renovate.json` reprend les règles de
  `template/renovate.json` (`.github/scripts/check_renovate_sync.py`), génère un projet avec
  `copier copy --defaults --vcs-ref=HEAD` dans un dossier temporaire puis y lance `just check`
  (tests d'intégration PostgreSQL compris) ;
- **template-trivy** : génère un projet, construit ses images de production et les scanne avec
  Trivy (échec sur toute vulnérabilité CRITICAL/HIGH corrigeable).

Rendez ces deux checks obligatoires dans la protection de `main` pour bloquer les merges.

`renovate.json` (racine) applique au template les règles des projets générés (lundi matin, une
PR par écosystème, images épinglées par digest, versions majeures sur accord) et lit aussi les
fichiers `.jinja` : Dockerfiles, `docker-compose.yml.jinja`, `pyproject.toml.jinja`,
`package.json`, workflows, `conftest.py.jinja` (image PostgreSQL des tests) et la version de
copier de la CI. Différence voulue : faute de fichier de lock dans le template, les bornes
minimales (`>=`, `^`) de `pyproject.toml.jinja` et `package.json` sont relevées.

Une règle modifiée dans `template/renovate.json` doit être reportée à l'identique dans
`renovate.json` : la CI échoue sinon. Renovate ne sait pas étendre un fichier du même dépôt par
un chemin relatif, d'où la copie.

## Vérifier le template

```bash
uvx copier copy --trust --defaults -d project_name="Essai" . /tmp/essai
cd /tmp/essai && just check && docker compose up --build
```
