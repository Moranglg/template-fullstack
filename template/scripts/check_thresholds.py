# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
"""Échoue si la branche baisse ou retire un seuil de couverture.

Usage : `uv run scripts/check_thresholds.py <base>`, où `<base>` est la branche cible (en CI :
`origin/<branche cible de la PR>`). Compare `backend/coverage-thresholds.toml` au point de
divergence avec `<base>` et dans HEAD, comme `check_migrations.py` : relever un seuil ou en
ajouter un est autorisé ; le baisser ou le retirer ne l'est pas. Un seuil se relève quand les
tests le permettent, il ne se baisse pas pour faire passer la CI.
"""

import shutil
import subprocess
import sys
import tomllib
from pathlib import Path
from typing import cast

ROOT = Path(__file__).resolve().parent.parent
THRESHOLDS = "backend/coverage-thresholds.toml"


def git(*args: str) -> subprocess.CompletedProcess[str]:
    executable = shutil.which("git")
    if executable is None:
        raise FileNotFoundError("git est introuvable dans le PATH")
    return subprocess.run(
        [executable, *args], cwd=ROOT, capture_output=True, encoding="utf-8", check=False
    )


def thresholds_at(revision: str) -> dict[str, float] | None:
    """Seuils du fichier dans `revision` ; None si le fichier n'y existe pas encore."""
    result = git("show", f"{revision}:{THRESHOLDS}")
    if result.returncode != 0:
        return None
    table: object = tomllib.loads(result.stdout).get("thresholds")
    if not isinstance(table, dict):
        raise ValueError(f"{THRESHOLDS} ({revision}) : table [thresholds] absente")
    thresholds: dict[str, float] = {}
    for layer, value in cast("dict[str, object]", table).items():
        if isinstance(value, bool) or not isinstance(value, int | float):
            raise ValueError(f"{THRESHOLDS} ({revision}) : seuil non numérique pour {layer}")
        thresholds[layer] = float(value)
    return thresholds


def lowered(before: dict[str, float], after: dict[str, float]) -> list[str]:
    problems: list[str] = []
    for layer, threshold in before.items():
        if layer not in after:
            problems.append(f"{layer} : seuil de {threshold:g} % retiré")
        elif after[layer] < threshold:
            problems.append(f"{layer} : {threshold:g} % -> {after[layer]:g} %")
    return problems


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print("usage : uv run scripts/check_thresholds.py <branche cible>", file=sys.stderr)
        return 2
    base = argv[0]
    merge_base = git("merge-base", base, "HEAD")
    if merge_base.returncode != 0:
        print(merge_base.stderr.strip(), file=sys.stderr)
        return 2

    before = thresholds_at(merge_base.stdout.strip())
    if before is None:
        print(f"Seuils : {THRESHOLDS} n'existe pas encore sur {base}, rien à comparer.")
        return 0
    after = thresholds_at("HEAD") or {}
    problems = lowered(before, after)
    if problems:
        print(f"Seuils de couverture baissés par rapport à {base} :", file=sys.stderr)
        print(*(f"  {problem}" for problem in problems), sep="\n", file=sys.stderr)
        print(
            "\nUn seuil ne se baisse pas pour faire passer la CI : ajoutez des tests "
            f"(voir {THRESHOLDS} et docs/adr/0005-seuil-de-couverture-par-couche.md).",
            file=sys.stderr,
        )
        return 1
    print(f"Seuils : aucun seuil baissé ni retiré par rapport à {base}.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
