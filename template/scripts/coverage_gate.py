"""Seuil de couverture par couche, vérifié après `pytest --cov`.

Usage, depuis backend/ : `uv run python ../scripts/coverage_gate.py`. Le script tourne dans
l'environnement du backend et lit `.coverage` et `[tool.coverage]` (pyproject.toml).

Les seuils sont dans `backend/coverage-thresholds.toml` : seules `domain/` et `application/` en
ont, car c'est là que vit la logique métier, testée unitairement. `infrastructure/` et `api/`
sont couvertes par les tests d'intégration : pytest affiche leur couverture, sans seuil.
"""

import sys
import tomllib
from pathlib import Path
from typing import cast

from coverage import Coverage
from coverage.exceptions import NoDataError

THRESHOLDS_FILE = Path(__file__).resolve().parent.parent / "backend" / "coverage-thresholds.toml"


def load_thresholds(path: Path) -> dict[str, float]:
    """`[thresholds]` : couche -> pourcentage minimal."""
    with path.open("rb") as file:
        table: object = tomllib.load(file).get("thresholds")
    if not isinstance(table, dict):
        raise ValueError(f"{path.name} : table [thresholds] absente")
    thresholds: dict[str, float] = {}
    for layer, value in cast("dict[str, object]", table).items():
        if isinstance(value, bool) or not isinstance(value, int | float):
            raise ValueError(f"{path.name} : seuil non numérique pour {layer}")
        thresholds[layer] = float(value)
    return thresholds


def layer_of(filename: str, src: Path) -> str | None:
    """`src/<paquet>/<couche>/…` -> `<couche>` ; None hors d'une couche (main.py…)."""
    path = Path(filename).resolve()
    if not path.is_relative_to(src):
        return None
    parts = path.relative_to(src).parts
    return parts[1] if len(parts) >= 3 else None


def main() -> int:
    thresholds = load_thresholds(THRESHOLDS_FILE)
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
    for layer, threshold in thresholds.items():
        files = sorted(f for f in measured if layer_of(f, src) == layer)
        print(f"\n== {layer}/ (seuil {threshold:g} %)")
        if not files:
            failures.append(f"{layer}/ : aucun fichier mesuré")
            continue
        percent = coverage.report(morfs=files, skip_covered=True)
        if percent < threshold:
            failures.append(f"{layer}/ : {percent:.2f} % < {threshold:g} %")

    if failures:
        print("\nCouverture insuffisante :", *failures, sep="\n  - ", file=sys.stderr)
        return 1
    summary = ", ".join(f"{layer} >= {threshold:g} %" for layer, threshold in thresholds.items())
    print(f"\nCouverture OK : {summary}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
