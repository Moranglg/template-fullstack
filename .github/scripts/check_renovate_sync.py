"""Vérifie que renovate.json (racine) applique les règles de template/renovate.json.

Le renovate.json racine met à jour le dépôt du template ; template/renovate.json devient celui des
projets générés. Les deux doivent avoir les mêmes règles. Renovate ne peut pas étendre un fichier
local par un chemin relatif, d'où cette vérification en CI (`python3 .github/scripts/…`).

Règles :
  - toute clé de template/renovate.json est identique à la racine, sauf `$schema`,
    `description`, `customManagers` (chemins différents) et `packageRules` ;
  - les `packageRules` racine commencent par celles du template, dans le même ordre (la racine
    peut en ajouter après) ;
  - chaque `customManagers` du template existe à la racine avec les mêmes `matchStrings`.
"""

import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
COMPARED_SEPARATELY = {"$schema", "description", "customManagers", "packageRules"}


def load(path: Path) -> dict[str, Any]:
    with path.open(encoding="utf-8") as file:
        return json.load(file)


def differences(root: dict[str, Any], template: dict[str, Any]) -> list[str]:
    errors = [
        f"`{key}` diffère de template/renovate.json"
        for key, value in template.items()
        if key not in COMPARED_SEPARATELY and root.get(key) != value
    ]

    template_rules = template.get("packageRules", [])
    if root.get("packageRules", [])[: len(template_rules)] != template_rules:
        errors.append(
            "`packageRules` doit commencer par les règles de template/renovate.json, "
            "à l'identique et dans le même ordre"
        )

    root_match_strings = [m.get("matchStrings") for m in root.get("customManagers", [])]
    errors.extend(
        f"customManager absent de la racine : {manager.get('description', manager)}"
        for manager in template.get("customManagers", [])
        if manager.get("matchStrings") not in root_match_strings
    )
    return errors


def main() -> int:
    errors = differences(load(ROOT / "renovate.json"), load(ROOT / "template" / "renovate.json"))
    if errors:
        print("renovate.json n'est plus aligné sur template/renovate.json :", file=sys.stderr)
        for error in errors:
            print(f"  - {error}", file=sys.stderr)
        return 1
    print("renovate.json aligné sur template/renovate.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
