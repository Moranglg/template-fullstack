"""Seuil de couverture par couche, vérifié après `pytest --cov`.

Usage, depuis backend/ : `uv run python ../scripts/coverage_gate.py`. Le script tourne dans
l'environnement du backend et lit `.coverage` et `[tool.coverage]` (pyproject.toml).

Seules les couches `domain/` et `application/` ont un seuil : c'est là que vit la logique
métier, testée unitairement. `infrastructure/` et `api/` sont couvertes par les tests
d'intégration : pytest affiche leur couverture, sans seuil.
"""

import sys
from pathlib import Path

from coverage import Coverage
from coverage.exceptions import NoDataError

FAIL_UNDER = 90.0
GATED_LAYERS = ("domain", "application")


def layer_of(filename: str, src: Path) -> str | None:
    """`src/<paquet>/<couche>/…` -> `<couche>` ; None hors d'une couche (main.py…)."""
    path = Path(filename).resolve()
    if not path.is_relative_to(src):
        return None
    parts = path.relative_to(src).parts
    return parts[1] if len(parts) >= 3 else None


def main() -> int:
    coverage = Coverage()
    try:
        coverage.load()
        measured = coverage.get_data().measured_files()
    except NoDataError:
        measured = set[str]()
    if not measured:
        print("Aucune mesure de couverture : lancez d'abord `pytest --cov`.", file=sys.stderr)
        return 2

    src = Path("src").resolve()
    failures: list[str] = []
    for layer in GATED_LAYERS:
        files = sorted(f for f in measured if layer_of(f, src) == layer)
        print(f"\n== {layer}/ (seuil {FAIL_UNDER:.0f} %)")
        if not files:
            failures.append(f"{layer}/ : aucun fichier mesuré")
            continue
        percent = coverage.report(morfs=files, skip_covered=True)
        if percent < FAIL_UNDER:
            failures.append(f"{layer}/ : {percent:.2f} % < {FAIL_UNDER:.0f} %")

    if failures:
        print("\nCouverture insuffisante :", *failures, sep="\n  - ", file=sys.stderr)
        return 1
    print(f"\nCouverture OK : {', '.join(GATED_LAYERS)} >= {FAIL_UNDER:.0f} %")
    return 0


if __name__ == "__main__":
    sys.exit(main())
