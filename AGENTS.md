# template-fullstack : consignes pour les agents

Ce dépôt est un template [Copier](https://copier.readthedocs.io). Le code des applications vit dans
`template/` ; ses propres consignes (`template/AGENTS.md.jinja`) s'appliquent aux projets générés.
Vue d'ensemble : `README.md`.

## Structure

- `copier.yml` : questions, validations, message final. `_subdirectory: template`.
- `template/` : contenu du projet généré.
- `renovate.json` : Renovate du dépôt du template, mêmes règles que `template/renovate.json`.
- `.github/workflows/template-ci.yml` : génère un projet puis lance `just check` et Trivy.

## Fichiers `.jinja`

- Seuls les fichiers `*.jinja` sont rendus (extension retirée). Les autres sont copiés tels quels :
  `{{ … }}` y reste littéral, ce qui garde intact le `${{ … }}` des workflows GitHub.
- Les noms de fichiers et de dossiers sont rendus aussi : `{{python_module}}/`,
  `realm-{{project_slug}}.json.jinja`.
- Un `.jinja` doit rester lisible avant rendu par Renovate : dans `docker-compose.yml.jinja`,
  toute valeur contenant `{{ … }}` est entre guillemets. `frontend/package.json` reste un `.json`
  ordinaire (le gestionnaire npm de Renovate ignore les autres extensions).
- N'ajoutez `.jinja` que si le fichier dépend des réponses. Ruff, Biome et Pyright ne lisent pas
  les `.jinja` : ils ne tournent que sur un projet généré.

## Variables Copier

`project_name` (seule sans défaut), puis `project_slug`, `python_module`, `backend_port`,
`frontend_port`, `keycloak_port`, `postgres_port`, toutes dérivées ou avec une valeur par défaut.
Une nouvelle variable : question + `default` + `validator` dans `copier.yml`, ligne dans le tableau
« Questions posées » de `README.md`. La CI ne passe que `project_name` : tout le reste doit avoir
un défaut valide.

## Vérifier une modification

Toujours en générant un projet dans un dossier temporaire, jamais en corrigeant le projet généré :

```bash
uvx copier copy --trust --defaults --vcs-ref=HEAD -d project_name="Essai" . <dossier-temporaire>/essai
cd <dossier-temporaire>/essai && just check      # Docker requis (tests d'intégration)
```

`--vcs-ref=HEAD` prend le code courant, modifications non commitées comprises ; sans lui, Copier
prend le dernier tag. Si un `renovate.json` change : `python .github/scripts/check_renovate_sync.py`.
Après un changement de Dockerfile ou de `docker-compose.yml.jinja` : `docker compose up --build`
dans le projet généré.

## Mettre à jour les digests

Images Docker et actions GitHub sont épinglées (`image:tag@sha256:…`, `action@<sha> # vX.Y.Z`).
Renovate (`renovate.json` racine) les met à jour par PR. À la main :

- image : `docker buildx imagetools inspect postgres:17-alpine` (ligne `Digest:`), puis remplacer
  tag et digest partout où l'image apparaît. L'image PostgreSQL figure deux fois :
  `template/docker-compose.yml.jinja` et `template/backend/tests/integration/conftest.py.jinja` ;
- action : `git ls-remote --tags https://github.com/<owner>/<action> 'vX.Y.Z*'` (le SHA de la
  ligne `^{}` pour un tag annoté), puis mettre à jour le commentaire de version. Les deux
  workflows (`.github/workflows/template-ci.yml`, `template/.github/workflows/ci.yml`) restent
  alignés.

Une règle changée dans `template/renovate.json` se reporte à l'identique dans `renovate.json` :
la CI échoue sinon (`check_renovate_sync.py`).

## Publier

Les projets générés se mettent à jour avec `uvx copier update --trust`, à partir des tags : taguez
chaque version (`git tag vX.Y.Z`).
