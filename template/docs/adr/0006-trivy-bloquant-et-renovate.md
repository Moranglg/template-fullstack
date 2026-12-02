---
status: accepted
date: 2026-12-02
---

# Trivy bloquant et Renovate

## Contexte et problème

Les images de production et les dépendances vieillissent : des failles sont publiées chaque
semaine, y compris sans changement de code. Il faut les détecter, les corriger sans effort manuel
récurrent, et empêcher qu'une dépendance compromise entre par une mise à jour.

## Options envisagées

- Scan Trivy en simple rapport, mises à jour manuelles.
- Scan Trivy bloquant en CI, relancé chaque semaine, et mises à jour automatiques par Renovate,
  avec images et actions épinglées.

## Décision

Option retenue : **Trivy bloquant + Renovate**.

Trivy (`.github/workflows/ci.yml`) :

- construit les images de production (`target: prod`) et échoue sur toute vulnérabilité
  CRITICAL ou HIGH pour laquelle un correctif existe (`ignore-unfixed`) : ce qu'on ne peut pas
  corriger ne bloque pas ;
- est relancé chaque lundi sur `main`, avec des images reconstruites sans cache : une faille
  publiée depuis le dernier push fait passer le workflow au rouge sans attendre de commit.
  C'est voulu.
- Pour qu'un projet neuf passe, les images de production appliquent les correctifs de la
  distribution au build et l'image backend n'a plus pip : les failles trouvées au départ venaient
  de pip et de correctifs Alpine/Debian pas encore intégrés aux images de base.

Renovate (`renovate.json`) :

- une PR par écosystème (uv, npm, actions GitHub, images Docker, hooks pre-commit), le lundi
  matin, plus un rafraîchissement hebdomadaire des fichiers de lock ;
- actions GitHub épinglées par SHA et images Docker par digest (`image:tag@sha256:…`, image de
  testcontainers comprise) : Renovate met à jour le tag et le digest ensemble ;
- paquets npm et PyPI publiés depuis moins de 3 jours ignorés : les versions compromises sont
  souvent retirées vite ;
- versions majeures dans une PR séparée ; pour les images, Node.js et Python, elles attendent un
  accord dans le tableau de bord Renovate (PostgreSQL : migration des données).

### Conséquences

- Bien : failles corrigeables visibles sous une semaine, mises à jour proposées sans y penser,
  builds reproductibles grâce aux digests.
- Moins bien : la CI peut passer au rouge sans changement de code ; il faut alors mettre à jour
  l'image ou la dépendance concernée.
- Pour bloquer un merge, les checks « just check » et « Trivy » doivent être rendus obligatoires
  dans la protection de `main`. GitHub suspend les workflows planifiés d'un dépôt sans activité
  depuis 60 jours.
