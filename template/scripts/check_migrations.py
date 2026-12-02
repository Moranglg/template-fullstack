# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
"""Échoue si la branche modifie une migration Alembic existante.

Usage : `uv run scripts/check_migrations.py <base>`, où `<base>` est la branche cible (en CI :
`origin/<branche cible de la PR>`). Sont comparés le point de divergence avec `<base>` et HEAD,
dans `backend/alembic/versions/` : ajouter une migration est autorisé ; modifier, supprimer ou
renommer une migration déjà présente sur `<base>` ne l'est pas.
Une migration déjà appliquée sur une base ne serait pas rejouée : la modifier désynchronise les
bases existantes. Il faut en écrire une nouvelle.
"""

import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VERSIONS = "backend/alembic/versions"


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print("usage : uv run scripts/check_migrations.py <branche cible>", file=sys.stderr)
        return 2
    git = shutil.which("git")
    if git is None:
        print("git est introuvable dans le PATH", file=sys.stderr)
        return 127
    # `base...HEAD` : seulement les changements de la branche depuis son point de divergence.
    # --no-renames : un renommage apparaît comme une suppression suivie d'un ajout.
    result = subprocess.run(
        [git, "diff", "--name-status", "--no-renames", f"{argv[0]}...HEAD", "--", VERSIONS],
        cwd=ROOT,
        capture_output=True,
        encoding="utf-8",
        check=False,
    )
    if result.returncode != 0:
        print(result.stderr.strip(), file=sys.stderr)
        return 2

    changed = [line for line in result.stdout.splitlines() if line and not line.startswith("A")]
    if changed:
        print(f"Migrations existantes changées par rapport à {argv[0]} :", file=sys.stderr)
        print(*(f"  {line}" for line in changed), sep="\n", file=sys.stderr)
        print(
            "\nUne migration déjà présente sur la branche cible ne change plus : annulez ces "
            "modifications et ajoutez une nouvelle migration (alembic revision --autogenerate).",
            file=sys.stderr,
        )
        return 1
    print(f"Migrations : rien de modifié ni supprimé par rapport à {argv[0]}.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
