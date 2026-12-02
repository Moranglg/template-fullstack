---
status: accepted
date: 2026-12-02
---

# Architecture hexagonale pour le backend

## Contexte et problème

Le template sert de base à toutes les futures applications. Le code métier doit y rester
testable et indépendant des frameworks, et les règles d'organisation doivent tenir dans la durée,
y compris quand le code est écrit par une IA.

## Facteurs de décision

- Tester le domaine sans base de données ni FastAPI.
- Des frontières vérifiées par un outil, pas seulement documentées : ni l'auteur ni une IA ne
  doit pouvoir les casser sans que la CI échoue.
- Pouvoir changer d'adapter (base, fournisseur d'identité…) sans toucher au métier.
- Le socle sert aussi de vitrine : son auteur vise l'architecture logicielle.

## Options envisagées

- Architecture hexagonale : `domain`, `application` (cas d'usage + ports), `infrastructure`
  (adapters), `api` (routers).
- Couches classiques routers → services → models.
- Vertical slices : un dossier par fonctionnalité, de la route à la base.

## Décision

Option retenue : **l'architecture hexagonale**.

- `domain/` est du Python pur ; `application/` expose ses besoins sous forme de ports (`Protocol` :
  `ItemRepository`, `UnitOfWork`, `TokenVerifier`) ; `infrastructure/` les implémente ; une seule
  composition root, `api/dependencies.py`, branche les adapters sur les ports.
- Les erreurs du domaine ignorent HTTP : `api/errors.py` les traduit en 404 / 422.
- Les frontières sont des contrats import-linter (`backend/pyproject.toml`), vérifiés par
  `just archi`, pre-commit et la CI : ordre `api` → `infrastructure` → `application` → `domain`,
  aucune bibliothèque dans `domain`, ni web ni persistance dans `application`, et des routers qui
  n'appellent que des cas d'usage.

### Options écartées

- **Couches classiques routers → services → models** : les services manipulent directement les
  modèles de l'ORM ; le métier finit couplé à SQLAlchemy et ne se teste plus sans base.
- **Vertical slices** : bonne localité du code, mais moins de contraintes vérifiables : rien de
  simple à exprimer pour import-linter qui empêche une slice de mélanger HTTP, métier et SQL.

### Conséquences

- Bien : le domaine et les cas d'usage se testent avec des fakes en mémoire (`tests/fakes.py`), en
  quelques millisecondes ; c'est ce qui permet le seuil de couverture par couche (ADR 0005).
- Bien : une frontière franchie fait échouer `just check-fast` et la CI, que le code vienne d'un
  humain ou d'une IA.
- Bien : changer d'adapter ne touche ni au domaine ni aux cas d'usage.
- Inconvénient assumé : plus de fichiers pour un simple CRUD (entité, port, cas d'usage, modèle,
  mappers, repository, schémas, router). Compensé par le skill `new-module`, qui génère ce
  squelette.

## Plus d'informations

Procédure pour ajouter un module : `AGENTS.md` et `README.md` (section « Ajouter un module »).
Côté frontend, la même idée est appliquée par dependency-cruiser : les composants passent par
`src/api/`, qui ignore l'interface.
