---
status: accepted
date: 2026-12-02
---

# Seuil de couverture par couche

## Contexte et problème

Un seuil de couverture doit bloquer `just check` et la CI quand la logique métier n'est plus
testée. La première version avait un seuil global de 90 % (`fail_under` de pytest-cov). Or le code
n'a pas le même rôle partout : la logique métier vit dans `domain/` et `application/` et se teste
unitairement ; `infrastructure/` et `api/` sont couvertes par les tests d'intégration sur Postgres.

## Options envisagées

- Seuil global sur tout le paquet.
- Seuil de 90 % sur `domain/` et sur `application/`, chacune séparément, sans seuil ailleurs.

## Décision

Option retenue : **90 % minimum sur `domain/` et sur `application/` uniquement**. `infrastructure/`
et `api/` sont couvertes par les tests d'intégration : leur couverture est affichée, sans seuil.

- Les seuils sont regroupés dans `backend/coverage-thresholds.toml`. `scripts/coverage_gate.py`
  lit `.coverage` après `pytest --cov` et calcule la couverture de chaque couche qui y figure.
  Il tourne dans `just test-backend`, dans le hook pre-push et donc en CI.
- Plus de `fail_under` global dans `backend/pyproject.toml`.

Le seuil global se trompait dans les deux sens, comme l'a montré la vérification du changement :

- sans Docker, les tests d'intégration sont ignorés et la couverture totale tombait à 84 % : le
  seuil global échouait alors que la logique métier était entièrement testée ;
- un fichier non testé ajouté dans `domain/` laissait la couverture totale à 94 % : le seuil
  global passait, le seuil par couche échoue (« domain/ : 78,21 % < 90 % »).

### Conséquences

- Bien : le seuil porte sur le code qui doit être testé unitairement, et ne dépend pas de la
  présence de Docker.
- Moins bien : rien n'impose de couverture minimale sur `infrastructure/` et `api/` ; une
  régression de leurs tests d'intégration ne se voit que dans le rapport.
- Une nouvelle couche à surveiller s'ajoute dans `backend/coverage-thresholds.toml`.
- Un seuil ne se baisse pas pour faire passer la CI : sur une PR, `scripts/check_thresholds.py`
  échoue si un seuil est baissé ou retiré par rapport à la branche cible. Le relever reste libre.
