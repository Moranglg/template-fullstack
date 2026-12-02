---
status: accepted
date: 2026-12-02
---

# Tests au push, pas au commit

## Contexte et problème

`.pre-commit-config.yaml` lance localement les mêmes contrôles que la CI. Les contrôles statiques
(lint, typage, architecture, gitleaks) prennent quelques secondes ; les tests, eux, comprennent
des tests d'intégration qui démarrent un vrai PostgreSQL avec testcontainers.

## Options envisagées

- Tout lancer à chaque commit.
- Contrôles statiques au commit, tests au push.
- Aucun test en local : la CI seule.

## Décision

Option retenue : **contrôles statiques au commit, tests au push**. Les tests d'intégration sur
Postgres sont trop lents pour chaque commit.

- Au commit : gitleaks, contrôles de base des fichiers, Ruff, Pyright, import-linter, Biome, tsc,
  dependency-cruiser.
- Au push : pytest avec le seuil de couverture (ADR 0005), puis Vitest.
- `uvx pre-commit install` installe les deux étapes (`default_install_hook_types`).
- Les hooks des outils du projet sont `local` : ils utilisent exactement les versions de
  `backend/pyproject.toml` et `frontend/package.json`, sans version dupliquée dans la config
  pre-commit.

### Conséquences

- Bien : un commit reste rapide, les erreurs statiques sont vues tout de suite.
- Bien : un test cassé ne quitte pas la machine sans qu'on l'ait vu, et la CI (`just check`)
  rejoue tout de toute façon.
- Moins bien : un commit peut contenir un test cassé, découvert au push. Tout lancer à la main :
  `uvx pre-commit run --all-files --hook-stage pre-push`.
- Sans Docker, les tests d'intégration sont ignorés en local ; en CI (variable `CI`), ils
  échouent, pour qu'un runner mal configuré ne passe pas au vert sans les avoir lancés.
