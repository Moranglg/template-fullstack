---
status: accepted
date: 2026-12-02
---

# Pyright strict plutôt que mypy

## Contexte et problème

Le backend doit être typé statiquement, en mode strict, et vérifié par `just check-fast`,
pre-commit et la CI. La première version du template utilisait `mypy --strict`. La demande sur les
contrôles qualité a fixé Pyright en mode strict comme vérificateur du backend.

## Options envisagées

- Pyright en mode strict, seul.
- mypy en mode strict, seul.
- Les deux.

## Décision

Option retenue : **Pyright strict, seul**. mypy a été retiré : garder les deux vérificateurs
aurait fait doublon (deux outils, deux configurations, des avis parfois contradictoires sur le
même code).

- Configuration dans `backend/pyproject.toml` (`[tool.pyright]`, `typeCheckingMode = "strict"`).
  Il vérifie `src`, `tests`, `alembic` et aussi `../scripts`, l'outillage du projet.
- Installé avec l'extra `pyright[nodejs]`, qui embarque Node.js : le typage du backend fonctionne
  sans Node installé sur la machine.

### Conséquences

- Bien : un seul vérificateur, le même moteur que l'extension Pylance de VS Code.
- Bien : le mode strict refuse les types inconnus, y compris ceux qui viennent d'un JSON ou d'une
  bibliothèque mal typée : il faut les rétrécir explicitement (`isinstance`, `cast`).
- Moins bien : plus exigeant que mypy sur le code de test et de glue (accès à un attribut privé,
  valeurs `Unknown`) ; le code doit parfois être restructuré, par exemple en rendant une
  dépendance injectable plutôt que de la remplacer dans un test.
